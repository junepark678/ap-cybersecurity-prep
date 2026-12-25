"""Sample for authors: an accumulation function, proved by differentiating the printed integral."""

from __future__ import annotations

from fractions import Fraction
from random import Random

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import Draft, Printed, Template, formulas, math, paragraph

SKILL = "bc-u6-accumulation-function"


def draw(rng: Random, level: str) -> Draft:
    a, b, start = rng.randint(2, 6), rng.choice((-7, -5, -4, -3, 3, 4, 5, 7)), rng.randint(0, 1)
    at = rng.randint(2, 5) if level == "easy" else rng.randint(-4, -1)
    integrand = mathwrite.polynomial({2: a, 1: b}, "t")
    key = a * at**2 + b * at

    def area(x: int) -> Fraction:
        return Fraction(a, 3) * (x**3 - start**3) + Fraction(b, 2) * (x**2 - start**2)

    answer = distract.choices(
        key,
        [
            (area(at), "This is g itself. The derivative of g is the integrand."),
            (2 * a * at + b, "This differentiates the integrand once more."),
            (
                key - (a * start**2 + b * start),
                "The lower limit is a constant. Its term has derivative zero.",
            ),
            (a * at**2 - b * at, "Check the sign of the second term."),
            (a * at + b, "The first term of the integrand is squared."),
        ],
        why="By the Fundamental Theorem, the derivative of g is the integrand at x.",
    )
    return Draft(
        stem=[
            paragraph(rf"The function g is defined below. What is \(g'({at})\)?"),
            math(rf"g(x) = \int_{{{start}}}^{{x}} \left({integrand}\right) \, dt", display=True),
        ],
        answer=answer,
        explanation=[math(f"g'({at}) = {mathwrite.number(key)}")],
    )


def solve(q: Printed) -> mathread.mpmath.mpf:
    wanted, definition = formulas(q.stem)
    _, _, g = mathread.read_function(definition)
    _, order, at = mathread.read_point(wanted)
    return mathread.derivative(g, at(), order)  # quadrature, then finite differences


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium"),
        draw,
        solve,
        est_seconds=60,
        lo=(),
        author="sample",
    )
]
