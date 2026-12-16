"""Evidence for a single turn. Keep tool payloads and skill bodies off disk."""

import hashlib
import os
import re
import stat
from contextlib import ExitStack
from dataclasses import dataclass

from claude_agent_sdk import (
    AssistantMessage,
    ResultMessage,
    ToolResultBlock,
    ToolUseBlock,
    UserMessage,
)

from petai.history import Transcript, project_root
from petai.redaction import redact
from petai.subscription import ChatError


@dataclass(frozen=True)
class Skill:
    name: str
    sha256: str
    text: str


def load_skill(name: str) -> Skill:
    source = read_skill(name)
    return Skill(source.name, source.sha256, redact(source.text))


def read_skill(name: str) -> Skill:
    if not re.fullmatch("[a-z0-9][a-z0-9-]{0,63}", name):
        message = "Use a project skill name, not a path."
        raise ChatError(message)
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
                    raise ChatError(invalid)
                content = stream.read(65537)
                if len(content) > 65536 or not content.strip():
                    raise ChatError(invalid)
                return Skill(name, hashlib.sha256(content).hexdigest(), content.decode())
    except (OSError, UnicodeError) as exc:
        raise ChatError(invalid) from exc


def label(value: object) -> str | None:
    if isinstance(value, str) and re.fullmatch(r"[a-zA-Z0-9_.:-]{1,128}", value):
        return redact(value)
    return None


def reference(value: object) -> str | None:
    if isinstance(value, str) and value:
        return hashlib.sha256(value.encode()).hexdigest()
    return None


@dataclass(frozen=True)
class TurnTrace:
    log: Transcript
    turn: int

    def supplied(self, skill: Skill) -> None:
        self.log.record(
            "skill", turn=self.turn, name=skill.name, sha256=skill.sha256, status="supplied"
        )

    def observe(self, frame: object) -> None:
        if isinstance(frame, (AssistantMessage, UserMessage)) and isinstance(frame.content, list):
            for block in frame.content:
                if isinstance(block, ToolUseBlock):
                    self.request(block)
                elif isinstance(block, ToolResultBlock):
                    self.log.record(
                        "tool_result",
                        turn=self.turn,
                        call=reference(block.tool_use_id),
                        status="error" if block.is_error is True else "returned",
                    )
        elif isinstance(frame, ResultMessage):
            for denied in frame.permission_denials or []:
                if isinstance(denied, dict):
                    self.log.record(
                        "tool_result",
                        turn=self.turn,
                        call=reference(denied.get("tool_use_id")),
                        name=label(denied.get("tool_name")),
                        status="denied",
                    )

    def request(self, block: ToolUseBlock) -> None:
        call = reference(block.id)
        self.log.record("tool_request", turn=self.turn, call=call, name=label(block.name))
        if block.name == "Skill":
            # SDK requests do not establish which revision, if any, was loaded.
            self.log.record(
                "skill",
                turn=self.turn,
                call=call,
                name=label(block.input.get("skill")),
                sha256=None,
                status="requested",
            )
