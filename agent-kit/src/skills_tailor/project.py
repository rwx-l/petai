"""Read the exact revision of a named project skill for comparison with a transcript."""

import hashlib
import os
import re
import stat
from contextlib import ExitStack
from dataclasses import dataclass
from pathlib import Path

from skills_tailor import ReviewError


def project_root() -> Path:
    here = Path.cwd().resolve()
    for path in (here, *here.parents):
        if (path / ".git").exists():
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
            folder = os.open(project_root(), flags)
            stack.callback(os.close, folder)
            for part in (".agents", "skills", name):
                folder = os.open(part, flags, dir_fd=folder)
                stack.callback(os.close, folder)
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
