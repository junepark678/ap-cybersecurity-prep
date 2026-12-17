"""Permission recipes."""

from __future__ import annotations

import re

from apcy.verify.helpers import permissions as perm
from apcy.verify.items import ParsedItem, Run
from apcy.verify.registry import hook

# `chmod [flags] <mode>`: only the flags that do not change the mode are skipped. `-w` and `-x`
# are modes (remove write, remove execute), not flags.
_COMMAND = re.compile(
    r"\bchmod\s+(?:(?:-[Rvcf]+|--(?:recursive|verbose|changes|silent|quiet))\s+)*([^\s]+)"
)
_LISTING_TYPED = re.compile(r"(?<![-\w])([-dlcbps])([-rwxsStT]{9})(?![-\w])")
_LISTING_BARE = re.compile(r"(?<![-\w])[-rwxsStT]{9}(?![-\w])")
_OCTAL = re.compile(r"(?<![\w.])[0-7]{3,4}(?![\w.])")
_AFTER_MODE = re.compile(r"\bmode(?:\s+(?:is|was|of|=)|\s*:)?\s*`?([0-7]{3,4})\b")


def _flat(runs: list[Run]) -> tuple[str, list[tuple[int, int, Run]]]:
    """The runs joined into one string, with the span each run occupies."""
    text, spans = "", []
    for run in runs:
        spans.append((len(text), len(text) + len(run.text), run))
        text += run.text
    return text, spans


def start_mode(
    command: re.Match[str], text: str, spans: list[tuple[int, int, Run]]
) -> tuple[perm.Mode, bool]:
    """The starting mode and whether it is a directory's, from the printed material only.

    Listings (`-rw-r-----`, `drwxr-x---` or nine letters) are looked for first. Only when none is
    printed is a bare octal accepted, and then only inside inline code or a code block or right
    after the word `mode` (a date such as 2026 or a size such as 1024 is never a mode). The
    chmod argument itself is not a starting mode. More than one distinct candidate is a defect of
    the question.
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
    taken = range(*command.span(0))
    candidates: dict[int, str] = {}
    for start, end, run in spans:
        if run.kind not in ("code", "codeblock"):
            continue
        for found in _OCTAL.finditer(run.text):
            position = start + found.start()
            if position in taken:
                continue
            candidates[int(found.group(0), 8)] = found.group(0)
    for found in _AFTER_MODE.finditer(text):
        if found.start(1) in taken:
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

    The start mode is the one printed listing; with no listing it is the one bare octal written in
    code or after the word `mode`. Two different candidates is a finding. A directory listing
    (type letter `d`) makes `X` and the special bits behave as for directories. `chmod -R`, `-v`,
    `-c` and `-f` are skipped; `-w` and the like are modes.
    """
    text, spans = _flat(item.printed_runs())
    command = _COMMAND.search(text)
    if not command:
        raise perm.ChmodError("no `chmod <mode>` command is printed with the question")
    start, is_dir = start_mode(command, text, spans)
    result = perm.chmod(start, command.group(1), is_dir=is_dir)
    flags = []
    for option in item.options:
        found = perm.find_mode(option.text)
        flags.append(found is not None and found.bits == result.bits)
    return flags
