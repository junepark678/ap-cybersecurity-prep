"""The score worksheet's percentage composite, computed exactly and rounded only for display.

composite = MC correct x 70 / N + FR points x 30 / P, where N is the number of Section I questions
(60 on a full exam) and P the Section II points (14 on a full exam). The weights are 70 and 30
percent. No official cut scores exist, so the worksheet never maps the percentage to a 1-5 score.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

MC_WEIGHT = 70
FR_WEIGHT = 30
PLACES = 2


@dataclass(frozen=True)
class Row:
    correct: int
    questions: int
    points: int
    max_points: int
    mc: Fraction
    fr: Fraction

    @property
    def total(self) -> Fraction:
        return self.mc + self.fr


def composite(correct: int, questions: int, points: int, max_points: int) -> Row:
    if not 0 <= correct <= questions or not 0 <= points <= max_points:
        raise ValueError("score out of range")
    return Row(
        correct,
        questions,
        points,
        max_points,
        Fraction(correct * MC_WEIGHT, questions),
        Fraction(points * FR_WEIGHT, max_points),
    )


def display(value: Fraction, places: int = PLACES) -> str:
    """Round half up to `places` decimals, from the exact value."""
    scale = 10**places
    scaled = value * scale
    whole = (scaled.numerator * 2 + scaled.denominator) // (scaled.denominator * 2)
    sign = "-" if whole < 0 else ""
    whole = abs(whole)
    if places == 0:
        return f"{sign}{whole}"
    return f"{sign}{whole // scale}.{whole % scale:0{places}d}"


def partial_case(questions: int, max_points: int) -> tuple[int, int]:
    """A partial score that is neither empty nor full: 41 of 60 and 9 of 14 on a full exam."""
    correct = min(questions - 1, max(1, (questions * 41) // 60))
    points = min(max_points - 1, max(1, (max_points * 9) // 14))
    return correct, points


def worked_rows(questions: int, max_points: int) -> list[Row]:
    correct, points = partial_case(questions, max_points)
    return [
        composite(0, questions, 0, max_points),
        composite(questions, questions, max_points, max_points),
        composite(correct, questions, points, max_points),
    ]


def formula_text(questions: int, max_points: int) -> str:
    return (
        f"Composite = MC correct × {MC_WEIGHT}/{questions} + FR points × {FR_WEIGHT}/{max_points}"
    )


def row_cells(row: Row) -> list[str]:
    """The printed cells of one worked row; the render check parses them back."""
    return [
        f"{row.correct} of {row.questions}",
        display(row.mc),
        f"{row.points} of {row.max_points}",
        display(row.fr),
        display(row.total),
    ]
