"""Long-listing permission strings and `chmod` (numeric and symbolic)."""

from __future__ import annotations

import re
from dataclasses import dataclass

__all__ = [
    "ChmodError",
    "Decoded",
    "Mode",
    "Triplet",
    "chmod",
    "decode",
    "find_mode",
    "parse_mode_text",
]

SETUID = 0o4000
SETGID = 0o2000
STICKY = 0o1000
FILE_TYPES = "-dlcbps"


class ChmodError(ValueError):
    """A permission string or chmod clause that cannot be read."""


@dataclass(frozen=True)
class Triplet:
    read: bool
    write: bool
    execute: bool

    @property
    def letters(self) -> str:
        return (
            ("r" if self.read else "-")
            + ("w" if self.write else "-")
            + ("x" if self.execute else "-")
        )

    @property
    def digit(self) -> int:
        return (4 if self.read else 0) + (2 if self.write else 0) + (1 if self.execute else 0)


@dataclass(frozen=True)
class Mode:
    """Permission bits 0o0000 to 0o7777 (setuid, setgid and sticky above the rwx digits)."""

    bits: int

    def __post_init__(self) -> None:
        if not 0 <= self.bits <= 0o7777:
            raise ChmodError(f"mode out of range: {self.bits:o}")

    def _triplet(self, shift: int) -> Triplet:
        value = (self.bits >> shift) & 0o7
        return Triplet(bool(value & 4), bool(value & 2), bool(value & 1))

    @property
    def owner(self) -> Triplet:
        return self._triplet(6)

    @property
    def group(self) -> Triplet:
        return self._triplet(3)

    @property
    def others(self) -> Triplet:
        return self._triplet(0)

    @property
    def octal(self) -> str:
        """Three digits, or four when a special bit is set (`750`, `4755`)."""
        return format(self.bits, "04o") if self.bits & 0o7000 else format(self.bits, "03o")

    def symbolic(self, file_type: str = "-") -> str:
        """The nine permission letters, with s, S, t, T for special bits, after a type letter."""
        text = ""
        for shift, special, small in ((6, SETUID, "s"), (3, SETGID, "s"), (0, STICKY, "t")):
            triplet = self._triplet(shift)
            text += triplet.letters[:2]
            if self.bits & special:
                text += small if triplet.execute else small.upper()
            else:
                text += "x" if triplet.execute else "-"
        return file_type + text


@dataclass(frozen=True)
class Decoded:
    file_type: str | None
    owner: Triplet
    group: Triplet
    others: Triplet
    setuid: bool
    setgid: bool
    sticky: bool
    mode: Mode


_LISTING = re.compile(r"^([-dlcbps])?([-rwxsStT]{9})[.+@]?$")


def decode(text: str) -> Decoded:
    """Decode `-rwxr-x---` (with a file-type letter) or `rwxr-x---` into its three classes.

    A trailing `.`, `+` or `@` (security-context or ACL marker) is accepted and ignored.
    """
    match = _LISTING.match(text.strip())
    if not match:
        raise ChmodError(f"not a permission string: {text!r}")
    file_type, letters = match.groups()
    bits = 0
    for index, char in enumerate(letters):
        shift = 6 - 3 * (index // 3)
        position = index % 3
        if position == 0:
            allowed, on = "r-", "r"
        elif position == 1:
            allowed, on = "w-", "w"
        else:
            allowed = {0: "xsS-", 1: "xsS-", 2: "xtT-"}[index // 3]
            on = "x"
        if char not in allowed:
            raise ChmodError(f"{char!r} is not valid at position {index + 1} of {text!r}")
        value = 4 >> position
        if char == on:
            bits |= value << shift
        elif char in "st":  # special bit and execute
            bits |= value << shift
        if char in "sStT":
            bits |= {0: SETUID, 1: SETGID, 2: STICKY}[index // 3]
    mode = Mode(bits)
    return Decoded(
        file_type,
        mode.owner,
        mode.group,
        mode.others,
        bool(bits & SETUID),
        bool(bits & SETGID),
        bool(bits & STICKY),
        mode,
    )


def parse_mode_text(text: str) -> Mode:
    """A mode written as octal digits (`644`, `0755`, `4755`) or as permission letters."""
    stripped = text.strip()
    if re.fullmatch(r"[0-7]{3,4}", stripped):
        return Mode(int(stripped, 8))
    return decode(stripped).mode


_FIND = (
    re.compile(r"(?<![-\w])[-dlcbps][-rwxsStT]{9}(?![-\w])"),
    re.compile(r"(?<![-\w])[-rwxsStT]{9}(?![-\w])"),
    re.compile(r"(?<![\w.])(?:0?[0-7]{3}|[0-7]{4})(?!\w)(?!\.\d)"),
)


def find_mode(text: str) -> Mode | None:
    """The first mode written anywhere in `text`: a ten-letter listing, nine letters, or octal."""
    for pattern in _FIND:
        match = pattern.search(text)
        if match:
            try:
                return parse_mode_text(match.group(0))
            except ChmodError:
                continue
    return None


# `chmod` is a port of the mode arithmetic of GNU coreutils (lib/modechange.c: `mode_compile` and
# `mode_adjust`), so special bits and the umask behave as the system `chmod` does. The tests run
# the system `chmod` on temporary files (umask 022) and compare.
_AFFECTED = {"u": SETUID | 0o700, "g": SETGID | 0o070, "o": STICKY | 0o007, "a": 0o7777}
_COPY_SOURCE = {"u": 0o700, "g": 0o070, "o": 0o007}
_RWX = {"r": 0o444, "w": 0o222, "x": 0o111}
_CLAUSE = re.compile(r"([ugoa]*)((?:[-+=](?:[ugo]|[rwxXst]*))+)")
_OP = re.compile(r"([-+=])([ugo]|[rwxXst]*)")


@dataclass(frozen=True)
class _Change:
    op: str
    flag: str  # "plain", "copy" (u/g/o source) or "x" (X)
    affected: int
    value: int
    mentioned: int


def _parse_changes(spec: str) -> list[_Change]:
    text = spec.strip()
    if not text:
        raise ChmodError("empty chmod mode")
    if re.fullmatch(r"[0-7]+", text):
        value = int(text, 8)
        if value > 0o7777:
            raise ChmodError(f"octal mode out of range: {spec!r}")
        # Fewer than five digits leave the setuid and setgid bits of a directory alone unless
        # the mode gives them.
        mentioned = ((value & (SETUID | SETGID)) | STICKY | 0o777) if len(text) < 5 else 0o7777
        return [_Change("=", "plain", 0o7777, value, mentioned)]
    changes: list[_Change] = []
    for clause in text.split(","):
        match = _CLAUSE.fullmatch(clause)
        if not match:
            raise ChmodError(f"cannot read chmod clause {clause!r} in {spec!r}")
        affected = 0
        for letter in match[1]:
            affected |= _AFFECTED[letter]
        for operator, letters in _OP.findall(match[2]):
            flag, value = "plain", 0
            if letters in ("u", "g", "o"):
                flag, value = "copy", _COPY_SOURCE[letters]
            else:
                for letter in letters:
                    if letter in _RWX:
                        value |= _RWX[letter]
                    elif letter == "X":
                        flag = "x"
                    elif letter == "s":
                        value |= SETUID | SETGID
                    else:  # t
                        value |= STICKY
            mentioned = affected & value if affected else value
            changes.append(_Change(operator, flag, affected, value, mentioned))
    return changes


def chmod(
    mode: Mode | int | str,
    spec: str,
    *,
    is_dir: bool = False,
    umask: int = 0o022,
) -> Mode:
    """Apply a chmod mode argument to `mode` and return the result.

    `spec` is numeric (octal, up to 7777) or one or more comma-separated symbolic clauses
    `[ugoa]*([-+=]([rwxXst]*|[ugo]))+`. The arithmetic is that of GNU coreutils `chmod`:

    - a clause with no who letters is limited to the bits the umask does not protect
      (default umask 022), and `=` with no who letters first clears every bit;
    - `=` with who letters clears the named classes first: `u` takes the setuid bit with it, `g`
      the setgid bit, `o` the sticky bit and `a` all three (`o=r` on 1777 gives 0774);
    - `X` adds execute only for a directory or when some execute bit is already set;
    - `u`, `g` or `o` as the permission copies that class's rwx bits, as they are at that point;
    - `s` sets setuid for `u` and setgid for `g`, `t` sets the sticky bit for `o` or `a`; with no
      who letters they follow the umask rule above;
    - on a directory (`is_dir`) the setuid and setgid bits change only when the clause or a
      numeric mode of five digits names them;
    - clauses and operators apply left to right, each seeing the result of the one before.
    """
    if isinstance(mode, Mode):
        current = mode
    elif isinstance(mode, int):
        current = Mode(mode)
    else:
        current = parse_mode_text(mode)
    bits = current.bits
    for change in _parse_changes(spec):
        omit = (SETUID | SETGID if is_dir else 0) & ~change.mentioned
        value = change.value
        if change.flag == "copy":
            value &= bits
            value |= (
                (0o444 if value & 0o444 else 0)
                | (0o222 if value & 0o222 else 0)
                | (0o111 if value & 0o111 else 0)
            )
        elif change.flag == "x" and (bits & 0o111 or is_dir):
            value |= 0o111
        value &= (change.affected if change.affected else ~umask) & ~omit
        if change.op == "=":
            preserved = (~change.affected if change.affected else 0) | omit
            bits = (bits & preserved) | value
        elif change.op == "+":
            bits |= value
        else:
            bits &= ~value
        bits &= 0o7777
    return Mode(bits)
