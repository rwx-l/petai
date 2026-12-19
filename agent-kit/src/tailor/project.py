"""Read the exact revision of a named project skill for comparison with a transcript."""

import hashlib
import os
import re
import stat
from contextlib import ExitStack
from dataclasses import dataclass
from pathlib import Path

from tailor import ReviewError


def checkout(path: Path) -> bool:
    """An empty placeholder in HOME has no Git data and cannot define a worktree."""
    marker = path / ".git"
    try:
        info = marker.lstat()
    except FileNotFoundError:
        return False
    if path == Path.home() and stat.S_ISDIR(info.st_mode):
        return any(marker.iterdir())
    return True


def project_root(directory: Path | None = None) -> Path:
    here = (directory or Path.cwd()).resolve()
    for path in (here, *here.parents):
        if checkout(path):
            return path
    return here


@dataclass(frozen=True)
class Skill:
    name: str
    sha256: str
    text: str


def read_skill(name: str) -> Skill:
    if not re.fullmatch("[a-z0-9][a-z0-9-]{0,63}", name):
        message = "Use a project skill name, not a path."
        raise ReviewError(message)
    invalid = "Expected a readable, regular project SKILL.md of 1 to 65536 UTF-8 bytes."
    try:
        with ExitStack() as stack:
            flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW

            def directory(path: Path | str, parent: int | None = None) -> int:
                descriptor = os.open(path, flags, dir_fd=parent)
                stack.callback(os.close, descriptor)
                return descriptor

            root = directory(project_root())
            base = directory(".agents", root)
            # Recognise the repository's discovery link without following it.
            if stat.S_ISLNK(os.stat("skills", dir_fd=base, follow_symlinks=False).st_mode):
                if os.readlink("skills", dir_fd=base) != "../agent-kit/skills":
                    raise ReviewError(invalid)
                base = directory("agent-kit", root)
            folder = directory(name, directory("skills", base))
            fd = os.open("SKILL.md", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=folder)
            with os.fdopen(fd, "rb") as stream:
                info = os.fstat(fd)
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    raise ReviewError(invalid)
                content = stream.read(65537)
                if len(content) > 65536 or not content.strip():
                    raise ReviewError(invalid)
                return Skill(name, hashlib.sha256(content).hexdigest(), content.decode())
    except (OSError, UnicodeError) as exc:
        raise ReviewError(invalid) from exc
