r"""Variants for Calculus BC, ``bc-u8-average-value``.

``t1`` mixes typed numbers and choices of an expression. Easy: the average value of a polynomial;
one of four quantities of a polynomial on an interval. Medium: the end of an interval found from a
given average; an integral of a changed function found from a given average; one of four
quantities of a cosine, an exponential, a root or a reciprocal; a quantity of f'. Hard: the number
where f takes its average value; the interval whose average value is its average rate of change.

In each choice form two things vary among the options (the integral or the two end values, f or
f', divided by the length or not), so two wrong options are one slip from the question asked. Every
option but one can be the key, each as often as the others.

``draw`` starts from the answer where it can. ``solve`` reads the printed formula and interval and
integrates numerically.
"""

from __future__ import annotations

import math
import re
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import Draft, Printed, Reject, Template, formulas, plain_text
from apcy.trainer.templates.bc._shared import drawn, match, nonzero, poly, unprinted, work
from apcy.trainer.templates.bc._u5_u8 import asked, drawn_curve
from apcy.trainer.templates.bc._u5_u8_draw import four, number
from apcy.trainer.templates.bc._u5_u8_read import function, settled, sign_changes

SKILL = "bc-u8-average-value"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

INTERVAL = "divide-by-length"
CONFUSED = "other-average"

AVERAGE = r"What is the average value of \(f\) on \([{}, {}]\)?"
FUNCTION = r"Let \(f(x) = {}\)."
QUANTITY = r"Which expression gives the {} on \([{}, {}]\)?"
END = (
    r"The average value of \(f\) on \([0, b]\) is \({}\), where \(b > 0\). What is the value of "
    r"\(b\)?"
)
GIVEN = r"The average value of a continuous function \(f\) on \([{}, {}]\) is \({}\)."
INTEGRAL = r"What is the value of \(\int_{{{}}}^{{{}}} \left(f(x) {} {}\right)\,dx\)?"
WHERE = (
    r"For what value of \(c\) in \(({}, {})\) is \(f(c)\) equal to the average value of \(f\) on "
    r"\([{}, {}]\)?"
)
EQUAL = (
    r"For what value of \(b > 0\) is the average value of \(f\) on \([0, b]\) equal to the "
    r"average rate of change of \(f\) on \([0, b]\)?"
)
# The keys a choice form can ask for. The fourth option of the first set is one slip away from
# the others and is never asked for.
NAMES = ("average value of \\(f\\)", "average rate of change of \\(f\\)", "change in \\(f\\)")
PRIMED = (
    "average value of \\(f'\\)",
    "average rate of change of \\(f'\\)",
    "value of the integral of \\(f'\\)",
    "change in \\(f'\\)",
)


def _over(a: int, b: int, top: str) -> str:
    n = b - a
    return top if n == 1 else rf"\frac{{1}}{{{n}}}\left({top}\right)"


def _average_of(a: int, b: int, body: str) -> str:
    front = "" if b - a == 1 else rf"\frac{{1}}{{{b - a}}}"
    return rf"{front}\int_{{{a}}}^{{{b}}} {body}\,dx"


def _integral(a: int, b: int, body: str) -> str:
    return rf"\int_{{{a}}}^{{{b}}} {body}\,dx"


def _value(terms: dict, x) -> Fraction:
    return sum((c * Fraction(x) ** p for p, c in terms.items()), Fraction(0))


def _mean(terms: dict, a: int, b: int) -> Fraction:
    total = sum(
        (c * (Fraction(b) ** (p + 1) - Fraction(a) ** (p + 1)) / (p + 1) for p, c in terms.items()),
        Fraction(0),
    )
    return total / (b - a)


# -- easy -------------------------------------------------------------------


def _e_poly(rng: Random) -> Draft:
    a = rng.choice((0, 0, 1, -1, 2))
    b = a + rng.randint(2, 6)
    terms = {2: rng.choice((1, 3)), 1: rng.randint(-6, 8), 0: rng.randint(-5, 9)}
    mean = _mean(terms, a, b)
    ends = (_value(terms, a) + _value(terms, b)) / 2
    rate = (_value(terms, b) - _value(terms, a)) / (b - a)
    if mean == ends:
        raise Reject("the ends give it")
    slips = [
        (
            mean * (b - a),
            "This is the integral. Divide it by the length of the interval.",
            INTERVAL,
        ),
        (ends, "This averages the two end values.", CONFUSED),
        (rate, "This is the average rate of change.", CONFUSED),
        (_value(terms, Fraction(a + b, 2)), "This is the value at the middle.", CONFUSED),
    ]
    shown = poly(terms[2], terms[1], terms[0])
    return number(
        [FUNCTION.format(shown), AVERAGE.format(a, b)],
        mean,
        slips,
        work(
            "The average value is the integral divided by the length of the interval.",
            rf"{_average_of(a, b, mathwrite.group(shown))} = "
            rf"\frac{{1}}{{{b - a}}} \cdot {mathwrite.number(mean * (b - a))} = "
            rf"{mathwrite.number(mean)}",
        ),
        identity=f"poly {terms[2]} {terms[1]} {a} {b}",
    )


def _choice(shown: str, asked: str, a: int, b: int, rows: list, step: tuple, identity: str):
    """``rows`` holds the key first. ``step`` is the sentence and the line that decide."""
    values = [mathread.read_expr(row[0])() for row in rows]
    if any(abs(x - y) < mpmath.mpf("1e-9") for i, x in enumerate(values) for y in values[:i]):
        raise Reject("two quantities of one value")
    return four(
        [FUNCTION.format(shown), QUANTITY.format(asked, a, b)],
        [(rf"\({text}\)", told, trap) for text, told, trap in rows],
        work(*step),
        identity=identity,
    )


def _four_draft(a: int, b: int, shown: str, f, asked: int, identity: str) -> Draft:
    """``f`` prints f at a number. Two things vary: the integral or the two end values, and
    whether the length divides them. So each question has two options one slip away."""
    n = b - a
    if n == 1:
        raise Reject("a length of 1 makes two quantities one")
    second = f(a) if not f(a).startswith("-") else rf"\left({f(a)}\right)"
    change = f"{f(b)} - {second}"
    average = _average_of(a, b, shown)
    rate = _over(a, b, change)
    whole = _integral(a, b, shown)
    if asked == 0:
        rows = [
            (average, "The integral of f, divided by the length.", None),
            (whole, f"This is the integral. It is not yet divided by the length {n}.", INTERVAL),
            (
                rate,
                "This is the average rate of change: it uses the values of f, not its integral.",
                CONFUSED,
            ),
            (change, "This is the change in f. The average value needs the integral.", CONFUSED),
        ]
        step = (
            f"The average value is the integral of f over the interval, divided by its length {n}.",
            average,
        )
    elif asked == 1:
        rows = [
            (rate, "The change in the values of f, divided by the length.", None),
            (
                change,
                f"This is the change in f. It is not yet divided by the length {n}.",
                INTERVAL,
            ),
            (
                average,
                "This is the average value of f: it integrates f, and the question is how "
                "fast f changes.",
                CONFUSED,
            ),
            (whole, "This is the integral of f, which is not a rate of change of f.", CONFUSED),
        ]
        step = (
            f"The average rate of change is the value at {b} minus the value at {a}, "
            f"divided by the length {n}. No integral is needed.",
            rate,
        )
    else:
        rows = [
            (change, "The value at the right end minus the value at the left end.", None),
            (rate, "This is divided by the length, so it is a rate and not the change.", CONFUSED),
            (whole, "This integrates f. The integral of f' would give the change in f.", CONFUSED),
            (average, "This is the average value of f, not its change.", CONFUSED),
        ]
        step = (f"The change in f is the value at {b} minus the value at {a}.", change)
    return _choice(shown, NAMES[asked], a, b, rows, step, f"{identity} {asked}")


def _e_four(rng: Random) -> Draft:
    a = rng.randint(1, 4)
    b = a + rng.randint(2, 5)
    power = rng.choice((2, 3, 4))
    f = lambda x: f"{x}^{{{power}}}"  # noqa: E731
    return _four_draft(a, b, f"x^{{{power}}}", f, rng.randrange(3), f"four {power} {a} {b}")


# -- medium -----------------------------------------------------------------


def _m_end(rng: Random) -> Draft:
    b = rng.randint(2, 12)
    if rng.random() < 0.5:
        m = rng.choice((2, 4, 6, -2, 1, 3))
        q = rng.randint(-8, 12)
        shown = mathwrite.linear(m, q)
        average = Fraction(m * b, 2) + q
        inside = Fraction(average - q, m)
        slips = [
            (
                inside,
                r"The average of \(mx\) over \([0, b]\) is \(\frac{mb}{2}\), not \(mb\).",
                None,
            ),
            (average, "This is the average value, not the end of the interval.", None),
            (Fraction(2 * (average + q), m), "The constant has the wrong sign here.", None),
        ]
        line = mathwrite.signed_sum([(1, mathwrite.term(Fraction(m, 2), "b")), (q, "")])
        tag = "line"  # the slope and the constant do not make another question
    else:
        q = rng.randint(-20, 20)
        shown = mathwrite.polynomial({2: 3, 0: q})
        average = b * b + q
        slips = [
            (b * b, r"This is \(b^{2}\). Take the square root.", None),
            (average, "This is the average value, not the end of the interval.", None),
            (
                Fraction(average - q, 3),
                r"The integral of \(3x^{2}\) is \(x^{3}\), so the average of \(3x^{2}\) is "
                r"\(b^{2}\).",
                INTERVAL,
            ),
        ]
        line = mathwrite.signed_sum([(1, "b^{2}"), (q, "")])
        tag = "square"
    return number(
        [FUNCTION.format(shown), END.format(mathwrite.number(average))],
        b,
        slips,
        work(
            "Write the average value in terms of b and set it equal to the given number.",
            rf"{line} = {mathwrite.number(average)} \text{{ gives }} b = {b}",
        ),
        identity=f"end {tag} {b}",
    )


def _m_given(rng: Random) -> Draft:
    a = rng.randint(-4, 5)
    b = a + rng.randint(2, 7)
    average = rng.randint(-9, 12)
    c = nonzero(rng, -6, 6)
    key = (b - a) * (average + c)
    slips = [
        ((b - a) * average + c, "The constant is added over the whole interval.", None),
        (average + c, "This is the new average value, not the integral.", INTERVAL),
        ((b - a) * average, r"This is \(\int f(x)\,dx\). The constant adds to it.", None),
        ((b - a) * average - c * (b - a), "The constant was taken away.", None),
    ]
    sign = "+" if c > 0 else "-"
    return number(
        [GIVEN.format(a, b, average), INTEGRAL.format(a, b, sign, abs(c))],
        key,
        slips,
        [
            rf"\(\int_{{{a}}}^{{{b}}} f(x)\,dx = {b - a} \cdot {mathwrite.group(str(average))}\), "
            "the average times the length.",
            rf"The constant adds \({c} \cdot {b - a}\), for \({key}\) in all.",
        ],
        identity=f"given {b - a} {c > 0} {average > 0}",
    )


_KINDS = {
    "cos": (r"\cos x", lambda x: rf"\cos {x}"),
    "exp": (r"e^{x}", lambda x: f"e^{{{x}}}"),
    "root": (r"\sqrt{x}", lambda x: rf"\sqrt{{{x}}}"),
    "over": (r"\frac{1}{x}", lambda x: rf"\frac{{1}}{{{x}}}"),
}


def _m_four(rng: Random) -> Draft:
    kind = rng.choice(sorted(_KINDS))
    shown, f = _KINDS[kind]
    a = rng.randint(2, 6)
    b = a + rng.randint(2, 4)
    return _four_draft(a, b, shown, f, rng.randrange(3), f"four {kind} {a} {b}")


def _m_prime(rng: Random) -> Draft:
    """f or f' at the two ends, divided by the length or not."""
    power = rng.choice((3, 4, 5))
    k = rng.choice((1, 2, 3))
    a = rng.randint(1, 3)
    b = a + rng.randint(2, 4)
    n = b - a
    shown = mathwrite.term(k, f"x^{{{power}}}")
    front = "" if k == 1 else rf"{k} \cdot "
    slope = k * power
    f = lambda x: rf"{front}{x}^{{{power}}}"  # noqa: E731
    d = lambda x: rf"{slope} \cdot {x}^{{{power - 1}}}"  # noqa: E731
    derived = rf"f'(x) = {mathwrite.term(slope, f'x^{{{power - 1}}}')}"
    of_f = f"{f(b)} - {f(a)}"
    of_slope = f"{d(b)} - {d(a)}"
    mean, rate = _over(a, b, of_f), _over(a, b, of_slope)
    asked = rng.randrange(4)
    if asked == 0:
        rows = [
            (mean, "The integral of f' is the change in f, and the length divides it.", None),
            (
                of_f,
                f"This is the integral of f'. It is not yet divided by the length {n}.",
                INTERVAL,
            ),
            (rate, "This is the average rate of change of f', not its average value.", CONFUSED),
            (of_slope, "This is the change in f'.", CONFUSED),
        ]
        step = (
            f"The average value of f' is its integral over the length {n}, and the integral "
            f"of f' is the change in f.",
            mean,
        )
    elif asked == 1:
        rows = [
            (rate, "The change in f', divided by the length.", None),
            (
                of_slope,
                f"This is the change in f'. It is not yet divided by the length {n}.",
                INTERVAL,
            ),
            (mean, "This uses the change in f, which gives the average value of f'.", CONFUSED),
            (of_f, "This is the integral of f'.", CONFUSED),
        ]
        step = (
            f"The average rate of change of f' is the change in f' over the length {n}.",
            derived,
            rate,
        )
    elif asked == 2:
        rows = [
            (of_f, "The integral of f' is the change in f.", None),
            (mean, "This divides by the length, which gives the average value of f'.", INTERVAL),
            (of_slope, "This is the change in f'. Integrating f' gives back f.", CONFUSED),
            (rate, "This is the average rate of change of f'.", CONFUSED),
        ]
        step = (f"An antiderivative of f' is f, so the integral is f at {b} minus f at {a}.", of_f)
    else:
        rows = [
            (of_slope, "The value of f' at the right end minus its value at the left end.", None),
            (rate, "This is divided by the length, so it is a rate and not the change.", INTERVAL),
            (of_f, "This is the change in f, not in f'.", CONFUSED),
            (mean, "This is the average value of f'.", CONFUSED),
        ]
        step = ("The change in f' needs f' itself at the two ends.", derived, of_slope)
    return _choice(shown, PRIMED[asked], a, b, rows, step, f"prime {power} {a} {b} {asked}")


# -- hard -------------------------------------------------------------------


def _h_where(rng: Random) -> Draft:
    if rng.random() < 0.03:  # one question: the polynomial draws are often refused
        k = rng.randint(1, 7)
        b, c = 9 * k, 4 * k
        a = 0
        shown = r"\sqrt{x}"
        average = rf"\frac{{2}}{{3}}\sqrt{{{b}}}"
        at_c = r"\sqrt{c}"
        slips = [
            (Fraction(b, 2), "This is the middle of the interval.", CONFUSED),
            (Fraction(2 * b, 3), r"Square the factor \(\frac{2}{3}\) too.", None),
            (
                Fraction(b, 4),
                "The integral of the root is two thirds of x to the three halves.",
                None,
            ),
        ]
    else:
        b = rng.randint(2, 20)
        c = rng.randint(1, b - 1)
        a = 0
        if b == 2 * c:
            raise Reject("the middle")
        p = Fraction(3 * c * c - b * b, 1) / (Fraction(b, 2) - c)
        if p.denominator != 1 or abs(p) > 60 or not p:
            raise Reject("an awkward coefficient")
        p = int(p)
        shown = mathwrite.polynomial({2: 3, 1: p})
        mean = b * b + Fraction(p * b, 2)
        other = Fraction(-p, 3) - c
        if 0 < other < b:
            raise Reject("two such numbers")
        average = mathwrite.number(mean)
        at_c = mathwrite.polynomial({2: 3, 1: p}, "c")
        slips = [
            (Fraction(b, 2), "This is the middle of the interval.", CONFUSED),
            (other, "This solves the equation but lies outside the interval.", None),
            (mean, r"This is the average value, not \(c\).", None),
        ]
    return number(
        [FUNCTION.format(shown), WHERE.format(a, b, a, b)],
        c,
        slips,
        work(
            "Find the average value and solve f(c) equal to it.",
            rf"{_average_of(a, b, mathwrite.group(shown))} = {average}",
            rf"{at_c} = {average} \text{{ gives }} c = {c}",
        ),
        identity="where root" if shown == r"\sqrt{x}" else f"where {shown} {b}",
    )


def _rational_roots(a: Fraction, b: Fraction, c: Fraction) -> list:
    """The rational roots of a x^2 + b x + c."""
    under = b * b - 4 * a * c
    if under < 0:
        return []
    top, bottom = math.isqrt(under.numerator), math.isqrt(under.denominator)
    if top * top != under.numerator or bottom * bottom != under.denominator:
        return []
    root = Fraction(top, bottom)
    return [(-b - root) / (2 * a), (-b + root) / (2 * a)]


def _h_equal(rng: Random) -> Draft:
    """The end at which the average value and the average rate of change are one number."""
    b = rng.randint(4, 10)  # 2 and 3 are printed in f
    p = rng.randint(-12, 16)
    q = 3 * b + p - b * b - Fraction(p * b, 2)
    # q - p is the product of the two roots: only one of them is positive
    if q.denominator != 1 or not q or abs(q) > 80 or not p or q >= p:
        raise Reject("an awkward constant")
    q, half = int(q), Fraction(p, 2)
    slips = [
        (3 - half - b, r"This solves the equation, but \(b\) is positive.", None),
        (3 * b + p, r"This is the value of both averages, not \(b\).", None),
    ]
    named = (
        (
            (Fraction(-2), -half, Fraction(q)),
            r"The average rate of change is the change in f divided by \(b\).",
        ),
        (
            (Fraction(3, 2), half - 3, Fraction(q - p)),
            "The average value needs the integral, not the mean of the two end values.",
        ),
    )
    for quadratic, told in named:
        slips += [(x, told, CONFUSED) for x in _rational_roots(*quadratic) if x > 0 and x != b]
    average = mathwrite.signed_sum([(1, "b^{2}"), (half, "b"), (q, "")])
    rate = mathwrite.linear(3, p, "b")
    return number(
        [FUNCTION.format(mathwrite.polynomial({2: 3, 1: p, 0: q})), EQUAL],
        b,
        slips,
        work(
            "Write both averages in terms of b, set them equal and keep the positive root.",
            rf"\frac{{1}}{{b}}\int_{{0}}^{{b}} f(x)\,dx = {average}",
            rf"\frac{{f(b) - f(0)}}{{b}} = {rate}",
            rf"{average} = {rate} \text{{ gives }} b = {b}",
        ),
        identity=f"equal {p} {b}",
    )


_T1 = {
    "easy": (_e_poly, _e_four),
    "medium": (_m_end, _m_given, _m_four, _m_prime),
    "hard": (_h_where, _h_where, _h_equal),
}


def draw(rng: Random, level: str) -> Draft:
    return drawn([unprinted(f) for f in _T1[level]], rng, level)


# -- solving ------------------------------------------------------------------

_TEX = r"((?:(?!\\\)).)*)"
_FUNCTION = r"Let \\\(f\(x\) = " + _TEX + r"\\\)\."
_PAIR = r"\\\(\[(-?\d+), (-?\d+)\]\\\)"


def _quantity(f, name: str, a: int, b: int):
    a, b = mpmath.mpf(a), mpmath.mpf(b)
    total = lambda g: mpmath.quad(g, [a, b])  # noqa: E731
    slope = lambda x: mpmath.diff(f, x)  # noqa: E731
    if name == r"average value of \(f\)":
        return total(f) / (b - a)
    if name == r"average rate of change of \(f\)":
        return (f(b) - f(a)) / (b - a)
    if name == r"change in \(f\)":
        return f(b) - f(a)
    if name == r"average value of \(f'\)":
        return total(slope) / (b - a)
    if name == r"average rate of change of \(f'\)":
        return (slope(b) - slope(a)) / (b - a)
    if name == r"value of the integral of \(f'\)":
        return total(slope)
    if name == r"change in \(f'\)":
        return slope(b) - slope(a)
    raise ValueError(f"an unknown quantity: {name!r}")


def solve(q: Printed):
    last = plain_text([q.stem[-1]])
    if found := re.fullmatch(r"Which expression gives the (.+) on " + _PAIR + r"\?", last):
        f = function(match(_FUNCTION, plain_text(q.stem[:1]))[1])
        truth = _quantity(f, found[1], int(found[2]), int(found[3]))
        return [
            identifier
            for identifier, content in q.options
            if abs(mathread.read_expr(formulas(content)[0])() - truth) < mpmath.mpf("1e-9")
        ]
    if found := re.fullmatch(r"What is the average value of \\\(f\\\) on " + _PAIR + r"\?", last):
        f = function(match(_FUNCTION, plain_text(q.stem[:1]))[1])
        value = _quantity(f, r"average value of \(f\)", int(found[1]), int(found[2]))
        return Fraction(float(value)).limit_denominator(1000)
    if found := re.fullmatch(
        r"The average value of \\\(f\\\) on \\\(\[0, b\]\\\) is \\\(" + _TEX + r"\\\), where "
        r"\\\(b > 0\\\)\. What is the value of \\\(b\\\)\?",
        last,
    ):
        f = function(match(_FUNCTION, plain_text(q.stem[:1]))[1])
        average = mathread.read_expr(found[1])()
        b = mpmath.findroot(
            lambda b: mpmath.quad(f, [0, b]) - average * b,
            mpmath.mpf("30"),
            tol=mpmath.mpf("1e-20"),
        )
        return settled(b)
    if found := re.fullmatch(
        r"What is the value of \\\(\\int_\{(-?\d+)\}\^\{(-?\d+)\} \\left\(f\(x\) ([+-]) "
        r"(\d+)\\right\)\\,dx\\\)\?",
        last,
    ):
        given = match(
            r"The average value of a continuous function \\\(f\\\) on " + _PAIR + r" is "
            r"\\\((-?\d+)\\\)\.",
            plain_text(q.stem[:1]),
        )
        a, b = int(found[1]), int(found[2])
        if (a, b) != (int(given[1]), int(given[2])):
            raise ValueError("another interval")
        c = int(found[4]) * (1 if found[3] == "+" else -1)
        average = int(given[3])
        return settled(mpmath.quad(lambda x: average + c, [a, b]))
    if re.fullmatch(
        r"For what value of \\\(b > 0\\\) is the average value of \\\(f\\\) on \\\(\[0, b\]\\\) "
        r"equal to the average rate of change of \\\(f\\\) on \\\(\[0, b\]\\\)\?",
        last,
    ):
        f = function(match(_FUNCTION, plain_text(q.stem[:1]))[1])
        gap = lambda b: (mpmath.quad(f, [0, b], maxdegree=3) - (f(b) - f(0))) / b  # noqa: E731
        points = [mpmath.mpf(i) / 8 + mpmath.mpf("0.037") for i in range(240)]
        ((b, _),) = sign_changes(gap, points)
        return settled(b)
    found = match(
        r"For what value of \\\(c\\\) in \\\(\((-?\d+), (-?\d+)\)\\\) is \\\(f\(c\)\\\) equal to "
        r"the average value of \\\(f\\\) on " + _PAIR + r"\?",
        last,
    )
    f = function(match(_FUNCTION, plain_text(q.stem[:1]))[1])
    a, b = int(found[1]), int(found[2])
    if (a, b) != (int(found[3]), int(found[4])):
        raise ValueError("another interval")
    average = _quantity(f, r"average value of \(f\)", a, b)
    points = [a + (b - a) * (i + mpmath.mpf("0.37")) / 600 for i in range(600)]
    ((c, _),) = sign_changes(lambda x: f(x) - average, points)
    return settled(c)


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw,
        solve,
        est_seconds={"easy": 60, "medium": 80, "hard": 100},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ------------------------------


def _exact(value) -> Fraction:
    return Fraction(float(value)).limit_denominator(100)


def _s02(q, found) -> Fraction:
    total, a, b = int(found[3]), int(found[4]), int(found[5])
    height = mpmath.findroot(lambda c: mpmath.quad(lambda x: c, [a, b]) - total, 1)
    if (int(found[1]), int(found[2])) != (a, b):
        raise ValueError("another interval")
    return _exact(height)


def _s03(q, found) -> Fraction:
    points = drawn_curve(SKILL, q)
    area = sum((x1 - x0) * (y0 + y1) / 2 for (x0, y0), (x1, y1) in zip(points, points[1:]))
    return _exact(round(area / (points[-1][0] - points[0][0]), 2))


def _s04(q, found) -> Fraction:
    (rows,) = [block["rows"] for block in q.stem if block["type"] == "table"]
    points = [(Fraction(t), Fraction(r)) for t, r in rows]
    area = sum((x1 - x0) * (y0 + y1) / 2 for (x0, y0), (x1, y1) in zip(points, points[1:]))
    return area / (points[-1][0] - points[0][0])


def _s05(q, found) -> Fraction:
    f = function(found[1])
    a, b = int(found[2]), int(found[3])
    return _exact(mpmath.quad(f, list(range(a, b + 1))) / (b - a))


def _s07(q, found) -> Fraction:
    whole, b, first, a, low, high = (int(found[i]) for i in range(1, 7))
    if (low, high) != (a, b):
        raise ValueError("another interval")
    return Fraction(whole * b - first * a, b - a)


def _s08(q, found) -> Fraction:
    x, value, at, average = (int(found[i]) for i in (1, 2, 3, 4))
    if x != at or int(found[5]) != x:
        raise ValueError("another point")
    # a linear f with that value at x and that average on [0, x], then A differentiated
    f = lambda t: 2 * average - value + mpmath.mpf(2 * (value - average)) / x * t  # noqa: E731
    mean = lambda u: mpmath.quad(f, [0, u]) / u  # noqa: E731
    return _exact(mpmath.diff(mean, x))


def _drawn_average(q, a: int, b: int, name: str = "f") -> Fraction:
    points = drawn_curve(SKILL, q, name)
    area = 0.0
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        low, high = max(x0, a), min(x1, b)
        if high > low:
            middle = (low + high) / 2
            area += (high - low) * (y0 + (middle - x0) * (y1 - y0) / (x1 - x0))
    return Fraction(round(area / (b - a), 2)).limit_denominator(100)


def _s09(q, found) -> Fraction:
    return _drawn_average(q, int(found[3]), int(found[4]))


def _s10(q, found) -> str:
    average = _drawn_average(q, int(found[3]), int(found[4]))
    lines = {
        identifier: int(re.fullmatch(r"\\\(y = (\d+)\\\)", plain_text(content))[1])
        for identifier, content in q.options.items()
    }
    (identifier,) = [i for i, height in lines.items() if height == average]
    return identifier


def _s11(q, found) -> str:
    a, b = int(found[1]), int(found[2])
    averages = {}
    for identifier, content in q.options.items():
        f = function(re.fullmatch(r"\\\(y = (.+)\\\)", plain_text(content))[1])
        averages[identifier] = mpmath.quad(f, [a, b]) / (b - a)
    return max(averages, key=averages.get)


def _s12(q, found) -> Fraction:
    (table,) = [block for block in q.stem if block["type"] == "table"]
    amount = {int(row[0]): int(row[1]) for row in table["rows"]}
    a, b = int(found[1]), int(found[2])
    return Fraction(amount[b] - amount[a], b - a)


def _s15(q, found) -> str:
    (table,) = [block for block in q.stem if block["type"] == "table"]
    integrals = {int(re.search(r", (\d+)\]", row[0])[1]): int(row[1]) for row in table["rows"]}
    stretch, a, b = int(found[1]), int(found[2]), int(found[3])
    if a:
        raise ValueError("the integrals start at 0")
    truth = Fraction(integrals[stretch * b], stretch * (b - a))
    (identifier,) = [
        identifier
        for identifier, content in q.options.items()
        if plain_text(content) == rf"\({truth}\)"
    ]
    return identifier


def _s16(q, found) -> Fraction:
    period, again, whole, one, short, part, end = (int(found[i]) for i in range(1, 8))
    if not period == again == whole:
        raise ValueError("the integral is not over one period")
    periods, rest = divmod(end, period)
    if rest != short:
        raise ValueError("the rest of the interval is not the integral given")
    return Fraction(periods * one + part, end)


CHECKS = {
    "s02": asked(
        r"A continuous function \(f\) satisfies \(\int_{§}^{§} f(x)\,dx = §\). What is the "
        r"average value of \(f\) on \([§, §]\)?",
        check=_s02,
    ),
    "s03": asked(
        r"The graph of a function \(f\) is shown for \(0 \le x \le 8\).",
        r"What is the average value of \(f\) on \([0, 8]\)?",
        check=_s03,
    ),
    "s04": asked(
        r"The rate at which water flows into a tank, \(R(t)\) liters per minute, is measured at "
        r"the times in the table.",
        r"Use a trapezoidal sum with the three subintervals in the table to estimate the average "
        r"rate of flow, in liters per minute, for \(0 \le t \le 10\).",
        check=_s04,
    ),
    "s05": asked(r"What is the average value of \(f(x) = §\) on \([§, §]\)?", check=_s05),
    "s07": asked(
        r"The average value of a continuous function \(f\) is \(§\) on \([0, §]\) and \(§\) on "
        r"\([0, §]\). What is the average value of \(f\) on \([§, §]\)?",
        check=_s07,
    ),
    "s08": asked(
        r"A function \(f\) is continuous, and \(A(x)\) is its average value on \([0, x]\) for "
        r"\(x > 0\). Given \(f(§) = §\) and \(A(§) = §\), what is \(A'(§)\)?",
        check=_s08,
    ),
    "s09": asked(
        r"The graph of \(f\) is shown for \(§ \le x \le §\). It is one full period of a "
        r"cosine curve. What is the average value of \(f\) on \([§, §]\)?",
        check=_s09,
    ),
    "s10": asked(
        r"The graph of \(f\) is shown for \(§ \le x \le §\). Which level line is at the "
        r"height of the average value of \(f\) on \([§, §]\)?",
        check=_s10,
    ),
    "s11": asked(
        r"Which of these functions has the greatest average value on \([§, §]\)?",
        check=_s11,
    ),
    "s12": asked(
        r"Water flows into a tank at the rate \(R(t)\), and none flows out. The table shows "
        r"the amount \(W(t)\) in the tank and the rate. What is the average value of \(R\), "
        r"in liters per minute, over \(§ \le t \le §\)? Give the exact value.",
        check=_s12,
    ),
    "s15": asked(
        r"The function \(f\) is continuous, and the table gives two of its integrals.",
        r"What is the average value of \(g(x) = f(§x)\) on \([§, §]\)?",
        check=_s15,
    ),
    "s16": asked(
        r"The function \(f\) is continuous and has period §, so \(f(x + §) = f(x)\) for every "
        r"\(x\). Also \(\int_{0}^{§} f(x)\,dx = §\) and \(\int_{0}^{§} f(x)\,dx = §\). What "
        r"is the average value of \(f\) on \([0, §]\)? Give a fraction or a decimal to three "
        r"places.",
        check=_s16,
    ),
}
