"""Conversation files under a disposable home, with no SDK process.

Setup: create real directories and inspect bytes while the writer is open.
Not tested here: filesystem durability after loss of power or provider output.
"""

import hashlib
import json
import stat
from datetime import UTC, datetime
from pathlib import Path

import pytest
from tailor import automatic
from tailor.review import Row

from petai.history import directory, history, new_transcript
from petai.subscription import ChatError


def test_transcript(isolated: Path) -> None:
    """A reader sees private, ordered records before the writer closes.

    Why: an unexpected exit should preserve completed messages for review.
    How: read the first file mid-session, then start a separate session.
    Covers: permissions, schema, UTC, escaping, literal text and ID ordering.
    Not covered: concurrent writers to the same ID, which Petai never opens.
    """
    assert list(history(None)) == []
    assert not directory().exists()
    with new_transcript() as log:
        log.user(1, "first [[private:example]]")
        log.assistant(1, "two\nlines\x1b", "completed", None, {})
        # The file and directory grant no permissions to other users.
        path = (
            isolated
            / ".local/state/petai/conversations"
            / hashlib.sha256(bytes(isolated)).hexdigest()
            / f"{log.id}.jsonl"
        )
        assert stat.S_IMODE(path.parent.stat().st_mode) == 0o700
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
        assert "[[private:example]]" in path.read_text()
        assert list(history(log.id)) == path.read_text().splitlines()
        start, user, assistant = map(json.loads, history(log.id))
        assert (start["schema"], start["id"], start["provider"]) == (1, log.id, "claude")
        assert datetime.fromisoformat(user["at"]).tzinfo == UTC
        assert user["text"] == "first [[private:example]]"
        assert assistant["text"] == "two\nlines\x1b"
    with new_transcript() as other:
        assert list(history(None)) == [other.id, log.id]


def test_incomplete_tail(isolated: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A torn final record leaves the complete prefix readable.

    Why: a crash mid-write must not appear to have completed the last turn.
    How: append an incomplete line after a user message in a custom state home.
    Covers: complete prefix, explicit error and no silent file repair.
    Not covered: actual crashes or disk exhaustion.
    """
    monkeypatch.setenv("XDG_STATE_HOME", str(isolated / "state"))
    with new_transcript() as log:
        log.user(1, "question")
    path = (
        isolated
        / "state/petai/conversations"
        / hashlib.sha256(bytes(isolated)).hexdigest()
        / f"{log.id}.jsonl"
    )
    with path.open("a") as stream:
        stream.write('{"event":')
    rows = history(log.id)
    assert json.loads(next(rows))["event"] == "start"
    assert json.loads(next(rows))["text"] == "question"
    with pytest.raises(ChatError, match="Incomplete"):
        next(rows)
    assert path.read_text().endswith('{"event":')


def test_untrusted_paths(isolated: Path) -> None:
    """Reading history cannot select an arbitrary path or follow a link.

    Why: a crafted identifier or substituted file could disclose unrelated data.
    How: try traversal, loosen the file mode and replace the file with a symlink.
    Covers: malformed ID, mode and symlink rejection before reading any text.
    Not covered: a malicious process with the same user ID.
    """
    with new_transcript() as log:
        path = directory() / f"{log.id}.jsonl"
    with pytest.raises(ChatError, match="conversation ID"):
        list(history("../" + log.id))
    path.chmod(0o640)
    with pytest.raises(ChatError, match="Unsafe"):
        list(history(log.id))
    target = path.rename(isolated / "other")
    path.symlink_to(target)
    with pytest.raises(ChatError, match="storage"):
        list(history(log.id))
    assert list(history(None)) == []


@pytest.mark.parametrize("in_home", [True, False])
def test_project_scope(isolated: Path, monkeypatch: pytest.MonkeyPatch, in_home: bool) -> None:
    """History follows a worktree, including linked worktrees with a .git file.

    Why: a different project must not be offered the operator's earlier conversation.
    How: create two worktrees, open a log from a subdirectory and then change roots.
    Covers: sharing within one root and rejecting a known ID from another project.
    Not covered: moving the worktree or replacing the directory at the same path.
    """
    root = isolated if in_home else isolated / "project"
    (root / ".git").mkdir(parents=True)
    if in_home:
        # An empty HOME/.git can also be an environment placeholder.
        (root / ".git/HEAD").write_text("ref: refs/heads/main\n")
    monkeypatch.chdir(root)
    with new_transcript() as log:
        log.user(1, "first project")
    subdir = root / "app"
    subdir.mkdir()
    monkeypatch.chdir(subdir)
    assert list(history(None)) == [log.id]
    (subdir / ".git").touch()
    with new_transcript() as other:
        assert list(history(None)) == [other.id]
        with pytest.raises(ChatError, match="storage"):
            list(history(log.id))


def test_single_writer(isolated: Path) -> None:
    """A second writer is refused while readers can inspect the same log.

    Why: two sessions appending turn numbers would corrupt later replay.
    How: try reopening an active chat, then reopen after the first close.
    Covers: writer exclusion, concurrent reads and release at close.
    Not covered: storage without local flock support.
    """
    with new_transcript() as log:
        with pytest.raises(ChatError, match="already open"), new_transcript(log.id):
            pytest.fail("concurrent writer")
        assert len(list(history(log.id))) == 1
    with new_transcript(log.id) as resumed:
        assert resumed.id == log.id


@pytest.mark.parametrize("damage", ["truncated", "wrong-project", "wrong-turn", "oversize"])
def test_refuse_bad_history(damage: str, isolated: Path) -> None:
    """Invalid or oversized context is rejected without writing anything.

    Why: resumption must never silently invent continuity or repair a file in place.
    How: damage a real transcript or exceed the context bound.
    Covers: project identity, format, numbering, size and unchanged bytes.
    Not covered: deliberate tampering by a user able to rewrite valid messages.
    """
    with new_transcript() as log:
        log.user(1, "x" * 65536 if damage == "oversize" else "one")
        log.assistant(1, "reply", "completed", None, {})
    path = directory() / f"{log.id}.jsonl"
    text = path.read_text()
    if damage == "truncated":
        text = text[:-1]
    elif damage == "wrong-project":
        text = text.replace('"project": "', '"project": "other')
    elif damage == "wrong-turn":
        text = text.replace('"turn": 1', '"turn": 2')
    path.write_text(text)
    with pytest.raises(ChatError), new_transcript(log.id):
        pytest.fail("invalid transcript accepted")
    assert path.read_text() == text


def test_tailor_after_save(isolated: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Only a completed, saved reply can start an enabled Tailor review.

    Why: a failure in optional capture must leave the operator's chat usable.
    How: substitute the submission boundary, then resume after enabling capture.
    Covers: opt-in, verbatim saved context, interrupted output and worker failure.
    Not covered: a real reviewer or model account.
    """
    calls: list[list[Row]] = []

    def submit(project: Path, source: str, session: str, rows: list[Row]) -> None:
        assert (project, source, session) == (isolated, "petai", log.id)
        calls.append(rows)
        raise OSError

    monkeypatch.setattr(automatic, "submit", submit)
    with new_transcript() as log:
        log.user(1, "Use UTC. [[private:literal]]")
        log.assistant(1, "Understood.", "completed", None, {})
    assert calls == []
    automatic.configure(True)
    with new_transcript(log.id) as resumed:
        resumed.user(2, "Try it.")
        resumed.assistant(2, "Hidden", "interrupted", None, {})
        assert calls == []
        resumed.user(3, "Again.")
        resumed.assistant(3, "Which timezone?", "completed", None, {})
    assert len(calls) == 1
    assert "Hidden" not in json.dumps(calls)
    assert calls[0][0]["text"] == "Use UTC. [[private:literal]]"
    assert calls[0][-1]["text"] == "Which timezone?"
    assert json.loads(list(history(log.id))[-1])["status"] == "completed"


def test_history_paths(isolated: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A project keeps its history through aliases and branch changes but not moves.

    Why: history should be predictable even when two checkouts have the same name.
    How: save one chat, switch the branch marker, follow a link and rename the folder.
    Covers: resolved paths, branch independence and reuse of the original path.
    Not covered: concurrent moves during a chat.
    """
    # A branch change keeps the worktree in place.
    root = isolated / "shop"
    (root / ".git").mkdir(parents=True)
    head = root / ".git/HEAD"
    head.write_text("ref: refs/heads/main\n")
    monkeypatch.chdir(root)
    with new_transcript() as log:
        log.user(1, "question")
    head.write_text("ref: refs/heads/feature\n")
    assert list(history(None)) == [log.id]

    # Aliases resolve to the same folder.
    alias = isolated / "alias"
    alias.symlink_to(root)
    monkeypatch.chdir(alias)
    assert list(history(None)) == [log.id]

    # Moving the checkout leaves the file behind under its original project ID.
    moved = root.rename(isolated / "shop-fix")
    monkeypatch.chdir(moved)
    assert list(history(None)) == []
    (root / ".git").mkdir(parents=True)
    monkeypatch.chdir(root)
    assert list(history(None)) == [log.id]


def test_outside_git(isolated: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Outside a checkout, a child directory has its own history.

    Why: unrelated folders should not inherit a parent conversation.
    How: create a chat outside Git and inspect history in a nested folder.
    Covers: separate lists and refusal to open the parent ID from the child.
    Not covered: nested worktrees, exercised in test_project_scope.
    """
    with new_transcript() as log:
        log.user(1, "notes")
    child = isolated / "drafts"
    child.mkdir()
    monkeypatch.chdir(child)
    assert list(history(None)) == []
    with pytest.raises(ChatError, match="storage"):
        list(history(log.id))
