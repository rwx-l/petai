"""Evidence for a single turn. Keep tool payloads and skill bodies off disk."""

import hashlib
import re
from dataclasses import dataclass

from claude_agent_sdk import (
    AssistantMessage,
    ResultMessage,
    ToolResultBlock,
    ToolUseBlock,
    UserMessage,
)
from skills_tailor.project import Skill, read_skill

from petai.history import Transcript
from petai.redaction import redact


def load_skill(name: str) -> Skill:
    source = read_skill(name)
    return Skill(source.name, source.sha256, redact(source.text))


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
