"""Sample for authors: a linear equation, proved from two exact values of each side."""

from __future__ import annotations

from fractions import Fraction
from random import Random

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import Draft, Printed, Reject, Template, formulas, math, paragraph

SKILL = "sat-m-a-01"


def draw(rng: Random, level: str) -> Draft:
    a, c = rng.sample(range(2, 10), 2)
    b = rng.choice([n for n in range(-9, 10) if n])
    solution = Fraction(rng.randint(-9, 9))
    if level == "medium":
        solution /= rng.choice((2, 3, 4))
    d = a * (solution + b) - c * solution
    if d.denominator != 1 or not d or not solution:
        raise Reject("keep whole, non-zero constants")
    answer = distract.choices(
        solution,
        [
            (Fraction(d - b, a - c), "Multiply both terms inside the brackets by the factor."),
            (Fraction(d + a * b, a - c), "Moving a constant across changes its sign."),
            (Fraction(d - a * b, a + c), "Moving the x term across changes its sign."),
            (-solution, "Check the sign when dividing."),
            (solution + b, "This is the value of the bracket, not of x."),
        ],
        why="It makes both sides equal.",
    )
    left = rf"{a}\left({mathwrite.linear(1, b)}\right)"
    return Draft(
        stem=[
            paragraph("What value of x satisfies this equation?"),
            math(f"{left} = {mathwrite.linear(c, d)}", display=True),
        ],
        answer=answer,
        explanation=[math(f"x = {mathwrite.number(solution)}")],
    )


def solve(q: Printed) -> Fraction:
    (tex,) = formulas(q.stem)
    left, right = mathread.read_equation(tex)

    def gap(x: int) -> Fraction:
        return left.exact(x) - right.exact(x)

    # A linear difference is fixed by its values at 0 and 1.
    return -gap(0) / (gap(1) - gap(0))


TEMPLATES = [Template("t1", 1, ("easy", "medium"), draw, solve, est_seconds=50, author="sample")]
