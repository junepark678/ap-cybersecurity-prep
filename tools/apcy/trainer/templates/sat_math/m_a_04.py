r"""Systems of two linear equations in two variables.

``t1`` solves and models: substitution or choosing the model (easy); elimination, a sum that one
step gives, a sale to set up, or a constant found from a fact about the solution (medium); and the
points of a whole line, or a sum of counts from two totals (hard). ``t2`` is about the number of
solutions: how many there are or which equation completes the system
(easy), the one constant that leaves none or infinitely many, or two constants joined by a
sentence (medium), and the same with the constant in both equations, a constant on both right
sides, or every value of a constant that gives a number of solutions (hard).

Why the hard forms are hard, each by the first reading that fails or the two ideas it joins:

* ``_every_point``: solving for x and y fails, since the two equations are one line; that has to
  be seen and then the line written with a parameter.
* ``_exchanged``: finding the two counts from the first total is not possible and finding them
  from both is long; adding the two equations gives the sum at once.
* ``_two_places``: k stands in both equations, so the slopes give two values of k and only the
  right sides tell them apart.
* ``_shared_right``: setting the two right sides equal is the first move and gives a wrong
  number; the multiple of the left sides applies to the whole right side.
* ``_all_values``: comparing the x and y terms gives one special value of k, but what happens there
  is settled by the right sides, and the other values count too.

``draw`` starts from the solution or from the proportion and works out the constants. The solvers go
the other way: determinants for a printed system, a walk over every whole count for a sale, several
points of each option for a line, and the rank of the two equations at each value of the constant
for the special cases.
"""

from __future__ import annotations

import re
from fractions import Fraction
from functools import cache, partial
from itertools import permutations
from math import gcd, isqrt
from random import Random

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import (
    COUNT,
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
from apcy.trainer.templates.sat_math import _common as common

SKILL = "sat-m-a-04"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line
T2_VERSION = 2

# (who sold, what was counted, the first kind, the second kind)
SALES = (
    ("A drama club", "tickets", "adult tickets", "student tickets"),
    ("A bakery stall", "items", "pies", "muffins"),
    ("A juice bar", "drinks", "smoothies", "juices"),
    ("A plant sale", "pots", "fern pots", "herb pots"),
    ("A car wash", "washes", "van washes", "car washes"),
)
# (where, the dearer kind, the cheaper); each takes a plural in -s
PURCHASES = (
    ("a garden center", "spade", "rake"),
    ("a music shop", "tuner", "cable"),
    ("a bike shop", "bell", "reflector"),
    ("a toy store", "kite", "puzzle"),
    ("a stationery shop", "stapler", "ruler"),
)
TURNS: dict = {}


def _line(a, b, c, x: str = "x", y: str = "y") -> str:
    return f"{mathwrite.signed_sum([(a, x), (b, y)])} = {mathwrite.number(c)}"


def _system(first: str, second: str) -> list:
    return [math(first, display=True), math(second, display=True)]


# -- t1, easy: substitute, or choose the model ------------------------------------


def _substitute(rng: Random) -> Draft:
    x = rng.randint(2, 12)
    a, b = rng.randint(1, 5), rng.randint(2, 5)
    if rng.random() < 0.5:
        p = common.nonzero(rng, -6, 9)
        y = x + p
        given = f"y = {mathwrite.linear(1, p)}"
        working = (
            rf"{mathwrite.term(a, 'x')} + {b}\left({mathwrite.linear(1, p)}\right) = "
            f"{mathwrite.number(a * x + b * y)}"
        )
        c = a * x + b * y
        slips = [
            (y, "This is y. The question asks for x.", "other-quantity"),
            (
                Fraction(c + b * p, a + b),
                "The constant changed sides without changing its sign.",
                "lost-sign",
            ),
            (Fraction(c - p, a + b), "Only x in the brackets was multiplied, not the constant."),
        ]
    else:
        m = rng.randint(2, 4)
        y = m * x
        given = f"y = {mathwrite.term(m, 'x')}"
        c = a * x + b * y
        working = f"{mathwrite.term(a, 'x')} + {b}({mathwrite.term(m, 'x')}) = {c}"
        slips = [
            (y, "This is y. The question asks for x.", "other-quantity"),
            (Fraction(c, a + b), "x was put in place of y, so the factor in front of x was lost."),
            (Fraction(c, a + m), "The coefficient of y was dropped when y was replaced."),
        ]
    second = _line(a, b, c)
    return Draft(
        stem=[
            *_system(given, second),
            paragraph(r"What is the value of \(x\) in the solution to this system?"),
        ],
        answer=common.typed(x, slips),
        explanation=[
            paragraph("The first equation already gives y. Put that expression into the second:"),
            math(working, display=True),
            paragraph(rf"Collect the terms in x and solve: \(x = {x}\)."),
        ],
    )


def _sale(rng: Random):
    who, things, first, second = rng.choice(SALES)
    p = rng.randint(4, 12)
    q = rng.randint(2, p - 1)
    n1, n2 = rng.sample(range(6, 31), 2)
    total = p * n1 + q * n2
    story = (
        f"{who} sold {n1 + n2} {things}: {first} at ${p} each and {second} at ${q} each. "
        f"The sales came to ${total}."
    )
    return story, (first, second), (p, q), (n1, n2), total


def _model(rng: Random) -> Draft:
    who, one, two = rng.choice(PURCHASES)
    a, b, c, d = (rng.randint(2, 7) for _ in range(4))
    price_two, price_one = sorted(rng.sample(range(2, 13), 2))  # the first kind is the dearer
    if a == b or c == d or b == c or a * d == b * c:
        raise Reject("the four systems must differ")
    first, second = a * price_one + b * price_two, c * price_one + d * price_two
    if first == second:
        raise Reject("the two totals must differ")
    swap = rng.random() < 0.5  # which kind x stands for
    names = (two, one) if swap else (one, two)
    by_purchase, by_kind = ((a, b), (c, d)), ((a, c), (b, d))

    def system(rows, exchanged: bool) -> list:
        """The two equations; ``exchanged`` gives each count to the other variable."""
        turned = [row[::-1] if swap != exchanged else row for row in rows]
        return _system(*(_line(*row, total) for row, total in zip(turned, (first, second))))

    kinds = "Each equation gathers the counts of one kind, but a total pays for one purchase"
    options = (
        Option(
            system(by_purchase, False),
            "Each equation is one purchase, with x and y on the counts they price.",
            True,
        ),
        Option(
            system(by_purchase, True),
            f"The counts are exchanged: here x is the price of one {names[1]}.",
            trap="crossed-numbers",
        ),
        Option(system(by_kind, False), f"{kinds}.", trap="crossed-numbers"),
        Option(
            system(by_kind, True),
            f"{kinds}. The rows stand in the other order too.",
            trap="crossed-numbers",
        ),
    )
    return Draft(
        stem=[
            paragraph(
                f"At {who}, {a} {one}s and {b} {two}s cost ${first}, while {c} {one}s and "
                f"{d} {two}s cost ${second}."
            ),
            paragraph(
                rf"Let \(x\) be the price of one {names[0]} and \(y\) the price of one "
                f"{names[1]}, in dollars."
            ),
            paragraph("Which system of equations models the two purchases?"),
        ],
        answer=Choices(options),
        explanation=[
            paragraph(
                f"The first purchase is {a} {one}s and {b} {two}s for ${first}. The second is "
                f"{c} {one}s and {d} {two}s for ${second}. Each gives one equation."
            ),
        ],
        identity=f"model {a} {b} {c} {d} {first} {second} {swap}",
    )


# -- t1, medium: eliminate after one multiplication, or solve a sale ---------------


def _numbers(rng: Random, target: str, shows: str):
    """Two rows (on the asked variable, on the other, right side), of which the second holds
    ``s`` times the first's other coefficient, with x positive in both, so that no equation
    starts with a minus. The mistake ``shows`` gives a whole number that can be an option."""
    at = 0 if target == "x" else 1  # where x stands in (asked, other)
    for _ in range(500):
        u, w = common.nonzero(rng, -9, 9), common.nonzero(rng, -9, 9)
        s = rng.choice((2, 3, -2, -3))
        alpha, beta, gamma = (common.nonzero(rng, -7, 7) for _ in range(3))
        rows = [(alpha, beta), (gamma, s * beta)]
        (alpha, beta), (gamma, delta) = [row if row[at] > 0 else (-row[0], -row[1]) for row in rows]
        s = delta // beta
        if abs(u) == abs(w) or abs(alpha) == 1 or gcd(gamma, delta) != 1 or gamma % alpha == 0:
            continue
        if abs(gamma) == abs(s * alpha):
            continue
        c, f = alpha * u + beta * w, gamma * u + delta * w
        sign = 1 if s > 0 else -1
        wrong = {
            "way": Fraction(f + s * c, gamma + s * alpha),
            "oneside": Fraction(f - sign * c, gamma - s * alpha),
            "sign": Fraction(-u),
        }
        value = wrong[shows]
        if shows == "sign" or (value.denominator == 1 and 0 < abs(value) <= 20):
            return u, w, (alpha, beta, c), (gamma, delta, f), s, wrong
    raise Reject("no coefficients show this mistake")


def _eliminate(rng: Random) -> Draft:
    target = rng.choice(("x", "y"))
    other = "y" if target == "x" else "x"
    shows = rng.choice(("way", "oneside", "sign"))
    u, w, one, two, s, wrong = _numbers(rng, target, shows)

    def line(row) -> str:
        on_u, on_w, right = row
        return _line(*((on_u, on_w) if target == "x" else (on_w, on_u)), right)

    n, adding = abs(s), s < 0
    scaled = tuple(n * value for value in one)
    # Subtract so that the asked variable keeps a positive coefficient.
    top, bottom = (two, scaled) if adding or two[0] > scaled[0] else (scaled, two)
    left = top[0] + bottom[0] if adding else top[0] - bottom[0]
    right = top[2] + bottom[2] if adding else top[2] - bottom[2]
    mistakes = {
        "way": (
            wrong["way"],
            f"The equations have to be {'added' if adding else 'subtracted'}: "
            f"only then does {other} disappear.",
            "lost-sign",
        ),
        "oneside": (
            wrong["oneside"],
            f"One equation was multiplied by {n} on the left and not on the right.",
            "lost-sign",
        ),
        "sign": (
            -u,
            f"Once {other} is gone, what is left says {mathwrite.term(left, target)} = "
            f"{mathwrite.number(right)}, so {target} is {u} and not {-u}.",
            "lost-sign",
        ),
    }
    slips = [(w, f"This is {other}. The question asks for {target}.", "other-quantity")]
    slips.append(mistakes.pop(shows))
    rest = [row for row in mistakes.values() if Fraction(row[0]).denominator == 1]
    rest = [row for row in rest if abs(row[0]) <= 20]
    rest.append((-w, f"This solves for {other}, with its sign lost.", "other-quantity"))
    lines = [line(one), line(two)]
    if rng.random() < 0.5:
        lines.reverse()
    move = (
        rf"Add \({line(two)}\) to it"
        if adding
        else rf"Subtract \({line(two)}\) from it"
        if top is scaled
        else rf"Subtract it from \({line(two)}\)"
    )
    steps = [
        paragraph(rf"To remove {other}, multiply \({line(one)}\) by \({n}\):"),
        math(line(scaled), display=True),
        paragraph(f"{move}. The terms in {other} cancel:"),
        math(f"{mathwrite.term(left, target)} = {mathwrite.number(right)}", display=True),
    ]
    if left != 1:
        steps.append(paragraph(rf"So \({target} = {u}\)."))
    return Draft(
        stem=[
            *_system(*lines),
            paragraph(rf"What is the value of \({target}\) in the solution to this system?"),
        ],
        answer=distract.choices(
            u,
            slips + rest,
            why=f"With {other} at {w}, this value makes both equations true.",
            order="fixed",
            rng=rng,
        ),
        explanation=steps,
        identity=f"eliminate {sorted((one, two))} {target}",
    )


def _combine(rng: Random) -> Draft:
    """x + y or x - y, which one addition or subtraction gives without x and y."""
    q = rng.choice((1, -1))
    asked = "x + y" if q == 1 else "x - y"
    x, y = common.nonzero(rng, -9, 9), common.nonzero(rng, -9, 9)
    a, d, adding = rng.randint(1, 9), rng.randint(1, 9), rng.random() < 0.5
    n = a + d if adding else a - d
    b = common.nonzero(rng, -9, 9)
    e = n * q - b if adding else b - n * q
    key = x + q * y
    if not 2 <= n <= 9 or not e or abs(e) > 9 or a * e == b * d or not key or abs(x) == abs(y):
        raise Reject("keep one plain step that gives a multiple of the sum")
    if abs(b) == abs(e) or a == d:
        raise Reject("one variable would cancel instead")
    c, f = a * x + b * y, d * x + e * y
    single = rng.choice(((x, "x"), (y, "y")))
    slips = [
        (n * key, f"This is {n} times what is asked. Divide by {n}.", "other-quantity"),
        (single[0], f"This is {single[1]} alone.", "other-quantity"),
        (
            x - q * y,
            f"This is x {'minus' if q == 1 else 'plus'} y. The sign in front of y is turned round.",
            "lost-sign",
        ),
    ]
    total = mathwrite.signed_sum([(n, "x"), (n * q, "y")])
    return Draft(
        stem=[
            *_system(_line(a, b, c), _line(d, e, f)),
            paragraph(rf"What is the value of \({asked}\) in the solution to this system?"),
        ],
        answer=common.typed(key, slips),
        explanation=[
            paragraph(
                "Look at what is asked before solving for x and y. "
                + ("Add the equations:" if adding else "Subtract the second from the first:")
            ),
            math(f"{total} = {n * key}", display=True),
            paragraph(rf"Divide by {n}: \({asked} = {key}\)."),
        ],
    )


def _solve_sale(rng: Random) -> Draft:
    story, _, (p, q), counts, total = _sale(rng)
    count = sum(counts)
    dear = rng.random() < 0.5
    price, other = (p, q) if dear else (q, p)
    key, rest = counts if dear else counts[::-1]
    slips = [
        (rest, f"This is the number sold at ${other} each.", "other-quantity"),
        (
            abs(total - other * count),
            "This is a difference in dollars. Divide it by the difference between the prices.",
        ),
    ]
    one_side = Fraction(total - count, price - other)
    if one_side.denominator == 1 and one_side > 0:
        slips.insert(
            1,
            (
                one_side,
                "The counting equation was multiplied by a price on one side only.",
                "lost-sign",
            ),
        )
    return Draft(
        stem=[paragraph(story), paragraph(f"How many were sold at ${price} each?")],
        answer=common.typed(key, slips),
        explanation=[
            paragraph(
                rf"Let \(x\) be the number sold at ${price} and \(y\) the number sold at ${other}. "
                "One equation counts, the other adds up the money:"
            ),
            *_system(f"x + y = {count}", f"{price}x + {other}y = {total}"),
            paragraph(
                rf"Multiply the first by \({other}\) to get \({other}x + {other}y = "
                rf"{other * count}\). Subtract one from the other, so that y disappears:"
            ),
            math(
                f"{mathwrite.term(abs(price - other), 'x')} = {abs(total - other * count)}",
                display=True,
            ),
            *([paragraph(rf"So \(x = {key}\).")] if abs(price - other) != 1 else []),
        ],
        identity=f"sale {p} {q} {counts} {dear}",
    )


# -- t1, medium: a constant from a fact about the solution ------------------------


def _from_condition(rng: Random) -> Draft:
    x = common.nonzero(rng, -8, 8)
    if rng.random() < 0.5:
        m = rng.choice((2, 3, -2, -3))
        y = m * x
        condition = f"y = {mathwrite.term(m, 'x')}"
    else:
        p = common.nonzero(rng, -7, 7)
        y = x + p
        condition = f"y = {mathwrite.linear(1, p)}"
        m = None
    a, b = rng.randint(2, 6), common.nonzero(rng, -5, 5)
    k, e = common.nonzero(rng, -9, 9), common.nonzero(rng, -6, 6)
    slope = m if m is not None else 1
    if not y or abs(x) == abs(y) or not a + b * slope or k * b == a * e or abs(k) == 1:
        raise Reject("keep one solution and a constant that must be worked out")
    c, f = a * x + b * y, k * x + e * y
    second = f"kx {'-' if e < 0 else '+'} {mathwrite.term(abs(e), 'y')} = {f}"
    slips = [
        (
            Fraction(f - e * x, y),
            "The values of x and y were put into each other's places.",
            "crossed-numbers",
        ),
        (x, "This is x in the solution. The question asks for k.", "other-quantity"),
        (Fraction(f + e * y, x), "The y term changed sides without changing sign.", "lost-sign"),
        (y, "This is y in the solution. The question asks for k.", "other-quantity"),
    ]
    return Draft(
        stem=[
            *_system(_line(a, b, c), second),
            paragraph(
                rf"In this system, \(k\) is a constant. The solution \((x, y)\) also satisfies "
                rf"\({condition}\)."
            ),
            paragraph(r"What is the value of \(k\)?"),
        ],
        answer=common.typed(k, slips),
        explanation=[
            paragraph(
                rf"Use \({condition}\) in the equation without k. It gives \(x = {x}\), "
                rf"and then \(y = {y}\)."
            ),
            paragraph("Both values must also fit the other equation:"),
            math(f"{mathwrite.term(x, 'k')} = {f} - {common.paren(e * y)}", display=True),
            paragraph(rf"So \(k = {k}\)."),
        ],
    )


def _every_point(rng: Random) -> Draft:
    """Two multiples of one line: its points, written with r.

    The wrong constant is the right side left as it was, which is larger than the key's, or the
    right side divided by the other coefficient, which is smaller, each half the time.
    """
    smaller = rng.random() < 0.5
    free_x = rng.random() < 0.5  # r stands for x and y follows, or the other way round
    for _ in range(500):
        a, b, t = rng.randint(2, 7), common.nonzero(rng, -7, 7), common.nonzero(rng, -12, 12)
        # The coefficient of the variable solved for, and of the one that r stands for.
        solved, free = (b, a) if free_x else (a, b)
        if gcd(a, b) != 1 or abs(b) == 1 or abs(t) == abs(b):
            continue
        if smaller and (abs(solved) >= abs(free) or t % free):
            continue
        if not smaller and abs(t) > 6:
            continue
        break
    else:
        raise Reject("no line shows this slip")
    c = t * solved
    one, two = rng.sample((1, 2, 3, 4, 5), 2)
    if gcd(one, two) != 1:
        raise Reject("a system in plain numbers")
    slope = Fraction(-free, solved)
    wrong, slip = rng.choice(
        (
            (-slope, "The term in r kept its sign when it changed sides."),
            (1 / slope, "The coefficients of x and y were divided the wrong way round."),
        )
    )
    trap = "lost-sign" if wrong == -slope else None
    first, second = ("x", "y") if free_x else ("y", "x")
    if smaller:
        other = c // free
        late = (
            f"The number on the right was divided by the coefficient of {first}, not of {second}."
        )
    else:
        other = c
        late = "The number on the right was not divided along with the term in r."

    def point(slope: Fraction, constant: int) -> list:
        found = mathwrite.linear(slope, constant, "r")
        return [math(rf"\left(r, {found}\right)" if free_x else rf"\left({found}, r\right)")]

    lines = [_line(m * a, m * b, m * c) for m in (one, two)]
    return Draft(
        stem=[
            *_system(*lines),
            paragraph(r"For every real number \(r\), which point is a solution to the system?"),
        ],
        answer=Choices(
            (
                Option(point(slope, t), "It fits both equations, whatever r is.", True),
                Option(point(wrong, t), slip, trap=trap),
                Option(point(slope, other), late),
                Option(point(wrong, other), f"{slip} {late}", trap=trap),
            )
        ),
        explanation=[
            paragraph("Both equations are multiples of one equation, so they are one line:"),
            math(_line(a, b, c), display=True),
            paragraph(rf"Put \(r\) for \({first}\) and solve for \({second}\):"),
            math(f"{second} = {mathwrite.linear(slope, t, 'r')}", display=True),
        ],
        identity=f"points {a} {b} {c} {free_x}",
    )


def _exchanged(rng: Random) -> Draft:
    """Two totals of one sale; the sum of the counts comes at one stroke."""
    who, things, one, two = rng.choice(SALES)
    p = rng.randint(5, 12)
    q = rng.randint(2, p - 2)
    n1, n2 = rng.sample(range(6, 31), 2)
    now, then = p * n1 + q * n2, q * n1 + p * n2
    return Draft(
        stem=[
            paragraph(
                f"{who} sold {one} at ${p} each and {two} at ${q} each. "
                f"The sales came to ${now}. With the two prices exchanged, the same {things} "
                f"would have brought in ${then}."
            ),
            paragraph("How many were sold altogether?"),
        ],
        answer=common.typed(
            n1 + n2,
            [
                (
                    abs(n1 - n2),
                    "This is how many more of one kind were sold than of the other: the equations "
                    "were subtracted, and the question asks for the sum.",
                    "lost-sign",
                ),
                (n1, f"This is the number sold at ${p} each.", "other-quantity"),
                (n2, f"This is the number sold at ${q} each.", "other-quantity"),
            ],
        ),
        explanation=[
            paragraph(rf"With \(x\) sold at ${p} and \(y\) at ${q}, the two totals say:"),
            *_system(f"{p}x + {q}y = {now}", f"{q}x + {p}y = {then}"),
            paragraph("The question asks for x + y, so add the equations:"),
            math(f"{p + q}x + {p + q}y = {now + then}", display=True),
            paragraph(rf"Divide by {p + q}: \(x + y = {n1 + n2}\)."),
        ],
        identity=f"exchanged {p} {q} {n1} {n2}",
    )


FAMILIES = {
    "easy": (_substitute, _model),
    "medium": (_eliminate, _combine, _solve_sale, _from_condition),
    "hard": (_every_point, _exchanged),
}


def draw_solve(rng: Random, level: str) -> Draft:
    return common.drawn(FAMILIES[level], rng)


# -- t2: the constant that leaves no solution or infinitely many ------------------

QUESTIONS = {
    "none": r"If the system has no solution, what is the value of \(k\)?",
    "many": r"If the system has infinitely many solutions, what is the value of \(k\)?",
}


def _one_place(rng: Random) -> Draft:
    asked = rng.choice(("none", "many"))
    a, b = rng.randint(2, 7), common.nonzero(rng, -7, 7)
    c = common.nonzero(rng, -12, 12)
    s = rng.choice((2, 3, 4, 5, -2, -3))
    if abs(b) == 1 or gcd(a, b) != 1 or abs(c) in (a, abs(b)):
        raise Reject("keep the multiple in plain numbers")
    constant = asked == "many" and rng.random() < 0.5
    on_x = not constant and rng.random() < 0.5
    if asked == "none":
        right = s * c + common.nonzero(rng, -9, 9)
        if not right:
            raise Reject("zero on the right")
    else:
        right = s * c
    first = _line(a, b, c)
    known = b if on_x else a  # the coefficient whose multiple is printed
    if constant:
        key, unscaled = s * c, c
        second = f"{mathwrite.signed_sum([(s * a, 'x'), (s * b, 'y')])} = k"
    elif on_x:
        key, unscaled = s * a, a
        tail = mathwrite.term(abs(s * b), "y")
        second = f"kx {'-' if s * b < 0 else '+'} {tail} = {right}"
    else:
        key, unscaled = s * b, b
        second = f"{mathwrite.term(s * a, 'x')} + ky = {right}"
    slips = [
        (
            unscaled,
            "This number is copied from the first equation. The second is a multiple of it.",
            "slope-only" if constant else None,
        ),
        (
            -key,
            f"The multiple keeps its sign: k = {s} · {common.paren(unscaled)} = {key}.",
            "lost-sign",
        ),
        (Fraction(unscaled, s), "The multiple was divided out where it had to be multiplied in."),
    ]
    matched = (
        "With infinitely many solutions, all three numbers of the second equation are the same "
        "multiple of those in the first."
        if asked == "many"
        else "With no solution, the x and y coefficients of the second equation are the same "
        "multiple of those in the first, and the right side is not."
    )
    return Draft(
        stem=[
            *_system(first, second),
            paragraph(r"In this system, \(k\) is a constant."),
            paragraph(QUESTIONS[asked]),
        ],
        answer=common.typed(key, slips),
        explanation=[
            paragraph(
                rf"{matched} The multiple is \({s * known} \div {common.paren(known)} = {s}\)."
            ),
            math(f"k = {s} \\cdot {common.paren(unscaled)} = {key}", display=True),
        ],
    )


VALUES = {
    "none": r"For which value of \(k\) does the system have no solution?",
    "many": r"For which value of \(k\) does the system have infinitely many solutions?",
}

# Coefficient pairs whose product is a square, with its root.
PAIRS = tuple(
    (b, d, isqrt(b * d))
    for b in range(2, 26)
    for d in range(2, 26)
    if b != d and isqrt(b * d) ** 2 == b * d
)


def _two_places(asked: str, rng: Random) -> Draft:
    b, d, m = rng.choice(PAIRS)
    sign = rng.choice((1, -1))  # k = sign * m makes one line; the other root, parallel lines
    t = rng.choice((1, 2, 3, 4, -1, -2, -3))
    shared = gcd(m, d)
    c, e = sign * (m // shared) * t, (d // shared) * t
    if abs(c) > 30 or abs(e) > 30:
        raise Reject("large constants")
    one_line, parallel = sign * m, -sign * m
    # One of b and d is smaller than m and one larger, so the key is as often outside as inside.
    other = min(b, d) if rng.random() < 0.5 else rng.choice((max(b, d), b * d))
    read = (
        "This is a coefficient read off the equations. Put it in for k: the terms in x and the "
        "terms in y give different multiples."
    )
    notes = (
        read,
        "This is a coefficient with its sign turned. Put it in for k: the terms in x and the terms "
        "in y give different multiples.",
    )
    if other == b * d:
        notes = (
            f"This is {b} times {d}, which is the square of k. Take the root.",
            f"This is {b} times {d} with a minus sign. The square of k is {b * d}: take the root.",
        )
    options = [
        (
            one_line,
            Option(
                math(str(one_line)),
                "The right sides follow the same multiple: one line, infinitely many solutions.",
                asked == "many",
                None if asked == "many" else "slope-only",
            ),
        ),
        (
            parallel,
            Option(
                math(str(parallel)),
                "The right sides do not follow the multiple: parallel lines, no solution.",
                asked == "none",
                None if asked == "none" else "slope-only",
            ),
        ),
        (other, Option(math(str(other)), notes[0])),
        (-other, Option(math(str(-other)), notes[1])),
    ]
    options.sort(key=lambda row: row[0])
    ratio = mathwrite.number(Fraction(e, c))
    return Draft(
        stem=[
            *_system(
                f"kx + {mathwrite.term(b, 'y')} = {c}", f"{mathwrite.term(d, 'x')} + ky = {e}"
            ),
            paragraph(r"In this system, \(k\) is a constant."),
            paragraph(VALUES[asked]),
        ],
        answer=Choices(tuple(option for _, option in options), "fixed"),
        explanation=[
            paragraph("In both special cases the terms in x and y follow one multiple:"),
            math(rf"\frac{{{d}}}{{k}} = \frac{{k}}{{{b}}}", display=True),
            paragraph(rf"So \(k^{{2}} = {b * d}\), and \(k\) is \({m}\) or \({-m}\)."),
            paragraph(
                rf"The right sides decide between them. Their multiple is \({ratio}\), which is "
                rf"\(\frac{{{d}}}{{k}}\) for \(k = {one_line}\): one line. For "
                rf"\(k = {parallel}\) it is not, so the lines are parallel."
            ),
        ],
        identity=f"square {min(b, d)} {max(b, d)} {asked} {sign}",
    )


def _shared_right(rng: Random) -> Draft:
    """The sign of the key is drawn first: a positive one stands among the coefficients more often
    than not, and would nearly vanish if the whole draw were made again."""
    sign = rng.choice((1, -1))
    return common.drawn((partial(_shared_case, sign),), rng)


def _within_one_step(key: int, shown: list[int]) -> bool:
    """Whether the key, sign aside, is a printed number or one operation on two of them."""
    reach: set = set(shown)
    for x, y in permutations(shown, 2):
        reach |= {x + y, abs(x - y), x * y, Fraction(x, y)}
    return abs(key) in reach


def _shared_numbers(sign: int, rng: Random) -> tuple[int, ...] | None:
    """One try at the coefficients, the key and the two right sides."""
    a, b = rng.randint(2, 5), common.nonzero(rng, -5, 5)
    one, two = rng.sample((1, 2, 3, 4), 2)
    key = sign * rng.randint(2, 25)
    p, r = common.nonzero(rng, -5, 5), common.nonzero(rng, -9, 9)
    q = common.nonzero(rng, -12, 12)
    s = Fraction(two, one)
    t = s * (p * key + q) - r * key
    # plain numbers, one value of k, and a right side that needs the multiple
    if gcd(a, b) != 1 or abs(b) == 1 or gcd(one, two) != 1:
        return None
    if r == s * p or r == p or not p * key + q or t.denominator != 1 or not t or abs(t) > 60:
        return None
    # the digits of the two equations, where a coefficient of 1 is not written
    shown = [one * a, one * abs(b), two * a, two * abs(b), abs(q), abs(int(t))]
    shown += [abs(value) for value in (p, r) if abs(value) != 1]
    if _within_one_step(key, shown):
        return None
    return a, b, one, two, key, p, q, r, int(t)


def _shared_case(sign: int, rng: Random) -> Draft:
    """Two multiples of one left side, with k in both right sides: k makes the right sides follow
    the same multiple."""
    # Few keys are out of reach of one operation, so try here and not by redrawing the family.
    for _ in range(2000):
        if numbers := _shared_numbers(sign, rng):
            break
    else:
        raise Reject("a key that cannot be told")
    a, b, one, two, key, p, q, r, t = numbers
    s = Fraction(two, one)
    slips = [
        (
            Fraction(t - q, p - r),
            "This sets the two right sides equal. The second left side is a multiple of the first, "
            "so the second right side has to be the same multiple of the first.",
        ),
        (
            (t - q) / (s * p - r),
            rf"Only the term in k was multiplied by \({mathwrite.number(s)}\). The number "
            f"{q} has to be multiplied too.",
            "lost-sign",
        ),
    ]
    if p != s * r:
        slips.append(
            (
                (s * t - q) / (p - s * r),
                "The multiple is on the wrong side: the second left side is "
                rf"\({mathwrite.number(s)}\) times the first, so the second right side must be "
                "that many times the first right side.",
            )
        )
    values = {Fraction(value) for value, *_ in slips} - {key}
    if len(values) < 3 or any(value.denominator > 12 for value in values):
        raise Reject("three near values in plain numbers")

    def side(left: int, right: str) -> str:
        return f"{mathwrite.signed_sum([(left * a, 'x'), (left * b, 'y')])} = {right}"

    first = mathwrite.signed_sum([(p, "k"), (q, "")])
    second = mathwrite.signed_sum([(r, "k"), (t, "")])
    factor = mathwrite.number(s)
    return Draft(
        stem=[
            *_system(side(one, first), side(two, second)),
            paragraph(r"In this system, \(k\) is a constant."),
            paragraph(QUESTIONS["many"]),
        ],
        answer=common.typed(key, slips),
        explanation=[
            paragraph(
                rf"The second left side is \({factor}\) times the first. The two equations are one "
                "line only if the whole right side follows:"
            ),
            math(rf"{second} = {factor}\left({first}\right)", display=True),
            math(f"k = {key}", display=True),
        ],
        identity=f"shared {one * a} {one * b} {two} {p} {q} {r} {t}",
    )


# what is asked for -> the words in the question
STATUSES = {
    "atleast": "at least one solution",
    "none": "no solution",
    "many": "infinitely many solutions",
}
ALL_VALUES = r"Which of these describes all values of \(k\) for which the system has {}?"
# (what is asked, whether the two equations are one line at the special k) -> the verdict
VERDICTS = {
    ("atleast", True): "every",
    ("none", True): "never",
    ("many", True): "only",
    ("atleast", False): "except",
    ("none", False): "only",
    ("many", False): "never",
}
# The cases in the order they are taken, so that each verdict is the key as often as the others and
# each question has both its verdicts.
CASES = (
    ("atleast", True),
    ("none", True),
    ("many", True),
    ("atleast", False),
    ("atleast", True),
    ("none", False),
    ("many", False),
    ("atleast", False),
)


def _values_case(asked: str, same: bool, rng: Random) -> Draft:
    """Every k for which the system has so many solutions. At one special k the two left sides are
    multiples of each other, and the right sides settle what happens there."""
    verdict = VERDICTS[asked, same]
    a, b = rng.randint(2, 7), common.nonzero(rng, -7, 7)
    c = common.nonzero(rng, -9, 9)
    one, two = rng.sample((1, 2, 3, 4, 5), 2)
    on_x = rng.random() < 0.5
    if gcd(a, b) != 1 or abs(b) == 1 or gcd(one, two) != 1:
        raise Reject("a line in lowest terms")
    if max(one, two) * max(a, abs(b)) > 20:
        raise Reject("a system in plain numbers")
    special = two * a if on_x else two * b
    # The second right side follows the multiple, or misses it by a little or by being left alone.
    right = two * c
    if not same:
        right = rng.choice((one * c, two * c + common.nonzero(rng, -6, 6)))
    if not right or (not same and right == two * c) or abs(right) > 40:
        raise Reject("a plain right side")
    first = _line(one * a, one * b, one * c)
    second = (
        f"kx {'-' if two * b < 0 else '+'} {mathwrite.term(abs(two * b), 'y')} = {right}"
        if on_x
        else f"{mathwrite.term(two * a, 'x')} + ky = {right}"
    )
    words = {
        "every": r"Every value of \(k\)",
        "except": rf"Every value of \(k\) except \({special}\)",
        "only": rf"Only \(k = {special}\)",
        "never": r"No value of \(k\)",
    }
    there = "describe one line" if same else "describe parallel lines"
    count = "infinitely many solutions" if same else "no solution"
    wanted = STATUSES[asked]

    def counted(name: str) -> tuple[bool, bool]:
        """Whether a description takes in the special k, and the other values."""
        return name in ("every", "only"), name in ("every", "except")

    # The verdict of a learner who takes the right sides the other way.
    swapped = VERDICTS[asked, not same]

    def feedback(name: str) -> str:
        if name == verdict:
            return (
                f"At k = {special} the equations {there}, and for every other k the lines "
                "cross once."
            )
        (at, others), (true_at, true_others) = counted(name), counted(verdict)
        notes = []
        if at != true_at:
            notes.append(
                f"At k = {special} the equations {there}, with {count}, so this value "
                f"{'belongs' if true_at else 'does not belong'} in the answer."
            )
        if others != true_others:
            notes.append(
                f"For every k other than {special} the lines cross once, so these values "
                f"{'belong' if true_others else 'do not belong'} in the answer."
            )
        return " ".join(notes)

    factor = mathwrite.number(Fraction(two, one))
    scaled = mathwrite.number(two * c)
    check = f"= {scaled}" if same else rf"= {scaled}, \text{{ not }} {right}"
    return Draft(
        stem=[
            *_system(first, second),
            paragraph(r"In this system, \(k\) is a constant."),
            paragraph(ALL_VALUES.format(wanted)),
        ],
        answer=Choices(
            tuple(
                Option(
                    words[name],
                    feedback(name),
                    name == verdict,
                    "slope-only" if name == swapped else None,
                )
                for name in words
            ),
            "fixed",
        ),
        explanation=[
            paragraph(
                rf"Only for \(k = {special}\) is the second left side \({factor}\) times the "
                "first. Take the same multiple of the first right side:"
            ),
            math(rf"{factor} \cdot {common.paren(one * c)} {check}", display=True),
            paragraph(
                f"So at k = {special} the equations {there}, with {count}. For every other k "
                "there is exactly one solution."
            ),
        ],
        identity=f"values {one * a} {one * b} {one * c} {two} {right} {on_x} {asked}",
    )


def _all_values(rng: Random) -> Draft:
    """The cases in turn."""
    case = common.in_turn(TURNS, "values", CASES)
    return common.drawn((partial(_values_case, *case),), rng)


def _how_many(status: str, rng: Random) -> Draft:
    a, b, c = rng.randint(2, 7), common.nonzero(rng, -7, 7), common.nonzero(rng, -9, 9)
    s = rng.choice((2, 3, 4, -2))
    if gcd(a, b) != 1 or a == abs(b):
        raise Reject("a line in lowest terms")
    d, e, f = s * a, s * b, s * c
    if status == "none":
        f = rng.choice((c, s * c + common.nonzero(rng, -6, 6)))
    elif status == "one":  # two of the three numbers follow the multiple
        e = rng.choice((b, -s * b))
    if not f or (status == "none" and f == s * c):
        raise Reject("a zero, or the same line")
    follows = rf"The terms in x give the multiple \({s}\)."
    feedback = {
        "none": {
            "none": "The slopes are equal and the lines are distinct, so they never meet.",
            "one": "Lines cross once when their slopes differ. These slopes are equal.",
            "many": "The terms in x and y match, but the right side does not follow.",
            "why": rf"{follows} The y term follows it and the right side does not: "
            rf"\({s} \cdot {common.paren(c)} = {s * c}\), not \({f}\). The lines are parallel.",
        },
        "one": {
            "none": "Parallel lines need equal slopes. Compare the terms in y as well.",
            "one": "The slopes differ, so the lines cross at one point.",
            "many": "The x term and the right side follow one multiple, but the y term does not.",
            "why": rf"{follows} For y it would be \({s} \cdot {common.paren(b)} = {s * b}\), "
            rf"but the coefficient is \({e}\). The slopes differ, so the lines cross once.",
        },
        "many": {
            "none": "The slopes are equal, but the right side follows too: it is one line.",
            "one": "Lines cross once when their slopes differ. These equations are one line.",
            "many": "Every number follows the same multiple, so the equations are one line.",
            "why": rf"{follows} The y term and the right side follow it too, "
            rf"\({s} \cdot {common.paren(b)} = {e}\) and \({s} \cdot {common.paren(c)} = {f}\), "
            "so both equations describe one line.",
        },
    }[status]
    feedback["two"] = "Two different lines meet once at most."
    return Draft(
        stem=[
            *_system(_line(a, b, c), _line(d, e, f)),
            paragraph("How many solutions does this system have?"),
        ],
        answer=Choices(
            tuple(
                Option(
                    words,
                    feedback[name],
                    name == status,
                    "slope-only" if {name, status} == {"none", "many"} else None,
                )
                for name, words in common.COUNTS.items()
            ),
            "fixed",
        ),
        explanation=[paragraph(feedback["why"])],
    )


PARTNER = {
    "none": "Which equation, together with the one above, makes a system with no solution?",
    "many": "Which equation, together with the one above, makes a system with infinitely many "
    "solutions?",
}


def _partner(asked: str, rng: Random) -> Draft:
    """A line in slope-intercept form and four second equations, each ``k`` times a line: slope
    the same or turned, constant multiplied as it should be or not."""
    m, b = common.nonzero(rng, -6, 6), common.nonzero(rng, -9, 9)
    k = rng.choice((2, 3, 4))
    if abs(m) == abs(b):
        raise Reject("two numbers that can be told apart")
    given = f"y = {mathwrite.linear(m, b)}"
    # Left alone or multiplied too far, so that the size of the constant does not say which.
    other = b if rng.random() < 0.45 else (k + 1) * b

    def option(slope: int, constant: int, feedback: str, correct=False, trap=None) -> Option:
        tex = f"{k}y = {mathwrite.linear(slope, constant)}"
        return Option(common.shown(tex), feedback, correct, trap)

    one_line = f"Divided by {k} this is the given equation, so the two are one line."
    parallel = f"Divided by {k} this has the slope {m} and another y-intercept: parallel lines."
    crossing = f"Divided by {k} the slope is {-m}, not {m}, so the two lines cross once."
    return Draft(
        stem=[math(given, display=True), paragraph(PARTNER[asked])],
        answer=Choices(
            (
                option(
                    k * m,
                    k * b,
                    one_line,
                    asked == "many",
                    None if asked == "many" else "slope-only",
                ),
                option(
                    k * m,
                    other,
                    parallel,
                    asked == "none",
                    None if asked == "none" else "slope-only",
                ),
                option(-k * m, k * b, crossing, trap="lost-sign"),
                option(-k * m, other, crossing, trap="lost-sign"),
            )
        ),
        explanation=[
            paragraph(rf"Multiply every term of the given equation by {k}:"),
            math(f"{k}y = {mathwrite.linear(k * m, k * b)}", display=True),
            paragraph(
                "That equation describes the same line, so the system has infinitely many "
                "solutions."
                if asked == "many"
                else "A system with no solution keeps the term in x and changes the number, which "
                "gives a parallel line."
            ),
        ],
        identity=f"partner {m} {b} {k} {other} {asked}",
    )


def _related(asked: str, rng: Random) -> Draft:
    """The two constants of the second equation are tied by a sentence, not named by one letter.

    With no solution the right side is a number and ``a`` is asked. With infinitely many it is a
    third constant, which is asked: a number there would give the multiple away.
    """
    on_x, on_y = rng.randint(2, 7), common.nonzero(rng, -9, 9)
    c = common.nonzero(rng, -12, 12)
    s = rng.choice((2, 3, 4, 5, -2, -3, -4))
    gap = s * (on_y - on_x)
    if abs(on_y) == 1 or gcd(on_x, abs(on_y)) != 1 or abs(on_y - on_x) < 2 or abs(gap) > 40:
        raise Reject("plain coefficients")
    right = s * c + common.nonzero(rng, -9, 9)
    if not right or abs(right) > 90 or abs(s * c) > 90 or abs(c) in (1, abs(s)):
        raise Reject("a plain right side")
    word = "more" if gap > 0 else "less"
    turned = f"b is {abs(gap)} {word} than a, so b - a is {gap} and not {-gap}."
    if asked == "none":
        key, wanted, shown, ending = s * on_x, "a", str(right), "no solution"
        named = r"\(a\) and \(b\) are constants"
        slips = [
            (s * on_y, "This is b. The question asks for a.", "other-quantity"),
            (s, f"This is the multiple. a is the multiple of {on_x}.", "other-quantity"),
            (-key, turned, "lost-sign"),
        ]
    else:
        key, wanted, shown, ending = s * c, "d", "d", "infinitely many solutions"
        named = r"\(a\), \(b\) and \(d\) are constants"
        slips = [
            (c, "The right side follows the same multiple as x and y.", "slope-only"),
            (s, f"This is the multiple. d is the multiple of {c}.", "other-quantity"),
            (-key, turned, "lost-sign"),
        ]
    last = (
        f"t = {s}, \\quad a = {key}"
        if asked == "none"
        else f"t = {s}, \\quad d = {mathwrite.term(c, 't')} = {key}"
    )
    return Draft(
        stem=[
            math(_line(on_x, on_y, c), display=True),
            paragraph(
                rf"A second equation is \(ax + by = {shown}\), where {named} and \(b\) is "
                rf"{abs(gap)} {word} than \(a\). The two equations form a system with {ending}."
            ),
            paragraph(rf"What is the value of \({wanted}\)?"),
        ],
        answer=common.typed(key, slips),
        explanation=[
            paragraph(
                "In both cases the terms in x and y of the second equation are one multiple t of "
                "those of the first:"
            ),
            math(f"a = {on_x}t, \\quad b = {mathwrite.term(on_y, 't')}", display=True),
            paragraph(rf"Then \(b - a\) is \({mathwrite.term(on_y - on_x, 't')} = {gap}\):"),
            math(last, display=True),
        ],
        identity=f"related {on_x} {on_y} {c} {s} {asked}",
    )


SPECIAL = {
    "medium": (_one_place, partial(_related, "none"), partial(_related, "many")),
    # The last two are a slot each in the random choice, so that the other two keep their draws.
    "hard": (*(partial(_two_places, asked) for asked in VALUES), _shared_right, _all_values),
}


@cache
def _starts(level: str) -> dict:
    """The states in which the build hands t2 its variants, each with the variant's number."""
    seeds = (f"{SKILL}/t2{level}/{T2_VERSION}/{n}" for n in range(1, COUNT + 1))
    return {Random(seed).getstate(): number for number, seed in enumerate(seeds, 1)}


def _first_stream(level: str, rng: Random) -> None:
    """The build seeds a variant with the template's version. Seed it as version 1 did, so that
    the forms that did not change since then print as they did."""
    if number := _starts(level).get(rng.getstate()):
        rng.seed(f"{SKILL}/t2{level}/1/{number}")


def draw_special(rng: Random, level: str) -> Draft:
    _first_stream(level, rng)
    if level != "easy":
        return common.drawn(SPECIAL[level], rng)
    # The status is taken in turn, so that each is the key as often as the others.
    if rng.random() < 0.5:
        status = common.in_turn(TURNS, "count", ("none", "one", "many"))
        return common.drawn((partial(_how_many, status),), rng)
    asked = common.in_turn(TURNS, "partner", tuple(PARTNER))
    return common.drawn((partial(_partner, asked),), rng)


# -- solvers ----------------------------------------------------------------------


def _coefficients(tex: str, **more) -> tuple[Fraction, Fraction, Fraction]:
    """(a, b, c) of a printed line, read as a x + b y = c."""
    return _of(mathread.read_equation(tex), tex, **more)


def _of(sides, tex: str, **more) -> tuple[Fraction, Fraction, Fraction]:
    """The same from an equation that has been read, for a check that tries many constants."""
    left, right = sides

    def gap(x: int, y: int) -> Fraction:
        return common.value(left, x=x, y=y, **more) - common.value(right, x=x, y=y, **more)

    base = gap(0, 0)
    a, b = gap(1, 0) - base, gap(0, 1) - base
    # Three values fit a line through anything: x^2 and xy show themselves only here.
    if any(gap(x, y) != a * x + b * y + base for x, y in ((2, 3), (-3, 5))):
        raise ValueError(f"{tex!r} is not linear in x and y")
    return a, b, -base


def _intersection(one, two) -> tuple[Fraction, Fraction]:
    (a, b, c), (d, e, f) = one, two
    det = a * e - d * b
    return (c * e - f * b) / det, (a * f - d * c) / det


def _sale_facts(q: Printed) -> tuple[int, str, str, int, int, int]:
    story = q.stem[0]["text"]
    found = re.fullmatch(
        r"A [a-z ]+ sold (\d+) [a-z]+: ([a-z ]+) at \$(\d+) each and ([a-z ]+) at \$(\d+) "
        r"each\. The sales came to \$(\d+)\.",
        story,
    )
    count, first, p, second, price, total = found.groups()
    return int(count), first, second, int(p), int(price), int(total)


def _split(count: int, p: int, q: int, total: int) -> tuple[int, int]:
    """Every whole split of the count, keeping the one that brings in the total."""
    (found,) = [(n, count - n) for n in range(count + 1) if p * n + q * (count - n) == total]
    return found


def _judge_models(q: Printed) -> list[str]:
    a, one, b, two, first, c, d, second = re.fullmatch(
        r"At [a-z ]+, (\d+) ([a-z ]+)s and (\d+) ([a-z ]+)s cost \$(\d+), while (\d+) \2s and "
        r"(\d+) \4s cost \$(\d+)\.",
        q.stem[0]["text"],
    ).groups()
    names = re.fullmatch(
        r"Let \\\(x\\\) be the price of one ([a-z ]+) and \\\(y\\\) the price of one "
        r"([a-z ]+), in dollars\.",
        q.stem[1]["text"],
    ).groups()
    assert sorted(names) == sorted((one, two))
    purchases = (({one: a, two: b}, first), ({one: c, two: d}, second))
    # Per dollar of the total, so that a multiple of a right equation is right too.
    wanted = sorted(
        tuple(Fraction(int(counts[name]), int(total)) for name in names)
        for counts, total in purchases
    )

    def models(content) -> bool:
        rows = [_coefficients(tex) for tex in formulas(content)]
        return all(c for *_, c in rows) and sorted((a / c, b / c) for a, b, c in rows) == wanted

    return [ident for ident, content in q.options if models(content)]


def _solve_from_condition(q: Printed) -> Fraction:
    one, two = formulas(q.stem[:2])
    condition = formulas(q.stem[2:3])[-1]
    x, y = _intersection(_coefficients(one), _coefficients(condition))
    left, right = mathread.read_equation(two)

    def gap(k: int) -> Fraction:
        return common.value(left, x=x, y=y, k=k) - common.value(right, x=x, y=y, k=k)

    k = -gap(0) / (gap(1) - gap(0))
    if _count_solutions((one, two), k) != "one":
        raise ValueError("the question speaks of the solution, and there is not one")
    return k


def _judge_points(q: Printed) -> list[str]:
    """Every option whose point lies on both lines for several values of r."""
    lines = [_coefficients(tex) for tex in formulas(q.stem[:2])]

    def lies(content) -> bool:
        first, second = mathread.read_tuple(formulas(content)[0])
        return all(
            a * common.value(first, r=r) + b * common.value(second, r=r) == c
            for a, b, c in lines
            for r in (Fraction(-3), Fraction(0), Fraction(1, 2), Fraction(7))
        )

    return [ident for ident, content in q.options if lies(content)]


def _exchanged_count(q: Printed) -> Fraction:
    """Every pair of counts that brings in both totals."""
    p, price, now, then = map(
        int,
        re.fullmatch(
            r"A [a-z ]+ sold [a-z ]+ at \$(\d+) each and [a-z ]+ at \$(\d+) each\. The sales came "
            r"to \$(\d+)\. With the two prices exchanged, the same [a-z]+ would have brought in "
            r"\$(\d+)\.",
            q.stem[0]["text"],
        ).groups(),
    )
    (found,) = {
        (n, (now - p * n) // price)
        for n in range(1, now // p + 1)
        if (now - p * n) % price == 0 and price * n + p * ((now - p * n) // price) == then
    }
    return Fraction(sum(found))


SOLVE_LINES = (
    r"For every real number \(r\), which point is a solution to the system?",
    r"How many were sold altogether?",
    r"How many were sold at $# each?",
    r"What is the value of \(k\)?",
    r"What is the value of \(x + y\) in the solution to this system?",
    r"What is the value of \(x - y\) in the solution to this system?",
    r"What is the value of \(x\) in the solution to this system?",
    r"What is the value of \(y\) in the solution to this system?",
    r"Which system of equations models the two purchases?",
)


def solve_solve(q: Printed):
    common.whole_question(q, SOLVE_LINES)
    question = plain_text(q.stem[-1:])
    if question == "Which system of equations models the two purchases?":
        return _judge_models(q)
    if question == r"What is the value of \(k\)?":
        return _solve_from_condition(q)
    if question == r"For every real number \(r\), which point is a solution to the system?":
        return _judge_points(q)
    if question == "How many were sold altogether?":
        return _exchanged_count(q)
    if question.startswith("How many were sold at $"):
        count, _, _, p, other, total = _sale_facts(q)
        at_p, at_other = _split(count, p, other, total)
        asked = int(re.fullmatch(r"How many were sold at \$(\d+) each\?", question)[1])
        return Fraction({p: at_p, other: at_other}[asked])
    asked = re.fullmatch(
        r"What is the value of \\\((x [+-] y|x|y)\\\) in the solution to this system\?", question
    )[1]
    x, y = _intersection(*(_coefficients(tex) for tex in formulas(q.stem[:2])))
    return {"x": x, "y": y, "x + y": x + y, "x - y": x - y}[asked]


def _count_solutions(lines: tuple[str, str], k: Fraction) -> str:
    (a, b, c), (d, e, f) = (_coefficients(tex, k=k) for tex in lines)
    if a * e - d * b:
        return "one"
    return "none" if a * f - d * c or b * f - e * c else "many"


def _roots(function) -> set[Fraction]:
    """The rational roots of a polynomial of degree two at most, from three of its values."""
    low, mid, high = (function(Fraction(k)) for k in (-1, 0, 1))
    square, linear = (high + low) / 2 - mid, (high - low) / 2
    if not square:
        return {-mid / linear} if linear else set()
    under = linear * linear - 4 * square * mid
    if under < 0:
        return set()
    root = Fraction(isqrt(under.numerator), isqrt(under.denominator))
    if root * root != under:
        return set()
    return {(-linear + root) / (2 * square), (-linear - root) / (2 * square)}


def _judge_values(q: Printed, wanted: str) -> list[str]:
    """Every half from -60 to 60 is put in for k and the solutions are counted. An option is right
    when it takes in exactly the values at which the count is the one asked for."""
    _expect_constant(q)
    lines = tuple(formulas(q.stem[:2]))
    fits = {
        "at least one solution": ("one", "many"),
        "no solution": ("none",),
        "infinitely many solutions": ("many",),
    }[wanted]
    grid = [Fraction(n, 2) for n in range(-120, 121)]
    found = {k for k in grid if _count_solutions(lines, k) in fits}

    def described(content) -> set[Fraction]:
        words = plain_text(content)
        if words == r"Every value of \(k\)":
            return set(grid)
        if words == r"No value of \(k\)":
            return set()
        if only := re.fullmatch(r"Only \\\(k = (-?\d+)\\\)", words):
            return {Fraction(only[1])}
        rest = re.fullmatch(r"Every value of \\\(k\\\) except \\\((-?\d+)\\\)", words)
        return set(grid) - {Fraction(rest[1])}

    return [ident for ident, content in q.options if described(content) == found]


def _expect_constant(q: Printed) -> None:
    if q.stem[2]["text"] != r"In this system, \(k\) is a constant." or len(q.stem) != 4:
        raise ValueError("an unknown question")


def _judge_partners(q: Printed, status: str) -> list[str]:
    (given,) = formulas(q.stem[:1])
    return [
        ident
        for ident, content in q.options
        if _count_solutions((given, formulas(content)[0]), Fraction(0)) == status
    ]


RELATION = re.compile(
    r"A second equation is \\\(ax \+ by = (-?\d+|d)\\\), where [^.]+ are constants and "
    r"\\\(b\\\) is (\d+) (more|less) than \\\(a\\\)\. The two equations form a system with "
    r"(no solution|infinitely many solutions)\."
)


def _solve_related(q: Printed) -> Fraction:
    """Every whole a in reach is tried, with b beside it as the sentence says."""
    right, gap, word, ending = RELATION.fullmatch(q.stem[1]["text"]).groups()
    gap = int(gap) if word == "more" else -int(gap)
    none = ending == "no solution"
    wanted = "a" if none else "d"
    line = rf"What is the value of \({wanted}\)?"
    if (right != "d") != none or plain_text(q.stem[-1:]) != line:
        raise ValueError("another question than the one this solver answers")
    (first,) = formulas(q.stem[:1])
    one = _coefficients(first)
    (a,) = [a for a in range(-200, 201) if one[0] * (a + gap) == a * one[1]]
    if not none:
        return a * one[2] / one[0]
    if one[0] * int(right) == a * one[2]:
        raise ValueError("that right side gives one line")
    return Fraction(a)


SPECIAL_LINES = (
    *(ALL_VALUES.format(wanted) for wanted in STATUSES.values()),
    r"For which value of \(k\) does the system have infinitely many solutions?",
    r"For which value of \(k\) does the system have no solution?",
    r"How many solutions does this system have?",
    r"If the system has infinitely many solutions, what is the value of \(k\)?",
    r"If the system has no solution, what is the value of \(k\)?",
    r"What is the value of \(a\)?",
    r"What is the value of \(d\)?",
    r"Which equation, together with the one above, makes a system with infinitely many solutions?",
    r"Which equation, together with the one above, makes a system with no solution?",
)


def solve_special(q: Printed):
    common.whole_question(q, SPECIAL_LINES)
    question = plain_text(q.stem[-1:])
    for wanted in STATUSES.values():
        if question == ALL_VALUES.format(wanted):
            return _judge_values(q, wanted)
    for status, line in PARTNER.items():
        if question == line:
            return _judge_partners(q, status)
    if question in (r"What is the value of \(a\)?", r"What is the value of \(d\)?"):
        return _solve_related(q)
    lines = tuple(formulas(q.stem[:2]))
    if question == "How many solutions does this system have?":
        words = common.COUNTS[_count_solutions(lines, Fraction(0))]
        return [ident for ident, content in q.options if plain_text(content) == words]
    wanted = {"no solution": "none", "infinitely many": "many"}
    (status,) = [value for words, value in wanted.items() if words in question]
    if q.options:
        return [
            ident
            for ident, content in q.options
            if _count_solutions(lines, mathread.read_expr(formulas(content)[0]).exact()) == status
        ]

    def minor(i: int, j: int):
        def of(k: Fraction) -> Fraction:
            one, two = (_coefficients(tex, k=k) for tex in lines)
            return one[i] * two[j] - two[i] * one[j]

        return of

    candidates = set().union(*(_roots(minor(i, j)) for i, j in ((0, 1), (0, 2), (1, 2))))
    (k,) = [k for k in candidates if _count_solutions(lines, k) == status]
    return k


# -- machine checks of hand-written questions --------------------------------------


def _one_line(q) -> Fraction:
    """s05: the one pair a, b that makes two printed lines one, tried out and not derived."""
    asked = re.fullmatch(
        r"In this system, \\\(a\\\) and \\\(b\\\) are constants\. If the system has infinitely "
        r"many solutions, what is the value of \\\(a \+ b\\\)\?",
        plain_text(q.stem[-1:]),
    )
    if not asked:
        raise ValueError("another question than the one this check answers")
    lines = [(mathread.read_equation(tex), tex) for tex in formulas(q.stem[:2])]

    def many(a: int, b: int) -> bool:
        one, two = (_of(*line, a=Fraction(a), b=Fraction(b)) for line in lines)
        return all(one[i] * two[j] == two[i] * one[j] for i, j in ((0, 1), (0, 2), (1, 2)))

    ((a, b),) = [(a, b) for a in range(-60, 61) for b in range(-60, 61) if many(a, b)]
    return Fraction(a + b)


def _table_line(q) -> Fraction:
    """s06: b tried out until 4x + by gives one number c at every point of the table."""
    if "infinitely many solutions" not in plain_text(q.stem) or not plain_text(
        q.stem[-1:]
    ).endswith(r"What is the value of \(c\)?"):
        raise ValueError("another question than the one this check answers")
    (rows,) = [block["rows"] for block in q.stem if block["type"] == "table"]
    points = [tuple(int(cell.strip("\\()")) for cell in row) for row in rows]
    left, right = mathread.read_equation(formulas(q.stem[2:3])[0])
    found = []
    for b in range(-60, 61):
        values = {
            common.value(left, x=x, y=y, b=b) - common.value(right, x=x, y=y, b=b, c=0)
            for x, y in points
        }
        if len(values) == 1:
            found += values
    (c,) = found
    return c


def _rental(q) -> Fraction:
    """s03: every whole fee and hourly charge is tried against both rentals."""
    hours_one, one, hours_two, two = map(
        int,
        re.fullmatch(
            r"A shop rents a canoe for a fixed fee plus the same charge for each hour\. A rental "
            r"of (\d+) hours costs \$(\d+) and a rental of (\d+) hours costs \$(\d+)\.",
            q.stem[0]["text"],
        ).groups(),
    )
    if plain_text(q.stem[-1:]) != "What is the fixed fee, in dollars?":
        raise ValueError("another question than the one this check answers")
    ((fee, _),) = [
        (fee, hourly)
        for fee in range(one + 1)
        for hourly in range(1, one + 1)
        if fee + hours_one * hourly == one and fee + hours_two * hourly == two
    ]
    return Fraction(fee)


def _constants_from_solution(q) -> Fraction:
    """s08: whole constants are tried until both printed lines hold at the printed solution."""
    printed = r"the solution \\\(\(x, y\)\\\) is \\\(\((-?\d+), (-?\d+)\)\\\)\."
    found = re.search(printed, q.stem[-2]["text"])
    if not found or q.stem[-1]["text"] != r"What is the value of \(a\)?":
        raise ValueError("another question than the one this check answers")
    x, y = map(int, found.groups())
    lines = [(mathread.read_equation(tex), tex) for tex in formulas(q.stem[:2])]

    def holds(a: int, b: int) -> bool:
        for line in lines:
            on_x, on_y, right = _of(*line, a=Fraction(a), b=Fraction(b))
            if on_x * x + on_y * y != right:
                return False
        return True

    ((a, _),) = [(a, b) for a in range(-30, 31) for b in range(-30, 31) if holds(a, b)]
    return Fraction(a)


def _completes(q) -> str:
    """s02: the one option that makes one line with the printed equation."""
    if plain_text(q.stem[-1:]) != PARTNER["many"]:
        raise ValueError("another question than the one this check answers")
    (given,) = formulas(q.stem[:1])
    (found,) = [
        ident
        for ident, content in q.options.items()
        if _count_solutions((given, formulas(content)[0]), Fraction(0)) == "many"
    ]
    return found


def _passes(q) -> str:
    """s04: each statement compared with the two totals at every number of visits."""
    costs = {
        name: (int(start), int(each))
        for name, start, each in re.findall(
            r"Pass ([AB]) costs \$(\d+) plus \$(\d+) for each visit", q.stem[0]["text"]
        )
    }
    if set(costs) != {"A", "B"} or plain_text(q.stem[-1:]) != "Which statement is true?":
        raise ValueError("another question than the one this check answers")

    def true(content) -> bool:
        one, two, bound = re.fullmatch(
            r"Pass ([AB]) costs less than Pass ([AB]) for fewer than (\d+) visits\.",
            plain_text(content),
        ).groups()

        def total(name: str, n: int) -> int:
            start, each = costs[name]
            return start + each * n

        return all((total(one, n) < total(two, n)) == (n < int(bound)) for n in range(200))

    (found,) = [ident for ident, content in q.options.items() if true(content)]
    return found


def _crossing(q) -> str:
    """s07: the point that lies on both lines the figure's description names."""
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    if plain_text(q.stem[-1:]) != r"What is the solution \((x, y)\) to the system?":
        raise ValueError("another question than the one this check answers")
    lines = []
    for named in re.findall(r"(?:rises|falls) through ([^.]+)\.", figure["long_description"]):
        points = [
            (int(x), int(y))
            for x, y in re.findall(r"\((-?\d+), (-?\d+)\)", named.replace("−", "-"))
        ]
        (x0, y0), (x1, y1) = points[:2]
        if any((y - y0) * (x1 - x0) != (y1 - y0) * (x - x0) for x, y in points):
            raise ValueError("the points named are not on one line")
        lines.append(((y0, x0), (y1 - y0, x1 - x0)))
    if len(lines) != 2:
        raise ValueError("two lines are expected")

    def on_both(tex: str) -> bool:
        x, y = map(int, re.fullmatch(r"\((-?\d+), (-?\d+)\)", tex).groups())
        return all((y - y0) * run == rise * (x - x0) for (y0, x0), (rise, run) in lines)

    (found,) = [ident for ident, content in q.options.items() if on_both(formulas(content)[0])]
    return found


def _meet(first, second) -> tuple[Fraction, Fraction]:
    """Where two lines a x + b y = c cross, by determinants."""
    (a, b, c), (d, e, f) = first, second
    det = a * e - d * b
    if not det:
        raise ValueError("the two lines do not cross at one point")
    return (c * e - f * b) / det, (a * f - d * c) / det


def _drawn(figure_words: str) -> list[tuple[Fraction, Fraction]]:
    """(slope, intercept) of each line a long description names, a sentence to a line."""
    found = []
    for sentence in figure_words.replace("−", "-").split(". "):
        points = [(int(x), int(y)) for x, y in re.findall(r"\((-?\d+), (-?\d+)\)", sentence)]
        if len(points) < 3:
            continue
        (x0, y0), (x1, y1) = points[:2]
        if x1 == x0:
            raise ValueError("an upright line")
        slope = Fraction(y1 - y0, x1 - x0)
        if any(y - y0 != slope * (x - x0) for x, y in points):
            raise ValueError("the points named are not on one line")
        found.append((slope, y0 - slope * x0))
    return found


def _lines_of(q, count: int) -> list[tuple[Fraction, Fraction]]:
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    lines = _drawn(figure["long_description"])
    if len(lines) != count:
        raise ValueError(f"{count} lines are expected")
    return lines


def _verdict(q) -> str:
    """s09: slopes and intercepts of the two drawn lines."""
    common.page(
        q,
        r"The two lines go on without end in the same directions\. How many solutions "
        r"does the system have\?",
    )
    (m, k), (n, j) = _lines_of(q, 2)
    verdict = "Exactly one" if m != n else "Zero" if k != j else "Infinitely many"
    (found,) = [i for i, content in q.options.items() if plain_text(content) == verdict]
    return found


def _two_columns(q) -> Fraction:
    """s10: each column of the table is fitted as a line, and the two lines are crossed."""
    common.page(
        q,
        r"The table gives points on the two lines of a system of linear equations\.",
        r"What is the value of \\\(y\\\) in the solution to the system\?",
    )
    rows = [[Fraction(cell) for cell in row] for row in common.cells(q)]
    lines = []
    for column in (1, 2):
        (x0, y0), (x1, y1) = [(row[0], row[column]) for row in rows[:2]]
        slope = (y1 - y0) / (x1 - x0)
        if any(row[column] != y0 + slope * (row[0] - x0) for row in rows):
            raise ValueError("a column is not a line")
        lines.append((-slope, Fraction(1), y0 - slope * x0))
    return _meet(*lines)[1]


def _holds_point(q) -> str:
    """s11: the option whose two equations cross at the printed point."""
    (match,) = common.page(
        q,
        r"Which system of equations has \\\(\(x, y\) = \((-?\d+), (-?\d+)\)\\\) as its "
        r"solution\?",
    )
    point = (Fraction(match[1]), Fraction(match[2]))
    (found,) = [
        ident
        for ident, content in q.options.items()
        if _meet(*(_coefficients(tex) for tex in formulas(content))) == point
    ]
    return found


def _songs(q) -> str:
    """s12: the two counts by trial, then the option that gives that pair and no other."""
    (first, _) = common.page(
        q,
        r"Lena has (\d+) more songs on a playlist than Marco has on his, and the two playlists "
        r"have \d+ songs in all\.",
        r"Which system gives Lena's number of songs, \\\(L\\\), and Marco's, \\\(M\\\)\?",
    )
    total = int(re.search(r"have (\d+) songs", first[0])[1])
    (counts,) = [
        (lena, total - lena) for lena in range(total + 1) if lena - (total - lena) == int(first[1])
    ]

    def gives(tex: str) -> tuple[Fraction, Fraction, Fraction]:
        left, right = mathread.read_equation(tex)

        def gap(lena: int, marco: int) -> Fraction:
            return common.value(left, L=lena, M=marco) - common.value(right, L=lena, M=marco)

        base = gap(0, 0)
        return gap(1, 0) - base, gap(0, 1) - base, -base

    def crosses_there(content) -> bool:
        (a, b, c), (d, e, f) = (gives(tex) for tex in formulas(content))
        return a * e != d * b and _meet((a, b, c), (d, e, f)) == counts

    (found,) = [ident for ident, content in q.options.items() if crosses_there(content)]
    return found


def _greater(q) -> Fraction:
    """s13: every pair of whole numbers with the sum."""
    (match,) = common.page(
        q,
        r"The sum of two numbers is (\d+), and their difference is (\d+)\. What is the greater "
        r"number\?",
    )
    total, apart = int(match[1]), int(match[2])
    return common.only({Fraction(a) for a in range(-200, 201) if a - (total - a) == apart})


def _loads(q) -> Fraction:
    """s14: every weight of a box in half pounds, against the two bars."""
    (made, _) = common.page(
        q,
        r"Load A is (\d+) small boxes and 1 large box\. Load B is 1 small box and 1 large box\. "
        r"Every small box weighs the same, and so does every large box\.",
        r"How many pounds does a small box weigh\?",
    )
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    heavy, light = map(int, re.search(r"A: (\d+); B: (\d+)\.", figure["long_description"]).groups())
    halves = [Fraction(k, 2) for k in range(2 * light + 1)]
    return common.only({s for s in halves if int(made[1]) * s + (light - s) == heavy})


def _put_in(q) -> str:
    """s15: the option that is the second equation with the first put for y, term for term."""
    common.page(q, r"Which equation results from putting the first equation into the second\?")
    first, second = formulas(q.stem[:2])
    _, rule = mathread.read_equation(first)
    left, right = mathread.read_equation(second)

    def wanted(x: int) -> Fraction:
        y = common.value(rule, x=x)
        return common.value(left, x=x, y=y) - common.value(right, x=x, y=y)

    def made(tex: str) -> bool:
        if "y" in tex:
            return False
        one, two = mathread.read_equation(tex)
        return all(common.value(one, x=x) - common.value(two, x=x) == wanted(x) for x in (0, 1, 7))

    (found,) = [i for i, content in q.options.items() if made(formulas(content)[0])]
    return found


def _one_change(q) -> Fraction:
    """s16: the system is solved before and after the change."""
    (said,) = common.page(
        q,
        r"In this system, the number (\d+) is changed to (\d+), and nothing else is changed\. "
        r"By how much does the value of \\\(y\\\) in the solution decrease\?",
    )
    first, second = (
        _coefficients(block["tex"]) for block in q.stem if block["type"] == "math-display"
    )
    if first[2] != int(said[1]):
        raise ValueError("the number changed is not in the first equation")
    before = _meet(first, second)[1]
    return before - _meet((first[0], first[1], Fraction(int(said[2]))), second)[1]


def _drawn_and_written(q) -> Fraction:
    """s17: the drawn line crossed with the printed one."""
    (match,) = common.page(
        q,
        r"The graph shows one equation of a system\. The other equation is \\\((.+?)\\\)\. What "
        r"is the value of \\\(y\\\) in the solution\?",
    )
    ((slope, start),) = _lines_of(q, 1)
    return _meet((-slope, Fraction(1), start), _coefficients(match[1]))[1]


def _first_slip(q) -> str:
    """s18: the first written step that is false at the solution of the system."""
    texts = [block["text"] for block in q.stem]
    opening = re.fullmatch(
        r"A student solves the system \\\((.+?)\\\) and \\\((.+?)\\\) and writes these steps\.",
        texts[0],
    )
    if not opening or texts[-1] != "In which step does the first mistake appear?":
        raise ValueError("another question than the one this check answers")
    x, y = _meet(_coefficients(opening[1]), _coefficients(opening[2]))
    for number, text in enumerate(texts[1:-1], 1):
        if not text.startswith(f"Step {number}: "):
            raise ValueError("the steps are not in order")
        for tex in re.findall(r"\\\((.+?)\\\)", text):
            left, right = mathread.read_equation(tex)
            if common.value(left, x=x, y=y) != common.value(right, x=x, y=y):
                (found,) = [i for i, c in q.options.items() if plain_text(c) == f"Step {number}"]
                return found
    raise ValueError("no step is false")


def _which_drawn(q) -> str:
    """s19: the option whose two lines are the two drawn ones."""
    common.page(q, r"Which system of equations is graphed\?")
    drawn = sorted(_lines_of(q, 2))

    def written(content) -> list[tuple[Fraction, Fraction]]:
        equations = re.fullmatch(r"\\\((.+?)\\\) and \\\((.+?)\\\)", content[0]["text"]).groups()
        return sorted((-a / b, c / b) for a, b, c in map(_coefficients, equations))

    (found,) = [ident for ident, content in q.options.items() if written(content) == drawn]
    return found


def _rods(q) -> Fraction:
    """s20: the rods of each row are counted from the description, then every length tried."""
    (match,) = common.page(
        q,
        r"Row AB is (\d+) centimeters long and row CD is (\d+) centimeters long\. What is the "
        r"value of \\\(a\\\)\?",
    )
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    top, bottom = figure["long_description"].split("Row CD")
    rows = [
        (len(re.findall(r"rod of length a\b", part)), len(re.findall(r"rod of length b\b", part)))
        for part in (top, bottom)
    ]
    lengths = [Fraction(k, 2) for k in range(1, 80)]
    return common.only(
        {
            a
            for a in lengths
            for b in lengths
            if all(n * a + m * b == int(match[i]) for i, (n, m) in enumerate(rows, 1))
        }
    )


def _fractions(q) -> Fraction:
    """s21: determinants of the two printed equations."""
    common.page(q, r"What is the value of \\\(y\\\) in the solution to this system\?")
    return _meet(*(_coefficients(tex) for tex in formulas(q.stem[:2])))[1]


def _pens(q) -> Fraction:
    """s22: every whole price of a pen."""
    (made, _) = common.page(
        q,
        r"A notebook costs \$(\d+) more than a pen\. Ivan paid \$(\d+) for (\d+) pens and "
        r"(\d+) notebooks\.",
        r"What is the price, in dollars, of a notebook\?",
    )
    more, paid, pens, books = (int(made[i]) for i in range(1, 5))
    return common.only(
        {Fraction(p + more) for p in range(paid) if pens * p + books * (p + more) == paid}
    )


def _exact_crossing(q) -> Fraction:
    """s23: the two drawn lines crossed by determinants."""
    common.page(
        q,
        r"What is the value of \\\(x\\\) in the solution to the system\? Give it "
        r"exactly\.",
    )
    return _meet(*((-m, Fraction(1), k) for m, k in _lines_of(q, 2)))[0]


def _both_positive(q) -> str:
    """s24: the system is solved at each quarter of k, and each option is tried there."""
    common.page(
        q,
        r"In this system, \\\(k\\\) is a constant\. In its solution both \\\(x\\\) and \\\(y\\\) "
        r"are positive\. Which describes all possible values of \\\(k\\\)\?",
    )
    values = [Fraction(n, 4) for n in range(-80, 81)]
    positive = [
        all(v > 0 for v in _meet(*(_coefficients(tex, k=k) for tex in formulas(q.stem[:2]))))
        for k in values
    ]

    (found,) = [
        ident
        for ident, content in q.options.items()
        if [common.holds(formulas(content)[0], k=k) for k in values] == positive
    ]
    return found


def _wind(q) -> Fraction:
    """s25: every whole speed of the airplane and of the wind."""
    (trip, _) = common.page(
        q,
        r"An airplane flies (\d+) miles with the wind behind it in (\d+) hours\. It flies the "
        r"same \1 miles back against the wind in (\d+) hours\.",
        r"The wind adds its speed to the airplane's own speed on the way there and takes it "
        r"away on the way back\. Both speeds are constant\. What is the speed of the wind, in "
        r"miles per hour\?",
    )
    miles, there, back = (int(trip[i]) for i in (1, 2, 3))
    return common.only(
        {
            Fraction(wind)
            for plane in range(1, 601)
            for wind in range(plane)
            if (plane + wind) * there == miles == (plane - wind) * back
        }
    )


def _contest(q) -> Fraction:
    """s26: every number of right answers among the ones that were answered."""
    (rules, scored) = common.page(
        q,
        r"A contest has (\d+) questions\. A right answer earns (\d+) points, a wrong answer "
        r"loses (\d+) point and a blank earns nothing\.",
        r"Jo left (\d+) questions blank and scored (\d+) points\. How many questions did Jo "
        r"answer right\?",
    )
    answered = int(rules[1]) - int(scored[1])
    return common.only(
        {
            Fraction(right)
            for right in range(answered + 1)
            if int(rules[2]) * right - int(rules[3]) * (answered - right) == int(scored[2])
        }
    )


def _always(q) -> str:
    """s27: the system is solved at several k, and each statement is tried at every one."""
    common.page(
        q,
        r"In this system, \\\(k\\\) is a constant\. Which statement about the solution "
        r"\\\(\(x, y\)\\\) is true for every value of \\\(k\\\)\?",
    )
    solved = [
        (k, *_meet(*(_coefficients(tex, k=Fraction(k)) for tex in formulas(q.stem[:2]))))
        for k in range(-5, 6)
    ]

    def always(tex: str) -> bool:
        left, right = mathread.read_equation(tex)
        return all(
            common.value(left, x=x, y=y, k=k) == common.value(right, x=x, y=y, k=k)
            for k, x, y in solved
        )

    (found,) = [i for i, content in q.options.items() if always(formulas(content)[0])]
    return found


def _roof(q) -> Fraction:
    """s28: the three corners of the triangle, and the area from their coordinates."""
    common.page(
        q,
        r"The two lines and the x-axis make a triangle\. The area of a triangle is half its base "
        r"times its height\. What is the area of this triangle\?",
    )
    lines = [(-m, Fraction(1), k) for m, k in _lines_of(q, 2)]
    ground = (Fraction(0), Fraction(1), Fraction(0))
    (ax, ay), (bx, by), (cx, cy) = (
        _meet(lines[0], ground),
        _meet(lines[1], ground),
        _meet(*lines),
    )
    return abs(ax * (by - cy) + bx * (cy - ay) + cx * (ay - by)) / 2


def _nuts(q) -> Fraction:
    """s29: every weight of cashews in quarter pounds against the worth of the mix."""
    (made, _) = common.page(
        q,
        r"A shop mixes cashews and raisins at these prices to make (\d+) pounds of a mix\. The "
        r"whole mix is worth as much as the cashews and raisins in it, and that comes to "
        r"\$(\d+) for each pound of mix\.",
        r"How many pounds of cashews are in the mix\?",
    )
    (table,) = [block for block in q.stem if block["type"] == "table"]
    prices = {kind: int(price.lstrip("$")) for kind, price in table["rows"]}
    pounds, worth = int(made[1]), int(made[2])
    return common.only(
        {
            c
            for c in (Fraction(n, 4) for n in range(4 * pounds + 1))
            if prices["Cashews"] * c + prices["Raisins"] * (pounds - c) == worth * pounds
        }
    )


def _lowered(q) -> Fraction:
    """s30: how far down line m goes before it crosses line n on the x-axis."""
    common.page(
        q,
        r"Line \\\(m\\\) is moved straight down until it crosses line \\\(n\\\) on the x-axis\. "
        r"How many units down is it moved\?",
    )
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    words = figure["long_description"]
    if not 0 < words.find("line m passes") < words.find("line n passes"):
        raise ValueError("the lines are not named in this order")
    (m, k), (n, j) = _lines_of(q, 2)
    ground = -j / n
    return common.only({d for d in (Fraction(i, 4) for i in range(65)) if m * ground + k - d == 0})


CHECKS = {
    "s02": _completes,
    "s03": _rental,
    "s04": _passes,
    "s07": _crossing,
    "s05": _one_line,
    "s06": _table_line,
    "s08": _constants_from_solution,
    "s09": _verdict,
    "s10": _two_columns,
    "s11": _holds_point,
    "s12": _songs,
    "s13": _greater,
    "s14": _loads,
    "s15": _put_in,
    "s16": _one_change,
    "s17": _drawn_and_written,
    "s18": _first_slip,
    "s19": _which_drawn,
    "s20": _rods,
    "s21": _fractions,
    "s22": _pens,
    "s23": _exact_crossing,
    "s24": _both_positive,
    "s25": _wind,
    "s26": _contest,
    "s27": _always,
    "s28": _roof,
    "s29": _nuts,
    "s30": _lowered,
}


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw_solve,
        solve_solve,
        est_seconds={"easy": 50, "medium": 75, "hard": 100},
        author=AUTHOR,
    ),
    Template(
        "t2",
        T2_VERSION,
        ("easy", "medium", "hard"),
        draw_special,
        solve_special,
        est_seconds={"easy": 50, "medium": 75, "hard": 100},
        author=AUTHOR,
    ),
]
