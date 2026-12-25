r"""Systems of two linear equations in two variables.

``t1`` solves and models: substitution or choosing the model (easy), elimination after one
multiplication or a sale to set up and solve (medium), and a constant found from a fact about the
solution (hard). ``t2`` asks for the constant that leaves no solution or infinitely many, once in a
single coefficient (medium) and once where the constant stands in both equations (hard).

``draw`` starts from the solution or from the proportion and works out the constants. The solvers go
the other way: determinants for a printed system, a walk over every whole split for a sale, and the
rank of the two equations at each value of the constant for the special cases.
"""

from __future__ import annotations

import re
from fractions import Fraction
from math import gcd, isqrt
from random import Random

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import (
    Choices,
    Draft,
    Numeric,
    Option,
    Printed,
    Reject,
    Template,
    formulas,
    math,
    paragraph,
    plain_text,
)

SKILL = "sat-m-a-04"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

# (who sold, what was counted, the first kind, the second kind)
SALES = (
    ("A drama club", "tickets", "adult tickets", "student tickets"),
    ("A bakery stall", "items", "pies", "muffins"),
    ("A school shop", "items", "binders", "notebooks"),
    ("A plant sale", "pots", "fern pots", "herb pots"),
    ("A car wash", "washes", "van washes", "car washes"),
)
# (where, the dearer kind, the cheaper); each takes a plural in -s
PURCHASES = (
    ("a bakery stall", "pie", "muffin"),
    ("a school shop", "binder", "notebook"),
    ("a plant sale", "fern", "herb pot"),
    ("a fruit stand", "melon", "mango"),
    ("a cinema", "adult ticket", "child ticket"),
)


def _nonzero(rng: Random, low: int, high: int) -> int:
    return rng.choice([n for n in range(low, high + 1) if n])


def _line(a, b, c, x: str = "x", y: str = "y") -> str:
    return f"{mathwrite.signed_sum([(a, x), (b, y)])} = {mathwrite.number(c)}"


def _system(first: str, second: str) -> list:
    return [math(first, display=True), math(second, display=True)]


def _paren(value) -> str:
    """A number that stands after a sign or a factor."""
    text = mathwrite.number(value)
    return f"({text})" if value < 0 else text


def _typed(key, mistakes) -> Numeric:
    return Numeric(key, distract.near(key, mistakes, minimum=2), entry="sat")


# -- t1, easy: substitute, or choose the model ------------------------------------


def _substitute(rng: Random) -> Draft:
    x = rng.randint(2, 12)
    a, b = rng.randint(1, 5), rng.randint(2, 5)
    if rng.random() < 0.5:
        p = _nonzero(rng, -6, 9)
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
        answer=_typed(x, slips),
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

    def pair(rows, totals):
        return _system(
            *(_line(*(row[::-1] if swap else row), total) for row, total in zip(rows, totals))
        )

    by_purchase, by_kind = ((a, b), (c, d)), ((a, c), (b, d))
    options = (
        Option(
            pair(by_purchase, (first, second)),
            "Each equation is one purchase, with its own counts and its own total.",
            True,
        ),
        Option(
            pair(by_purchase, (second, first)),
            "Each total stands with the counts of the other purchase.",
            trap="crossed-numbers",
        ),
        Option(
            pair(by_kind, (first, second)),
            "Each equation gathers the counts of one kind, but a total pays for one purchase.",
            trap="crossed-numbers",
        ),
        Option(
            pair(by_kind, (second, first)),
            "The counts are grouped by kind instead of by purchase, and the totals are "
            "exchanged too.",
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


def _numbers(rng: Random, shows: str):
    """Coefficients that need one multiplication and on which the chosen mistake gives a whole
    number, so that it can stand among the options."""
    for _ in range(500):
        u, w = _nonzero(rng, -9, 9), _nonzero(rng, -9, 9)
        alpha, beta, s = rng.randint(2, 6), _nonzero(rng, -5, 5), rng.choice((2, 3, -2, -3))
        gamma = _nonzero(rng, -9, 9)
        if abs(u) == abs(w) or abs(gamma) in (1, alpha) or gcd(gamma, s * beta) != 1:
            continue
        if gamma in (s * alpha, -s * alpha):
            continue
        c, f = alpha * u + beta * w, gamma * u + s * beta * w
        added = Fraction(f + s * c, gamma + s * alpha)
        oneside = Fraction(f - c, gamma - s * alpha)
        value = {"added": added, "oneside": oneside, "sign": Fraction(-u)}[shows]
        usable = value.denominator == 1 and 0 < abs(value) <= 20 and abs(value) != abs(u)
        if usable or shows == "sign":
            return u, w, alpha, beta, gamma, s, c, f, added, oneside
    raise Reject("no coefficients show this mistake")


def _eliminate(rng: Random) -> Draft:
    asked = rng.choice(("x", "y", "x + y"))
    target = rng.choice(("x", "y")) if asked == "x + y" else asked
    shows = rng.choice(("added", "oneside", "sign"))
    u, w, alpha, beta, gamma, s, c, f, added, oneside = _numbers(rng, shows)
    x, y = (u, w) if target == "x" else (w, u)

    def line(on_u: int, on_w: int, right: int) -> str:
        on_x, on_y = (on_u, on_w) if target == "x" else (on_w, on_u)
        return _line(on_x, on_y, right)

    lines = [line(alpha, beta, c), line(gamma, s * beta, f)]
    if rng.random() < 0.5:
        lines.reverse()

    if asked == "x + y":
        key = x + y
        slips = [
            (x, "This is x alone. The question asks for the sum.", "other-quantity"),
            (y, "This is y alone. The question asks for the sum.", "other-quantity"),
            (x - y, "The sign of y is wrong, which gives x minus y.", "lost-sign"),
            (-key, "The signs were lost while the equations were combined.", "lost-sign"),
        ]
        rng.shuffle(slips)
    else:
        other = "y" if target == "x" else "x"
        mistakes = {
            "added": (
                added,
                "The equations were added where one had to be subtracted from the other.",
                "lost-sign",
            ),
            "oneside": (
                oneside,
                "The left side was multiplied but the number on the right was not.",
                "lost-sign",
            ),
            "sign": (-u, "A sign was lost at the last step.", "lost-sign"),
        }
        slips = [(w, f"This is {other}. The question asks for {target}.", "other-quantity")]
        slips.append(mistakes.pop(shows))
        rest = [row for row in mistakes.values() if row[0].denominator == 1 and abs(row[0]) <= 20]
        rest.append((-w, f"This solves for {other}, with its sign lost.", "other-quantity"))
        rng.shuffle(rest)
        slips += rest
        key = u
    scaled = line(s * alpha, s * beta, s * c)
    difference = f"{mathwrite.term(gamma - s * alpha, target)} = {mathwrite.number(f - s * c)}"
    return Draft(
        stem=[
            *_system(*lines),
            paragraph(rf"What is the value of \({asked}\) in the solution to this system?"),
        ],
        answer=distract.choices(
            key, slips, why="It comes from the values that fit both equations.", order="fixed"
        ),
        explanation=[
            paragraph(rf"Multiply the equation \({line(alpha, beta, c)}\) by \({s}\):"),
            math(scaled, display=True),
            paragraph(rf"Subtract it from \({line(gamma, s * beta, f)}\):"),
            math(difference, display=True),
            paragraph(
                rf"So \({target} = {u}\). Putting that into either equation gives "
                rf"\({'y' if target == 'x' else 'x'} = {w}\)."
            ),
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
        answer=_typed(key, slips),
        explanation=[
            paragraph(
                rf"Let n be the number sold at ${price}. The other \({count} - n\) "
                f"were sold at ${other} each."
            ),
            math(f"{price}n + {other}({count} - n) = {total}", display=True),
            math(f"{mathwrite.term(price - other, 'n')} = {total - other * count}", display=True),
            paragraph(rf"So \(n = {key}\)."),
        ],
        identity=f"sale {p} {q} {counts} {dear}",
    )


# -- t1, hard: a constant from a fact about the solution --------------------------


def _from_condition(rng: Random) -> Draft:
    x = _nonzero(rng, -8, 8)
    if rng.random() < 0.5:
        m = rng.choice((2, 3, -2, -3))
        y = m * x
        condition = f"y = {mathwrite.term(m, 'x')}"
    else:
        p = _nonzero(rng, -7, 7)
        y = x + p
        condition = f"y = {mathwrite.linear(1, p)}"
        m = None
    a, b = rng.randint(2, 6), _nonzero(rng, -5, 5)
    k, e = _nonzero(rng, -9, 9), _nonzero(rng, -6, 6)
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
        answer=_typed(k, slips),
        explanation=[
            paragraph(
                rf"Use \({condition}\) in the equation without k. It gives \(x = {x}\), "
                rf"and then \(y = {y}\)."
            ),
            paragraph("Both values must also fit the other equation:"),
            math(f"{mathwrite.term(x, 'k')} = {f} - {_paren(e * y)}", display=True),
            paragraph(rf"So \(k = {k}\)."),
        ],
    )


def draw_solve(rng: Random, level: str) -> Draft:
    if level == "easy":
        return (_substitute if rng.random() < 0.5 else _model)(rng)
    if level == "medium":
        return (_eliminate if rng.random() < 0.5 else _solve_sale)(rng)
    return _from_condition(rng)


# -- t2: the constant that leaves no solution or infinitely many ------------------

QUESTIONS = {
    "none": r"If the system has no solution, what is the value of \(k\)?",
    "many": r"If the system has infinitely many solutions, what is the value of \(k\)?",
}


def _one_place(rng: Random) -> Draft:
    asked = rng.choice(("none", "many"))
    a, b = rng.randint(2, 7), _nonzero(rng, -7, 7)
    c = _nonzero(rng, -12, 12)
    s = rng.choice((2, 3, 4, 5, -2, -3))
    if abs(b) == 1 or gcd(a, b) != 1 or abs(c) in (a, abs(b)):
        raise Reject("keep the multiple in plain numbers")
    constant = asked == "many" and rng.random() < 0.5
    on_x = not constant and rng.random() < 0.5
    if asked == "none":
        right = s * c + _nonzero(rng, -9, 9)
        if not right:
            raise Reject("zero on the right")
    else:
        right = s * c
    first = _line(a, b, c)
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
        (-key, "The size is right and the sign is not.", "lost-sign"),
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
        answer=_typed(key, slips),
        explanation=[
            paragraph(f"{matched} The multiple is {s}."),
            math(f"k = {s} \\cdot {_paren(unscaled)} = {key}", display=True),
        ],
    )


# Coefficient pairs whose product is a square, with its root.
PAIRS = tuple(
    (b, d, isqrt(b * d))
    for b in range(2, 26)
    for d in range(2, 26)
    if b != d and isqrt(b * d) ** 2 == b * d
)


def _two_places(rng: Random) -> Draft:
    b, d, m = rng.choice(PAIRS)
    sign = rng.choice((1, -1))  # k = sign * m makes one line; the other root, parallel lines
    t = rng.choice((1, 2, 3, 4, -1, -2, -3))
    shared = gcd(m, d)
    c, e = sign * (m // shared) * t, (d // shared) * t
    if abs(c) > 30 or abs(e) > 30:
        raise Reject("large constants")
    key, same = -sign * m, sign * m
    # One of b and d is smaller than m and one larger, so the key is as often outside as inside.
    other = min(b, d) if rng.random() < 0.5 else rng.choice((max(b, d), b * d))
    first = f"kx + {mathwrite.term(b, 'y')} = {c}"
    second = f"{mathwrite.term(d, 'x')} + ky = {e}"
    note = (
        "This is a product or a coefficient read off the equations. "
        "It does not make the x and y coefficients proportional."
    )
    options = [
        (key, Option(math(str(key)), "The lines are parallel and distinct.", True)),
        (
            same,
            Option(
                math(str(same)),
                "Here the coefficients match, but the constants match too: the equations are "
                "one line, with infinitely many solutions.",
                trap="slope-only",
            ),
        ),
        (other, Option(math(str(other)), note)),
        (-other, Option(math(str(-other)), note)),
    ]
    options.sort(key=lambda row: row[0])
    return Draft(
        stem=[
            *_system(first, second),
            paragraph(r"In this system, \(k\) is a constant."),
            paragraph(r"For which value of \(k\) does the system have no solution?"),
        ],
        answer=Choices(tuple(option for _, option in options), "fixed"),
        explanation=[
            paragraph(
                "With no solution or infinitely many, the x and y coefficients are in proportion:"
            ),
            math(rf"\frac{{k}}{{{d}}} = \frac{{{b}}}{{k}}", display=True),
            math(f"k^{{2}} = {b * d}", display=True),
            paragraph(
                rf"So \(k\) is \({m}\) or \({-m}\). At \(k = {same}\) the second equation is a "
                rf"multiple of the first, constant included. At \(k = {key}\) the constants do "
                "not follow, so the system has no solution."
            ),
        ],
    )


def draw_special(rng: Random, level: str) -> Draft:
    return (_one_place if level == "medium" else _two_places)(rng)


# -- solvers ----------------------------------------------------------------------


def _value(side, **at) -> Fraction:
    return side.exact(**{name: at[name] for name in side.variables})


def _coefficients(tex: str, **more) -> tuple[Fraction, Fraction, Fraction]:
    """(a, b, c) of a printed line, read as a x + b y = c."""
    left, right = mathread.read_equation(tex)

    def gap(x: int, y: int) -> Fraction:
        return _value(left, x=x, y=y, **more) - _value(right, x=x, y=y, **more)

    base = gap(0, 0)
    return gap(1, 0) - base, gap(0, 1) - base, -base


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
    wanted = sorted(
        (*(Fraction(counts[name]) for name in names), Fraction(total))
        for counts, total in purchases
    )
    return [
        ident
        for ident, content in q.options
        if sorted(_coefficients(tex) for tex in formulas(content)) == wanted
    ]


def _solve_from_condition(q: Printed) -> Fraction:
    one, two = formulas(q.stem[:2])
    condition = formulas(q.stem[2:3])[-1]
    x, y = _intersection(_coefficients(one), _coefficients(condition))
    left, right = mathread.read_equation(two)

    def gap(k: int) -> Fraction:
        return _value(left, x=x, y=y, k=k) - _value(right, x=x, y=y, k=k)

    return -gap(0) / (gap(1) - gap(0))


def solve_solve(q: Printed):
    question = plain_text(q.stem[-1:])
    if question == "Which system of equations models the two purchases?":
        return _judge_models(q)
    if question == r"What is the value of \(k\)?":
        return _solve_from_condition(q)
    if question.startswith("How many were sold at $"):
        count, _, _, p, other, total = _sale_facts(q)
        at_p, at_other = _split(count, p, other, total)
        asked = int(re.fullmatch(r"How many were sold at \$(\d+) each\?", question)[1])
        return Fraction({p: at_p, other: at_other}[asked])
    asked = re.fullmatch(
        r"What is the value of \\\((x \+ y|x|y)\\\) in the solution to this system\?", question
    )[1]
    x, y = _intersection(*(_coefficients(tex) for tex in formulas(q.stem[:2])))
    return {"x": x, "y": y, "x + y": x + y}[asked]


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


def solve_special(q: Printed):
    lines = tuple(formulas(q.stem[:2]))
    question = plain_text(q.stem[-1:])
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
    """s05: the values of a and b that make two printed lines one, each from a determinant."""
    lines = formulas(q.stem[:2])

    def minor(i: int, j: int, a: int, b: int) -> Fraction:
        one, two = (_coefficients(tex, a=Fraction(a), b=Fraction(b)) for tex in lines)
        return one[i] * two[j] - two[i] * one[j]

    a = -minor(0, 1, 0, 0) / (minor(0, 1, 1, 0) - minor(0, 1, 0, 0))
    b = -minor(1, 2, 0, 0) / (minor(1, 2, 0, 1) - minor(1, 2, 0, 0))
    return a + b


CHECKS = {"s05": _one_line}


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw_solve,
        solve_solve,
        est_seconds=75,
        author=AUTHOR,
    ),
    Template(
        "t2", 1, ("medium", "hard"), draw_special, solve_special, est_seconds=75, author=AUTHOR
    ),
]
