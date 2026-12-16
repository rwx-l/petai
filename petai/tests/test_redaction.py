"""Exercise message redaction with synthetic examples, independent of Claude.

Setup: complete strings as passed at the SDK and storage boundaries.
Not tested here: arbitrary secret discovery or terminal input echo.
"""

import pytest

from petai.redaction import redact


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("literal @file and 预期", "literal @file and 预期"),
        ("host [[private:internal]] up", "host [redacted] up"),
        ("[[private:unfinished\nmore", "[redacted]"),
        ("-----BEGIN RSA PRIVATE KEY-----\nmaterial", "[redacted]"),
        ("Authorization: Bearer abc.123==", "Authorization: [redacted]"),
        ("https://me:example@host/path", "https://[redacted]host/path"),
        ("use sk-ant-example or ghp_example", "use [redacted] or [redacted]"),
        ('{"api_key": "two words"}', '{"api_key": [redacted]}'),
        ("PASSWORD='test value' ok", "PASSWORD=[redacted] ok"),
        ("?access_token=example&limit=1", "?access_token=[redacted]&limit=1"),
        ("AWS_SECRET_ACCESS_KEY=example", "AWS_SECRET_ACCESS_KEY=[redacted]"),
    ],
)
def test_redaction(message: str, expected: str) -> None:
    """Known credentials and explicit private spans are removed in place.

    Why: a partial reply can end before a closing marker arrives.
    How: filter representative complete messages and truncated spans twice.
    Covers: stable replacements and the surrounding non-sensitive context.
    Not covered: unmarked private data without a recognised pattern.
    """
    assert redact(message) == expected
    assert redact(expected) == expected
