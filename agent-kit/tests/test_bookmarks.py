"""Exercise the CLI with isolated state and a synthetic Codex session.

No live model chooses the trigger or performs a review here.
"""

import hashlib
import json
import os
import sqlite3
import stat
import subprocess
import sys
from contextlib import closing
from pathlib import Path

import pytest
from conftest import SESSION, event

from tailor.cli import main


@pytest.fixture
def state(tmp_path: Path) -> Path:
    return tmp_path / "state/tailor/bookmarks.sqlite3"


def run(monkeypatch: pytest.MonkeyPatch, *args: str) -> int:
    monkeypatch.setattr(sys, "argv", ["tailor", *args])
    return main()


@pytest.mark.parametrize("kind", ["correction", "discovery", "friction", "decision"])
def test_conversation_context(
    rollout: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], kind: str
) -> None:
    """The same point in a conversation gives one bookmark regardless of the reason.

    Why: the evidence can emerge after the user's last message.
    How: describe a conflict two ways, then append an unrelated follow-up.
    Covers: one ID, the original note and all messages through capture for every kind.
    Not covered: deciding whether the exchange merits a bookmark.
    """
    # The agent spots the conflict while investigating the draft.
    explanation = "The template requires verbatim examples."
    with rollout.open("a") as stream:
        stream.write(event("agent_message", message=explanation))
    note = "The example and privacy requirements conflict."
    assert run(monkeypatch, "bookmark", kind, note) == 0
    assert run(monkeypatch, "bookmark", "friction", "Two rules conflict.") == 0

    # Only the first note should identify this point, even after work continues.
    with rollout.open("a") as stream:
        stream.write(event("agent_message", message="Moving on."))
    assert run(monkeypatch, "pending") == 0
    bookmark = json.loads(capsys.readouterr().out)
    assert (bookmark["kind"], bookmark["observation"]) == (kind, note)
    assert run(monkeypatch, "open", bookmark["id"]) == 0
    _, _, *records = map(json.loads, capsys.readouterr().out.splitlines())
    assert [row["text"] for row in records] == [
        "Keep names private.",
        "A named draft.",
        "Remove that name.",
        explanation,
    ]


def test_each_choice(
    rollout: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Each choice gets its own ID, including choices between transcript writes.

    Why: a single turn can contain several small decisions and assumptions.
    How: mark twelve choices, retry each, then make the same choice in a new context.
    Covers: one entry per choice, silent retries and the exact evidence for each point.
    Not covered: whether a model reports every decision.
    """
    choices = [("decision", f"Chose the name for field {i}.") for i in range(11)]
    choices.append(("assumption", "Assumed a missing field is empty."))
    for kind, note in choices:
        for _ in range(2):
            assert run(monkeypatch, "bookmark", kind, note) == 0
    with rollout.open("a") as stream:
        stream.write(event("agent_message", message="Next schema."))
    assert run(monkeypatch, "bookmark", *choices[0]) == 0
    assert capsys.readouterr() == ("", "")

    # All original IDs retain the earlier conversation. Only the last sees the new schema.
    assert run(monkeypatch, "pending") == 0
    marks = list(map(json.loads, capsys.readouterr().out.splitlines()))
    assert [(m["kind"], m["observation"]) for m in marks] == [*choices, choices[0]]
    assert len({m["id"] for m in marks}) == 13
    for i, mark in enumerate(marks):
        assert run(monkeypatch, "open", mark["id"]) == 0
        assert ("Next schema." in capsys.readouterr().out) == (i == 12)


def test_preserve_old_inspections(
    rollout: Path, state: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Upgrading a store preserves the original ID, evidence and inspection.

    Why: earlier stores prevented reuse of a decision note even in a later turn.
    How: seed the old schema with a resolved bookmark, then repeat the decision.
    Covers: an old ID still opens, the newer occasion is pending under a different ID.
    Not covered: concurrent upgrades.
    """
    state.parent.mkdir(mode=0o700, parents=True)
    state.touch(mode=0o600)
    data = rollout.read_bytes()
    with closing(sqlite3.connect(state)) as db, db:
        db.executescript("""
            CREATE TABLE bookmarks (
                id TEXT PRIMARY KEY, created TEXT, project TEXT, source TEXT, session TEXT,
                kind TEXT, observation TEXT, path TEXT, end INTEGER, sha256 TEXT,
                UNIQUE(session, kind, observation COLLATE NOCASE)
            );
            CREATE TABLE inspections (
                id TEXT PRIMARY KEY REFERENCES bookmarks(id),
                resolved TEXT, finding TEXT, reason TEXT, method TEXT
            );
        """)
        db.execute(
            "INSERT INTO bookmarks VALUES ('old','then',?,'codex',?,'decision','Use roles',?,?,?)",
            (str(Path.cwd()), SESSION, str(rollout), len(data), hashlib.sha256(data).hexdigest()),
        )
        db.execute("INSERT INTO inspections VALUES ('old','then','Keep','Privacy','inspection')")

    # A new report can call for the same choice.
    with rollout.open("a") as stream:
        stream.write(event("agent_message", message="New report."))
    assert run(monkeypatch, "bookmark", "decision", "Use roles") == 0
    assert run(monkeypatch, "open", "old") == 0
    output = capsys.readouterr().out
    assert "New report." not in output
    assert json.loads(output.splitlines()[0])["bookmark"]["reason"] == "Privacy"
    assert run(monkeypatch, "pending") == 0
    mark = json.loads(capsys.readouterr().out)
    assert mark["id"] != "old"
    assert mark["observation"] == "Use roles"


def test_lifecycle(
    rollout: Path, state: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """An inspection closes one observation and remains available.

    Why: an agent can repeat itself, resume, or lose access to its rollout.
    How: capture twice, start another turn, inspect one bookmark, then move the file.
    Covers: distinct boundaries, metadata privacy, retry safety and retained findings.
    Not covered: human judgement of the finding.
    """
    note = "A private name was included."
    for observation in (note, "The draft contained a name."):
        assert run(monkeypatch, "bookmark", "correction", observation) == 0
    with rollout.open("a") as stream:
        stream.write(event("task_complete") + event("task_started"))
        stream.write(event("user_message", message="Distinctive follow-up."))
    assert run(monkeypatch, "bookmark", "correction", note) == 0
    assert run(monkeypatch, "bookmark", "decision", "The audience changed.") == 0
    assert capsys.readouterr() == ("", "")

    # A later process only needs the metadata to list pending work.
    monkeypatch.delenv("CODEX_THREAD_ID")
    assert stat.S_IMODE(state.parent.stat().st_mode) == 0o700
    assert stat.S_IMODE(state.stat().st_mode) == 0o600
    assert b"Keep names private." not in state.read_bytes()
    assert run(monkeypatch, "pending") == 0
    output = capsys.readouterr().out
    assert "Distinctive" not in output
    first, second = map(json.loads, output.splitlines())
    assert first["project"] == str(Path.cwd())
    assert (first["session"], first["source"], first["observation"]) == (SESSION, "codex", note)
    assert second["kind"] == "decision"

    # The earlier review cannot see the later turn.
    identifier = first["id"]
    assert run(monkeypatch, "open", identifier) == 0
    original = capsys.readouterr().out
    assert "Distinctive" not in original
    assert json.loads(original.splitlines()[-1])["text"] == "Remove that name."
    assert run(monkeypatch, "open", second["id"]) == 0
    assert "Distinctive" in capsys.readouterr().out

    # Repeating a resolution cannot replace the first inspection.
    args = ("resolve", identifier, "--finding", "Keep", "--reason")
    assert run(monkeypatch, *args, "Rule covers it") == 0
    assert run(monkeypatch, *args, "Rule covers it") == 0
    assert run(monkeypatch, *args, "Other") == 1
    assert "already" in capsys.readouterr().err
    rollout.unlink()
    assert run(monkeypatch, "pending") == 0
    assert json.loads(capsys.readouterr().out) == second
    assert run(monkeypatch, "open", identifier) == 1
    history, error = capsys.readouterr()
    assert "missing" in error
    result = json.loads(history)["bookmark"]
    assert (result["finding"], result["reason"], result["method"]) == (
        "Keep",
        "Rule covers it",
        "inspection",
    )


@pytest.mark.parametrize(
    "case", ["absent", "ephemeral", "disabled", "unsafe", "busy", "inside", "link"]
)
def test_skip_capture(
    rollout: Path,
    state: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    case: str,
) -> None:
    """No usable session or secure storage means a silent no-op.

    Why: the original task must continue without asking for broader permissions.
    How: remove identity or history, or provide an unusable state location.
    Covers: no output, success status and no bookmark in the checkout or state.
    Not covered: model behaviour when the executable itself is missing.
    """
    match case:
        case "absent":
            monkeypatch.delenv("CODEX_THREAD_ID")
        case "ephemeral":
            rollout.unlink()
        case "disabled":
            (rollout.parents[4] / "config.toml").write_text('[history]\npersistence="none"')
        case "unsafe":
            state.parent.mkdir(parents=True)
            state.parent.chmod(0o755)
        case "busy":
            state.parent.parent.write_text("unavailable")
        case "inside":
            monkeypatch.setenv("XDG_STATE_HOME", str(Path.cwd()))
        case "link":
            state.parent.parent.mkdir()
            state.parent.symlink_to(Path.cwd())
    assert run(monkeypatch, "bookmark", "friction", "Instructions disagree.") == 0
    assert capsys.readouterr() == ("", "")
    assert not state.exists()
    assert list(Path.cwd().iterdir()) == [Path.cwd() / ".git"]


def test_invalid_evidence(
    rollout: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """An edited transcript cannot be presented or marked inspected.

    Why: the reviewer needs the same evidence that prompted the observation.
    How: replace the original bytes with unrelated text before review.
    Covers: the command fails, leaves the item pending and hides the replacement.
    Not covered: loss of a file after resolution, covered in test_lifecycle.
    """
    assert run(monkeypatch, "bookmark", "discovery", "Confirmed the limit.") == 0
    assert run(monkeypatch, "pending") == 0
    metadata = capsys.readouterr().out
    identifier = json.loads(metadata)["id"]
    rollout.write_text("unrelated")
    assert run(monkeypatch, "open", identifier) == 1
    preview, error = capsys.readouterr()
    assert "changed" in error
    assert "unrelated" not in preview
    assert run(monkeypatch, "resolve", identifier, "--finding", "Keep", "--reason", "OK") == 1
    assert run(monkeypatch, "pending") == 0
    assert capsys.readouterr().out == metadata


def test_list_from_home(
    rollout: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A user can return to their pending work from their home directory.

    Why: outside Git, the current directory can contain the default state path.
    How: use the default location, then leave the project before listing.
    Covers: state remains available without a current session or checkout.
    Not covered: a home directory that is itself a checkout.
    """
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("XDG_STATE_HOME")
    assert run(monkeypatch, "bookmark", "friction", "Two instructions conflict.") == 0
    monkeypatch.chdir(tmp_path)
    assert run(monkeypatch, "pending") == 0
    assert json.loads(capsys.readouterr().out)["kind"] == "friction"


def test_nonblocking_config(rollout: Path, state: Path) -> None:
    """An unreadable project configuration cannot stall the task.

    Why: opening a named pipe normally waits for a writer.
    How: start a separate CLI process with a pipe in place of config.toml.
    Covers: bounded execution, silent success and no persisted bookmark.
    Not covered: slow regular files on network storage.
    """
    Path(".codex").mkdir()
    os.mkfifo(".codex/config.toml")
    command = [sys.executable, "-m", "tailor.cli", "bookmark", "correction", "A name appeared."]
    result = subprocess.run(  # noqa: S603  # fixed arguments to the test interpreter, no shell
        command, timeout=5, capture_output=True, check=True
    )
    assert (result.stdout, result.stderr) == (b"", b"")
    assert not state.exists()


def test_global_ratings(
    rollout: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], state: Path
) -> None:
    """Explicit ratings reorder related choices even in another project.

    Why: an inspection says nothing about how useful a bookmark was.
    How: rate two examples, add three other choices and reverse both ratings.
    Covers: ranking without transcripts, recoverable dismissal, and original order after clear.
    Not covered: whether wording similarity predicts a particular user's interests.
    """

    def listing(command: str = "pending") -> list[str]:
        assert run(monkeypatch, command) == 0
        return [json.loads(line)["id"] for line in capsys.readouterr().out.splitlines()]

    for label in ["Retry interval", "Header colour"]:
        assert run(monkeypatch, "bookmark", "decision", label) == 0
    keep, skip = listing()
    assert run(monkeypatch, "feedback", keep, "useful") == 0
    assert run(monkeypatch, "feedback", skip, "dismiss") == 0
    with closing(sqlite3.connect(state)) as db, db:
        db.execute("UPDATE bookmarks SET project='elsewhere'")
    for label in ["Header background colour", "Database storage", "Retry interval length"]:
        assert run(monkeypatch, "bookmark", "decision", label) == 0
    assert listing("dismissed") == [skip]
    assert run(monkeypatch, "open", skip) == 0
    assert "Keep names private." in capsys.readouterr().out
    rollout.unlink()
    with closing(sqlite3.connect(state)) as db:
        lower, neutral, higher = [
            r[0]
            for r in db.execute("SELECT id FROM bookmarks WHERE project!='elsewhere' ORDER BY id")
        ]
    assert listing() == [keep, higher, neutral, lower]
    for example in [keep, skip]:
        assert run(monkeypatch, "feedback", example, "clear") == 0
    assert listing() == [keep, skip, lower, neutral, higher]
    assert listing("dismissed") == []
    assert run(monkeypatch, "feedback", "missing", "useful") == 1
