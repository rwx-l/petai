"""Compare project history review methods on synthetic chats. No provider calls."""

import argparse
import json
import sqlite3
from pathlib import Path

from tailor import archive, bookmarks, index, memory, search
from tailor.review import Row

HERE = Path(__file__).parent


def cases() -> list[list[str]]:
    return list[list[str]](json.loads((HERE / "cases.json").read_text()))


def seed(db: sqlite3.Connection) -> None:
    db.row_factory = sqlite3.Row
    bookmarks.initialise(db)
    archive.initialise_archive(db)
    db.execute("CREATE TABLE feedback(id TEXT PRIMARY KEY,rating TEXT)")
    db.commit()
    for i, case in enumerate(cases()):
        project, name, _, request, role, action, outcome, label = case[:8]
        session = f"c{(7 * i + 5) % 16:02}"
        rows: list[Row] = [
            {"event": "user", "text": request},
            {"event": "assistant", "text": "I will check the inputs."},
            {
                "event": "user",
                "text": "Withdraw UTC. Ask for each export." if name == "Calendar" else "Continue.",
            },
            {"event": "assistant", "text": "I checked the project files."},
            {"event": role, "text": action},
            {"event": "assistant", "text": "The build finished."},
            {"event": "user", "text": "Check formatting too."},
            {"event": "assistant", "text": "Formatting checked."},
            {"event": "user", "text": outcome},
        ]
        # Short stable IDs let reviewers cite the same records across fresh runs.
        db.execute("INSERT INTO chats VALUES (?,?,?,?)", (session, project, "codex", session))
        db.commit()
        archive.append(db, project, "codex", session, rows, history=True)
        if label:
            kind = "repeated-question" if role == "question" else "decision"
            db.execute(
                """INSERT INTO bookmarks SELECT ?, '2026', ?, 'codex', ?, ?, ?, ?, 5, digest
                           FROM records WHERE chat=? AND n=5""",
                (
                    "b" + session,
                    project,
                    session,
                    kind,
                    f"{label} (codex 5, 1-{len(action)})",
                    "archive:" + session,
                    session,
                ),
            )
            db.execute("INSERT INTO anchors VALUES (?,0,?,NULL,NULL)", ("b" + session, len(action)))
        db.commit()


def measure(db: sqlite3.Connection) -> None:
    for project in "ABCD":
        info = index.build(db, project)
        if not info["encoder"] or info["encoded"] != info["passages"]:
            message = "Install the local encoder to run the comparison."
            raise RuntimeError(message)
    for i, case in enumerate(cases()):
        project, name = case[:2]
        target = f"c{(7 * i + 5) % 16:02}"
        result: Row = {"skill": name, "chat": target}
        marked = {
            path.removeprefix("archive:")
            for (path,) in db.execute("SELECT path FROM bookmarks WHERE project=?", (project,))
        }
        result["bookmark"] = target in marked
        result["discover"] = len(memory.discover(db, project, 10))
        for mode in ("lexical", "semantic", "hybrid", "exact"):
            query = case[9] if mode == "exact" else case[8]
            hits = search.find(db, project, query, mode=mode, limit=10)
            result[mode] = next((r for r, h in enumerate(hits, 1) if h["chat"] == target), 0)
            if mode == "hybrid":
                visible = {
                    r["n"]
                    for h in hits
                    if h["chat"] == target
                    for r in search.context(db, project, h)
                }
                required = {1, 5, 9}
                if name == "Calendar":
                    required.add(3)
                result["context"] = required <= visible
                opened = {h["chat"] for h in hits}
                verified = {chat: memory.evidence(db, project, chat, None) for chat in opened}
                result["opened"] = len(verified)
                result["verified"] = target in verified
                users = search.find(db, project, query, event="user")
                result["role"] = any(h["chat"] == target for h in users)
                pool = search.find(db, project, query, limit=224)
                shortlist = list(dict.fromkeys(h["chat"] for h in pool))[:10]
                result["shortlist"] = target in shortlist
                result["shortlist_opened"] = len(shortlist)
                result["bookmark_union"] = target in shortlist or target in marked
                broad = search.find(db, project, query, distinct_chats=True)
                distinct = {h["chat"]: memory.evidence(db, project, h["chat"], None) for h in broad}
                result["distinct"] = target in distinct
                result["distinct_opened"] = len(distinct)
                result["rank"] = next(
                    (r for r, chat in enumerate(distinct, 1) if chat == target), 0
                )
                result["lexical_grouped"] = any(
                    h["chat"] == target
                    for h in search.find(db, project, query, mode="lexical", distinct_chats=True)
                )
        print(json.dumps(result))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fixture", type=Path, help="Create a new synthetic SQLite file for offline trials."
    )
    parser.add_argument(
        "--noise", type=int, default=0, help="Repeat each topic in an unrelated assistant log."
    )
    parser.add_argument(
        "--competition",
        action="store_true",
        help="Mix in the other projects' topics as unrelated user questions.",
    )
    args = parser.parse_args()
    if args.fixture:
        args.fixture.touch(exist_ok=False)
    with sqlite3.connect(args.fixture or ":memory:") as db:
        seed(db)
        if args.noise:
            for case in cases():
                rows: list[Row] = [
                    {"event": "assistant", "text": case[8]} for _ in range(args.noise)
                ]
                session = "log-" + case[1]
                db.execute(
                    "INSERT INTO chats VALUES (?,?,?,?)", (session, case[0], "codex", session)
                )
                db.commit()
                archive.append(db, case[0], "codex", session, rows, history=True)
                db.commit()
        if args.competition:
            for project in "ABCD":
                for case in cases():
                    if case[0] != project:
                        archive.append(
                            db,
                            project,
                            "codex",
                            "other-" + case[1],
                            [{"event": "user", "text": case[8]}],
                            history=True,
                        )
                        db.commit()
        measure(db)


if __name__ == "__main__":
    main()
