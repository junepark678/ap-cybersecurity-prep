r"""Linear inequalities in one or two variables.

``t1`` solves: which value satisfies a compound inequality and a plain solution set (easy); a
negative coefficient, the least or greatest integer, and a count of integers (medium); a constant
fixed by the solution set or by a point (hard). ``t2`` models: the inequality for a limit and a
point of a system (easy), the most items that fit and the system for two limits (medium), and two
limits joined (hard).

``draw`` starts from the boundary. The solvers read the print and test numbers: an option is a
solution set only if it is true at exactly the same points as the question's inequality, and
counts and extremes are found by trying whole numbers.
"""

from __future__ import annotations

import math as arithmetic
import re
from fractions import Fraction
from random import Random

from apcy.trainer import mathwrite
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
    low = rng.randint(-15, 9)
    high = low + rng.randint(4, 8)
    closed = rng.choice(((True, False), (False, True)))
    first, second = (LE if closed[0] else "<"), (LE if closed[1] else "<")
    key = rng.randint(low + 1, high - 1)
    below = rng.randrange(4)  # where the key stands among the four is drawn first
    under = [low - n for n in (1, 2, 3, 5)]
    over = [high + n for n in (1, 2, 3, 5)]
    end = low if not closed[0] else high  # the end that is left out
    wrong = []
    if (end == low and below) or (end == high and below < 3):
        wrong.append(end)
    pools = (under, below), (over, 3 - below)
    for pool, count in pools:
        taken = sum((value < key) == (pool is under) for value in wrong)
        wrong += rng.sample(pool, count - taken)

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
    a, x = -rng.randint(2, 9), c.nonzero(rng, -9, 9)
    # Either sign, so the unflipped-constant value falls on both sides of the key.
    size = -a * rng.randint(1, 4) if rng.random() < 0.6 else rng.randint(1, 30)
    b = rng.choice((1, -1)) * size
    relation = rng.choice(("<", ">", LE, GE))
    right = a * x + b
    other = Fraction(right + b, a)
    if not right or abs(right) > 90 or other == x:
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


def _point_constant(rng: Random) -> Draft:
    """(k, h) solves y rel mx + b: the constant is in the input, so the sign may turn."""
    m, b = c.nonzero(rng, -7, 7), c.nonzero(rng, -12, 12)
    height = c.nonzero(rng, -20, 30)
    relation = rng.choice(("<", ">", LE, GE))
    edge = Fraction(height - b, m)
    # m k + b stands on the other side of the sign from h.
    shown = TURNED[relation] if m > 0 else relation
    least = shown in (">", GE)
    closed = shown in (LE, GE)
    if abs(m) == 1 or height == b or (edge.denominator == 1 and rng.random() < 0.5):
        raise Reject("an edge worth rounding")
    if least:
        key = arithmetic.ceil(edge) if closed else arithmetic.floor(edge) + 1
    else:
        key = arithmetic.floor(edge) if closed else arithmetic.ceil(edge) - 1
    step = 1 if least else -1
    word = "least" if least else "greatest"
    other = Fraction(height + b, m)
    slips = [
        (key - step, "At this value the point is not a solution. Check the sign.", "boundary"),
        (edge, "This is the edge. The question asks for an integer that works.", "boundary"),
        (
            arithmetic.ceil(other) if least else arithmetic.floor(other),
            "The constant changed sides without changing its sign.",
            "partial-step",
        ),
    ]
    return Draft(
        stem=[
            math(f"y {relation} {mathwrite.linear(m, b)}", display=True),
            paragraph(
                rf"The point \((k, {height})\) is a solution to this inequality, where \(k\) "
                "is an integer."
            ),
            paragraph(rf"What is the {word} possible value of \(k\)?"),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph(rf"Put in \(y = {height}\):"),
            math(f"{height} {relation} {mathwrite.linear(m, b, 'k')}", display=True),
            math(f"{height - b} {relation} {mathwrite.term(m, 'k')}", display=True),
            *([paragraph(f"Dividing by {m} turns the sign round:")] if m < 0 else []),
            math(_bound(shown, edge, "k"), display=True),
            paragraph(f"The {word} integer in this range is {key}."),
        ],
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


FAMILIES = {
    "easy": (_value_test, _solve_positive),
    "medium": (_solve_negative, _extreme_integer, _count_integers),
    "hard": (_constant_for_set, _point_constant, _strip),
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
        (40, 120),
        (15, 45),
        (500, 900),
    ),
    (
        "A club needs at least ${limit} for a trip. It already has ${fixed} and sells plants for "
        "${each} each.",
        "p",
        "plants it must sell",
        False,
        (40, 200),
        (4, 15),
        (300, 900),
    ),
    (
        "Ana may spend no more than ${limit} at a fair. She pays ${fixed} to get in and ${each} "
        "for each ride.",
        "r",
        "rides she can take",
        True,
        (5, 20),
        (2, 8),
        (30, 80),
    ),
    (
        "A writer wants a report of at least {limit} words. The writer has {fixed} words and adds "
        "{each} words in each session.",
        "s",
        "sessions that are needed",
        False,
        (100, 600),
        (80, 250),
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
    rng.shuffle(grid)
    wanted = ((True, True), (True, False), (False, True), (False, False))
    points = [next((p for p in grid if status(p) == want), None) for want in wanted]
    if None in points:
        raise Reject("all four kinds of point")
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


def _most_items(rng: Random) -> Draft:
    story, v, counted, upper, fixed_in, each_in, limit_in = rng.choice(LIMITS)
    fixed, each = rng.randint(*fixed_in), rng.randint(*each_in)
    limit = rng.randint(*limit_in) // 5 * 5
    edge = Fraction(limit - fixed, each)
    if edge.denominator == 1 or edge < 3 or edge > 99:
        raise Reject("an edge between two counts")
    key = arithmetic.floor(edge) if upper else arithmetic.ceil(edge)
    away = 1 if upper else -1
    word = "maximum" if upper else "minimum"
    none = Fraction(limit, each)
    return Draft(
        stem=[
            paragraph(story.format(fixed=fixed, each=each, limit=limit)),
            paragraph(f"What is the {word} number of {counted}?"),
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
            math(f"{each}{v} + {fixed} {LE if upper else GE} {limit}", display=True),
            math(f"{v} {LE if upper else GE} {mathwrite.number(edge)}", display=True),
            paragraph(f"The {'greatest' if upper else 'least'} whole number that fits is {key}."),
        ],
    )


# (the story, the two letters)
BASKETS = (
    "A student buys \\(x\\) notebooks at ${p} each and \\(y\\) folders at ${q} each. The student "
    "buys {words_n} {n} items and spends {words_m} ${money}.",
    "A florist makes \\(x\\) small bouquets of {p} stems and \\(y\\) large bouquets of {q} stems. "
    "The florist makes {words_n} {n} bouquets using {words_m} {money} stems.",
    "A volunteer packs \\(x\\) small boxes of {p} cans and \\(y\\) large boxes of {q} cans. The "
    "volunteer packs {words_n} {n} boxes holding {words_m} {money} cans.",
)


def _two_limits(rng: Random) -> Draft:
    story = rng.choice(BASKETS)
    p, q = sorted(rng.sample(range(3, 15), 2))
    n = rng.randint(6, 30)
    money = rng.randint(8, 30) * 10
    count_up = rng.random() < 0.5  # "at most" for the count, "at least" for the value
    if (count_up and q * n < money) or (not count_up and p * n > money):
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
            paragraph(story.format(p=p, q=q, n=n, money=money, words_n=words_n, words_m=words_m)),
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
        "A gardener buys rose bushes at ${p} each and herb plants at ${q} each",
        "rose bushes",
        "herb plants",
    ),
    ("A coach buys helmets at ${p} each and balls at ${q} each", "helmets", "balls"),
    ("A cafe buys chairs at ${p} each and stools at ${q} each", "chairs", "stools"),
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
                f"{story.format(p=p, q=q)}. The total is at most ${budget}, and there are {rule}."
            ),
            paragraph(f"What is the greatest possible number of {firsts}?"),
        ],
        answer=c.typed(key, slips),
        explanation=[
            *steps,
            math(f"n {LE} {mathwrite.number(edge)}", display=True),
            paragraph(f"So the greatest whole number is {key}."),
        ],
    )


def _system_constant(rng: Random) -> Draft:
    m, b = rng.randint(2, 5), c.nonzero(rng, -9, 9)
    total = rng.randint(8, 30)
    height = rng.randint(3, 20)
    first = Fraction(height - b, m)  # y > mx + b gives x < first
    second = Fraction(total - height)  # x + y < total gives x < second
    edge = min(first, second)
    if first == second or not height - b or abs(edge) < 2:
        raise Reject("two different limits")
    key = arithmetic.ceil(edge) - 1
    looser = arithmetic.ceil(max(first, second)) - 1
    slips = [
        (
            looser,
            "Only one inequality was used. The other does not let k go this far.",
            "partial-step",
        ),
        (key + 1, "At this value one inequality is not true. Check both.", "boundary"),
        (key - 1, "A larger integer also satisfies both.", "boundary"),
    ]
    return Draft(
        stem=[
            math(f"y > {mathwrite.linear(m, b)}", display=True),
            math(f"x + y < {total}", display=True),
            paragraph(
                rf"The point \((k, {height})\) is a solution to this system, where \(k\) is an "
                "integer."
            ),
            paragraph(r"What is the greatest possible value of \(k\)?"),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph(rf"Put \(y = {height}\) into each inequality:"),
            math(f"{height} > {mathwrite.linear(m, b, 'k')}", display=True),
            math(f"k + {height} < {total}", display=True),
            paragraph(
                rf"These give \(k < {mathwrite.number(first)}\) and \(k < {second}\), so the "
                f"greatest integer is {key}."
            ),
        ],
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


def solve_solve(q: Printed):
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
    if text == r"What is the value of \(a\)?":
        return _solve_set_constant(q, tex)
    if found := re.fullmatch(r"What is the (least|greatest) possible value of \\\(k\\\)\?", text):
        y = int(re.search(r"The point \\\(\(k, (-?\d+)\)\\\)", q.stem[-2]["text"])[1])
        fits = [k for k in range(-300, 301) if c.holds(tex, x=k, y=y)]
        return Fraction(min(fits) if found[1] == "least" else max(fits))
    if text == STRIP:
        return _judge_strip(q)
    raise ValueError(f"unknown question: {asked}")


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
    found = re.fullmatch(r"What is the (maximum|minimum) number of [\w ]+\?", q.stem[-1]["text"])
    if found[1] == "maximum":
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


def solve_model(q: Printed):
    text = q.stem[-1]["text"]
    if text == "Which inequality represents this situation?":
        return _judge_limit(q)
    if text.startswith("Which point"):
        return _on_system(q)
    if re.fullmatch(r"What is the (maximum|minimum) number of [\w ]+\?", text):
        return _solve_most(q)
    if text == "Which system of inequalities represents this situation?":
        return _judge_two(q)
    if text.startswith("What is the greatest possible number of "):
        return _solve_mix(q)
    if text == r"What is the greatest possible value of \(k\)?":
        first, second = formulas(q.stem[:2])
        y = int(re.search(r"\\\(\(k, (\d+)\)\\\)", q.stem[-2]["text"])[1])
        return Fraction(
            max(
                k
                for k in range(-300, 301)
                if c.holds(first, x=k, y=y) and c.holds(second, x=k, y=y)
            )
        )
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
        est_seconds={"easy": 50, "medium": 80, "hard": 110},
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


def _trips(q) -> Fraction:
    brought, kept, price = map(int, re.findall(r"\$(\d+)", q.stem[0]["text"]))
    if "greatest number of trips" not in q.stem[-1]["text"]:
        raise ValueError("another quantity is asked")
    return Fraction(max(n for n in range(1000) if brought - price * n >= kept))


CHECKS = {
    "s02": _region,
    "s03": _table_count,
    "s04": _constant_range,
    "s05": _trips,
}
