r"""Systems of equations in two variables: a line or a level line against a parabola.

``t1`` solves printed systems: a solution of a simple system and the ordered pair that fits both
equations (easy); a sum or one coordinate of a solution and the number of solutions (medium); and
the constant for which a line or a level line meets the parabola once (hard). ``t2``: how many
points a level line shares with a parabola and the y where a parabola meets an upright line
(easy); the other solution when one is known, a named combination and how far apart two points are
(medium); all constants that give two solutions, and a
slope that gives one (hard).

Why the hard forms are hard, each by the first reading that fails or the two ideas it joins:

* ``_tangent``: there is nothing to solve for until "exactly one solution" is turned into a
  discriminant of zero for the difference of the two expressions.
* ``_vertex_level``: solving for x fails with two unknowns; a level line meets a parabola once
  only at the vertex.
* ``_two_points_for``: the vertex value and the direction of opening are joined.
* ``_slope_once``: the slope stands in the middle coefficient, and a square root gives two values
  of which the question picks one.

``draw`` starts from the solutions. The solvers try rationals in both printed equations, and count
solutions by the discriminant of the difference.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from fractions import Fraction
from functools import partial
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
    plain_text,
)
from apcy.trainer.templates.sat_math import _common as c

SKILL = "sat-m-am-03"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line
TURNS: dict = {}


def _quadratic(a: int, b: int, constant: int) -> str:
    return mathwrite.polynomial({2: a, 1: b, 0: constant})


def _system(first: str, second: str) -> list:
    return [math(f"y = {first}", display=True), math(f"y = {second}", display=True)]


def _from_roots(r: int, s: int, m: int, d: int) -> tuple[int, int, int]:
    """The parabola x^2 + bx + c that meets y = mx + d at x = r and x = s."""
    return 1, m - r - s, r * s + d


# -- t1, easy ----------------------------------------------------------------------


def _origin(rng: Random) -> Draft:
    """y = a x^2 against y = a m x: one solution is at the origin."""
    a, m = rng.choice((1, 1, 2, 3)), c.nonzero(rng, -12, 12)
    if abs(m) == 1 or abs(m) == a:
        raise Reject("plain numbers")
    asked = rng.choice(("x", "y"))
    key = m if asked == "x" else a * m * m
    if abs(key) > 300:
        raise Reject("plain numbers")
    other = a * m * m if asked == "x" else m
    slips = [
        (other, f"This is {'y' if asked == 'x' else 'x'}. The question asks for {asked}.", "asked"),
        (-key, "Set the two right sides equal and keep the sign of each term.", "sign"),
        (a * m, f"Divide both sides by {a}x, not by x alone.", "step"),
    ]
    return Draft(
        stem=[
            *_system(mathwrite.term(a, "x^{2}"), mathwrite.term(a * m, "x")),
            paragraph(r"The system has a solution \((x, y)\) with \(x \ne 0\)."),
            paragraph(rf"What is the value of \({asked}\) in that solution?"),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph("Set the two expressions equal and divide by x, which is not zero:"),
            math(
                rf"{mathwrite.term(a, 'x^{2}')} = {mathwrite.term(a * m, 'x')}, \quad x = {m}", True
            ),
            math(rf"y = {a * m * m}", display=True),
        ],
        identity=f"origin {a} {m} {asked}",
    )


PAIR = r"Which ordered pair \((x, y)\) is a solution to the system?"


def _which_pair(rng: Random) -> Draft:
    taller = rng.random() < 0.5  # whether y is the larger in size, drawn first
    for _ in range(300):
        r, s = c.nonzero(rng, -9, 9), c.nonzero(rng, -9, 9)
        m, d = c.nonzero(rng, -4, 4), c.nonzero(rng, -12, 12)
        a, b, constant = _from_roots(r, s, m, d)
        u = m * r + d
        pairs = ((r, u), (u, r), (-r, -u), (-u, -r))
        if r == s or abs(u) == abs(r) or not u or not b or abs(constant) > 40 or abs(u) > 30:
            continue
        if (abs(u) > abs(r)) != taller:
            continue
        if not any(y == m * x + d and y == x * x + b * x + constant for x, y in pairs[1:]):
            break
    else:
        raise Reject("four different pairs, one of them right")
    exchanged = "The two numbers are exchanged: the first is x."
    turned = "Both signs are turned. Put the pair into both equations."

    def option(pair, feedback: str, correct=False, trap=None) -> Option:
        return Option(c.shown(f"({pair[0]}, {pair[1]})"), feedback, correct, trap)

    return Draft(
        stem=[*_system(_quadratic(a, b, constant), mathwrite.linear(m, d)), paragraph(PAIR)],
        answer=Choices(
            (
                option(pairs[0], "This pair makes both equations true.", True),
                option(pairs[1], exchanged, trap="asked"),
                option(pairs[2], turned, trap="sign"),
                option(pairs[3], f"{exchanged} {turned}", trap="sign"),
            )
        ),
        explanation=[
            paragraph(rf"With \(x = {r}\) both equations give \(y = {u}\)."),
        ],
        identity=f"pair {r} {s} {m} {d}",
    )


# -- t1, medium --------------------------------------------------------------------


def _ask_system(rng: Random) -> tuple[int, int, int, int, int, int, int]:
    """(r, s, m, d, a, b, c) with two whole solutions r < s."""
    r, s = sorted(rng.sample([n for n in range(-9, 10) if n], 2))
    m, d = c.nonzero(rng, -6, 6), c.nonzero(rng, -12, 12)
    a, b, constant = _from_roots(r, s, m, d)
    if not b or abs(constant) > 60 or abs(b) > 15 or r == -s:
        raise Reject("plain numbers")
    return r, s, m, d, a, b, constant


XSUM = r"What is the sum of the x-coordinates of the solutions to the system?"
GREATER = r"What is the greater value of \(x\) among the solutions to the system?"


def _sum_or_greater(rng: Random) -> Draft:
    r, s, m, d, a, b, constant = _ask_system(rng)
    asked = rng.choice((XSUM, GREATER))
    if asked == XSUM:
        key = r + s
        slips = [
            (-b, "The line's slope moves over before the sum is read: subtract it first.", "step"),
            (-key, "The sum of the roots is the opposite of the middle coefficient.", "sign"),
            (r * s, "This is the product of the two x-coordinates.", "asked"),
        ]
    else:
        key = s
        slips = [
            (r, "This is the smaller of the two.", "asked"),
            (-r, "A root makes its factor zero, so its sign is turned.", "sign"),
            (m * s + d, "This is the y-coordinate there.", "asked"),
        ]
    return Draft(
        stem=[*_system(_quadratic(a, b, constant), mathwrite.linear(m, d)), paragraph(asked)],
        answer=c.typed(key, slips),
        explanation=[
            paragraph("Set the two expressions equal and bring everything to one side:"),
            math(rf"{_quadratic(1, b - m, constant - d)} = 0", display=True),
            paragraph(f"The solutions are x = {r} and x = {s}."),
        ],
        identity=f"{asked} {r} {s} {m} {d}",
    )


HOW_MANY = "How many solutions does this system have?"


def _how_many(status: str, rng: Random) -> Draft:
    m, d = c.nonzero(rng, -5, 5), c.nonzero(rng, -9, 9)
    b = c.nonzero(rng, -9, 9)
    if status == "one":
        half = c.nonzero(rng, -5, 5)
        b, constant = m + 2 * half, d + half * half
    else:
        constant = c.nonzero(rng, -12, 20)
    under = (b - m) ** 2 - 4 * (constant - d)
    if (under > 0) != (status == "two") or (under == 0) != (status == "one"):
        raise Reject("another number of solutions")
    if not b or abs(constant) > 45 or abs(under) > 150:
        raise Reject("plain numbers")
    meaning = {"none": "negative", "one": "zero", "two": "positive"}[status]
    said = {
        "none": "No solution needs b² − 4ac to be negative after the line is subtracted.",
        "one": "One solution needs b² − 4ac to be zero after the line is subtracted.",
        "two": "Two solutions need b² − 4ac to be positive after the line is subtracted.",
        "many": "A line and a parabola share two points at most.",
    }
    return Draft(
        stem=[*_system(_quadratic(1, b, constant), mathwrite.linear(m, d)), paragraph(HOW_MANY)],
        answer=Choices(
            tuple(
                Option(
                    words,
                    f"After subtracting, b² − 4ac = {under}, which is {meaning}."
                    if name == status
                    else said[name],
                    name == status,
                    None if name == status else "step",
                )
                for name, words in c.COUNTS.items()
            ),
            "fixed",
        ),
        explanation=[
            paragraph("Set the expressions equal and bring everything to one side:"),
            math(rf"{_quadratic(1, b - m, constant - d)} = 0", display=True),
            math(rf"{c.paren(b - m)}^{{2}} - 4({constant - d}) = {under}", display=True),
        ],
        identity=f"count {m} {d} {b} {constant}",
    )


# -- t1, hard ----------------------------------------------------------------------

K_ONCE = r"What is the value of \(k\)?"
ONCE = r"In this system, \(k\) is a constant, and the system has exactly one solution \((x, y)\)."


def _tangent(rng: Random) -> Draft:
    m = c.nonzero(rng, -5, 5)
    half = c.nonzero(rng, -5, 5)
    b = m - 2 * half
    constant = c.nonzero(rng, -12, 15)
    key = constant - half * half
    if not b or not key or abs(key) > 60:
        raise Reject("plain numbers")
    slips = [
        (constant + half * half, "The discriminant is b² − 4ac: keep the minus sign.", "sign"),
        (constant - (b - m) ** 2, "Divide the square by 4.", "step"),
        (half, "This is the x-coordinate of the solution, not k.", "asked"),
    ]
    line = f"{mathwrite.term(m, 'x')} + k"
    return Draft(
        stem=[
            *_system(_quadratic(1, b, constant), line),
            paragraph(ONCE),
            paragraph(K_ONCE),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph("Set the expressions equal and bring everything to one side:"),
            math(rf"x^{{2}} {'+' if b > m else '-'} {abs(b - m)}x + ({constant} - k) = 0", True),
            paragraph("Exactly one solution means b² − 4ac = 0:"),
            math(rf"{c.paren(b - m)}^{{2}} = 4({constant} - k), \quad k = {key}", display=True),
        ],
        identity=f"tangent {m} {half} {constant}",
    )


def _vertex_level(rng: Random) -> Draft:
    a = rng.choice((1, 2, 3, -1, -2, -3))
    h, v = c.nonzero(rng, -6, 6), c.nonzero(rng, -20, 20)
    b, constant = -2 * a * h, a * h * h + v
    if abs(constant) > 60:
        raise Reject("plain numbers")
    slips = [
        (h, "This is the x-coordinate of the vertex. The level line needs the height.", "asked"),
        (constant, "This is the height at x = 0. The parabola passes it twice.", "step"),
        (a * h * h - b * h + constant, "The axis is at x = -b/(2a); check its sign.", "sign"),
    ]
    return Draft(
        stem=[
            *_system(_quadratic(a, b, constant), "k"),
            paragraph(ONCE),
            paragraph(K_ONCE),
        ],
        answer=c.typed(v, slips),
        explanation=[
            paragraph("A level line meets a parabola once only at its vertex:"),
            math(rf"x = -\frac{{b}}{{2a}} = {h}", display=True),
            math(rf"k = y = {v}", display=True),
        ],
        identity=f"level {a} {h} {v}",
    )


def draw_solve(rng: Random, level: str) -> Draft:
    if level == "easy":
        return c.drawn((_origin, _which_pair), rng)
    if level == "medium":
        if rng.random() < 0.5:
            return c.drawn((_sum_or_greater,), rng)
        status = c.in_turn(TURNS, "count", ("none", "one", "two"))
        return c.drawn((partial(_how_many, status),), rng)
    return c.drawn((_tangent, _vertex_level), rng)


# -- t2, easy ----------------------------------------------------------------------

LEVEL_COUNT = "How many solutions does this system have?"


def _level_count(status: str, rng: Random) -> Draft:
    h, v = c.nonzero(rng, -9, 9), c.nonzero(rng, -9, 9)
    a = rng.choice((1, 2, -1, -2))
    gap = rng.randint(1, 12)
    level = v + (0 if status == "one" else gap if (status == "two") == (a > 0) else -gap)
    opening = "upward" if a > 0 else "downward"
    said = {
        "none": f"The parabola opens {opening} from y = {v}, and y = {level} is on the side it "
        "never reaches."
        if status == "none"
        else "The level line reaches the parabola here.",
        "one": "A level line meets a parabola once only when it passes through the vertex.",
        "two": "Two solutions need the level line on the side to which the parabola opens.",
        "many": "A level line and a parabola share two points at most.",
    }
    right = {
        "none": said["none"],
        "one": f"y = {level} is the height of the vertex, so there is one solution.",
        "two": f"The parabola opens {opening} from y = {v} and passes y = {level} twice.",
    }[status]
    return Draft(
        stem=[
            *_system(
                f"{mathwrite.term(a, _squared(h))} {'+' if v > 0 else '-'} {abs(v)}", str(level)
            ),
            paragraph(LEVEL_COUNT),
        ],
        answer=Choices(
            tuple(
                Option(
                    words,
                    right if name == status else said[name],
                    name == status,
                    None if name == status else "step",
                )
                for name, words in c.COUNTS.items()
            ),
            "fixed",
        ),
        explanation=[
            paragraph(
                f"The vertex is at height {v} and the parabola opens {opening}. Compare "
                f"{level} with {v}."
            ),
        ],
        identity=f"level {a} {h} {v} {level}",
    )


AT = r"What is the value of \(y\) in the solution to the system?"


def _at_value(rng: Random) -> Draft:
    """A parabola and x = n: putting n for x is all there is to do."""
    a = rng.choice((1, 1, 2, -1))
    b, constant = c.nonzero(rng, -9, 9), c.nonzero(rng, -12, 12)
    n = c.nonzero(rng, -6, 6)
    key = a * n * n + b * n + constant
    if not key or abs(key) > 120:
        raise Reject("plain numbers")
    slips = [
        (
            -a * n * n + b * n + constant if n < 0 else a * n * n - b * n + constant,
            "The square of a negative number is positive."
            if n < 0
            else "Keep the sign of the x term.",
            "sign",
        ),
        (a * n * n + b * n, "The constant term belongs to the value too.", "step"),
        (n, "This is x. The question asks for y.", "asked"),
    ]
    quadratic = _quadratic(a, b, constant)
    return Draft(
        stem=[
            math(f"y = {quadratic}", display=True),
            math(f"x = {n}", display=True),
            paragraph(AT),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph(f"Put {n} in place of x:"),
            math(
                rf"y = {mathwrite.term(a, f'({n})^{{2}}')} "
                rf"{'+' if b > 0 else '-'} {mathwrite.term(abs(b), f'({n})')} "
                rf"{'+' if constant > 0 else '-'} "
                rf"{abs(constant)} = {key}",
                display=True,
            ),
        ],
        identity=f"at {a} {b} {constant} {n}",
    )


def _squared(h: int) -> str:
    return rf"\left({mathwrite.shift('x', h)}\right)^{{2}}"


APART = "What is the distance between the two points where the graphs of these equations meet?"


def _apart(rng: Random) -> Draft:
    h, v = c.nonzero(rng, -9, 9), c.nonzero(rng, -12, 12)
    half = rng.randint(2, 9)
    level = v + half * half
    key = 2 * half
    if key == abs(h) or abs(level) > 90:
        raise Reject("plain numbers")
    slips = [
        (half, "This is the distance from the axis to one point. There are two points.", "step"),
        (half * half, "Take the square root before going to the two points.", "step"),
        (h + half, "This is the x-coordinate of one point.", "asked"),
    ]
    tail = f"{'+' if v > 0 else '-'} {abs(v)}"
    return Draft(
        stem=[*_system(f"{_squared(h)} {tail}", str(level)), paragraph(APART)],
        answer=c.typed(key, slips),
        explanation=[
            math(rf"{_squared(h)} = {half * half}", display=True),
            paragraph(
                f"So x = {h + half} or x = {h - half}. The points have the same height and are "
                f"{key} apart."
            ),
        ],
        identity=f"apart {h} {v} {half}",
    )


# -- t2, medium --------------------------------------------------------------------


def _other_point(rng: Random) -> Draft:
    r, s, m, d, a, b, constant = _ask_system(rng)
    known, key = (r, s) if rng.random() < 0.5 else (s, r)
    y = m * known + d
    slips = [
        (-known - b, "The line's slope changes the sum of the two x-coordinates.", "step"),
        (-key, f"Check the sign: the two x-coordinates add to {m - b}.", "sign"),
        (m * key + d, "This is the y-coordinate of the other point.", "asked"),
    ]
    return Draft(
        stem=[
            *_system(_quadratic(a, b, constant), mathwrite.linear(m, d)),
            paragraph(rf"One solution to this system is \(({known}, {y})\)."),
            paragraph("What is the x-coordinate of the other solution?"),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph("Setting the expressions equal gives:"),
            math(rf"{_quadratic(1, b - m, constant - d)} = 0", display=True),
            paragraph(f"The two roots add to {m - b}, so the other one is {key}."),
        ],
        identity=f"other {known} {key} {m} {d}",
    )


def _combined(rng: Random) -> Draft:
    r, s, m, d, a, b, constant = _ask_system(rng)
    if r > 0 or s < 0:
        raise Reject("one positive and one negative x")
    y = m * s + d
    word, key = rng.choice((("x + y", s + y), ("y - x", y - s), ("xy", s * y)))
    if abs(key) > 120 or not y:
        raise Reject("plain numbers")
    at_other = {"x + y": r + m * r + d, "y - x": m * r + d - r, "xy": r * (m * r + d)}[word]
    slips = [
        (at_other, "This uses the solution with a negative x.", "asked"),
        (y, "This is y alone.", "asked"),
        (s, "This is x alone.", "asked"),
    ]
    return Draft(
        stem=[
            *_system(_quadratic(a, b, constant), mathwrite.linear(m, d)),
            paragraph(r"The system has a solution \((x, y)\) with \(x > 0\)."),
            paragraph(rf"What is the value of \({word}\) for that solution?"),
        ],
        answer=c.typed(key, slips),
        explanation=[
            math(rf"{_quadratic(1, b - m, constant - d)} = 0", display=True),
            paragraph(f"The positive root is x = {s}, and then y = {y}."),
        ],
        identity=f"combined {r} {s} {m} {d} {word}",
    )


# -- t2, hard ----------------------------------------------------------------------

TWO = r"Which of these describes all values of \(k\) for which the system has two solutions?"


def _two_for(rng: Random) -> Draft:
    a = rng.choice((1, 2, -1, -2))
    h, v = c.nonzero(rng, -6, 6), c.nonzero(rng, -15, 15)
    b, constant = -2 * a * h, a * h * h + v
    if abs(constant) > 45:
        raise Reject("plain numbers")
    relation = ">" if a > 0 else "<"
    rows = []
    for sign in (">", "<"):
        for number in (v, -v):
            right = (sign, number) == (relation, v)
            notes = []
            if sign != relation:
                notes.append("The direction is the wrong way round for this opening.")
            if number != v:
                notes.append("The height of the vertex has the other sign.")
            rows.append(
                Option(
                    c.shown(f"k {sign} {number}"),
                    "The level line is then on the side to which the parabola opens."
                    if right
                    else " ".join(notes),
                    right,
                    None if right else "sign",
                )
            )
    return Draft(
        stem=[
            *_system(_quadratic(a, b, constant), "k"),
            paragraph(r"In this system, \(k\) is a constant."),
            paragraph(TWO),
        ],
        answer=Choices(tuple(rows)),
        explanation=[
            paragraph(
                f"The vertex is at height {v} and the parabola opens "
                f"{'upward' if a > 0 else 'downward'}, so the level line meets it twice when:"
            ),
            math(f"k {relation} {v}", display=True),
        ],
        identity=f"two {a} {h} {v}",
    )


SLOPE = (
    r"What is the (greater|smaller) value of \\\(k\\\) for which the system has exactly one "
    r"solution\?"
)


def _slope_once(rng: Random) -> Draft:
    """y = x^2 + kx + c^2 against y = mx: (k - m)^2 = 4c^2."""
    m, root = c.nonzero(rng, -9, 9), rng.randint(2, 9)
    constant = root * root
    word = rng.choice(("greater", "smaller"))
    key = m + 2 * root if word == "greater" else m - 2 * root
    if not key or abs(m) == 2 * root:
        raise Reject("plain numbers")
    other = m - 2 * root if word == "greater" else m + 2 * root
    slips = [
        (other, f"This is the other value of k. The question asks for the {word}.", "asked"),
        (2 * root if word == "greater" else -2 * root, "The line's slope was left out.", "step"),
        (m + root if word == "greater" else m - root, "b² = 4ac, so take twice the root.", "step"),
    ]
    return Draft(
        stem=[
            *_system(f"x^{{2}} + kx + {constant}", mathwrite.term(m, "x")),
            paragraph(r"In this system, \(k\) is a constant."),
            paragraph(
                rf"What is the {word} value of \(k\) for which the system has exactly one "
                "solution?"
            ),
        ],
        answer=c.typed(key, slips),
        explanation=[
            math(rf"x^{{2}} + (k {'-' if m > 0 else '+'} {abs(m)})x + {constant} = 0", True),
            paragraph("Exactly one solution means b² − 4ac = 0:"),
            math(
                rf"(k {'-' if m > 0 else '+'} {abs(m)})^{{2}} = {4 * constant}, \quad k = {key}",
                display=True,
            ),
        ],
        identity=f"slope {m} {root} {word}",
    )


def draw_points(rng: Random, level: str) -> Draft:
    if level == "easy":
        if rng.random() < 0.5:
            status = c.in_turn(TURNS, "level", ("none", "one", "two"))
            return c.drawn((partial(_level_count, status),), rng)
        return c.drawn((_at_value,), rng)
    return c.drawn(
        {"medium": (_other_point, _combined, _apart), "hard": (_two_for, _slope_once)}[level], rng
    )


# -- solvers ----------------------------------------------------------------------

CANDIDATES = sorted({Fraction(n, d) for d in (1, 2) for n in range(-60 * d, 60 * d + 1)})


def _expect(q: Printed, *patterns: str) -> None:
    texts = [block["text"] for block in q.stem if block["type"] == "paragraph"]
    if len(texts) != len(patterns) or not all(map(re.fullmatch, patterns, texts)):
        raise ValueError(f"unknown question: {texts}")


def _sides(q: Printed, **fixed):
    """The two right sides, each as a function of x."""
    found = []
    for tex in formulas(q.stem[:2]):
        left, right = mathread.read_equation(tex)
        if tuple(left.variables) != ("y",):
            raise ValueError("an equation of another shape")
        found.append(lambda x, side=right, **at: c.value(side, x=x, **{**fixed, **at}))
    return found


def _difference(q: Printed, **fixed) -> tuple[Fraction, Fraction, Fraction]:
    """(a, b, c) of the first side less the second, checked at two more points."""
    first, second = _sides(q, **fixed)

    def gap(x: int) -> Fraction:
        return first(x) - second(x)

    low, mid, high = gap(-1), gap(0), gap(1)
    a, b = (high + low) / 2 - mid, (high - low) / 2
    if any(gap(x) != a * x * x + b * x + mid for x in (3, -5)):
        raise ValueError("not a quadratic difference")
    return a, b, mid


def _solutions(q: Printed) -> list[tuple[Fraction, Fraction]]:
    first, second = _sides(q)
    return [(x, first(x)) for x in CANDIDATES if first(x) == second(x)]


def _count_of(q: Printed, **fixed) -> str:
    a, b, constant = _difference(q, **fixed)
    under = b * b - 4 * a * constant
    return "two" if under > 0 else "one" if under == 0 else "none"


def _words(q: Printed, status: str) -> list[str]:
    return [ident for ident, content in q.options if plain_text(content) == c.COUNTS[status]]


def solve_solve(q: Printed):
    line = q.stem[-1]["text"]
    if line == HOW_MANY:
        _expect(q, re.escape(line))
        return _words(q, _count_of(q))
    if line == PAIR:
        _expect(q, re.escape(line))
        first, second = _sides(q)
        right = []
        for ident, content in q.options:
            x, y = map(int, re.fullmatch(r"\((-?\d+), (-?\d+)\)", formulas(content)[0]).groups())
            if first(x) == y == second(x):
                right.append(ident)
        return right
    if line in (XSUM, GREATER):
        _expect(q, re.escape(line))
        (low, _), (high, _) = _solutions(q)
        return low + high if line == XSUM else high
    if found := re.fullmatch(r"What is the value of \\\((x|y)\\\) in that solution\?", line):
        _expect(q, re.escape(r"The system has a solution \((x, y)\) with \(x \ne 0\)."), r".+")
        ((x, y),) = [point for point in _solutions(q) if point[0]]
        return x if found[1] == "x" else y
    if line == K_ONCE:
        _expect(q, re.escape(ONCE), re.escape(line))
        found = [Fraction(k) for k in range(-200, 201) if _count_of(q, k=Fraction(k)) == "one"]
        (k,) = found
        return k
    raise ValueError(f"unknown question: {line}")


def solve_points(q: Printed):
    line = q.stem[-1]["text"]
    if line == AT:
        _expect(q, re.escape(line))
        parabola, upright = formulas(q.stem[:2])
        _, right = mathread.read_equation(parabola)
        x = Fraction(re.fullmatch(r"x = (-?\d+)", upright)[1])
        return c.value(right, x=x)
    if line == LEVEL_COUNT:
        _expect(q, re.escape(line))
        return _words(q, _count_of(q))
    if line == APART:
        _expect(q, re.escape(line))
        (low, y_low), (high, y_high) = _solutions(q)
        assert y_low == y_high
        return high - low
    if line == "What is the x-coordinate of the other solution?":
        _expect(q, r"One solution to this system is .+\.", re.escape(line))
        x, y = map(int, re.search(r"\\\(\((-?\d+), (-?\d+)\)\\\)", q.stem[2]["text"]).groups())
        found = _solutions(q)
        if (x, y) not in found:
            raise ValueError("the named point is not a solution")
        ((other, _),) = [point for point in found if point[0] != x]
        return other
    if found := re.fullmatch(
        r"What is the value of \\\((x \+ y|y - x|xy)\\\) for that solution\?", line
    ):
        _expect(q, re.escape(r"The system has a solution \((x, y)\) with \(x > 0\)."), r".+")
        ((x, y),) = [point for point in _solutions(q) if point[0] > 0]
        return {"x + y": x + y, "y - x": y - x, "xy": x * y}[found[1]]
    if line == TWO:
        _expect(q, re.escape(r"In this system, \(k\) is a constant."), re.escape(line))
        values = [Fraction(n, 2) for n in range(-120, 121)]
        two = {k: _count_of(q, k=k) == "two" for k in values}
        return [
            ident
            for ident, content in q.options
            if all(c.holds(formulas(content)[0], k=k) == two[k] for k in values)
        ]
    if found := re.fullmatch(SLOPE, line):
        _expect(q, re.escape(r"In this system, \(k\) is a constant."), SLOPE)
        fits = [k for k in range(-60, 61) if _count_of(q, k=Fraction(k)) == "one"]
        low, high = fits
        return Fraction(high if found[1] == "greater" else low)
    raise ValueError(f"unknown question: {line}")


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw_solve,
        solve_solve,
        est_seconds={"easy": 55, "medium": 80, "hard": 100},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        draw_points,
        solve_points,
        est_seconds={"easy": 55, "medium": 85, "hard": 100},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ------------------------------------


def _asked(q, ending: str) -> str:
    text = plain_text(q.stem[-1:])
    if not text.endswith(ending):
        raise ValueError("another question than the one this check answers")
    return text


def _one(q, fits) -> str:
    (found,) = [ident for ident, content in q.options.items() if fits(formulas(content)[0])]
    return found


def _displayed(q) -> list[str]:
    return [block["tex"] for block in q.stem if block["type"] == "math-display"]


def _integer_solutions(q) -> list[tuple[int, int]]:
    """Every point with whole coordinates, in a box wide enough, on both printed graphs."""
    sides = [mathread.read_equation(tex) for tex in _displayed(q)]

    def holds(x: int, y: int) -> bool:
        return all(c.value(left, x=x, y=y) == c.value(right, x=x, y=y) for left, right in sides)

    found = [(x, y) for x in range(-30, 31) for y in range(-60, 61) if holds(x, y)]
    if not found:
        raise ValueError("no solution found")
    return found


def _drawn(q) -> list[tuple[int, int]]:
    """The points that the description names on both graphs."""
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    words = figure["long_description"].replace("−", "-")
    parabola, line = re.search(r"A parabola (.+?)\. A straight line (.+?)\.", words).groups()
    first, second = (
        {(int(x), int(y)) for x, y in re.findall(r"\((-?\d+), (-?\d+)\)", named)}
        for named in (parabola, line)
    )
    meet = sorted(first & second)
    if len(meet) != 2:
        raise ValueError("a line meets a parabola twice here")
    return meet


def _drawn_pair(q) -> str:
    _asked(q, r"Which ordered pair \((x, y)\) is a solution to the system?")
    meet = _drawn(q)

    def named(tex: str) -> bool:
        return tuple(map(int, tex.strip("()").split(", "))) in meet

    return _one(q, named)


def _drawn_sum(q) -> Fraction:
    _asked(q, "What is the sum of the y-coordinates of the solutions to the system?")
    return Fraction(sum(y for _, y in _drawn(q)))


def _first_graph_only(q) -> str:
    """s02: the one point that fits the first equation and fails the second."""
    _asked(q, "is on the graph of the first equation but is not a solution of the system?")
    first, second = (mathread.read_equation(tex) for tex in _displayed(q))

    def fits(tex: str) -> bool:
        x, y = map(int, tex.strip("()").split(", "))
        on_first, on_second = (
            c.value(left, x=x, y=y) == c.value(right, x=x, y=y) for left, right in (first, second)
        )
        return on_first and not on_second

    return _one(q, fits)


def _fitting_pair(q) -> str:
    """s09: the one option that is among the points on both graphs."""
    _asked(q, r"Which ordered pair \((x, y)\) satisfies both equations?")
    found = _integer_solutions(q)

    def named(tex: str) -> bool:
        return tuple(map(int, tex.strip("()").split(", "))) in found

    return _one(q, named)


def _sum_of_a_b(q) -> Fraction:
    _asked(q, r"\(a > 0\). What is the value of \(a + b\)?")
    ((x, y),) = [point for point in _integer_solutions(q) if point[0] > 0]
    return Fraction(x + y)


def _product_xy(q) -> Fraction:
    _asked(q, r"with \(x > 0\). What is the value of \(xy\) in that solution?")
    ((x, y),) = [point for point in _integer_solutions(q) if point[0] > 0]
    return Fraction(x * y)


def _product_of_x(q) -> Fraction:
    _asked(q, "What is the product of the x-coordinates of the solutions to the system?")
    (first, _), (second, _) = _integer_solutions(q)
    return Fraction(first * second)


def _once(q) -> str:
    """s04: how often each level or slanted line meets y = x^2, by the discriminant."""
    _asked(q, "Which system has exactly one solution?")
    if r"a system with \(y = x^{2}\)" not in q.stem[0]["text"]:
        raise ValueError("another first equation")

    def once(tex: str) -> bool:
        _, side = mathread.read_equation(tex)
        low, mid = (c.value(side, x=x) for x in (-1, 0))
        slope = mid - low
        return slope * slope + 4 * mid == 0

    return _one(q, once)


def _root_sum(q) -> Fraction:
    """s07: k is tried until the two roots are real and add to the number printed."""
    _asked(q, r"What is the value of \(k\)?")
    total = int(re.search(r"add to (\d+)\.", q.stem[-2]["text"])[1])
    (_, first), (_, second) = [mathread.read_equation(tex) for tex in _displayed(q)]

    def fits(k: int) -> bool:
        def gap(x: int) -> Fraction:
            return c.value(first, x=x) - c.value(second, x=x, k=k)

        low, mid, high = gap(-1), gap(0), gap(1)
        a, b = (high + low) / 2 - mid, (high - low) / 2
        return b * b > 4 * a * mid and -b / a == total

    (k,) = [k for k in range(-50, 51) if fits(k)]
    return Fraction(k)


def _none_for(q) -> str:
    """s08: each statement against the discriminant at many values of c."""
    _asked(q, "for which the system has no real solution?")
    (_, first), (_, second) = [mathread.read_equation(tex) for tex in _displayed(q)]

    def empty(value: Fraction) -> bool:
        def gap(x: int) -> Fraction:
            return c.value(first, x=x) - c.value(second, x=x, c=value)

        low, mid, high = gap(-1), gap(0), gap(1)
        a, b = (high + low) / 2 - mid, (high - low) / 2
        return b * b < 4 * a * mid

    values = [Fraction(n, 4) for n in range(-80, 81)]
    return _one(q, lambda tex: all(c.holds(tex, c=v) == empty(v) for v in values))


def _through_points(points) -> Callable:
    """The line through two points, or the parabola through three."""
    if len(points) == 2:
        (p, u), (r, v) = points
        return lambda x: u + Fraction(v - u, r - p) * (x - p)
    (p, u), (r, v), (s, w) = points[:3]
    a = (Fraction(w - u, s - p) - Fraction(v - u, r - p)) / (s - r)
    b = Fraction(v - u, r - p) - a * (p + r)

    def rule(x):
        return a * x * x + b * x + u - a * p * p - b * p

    if not a or any(rule(x) != y for x, y in points):
        raise ValueError("the described points are not on one parabola")
    return rule


def _named(words: str) -> list[tuple[int, int]]:
    return [(int(x), int(y)) for x, y in re.findall(r"\((-?\d+), (-?\d+)\)", words)]


def _drawn_crossing(q) -> Fraction:
    """s11: the two graphs are rebuilt from their described points and tried at whole x."""
    _asked(q, r"with \(x < 0\). What is the value of \(y\) in that solution?")
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    words = figure["long_description"].replace("−", "-")
    parabola, line = re.search(r"A parabola (.+?)\. A straight line (.+?)\.", words).groups()
    first, second = _through_points(_named(parabola)), _through_points(_named(line))
    (y,) = [first(x) for x in range(-20, 0) if first(x) == second(x)]
    return y


def _drawn_vertex(q) -> Fraction:
    """s12: the level at which a level line meets the drawn parabola once."""
    _asked(q, "does the system have exactly one solution?")
    if r"\(y = f(x)\) and \(y = k\)" not in q.stem[1]["text"]:
        raise ValueError("another system")
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    rule = _through_points(_named(figure["long_description"].replace("−", "-")))
    values = [rule(Fraction(n, 2)) for n in range(-40, 41)]
    downward = rule(1) + rule(-1) < 2 * rule(0)
    return max(values) if downward else min(values)


def _rule(tex: str, **fixed) -> Callable:
    """The right side of ``y = ...`` as a function of x."""
    left, right = mathread.read_equation(tex)
    if tuple(left.variables) != ("y",):
        raise ValueError(f"an equation of another shape: {tex!r}")
    return lambda x, **at: c.value(right, x=Fraction(x), **{**fixed, **at})


def _fitted(q) -> Callable:
    """The parabola through the points of the figure's description."""
    return _through_points(c.drawn_points(q))


GRID = [Fraction(n, 4) for n in range(-200, 201)]


def _meet(first: Callable, second: Callable) -> list[tuple[Fraction, Fraction]]:
    """Both points where a line meets a parabola, found among quarters."""
    found = [(x, first(x)) for x in GRID if first(x) == second(x)]
    if len(found) != 2:
        raise ValueError("two solutions with quarter coordinates were expected")
    return found


def _graphed(q) -> str:
    c.page(q, r"Which system of equations is graphed\?")
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    words = figure["long_description"].replace("\u2212", "-")
    parabola, line = re.search(r"A parabola (.+?)\. A straight line (.+?)\.", words).groups()

    def fits(content) -> bool:
        rules = [_rule(tex) for tex in re.findall(r"\\\((.+?)\\\)", content[0]["text"])]
        drawn = (_named(parabola), _named(line))
        return all(rule(x) == y for rule, points in zip(rules, drawn) for x, y in points)

    (found,) = [ident for ident, content in q.options.items() if fits(content)]
    return found


def _slope_from_solution(q) -> Fraction:
    said, _ = c.page(
        q,
        r"In this system, \\\(m\\\) is a constant, and one solution \\\(\(x, y\)\\\) has "
        r"\\\(x = (-?\d+)\\\)\.",
        r"What is the value of \\\(m\\\)\?",
    )
    parabola, line = _displayed(q)
    x = Fraction(said[1])
    return c.only([c.root(lambda m: _rule(parabola)(x) - _rule(line)(x, m=m))])


def _common_row(q) -> Fraction:
    c.page(
        q,
        r"The table gives values of a quadratic function \\\(f\\\) and a linear function \\\(g\\\) "
        r"at six values of \\\(x\\\)\.",
        r"The system \\\(y = f\(x\)\\\) and \\\(y = g\(x\)\\\) has a solution "
        r"\\\(\(x, y\)\\\) with "
        r"\\\(x > 0\\\)\. What is the value of \\\(x \+ y\\\) in that solution\?",
    )
    rows = [tuple(map(Fraction, row)) for row in c.cells(q)]
    _through_points([(x, f) for x, f, _ in rows])
    _through_points([(x, g) for x, _, g in rows[:2]])
    steps = {(b[2] - a[2]) / (b[0] - a[0]) for a, b in zip(rows, rows[1:])}
    if len(steps) != 1:
        raise ValueError("g is not linear")
    ((x, y),) = [(x, f) for x, f, g in rows if f == g and x > 0]
    return x + y


def _line_for(q) -> str:
    (asked,) = c.page(
        q,
        r"Which equation, together with \\\(y = x\^\{2\}\\\), forms a system whose solutions are "
        r"\\\(\((-?\d+), (\d+)\)\\\) and \\\(\((-?\d+), (\d+)\)\\\)\?",
    )
    p, u, r, v = map(int, asked.groups())
    if (p * p, r * r) != (u, v):
        raise ValueError("a named point is not on the parabola")
    return _one(q, lambda tex: _rule(tex)(p) == u and _rule(tex)(r) == v)


def _two_numbers(q) -> Fraction:
    said, _ = c.page(
        q,
        r"The product of two positive numbers is (\d+), and one of them is (\d+) more than the "
        r"other\.",
        r"What is the greater of the two numbers\?",
    )
    product, more = map(int, said.groups())
    (greater,) = [n for n in GRID if n > more and n * (n - more) == product]
    return greater


def _negative_root(q) -> Fraction:
    c.page(
        q,
        r"In this system, one solution \\\(\(x, y\)\\\) has a negative value of \\\(x\\\)\. What "
        r"is that value of \\\(x\\\)\?",
    )
    curve, line = _displayed(q)
    found = re.fullmatch(r"(\d+)x - y = (-?\d+)", line)
    slope, total = int(found[1]), int(found[2])
    meeting = _meet(_rule(curve), lambda x: slope * x - total)
    return c.only([x for x, _ in meeting if x < 0])


def _with_table_line(q) -> Fraction:
    c.page(
        q,
        r"The table gives two values of the linear function \\\(g\\\)\. What is the y-coordinate "
        r"of the solution to the system \\\(y = f\(x\)\\\) and \\\(y = g\(x\)\\\) that has a "
        r"negative x-coordinate\?",
    )
    g = _through_points([tuple(map(Fraction, row)) for row in c.cells(q)])
    ((_, y),) = [point for point in _meet(_fitted(q), g) if point[0] < 0]
    return y


def _cloth(q) -> str:
    """The rectangle is found from the words; only one system is true of its sides."""
    said, _ = c.page(
        q,
        r"A rectangular tablecloth has length \\\(l\\\) feet and width \\\(w\\\) feet\. Its length "
        r"is (\d+) feet more than twice its width, and its area is (\d+) square feet\.",
        r"Which system of equations models this situation\?",
    )
    more, area = map(int, said.groups())
    (width,) = [w for w in GRID if w > 0 and (w + w + more) * w == area]
    sides = {"l": width + width + more, "w": width}

    def fits(content) -> bool:
        spans = re.findall(r"\\\((.+?)\\\)", content[0]["text"])
        pairs = [mathread.read_equation(tex) for tex in spans]
        return all(c.value(a, **sides) == c.value(b, **sides) for a, b in pairs)

    (found,) = [ident for ident, content in q.options.items() if fits(content)]
    return found


def _level_first(q) -> Fraction:
    said, _ = c.page(
        q,
        r"A gymnast leaves a trampoline, and a camera on a pole beside it starts to rise at the "
        r"same moment\. After \\\(t\\\) seconds the gymnast is \\\((.+?)\\\) meters above the "
        r"floor\. The camera starts ([\d.]+) meters above the floor and rises ([\d.]+) meters "
        r"each second\.",
        r"How high above the floor, in meters, is the gymnast the first time the gymnast and the "
        r"camera are level\?",
    )
    gymnast = mathread.read_expr(said[1])
    start, rate = Fraction(said[2]), Fraction(said[3])
    first = min(t for t in GRID if t >= 0 and c.value(gymnast, t=t) == start + rate * t)
    return start + rate * first


def _wrong_step(q) -> str:
    """The first step whose equation no longer has the gap of the one before, up to a factor."""
    _, one, two, three, _, _ = c.page(
        q,
        r"A student solves the system \\\(x\^\{2\} \+ y\^\{2\} = \d+\\\) and \\\(y = [^\\]+\\\) "
        r"and writes these steps\.",
        r"Step 1: \\\((.+)\\\)",
        r"Step 2: \\\((.+)\\\)",
        r"Step 3: \\\((.+)\\\)",
        r"Step 4: \\\(x = \\sqrt\{12\}\\\) or \\\(x = -\\sqrt\{12\}\\\)",
        r"In which step does the first mistake appear\?",
    )
    circle, line = re.findall(r"\\\((.+?)\\\)", q.stem[0]["text"])
    left, right = mathread.read_equation(circle)
    y = _rule(line)

    def system(x: int) -> Fraction:
        return c.value(left, x=Fraction(x), y=y(x)) - c.value(right)

    def gap(tex: str) -> Callable:
        a, b = mathread.read_equation(tex)
        return lambda x: c.value(a, x=Fraction(x)) - c.value(b, x=Fraction(x))

    before = system
    number = 4
    for index, tex in enumerate((one[1], two[1], three[1]), 1):
        after = gap(tex)
        points = (-3, 0, 1, 4, 9)
        ratio = {after(x) / before(x) for x in points if before(x)}
        if len(ratio) != 1 or any(not before(x) and after(x) for x in points):
            number = index
            break
        before = after
    (found,) = [i for i, content in q.options.items() if plain_text(content) == f"Step {number}"]
    return found


def _wider(q) -> Fraction:
    said, _ = c.page(
        q,
        r"A system is made of \\\((y = x\^\{2\})\\\) and \\\((y = [^\\]+)\\\)\. The second "
        r"equation is then changed to \\\((y = [^\\]+)\\\)\.",
        r"By how much does the distance between the x-coordinates of the two solutions grow\?",
    )
    parabola, old, new = (_rule(tex) for tex in said.groups())

    def apart(line: Callable) -> Fraction:
        (low, _), (high, _) = _meet(parabola, line)
        return high - low

    return apart(new) - apart(old)


def _other_height(q) -> Fraction:
    said, _ = c.page(
        q,
        r"In this system, \\\(k\\\) is a constant, and \\\(\((-?\d+), (-?\d+)\)\\\) is one "
        r"solution\.",
        r"What is the y-coordinate of the other solution\?",
    )
    x, y = map(Fraction, said.groups())
    parabola, line = _displayed(q)
    first, second = _rule(parabola), _rule(line)
    if second(x) != y:
        raise ValueError("the named point is not on the line")
    k = c.only([c.root(lambda k: first(x, k=k) - y)])
    ((_, other),) = [point for point in _meet(lambda at: first(at, k=k), second) if point[0] != x]
    return other


def _single_point(q) -> Fraction:
    """Each positive k and each x among quarters: the two sides must be equal at x, and the
    difference the same on both sides of x, which is a root that is also the turning point."""
    c.page(
        q,
        r"In this system, \\\(k\\\) is a positive constant, and the system has exactly one "
        r"solution \\\(\(x, y\)\\\)\. What is the value of \\\(y\\\)\?",
    )
    curve, line = _displayed(q)
    square, start = map(int, re.fullmatch(r"y = (\d+)x\^\{2\} \+ (\d+)", curve).groups())
    added = int(re.fullmatch(r"y = kx \+ (\d+)", line)[1])
    found = set()
    for k in (k for k in GRID if k > 0):

        def gap(x, k=k):
            return square * x * x + start - (k * x + added)

        found |= {k * x + added for x in GRID if gap(x) == 0 and gap(x - 1) == gap(x + 1)}
    return c.only(found)


def _touching_line(q) -> Fraction:
    """The line touches from below at the lowest value of f(x) - mx."""
    said, _ = c.page(
        q,
        r"In the system \\\(y = f\(x\)\\\) and \\\(y = (\d+)x \+ k\\\), \\\(k\\\) is a constant, "
        r"and the system has exactly one solution\.",
        r"What is the value of \\\(k\\\)\?",
    )
    f = _fitted(q)
    if f(1) + f(-1) <= 2 * f(0):
        raise ValueError("the parabola does not open upward")
    return min(f(x) - int(said[1]) * x for x in GRID)


def _always(q) -> str:
    """Each claim against every pair of constants that gives exactly one solution."""
    c.page(
        q,
        r"In the system \\\(y = x\^\{2\} \+ c\\\) and \\\(y = mx\\\), \\\(c\\\) and \\\(m\\\) are "
        r"constants with \\\(m \\ne 0\\\)\. The system has exactly one solution \\\(\(x, y\)\\\)\.",
        r"Which of these must be true\?",
    )
    cases = []
    for m in (n for n in range(-8, 9) if n):
        for quarter in range(-80, 81):
            constant = Fraction(quarter, 4)
            roots = [x for x in GRID if x * x + constant == m * x]
            if len(roots) == 1 and m * m - 4 * constant == 0:
                cases.append({"c": constant, "m": Fraction(m), "x": roots[0]})

    def holds(tex: str, case: dict) -> bool:
        if "=" in tex:
            left, right = mathread.read_equation(tex)
            return c.value(left, **case) == c.value(right, **case)
        return c.holds(tex, **case)

    return _one(q, lambda tex: all(holds(tex, case) for case in cases))


def _circle_count(q) -> str:
    """The sign changes and zeros of x^2 + (x^2 + p)^2 - r, stepped through in eighths."""
    c.page(q, r"How many solutions does this system have\?")
    circle, parabola = _displayed(q)
    left, right = mathread.read_equation(circle)
    y = _rule(parabola)

    def gap(x: Fraction) -> Fraction:
        return c.value(left, x=x, y=y(x)) - c.value(right)

    values = [gap(Fraction(n, 8)) for n in range(-160, 161)]
    count = sum(v == 0 for v in values) + sum(a * b < 0 for a, b in zip(values, values[1:]))
    words = ("Zero", "One", "Two", "Three", "Four")[count]
    (found,) = [i for i, content in q.options.items() if plain_text(content) == words]
    return found


def _level_apart(q) -> Fraction:
    said, _ = c.page(
        q,
        r"The line \\\(y = k\\\) meets the graph of \\\(y = f\(x\)\\\) at two points whose "
        r"x-coordinates differ by (\d+)\.",
        r"What is the value of \\\(k\\\)\?",
    )
    f = _fitted(q)
    ((low, height),) = [(x, f(x)) for x in GRID if f(x) == min(map(f, GRID))]
    half = Fraction(int(said[1]), 2)
    if f(low - half) != f(low + half):
        raise ValueError("not level")
    return f(low + half)


def _through_vertex(q) -> Fraction:
    c.page(
        q,
        r"In this system, \\\(a\\\) is a constant, and the system has exactly one solution\. The "
        r"graph of \\\(y = mx\\\) passes through the point that is that solution\.",
        r"What is the value of \\\(m\\\)\?",
    )
    parabola, level = _displayed(q)
    if level != "y = a":
        raise ValueError("another second equation")
    f = _rule(parabola)
    lowest = min(map(f, GRID))
    (x,) = [x for x in GRID if f(x) == lowest]
    return lowest / x


def _shared_factor(q) -> Fraction:
    said, _ = c.page(
        q,
        r"The graph of the linear function \\\(g\\\) is shown\. A system is made of "
        r"\\\(y = g\(x\)\\\) and \\\(y = (\d*)\(x - (\d+)\)\(x \+ (\d+)\)\\\)\.",
        r"What is the value of \\\(y\\\) in the solution that has a negative value of \\\(x\\\)\?",
    )
    lead, left, right = (int(part or 1) for part in said.groups())
    points = c.drawn_points(q)
    (p, u), (r, v) = points[:2]

    def line(x):
        return u + Fraction(v - u, r - p) * (x - p)

    if any(line(x) != y for x, y in points):
        raise ValueError("the described points are not on one line")
    meeting = _meet(line, lambda x: lead * (x - left) * (x + right))
    return c.only([y for x, y in meeting if x < 0])


def _both_sides(q) -> Fraction:
    """s32: the least integer height whose level line meets the parabola on both sides of x = 0."""
    c.page(
        q,
        r"In the equation \\\(f\(x\) = k\\\), \\\(k\\\) is an integer constant, and the equation "
        r"has one positive solution and one negative solution\.",
        r"What is the least possible value of \\\(k\\\)\?",
    )
    f = _fitted(q)
    if f(10) + f(-10) <= 2 * f(0):
        raise ValueError("the parabola does not open upward")
    return Fraction(next(k for k in range(-50, 51) if f(0) - k < 0))


CHECKS = {
    "s01": _drawn_pair,
    "s02": _first_graph_only,
    "s03": _drawn_sum,
    "s04": _once,
    "s05": _sum_of_a_b,
    "s06": _product_xy,
    "s07": _root_sum,
    "s08": _none_for,
    "s09": _fitting_pair,
    "s10": _product_of_x,
    "s11": _drawn_crossing,
    "s12": _drawn_vertex,
    "s13": _graphed,
    "s14": _slope_from_solution,
    "s15": _common_row,
    "s16": _line_for,
    "s17": _two_numbers,
    "s18": _negative_root,
    "s19": _with_table_line,
    "s20": _cloth,
    "s21": _level_first,
    "s22": _wrong_step,
    "s23": _wider,
    "s24": _other_height,
    "s25": _single_point,
    "s26": _touching_line,
    "s27": _always,
    "s28": _circle_count,
    "s29": _level_apart,
    "s30": _through_vertex,
    "s31": _shared_factor,
    "s32": _both_sides,
}
