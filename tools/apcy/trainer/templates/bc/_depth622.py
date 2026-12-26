"""What the machine checks of the written questions of #622 share: they read the whole page.

A check matches every block of the question against a pattern that leaves open only the numbers
and formulas it works with, so a changed word or an unread number is refused.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from fractions import Fraction

from apcy.trainer.template import plain_text
from apcy.trainer.templates.bc._shared import graph_side, graph_value, segments

NUMBER = r"(-?\d+(?:\.\d+)?)"


def block(entry: dict) -> str:
    """One block of a question as one line: its text, formula, table or figure description."""
    if entry["type"] == "figure":
        return "FIGURE " + entry["long_description"]
    if entry["type"] == "table":
        rows = [entry["columns"], *entry["rows"]]
        return "TABLE " + " // ".join(" | ".join(row) for row in rows)
    return plain_text([entry])


def page(q, *patterns: str) -> list[str]:
    """The groups of all the patterns, one pattern for each block, in order."""
    blocks = [block(entry) for entry in q.stem]
    if len(blocks) != len(patterns):
        raise ValueError(f"the question has {len(blocks)} blocks, not {len(patterns)}")
    found: list[str] = []
    for said, pattern in zip(blocks, patterns, strict=True):
        match = re.fullmatch(pattern, said)
        if match is None:
            raise ValueError(f"a block this does not know: {said!r}")
        found += match.groups()
    return found


def option(q, pattern: str) -> str:
    """The id of the one option whose text matches."""
    (only,) = (
        name for name, content in q.options.items() if re.fullmatch(pattern, plain_text(content))
    )
    return only


def number(value) -> str:
    value = Fraction(value)
    return str(value)


def table(said: str) -> list[list[str]]:
    """The rows of a table block, header first, without formula marks."""
    return [
        [cell.replace(r"\(", "").replace(r"\)", "") for cell in row.split(" | ")]
        for row in said.removeprefix("TABLE ").split(" // ")
    ]


def graphs(said: str, gaps: bool = False) -> dict[str, list]:
    """The pieces of every graph that a figure description lists.

    A graph is a function: its pieces neither overlap nor, unless ``gaps``, leave a hole in x, and
    at a joint at most one value is drawn.
    """
    found = re.findall(
        r"The graph of (\w'?) is made of straight segments: (.*?)\.(?= The graph of |$)", said
    )
    if not found:
        raise ValueError(f"no graph in {said!r}")
    drawn = {name: segments("x: " + pieces + ".") for name, pieces in found}
    for pieces in drawn.values():
        lines = sorted(piece for piece in pieces if piece[0] != piece[2])
        for one, two in zip(lines, lines[1:]):
            if two[0] < one[2] or (two[0] > one[2] and not gaps):
                raise ValueError("the pieces do not join")
        for x in ends(pieces):
            graph_value(pieces, x)
    return drawn


def sides(pieces: list, x) -> tuple:
    return graph_side(pieces, x, -1), graph_side(pieces, x, 1)


def value(pieces: list, x):
    return graph_value(pieces, x)


def ends(pieces: list) -> list[Fraction]:
    """Every x where a piece starts or stops."""
    return sorted({piece[i] for piece in pieces for i in (0, 2)})


def checks(**named: Callable) -> dict[str, Callable]:
    return named
