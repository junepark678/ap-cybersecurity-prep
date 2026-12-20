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
from collections.abc import Callable, Iterable
from dataclasses import dataclass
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
    "v",
    "div",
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

# Words that follow a label ("user", "for ... from") without being a user, host or file name.
_NON_NAMES = frozenset(
    "a an the is are was were has have had can could should must needs uses with from and or to "
    "of on in by for that this which who it its be been being does did do not no yes if as at "
    "all any each every some one none both either other another same new old own more most less "
    "name names id ids type types data record records account accounts user users login logins "
    "page pages screen portal prompt form request requests event events attempt attempts "
    "failure failures failed success password passwords credential credentials session sessions "
    "access permission permissions privilege privileges policy policies lockout lockouts training "
    "awareness management manager security profile profiles group groups role roles rights "
    "receives receive opens open clicks click reports report enters enter sees see downloads "
    "download installs install notices notice submits submit tries try reuses reuse shares share "
    "traffic connections connection messages message email emails mail files file hosts host "
    "systems system servers server devices device clients client networks network "
    "example instance now there here when while after before during".split()
)

Replacement = str | Callable[[re.Match[str]], str]


def _rule(
    pattern: str, replacement: Replacement, numeric: bool = False
) -> tuple[re.Pattern[str], Replacement, bool]:
    return re.compile(pattern), replacement, numeric


def _named(value: str) -> bool:
    """A value worth masking after a label: not a function word or a common prose word."""
    return value not in _NON_NAMES and not value.isdigit()


def _as_user(match: re.Match[str]) -> str:
    value = match["value"]
    if not _named(value) or value in ("user", "username", "account"):
        return match[0]
    label = f"{match['label']} " if match["label"] else ""
    return f" as {label}<user> "


def _for_from(match: re.Match[str]) -> str:
    if not _named(match["value"]):
        return match[0]
    return f" {match['lead']}<user> from"


def _context(match: re.Match[str]) -> str:
    label, value = match["label"], match["value"]
    kind = _CONTEXT_TYPES[label]
    if not _named(value):
        return match[0]
    spaced = match["separator"].isspace()
    if kind == "<file>" and spaced:
        return match[0]  # "file permissions" is ordinary prose
    if label == "host" and spaced and not re.search(r"[\d._-]", value):
        return match[0]  # "host firewall" is ordinary prose; names like fs01 or web.corp are not
    return f"{label} {kind}"


_CONTEXT = re.compile(
    r"\b(?P<label>user(?:name)?|account|login|host(?:name)?|file(?:name)?)"
    r"(?P<separator>\s*[:=]\s*|[ \t]+)(?P<value>[\w-]+(?:\.[\w-]+)*)"
)
_CONTEXT_TYPES = {
    "user": "<user>",
    "username": "<user>",
    "account": "<user>",
    "login": "<user>",
    "host": "<host>",
    "hostname": "<host>",
    "file": "<file>",
    "filename": "<file>",
}

# Structure first, then network identifiers, files, hosts and accounts; digests, ports and plain
# numbers last. The third field marks the rules that turn numbers into placeholders: the leak
# search keeps those literal, so a key naming port 443 does not match every other port.
_ORDERED_RULES: list[tuple[re.Pattern[str], Replacement, bool]] = [
    # Windows UNC paths: \\fs01\finance, \\10.0.0.5\share\report.xlsx
    _rule(
        r"(?<![\w\\])\\\\[\w$-]+(?:\.[\w$-]+)*"
        r"(?:\\[\w$@%+=~-]+(?:\.[\w$@%+=~-]+)*)*",
        " <file> ",
    ),
    _rule(r"\b(?:https?|ftp|ssh|sftp|smb|ldaps?)://[^\s<>\"')\]]+", " <url> "),
    _rule(r"[\w.+-]+@[a-z0-9-]+(?:\.[a-z0-9-]+)+", " <email> "),
    _rule(r"\b(?:[0-9a-f]{2}[:-]){5}[0-9a-f]{2}\b", " <mac> "),
    *[_rule(pattern, " <ts> ", True) for pattern in _TS_PATTERNS],
    _rule(r"\b(?:\d{1,3}\.){3}\d{1,3}(?:/\d{1,2})?(?::\d{1,5})?(?![\w.]*\w)", " <ip> ", True),
    _rule(
        r"(?<![\w:.])(?:[0-9a-f]{0,4}:){2,7}[0-9a-f]{0,4}(?:/\d{1,3})?(?![\w:.])",
        " <ip6> ",
        True,
    ),
    _rule(r"\b[a-z]:\\(?:[^\\\s]+\\)*[^\\\s]*", " <file> "),
    _rule(r"(?<![\w/.<>)-])(?:~|\.{1,2})?/(?:[\w.@%+=,-]+/)*[\w.@%+=,-]+", " <file> "),
    _rule(r"\b[\w-]+(?:\.[\w-]+)*\.(?:" + "|".join(_FILE_EXTENSIONS) + r")\b", " <file> "),
    _rule(r"\b(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+(?:" + "|".join(_TLDS) + r")\b", " <domain> "),
    _rule(r"@[a-z_][\w.-]{1,30}\b", " <user> "),
    _rule(
        r"\b(user(?:name)?|usr|acct|account|login|uid|owner|principal)\s*[=:]\s*['\"]?"
        r"[\w.\\@-]+['\"]?",
        r" \1=<user> ",
    ),
    _rule(r"\b(user(?:name)?|account|login)\s+['\"“‘]([\w.\\@ -]{1,40})['\"”’]", r" \1 <user> "),
    # "ssh as user jdoe", "logged in as jdoe", "su - jdoe": keep the label, mask the name.
    _rule(
        r"\b(?:logged in|logs in|log in|login|ssh|su|sudo -u)\s+(?:as|-)\s+"
        r"(?:(?P<label>user(?:name)?|account)\s+)?(?P<value>[\w.-]+)",
        _as_user,
    ),
    # syslog: "Failed password for jsmith from ...", "for invalid user admin from ..."
    _rule(r"\b(?P<lead>for (?:invalid user |user )?)(?P<value>[\w.@-]+) from\b", _for_from),
    _rule(
        r"\b(?:hostname|host|server|workstation|desktop|laptop|machine|device|client|node)"
        r"\s*[:=]?\s+(?=[\w.-]*[\d-])[a-z][\w.-]*\b",
        " <host> ",
    ),
    _rule(_CONTEXT.pattern, _context),
    _rule(
        r"\b(?:" + "|".join(_HOST_STEMS) + r")(?:[-_][a-z0-9]+)*[-_]?\d+[a-z0-9-]*\b"
        r"|\b(?:" + "|".join(_HOST_STEMS) + r")[-_][a-z]\b",
        " <host> ",
    ),
    _rule(r"(?<![\w<])(?:" + "|".join(_GIVEN_NAMES) + r")(?![\w>])", " <name> "),
    _rule(r"\b0x[0-9a-f]+\b", " <hex> "),
    _rule(r"\b[0-9a-f]{32,}\b", " <digest> "),
    _rule(r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{8,31}\b", " <hex> "),
    _rule(r"\b(\d{1,5})/(tcp|udp)\b", r" <port>/\2 ", True),
    _rule(r"\b(ports?|tcp|udp)([\s/:=]+)\d{1,5}\b", r" \1\2<port> ", True),
    _rule(r"(?<=>):\d{1,5}\b", " :<port> ", True),
    _rule(r"(?<![\w<])\d+(?:[.,]\d+)*(?![\w>])", " <n> ", True),
]
_MASKING_RULES = [(pattern, replacement) for pattern, replacement, _ in _ORDERED_RULES]
_LITERAL_RULES = [
    (pattern, replacement) for pattern, replacement, numeric in _ORDERED_RULES if not numeric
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


# -- mathematics ---------------------------------------------------------------------------------
#
# Two Calculus BC questions that differ only in their constants, their letters or the way a
# quotient is written are one question. Formulas sit between `\\(` and `\\)` (or `\\[` and
# `\\]`), the notation of ADR 0005, and only those segments are rewritten, so prose and the
# Cybersecurity banks are read as before. In a formula:
#
# * every number becomes `<n>` and every single-letter name becomes `<v>`;
# * `\\frac{a}{b}`, `a/b`, `a\\div b` and `a\u00f7b` become the same `(a)<div>(b)`;
# * `\\sqrt{a}` becomes `sqrt(a)`, so its radicand keeps its extent;
# * `\\ln`, `ln`, `\\log_e` and `log_e` become `ln` (a natural log is one function);
# * `\\cdot`, `\\times` and `*` become `*`, and sizing commands and spacing are dropped;
# * every other command loses its backslash (`\\sin` and `sin` agree), and all whitespace and
#   braces are removed, so `x^{2}` and `x ^ 2` agree.

_MATH_SEGMENT = re.compile(r"\\\((?P<inline>.+?)\\\)|\\\[(?P<display>.+?)\\\]", re.DOTALL)
_FRACTIONS = ("\\dfrac", "\\tfrac", "\\frac")
_SIZING = re.compile(r"\\(?:left|right|big|Big|bigg|Bigg)\b|\\[,:; !]|\\q?quad\b")
_LOG_E = re.compile(r"(?<![A-Za-z])\\?log_\{?e\}?(?![A-Za-z])")
_MATH_COMMAND = re.compile(r"\\([A-Za-z]+)")
_MATH_NUMBER = re.compile(r"\d+(?:\.\d+)?")
_MATH_LETTER = re.compile(r"(?<![A-Za-z<])[A-Za-z](?![A-Za-z>])")


def _group(text: str, at: int) -> tuple[str, int] | None:
    """The balanced `{...}` group starting at `at` (after blanks), and the index after it."""
    while at < len(text) and text[at] == " ":
        at += 1
    if at >= len(text) or text[at] != "{":
        return None
    depth = 0
    for index in range(at, len(text)):
        depth += {"{": 1, "}": -1}.get(text[index], 0)
        if depth == 0:
            return text[at + 1 : index], index + 1
    return None


def _fractions(text: str) -> str:
    """`\\frac{a}{b}` (and `\\dfrac`, `\\tfrac`) as `(a)/(b)`, innermost last, until none remain."""
    while True:
        start = max(text.rfind(name) for name in _FRACTIONS)
        if start < 0:
            return text
        name = next(n for n in _FRACTIONS if text.startswith(n, start))
        top = _group(text, start + len(name))
        bottom = _group(text, top[1]) if top else None
        if top is None or bottom is None:
            return text.replace(name, "frac")  # malformed: keep the word, never loop
        text = f"{text[:start]}({top[0]})/({bottom[0]}){text[bottom[1] :]}"


def _roots(text: str) -> str:
    """`\\sqrt{a}` as `\\sqrt(a)`, so the radicand keeps its extent (`\\sqrt{x+1}` is not
    `\\sqrt{x}+1`)."""
    while True:
        start = text.rfind("\\sqrt{")
        if start < 0:
            return text
        body = _group(text, start + len("\\sqrt"))
        if body is None:
            return text.replace("\\sqrt{", "\\sqrt ")
        text = f"{text[:start]}\\sqrt({body[0]}){text[body[1] :]}"


def normalize_math(tex: str, *, literal_numbers: bool = False) -> str:
    """The comparison form of one formula (see the notes above). `literal_numbers` keeps numbers
    and letters as written, for the leak search; the other rules still apply."""
    text = unicodedata.normalize("NFKC", tex).replace("\u2212", "-").replace("\u00f7", "/")
    text = _SIZING.sub(" ", text)
    text = _roots(_fractions(text))
    text = _LOG_E.sub("ln", text)
    text = re.sub(r"\\(?:cdot|times)\b", "*", text)
    text = re.sub(r"\\div\b", "/", text)
    text = _MATH_COMMAND.sub(lambda match: match.group(1).lower(), text)
    text = text.replace("\\", " ")
    if not literal_numbers:
        text = _MATH_NUMBER.sub("<n>", text)
        text = _MATH_LETTER.sub("<v>", text)
    text = text.replace("/", "<div>")
    return re.sub(r"[\s{}]+", "", text)


def _math_segments(text: str, literal_numbers: bool) -> str:
    def replace(match: re.Match[str]) -> str:
        inline = match.group("inline")
        body = inline if inline is not None else match.group("display")
        return f" {normalize_math(body, literal_numbers=literal_numbers)} "

    return _MATH_SEGMENT.sub(replace, text)


def _fold(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", str(value)).casefold().split())


@dataclass(frozen=True)
class RegistryMasks:
    """Registered scenario names, as one pattern plus the placeholder each value becomes."""

    pattern: re.Pattern[str]
    placeholders: dict[str, str]


def registry_masks(entries: Iterable[tuple[str, str]]) -> RegistryMasks | None:
    """Masks for registered values: (placeholder, value) pairs, such as `("<host>", "db-07")`.

    Whole registered values only: "Summit Network Services" masks that name, never the words
    "network" or "services" on their own. A value is masked where it stands alone, so it is left
    inside a longer host name, domain, mail address, URL or path (`db-07.northwind.example` is one
    `<domain>` for the structural rules, not `<host> . <name> .example`). When one value is
    listed twice, the first entry wins.
    """
    placeholders: dict[str, str] = {}
    for placeholder, value in entries:
        text = _fold(value)
        if len(text) >= 2:
            placeholders.setdefault(text, placeholder)
    if not placeholders:
        return None
    ordered = sorted(placeholders, key=lambda value: (-len(value), value))
    body = "|".join(r"\s+".join(re.escape(word) for word in value.split()) for value in ordered)
    return RegistryMasks(
        re.compile(r"(?<![\w@/\\-])(?<!\w\.)(?:" + body + r")(?![\w@/\\-])(?!\.\w)", re.IGNORECASE),
        placeholders,
    )


def normalize(
    text: str, masks: RegistryMasks | None = None, *, literal_numbers: bool = False
) -> str:
    """Lower-cased text with volatile details replaced by typed placeholders.

    `literal_numbers` keeps numbers, addresses, timestamps and ports as written; the leak search
    uses it so that a key naming port 443 is not turned into "any port".
    """
    text = unicodedata.normalize("NFKC", text).translate(_QUOTES)
    text = _math_segments(text, literal_numbers)
    if masks is not None:
        text = masks.pattern.sub(lambda m: masks.placeholders[_fold(m[0])], text)
    text = _ROLE_NAME.sub(
        lambda m: m.group(1) + ("<name>" if m.group(2)[0].isupper() else m.group(2)), text
    )
    text = _POSSESSIVE_NAME.sub("<name>'s ", text)
    text = text.lower()
    for pattern, replacement in _LITERAL_RULES if literal_numbers else _MASKING_RULES:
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
        elif kind in ("math-inline", "math-display"):
            lines.append(f"\\({block.get('tex', '')}\\)")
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
