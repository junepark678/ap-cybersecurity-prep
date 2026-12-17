"""Monospaced text for code and log blocks: LaTeX escaping and wrapping.

The template sets code and logs in IBM Plex Mono at 8.5 pt, where every character is 0.6 em
(5.1 pt) wide. The narrowest column a block can land in is 140 mm (a question body inside an option
list or a message): 396.9 pt, less 8 pt of padding. A log keeps 5 characters of gutter for its row
numbers, code keeps 2 for the continuation mark, which leaves 71 and 74 characters. The limits
below stay one or two characters under that. A line that still does not fit shows up as an
overfull box, which the render check rejects.
"""

from __future__ import annotations

LOG_COLUMNS = 70
CODE_COLUMNS = 73
TAB_WIDTH = 4
# Prefer to break after one of these characters when one falls in the last part of the line.
BREAK_AFTER = frozenset(" ,;:=&/?|)]}>")
# A preferred break must leave at least this share of the columns on the line.
MIN_FILL = 0.6

_ESCAPES = {
    "\\": r"\textbackslash{}",
    "{": r"\{",
    "}": r"\}",
    "$": r"\$",
    "&": r"\&",
    "#": r"\#",
    "^": r"\textasciicircum{}",
    "_": r"\_",
    "~": r"\textasciitilde{}",
    "%": r"\%",
}


def escape(text: str) -> str:
    """Escape text for LaTeX, keeping every space (each space becomes a control space)."""
    return "".join(r"\ " if char == " " else _ESCAPES.get(char, char) for char in text)


def escape_plain(text: str) -> str:
    """Escape short plain text (codes, numbers) for LaTeX; spaces stay ordinary spaces."""
    return "".join(_ESCAPES.get(char, char) for char in text)


def wrap(text: str, columns: int) -> list[str]:
    """Split one line into segments of at most `columns` characters.

    Joining the segments gives the line back (after tab expansion). A segment ends after a space
    or punctuation mark when one falls in its last 40 percent; otherwise the line is cut at the
    column limit.
    """
    if columns < 2:
        raise ValueError("columns must be at least 2")
    rest = text.expandtabs(TAB_WIDTH)
    segments: list[str] = []
    while len(rest) > columns:
        cut = columns
        floor = int(columns * MIN_FILL)
        for index in range(columns, floor, -1):
            if rest[index - 1] in BREAK_AFTER:
                cut = index
                break
        segments.append(rest[:cut])
        rest = rest[cut:]
    segments.append(rest)
    return segments
