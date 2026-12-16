"""Local JSON Lines transcripts. Only the creating process writes a conversation."""

import hashlib
import json
import os
import re
import stat
from collections.abc import Generator, Iterator
from contextlib import ExitStack, contextmanager, suppress
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import TextIO
from uuid import uuid7

from claude_agent_sdk import __version__

from petai.redaction import redact
from petai.subscription import ChatError

_ID = re.compile("[0-9a-f]{32}")


def project_root() -> Path:
    here = Path.cwd().resolve()
    for path in (here, *here.parents):
        if (path / ".git").exists():
            return path
    return here


def project_id() -> str:
    return hashlib.sha256(os.fsencode(project_root())).hexdigest()


def directory() -> Path:
    state = Path(os.environ.get("XDG_STATE_HOME", ""))
    if not state.is_absolute():
        state = Path.home() / ".local" / "state"
    return state / "petai" / "conversations" / project_id()


def check_private(info: os.stat_result, mode: int) -> None:
    if info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != mode:
        message = "Unsafe conversation history. Check ownership and permissions."
        raise ChatError(message)


@contextmanager
def storage(*, create: bool) -> Generator[int]:
    path = directory()
    try:
        if create:
            path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        flags = os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY
        with ExitStack() as stack:
            parent = os.open(path.parent, flags)
            stack.callback(os.close, parent)
            check_private(os.fstat(parent), 0o700)
            if create:
                with suppress(FileExistsError):
                    os.mkdir(path.name, 0o700, dir_fd=parent)
            fd = os.open(path.name, flags, dir_fd=parent)
            stack.callback(os.close, fd)
            check_private(os.fstat(fd), 0o700)
            yield fd
    except OSError as exc:
        message = "Cannot access Petai conversation storage. Check the state directory."
        raise ChatError(message) from exc


@dataclass(frozen=True)
class Transcript:
    id: str
    stream: TextIO

    def record(self, event: str, **fields: object) -> None:
        row = {"event": event, "at": datetime.now(UTC).isoformat(), **fields}
        try:
            self.stream.write(json.dumps(row, ensure_ascii=True) + "\n")
            self.stream.flush()
            os.fsync(self.stream.fileno())
        except OSError as exc:
            message = "Could not save the conversation. Session closed."
            raise ChatError(message) from exc

    def user(self, turn: int, prompt: str) -> None:
        self.record("user", turn=turn, text=redact(prompt))

    def assistant(
        self, turn: int, reply: str, status: str, model: str | None, usage: dict[str, int]
    ) -> None:
        self.record(
            "assistant", turn=turn, text=redact(reply), status=status, model=model, usage=usage
        )


@contextmanager
def new_transcript() -> Generator[Transcript]:
    identifier = uuid7().hex
    with ExitStack() as stack:
        with storage(create=True) as folder:
            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_APPEND | os.O_NOFOLLOW
            fd = os.open(f"{identifier}.jsonl", flags, 0o600, dir_fd=folder)
            stream = stack.enter_context(os.fdopen(fd, "a"))
            log = Transcript(identifier, stream)
            log.record(
                "start",
                schema=1,
                id=identifier,
                project=project_id(),
                provider="claude",
                sdk=__version__,
            )
            os.fsync(folder)
        yield log


def history(identifier: str | None) -> Iterator[str]:
    if identifier is not None and not _ID.fullmatch(identifier):
        message = "Use the full conversation ID from petai history."
        raise ChatError(message)
    if identifier is None and not directory().exists():
        return
    with storage(create=False) as folder:
        if identifier is None:
            with os.scandir(folder) as entries:
                names = [entry.name for entry in entries if entry.is_file(follow_symlinks=False)]
            for name in sorted(names, reverse=True):
                stem = name.removesuffix(".jsonl")
                if stem != name and _ID.fullmatch(stem):
                    yield stem
            return

        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        fd = os.open(f"{identifier}.jsonl", flags, dir_fd=folder)
        with os.fdopen(fd, "r") as stream:
            info = os.fstat(fd)
            check_private(info, 0o600)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                message = "Expected a private conversation file."
                raise ChatError(message)
            for line in stream:
                if not line.endswith("\n"):
                    message = "Incomplete final record. Earlier records are still available."
                    raise ChatError(message)
                # Re-encode even manually edited records before displaying terminal output.
                try:
                    yield json.dumps(json.loads(line), ensure_ascii=True)
                except ValueError as exc:
                    message = "Invalid conversation record."
                    raise ChatError(message) from exc
