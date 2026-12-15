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

for line in sys.stdin:
    frame = json.loads(line)
    if frame["type"] == "user":
        with Path("prompts").open("a") as log:
            log.write(frame["message"]["content"] + "\n")
        sys.exit(1)
    match frame["request"]["subtype"]:
        case "initialize":
            respond(frame, {"account": account, "claude_code_version": "2.1.347"})
        case "get_usage":
            respond(frame, usage)
        case _:
            sys.exit(1)
