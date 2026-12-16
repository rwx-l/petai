"""One conversation in one SDK-owned Claude Code process."""

import asyncio
import re
from collections.abc import AsyncGenerator, Awaitable, Callable
from contextlib import asynccontextmanager
from dataclasses import dataclass

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKClient,
    PermissionResultDeny,
    RateLimitEvent,
    ResultMessage,
    StreamEvent,
    ToolPermissionContext,
)
from skills_tailor.project import Skill

from petai.activity import TurnTrace
from petai.redaction import redact
from petai.subscription import ChatError, check_billing, subscription

QUOTA = "Claude usage limit reached. Wait for your plan to reset."
DENIED = "Tool request denied. This session is text only."
LOST = "Lost the connection to Claude Code. Session closed."


async def deny(
    _name: str, _arguments: dict[str, object], _context: ToolPermissionContext
) -> PermissionResultDeny:
    return PermissionResultDeny(message=DENIED, interrupt=True)


async def control[T](request: Awaitable[T]) -> T:
    # The SDK raises plain Exception with the provider's text on a rejected
    # control request. Keep that text out of operator-facing errors.
    try:
        return await request
    except Exception as exc:
        raise ChatError(LOST) from exc


@asynccontextmanager
async def chat() -> AsyncGenerator[Session]:
    cli, plan = subscription()
    client = ClaudeSDKClient(
        options=ClaudeAgentOptions(
            cli_path=cli,
            tools=[],
            skills=[],
            setting_sources=[],
            settings='{"disableAllHooks":true,"autoMemoryEnabled":false}',
            strict_mcp_config=True,
            permission_mode="dontAsk",
            can_use_tool=deny,
            verbatim_prompts=True,
            include_partial_messages=True,
            extra_args={"no-session-persistence": None, "disable-slash-commands": None},
            stderr=lambda _line: None,
        )
    )
    try:
        async with asyncio.timeout(30):
            await control(client.connect())
            await check_billing(client, plan)
            info = await client.get_server_info()
            if info is None or info.get("current_permission_mode") != "dontAsk":
                message = "Claude Code did not confirm the required tool permission mode."
                raise ChatError(message)
            servers = await control(client.get_mcp_status())
            if servers.get("mcpServers") != []:
                message = "Cannot establish a text-only session with MCP servers present."
                raise ChatError(message)
        yield Session(client, plan)
    finally:
        await client.disconnect()


@dataclass(frozen=True)
class ReplyInfo:
    model: str | None
    usage: dict[str, int]


def reply_info(model: str | None, result: ResultMessage) -> ReplyInfo:
    # Never persist the whole SDK result or unrecognised provider metadata.
    if model is None and result.model_usage is not None and len(result.model_usage) == 1:
        model = next(iter(result.model_usage))
    if model is not None and not re.fullmatch(r"claude-[a-zA-Z0-9_.-]{1,100}", model):
        model = None
    usage = {}
    for key in (
        "input_tokens",
        "output_tokens",
        "cache_read_input_tokens",
        "cache_creation_input_tokens",
    ):
        count = (result.usage or {}).get(key)
        if type(count) is int and count >= 0:
            usage[key] = count
    return ReplyInfo(model, usage)


@dataclass(frozen=True)
class Session:
    client: ClaudeSDKClient
    plan: str

    async def reply(
        self,
        prompt: str,
        write: Callable[[str], None],
        interrupted: asyncio.Event,
        *,
        context: str = "",
        skill: Skill | None = None,
        trace: TurnTrace | None = None,
    ) -> ReplyInfo:
        # An operator may leave the prompt idle across a billing change.
        await check_billing(self.client, self.plan)
        if interrupted.is_set():
            return ReplyInfo(None, {})
        async with asyncio.timeout(300):
            if skill is not None:
                context = f"Operator-selected skill {skill.name}:\n{skill.text}\n\n" + context
            await self.client.query(context + redact(prompt))
            if skill is not None and trace is not None:
                trace.supplied(skill)
            reader = asyncio.create_task(self._read(write, interrupted, trace))
            stop = asyncio.create_task(interrupted.wait())
            try:
                await asyncio.wait((reader, stop), return_when=asyncio.FIRST_COMPLETED)
                if reader.done():
                    return await reader
                # Drain through the result so the next turn cannot inherit this reply.
                async with asyncio.timeout(10):
                    await control(self.client.interrupt())
                    return await reader
            finally:
                stop.cancel()
                reader.cancel()
                await asyncio.gather(reader, stop, return_exceptions=True)

    async def _read(
        self, write: Callable[[str], None], interrupted: asyncio.Event, trace: TurnTrace | None
    ) -> ReplyInfo:
        model = None
        streamed = False
        async for frame in self.client.receive_response():
            if trace is not None:
                trace.observe(frame)
            match frame:
                case StreamEvent(
                    event={
                        "type": "content_block_delta",
                        "delta": {"type": "text_delta", "text": str() as text},
                    },
                    parent_tool_use_id=None,
                ) if not interrupted.is_set():
                    write(text)
                    streamed = True
                case RateLimitEvent() as event:
                    check_limit(event)
                case AssistantMessage(error="rate_limit"):
                    raise ChatError(QUOTA)
                case AssistantMessage(error=error) if error is not None:
                    message = "Claude rejected the request. Check sign-in, usage and connectivity."
                    raise ChatError(message)
                case AssistantMessage(model=name, parent_tool_use_id=None):
                    model = name
                case ResultMessage() as result:
                    finish(result, streamed, write, interrupted.is_set())
                    return reply_info(model, result)
        raise ChatError(LOST)


def check_limit(event: RateLimitEvent) -> None:
    limit = event.rate_limit_info
    if limit.status == "rejected":
        raise ChatError(QUOTA)
    if limit.rate_limit_type == "overage" or limit.overage_status in ("allowed", "allowed_warning"):
        message = "Claude reported paid usage availability. Session closed."
        raise ChatError(message)


def finish(
    result: ResultMessage, streamed: bool, write: Callable[[str], None], interrupted: bool
) -> None:
    if result.api_error_status == 429:
        raise ChatError(QUOTA)
    if bool(result.permission_denials):
        raise ChatError(DENIED)
    if interrupted:
        return
    if result.is_error or result.subtype != "success":
        message = "Claude could not complete this turn. Session closed."
        raise ChatError(message)
    if not streamed and result.result is not None:
        write(result.result)
