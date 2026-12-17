"""Best-effort credential filtering for complete messages, never individual deltas."""

import re

_PRIVATE = re.compile(r"\[\[private:.*?(?:\]\]|\Z)", re.IGNORECASE | re.DOTALL)
_PEM = re.compile(
    r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----.*?(?:-----END [A-Z0-9 ]*PRIVATE KEY-----|\Z)",
    re.DOTALL,
)
_CREDENTIAL = re.compile(
    r"(?i)\b(?:sk-|gh[pousr]_|github_pat_|xox[baprs]-)[a-z0-9._-]+"
    r"|\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"
    r"|\b(?:bearer|authorization:[ \t]*basic)[ \t]+[a-z0-9._~+/=-]+"
    r"|(?<=://)[^\s/@]+:[^\s/@]+@"
)
_ASSIGNMENT = re.compile(
    r"""(?ix)
    (\b(?:[\w-]{0,100}[_-])?(?:password|passwd|token|secret|api[_-]?key|access[_-]?key)
    \b["']?\s*[:=]\s*)
    (?:\[redacted\]|"(?:\\.|[^"\\])*(?:"|\Z)|'(?:\\.|[^'\\])*(?:'|\Z)|[^\s,;&]+)
    """
)


def redact(text: str) -> str:
    """An unclosed private marker hides the rest of the message."""
    text = _PRIVATE.sub("[redacted]", text)
    text = _PEM.sub("[redacted]", text)
    text = _CREDENTIAL.sub("[redacted]", text)
    return _ASSIGNMENT.sub(r"\1[redacted]", text)
