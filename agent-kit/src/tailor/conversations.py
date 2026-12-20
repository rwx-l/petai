"""Keep only visible exchanges, questions and edits from each host."""

import json
import re
import time
from collections.abc import Iterable, Iterator
from pathlib import Path

from tailor import metrics
from tailor.project import project_root
from tailor.review import Row, codex, obj, parts
from tailor.rollout import check_history, read_bytes

_PRIVATE_FILE = re.compile(
    r"(?i)(?:^|/)(?:\.env(?:\..*)?|credentials.*|auth\.json|.*\.pem|id_rsa)$"
)


def edit(path: object, text: object) -> Iterator[Row]:
    if isinstance(text, str) and not _PRIVATE_FILE.search(str(path)):
        yield {"event": "edit", "text": text}


def codex_edits(payload: Row) -> Iterator[Row]:
    match payload:
        case {
            "type": "item_completed",
            "item": {"type": "FileChange", "status": "completed", "changes": dict() as changes},
        }:
            for name, change in changes.items():
                fields = obj(change)
                yield from edit(name, fields.get("unified_diff", fields.get("content")))
        case {"type": "patch_apply_end", "success": True, "changes": dict() as changes}:
            for name, change in changes.items():
                fields = obj(change)
                yield from edit(name, fields.get("unified_diff", fields.get("content")))


def codex_messages(data: list[Row]) -> Iterator[Row]:
    # Newer Codex versions store file changes separately from message/tool mirrors.
    records = iter(codex(data, include_questions=True))
    record = next(records, None)
    for index, row in enumerate(data, 1):
        if row.get("type") == "event_msg":
            for change in codex_edits(obj(row.get("payload"))):
                yield {**change, "at": row.get("timestamp")}
        while record is not None and record.get("entry") == index:
            if "questions" in record:
                for question in parts(record["questions"]):
                    yield {**prompt(question), "at": record.get("at")}
            elif record.get("event") in ("user", "assistant"):
                yield {
                    "event": record["event"],
                    "text": record["text"],
                    "prompt": record.get("prompt"),
                    "at": record.get("at"),
                }
            record = next(records, None)


def prompt(question: Row) -> Row:
    text = str(question.get("text", question.get("question", "")))
    options = question.get("options")
    if isinstance(options, list):
        for option in options:
            label = option.get("label") if isinstance(option, dict) else option
            if isinstance(label, str):
                text += "\n- " + label
    return {"event": "question", "text": text}


def exchange(args: Row, answers: object) -> Iterator[Row]:
    for i, item in enumerate(parts(args.get("questions", []))):
        if item.get("isSecret") or item.get("is_secret"):
            continue
        yield prompt(item)
        if isinstance(answers, list) and i < len(answers):
            values = answers[i]
            if isinstance(values, list) and all(isinstance(v, str) for v in values):
                yield {"event": "user", "text": ", ".join(values)}


def content(role: object, blocks: object) -> Iterator[Row]:
    if role not in ("user", "assistant"):
        return
    for block in parts(blocks):
        if block.get("synthetic") or block.get("ignored"):
            continue
        if block.get("type") in ("text", "input_text", "output_text"):
            yield {"event": role, "text": block.get("text")}
        elif role == "assistant" and block.get("type") in ("tool", "tool_use"):
            name = block.get("name", block.get("tool"))
            args = obj(block.get("input") or obj(block.get("state", {})).get("input") or {})
            if name in ("Edit", "Write", "edit", "write"):
                yield from edit(
                    args.get("file_path", args.get("filePath")),
                    args.get("new_string", args.get("newString", args.get("content"))),
                )
            elif name in ("AskUserQuestion", "question"):
                yield from exchange(args, block.get("answers") if name == "question" else None)


def claude_messages(data: list[Row]) -> Iterator[Row]:
    asked: set[str] = set()
    for row in data:
        if row.get("isMeta") or row.get("isSidechain") or row.get("isCompactSummary"):
            continue
        if row.get("type") not in ("assistant", "user"):
            continue
        msg = obj(row.get("message"))
        for part in content(row["type"], msg.get("content")):
            if part["event"] == "question":
                asked.add(str(part["text"]).split("\n- ", 1)[0])
            yield {**part, "at": row.get("timestamp")}
        result = row.get("toolUseResult")
        if isinstance(result, dict) and isinstance(result.get("answers"), dict):
            for key, answer in result["answers"].items():
                if key in asked:
                    asked.remove(key)
                    yield {
                        "event": "user",
                        "text": answer,
                        "prompt": key,
                        "at": row.get("timestamp"),
                    }


def opencode_messages(data: list[Row]) -> Iterator[Row]:
    for row in data:
        if row.get("type") == "user":
            yield {"event": "user", "text": row.get("text")}
        elif row.get("type") == "assistant":
            yield from content("assistant", row.get("content", []))
        elif "info" in row:
            yield from content(obj(row["info"]).get("role"), row.get("parts", []))


def visible(records: Iterable[Row]) -> list[Row]:
    rows: list[Row] = []
    positions: dict[str, int] = {}
    for record in records:
        event = record.get("event")
        text = record.get("text")
        if event not in ("user", "assistant", "edit", "question") or not isinstance(text, str):
            continue
        if event == "user" and text.startswith(
            ("<environment_context>", "# AGENTS.md instructions")
        ):
            continue
        if text.strip():
            entry: Row = {"event": event, "text": text}
            if isinstance(record.get("at"), str):
                entry["at"] = record["at"]
            if event == "question":
                positions[text.split("\n- ", 1)[0]] = len(rows) + 1
            elif event == "user" and isinstance(label := record.get("prompt"), str):
                # A batch of answers can arrive in a different order or after other work.
                number = positions.get(label)
                if number is not None and number != len(rows):
                    entry["in_reply_to"] = number
            rows.append(entry)
    return rows


def codex_turn(data: list[Row]) -> list[Row]:
    rows = visible(codex_messages(data))
    # A reply can contain several asynchronous questions and user answers.
    # The last user message alone would skip earlier choices in that turn.
    for i in range(len(data) - 1, -1, -1):
        if (
            data[i].get("type") == "event_msg"
            and obj(data[i]["payload"]).get("type") == "task_started"
        ):
            start = len(visible(codex_messages(data[:i])))
            if start < len(rows):
                rows[start]["turn_start"] = True
            break
    return rows


def complete_records(source: str, path: Path) -> list[Row]:
    started = time.monotonic()
    raw = read_bytes(path)
    read = time.monotonic()
    size = "lt_64KiB" if len(raw) < 65536 else "lt_1MiB" if len(raw) < 1048576 else "ge_1MiB"
    metrics.note("capture.duration", read - started, phase="read", size=size)
    complete = raw[: raw.rfind(b"\n") + 1]
    data = []
    for line in complete.splitlines():
        if not line.strip():
            continue
        # An interrupted Codex write can leave just the timestamp and ordinal key.
        # Never skip a broken session header or anything containing a payload.
        if (
            source == "codex"
            and data
            and re.fullmatch(rb'\{"timestamp":"[0-9T:.Z+-]+","ordinal"', line)
        ):
            continue
        data.append(obj(json.loads(line)))
    metrics.note("capture.duration", time.monotonic() - read, phase="parse", size=size)
    return data


def check_codex_project(meta: Row, project: Path) -> None:
    cwd = Path(str(meta["cwd"]))
    if not cwd.is_absolute() or project_root(cwd) != project:
        raise ValueError
    cwd = cwd.resolve()
    for directory in (cwd, *cwd.parents):
        check_history(directory / ".codex/config.toml")
        if directory == project:
            break


def file_chat(source: str, path: Path, session: str, project: Path) -> list[Row]:
    data = complete_records(source, path)
    if not data:
        raise ValueError
    header = data[0]
    if source == "codex":
        meta = obj(header["payload"])
        if header["type"] != "session_meta" or meta["id"] != session:
            raise ValueError
        check_codex_project(meta, project)
        return codex_turn(data)
    if source == "claude":
        messages = [r for r in data if r.get("type") in ("user", "assistant")]
        if not messages or any(r.get("sessionId") != session for r in messages):
            raise ValueError
        if project_root(Path(str(messages[0]["cwd"]))) != project:
            raise ValueError
        return visible(claude_messages(data))
    if source == "petai" and header.get("event") == "start" and header.get("id") == session:
        return visible(
            r for r in data if r.get("event") != "assistant" or r.get("status") == "completed"
        )
    raise ValueError
