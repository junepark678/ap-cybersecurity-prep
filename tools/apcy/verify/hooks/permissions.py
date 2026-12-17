"""Permission recipes."""

from __future__ import annotations

import re
from dataclasses import dataclass

from apcy.verify.helpers import permissions as perm
from apcy.verify.items import ParsedItem, Run
from apcy.verify.registry import hook

DEFAULT_UMASK = 0o022

# Flags that do not change the mode. `-w` and `-x` are modes (remove write, remove execute), not
# flags, and so is whatever follows a bare `--`. Any other `--option` (`--reference=f`) changes
# what the command means and is not supported.
_SHORT_FLAGS = re.compile(r"-[Rvcf]+")
_LONG_FLAGS = {"--recursive", "--verbose", "--changes", "--silent", "--quiet"}
_CHMOD_WORD = re.compile(r"\bchmod\b")
_ARGUMENT = re.compile(r"[ \t]+(\S+)")
_PUNCTUATION = ".,;:?!)"

_LISTING_TYPED = re.compile(r"(?<![-\w])([-dlcbps])([-rwxsStT]{9})(?![-\w])")
_LISTING_BARE = re.compile(r"(?<![-\w])[-rwxsStT]{9}(?![-\w])")
# A bare octal is a mode only right after the word `mode` or `permissions` (`has mode 640`,
# `mode is 0644`, `permissions: 750`), and never when a unit follows (`mode 1024 bytes`).
_AFTER_MODE = re.compile(
    r"\b(?:mode|permissions?)(?:\s+(?:is|was|are|of|to|=|set\s+to|currently|now))*\s*[:=]?\s*"
    r"([0-7]{3,4})(?!\w)(?!\.\d)(?!\s+(?:bytes?|[kmg]b|kib|mib|lines?|characters?|files?)\b)",
    re.IGNORECASE,
)
# In a code block a bare octal must be a line of its own (`640`, `mode: 0640`).
_OCTAL_LINE = re.compile(r"[ \t]*(?:mode\s*[:=]?\s*)?([0-7]{3,4})[ \t]*", re.IGNORECASE)
_UMASK_WORD = re.compile(r"\bumask\b", re.IGNORECASE)
_UMASK_VALUE = re.compile(
    r"\bumask(?:\s+(?:is|was|of|to|set\s+to|=)|\s*[:=])*\s*([0-7]{3,4})(?!\w)(?!\.\d)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Command:
    """The one `chmod` command printed: its mode argument and where the command lies."""

    spec: str
    span: range


def _flat(runs: list[Run]) -> tuple[str, list[tuple[int, int, Run]]]:
    """The runs joined into one string, with the span each run occupies."""
    text, spans = "", []
    for run in runs:
        spans.append((len(text), len(text) + len(run.text), run))
        text += run.text
    return text, spans


def find_command(text: str) -> Command:
    """The single `chmod [flags] [--] <mode> ...` command in the text.

    Flags that leave the mode alone are skipped; a bare `--` ends the options, so `chmod -- -w f`
    has the mode `-w`. An unsupported option, a missing mode, or more than one chmod command is
    an error: the hook never guesses which command the question means.
    """
    commands = []
    for word in _CHMOD_WORD.finditer(text):
        position, options_ended = word.end(), False
        while True:
            found = _ARGUMENT.match(text, position)
            if not found:
                raise perm.ChmodError("`chmod` is printed with no mode after it")
            token, position = found.group(1).rstrip(_PUNCTUATION), found.end()
            if not options_ended:
                if token == "--":
                    options_ended = True
                    continue
                if _SHORT_FLAGS.fullmatch(token) or token in _LONG_FLAGS:
                    continue
                if token.startswith("--"):
                    raise perm.ChmodError(f"chmod option {token!r} is not supported")
            break
        commands.append(Command(token, range(word.start(), position)))
    if not commands:
        raise perm.ChmodError("no `chmod <mode>` command is printed with the question")
    if len(commands) > 1:
        raise perm.ChmodError(f"{len(commands)} chmod commands are printed; print exactly one")
    return commands[0]


def printed_umask(text: str) -> int:
    """The umask the question prints (`umask 000`, `umask is 0027`), or the default 022.

    A umask that is mentioned but not written as octal digits (`umask -S`, `umask u=rwx`), or two
    different values, is an error.
    """
    values: dict[int, str] = {}
    for word in _UMASK_WORD.finditer(text):
        found = _UMASK_VALUE.match(text, word.start())
        if not found:
            raise perm.ChmodError(
                "the umask is mentioned but no octal value (`umask 022`) follows it"
            )
        value = int(found.group(1), 8)
        if value > 0o777:
            raise perm.ChmodError(f"umask {found.group(1)} is out of range")
        values[value] = found.group(1)
    if len(values) > 1:
        raise perm.ChmodError(
            f"{len(values)} different umasks are printed ({', '.join(values.values())}); "
            "print exactly one"
        )
    return next(iter(values), DEFAULT_UMASK)


def start_mode(
    command: Command, text: str, spans: list[tuple[int, int, Run]]
) -> tuple[perm.Mode, bool]:
    """The starting mode and whether it is a directory's, from the printed material only.

    Listings (`-rw-r-----`, `drwxr-x---` or nine letters) are looked for first. Only when none is
    printed is a bare octal accepted, and then only right after the word `mode` or `permissions`,
    or as a line of its own in a code block (a date such as 2026 or a size such as `1024` bytes is
    never a mode). The chmod argument itself is not a starting mode. More than one distinct
    candidate is a defect of the question.
    """
    listings: dict[tuple[str, int], str] = {}
    for found in _LISTING_TYPED.finditer(text):
        mode = perm.decode(found.group(0)).mode
        listings[(found.group(1), mode.bits)] = found.group(0)
    for found in _LISTING_BARE.finditer(text):
        mode = perm.decode(found.group(0)).mode
        listings[("-", mode.bits)] = found.group(0)
    if listings:
        if len(listings) > 1:
            raise perm.ChmodError(
                f"{len(listings)} different starting listings are printed "
                f"({', '.join(listings.values())}); print exactly one"
            )
        ((kind, bits),) = listings
        return perm.Mode(bits), kind == "d"
    candidates: dict[int, str] = {}
    for start, _, run in spans:
        if run.kind != "codeblock":
            continue
        offset = 0
        for line in run.text.splitlines(keepends=True):
            found = _OCTAL_LINE.fullmatch(line.rstrip("\r\n"))
            if found and start + offset + found.start(1) not in command.span:
                candidates[int(found.group(1), 8)] = found.group(1)
            offset += len(line)
    for found in _AFTER_MODE.finditer(text):
        if found.start(1) in command.span:
            continue
        candidates[int(found.group(1), 8)] = found.group(1)
    if not candidates:
        raise perm.ChmodError("no starting mode is printed with the question")
    if len(candidates) > 1:
        raise perm.ChmodError(
            f"{len(candidates)} possible starting modes are printed "
            f"({', '.join(candidates.values())}); print exactly one"
        )
    ((bits, _),) = candidates.items()
    return perm.Mode(bits), False


@hook("permissions.chmod-result")
def chmod_result(item: ParsedItem) -> list[bool]:
    """The question prints a long-listing line or mode (`-rw-r----- 1 ...` or `640`) and a
    `chmod <mode>` command; each option gives a resulting mode as nine letters, a listing line or
    octal digits. The option satisfied is the mode after the command.

    The start mode is the one printed listing; with no listing it is the one bare octal written
    right after the word `mode` or `permissions` or alone on a line of a code block. Two different
    candidates is a finding. A directory listing (type letter `d`) makes `X` and the special bits
    behave as for directories. `chmod -R`, `-v`, `-c` and `-f` are skipped and `--` ends the
    options (`chmod -- -w f` has the mode `-w`); another option, or a second chmod command, is a
    finding. A symbolic mode with no who letter depends on the umask: the question's `umask 000`
    (octal, written once) is used, and with none printed the usual 022.
    """
    text, spans = _flat(item.printed_runs())
    command = find_command(text)
    umask = printed_umask(text)
    start, is_dir = start_mode(command, text, spans)
    result = perm.chmod(start, command.spec, is_dir=is_dir, umask=umask)
    flags = []
    for option in item.options:
        found = perm.find_mode(option.text)
        flags.append(found is not None and found.bits == result.bits)
    return flags
