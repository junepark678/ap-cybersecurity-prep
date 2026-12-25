"""What the unit 5 and unit 8 template modules share. The engine skips names starting with ``_``.

These are helpers of machine checks: reading what a hand-written question asks, and reading the
drawn curve of its figure. No ``draw`` or template ``solve`` uses them.
"""

from __future__ import annotations

import re
from pathlib import Path

from apcy.trainer.template import plain_text

CONTENT = Path(__file__).resolve().parents[5] / "trainer/content/bc"


def when_asked(wording: tuple[str, ...], check):
    """``check`` for the question it was written for. ``wording`` has one pattern for each
    paragraph of the stem, open only in the numbers and formulas the check reads, and the check
    gets the match. Any other wording is refused, so that a changed question is not solved to
    the old key. Figures and tables are left to the check, which reads them."""
    pattern = "\n".join(wording)

    def checked(question):
        lines = [plain_text([b]) for b in question.stem if b["type"] == "paragraph"]
        found = re.fullmatch(pattern, "\n".join(lines))
        if found is None or len(lines) != len(wording):
            raise ValueError(f"another question: {lines!r}")
        return check(question, found)

    return checked


def asked(*lines: str, check):
    """``when_asked`` with the wording written as printed: ``§`` marks what the check reads."""
    return when_asked(tuple("(.+?)".join(map(re.escape, line.split("§"))) for line in lines), check)


def drawn_curve(skill: str, question, curve: str = "") -> list[tuple[float, float]]:
    """The points of a curve in the question's figure, read back from the drawing: the only one,
    or the one called ``curve``."""
    (figure,) = [block for block in question.stem if block["type"] == "figure"]
    svg = (CONTENT / skill / figure["src"]).read_text(encoding="utf-8")
    frame = {
        name: float(re.search(rf'data-{name}="([-\d.]+)"', svg)[1])
        for name in ("xmin", "ymax", "left", "top", "scale")
    }
    named = rf'data-curve="{curve}"[^>]*?' if curve else ""
    (points,) = re.findall(rf'<polyline class="curve"[^>]*?{named}points="([^"]+)"', svg)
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
