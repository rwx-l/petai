"""Claude Code subprocess double for SDK tests. Record only synthetic test input."""

import json
import os
import sys
from pathlib import Path


def emit(data: object) -> None:
    sys.stdout.write(json.dumps(data) + "\n")
    sys.stdout.flush()


def respond(request: dict[str, object], data: object) -> None:
    emit(
        {
            "type": "control_response",
            "response": {
                "subtype": "success",
                "request_id": request["request_id"],
                "response": data,
            },
        }
    )


scenario = os.environ.get("SCENARIO", "")
if "auth" in sys.argv:
    assert sys.argv[1:] == ["--setting-sources=", "auth", "status", "--json"]
    status = {
        "loggedIn": True,
        "authMethod": "claude.ai",
        "apiProvider": "firstParty",
        "subscriptionType": "max",
        "email": "private@example.invalid",
    }
    status.update(json.loads(os.environ.get("STATUS", "{}")))
    emit(status)
    sys.exit(0)

account = {"apiProvider": "firstParty", "subscriptionType": "Claude Max"}
usage: dict[str, object] = {
    "subscription_type": "max",
    "rate_limits_available": True,
    "rate_limits": {"extra_usage": {"is_enabled": False}},
}
if scenario == "helper":
    account["apiKeySource"] = "apiKeyHelper"
elif scenario == "token":
    account["tokenSource"] = "ANTHROPIC_AUTH_TOKEN"
elif scenario == "gateway":
    account["apiProvider"] = "gateway"
elif scenario == "other-plan":
    usage["subscription_type"] = "pro"
elif scenario == "unknown":
    usage["rate_limits"] = None
elif scenario == "ambiguous":
    usage["rate_limits"] = {"extra_usage": {"is_enabled": 0}}
elif scenario == "paid":
    usage["rate_limits"] = {"extra_usage": {"is_enabled": True}}


def delta(text: str) -> None:
    emit(
        {
            "type": "stream_event",
            "session_id": "test",
            "uuid": "stream",
            "event": {"type": "content_block_delta", "delta": {"type": "text_delta", "text": text}},
        }
    )


def result(**fields: object) -> None:
    emit(
        {
            "type": "result",
            "session_id": "test",
            "subtype": "success",
            "duration_ms": 1,
            "duration_api_ms": 1,
            "is_error": False,
            "num_turns": 1,
            **fields,
        }
    )


def answer(frame: dict[str, object]) -> None:
    message = frame["message"]
    assert isinstance(message, dict)
    with Path("prompts").open("a") as log:
        log.write(message["content"] + "\n")
    assert frame["client_composed"] is True
    match scenario:
        case "activity":
            emit(
                {
                    "type": "assistant",
                    "message": {
                        "model": "claude-test",
                        "content": [
                            {
                                "type": "tool_use",
                                "name": "Skill",
                                "id": "raw-id",
                                "input": {"skill": "test-skill", "args": "private input"},
                            },
                        ],
                    },
                }
            )
            emit(
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": [
                            {
                                "type": "tool_result",
                                "tool_use_id": "raw-id",
                                "content": "private output",
                                "is_error": True,
                            },
                        ],
                    },
                }
            )
            result(result="done")
        case "filtered":
            delta("use sk-an")
            delta("t-synthetic")
            emit(
                {
                    "type": "assistant",
                    "message": {
                        "model": "claude-test",
                        "content": [{"type": "text", "text": "use sk-ant-synthetic"}],
                    },
                }
            )
            result(
                result="use sk-ant-synthetic",
                usage={"input_tokens": 12, "output_tokens": 3, "private": "private diagnostic"},
            )
        case "fallback":
            result(result="token=synthetic", modelUsage={"claude-test": {}})
        case "quota":
            result(is_error=True, api_error_status=429, result="private diagnostic")
        case "rejected":
            emit(
                {
                    "type": "rate_limit_event",
                    "rate_limit_info": {"status": "rejected"},
                    "uuid": "limit",
                    "session_id": "test",
                }
            )
        case "dropped":
            sys.stderr.write("private diagnostic\n")
            sys.exit(1)
        case "incomplete":
            sys.exit(0)
        case "permission":
            emit(
                {
                    "type": "control_request",
                    "request_id": "permission",
                    "request": {"subtype": "can_use_tool", "tool_name": "Write", "input": {}},
                }
            )
        case "interrupt" if message["content"] == "first":
            delta("pending")
        case _:
            delta("hel")
            delta("lo")
            result(result="hello")


def control(frame: dict[str, object]) -> None:
    request = frame["request"]
    assert isinstance(request, dict)
    if scenario == "control-error":
        emit(
            {
                "type": "control_response",
                "response": {
                    "subtype": "error",
                    "request_id": frame["request_id"],
                    "error": "private diagnostic",
                },
            }
        )
        return
    match request["subtype"]:
        case "initialize":
            respond(
                frame,
                {
                    "account": account,
                    "claude_code_version": "2.1.347",
                    "current_permission_mode": "default" if scenario == "mode" else "dontAsk",
                },
            )
        case "get_usage":
            respond(frame, usage)
            if scenario == "changed":
                usage["rate_limits"] = {"extra_usage": {"is_enabled": True}}
        case "mcp_status":
            respond(frame, {"mcpServers": [{"name": "unexpected"}] if scenario == "mcp" else []})
        case "interrupt":
            respond(frame, {})
            delta("stale")
            result(is_error=True, terminal_reason="aborted_streaming")
        case _:
            sys.exit(1)


Path("arguments").write_text(json.dumps(sys.argv[1:]))
with Path("children").open("a") as children:
    children.write(f"{os.getpid()}\n")
for line in sys.stdin:
    packet = json.loads(line)
    match packet["type"]:
        case "user":
            answer(packet)
        case "control_request":
            control(packet)
        case "control_response":
            Path("decision").write_text(json.dumps(packet["response"]["response"]))
            result(permission_denials=[{"tool_name": "Write"}])
