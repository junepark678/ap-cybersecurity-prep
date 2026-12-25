"""Sample for authors: a geometric series, proved by summing the printed terms."""

from __future__ import annotations

from fractions import Fraction
from random import Random

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import Draft, Printed, Reject, Template, formulas, math, paragraph

SKILL = "bc-u10-geometric"


def draw(rng: Random, level: str) -> Draft:
    ratio = Fraction(rng.choice((1, 2, 3)), rng.choice((4, 5, 7)))
    if level == "hard":
        ratio = -ratio
    first = rng.randint(2, 12)
    key = first / (1 - ratio)
    if key == first:
        raise Reject("the sum is the first term")
    answer = distract.choices(
        key,
        [
            (key - first, "The sum starts at n = 0, so the first term counts."),
            (first / (1 + ratio), "The denominator is 1 minus the ratio."),
            (first / ratio, "Divide by 1 minus the ratio, not by the ratio."),
            (first * ratio / (1 - ratio), "This begins with the second term."),
            (1 / (1 - ratio), "The first term multiplies the whole series."),
        ],
        why="A geometric series with |r| < 1 sums to the first term over 1 - r.",
    )
    r = mathwrite.number(ratio)
    return Draft(
        stem=[
            paragraph("What is the sum of this series?"),
            math(rf"\sum_{{n=0}}^{{\infty}} {first} \left({r}\right)^n", display=True),
        ],
        answer=answer,
        explanation=[math(rf"S = {mathwrite.number(key)}")],
    )


def solve(q: Printed) -> mathread.mpmath.mpf:
    (tex,) = formulas(q.stem)
    return mathread.read_sum(tex)


TEMPLATES = [Template("t1", 1, ("medium", "hard"), draw, solve, est_seconds=50, author="sample")]
