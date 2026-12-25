"""What the unit 5 and unit 8 template modules share. The engine skips names starting with ``_``.

These are helpers of machine checks: reading what a hand-written question asks, and reading the
drawn curve of its figure. No ``draw`` or template ``solve`` uses them.
"""

from __future__ import annotations

import re
from pathlib import Path

from apcy.trainer.template import plain_text

CONTENT = Path(__file__).resolve().parents[5] / "trainer/content/bc"


def asked(question, line: str) -> None:
    """Refuses a question whose last paragraph is not ``line``, so that a changed question is
    not solved to the old key."""
    found = plain_text([question.stem[-1]])
    if found != line:
        raise ValueError(f"another question: {found!r}")


def said(question, pattern: str) -> re.Match:
    """``fullmatch`` of the question's paragraphs, figure and tables left out."""
    text = plain_text([block for block in question.stem if block["type"] == "paragraph"])
    found = re.fullmatch(pattern, text)
    if found is None:
        raise ValueError(f"a question this does not know: {text!r}")
    return found


def drawn_curve(skill: str, question) -> list[tuple[float, float]]:
    """The points of the one curve in the question's figure, read back from the drawing."""
    (figure,) = [block for block in question.stem if block["type"] == "figure"]
    svg = (CONTENT / skill / figure["src"]).read_text(encoding="utf-8")
    frame = {
        name: float(re.search(rf'data-{name}="([-\d.]+)"', svg)[1])
        for name in ("xmin", "ymax", "left", "top", "scale")
    }
    (points,) = re.findall(r'<polyline class="curve"[^>]*points="([^"]+)"', svg)
    drawn = []
    for pair in points.split():
        x, y = (float(value) for value in pair.split(","))
        drawn.append(
            (
                (x - frame["left"]) / frame["scale"] + frame["xmin"],
                frame["ymax"] - (y - frame["top"]) / frame["scale"],
            )
        )
    return drawn


def crossings(points: list[tuple[float, float]], level: float = 0.0) -> list[tuple[float, int]]:
    """Where a drawn graph passes from one side of ``level`` to the other: (x, 1 upward or -1
    downward). A graph that only touches the level is left out."""
    found, before, touched = [], None, None
    for x, y in ((x, y - level) for x, y in points):
        if abs(y) < 1e-6:
            touched = x if touched is None else touched
            continue
        if before and (before[1] > 0) != (y > 0):
            x0, y0 = before
            where = touched if touched is not None else x0 - y0 * (x - x0) / (y - y0)
            found.append((round(where, 6), 1 if y > 0 else -1))
        before, touched = (x, y), None
    return found
