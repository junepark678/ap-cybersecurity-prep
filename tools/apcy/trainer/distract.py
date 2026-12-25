"""Build wrong options and near values from the mistakes that lead to them.

Each mistake is ``(value, feedback)`` or ``(value, feedback, trap)``, listed with the likeliest
first. A mistake that happens to give the right answer, or repeats another, is left out; a draw
with too few real mistakes is rejected.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from fractions import Fraction

from apcy.trainer import mathwrite
from apcy.trainer.template import Choices, Near, Option, Reject, math


def _shown(value):
    """Text stays text; a number becomes a formula, so Cybersecurity passes ``show=str``."""
    if isinstance(value, (int, Fraction)):
        return math(mathwrite.number(value))
    return value


def _distinct(right, mistakes: Iterable[Sequence], show: Callable) -> list[tuple]:
    used_values = [right]
    used_shown = [show(right)]
    found = []
    for value, feedback, *trap in mistakes:
        shown = show(value)
        if value in used_values or shown in used_shown:
            continue
        used_values.append(value)
        used_shown.append(shown)
        found.append((value, shown, feedback, trap[0] if trap else None))
    return found


def choices(
    right,
    mistakes: Iterable[Sequence],
    *,
    why: str,
    show: Callable = _shown,
    order: str = "shuffle",
    trap: str | None = None,
) -> Choices:
    """The key and the first three real mistakes. ``show`` turns a value into option content.

    ``order="fixed"`` lists the values from smallest to largest.
    """
    wrong = _distinct(right, mistakes, show)[:3]
    if len(wrong) < 3:
        raise Reject("fewer than three different wrong options")
    rows = [(right, Option(show(right), why, True))]
    rows += [
        (value, Option(shown, feedback, False, trap)) for value, shown, feedback, trap in wrong
    ]
    if order == "fixed":
        rows.sort(key=lambda row: row[0])
    return Choices(tuple(option for _, option in rows), order)


def near(
    right, mistakes: Iterable[Sequence], *, minimum: int = 2, most: int = 3
) -> tuple[Near, ...]:
    """Near values for a typed answer. ``right`` and the values are strings or exact numbers."""
    found = _distinct(right, mistakes, str)[:most]
    if len(found) < minimum:
        raise Reject("too few different near values")
    return tuple(Near(shown, feedback, trap) for _, shown, feedback, trap in found)
