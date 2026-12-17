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


_WHO_BITS = {"u": 0o700, "g": 0o070, "o": 0o007}
_CLAUSE = re.compile(r"([ugoa]*)((?:[-+=][rwxXstugo]*)+)")
_OP = re.compile(r"([-+=])([rwxXstugo]*)")


def chmod(
    mode: Mode | int | str,
    spec: str,
    *,
    is_dir: bool = False,
    umask: int = 0o022,
) -> Mode:
    """Apply a chmod mode argument to `mode` and return the result.

    `spec` is numeric (one to four octal digits; with fewer than four digits the special bits are
    cleared) or one or more comma-separated symbolic clauses `[ugoa]*([-+=][rwxXst]*|[ugo])+`.

    Symbolic rules follow GNU chmod:
    - with no who letters the clause means `a`, but bits set in `umask` are not touched
      (default umask 022; this is why `chmod +w` alone gives only the owner write access);
    - `=` first clears the named classes' rwx bits (and setuid for u, setgid for g), then adds;
    - `X` adds execute only for a directory (`is_dir`) or when some execute bit is already set;
    - a permission letter `u`, `g` or `o` copies that class's current rwx bits;
    - `s` sets setuid for u and setgid for g; `t` sets the sticky bit for o (or a, or no who).
    Clauses are applied left to right, each seeing the result of the one before it.
    """
    if isinstance(mode, Mode):
        current = mode
    elif isinstance(mode, int):
        current = Mode(mode)
    else:
        current = parse_mode_text(mode)
    bits = current.bits
    text = spec.strip()
    if not text:
        raise ChmodError("empty chmod mode")
    if re.fullmatch(r"[0-7]{1,4}", text):
        return Mode(int(text, 8))
    for clause in text.split(","):
        match = _CLAUSE.fullmatch(clause)
        if not match:
            raise ChmodError(f"cannot read chmod clause {clause!r} in {spec!r}")
        who_letters = set(match[1])
        implicit = not who_letters
        if "a" in who_letters or implicit:
            who_letters |= {"u", "g", "o"}
        who_mask = sum(_WHO_BITS[w] for w in who_letters if w in _WHO_BITS)
        locked = umask & 0o777 if implicit else 0
        start = bits
        for operator, perms in _OP.findall(match[2]):
            add = 0
            for letter in perms:
                if letter in "rwx":
                    value = {"r": 4, "w": 2, "x": 1}[letter]
                    add |= value * sum(1 << (3 * n) for n in range(3)) & who_mask
                elif letter == "X":
                    if is_dir or start & 0o111:
                        add |= 0o111 & who_mask
                elif letter == "s":
                    if "u" in who_letters:
                        add |= SETUID
                    if "g" in who_letters:
                        add |= SETGID
                elif letter == "t":
                    if "o" in who_letters:
                        add |= STICKY
                else:  # copy from u, g or o
                    shift = {"u": 6, "g": 3, "o": 0}[letter]
                    copied = (bits >> shift) & 0o7
                    add |= (copied * 0o111) & who_mask
            if operator == "=":
                bits &= ~((who_mask & ~locked) | (SETUID if "u" in who_letters else 0))
                bits &= ~(SETGID if "g" in who_letters else 0)
                bits |= add & ~locked
            elif operator == "+":
                bits |= add & ~locked
            else:
                bits &= ~(add & ~locked)
    return Mode(bits)
