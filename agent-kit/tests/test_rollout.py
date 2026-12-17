"""Check Codex identity and fixed evidence using a synthetic rollout. No live agent."""

import json
from pathlib import Path
from uuid import uuid4

import pytest
from conftest import SESSION, event

from tailor import ReviewError
from tailor.rollout import capture, preview


def test_boundaries(rollout: Path) -> None:
    """A review ends at the correction even after resume.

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
    first = capture(Path.cwd(), "correction")

    # Resumption appends data. The last line is still being written.
    with rollout.open("a") as stream:
        stream.write(event("task_complete") + event("task_started"))
        stream.write(event("user_message", message="Check the appendix."))
        stream.write(event("agent_message", message="Verified.") + '{"type":')
    original = rollout.read_bytes()
    second = capture(Path.cwd(), "discovery")
    _, *records = map(json.loads, preview(first, None).splitlines())
    assert [r["text"] for r in records] == [
        "Keep names private.",
        "A named draft.",
        "Remove that name.",
    ]
    assert [r["record"] for r in records] == [1, 2, 3]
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
    mark = capture(Path.cwd(), "correction")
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
        capture(Path.cwd(), "correction")
