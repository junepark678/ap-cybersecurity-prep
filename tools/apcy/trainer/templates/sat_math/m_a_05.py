r"""Linear inequalities in one or two variables.

``t1`` solves: which value satisfies a compound inequality and a plain solution set (easy); a
negative coefficient, the least or greatest integer, a count of integers and a constant fixed by
the solution set (medium); a constant that leaves a system empty, and the
extreme value of an expression (hard). ``t2`` models: the inequality for a limit and a point of a
system (easy), the most items that fit and the system for two limits (medium), and two limits
joined (hard).

Why the hard forms are hard, each by the first reading that fails or the two ideas it joins:

* ``_strip``: the two lines are parallel, so the answer is about which lies over which, and the
  equal case depends on both signs. Solving for x and y gets nowhere.
* ``_extreme_expression``: finding the extreme x and putting it into the expression fails, since
  the expression can take integer values between those of x.
* ``_most_of_two``: the second condition has to be turned into the least number of the other
  item before the money can be spent.
* ``_system_constant``: one inequality bounds k from above and the other from below, and the
  integers between them are what is asked.

``draw`` starts from the boundary. The solvers read the print and test numbers: an option is a
solution set only if it is true at exactly the same points as the question's inequality, and
counts and extremes are found by trying whole numbers.
"""

from __future__ import annotations

import math as arithmetic
import re
from fractions import Fraction
from random import Random

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import (
    Choices,
    Draft,
    Option,
    Printed,
    Reject,
    Template,
    formulas,
    math,
    paragraph,
)
from apcy.trainer.templates.sat_math import _common as c

SKILL = "sat-m-a-05"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

LE, GE = r"\le", r"\ge"
TURNED = {"<": ">", ">": "<", LE: GE, GE: LE}


def _signed(value: int) -> str:
    return f"{'-' if value < 0 else '+'} {abs(value)}"


def _side(a: int, b: int, var: str = "x") -> str:
    """ax + b, with the constant first when the x term would open with a minus."""
    if a < 0 and b > 0:
        return f"{b} - {mathwrite.term(-a, var)}"
    return mathwrite.linear(a, b, var)


def _bound(relation: str, value, var: str = "x") -> str:
    return f"{var} {relation} {mathwrite.number(value)}"


# -- t1, easy ----------------------------------------------------------------------


def _value_test(rng: Random) -> Draft:
    a, b = rng.randint(2, 5), c.nonzero(rng, -9, 9)
    low = rng.randint(-30, 22)
    high = low + rng.randint(4, 8)
    closed = rng.choice(((True, False), (False, True)))
    first, second = (LE if closed[0] else "<"), (LE if closed[1] else "<")
    key = rng.randint(low + 1, high - 1)
    below = rng.randrange(4)  # where the key stands among the four is drawn first
    under = [low - n for n in (1, 2, 3, 4, 6, 9)]
    over = [high + n for n in (1, 2, 3, 4, 6, 9)]
    end = low if not closed[0] else high  # the end that is left out
    pools = (under, below), (over, 3 - below)
    apart = rng.random() < 0.5  # is the key to be the value farthest from the mean of the four?
    for _ in range(60):
        wrong = []
        if (end == low and below) or (end == high and below < 3):
            wrong.append(end)
        for pool, count in pools:
            taken = sum((value < key) == (pool is under) for value in wrong)
            wrong += rng.sample(pool, count - taken)
        mean = Fraction(key + sum(wrong), 4)
        stands = all(abs(key - mean) > abs(value - mean) for value in wrong)
        if stands == apart or below in (1, 2):
            break

    def why(value: int) -> tuple[str, str | None]:
        result = a * value + b
        if value == end:
            return (
                f"This gives {result}, an end of the range that its sign leaves out.",
                "boundary",
            )
        return (f"This gives {result}, which is outside the range.", None)

    options = [Option(c.shown(str(key)), "This gives a value inside the range.", True)]
    for value in wrong:
        feedback, trap = why(value)
        options.append(Option(c.shown(str(value)), feedback, False, trap))
    options.sort(key=lambda option: int(option.content[0]["tex"]))
    chain = f"{a * low + b} {first} {mathwrite.linear(a, b)} {second} {a * high + b}"
    return Draft(
        stem=[
            math(chain, display=True),
            paragraph(r"Which of these values of \(x\) is a solution to this inequality?"),
        ],
        answer=Choices(tuple(options), "fixed"),
        explanation=[
            paragraph(rf"Take {b} from all three parts, then divide by {a}:")
            if b > 0
            else paragraph(rf"Add {-b} to all three parts, then divide by {a}:"),
            math(f"{low} {first} x {second} {high}", display=True),
            paragraph(rf"Of the four values only \({key}\) lies in this range."),
        ],
        identity=f"value {a} {b} {low} {high} {closed}",
    )


def _solve_positive(rng: Random) -> Draft:
    a, x = rng.randint(2, 9), c.nonzero(rng, -9, 12)
    # Half the time the constant is a multiple, so the wrong value is whole too.
    b = a * c.nonzero(rng, -4, 4) if rng.random() < 0.6 else c.nonzero(rng, -15, 15)
    relation = rng.choice(("<", ">", LE, GE))
    right = a * x + b
    other = Fraction(right + b, a)
    if not right or abs(right) > 90 or other == x:
        raise Reject("plain numbers")

    def option(sign: str, value, feedback: str, correct=False, trap=None) -> Option:
        return Option(c.shown(_bound(sign, value)), feedback, correct, trap)

    moved = "The constant changed sides without changing its sign."
    turned = "Dividing by a positive number keeps the direction of the sign."
    return Draft(
        stem=[
            math(f"{mathwrite.linear(a, b)} {relation} {right}", display=True),
            paragraph("Which of these describes all solutions to this inequality?"),
        ],
        answer=Choices(
            (
                option(relation, x, "Both steps keep the direction of the sign.", True),
                option(TURNED[relation], x, turned, trap="no-flip"),
                option(relation, other, moved, trap="partial-step"),
                option(TURNED[relation], other, f"{moved} {turned}", trap="no-flip"),
            )
        ),
        explanation=[
            math(f"{a}x {relation} {right - b}", display=True),
            math(_bound(relation, x), display=True),
        ],
        identity=f"positive {a} {x} {b} {relation}",
    )


# -- t1, medium --------------------------------------------------------------------


def _solve_negative(rng: Random) -> Draft:
    a = -rng.randint(2, 9)
    relation = rng.choice(("<", ">", LE, GE))
    smaller = rng.random() < 0.4  # is the key to be the smaller of the two values in size?
    for _ in range(200):
        x = c.nonzero(rng, -9, 9)
        # Either sign, so the unflipped-constant value falls on both sides of the key.
        size = -a * rng.randint(1, 8) if rng.random() < 0.85 else rng.randint(1, 30)
        b = rng.choice((1, -1)) * size
        right = a * x + b
        other = Fraction(right + b, a)
        if right and abs(right) <= 90 and abs(other) != abs(x) and (abs(x) < abs(other)) == smaller:
            break
    else:
        raise Reject("plain numbers")

    def option(sign: str, value, feedback: str, correct=False, trap=None) -> Option:
        return Option(c.shown(_bound(sign, value)), feedback, correct, trap)

    kept = f"Dividing by {a} turns the sign round."
    moved = f"The {b} changed sides without changing its sign."
    return Draft(
        stem=[
            math(f"{_side(a, b)} {relation} {right}", display=True),
            paragraph("Which of these describes all solutions to this inequality?"),
        ],
        answer=Choices(
            (
                option(
                    TURNED[relation], x, f"The sign is turned, as dividing by {a} requires.", True
                ),
                option(relation, x, kept, trap="no-flip"),
                option(TURNED[relation], other, moved, trap="partial-step"),
                option(relation, other, f"{moved} {kept}", trap="no-flip"),
            )
        ),
        explanation=[
            math(f"{a}x {relation} {right - b}", display=True),
            paragraph(f"Dividing both sides by {a} turns the sign round:"),
            math(_bound(TURNED[relation], x), display=True),
        ],
        identity=f"negative {a} {x} {b} {relation}",
    )


def _extreme_integer(rng: Random) -> Draft:
    a = c.nonzero(rng, -8, 8)
    b, right = c.nonzero(rng, -20, 30), c.nonzero(rng, -40, 60)
    relation = rng.choice(("<", ">", LE, GE))
    edge = Fraction(right - b, a)
    shown = relation if a > 0 else TURNED[relation]
    least = shown in (">", GE)
    closed = shown in (LE, GE)
    if abs(a) == 1 or abs(edge) > 40 or (edge.denominator == 1 and rng.random() < 0.5):
        raise Reject("an edge worth rounding")
    if least:
        key = arithmetic.ceil(edge) if closed else arithmetic.floor(edge) + 1
    else:
        key = arithmetic.floor(edge) if closed else arithmetic.ceil(edge) - 1
    step = 1 if least else -1
    word = "least" if least else "greatest"
    slips = [
        (
            key - step,
            "This does not satisfy the inequality. Check which side of the edge the sign allows.",
            "boundary",
        ),
        (edge, "This is the edge. The question asks for an integer that satisfies it.", "boundary"),
        (
            key + step,
            f"An integer {'smaller' if least else 'larger'} than this also works.",
            "boundary",
        ),
    ]
    return Draft(
        stem=[
            math(f"{_side(a, b)} {relation} {right}", display=True),
            paragraph(
                rf"What is the {word} integer value of \(x\) that satisfies this inequality?"
            ),
        ],
        answer=c.typed(key, slips),
        explanation=[
            math(f"{a}x {relation} {right - b}", display=True),
            *([paragraph(f"Dividing by {a} turns the sign round:")] if a < 0 else []),
            math(_bound(shown, edge), display=True),
            paragraph(f"The {word} integer in this range is {key}."),
        ],
    )


def _count_integers(rng: Random) -> Draft:
    a, b = rng.randint(2, 6), c.nonzero(rng, -9, 9)
    low = rng.randint(-9, 5)
    high = low + rng.randint(3, 12)
    closed = rng.choice(((True, True), (True, False), (False, True), (False, False)))
    first, second = (LE if closed[0] else "<"), (LE if closed[1] else "<")
    key = high - low - 1 + closed[0] + closed[1]
    chain = f"{a * low + b} {first} {mathwrite.linear(a, b)} {second} {a * high + b}"
    inside = high - low
    slips = [
        (inside + 1, "An end that the sign leaves out was counted.", "boundary")
        if sum(closed) < 2
        else (inside, "The difference of the ends is one less than the integers.", "boundary"),
        (inside - 1, "An end that the sign allows was left out.", "boundary")
        if sum(closed) > 0
        else (inside, "The difference of the ends is one more than the integers.", "boundary"),
        (
            a * inside - 1 + sum(closed),
            f"All three parts have to be divided by {a} first.",
            "partial-step",
        ),
    ]
    return Draft(
        stem=[
            math(chain, display=True),
            paragraph(r"How many integers \(x\) satisfy this inequality?"),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph(
                f"{f'Take {b} from' if b > 0 else f'Add {-b} to'} all three parts, then divide "
                f"by {a}:"
            ),
            math(f"{low} {first} x {second} {high}", display=True),
            paragraph(
                f"The integers run from {low if closed[0] else low + 1} to "
                f"{high if closed[1] else high - 1}, which makes {key}."
            ),
        ],
    )


# -- t1, hard ----------------------------------------------------------------------


def _constant_for_set(rng: Random) -> Draft:
    m = c.nonzero(rng, -6, 8)
    x, gap = c.nonzero(rng, -8, 8), c.nonzero(rng, -6, 6)
    a = m + gap
    d = rng.randint(1, 20)
    total = gap * x
    relation = rng.choice(("<", ">", LE, GE))
    solved = relation if gap > 0 else TURNED[relation]
    if abs(x) == 1 or abs(gap) == 1 or not a or abs(a) == 1 or not total - d or abs(total - d) > 60:
        raise Reject("plain numbers")
    left, right = f"ax - {d}", mathwrite.linear(m, total - d)
    slips = [
        (
            gap,
            f"This is what multiplies x after the sides are joined: a - {c.paren(m)}.",
            "partial-step",
        ),
        (gap - m, "The x term changed sides without changing its sign.", "partial-step"),
        (
            Fraction(total - 2 * d, x) + m,
            "A constant changed sides without changing its sign.",
            "partial-step",
        ),
    ]
    return Draft(
        stem=[
            math(f"{left} {relation} {right}", display=True),
            paragraph(
                rf"In this inequality, \(a\) is a constant. Its solutions are exactly the values "
                rf"with \({_bound(solved, x)}\)."
            ),
            paragraph(r"What is the value of \(a\)?"),
        ],
        answer=c.typed(a, slips),
        explanation=[
            paragraph("Gather the x terms on the left and the numbers on the right:"),
            math(rf"\left({mathwrite.linear(1, -m, 'a')}\right)x {relation} {total}", True),
            paragraph(
                rf"The edge must be {x}, so \(\left({mathwrite.linear(1, -m, 'a')}\right) \cdot "
                rf"{c.paren(x)} = {total}\). Then \(a = {a}\), and dividing by {gap} "
                f"{'keeps' if gap > 0 else 'turns round'} the sign as stated."
            ),
        ],
        identity=f"set {m} {x} {gap} {d} {relation}",
    )


STRIP = r"Which of these describes all values of \(k\) for which the system has no solution?"


def _strip(rng: Random) -> Draft:
    """y above one line and below a parallel one: for which k is there no point?"""
    m, b = c.nonzero(rng, -5, 6), c.nonzero(rng, -12, 12)
    # Both signs closed in half of the draws: otherwise "or equal" is right three times in four.
    above, below = (
        (GE, LE) if rng.random() < 0.5 else rng.choice(((">", "<"), (GE, "<"), (">", LE)))
    )
    moving_top = rng.random() < 0.5  # which boundary carries k
    if abs(m) == 1 or abs(b) == 1:
        raise Reject("plain lines")
    both = above == GE and below == LE
    if moving_top:
        lines = (f"y {above} {mathwrite.linear(m, b)}", f"y {below} {m}x + k")
        key = "<" if both else LE
    else:
        lines = (f"y {above} {m}x + k", f"y {below} {mathwrite.linear(m, b)}")
        key = ">" if both else GE
    other_end = {"<": LE, LE: "<", ">": GE, GE: ">"}[key]
    edge = f"At k = {b} the two boundaries are one line, and " + (
        "both signs include it, so the system then has solutions."
        if both
        else "a strict sign leaves its points out, so the system then has no solution."
    )
    way = "The boundaries are the wrong way round: solutions exist on this side."

    def option(sign: str, feedback: str, correct=False, trap=None) -> Option:
        return Option(c.shown(f"k {sign} {b}"), feedback, correct, trap)

    return Draft(
        stem=[
            math(lines[0], display=True),
            math(lines[1], display=True),
            paragraph(r"In this system of inequalities, \(k\) is a constant."),
            paragraph(STRIP),
        ],
        answer=Choices(
            (
                option(key, "No point lies above one boundary and below the other.", True),
                option(other_end, edge, trap="boundary"),
                option(TURNED[key], way, trap="direction"),
                option(TURNED[other_end], f"{way} {edge}", trap="direction"),
            )
        ),
        explanation=[
            paragraph(
                "The boundaries are parallel. There is no solution when the line that y must stay "
                f"under is {'' if both else 'not '}{'below' if both else 'above'} the line that y "
                "must stay over:"
            ),
            math(f"k {key} {b}", display=True),
            paragraph(
                f"At \\(k = {b}\\) the two boundaries are one line. "
                + (
                    "Both signs include that line, so its points are solutions."
                    if both
                    else "A strict sign leaves that line out, so no point is left."
                )
            ),
        ],
        identity=f"strip {m} {b} {above} {below} {moving_top}",
    )


def _extreme_expression(rng: Random) -> Draft:
    """An inequality in x, and the least or greatest integer value of kx + q."""
    a, b = -rng.randint(2, 9), c.nonzero(rng, -20, 30)
    right = c.nonzero(rng, -40, 50)
    relation = rng.choice(("<", ">", LE, GE))
    k, q = rng.choice((-1, 1)) * rng.randint(2, 6), c.nonzero(rng, -12, 12)
    edge = Fraction(right - b, a)
    for_x = TURNED[relation]  # a is negative
    x_least = for_x in (">", GE)
    closed = for_x in (LE, GE)
    value_edge = k * edge + q
    least = x_least == (k > 0)  # the expression runs with x, or against it when k < 0

    def first_integer(bound: Fraction, up: bool, included: bool) -> int:
        if up:
            return arithmetic.ceil(bound) if included else arithmetic.floor(bound) + 1
        return arithmetic.floor(bound) if included else arithmetic.ceil(bound) - 1

    key = first_integer(value_edge, least, closed)
    through_x = k * first_integer(edge, x_least, closed) + q
    if edge.denominator == 1 or abs(edge) > 30 or through_x == key or abs(key) > 150:
        raise Reject("an edge where the two roads differ")
    word = "least" if least else "greatest"
    expression = mathwrite.linear(k, q)
    slips = [
        (
            through_x,
            "This takes the extreme integer x first. The expression takes integer values that "
            "no integer x gives.",
            "partial-step",
        ),
        (
            first_integer(value_edge, not least, closed),
            "The sign was not turned on dividing by the negative number.",
            "no-flip",
        ),
        (value_edge, "This is the edge. The question asks for an integer.", "boundary"),
        (key + (-1 if least else 1), "This value is past the edge.", "boundary"),
    ]
    return Draft(
        stem=[
            math(f"{_side(a, b)} {relation} {right}", display=True),
            paragraph(
                rf"What is the {word} integer value of \({expression}\) if \(x\) satisfies "
                "this inequality?"
            ),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph(f"Dividing by {a} turns the sign round:"),
            math(_bound(for_x, edge), display=True),
            paragraph("Then bound the expression itself, not x:"),
            math(
                f"{expression} {for_x if k > 0 else TURNED[for_x]} {mathwrite.number(value_edge)}",
                display=True,
            ),
            paragraph(f"The {word} integer in that range is {key}."),
        ],
        identity=f"expression {a} {b} {right} {relation} {k} {q}",
    )


FAMILIES = {
    "easy": (_value_test, _solve_positive),
    "medium": (_solve_negative, _extreme_integer, _count_integers, _constant_for_set),
    "hard": (_strip, _extreme_expression),
}


def draw_solve(rng: Random, level: str) -> Draft:
    return c.drawn(FAMILIES[level], rng)


# -- t2, easy ----------------------------------------------------------------------

# (the story, the letter, what it counts, whether the limit is an upper one, the ranges of the
# fixed amount, the amount for each and the limit)
LIMITS = (
    (
        "A freight elevator can carry at most {limit} kilograms. It holds a cart that weighs "
        "{fixed} kilograms and crates that weigh {each} kilograms each.",
        "n",
        "crates it can carry",
        True,
        (15, 60),
        (15, 60),
        (500, 900),
    ),
    (
        "A swim team needs at least ${limit} for a meet. It already has ${fixed} and sells towels "
        "for ${each} each.",
        "t",
        "towels it must sell",
        False,
        (6, 30),
        (6, 30),
        (300, 900),
    ),
    (
        "Ana may spend no more than ${limit} at a fair. She pays ${fixed} to get in and ${each} "
        "for each ride.",
        "r",
        "rides she can take",
        True,
        (3, 12),
        (3, 12),
        (30, 80),
    ),
    (
        "A writer wants a report of at least {limit} words. The writer has {fixed} words and adds "
        "{each} words in each session.",
        "s",
        "sessions that are needed",
        False,
        (100, 400),
        (100, 400),
        (1500, 3000),
    ),
)


def _limit_inequality(rng: Random) -> Draft:
    story, v, counted, upper, fixed_in, each_in, limit_in = rng.choice(LIMITS)
    fixed, each = rng.randint(*fixed_in), rng.randint(*each_in)
    limit = rng.randint(*limit_in) // 5 * 5
    if fixed == each:
        raise Reject("exchanging the two numbers changes nothing")
    right, wrong = (LE, GE) if upper else (GE, LE)

    def option(rate: int, start: int, sign: str, feedback: str, correct=False, trap=None):
        return Option(c.shown(f"{rate}{v} + {start} {sign} {limit}"), feedback, correct, trap)

    words = "at most" if upper else "at least"
    other = f"The total is {words} {limit}, so the sign points the other way."
    swapped = f"{each} is the amount for each one, so it multiplies {v}."
    return Draft(
        stem=[
            paragraph(story.format(fixed=fixed, each=each, limit=limit)),
            paragraph(rf"Let \({v}\) be the number of {counted}."),
            paragraph("Which inequality represents this situation?"),
        ],
        answer=Choices(
            (
                option(each, fixed, right, "The total stays on the allowed side.", True),
                option(each, fixed, wrong, other, trap="direction"),
                option(fixed, each, right, swapped, trap="partial-step"),
                option(fixed, each, wrong, f"{swapped} {other}", trap="direction"),
            )
        ),
        explanation=[
            paragraph(f"The total is the {fixed} plus {each} for each, and it is {words} {limit}:"),
            math(f"{each}{v} + {fixed} {right} {limit}", display=True),
        ],
        identity=f"limit {story} {fixed} {each} {limit}",
    )


def _system_point(rng: Random) -> Draft:
    m1, b1 = c.nonzero(rng, -3, 3), rng.randint(-6, 6)
    m2, b2 = c.nonzero(rng, -3, 3), rng.randint(-6, 8)
    first, second = rng.choice(((">", "<"), ("<", ">"), (GE, "<"), (">", LE)))
    if m1 == m2:
        raise Reject("two lines that cross")

    def true(value: int, relation: str, edge: int) -> bool:
        return {"<": value < edge, ">": value > edge, LE: value <= edge, GE: value >= edge}[
            relation
        ]

    def status(point: tuple) -> tuple[bool, bool]:
        x, y = point
        return true(y, first, m1 * x + b1), true(y, second, m2 * x + b2)

    grid = [(x, y) for x in range(-6, 7) for y in range(-9, 10)]
    wanted = ((True, True), (True, False), (False, True), (False, False))
    kinds = [[point for point in grid if status(point) == want] for want in wanted]
    if not all(kinds):
        raise Reject("all four kinds of point")
    # Where the key stands by the value of x and by the size of y is drawn first, so that
    # neither says it.
    across, up = rng.randrange(4), rng.randrange(4)
    for _ in range(600):
        points = [rng.choice(kind) for kind in kinds]
        rows = [point[0] for point in points], [abs(point[1]) for point in points]
        if all(
            len(set(row)) == 4 and sorted(row).index(row[0]) == place
            for row, place in zip(rows, (across, up))
        ):
            break
    else:
        raise Reject("the drawn order")
    said = (
        "Both inequalities are true at this point.",
        "This point satisfies the first inequality and fails the second.",
        "This point satisfies the second inequality and fails the first.",
        "This point fails both inequalities.",
    )
    traps = (None, "partial-step", "partial-step", "direction")
    return Draft(
        stem=[
            math(f"y {first} {mathwrite.linear(m1, b1)}", display=True),
            math(f"y {second} {mathwrite.linear(m2, b2)}", display=True),
            paragraph(r"Which point \((x, y)\) is a solution to this system of inequalities?"),
        ],
        answer=Choices(
            tuple(
                Option(c.shown(f"({x}, {y})"), said[i], i == 0, traps[i])
                for i, (x, y) in enumerate(points)
            )
        ),
        explanation=[
            paragraph(
                "A solution has to satisfy both. Put "
                rf"\(({points[0][0]}, {points[0][1]})\) into each:"
            ),
            math(
                f"{points[0][1]} {first} {m1 * points[0][0] + b1}",
                display=True,
            ),
            math(f"{points[0][1]} {second} {m2 * points[0][0] + b2}", display=True),
        ],
        identity=f"system {m1} {b1} {m2} {b2} {first} {second}",
    )


# -- t2, medium --------------------------------------------------------------------


GREATEST = r"What is the greatest possible value of \(n\)?"
LEAST = r"What is the least possible value of \(n\)?"


# what n counts in the question about the most or the least, for each story of LIMITS
ASKED_AS = {
    "crates it can carry": "crates on the elevator",
    "towels it must sell": "towels the team sells",
    "rides she can take": "rides Ana takes",
    "sessions that are needed": "sessions the writer adds",
}


def _most_items(rng: Random) -> Draft:
    story, _, counted, upper, fixed_in, each_in, limit_in = rng.choice(LIMITS)
    fixed, each = rng.randint(*fixed_in), rng.randint(*each_in)
    limit = rng.randint(*limit_in) // 5 * 5
    edge = Fraction(limit - fixed, each)
    if edge.denominator == 1 or edge < 3 or edge > 99:
        raise Reject("an edge between two counts")
    key = arithmetic.floor(edge) if upper else arithmetic.ceil(edge)
    away = 1 if upper else -1
    none = Fraction(limit, each)
    return Draft(
        stem=[
            paragraph(
                f"{story.format(fixed=fixed, each=each, limit=limit)} "
                rf"Let \(n\) be the number of {ASKED_AS[counted]}."
            ),
            paragraph(GREATEST if upper else LEAST),
        ],
        answer=c.typed(
            key,
            [
                (
                    key + away,
                    f"With this many the total {'passes' if upper else 'misses'} the limit of "
                    f"{limit}.",
                    "boundary",
                ),
                (
                    arithmetic.floor(none) if upper else arithmetic.ceil(none),
                    f"The {fixed} was left out. It is part of the total.",
                    "partial-step",
                ),
                (
                    arithmetic.floor(Fraction(limit + fixed, each))
                    if upper
                    else arithmetic.ceil(Fraction(limit + fixed, each)),
                    f"The {fixed} was added to the limit. Take it away.",
                    "direction",
                ),
            ],
        ),
        explanation=[
            math(f"{each}n + {fixed} {LE if upper else GE} {limit}", display=True),
            math(f"n {LE if upper else GE} {mathwrite.number(edge)}", display=True),
            paragraph(f"The {'greatest' if upper else 'least'} whole number that fits is {key}."),
        ],
    )


# Where the two kinds are of two sizes, the first word is replaced by the size.
BASKETS = (
    "A librarian orders \\(x\\) atlases at ${p} each and \\(y\\) dictionaries at ${q} each. The "
    "librarian orders {words_n} {n} books and spends {words_m} ${money}.",
    "A florist makes \\(x\\) {first} bouquets of {p} stems and \\(y\\) {second} bouquets of {q} "
    "stems. The florist makes {words_n} {n} bouquets using {words_m} {money} stems.",
    "A volunteer packs \\(x\\) {first} boxes of {p} cans and \\(y\\) {second} boxes of {q} "
    "cans. The volunteer packs {words_n} {n} boxes holding {words_m} {money} cans.",
)


def _two_limits(rng: Random) -> Draft:
    story = rng.choice(BASKETS)
    p, q = rng.sample(range(3, 15), 2)
    first, second = ("small", "large") if p < q else ("large", "small")
    n = rng.randint(6, 30)
    money = rng.randint(8, 30) * 10
    count_up = rng.random() < 0.5  # "at most" for the count, "at least" for the value
    if (count_up and max(p, q) * n < money) or (not count_up and min(p, q) * n > money):
        raise Reject("two limits that can both be met")
    count, value = (LE, GE) if count_up else (GE, LE)
    words_n, words_m = ("at most", "at least") if count_up else ("at least", "at most")

    def option(first: str, second: str, feedback: str, correct=False, trap=None) -> Option:
        return Option([paragraph(rf"\({first}\) and \({second}\)")], feedback, correct, trap)

    totals, crossed = f"{p}x + {q}y", f"{q}x + {p}y"
    turned = "The directions of the two signs are exchanged."
    mixed = f"{p} goes with x and {q} goes with y: here they are exchanged."
    return Draft(
        stem=[
            paragraph(
                story.format(
                    p=p,
                    q=q,
                    n=n,
                    money=money,
                    words_n=words_n,
                    words_m=words_m,
                    first=first,
                    second=second,
                )
            ),
            paragraph("Which system of inequalities represents this situation?"),
        ],
        answer=Choices(
            (
                option(
                    f"x + y {count} {n}",
                    f"{totals} {value} {money}",
                    "One inequality counts, the other adds up the amounts.",
                    True,
                ),
                option(f"x + y {value} {n}", f"{totals} {count} {money}", turned, trap="direction"),
                option(
                    f"x + y {count} {n}",
                    f"{crossed} {value} {money}",
                    mixed,
                    trap="partial-step",
                ),
                option(
                    f"x + y {value} {n}",
                    f"{crossed} {count} {money}",
                    f"{mixed} {turned}",
                    trap="direction",
                ),
            )
        ),
        explanation=[
            paragraph(f"The count is {words_n} {n} and the total is {words_m} {money}:"),
            math(f"x + y {count} {n}", display=True),
            math(f"{totals} {value} {money}", display=True),
        ],
        identity=f"two {story} {p} {q} {n} {money} {count_up}",
    )


# -- t2, hard ----------------------------------------------------------------------

# (the story, the thing asked for, the other thing)
MIXES = (
    (
        "An office manager buys desk lamps at ${p} each and keyboards at ${q} each",
        "desk lamps",
        "keyboards",
    ),
    ("A coach buys helmets at ${p} each and balls at ${q} each", "helmets", "balls"),
    ("A restaurant owner buys chairs at ${p} each and stools at ${q} each", "chairs", "stools"),
)


def _most_of_two(rng: Random) -> Draft:
    story, firsts, seconds = rng.choice(MIXES)
    p, q = rng.randint(8, 30), rng.randint(3, 12)
    if p <= q + 1:
        raise Reject("a dearer first item")
    ratio = rng.random() < 0.5
    budget = rng.randint(10, 60) * 5
    if ratio:
        times = rng.randint(2, 4)
        edge = Fraction(budget, p + q * times)
        rule = f"at least {times} times as many {seconds} as {firsts}"
        least = None
    else:
        least = rng.randint(10, 30)
        edge = Fraction(budget - q * least, p - q)
        rule = f"at least {least} items in all"
        times = None
    if edge.denominator == 1 or not 3 <= edge <= 40 or (least and arithmetic.floor(edge) > least):
        raise Reject("an edge between two counts")
    key = arithmetic.floor(edge)
    alone = arithmetic.floor(Fraction(budget, p))
    slips = [
        (alone, f"Only the money was used: the {seconds} cost something too.", "partial-step"),
        (key + 1, "Rounding up spends more than the budget allows.", "boundary"),
        (
            arithmetic.floor(Fraction(budget, p + q))
            if ratio
            else arithmetic.floor(Fraction(budget - q * least, p)),
            f"There are {times} {seconds} for each one, not 1."
            if ratio
            else f"The {firsts} count among the {least} items, so each replaces one of the others.",
            "partial-step",
        ),
    ]
    steps = (
        [
            paragraph(rf"With \(n\) {firsts}, the fewest {seconds} are \({times}n\):"),
            math(f"{p}n + {q} \\cdot {times}n {LE} {budget}", display=True),
        ]
        if ratio
        else [
            paragraph(rf"With \(n\) {firsts}, the fewest {seconds} are \({least} - n\):"),
            math(rf"{p}n + {q}\left({least} - n\right) {LE} {budget}", display=True),
        ]
    )
    return Draft(
        stem=[
            paragraph(
                f"{story.format(p=p, q=q)}. The total is at most ${budget}, and there are {rule}. "
                rf"Let \(n\) be the number of {firsts} bought."
            ),
            paragraph(GREATEST),
        ],
        answer=c.typed(key, slips),
        explanation=[
            *steps,
            math(f"n {LE} {mathwrite.number(edge)}", display=True),
            paragraph(f"So the greatest whole number is {key}."),
        ],
    )


def _system_constant(rng: Random) -> Draft:
    """One inequality bounds k from above and the other from below."""
    m, b = rng.randint(2, 4), c.nonzero(rng, -9, 9)
    total = rng.randint(6, 30)
    height = rng.randint(15, 45)
    top = Fraction(height - b, m)  # y > mx + b gives k < top
    bottom = Fraction(total - height)  # x + y > total gives k > bottom
    low = arithmetic.floor(bottom) + 1
    high = arithmetic.ceil(top) - 1
    inside = high - low + 1
    if not 3 <= inside <= 40 or top.denominator == 1:
        raise Reject("several integers between the two bounds")
    asked = rng.choice(("count", "least"))
    if asked == "count":
        key = inside
        line = r"How many integer values of \(k\) are possible?"
        slips = [
            (inside + 1, "An end that a strict sign leaves out was counted.", "boundary"),
            (inside - 1, "An integer at one end was left out.", "boundary"),
            (
                high,
                "Only the first inequality was used. The other keeps k from going low.",
                "partial-step",
            ),
        ]
    else:
        key = low
        line = r"What is the least possible value of \(k\)?"
        slips = [
            (bottom, "This is the edge, which the strict sign leaves out.", "boundary"),
            (
                high,
                "This is the greatest value. The least one comes from the other inequality.",
                None,
            ),
            (low + 1, "A smaller integer also works.", "boundary"),
        ]
    return Draft(
        stem=[
            math(f"y > {mathwrite.linear(m, b)}", display=True),
            math(f"x + y > {total}", display=True),
            paragraph(
                rf"The point \((k, {height})\) is a solution to this system, where \(k\) is an "
                "integer."
            ),
            paragraph(line),
        ],
        answer=c.typed(key, [row if row[2] else row[:2] for row in slips]),
        explanation=[
            paragraph(rf"Put \(y = {height}\) into each inequality:"),
            math(f"{height} > {mathwrite.linear(m, b, 'k')}", display=True),
            math(f"k + {height} > {total}", display=True),
            paragraph(
                rf"These give \(k < {mathwrite.number(top)}\) and \(k > {bottom}\), so k runs "
                rf"from {low} to {high}."
            ),
        ],
        identity=f"system {m} {b} {total} {height} {asked}",
    )


MODELS = {
    "easy": (_limit_inequality, _system_point),
    "medium": (_most_items, _two_limits),
    "hard": (_most_of_two, _system_constant),
}


def draw_model(rng: Random, level: str) -> Draft:
    return c.drawn(MODELS[level], rng)


# -- solvers ----------------------------------------------------------------------


def _integer_options(q: Printed) -> list[tuple[str, int]]:
    return [(ident, int(formulas(content)[0])) for ident, content in q.options]


def _samples(*around: Fraction) -> list[Fraction]:
    """Points near every number an inequality or an option names."""
    offsets = (-9, -1, Fraction(-1, 60), 0, Fraction(1, 60), 1, 9)
    return [value + offset for value in around for offset in offsets]


def _edge(tex: str) -> Fraction:
    """Where a single inequality in x changes from true to false."""
    ((left, _, right),) = c.relations(tex)
    found = c.root(lambda x: c.value(left, x=x) - c.value(right, x=x))
    return c.only([found])


def _judge_sets(q: Printed, tex: str) -> list[str]:
    sets = {ident: formulas(content)[0] for ident, content in q.options}
    points = _samples(_edge(tex), *map(_edge, sets.values()))
    return [
        ident
        for ident, other in sets.items()
        if all(c.holds(tex, x=x) == c.holds(other, x=x) for x in points)
    ]


def _integers(tex: str) -> list[int]:
    return [n for n in range(-300, 301) if c.holds(tex, x=n)]


SOLVE_LINES = (
    r"How many integers \(x\) satisfy this inequality?",
    r"What is the greatest integer value of \(~x + #\) if \(x\) satisfies this inequality?",
    r"What is the greatest integer value of \(~x - #\) if \(x\) satisfies this inequality?",
    r"What is the greatest integer value of \(x\) that satisfies this inequality?",
    r"What is the least integer value of \(~x + #\) if \(x\) satisfies this inequality?",
    r"What is the least integer value of \(~x - #\) if \(x\) satisfies this inequality?",
    r"What is the least integer value of \(x\) that satisfies this inequality?",
    r"What is the value of \(a\)?",
    r"Which of these describes all solutions to this inequality?",
    r"Which of these describes all values of \(k\) for which the system has no solution?",
    r"Which of these values of \(x\) is a solution to this inequality?",
)


def solve_solve(q: Printed):
    c.whole_question(q, SOLVE_LINES)
    asked = c.question(q)
    text = q.stem[-1]["text"]
    spans = formulas(q.stem)
    tex = spans[0]
    if text == r"Which of these values of \(x\) is a solution to this inequality?":
        return [ident for ident, value in _integer_options(q) if c.holds(tex, x=value)]
    if text == "Which of these describes all solutions to this inequality?":
        return _judge_sets(q, tex)
    if found := re.fullmatch(
        r"What is the (least|greatest) integer value of \\\(x\\\) that satisfies this inequality\?",
        text,
    ):
        fits = _integers(tex)
        answer = min(fits) if found[1] == "least" else max(fits)
        if answer in (-300, 300):
            raise ValueError("no end in that direction")
        return Fraction(answer)
    if text == r"How many integers \(x\) satisfy this inequality?":
        return Fraction(len(_integers(tex)))
    if found := re.fullmatch(
        r"What is the (least|greatest) integer value of \\\((.+)\\\) if \\\(x\\\) satisfies this "
        r"inequality\?",
        text,
    ):
        return _solve_expression(tex, found[1], found[2])
    if text == r"What is the value of \(a\)?":
        return _solve_set_constant(q, tex)
    if text == STRIP:
        return _judge_strip(q)
    raise ValueError(f"unknown question: {asked}")


def _solve_expression(tex: str, word: str, expression: str) -> Fraction:
    """Whole values v of the expression, kept when the x that gives v satisfies the inequality."""
    linear = mathread.read_expr(expression)
    zero, one = (c.value(linear, x=n) for n in (0, 1))

    def reached(v: int) -> bool:
        return c.holds(tex, x=Fraction(v - zero) / (one - zero))

    fits = [v for v in range(-400, 401) if reached(v)]
    answer = min(fits) if word == "least" else max(fits)
    if answer in (-400, 400):
        raise ValueError("no end in that direction")
    return Fraction(answer)


def _solve_set_constant(q: Printed, tex: str) -> Fraction:
    found = re.fullmatch(
        r"In this inequality, \\\(a\\\) is a constant\. Its solutions are exactly the values with "
        r"\\\((.+)\\\)\.",
        q.stem[-2]["text"],
    )
    wanted = found[1]
    points = _samples(_edge(wanted))
    fits = [
        a
        for a in range(-40, 41)
        if all(c.holds(tex, x=x, a=a) == c.holds(wanted, x=x) for x in points)
    ]
    (a,) = fits
    return Fraction(a)


def _judge_strip(q: Printed) -> list[str]:
    """For k on each side of the number named, search upward for a point that fits both."""
    first, second = formulas(q.stem[:2])
    named = {ident: formulas(content)[0] for ident, content in q.options}
    edge = int(re.fullmatch(r"k \S+ (-?\d+)", next(iter(named.values())))[1])
    values = [edge + n for n in (-7, -1, 0, 1, 7)]
    # The boundaries are parallel, so x = 0 stands for every x.
    heights = [Fraction(n, 2) for n in range(2 * (edge - 9), 2 * (edge + 9) + 1)]

    def empty(k: int) -> bool:
        return not any(
            c.holds(first, x=0, y=y, k=k) and c.holds(second, x=0, y=y, k=k) for y in heights
        )

    return [
        ident for ident, tex in named.items() if all(c.holds(tex, k=k) == empty(k) for k in values)
    ]


def _judge_limit(q: Printed) -> list[str]:
    story = q.stem[0]["text"]
    numbers = [int(n) for n in re.findall(r"\d+", story)]
    limit, fixed, each = numbers
    upper = bool(re.search(r"at most|no more than", story))
    if not upper and "at least" not in story:
        raise ValueError("no limit in the story")

    # A model is judged as an expression. Over whole numbers alone, two different models can
    # allow the same counts (10 + 8n and 8 + 10n both stay within 30 up to n = 2).
    wanted = "<=" if upper else ">="
    right = []
    for ident, content in q.options:
        (tex,) = formulas(content)
        ((left, name, bound),) = c.relations(tex)
        (var,) = left.variables
        if name == wanted and all(
            c.value(left, **{var: n}) - c.value(bound, **{var: n}) == fixed + each * n - limit
            for n in (0, 1, 2)
        ):
            right.append(ident)
    return right


def _solve_most(q: Printed) -> Fraction:
    story = q.stem[0]["text"]
    limit, fixed, each = [int(n) for n in re.findall(r"\d+", story)]
    if q.stem[-1]["text"] == GREATEST:
        return Fraction(max(n for n in range(1000) if fixed + each * n <= limit))
    return Fraction(min(n for n in range(1000) if fixed + each * n >= limit))


def _on_system(q: Printed) -> list[str]:
    first, second = formulas(q.stem[:2])
    right = []
    for ident, content in q.options:
        (tex,) = formulas(content)
        x, y = map(int, re.fullmatch(r"\((-?\d+), (-?\d+)\)", tex).groups())
        if c.holds(first, x=x, y=y) and c.holds(second, x=x, y=y):
            right.append(ident)
    return right


def _judge_two(q: Printed) -> list[str]:
    story = q.stem[0]["text"]
    first_word, second_word = re.findall(r"at most|at least", story)
    p, q_, n, money = map(int, re.findall(r"\d+", story))

    # Each inequality is judged as an expression. Over whole numbers alone, exchanged
    # coefficients can allow the same pairs (10x + 11y and 11x + 10y with at most 10 items).
    signs = {"at most": "<=", "at least": ">="}
    wanted = [((1, 1, -n), signs[first_word]), ((p, q_, -money), signs[second_word])]
    right = []
    for ident, content in q.options:
        found = []
        for tex in formulas(content):
            ((left, name, bound),) = c.relations(tex)
            found.append((c.linear_form(left, bound, ("x", "y")), name))
        if found == wanted:
            right.append(ident)
    return right


def _solve_mix(q: Printed) -> Fraction:
    story = q.stem[0]["text"]
    p, q_, budget = [int(v) for v in re.findall(r"\$(\d+)", story)]
    times = re.search(r"at least (\d+) times as many", story)
    total = re.search(r"at least (\d+) items in all", story)
    fits = []
    for first in range(0, 200):
        for second in range(0, 200):
            if p * first + q_ * second > budget:
                continue
            if times and second < int(times[1]) * first:
                continue
            if total and first + second < int(total[1]):
                continue
            fits.append(first)
    if not (times or total):
        raise ValueError("no second condition")
    return Fraction(max(fits))


MODEL_LINES = (
    r"How many integer values of \(k\) are possible?",
    GREATEST,
    r"What is the least possible value of \(k\)?",
    LEAST,
    r"Which inequality represents this situation?",
    r"Which point \((x, y)\) is a solution to this system of inequalities?",
    r"Which system of inequalities represents this situation?",
)


def solve_model(q: Printed):
    c.whole_question(q, MODEL_LINES)
    text = q.stem[-1]["text"]
    if text == "Which inequality represents this situation?":
        return _judge_limit(q)
    if text.startswith("Which point"):
        return _on_system(q)
    if text in (GREATEST, LEAST):
        two_kinds = "The total is at most $" in q.stem[0]["text"]
        return _solve_mix(q) if two_kinds else _solve_most(q)
    if text == "Which system of inequalities represents this situation?":
        return _judge_two(q)
    if text in (
        r"How many integer values of \(k\) are possible?",
        r"What is the least possible value of \(k\)?",
    ):
        first, second = formulas(q.stem[:2])
        y = int(re.search(r"\\\(\(k, (\d+)\)\\\)", q.stem[-2]["text"])[1])
        fits = [
            k for k in range(-300, 301) if c.holds(first, x=k, y=y) and c.holds(second, x=k, y=y)
        ]
        if fits[0] == -300 or fits[-1] == 300:
            raise ValueError("k is not bounded")
        return Fraction(len(fits) if text.startswith("How many") else fits[0])
    raise ValueError(f"unknown question: {text}")


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw_solve,
        solve_solve,
        est_seconds={"easy": 45, "medium": 75, "hard": 100},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        draw_model,
        solve_model,
        est_seconds={"easy": 70, "medium": 80, "hard": 110},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ------------------------------------


def _one_option(q, fits) -> str:
    (found,) = [ident for ident, content in q.options.items() if fits(*formulas(content))]
    return found


def _region(q) -> str:
    """The inequality that agrees with the shading and the line the figure's description names."""
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    words = figure["long_description"]
    (x0, y0), (x1, y1) = [
        (int(x), int(y.replace("−", "-"))) for x, y in re.findall(r"\((\d+), (−?\d+)\)", words)
    ]
    if q.stem[-1]["text"] != "Which inequality is graphed?" or "shaded" not in words:
        raise ValueError("the figure or the question is not what the check reads")
    above = "above" in words
    strict = "dashed line" in words

    def shaded(x: int, y: int) -> bool:
        side = (y - y0) * (x1 - x0) - (y1 - y0) * (x - x0)
        if side == 0:
            return not strict
        return (side > 0) == above

    grid = [(x, y) for x in range(-4, 7) for y in range(-6, 7)]
    return _one_option(q, lambda tex: all(c.holds(tex, x=x, y=y) == shaded(x, y) for x, y in grid))


def _table_count(q) -> Fraction:
    (rows,) = [block["rows"] for block in q.stem if block["type"] == "table"]
    (tex,) = formulas(q.stem[-1:])[-1:]
    asked = r"How many of the pairs \((x, y)\) in the table are solutions to \("
    if not q.stem[-1]["text"].startswith(asked):
        raise ValueError("another question is asked")
    return Fraction(sum(c.holds(tex, x=int(x[2:-2]), y=int(y[2:-2])) for x, y in rows))


def _constant_range(q) -> str:
    """For each n, is the inequality true from just above 5 onwards?"""
    tex = formulas(q.stem[:1])[0]
    if "greater than 5 satisfies" not in q.stem[0]["text"]:
        raise ValueError("another set of numbers is named")
    if q.stem[-1]["text"] != r"Which of these describes all possible values of \(n\)?":
        raise ValueError("another question is asked")
    above_five = [5 + Fraction(1, 10**6), 6, 7, 50, 10**6]
    values = [-20, -10, -7, -6, -5, 0, 10]

    def every(n: int) -> bool:
        return all(c.holds(tex, x=x, n=n) for x in above_five)

    def allows(option: str, n: int) -> bool:
        if "=" not in option:
            return c.holds(option, n=n)
        slope, constant = c.line(option, names=("n",))
        return slope * n + constant == 0

    return _one_option(q, lambda option: all(allows(option, n) == every(n) for n in values))


def _property(q) -> str:
    """Each statement tried on many pairs a < b with c below zero."""
    if q.stem[0]["text"] != r"The numbers \(a\) and \(b\) satisfy \(a < b\), and \(c < 0\).":
        raise ValueError("other numbers are named")
    if q.stem[-1]["text"] != "Which inequality must be true?":
        raise ValueError("another question is asked")
    samples = [-7, -2, Fraction(-1, 2), 0, Fraction(1, 3), 4, 11]
    cases = [(a, b, f) for a in samples for b in samples for f in samples if a < b and f < 0]

    def always(tex: str) -> bool:
        return all(c.holds(tex, a=a, b=b, c=f) for a, b, f in cases)

    return _one_option(q, always)


def _shaded_point(q) -> str:
    """s06: the one point on the shaded side of the described line."""
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    words = figure["long_description"]
    (x0, y0), (x1, y1) = [(int(x), int(y)) for x, y in re.findall(r"\((\d+), (\d+)\)", words)]
    asked = "Which point is a solution of the inequality?"
    if q.stem[-1]["text"] != asked or "dashed line" not in words or "above" not in words:
        raise ValueError("the figure or the question is not what the check reads")

    def shaded(tex: str) -> bool:
        x, y = map(int, re.fullmatch(r"\((-?\d+), (-?\d+)\)", tex).groups())
        return (y - y0) * (x1 - x0) > (y1 - y0) * (x - x0)

    return _one_option(q, shaded)


def _between_lines(q) -> Fraction:
    """s07: whole k between the two described lines, ends included."""
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    words = figure["long_description"].replace("−", "-")
    named = [(int(x), int(y)) for x, y in re.findall(r"\((-?\d+), (-?\d+)\)", words)]
    at = int(re.search(r"The point \\\(\((\d+), k\)\\\)", q.stem[1]["text"])[1])
    if q.stem[-1]["text"] != r"How many values can \(k\) have?" or words.count("solid line") != 2:
        raise ValueError("the figure or the question is not what the check reads")
    if "between the lines, to the right" not in words:
        raise ValueError("another region is shaded")
    ends = [
        y0 + Fraction(y1 - y0, x1 - x0) * (at - x0) for (x0, y0), (x1, y1) in (named[:2], named[2:])
    ]
    return Fraction(sum(1 for k in range(-200, 201) if min(ends) <= k <= max(ends)))


_GRID = [Fraction(n, 4) for n in range(-200, 201)]


def _figure(q) -> str:
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    return figure["long_description"].replace("−", "-")


def _named(words: str) -> list[list[tuple[int, int]]]:
    """The points of each sentence of a long description that names a line."""
    found = [
        [(int(x), int(y)) for x, y in re.findall(r"\((-?\d+), (-?\d+)\)", sentence)]
        for sentence in words.split(". ")
    ]
    return [points for points in found if points]


def _through(points: list[tuple[int, int]]) -> tuple[Fraction, Fraction]:
    (x0, y0), (x1, y1) = points[0], points[-1]
    slope = Fraction(y1 - y0, x1 - x0)
    if any(y - y0 != slope * (x - x0) for x, y in points):
        raise ValueError("the points named are not on one line")
    return slope, y0 - slope * x0


def _text(content) -> str:
    (block,) = content
    return block.get("tex", block.get("text"))


def _tables(q) -> str:
    """s08: every row of each table is put into the inequality."""
    (asked,) = c.page(
        q,
        r"Which table gives three pairs \\\(\(x, y\)\\\) that are all solutions of "
        r"\\\((.+?)\\\)\?",
    )

    def all_hold(content) -> bool:
        (table,) = content
        return len(table["rows"]) == 3 and all(
            c.holds(asked[1], x=Fraction(x[2:-2]), y=Fraction(y[2:-2])) for x, y in table["rows"]
        )

    (found,) = [ident for ident, content in q.options.items() if all_hold(content)]
    return found


def _all_positive(q) -> str:
    """s09: each inequality is tried at small, middle and large positive numbers."""
    c.page(q, r"Which inequality is true for every positive number \\\(x\\\)\?")
    values = [Fraction(1, 1000), *(x for x in _GRID if x > 0), Fraction(10**6)]
    return _one_option(q, lambda tex: all(c.holds(tex, x=x) for x in values))


def _canvases(q) -> str:
    """s10: the statement that reads the printed pair, small first, and spends the hours."""
    (story, asked) = c.page(
        q,
        r"Painting a small canvas takes Noor (\d+) hours, and painting a large one takes (\d+) "
        r"hours\. She has at most (\d+) hours, so \\\(\1s \+ \2g \\le \3\\\), where \\\(s\\\) "
        r"and \\\(g\\\) are the numbers of small and large canvases\.",
        r"What does the solution \\\(\(s, g\) = \((\d+), (\d+)\)\\\) mean\?",
    )
    small, large, hours = (int(story[i]) for i in (1, 2, 3))
    s, g = int(asked[1]), int(asked[2])
    if g or small * s + large * g != hours:
        raise ValueError("the pair does not use all the hours on small canvases")
    wanted = f"Noor can paint {s} small canvases and no large ones, using all {hours} hours."
    (found,) = [ident for ident, content in q.options.items() if _text(content) == wanted]
    return found


def _wrong_step(q) -> str:
    """s11: each step is compared with the printed inequality at many numbers."""
    texts = [block["text"] for block in q.stem]
    opening = re.fullmatch(r"A student solves \\\((.+?)\\\) and writes these steps\.", texts[0])
    if not opening or texts[-1] != "Which step is the first mistake?":
        raise ValueError("another question than the one this check answers")
    truth = [c.holds(opening[1], x=x) for x in _GRID]
    for number, text in enumerate(texts[1:-1], 1):
        claim = re.fullmatch(rf"Step {number}: So \\\((-?\d+)\\\) is a solution\.", text)
        if claim:
            right = c.holds(opening[1], x=int(claim[1]))
        else:
            (tex,) = re.fullmatch(rf"Step {number}: \\\((.+?)\\\)", text).groups()
            right = [c.holds(tex, x=x) for x in _GRID] == truth
        if not right:
            (found,) = [i for i, k in q.options.items() if _text(k) == f"Step {number}"]
            return found
    raise ValueError("no step is wrong")


def _greatest_y(q) -> Fraction:
    """s12: every whole y at the printed x."""
    (asked,) = c.page(
        q,
        r"For the inequality \\\((.+?)\\\), what is the greatest integer value of \\\(y\\\) for "
        r"which \\\(\((-?\d+), y\)\\\) is a solution\?",
    )
    x = int(asked[2])
    return Fraction(max(y for y in range(-200, 201) if c.holds(asked[1], x=x, y=y)))


def _outside(q) -> str:
    """s13: the one point that is not on the shaded side of the described solid line."""
    c.page(q, r"Which point is not a solution of the inequality\?")
    words = _figure(q)
    if "solid line" not in words or "region below" not in words:
        raise ValueError("another figure than the one this check reads")
    ((slope, start),) = (_through(points) for points in _named(words))

    def outside(tex: str) -> bool:
        x, y = map(int, re.fullmatch(r"\((-?\d+), (-?\d+)\)", tex).groups())
        return y > slope * x + start

    return _one_option(q, outside)


def _length(q) -> Fraction:
    """s14: every length in half centimeters against the perimeter."""
    (limit, _) = c.page(
        q,
        r"The perimeter of the rectangle is at most (\d+) centimeters\.",
        r"What is the greatest possible value of \\\(L\\\)\?",
    )
    side = int(re.search(r"right side is labeled (\d+)", _figure(q))[1])
    return max(
        length
        for length in (Fraction(n, 2) for n in range(1, 400))
        if 2 * length + 2 * side <= int(limit[1])
    )


def _strip_graph(q) -> str:
    """s15: the system that holds at exactly the points between the two described lines."""
    c.page(q, r"Which system of inequalities is graphed\?")
    words = _figure(q)
    if "below the solid line and above the dashed line" not in words:
        raise ValueError("another figure than the one this check reads")
    flat, slanted = (_through(points) for points in _named(words))
    values = [Fraction(n, 2) for n in range(-10, 13)]

    def shaded(x, y) -> bool:
        return y <= flat[1] and y > slanted[0] * x + slanted[1]

    def fits(first: str, second: str) -> bool:
        return all(
            (c.holds(first, x=x, y=y) and c.holds(second, x=x, y=y)) == shaded(x, y)
            for x in values
            for y in values
        )

    return _one_option(q, fits)


def _doubled_point(q) -> str:
    """s16: each value is put into both inequalities."""
    (asked, _) = c.page(
        q,
        r"The point \\\(\(a, 2a\)\\\) is a solution of the system \\\((.+?)\\\) and "
        r"\\\((.+?)\\\)\.",
        r"Which could be the value of \\\(a\\\)\?",
    )

    def fits(tex: str) -> bool:
        a = Fraction(tex)
        return all(c.holds(asked[i], x=a, y=2 * a) for i in (1, 2))

    return _one_option(q, fits)


def _seats(q) -> Fraction:
    """s17: tables are added one at a time until everyone has a seat."""
    (story, _) = c.page(
        q,
        r"A club has to seat (\d+) people at a dinner\. Two head tables seat (\d+) people each, "
        r"and every other table seats (\d+)\.",
        r"What is the least number of other tables the club needs\?",
    )
    people, head, each = (int(story[i]) for i in (1, 2, 3))
    return Fraction(next(n for n in range(people) if 2 * head + each * n >= people))


def _copies(q) -> Fraction:
    """s18: both bills are worked out for one number of copies after another."""
    c.page(
        q,
        r"Two companies print a yearbook\. The table shows what each one charges\.",
        r"What is the least number of copies for which company B costs less than company A\?",
    )
    (table,) = [block for block in q.stem if block["type"] == "table"]
    if table["columns"] != ["Company", "Set-up fee", "Price of each copy"]:
        raise ValueError("another table")
    bill = {name: (Fraction(fee[1:]), Fraction(price[1:])) for name, fee, price in table["rows"]}
    (fee_a, each_a), (fee_b, each_b) = bill["A"], bill["B"]
    return Fraction(next(n for n in range(10000) if fee_b + each_b * n < fee_a + each_a * n))


def _trees(q) -> str:
    """s19: each system against the two sentences at every pair of counts."""
    (story, _) = c.page(
        q,
        r"A farmer will plant \\\(r\\\) apple trees and \\\(t\\\) pear trees: no more than (\d+) "
        r"trees in all, and at least twice as many pear trees as apple trees\.",
        r"Which system of inequalities describes this\?",
    )
    total = int(story[1])
    counts = [(r, t) for r in range(total + 6) for t in range(total + 6)]

    def fits(first: str, second: str) -> bool:
        return all(
            (c.holds(first, r=r, t=t) and c.holds(second, r=r, t=t))
            == (r + t <= total and t >= 2 * r)
            for r, t in counts
        )

    return _one_option(q, fits)


def _fourth_month(q) -> Fraction:
    """s20: the mean of the four months for one April after another."""
    (wish, _) = c.page(
        q,
        r"Ravi wants the mean amount saved over the four months from January through April to "
        r"be at least \$(\d+)\.",
        r"What is the least amount, in dollars, that Ravi can save in April\?",
    )
    saved = re.search(r"Saved: Jan: (\d+); Feb: (\d+); Mar: (\d+)\.", _figure(q))
    months = [int(value) for value in saved.groups()]
    return Fraction(next(a for a in range(1000) if Fraction(sum(months) + a, 4) >= int(wish[1])))


def _setting(q) -> Fraction:
    """s21: every whole setting is tried against every plant."""
    (_, story) = c.page(
        q,
        r"The table shows the lowest and highest air temperatures that three plants in a "
        r"greenhouse can stand\.",
        r"The thermostat of the greenhouse takes whole degrees only, and the air can be up to "
        r"([\d.]+) degrees above or below the setting\. What is the greatest setting, in degrees "
        r"Celsius, at which the air always suits all three plants\?",
    )
    (table,) = [block for block in q.stem if block["type"] == "table"]
    if table["columns"] != ["Plant", "Lowest (°C)", "Highest (°C)"]:
        raise ValueError("another table")
    swing = Fraction(story[1])
    limits = [(int(low), int(high)) for _, low, high in table["rows"]]
    return Fraction(
        max(
            n
            for n in range(100)
            if all(low <= n - swing and n + swing <= high for low, high in limits)
        )
    )


def _negative_factor(q) -> str:
    """s22: each option against the inequality at several negative k."""
    (given, _) = c.page(
        q,
        r"In the inequality \\\((.+?)\\\), \\\(k\\\) is a constant and \\\(k < 0\\\)\.",
        r"Which describes all solutions of the inequality\?",
    )
    pairs = [(x, Fraction(k, 2)) for k in range(-9, 0) for x in _GRID]
    truth = [c.holds(given[1], x=x, k=k) for x, k in pairs]
    return _one_option(q, lambda tex: [c.holds(tex, x=x, k=k) for x, k in pairs] == truth)


def _never_true(q) -> Fraction:
    """s23: quarters are tried for k, each against values of x far apart."""
    (given, _) = c.page(
        q,
        r"In the inequality \\\((.+?)\\\), \\\(k\\\) is a constant\.",
        r"What is the greatest value of \\\(k\\\) for which the inequality has no solution\?",
    )
    values = (-1000, -7, 0, 7, 1000)
    found = max(
        Fraction(n, 4)
        for n in range(-400, 401)
        if not any(c.holds(given[1], x=Fraction(x), k=Fraction(n, 4)) for x in values)
    )
    if not all(c.holds(given[1], x=Fraction(x), k=found + Fraction(1, 4)) for x in values):
        raise ValueError("the inequality does not turn on k alone")
    return found


def _stretch(q) -> Fraction:
    """s24: the whole x between the two described lines at the printed height."""
    (_, asked) = c.page(
        q,
        r"Dana earns money babysitting, \\\(x\\\) hours, and walking dogs, \\\(y\\\) hours, and "
        r"has two goals\. The shaded region, with its boundary lines, shows all pairs "
        r"\\\(\(x, y\)\\\) that meet both goals\.",
        r"Dana walks dogs for exactly (\d+) hours\. How many different whole numbers of hours "
        r"of babysitting meet both goals\?",
    )
    words = _figure(q)
    if "between the two lines, to the right of where they cross" not in words:
        raise ValueError("another figure than the one this check reads")
    y = int(asked[1])
    ends = sorted((y - start) / slope for slope, start in map(_through, _named(words)))
    return Fraction(sum(ends[0] <= x <= ends[1] for x in range(0, 30)))


def _paired_values(q) -> Fraction:
    """s25: every whole k is put into both inequalities."""
    (given, _) = c.page(
        q,
        r"The point \\\(\(k, k \+ 4\)\\\) is a solution of the system \\\((.+?)\\\) and "
        r"\\\((.+?)\\\), and \\\(k\\\) is an integer\.",
        r"How many values can \\\(k\\\) have\?",
    )
    return Fraction(
        sum(all(c.holds(given[i], x=k, y=k + 4) for i in (1, 2)) for k in range(-200, 201))
    )


def _blocks(q) -> Fraction:
    """s26: every pair of counts of at least one each."""
    (story, _) = c.page(
        q,
        r"A toy maker builds cars, each from (\d+) blocks, and trains, each from (\d+) blocks\. "
        r"There are (\d+) blocks, and at least one car and at least one train will be built\. "
        r"Blocks may be left over\.",
        r"How many different pairs \(number of cars, number of trains\) can be built\?",
    )
    car, train, stock = (int(story[i]) for i in (1, 2, 3))
    return Fraction(
        sum(car * m + train * n <= stock for m in range(1, stock + 1) for n in range(1, stock + 1))
    )


def _caterer(q) -> Fraction:
    """s27: the whole bill in cents for one price after another."""
    (story, _) = c.page(
        q,
        r"A caterer charges \\\(p\\\) dollars for food, then adds a service charge of (\d+)% of "
        r"\\\(p\\\) and a \$(\d+) setup fee\. A customer can spend at most \$(\d+) in all\.",
        r"What is the greatest possible value of \\\(p\\\)\?",
    )
    rate, fee, most = Fraction(int(story[1]), 100), int(story[2]), int(story[3])
    return max(
        p for p in (Fraction(n, 100) for n in range(100 * most)) if p * (1 + rate) + fee <= most
    )


def _three_between(q) -> str:
    """s28: the whole numbers between k and the bound are counted at each quarter of k."""
    (given, _) = c.page(
        q,
        r"In the system \\\((.+?)\\\) and \\\((.+?)\\\), \\\(k\\\) is a constant\. The system "
        r"has exactly three integer solutions\.",
        r"Which describes all possible values of \\\(k\\\)\?",
    )
    values = [Fraction(n, 4) for n in range(-12, 33)]
    truth = [
        sum(c.holds(given[1], x=x, k=k) and c.holds(given[2], x=x) for x in range(-50, 51)) == 3
        for k in values
    ]

    def fits(tex: str) -> bool:
        if "=" in tex and "\\le" not in tex:
            left, right = mathread.read_equation(tex)
            return [c.value(left, k=k) == c.value(right, k=k) for k in values] == truth
        return [c.holds(tex, k=k) for k in values] == truth

    return _one_option(q, fits)


def _some_height(q) -> Fraction:
    """s29: the whole x at which a height still fits between the two bounds."""
    c.page(
        q,
        r"What is the greatest integer value of \\\(x\\\) in any solution \\\(\(x, y\)\\\) of "
        r"this system\?",
    )
    first, second = formulas(q.stem[:2])
    heights = [Fraction(n, 2) for n in range(-200, 201)]
    return Fraction(
        max(
            x
            for x in range(-20, 21)
            if any(c.holds(first, x=x, y=y) and c.holds(second, x=x, y=y) for y in heights)
        )
    )


def _corner(q) -> Fraction:
    """s30: the expression at every half step of the two ranges."""
    (given, asked) = c.page(
        q,
        r"The numbers \\\(x\\\) and \\\(y\\\) satisfy \\\((.+?)\\\) and \\\((.+?)\\\)\.",
        r"What is the greatest possible value of \\\((.+?)\\\)\?",
    )
    expression = mathread.read_expr(asked[1])
    values = [Fraction(n, 2) for n in range(-40, 41)]
    return max(
        c.value(expression, x=x, y=y)
        for x in values
        if c.holds(given[1], x=x)
        for y in values
        if c.holds(given[2], y=y)
    )


CHECKS = {
    "s02": _region,
    "s03": _table_count,
    "s04": _constant_range,
    "s05": _property,
    "s06": _shaded_point,
    "s07": _between_lines,
    "s08": _tables,
    "s09": _all_positive,
    "s10": _canvases,
    "s11": _wrong_step,
    "s12": _greatest_y,
    "s13": _outside,
    "s14": _length,
    "s15": _strip_graph,
    "s16": _doubled_point,
    "s17": _seats,
    "s18": _copies,
    "s19": _trees,
    "s20": _fourth_month,
    "s21": _setting,
    "s22": _negative_factor,
    "s23": _never_true,
    "s24": _stretch,
    "s25": _paired_values,
    "s26": _blocks,
    "s27": _caterer,
    "s28": _three_between,
    "s29": _some_height,
    "s30": _corner,
}
