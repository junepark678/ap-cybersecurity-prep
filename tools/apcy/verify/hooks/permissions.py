"""Permission recipes."""

from __future__ import annotations

import re

from apcy.verify.helpers import permissions as perm
from apcy.verify.items import ParsedItem
from apcy.verify.registry import hook

_COMMAND = re.compile(r"\bchmod\s+(?:-\w+\s+)*([^\s]+)")


@hook("permissions.chmod-result")
def chmod_result(item: ParsedItem) -> list[bool]:
    """The question prints a long-listing line or mode (`-rw-r----- 1 ...` or `640`) and a
    `chmod <mode>` command; each option gives a resulting mode as nine letters, a listing line or
    octal digits. The option satisfied is the mode after the command.

    The start mode is the first listing or mode found in the printed material before the
    command; a directory listing (type letter `d`) makes `X` behave as for directories.
    """
    text = item.printed_text
    command = _COMMAND.search(text)
    if not command:
        raise perm.ChmodError("no `chmod <mode>` command is printed with the question")
    before = text[: command.start()]
    after = text[command.end() :]
    start = perm.find_mode(before) or perm.find_mode(after)
    if start is None:
        raise perm.ChmodError("no starting mode is printed with the question")
    listing = re.search(r"(?<![-\w])([-dlcbps])[-rwxsStT]{9}(?![-\w])", before + " " + after)
    result = perm.chmod(start, command.group(1), is_dir=bool(listing and listing.group(1) == "d"))
    flags = []
    for option in item.options:
        found = perm.find_mode(option.text)
        flags.append(found is not None and found.bits == result.bits)
    return flags
