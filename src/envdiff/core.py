import re

_LINE = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_.]*)\s*=\s*(.*)$")
_COMMENT = re.compile(r"\s+#")


def _unquote(value: str) -> str:
    value = value.strip()
    if value.startswith(("'", '"')):
        # Only a comment after the closing quote is outside the value.
        # Skip escaped quotes without changing the original escape sequences.
        i = 1
        while i < len(value):
            if value[i] == value[0] and _COMMENT.match(value, i + 1):
                return value[1:i]
            i += 2 if value[i] == "\\" else 1
        if len(value) >= 2 and value[-1] == value[0]:
            return value[1:-1]
    # strip trailing inline comment on unquoted values
    return _COMMENT.split(value, maxsplit=1)[0].strip()


def parse_env(text: str) -> dict:
    """Parse .env text into a dict. Ignores blanks and comments."""
    result = {}
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = _LINE.match(line)
        if m:
            result[m.group(1)] = _unquote(m.group(2))
    return result


def diff_envs(a: dict, b: dict) -> dict:
    """Return keys only in a, only in b, and keys whose values differ."""
    return {
        "only_a": sorted(a.keys() - b.keys()),
        "only_b": sorted(b.keys() - a.keys()),
        "changed": sorted(k for k in a.keys() & b.keys() if a[k] != b[k]),
    }
