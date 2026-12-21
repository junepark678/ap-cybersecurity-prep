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
    "var",
    "div",
    "ln",
    "d",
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
_SIGNED_TOKEN = re.compile(
    r"(?<![\w.])(?:-\s*)?(?:\d+(?:\.\d+)?|\.\d+)|<[a-z0-9]+>|\w+", re.UNICODE
)
_QUOTES = str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'", "–": "-", "—": "-", " ": " "})


# -- mathematics ---------------------------------------------------------------------------------
#
# Two Calculus BC questions that differ only in their constants, their letters or the way a
# quotient is written are one question. Formulas sit between `\(` and `\)` (or `\[` and `\]`), the
# notation of ADR 0005, and only those segments are rewritten, so prose and the Cybersecurity
# banks are read as before. The tokenizer of candidate A (`normalize_formula`) is the base; a
# formula becomes a string of tokens where:
#
# * every number is `<n>`, every single-letter or Greek name is `<var>`, and a differential
#   (`dx`, `dt`, `d\theta`) is `<d>`;
# * `\frac{a}{b}`, `\frac12`, `a/b`, `a\div b` and `a÷b` are one `a<div>b`, and parentheses or
#   braces around a single atom are dropped, so `\frac{x}{3}` and `x/3` agree;
# * `\ln`, `ln`, `\log_e` and `log_e` are one `<ln>`; `\log` stays `log`, a different function;
# * `\cdot`, `\times` and `*` are `*`; sizing commands, spacing and whitespace are dropped, every
#   other command loses its backslash (`\sin` and `sin` agree) and keeps its name, and a radicand
#   keeps its braces (`\sqrt{x+1}` is not `\sqrt{x}+1`).
#
# Letters are masked token by token, so a letter beside a command (`x\ln x`, `3^n\sqrt{n}`,
# `\lim_{x\to 0}`) is masked like any other, and `<` and `>` need no special case.

_FORMULA = re.compile(r"\\\((.*?)\\\)|\\\[(.*?)\\\]", re.DOTALL)
_FUNCTION_WORDS = (
    "arcsin|arccos|arctan|sinh|cosh|tanh|sin|cos|tan|sec|csc|cot|exp|log|lim|sqrt|sum|int|ln"
)
_MATH_TOKEN = re.compile(
    r"\\?log_\{e\}|\\?log_e(?![A-Za-z])"
    r"|\\[A-Za-z]+|\\[,:;! ]"
    rf"|(?:{_FUNCTION_WORDS})(?![a-z])"
    r"|\d+(?:\.\d+)?|\.\d+|[A-Za-z]|[^\s]"
)
_FRACTION = re.compile(r"\\[dt]?frac(?![A-Za-z])")
_ATOM = re.compile(r"\s*(\\[A-Za-z]+|[0-9A-Za-z])")
_DROPPED = frozenset({r"\,", r"\:", r"\;", r"\!", "\\ ", r"\left", r"\right", r"\big", r"\Big"})
_GREEK_NAMES = frozenset(
    "alpha beta gamma delta epsilon varepsilon zeta eta theta vartheta iota kappa lambda mu nu xi "
    "rho sigma tau upsilon phi varphi chi psi omega Gamma Delta Theta Lambda Xi Sigma Upsilon "
    "Phi Psi Omega".split()
)
_ALIASES = {r"\leq": r"\le", r"\geq": r"\ge"}  # one way to write each comparison
_ATOM_PARENS = re.compile(r"\((<var>|<n>|<d>)\)|\{(<var>|<n>)\}")


def _group_end(source: str, start: int) -> int | None:
    if source[start : start + 1] != "{":
        return None
    depth = 0
    for index in range(start, len(source)):
        char = source[index]
        if index and source[index - 1] == "\\":
            continue
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return index
    return None


def _argument(source: str, start: int) -> tuple[str, int] | None:
    """The argument of a `\\frac` that begins at `start`: a braced group or a single atom (a digit,
    a letter or a command such as `\\pi`), each independently of the other argument. Returns its
    text and the index after it."""
    while source[start : start + 1].isspace():
        start += 1
    if source[start : start + 1] == "{":
        end = _group_end(source, start)
        return (source[start + 1 : end], end + 1) if end is not None else None
    atom = _ATOM.match(source, start)
    return (atom.group(1), atom.end()) if atom else None


def _infix_fractions(source: str) -> str:
    """`\\frac{a}{b}` as `(a)/(b)`, innermost first, keeping groups inside either operand. Each
    argument is a braced group or a single atom on its own, so `\\frac{x}3`, `\\frac x{3}`,
    `\\frac 12` and `\\frac{x}{3}` agree."""
    for match in reversed(list(_FRACTION.finditer(source))):
        top = _argument(source, match.end())
        bottom = _argument(source, top[1]) if top else None
        if top is None or bottom is None:
            continue
        source = f"{source[: match.start()]}({top[0]})/({bottom[0]}){source[bottom[1] :]}"
    return source


def _is_name(token: str) -> bool:
    return (len(token) == 1 and token.isalpha()) or (
        token.startswith("\\") and token[1:] in _GREEK_NAMES
    )


def formula_tokens(source: str, *, literal: bool = False) -> list[str]:
    """Tokens of one TeX formula, preserving boundaries between variables and operators."""
    source = re.sub(r"(\\[A-Za-z]+)\s+(?=[A-Za-z])", r"\1 ", source)
    # Whitespace beside a script mark or a brace changes nothing (`\frac {x}{3}`, `\frac{x} {3}`,
    # `\log _e x`), and it must not hide the group or the base of a log from the rules below.
    source = re.sub(r"\s+(?=[_^{}])|(?<=[_^{])\s+", "", source)
    source = _infix_fractions(source.replace("÷", "/").replace("\u2212", "-"))
    tokens = [t for t in _MATH_TOKEN.findall(source) if not t.isspace() or t == "\\ "]
    output: list[str] = []
    index = 0
    while index < len(tokens):
        token = _ALIASES.get(tokens[index], tokens[index])
        index += 1
        if token in _DROPPED:
            continue
        if token in ("/", r"\div"):
            output.append("<div>")
        elif token in ("ln", r"\ln") or re.fullmatch(r"\\?log_(?:\{e\}|e)", token):
            output.append("ln" if literal else "<ln>")
        elif token in (r"\cdot", r"\times", "*"):
            output.append("*")
        elif token[0].isdigit() or (token[0] == "." and len(token) > 1):
            output.append(token if literal else "<n>")
        elif token == "d" and index < len(tokens) and _is_name(tokens[index]):
            output.append("d" + tokens[index].lstrip("\\") if literal else "<d>")
            index += 1
        elif _is_name(token):
            output.append(token.lstrip("\\") if literal else "<var>")
        elif token.startswith("\\") and len(token) > 1 and token[1].isalpha():
            output.append(token[1:])
        else:
            output.append(token)
    return output


def normalize_formula(source: str, *, literal: bool = False) -> str:
    """The comparison form of one delimited TeX formula (see the notes above).

    `literal` keeps numbers and names as written, for the leak search; every other rule applies.
    """
    text = "".join(formula_tokens(source, literal=literal))
    previous = None
    while previous != text:  # parentheses around one atom add nothing: ((x)) is x
        previous = text
        text = _ATOM_PARENS.sub(lambda m: m.group(1) or m.group(2), text)
    return text


def _math_segments(text: str, masks: RegistryMasks | None, literal_numbers: bool) -> str | None:
    """The text with each formula normalised and the prose around it normalised as before, or
    None when the text holds no formula."""
    if not _FORMULA.search(text):
        return None
    pieces: list[str] = []
    cursor = 0
    for match in _FORMULA.finditer(text):
        pieces.append(
            normalize(text[cursor : match.start()], masks, literal_numbers=literal_numbers)
        )
        body = match[1] if match[1] is not None else match[2]
        pieces.append(normalize_formula(body, literal=literal_numbers))
        cursor = match.end()
    pieces.append(normalize(text[cursor:], masks, literal_numbers=literal_numbers))
    return " ".join(piece for piece in pieces if piece)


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
    pieces = _math_segments(text, masks, literal_numbers)
    if pieces is not None:
        return pieces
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


def signed_tokens(text: str) -> list[str]:
    """The tokens of `light(text)` with the minus sign kept on each number it opens (a hyphen, an en
    or em dash and the minus glyph are one sign, and a space after it, as in `- 25` inside math,
    does not detach it): the raw comparison of a set of numbers must tell -25, -11, 3, 7 from
    25, 11, 3, 7. A decimal with no leading zero (`.5`) is the number `0.5`."""
    found = []
    for token in _SIGNED_TOKEN.findall(light(text).replace("\u2212", "-")):
        token = "".join(token.split())
        if token.lstrip("-").startswith("."):
            token = token.replace(".", "0.", 1)
        found.append(token)
    return found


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
