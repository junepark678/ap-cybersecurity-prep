"""Text extraction from content blocks and normalization before comparison.

Two items that tell the same story with new numbers, names or addresses must look the same to the
comparison, so every volatile detail is replaced by a typed placeholder (`<ip>`, `<n>`, `<file>`,
...). The rules run in a fixed order: structure first (urls, mail addresses, timestamps), then
network identifiers, files and hosts, then digests, ports and plain numbers last.

The masks are deliberately plain regular expressions so a reviewer can read what is dropped. What
they do not catch (an unregistered person's name in a sentence, say) is a miss, and a miss costs a
lower score, never a wrong failure.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterable
from typing import Any

PLACEHOLDERS = (
    "url",
    "email",
    "mac",
    "ts",
    "ip6",
    "ip",
    "file",
    "domain",
    "host",
    "user",
    "name",
    "digest",
    "hex",
    "port",
    "n",
)

_FILE_EXTENSIONS = (
    "pdf docx doc xlsx xls pptx txt log conf cfg ini json yaml yml xml csv tsv md html htm css js "
    "ts php py sh bash ps1 bat exe dll so sys bin iso img zip tar gz tgz bz2 7z rar pem crt cer "
    "key pub pcap pcapng db sql bak tmp old cfg env lock png jpg jpeg gif svg"
).split()
_TLDS = (
    "com net org edu gov mil int io co info biz dev app us uk de fr ru cn jp in br au ca example "
    "test invalid localhost local internal lan corp home arpa onion"
).split()
_HOST_STEMS = (
    "web srv server ws pc db app mail fw dc host node lab dev prod vm laptop desktop printer "
    "router switch gw proxy dns vpn"
).split()
_ROLE_WORDS = (
    "user users employee employees admin administrator analyst technician manager developer "
    "customer intern engineer contractor student teacher owner vendor"
).split()
_GIVEN_NAMES = (
    "alice bob carol dave david erin eve frank heidi ivan judy mallory "
    "michael nia oscar peggy rupert sybil trent trudy victor walter wendy aaron "
    "adam alan albert alex alexander alicia amanda amy andrea andrew angela anita "
    "ann anna anthony arjun asha ashley barbara ben benjamin beth betty brandon "
    "brenda brian brittany bruce carl carlos catherine charles charlotte cheryl chris christine "
    "christopher cynthia daniel danielle deborah deepak denise dennis diana diego donald donna "
    "dorothy douglas edward elena eleanor elizabeth emily emma eric ethan evelyn fatima "
    "felix fiona frances gabriel gary george gloria gregory hannah harold harry helen "
    "henry hiroshi isaac isabella jacob james jamal jane janet jason jennifer jeremy "
    "jerry jessica joan joe john jonathan jose joseph joshua juan julia julie "
    "justin karen kate katherine kathleen keith kelly kenneth kevin kim kimberly laura "
    "lauren lawrence leila leo linda lisa lucas lucy luis maria marcus margaret "
    "marie marisol martin mary matthew megan mei melissa mia mohamed mohammed monica "
    "nancy naomi natalie nathan nicholas nicole nina noah olivia omar pamela patricia "
    "patrick paul peter philip priya rachel rahul raj raymond rebecca richard robert "
    "roger ronald ruth ryan samantha samuel sandra sara sarah scott sean sergio "
    "sharon shirley sofia sophia stephanie stephen steven susan tanya teresa terry thomas "
    "timothy tyler vanessa veronica vincent wei william yara yusuf zoe"
).split()
_MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()

_TS_PATTERNS = (
    r"\b\d{4}-\d{2}-\d{2}[t ]\d{1,2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:z|[+-]\d{2}:?\d{2})?",
    r"\b\d{1,2}/[a-z]{3}/\d{4}:\d{2}:\d{2}:\d{2}(?: [+-]\d{4})?",
    r"\b(?:" + "|".join(_MONTHS) + r")[a-z]* +\d{1,2}(?:,? \d{4})?(?: +\d{1,2}:\d{2}(?::\d{2})?)?",
    r"\b\d{4}-\d{2}-\d{2}\b",
    r"\b\d{1,2}/\d{1,2}/\d{2,4}\b",
    r"\b\d{1,2}:\d{2}(?::\d{2})?(?:\.\d+)?(?: ?[ap]m)?\b",
)

_ORDERED_RULES: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\b(?:https?|ftp|ssh|sftp|smb|ldaps?)://[^\s<>\"')\]]+"), " <url> "),
    (re.compile(r"[\w.+-]+@[a-z0-9-]+(?:\.[a-z0-9-]+)+"), " <email> "),
    (re.compile(r"\b(?:[0-9a-f]{2}[:-]){5}[0-9a-f]{2}\b"), " <mac> "),
    *[(re.compile(pattern), " <ts> ") for pattern in _TS_PATTERNS],
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}(?:/\d{1,2})?(?::\d{1,5})?(?![\w.]*\w)"), " <ip> "),
    (
        re.compile(r"(?<![\w:.])(?:[0-9a-f]{0,4}:){2,7}[0-9a-f]{0,4}(?:/\d{1,3})?(?![\w:.])"),
        " <ip6> ",
    ),
    (re.compile(r"\b[a-z]:\\(?:[^\\\s]+\\)*[^\\\s]*"), " <file> "),
    (re.compile(r"(?<![\w/.<>)-])(?:~|\.{1,2})?/(?:[\w.@%+=,-]+/)*[\w.@%+=,-]+"), " <file> "),
    (
        re.compile(r"\b[\w-]+(?:\.[\w-]+)*\.(?:" + "|".join(_FILE_EXTENSIONS) + r")\b"),
        " <file> ",
    ),
    (
        re.compile(r"\b(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+(?:" + "|".join(_TLDS) + r")\b"),
        " <domain> ",
    ),
    (re.compile(r"@[a-z_][\w.-]{1,30}\b"), " <user> "),
    (
        re.compile(
            r"\b(user(?:name)?|usr|acct|account|login|uid|owner|principal)\s*[=:]\s*['\"]?"
            r"[\w.\\@-]+['\"]?"
        ),
        r" \1=<user> ",
    ),
    (
        re.compile(
            r"\b(user(?:name)?|account|login)\s+['\"“‘]([\w.\\@ -]{1,40})['\"”’]",
        ),
        r" \1 <user> ",
    ),
    (
        re.compile(r"\b(?:logged in|logs in|log in|login|ssh|su|sudo -u)\s+(?:as|-)\s+[\w.-]+"),
        " as <user> ",
    ),
    (
        re.compile(
            r"\b(?:hostname|host|server|workstation|desktop|laptop|machine|device|client|node)"
            r"\s*[:=]?\s+(?=[\w.-]*[\d-])[a-z][\w.-]*\b"
        ),
        " <host> ",
    ),
    (
        re.compile(
            r"\b(?:" + "|".join(_HOST_STEMS) + r")(?:[-_][a-z0-9]+)*[-_]?\d+[a-z0-9-]*\b"
            r"|\b(?:" + "|".join(_HOST_STEMS) + r")[-_][a-z]\b"
        ),
        " <host> ",
    ),
    (re.compile(r"(?<![\w<])(?:" + "|".join(_GIVEN_NAMES) + r")(?![\w>])"), " <name> "),
    (re.compile(r"\b0x[0-9a-f]+\b"), " <hex> "),
    (re.compile(r"\b[0-9a-f]{32,}\b"), " <digest> "),
    (re.compile(r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{8,31}\b"), " <hex> "),
    (re.compile(r"\b(\d{1,5})/(tcp|udp)\b"), r" <port>/\2 "),
    (re.compile(r"\b(ports?|tcp|udp)([\s/:=]+)\d{1,5}\b"), r" \1\2<port> "),
    (re.compile(r"(?<=>):\d{1,5}\b"), " :<port> "),
    (re.compile(r"(?<![\w<])\d+(?:[.,]\d+)*(?![\w>])"), " <n> "),
]

_ROLE_NAME = re.compile(
    r"\b((?:" + "|".join(_ROLE_WORDS) + r"|mr|mrs|ms|dr|prof)\.?\s+)([A-Z][a-z]{1,20})\b",
    re.IGNORECASE,
)
_POSSESSIVE_NAME = re.compile(
    r"\b([A-Z][a-z]{1,20})['’]s\s+"
    r"(?=laptop|workstation|account|computer|device|phone|password|mailbox|email|desktop|machine)"
)
_TOKEN = re.compile(r"<[a-z0-9]+>|\w+", re.UNICODE)
_QUOTES = str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'", "–": "-", "—": "-", " ": " "})


def name_pattern(names: Iterable[str]) -> re.Pattern[str] | None:
    """A case-insensitive pattern for the registered scenario names, longest first."""
    parts: set[str] = set()
    for name in names:
        text = " ".join(str(name).split())
        if len(text) < 2:
            continue
        parts.add(text)
        parts.update(word for word in re.findall(r"[^\W\d_]{3,}", text) if word[0].isupper())
    if not parts:
        return None
    ordered = sorted(parts, key=lambda value: (-len(value), value))
    return re.compile(r"(?<!\w)(?:" + "|".join(re.escape(p) for p in ordered) + r")(?!\w)", re.I)


def normalize(text: str, names: re.Pattern[str] | None = None) -> str:
    """Lower-cased text with volatile details replaced by typed placeholders."""
    text = unicodedata.normalize("NFKC", text).translate(_QUOTES)
    if names is not None:
        text = names.sub(" <name> ", text)
    text = _ROLE_NAME.sub(
        lambda m: m.group(1) + ("<name>" if m.group(2)[0].isupper() else m.group(2)), text
    )
    text = _POSSESSIVE_NAME.sub("<name>'s ", text)
    text = text.lower()
    for pattern, replacement in _ORDERED_RULES:
        text = pattern.sub(replacement, text)
    return " ".join(text.split())


def tokens(normalized: str) -> list[str]:
    """Words and placeholders of normalized text; punctuation is dropped."""
    return _TOKEN.findall(normalized)


def light(text: str) -> str:
    """Lower-case and collapse whitespace only: the fallback when masking empties a distinction."""
    return " ".join(unicodedata.normalize("NFKC", text).translate(_QUOTES).lower().split())


# -- block text ---------------------------------------------------------------------------------


def inline_text(value: Any) -> str:
    """Plain string, or a list of runs (strings, `em` and `code` runs), as one string."""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "".join(inline_text(run) for run in value)
    if isinstance(value, dict):
        for key in ("em", "code"):
            if key in value:
                return inline_text(value[key])
    return ""


def block_lines(blocks: Any) -> list[str]:
    """The readable text of a blocks value, one line per paragraph, list item, row or header."""
    lines: list[str] = []
    if not isinstance(blocks, list):
        return lines
    for block in blocks:
        if not isinstance(block, dict):
            continue
        kind = block.get("type")
        if kind == "paragraph":
            lines.append(inline_text(block.get("text")))
        elif kind == "list":
            lines.extend(inline_text(entry) for entry in block.get("items") or [])
        elif kind == "code":
            lines.extend(str(block.get("text", "")).splitlines())
        elif kind == "log":
            lines.extend(
                str(row.get("text", "")) for row in block.get("rows") or [] if isinstance(row, dict)
            )
            lines.append(inline_text(block.get("caption")))
        elif kind == "table":
            lines.append(" | ".join(inline_text(c) for c in block.get("columns") or []))
            for row in block.get("rows") or []:
                if isinstance(row, list):
                    lines.append(" | ".join(inline_text(c) for c in row))
            lines.append(inline_text(block.get("caption")))
        elif kind == "figure":
            lines.append(inline_text(block.get("alt")))
            lines.append(inline_text(block.get("caption")))
        elif kind == "message":
            for header in block.get("headers") or []:
                if isinstance(header, dict):
                    lines.append(f"{header.get('name', '')}: {header.get('value', '')}")
            lines.extend(block_lines(block.get("body")))
        elif kind == "excerpt":
            lines.append(inline_text(block.get("title")))
            lines.extend(block_lines(block.get("body")))
    return [line.strip() for line in lines if line and line.strip()]
