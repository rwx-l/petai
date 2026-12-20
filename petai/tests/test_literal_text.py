"""Check synthetic message text in local history and resume without a provider."""

import json
from pathlib import Path

import pytest

from petai.history import history, new_transcript


@pytest.mark.parametrize(
    "message",
    [
        "literal @file and 预期",
        "host [[private:internal]] up",
        "[[private:unfinished\nmore",
        "-----BEGIN RSA PRIVATE KEY-----\nmaterial",
        "Authorization: Bearer abc.123==",
        "https://me:example@host/path",
        "use sk-ant-example or ghp_example",
        '{"api_key": "two words"}',
        "PASSWORD='test value' ok",
        "?access_token=example&limit=1",
        "AWS_SECRET_ACCESS_KEY=example",
    ],
)
def test_literal_text(isolated: Path, message: str) -> None:
    """History and resume preserve literal text on both sides of a turn.

    Why: examples of credentials or markup can be the subject of a conversation.
    How: save synthetic strings and reopen each chat for reading and resumption.
    Covers: Unicode, incomplete markers, multiline blocks, URLs and assignments.
    Not covered: delivery to the SDK, exercised in test_cli.py.
    """
    with new_transcript() as log:
        log.user(1, message)
        log.assistant(1, message, "completed", None, {})

    # Inspect both the offline display and the context sent with the next prompt.
    _, user, assistant = map(json.loads, history(log.id))
    assert (user["text"], assistant["text"]) == (message, message)
    with new_transcript(log.id) as resumed:
        assert json.loads(resumed.context.splitlines()[1]) == [
            {"user": message, "assistant": message}
        ]
