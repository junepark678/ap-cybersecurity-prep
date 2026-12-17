"""Extract and normalize visible text for bank comparisons."""

import re
import unicodedata

from apcy.blocks import iter_blocks


def _inline(value):
    if isinstance(value, str):
        return value
    return "".join(run if isinstance(run, str) else next(iter(run.values())) for run in value)


def block_text(blocks):
    """Read visible fields in order, omitting structural metadata and figure paths."""
    lines = []
    for _, block in iter_blocks(blocks, ""):
        kind = block["type"]
        if "caption" in block:
            lines.append(_inline(block["caption"]))
        if kind in ("paragraph", "code"):
            lines.append(_inline(block["text"]))
        elif kind == "list":
            lines.extend(map(_inline, block["items"]))
        elif kind == "log":
            lines.extend(row["text"] for row in block["rows"])
        elif kind == "table":
            lines.extend(" ".join(map(_inline, row)) for row in [block["columns"], *block["rows"]])
        elif kind == "figure":
            lines.append(block["alt"])
        elif kind == "message":
            lines.extend(f"{header['name']}: {header['value']}" for header in block["headers"])
        elif kind == "excerpt":
            lines.append(block["title"])
    return "\n".join(lines)


_TIMESTAMP = (
    r"\d{4}-\d\d-\d\d(?:[t ]\d\d:\d\d(?::\d\d(?:\.\d+)?)?"
    r"(?:z|[+-]\d\d:?\d\d)?)?|\d\d:\d\d:\d\d(?:\.\d+)?"
)
_ADDRESS = (
    r"(?:[0-9a-f]{2}[:-]){5}[0-9a-f]{2}"
    r"|(?:\d{1,3}\.){3}\d{1,3}(?:/\d{1,2})?"
    r"|(?:[0-9a-f]{0,4}:){2,}[0-9a-f]{0,4}(?:%[\w.-]+)?(?:/\d{1,3})?"
)
_LABEL = r"[\w-]+"
_FILENAME = (
    r"(?:[\w.-]+[/\\])*[\w.-]+\."
    r"(?:txt|log|csv|tsv|json|ya?ml|xml|ini|conf|cfg|pdf|docx?|xlsx?|"
    r"zip|gz|tar|exe|dll|bin|dat|db|pem|crt|key|pcapng?|sh|py|ps1|svg|png|jpe?g|html?)"
)
_DOMAIN = r"(?:[\w-]+\.)+[a-z][a-z0-9-]*"
_RULES = (
    ("timestamp", _TIMESTAMP),
    ("address", _ADDRESS),
    ("email", rf"[\w.+-]+@{_DOMAIN}"),
    (
        "digest",
        r"(?:[0-9a-f]{128}|[0-9a-f]{96}|[0-9a-f]{64}|[0-9a-f]{56}|"
        r"[0-9a-f]{40}|[0-9a-f]{32})",
    ),
    ("hex", r"0x[0-9a-f]+|(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{4,}"),
    ("filename", _FILENAME + r"(?![\w-]|\.[\w-])"),
    ("domain", _DOMAIN),
    ("hostname", r"(?:host|server|client|node|workstation)[-_][\w-]+"),
    ("number", r"\d+(?:\.\d+)?"),
)
_MASKS = re.compile(
    r"(?<![\w])(?:" + "|".join(f"(?P<{kind}>{pattern})" for kind, pattern in _RULES) + r")(?![\w])"
)
_CONTEXT = re.compile(
    rf"\b(?P<label>user(?:name)?|account|login|host(?:name)?|port|file(?:name)?)"
    rf"(?P<separator>\s*[:=]\s*|[ \t]+)(?P<value>{_LABEL}(?:\.{_LABEL})*)"
)
_CONTEXT_TYPES = {
    "user": "username",
    "username": "username",
    "account": "username",
    "login": "username",
    "host": "hostname",
    "hostname": "hostname",
    "port": "port",
    "file": "filename",
    "filename": "filename",
}
_NON_NAMES = frozenset(
    "a an the is are was were has have had can could should must needs uses with from and or "
    "to of on in by for that this which who it".split()
)
_PORT = re.compile(r"(?:<address>|<domain>|<hostname>|\])(?::)(\d{1,5})\b")
_TOKENS = re.compile(r"<[a-z]+>|[^\W_]+", re.UNICODE)


def _context_mask(match):
    label, value = match.group("label", "value")
    kind = _CONTEXT_TYPES[label]
    if kind == "port" and not value.isdecimal():
        return match[0]
    if kind != "port" and value in _NON_NAMES:
        return match[0]
    if kind == "filename" and label == "file" and match["separator"].isspace():
        return match[0]  # Ordinary prose such as "file permissions" is meaningful.
    if kind in ("hostname", "filename") and _MASKS.fullmatch(value):
        return match[0]
    return f"{label} <{kind}>"


class Normalizer:
    def __init__(self, names=()):
        variants = sorted(
            {unicodedata.normalize("NFKC", name).casefold().strip() for name in names},
            key=lambda name: (-len(name), name),
        )
        self.names = (
            re.compile(r"(?<!\w)(?:" + "|".join(map(re.escape, variants)) + r")(?!\w)")
            if variants
            else None
        )

    def __call__(self, text):
        text = unicodedata.normalize("NFKC", text).casefold()
        if self.names:
            text = self.names.sub(" ", text)
        text = _CONTEXT.sub(_context_mask, text)
        # Handle endpoint ports before the generic numeric mask.
        text = _MASKS.sub(
            lambda match: match[0] if match.lastgroup == "number" else f"<{match.lastgroup}>",
            text,
        )
        text = _PORT.sub(lambda match: match[0][: -len(match[1])] + "<port>", text)
        text = _MASKS.sub(
            lambda match: "<number>" if match.lastgroup == "number" else match[0], text
        )
        return tuple(_TOKENS.findall(text))
