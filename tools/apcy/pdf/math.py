"""Select a covered print font for literal text embedded in math."""

import subprocess
from functools import cache
from pathlib import Path

from apcy.mathprint import escape_literal

FONTS = Path(__file__).with_name("fonts")
MATH_FONT = "latinmodern-math.otf"


def resolved_math_font() -> Path:
    resolved = subprocess.check_output(["kpsewhich", MATH_FONT], text=True).strip()
    if not resolved:
        raise ValueError(f"TeX could not resolve {MATH_FONT}")
    return Path(resolved)


@cache
def cmap(path: Path) -> frozenset[int]:
    """Read the OpenType cmap with Fontconfig, which the print image already uses."""
    ranges = subprocess.check_output(
        ["fc-query", "--format", "%{charset}", path], text=True
    ).split()
    points = set()
    for entry in ranges:
        first, _, last = entry.partition("-")
        points.update(range(int(first, 16), int(last or first, 16) + 1))
    return frozenset(points)


def literal_math_text(value: str, owner: str) -> str:
    if value.isascii():
        return escape_literal(value)
    serif = cmap(FONTS / "SourceSerif4-Regular.otf")
    result = []
    for char in value:
        code = ord(char)
        if code in serif:
            result.append(escape_literal(char))
        elif code in cmap(resolved_math_font()):
            result.append(rf"\printmathchar{{{code}}}")
        else:
            raise ValueError(f"{owner}: missing print glyph U+{code:04X} in math text")
    # Pin the text face whose cmap was checked, including in a bold study heading.
    return r"{\rmfamily\mdseries\upshape " + "".join(result) + "}"
