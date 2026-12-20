"""Check Codex identity and fixed evidence using a synthetic rollout. No live agent."""

import json
from pathlib import Path
from uuid import uuid4

import pytest
from conftest import SESSION, event

from tailor import ReviewError
from tailor.rollout import capture, preview


@pytest.mark.parametrize(
    ("name", "field"),
    [("request_user_input", "question"), ("request_user_input_async", "title")],
)
def test_question_context(rollout: Path, name: str, field: str) -> None:
    """The reviewer can read structured questions in their original order.

    Why: two identical tool names alone cannot show what the agent asked.
    How: mix two questions with a secret prompt and an unrelated tool call.
    Covers: public question text and options, tool metadata and private arguments.
    Not covered: questions outside the captured conversation.
    """
    prompts = ["Which name for the first file?", "Which name for the second file?"]
    with rollout.open("a") as stream:
        for tool in (name, "exec_command"):
            # Only a question tool should expose its public prompts.
            options = ["One", "Two"] if field == "title" else [{"label": "One"}, {"label": "Two"}]
            questions: list[dict[str, object]] = [
                {field: prompt, "options": options} for prompt in prompts
            ]
            questions.append({field: "Hidden prompt", "isSecret": True})
            arguments = json.dumps({"questions": questions, "other": "Hidden detail"})
            payload = {"type": "function_call", "name": tool, "arguments": arguments}
            stream.write(json.dumps({"type": "response_item", "payload": payload}) + "\n")

    # Reopen the saved point through the same preview the CLI uses.
    output = preview(capture(Path.cwd()), None)
    *_, question, command = map(json.loads, output.splitlines())
    assert question["questions"] == [{"text": text, "options": ["One", "Two"]} for text in prompts]
    assert "Hidden" not in output
    assert command["name"] == "exec_command"
    assert "questions" not in command


def test_prior_answer(rollout: Path) -> None:
    """Show whether the user had already answered when the agent asked again.

    Why: a response can be stored as tool output instead of a user message.
    How: interleave an unrelated tool result with a public and a secret answer.
    Covers: pairing by call and question ID, order, omission of private results.
    Not covered: deciding if the earlier answer still applies.
    """
    questions = [
        {"id": "case", "question": "Which naming convention?"},
        {"id": "token", "question": "Hidden prompt", "isSecret": True},
    ]
    answers = {"case": {"answers": ["Use snake_case."]}, "token": {"answers": ["Hidden answer"]}}
    call = {
        "type": "function_call",
        "name": "request_user_input",
        "arguments": json.dumps({"questions": questions}),
        "call_id": "ask",
    }
    result = {"type": "function_call_output", "output": json.dumps({"answers": answers})}
    with rollout.open("a") as stream:
        for payload in (call, {**result, "call_id": "other"}, {**result, "call_id": "ask"}):
            stream.write(json.dumps({"type": "response_item", "payload": payload}) + "\n")
        stream.write(event("agent_message", message="What case for the filenames?"))

    output = preview(capture(Path.cwd()), None)
    *_, question, answer, repeated = map(json.loads, output.splitlines())
    assert question["questions"] == [{"id": "case", "text": "Which naming convention?"}]
    assert (answer["event"], answer["text"], answer["question_id"]) == (
        "user",
        "Use snake_case.",
        "case",
    )
    assert repeated["text"] == "What case for the filenames?"
    assert "Hidden" not in output
    assert output.count("Use snake_case.") == 1


def test_boundaries(rollout: Path) -> None:
    """A review ends at the last complete record at capture, even after resume.

    Why: later instructions could change the reviewer's conclusion.
    How: add an acknowledgement, a new turn and a partial write to one file.
    Covers: two independent boundaries, a competing session and read-only access.
    Not covered: agent selection of a trigger.
    """
    other = str(uuid4())
    rollout.with_name(rollout.name.replace(SESSION, other)).write_text(
        rollout.read_text().replace(SESSION, other).replace("Remove", "Keep")
    )
    with rollout.open("a") as stream:
        stream.write(event("agent_message", message="Acknowledged."))
    first = capture(Path.cwd())

    # Resumption appends data. The last line is still being written.
    with rollout.open("a") as stream:
        stream.write(event("task_complete") + event("task_started"))
        stream.write(event("user_message", message="Check the appendix."))
        stream.write(event("agent_message", message="Verified.") + '{"type":')
    original = rollout.read_bytes()
    second = capture(Path.cwd())
    _, *records = map(json.loads, preview(first, None).splitlines())
    assert [r["text"] for r in records] == [
        "Keep names private.",
        "A named draft.",
        "Remove that name.",
        "Acknowledged.",
    ]
    assert [r["record"] for r in records] == [1, 2, 3, 4]
    assert json.loads(preview(second, None).splitlines()[-1])["text"] == "Verified."
    assert rollout.read_bytes() == original


@pytest.mark.parametrize("change", ["edit", "truncate", "move"])
def test_missing_evidence(rollout: Path, change: str) -> None:
    """An unavailable prefix cannot silently yield another review.

    Why: a replacement transcript might still look plausible.
    How: alter a byte, truncate or move the file while retaining a valid copy.
    Covers: explicit errors without a fallback search.
    Not covered: appended data, covered by test_boundaries.
    """
    mark = capture(Path.cwd())
    copy = rollout.with_name("copy.jsonl")
    copy.write_bytes(rollout.read_bytes())
    if change == "move":
        rollout.unlink()
    elif change == "edit":
        rollout.write_text(rollout.read_text().replace("Keep", "Show"))
    else:
        rollout.write_bytes(rollout.read_bytes()[:-1])
    with pytest.raises(ReviewError, match="missing" if change == "move" else "changed"):
        preview(mark, None)


@pytest.mark.parametrize("case", ["duplicate", "id", "project", "complete", "new", "disabled"])
def test_no_reliable_match(rollout: Path, case: str) -> None:
    """Only an active, unambiguous session with history qualifies.

    Why: a stale or foreign transcript would expose the wrong conversation.
    How: invalidate one condition in an otherwise usable session.
    Covers: ambiguity, incorrect metadata, inactive turns and history opt-out.
    Not covered: CLI handling of absent files or tools.
    """
    match case:
        case "duplicate":
            rollout.with_name(f"rollout-copy-{SESSION}.jsonl").write_bytes(rollout.read_bytes())
        case "id":
            rollout.write_text(rollout.read_text().replace(SESSION, str(uuid4())))
        case "project":
            rollout.write_text(rollout.read_text().replace(str(Path.cwd()), "/elsewhere"))
        case "complete" | "new":
            with rollout.open("a") as stream:
                stream.write(event("task_complete" if case == "complete" else "task_started"))
        case "disabled":
            Path(".codex").mkdir()
            Path(".codex/config.toml").write_text('history.persistence = "none"')
    with pytest.raises(ValueError, match=r"^$"):
        capture(Path.cwd())
