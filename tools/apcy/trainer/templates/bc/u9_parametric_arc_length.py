r"""Variants for Calculus BC, ``bc-u9-parametric-arc-length``: the length of a parametric curve.

``t1`` asks which integral is a length: for two functions used as coordinates or as their
derivatives, or as the graph of one of them (easy), and for two particular coordinates (medium).
Each form has four related questions whose answers are the options. ``t2`` asks for a length that
can be found exactly: a segment or a circular arc (easy), a root that becomes a perfect square or
yields to a substitution (medium), and an exponential spiral or an astroid (hard). ``draw`` uses
the closed forms of these families.

The solvers read only the printed curve and take the length of a polyline through many of its
points.
"""

from __future__ import annotations

from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import (
    Draft,
    Printed,
    Reject,
    Template,
    math,
    plain_text,
)
from apcy.trainer.templates.bc._b549_draw import Asked, Row, asked, pi_times, shown, square
from apcy.trainer.templates.bc._b549_read import fit, near
from apcy.trainer.templates.bc._shared import drawn, tidy, typed, unprinted, work

SKILL = "bc-u9-parametric-arc-length"
AUTHOR = "sonnet-5.6"

WHICH = "Which integral is the length of"


def _integral(a: int, b: int, inside: str) -> str:
    return rf"\int_{{{a}}}^{{{b}}} {inside}\,dt"


def _squares(first: str, second: str) -> str:
    return rf"\sqrt{{\left({first}\right)^{{2}} + \left({second}\right)^{{2}}}}"


def _one_and(second: str) -> str:
    return rf"\sqrt{{1 + \left({second}\right)^{{2}}}}"


def _said(tex: str) -> dict:
    return {"type": "paragraph", "text": rf"\({tidy(tex)}\) units"}


def _part(rng: Random) -> tuple:
    """A function of t and its derivative, as TeX and as numbers."""
    kind = rng.choice(("square", "cube", "sin", "cos", "ln", "root"))
    k = rng.randint(2, 7)
    if kind == "square":
        return f"t^{{2}} + {k}t", f"2t + {k}", lambda t: t * t + k * t, lambda t: 2 * t + k
    if kind == "cube":
        return (
            f"t^{{3}} - {k}t",
            f"3t^{{2}} - {k}",
            lambda t: t**3 - k * t,
            lambda t: 3 * t * t - k,
        )
    if kind == "sin":
        return (
            rf"\sin {k}t",
            rf"{k}\cos {k}t",
            lambda t: mpmath.sin(k * t),
            lambda t: k * mpmath.cos(k * t),
        )
    if kind == "cos":
        return (
            rf"\cos {k}t",
            rf"-{k}\sin {k}t",
            lambda t: mpmath.cos(k * t),
            lambda t: -k * mpmath.sin(k * t),
        )
    if kind == "ln":
        return (
            rf"\ln\left(t + {k}\right)",
            rf"\frac{{1}}{{t + {k}}}",
            lambda t: mpmath.log(t + k),
            lambda t: 1 / mpmath.mpf(t + k),
        )
    return (
        rf"\sqrt{{t + {k}}}",
        rf"\frac{{1}}{{2\sqrt{{t + {k}}}}}",
        lambda t: mpmath.sqrt(t + k),
        lambda t: 1 / (2 * mpmath.sqrt(t + k)),
    )


def _rises(part: tuple) -> bool:
    """Whether the function is positive and increasing for t > 0. A curve with such a function as
    a coordinate, or as a coordinate's derivative, never goes back over itself, so the integral of
    the speed is its length."""
    return part[0].startswith((r"\ln", r"\sqrt")) or part[0].startswith("t^{2}")


def _apart(integrands: list, a: int, b: int) -> None:
    """Refuse a set in which two of the integrals nearly agree."""
    with mpmath.workdps(12):
        values = [mpmath.quad(f, [a, b], maxdegree=5) for f in integrands]
        for n, first in enumerate(values):
            for second in values[n + 1 :]:
                if abs(first - second) < mpmath.mpf("0.03") * max(first, second):
                    raise Reject("two of the lengths nearly agree")


def _e_setup(rng: Random) -> Draft:
    """f and g as the coordinates, as their derivatives, or g alone as a graph."""
    f, g = _part(rng), _part(rng)
    if f[0] == g[0]:
        raise Reject("one function twice")
    if not (_rises(f) or _rises(g)):
        raise Reject("the curve may go back over itself")
    a = rng.choice((0, 1, 2))
    b = a + rng.randint(1, 3)
    _apart(
        [
            lambda t: mpmath.hypot(f[3](t), g[3](t)),
            lambda t: mpmath.hypot(f[2](t), g[2](t)),
            lambda t: mpmath.hypot(1, g[3](t)),
            lambda t: mpmath.hypot(1, g[2](t)),
        ],
        a,
        b,
    )
    span = rf"for \({a} \le t \le {b}\)?"
    cases = (
        (
            rf"{WHICH} the curve \(x = f(t)\), \(y = g(t)\) {span}",
            _integral(a, b, _squares(f[1], g[1])),
            "This is the length when f and g are the coordinates.",
            "no-derivative",
        ),
        (
            rf"{WHICH} the curve with \(\frac{{dx}}{{dt}} = f(t)\) and "
            rf"\(\frac{{dy}}{{dt}} = g(t)\) {span}",
            _integral(a, b, _squares(f[0], g[0])),
            "This is the length when f and g are the derivatives of the coordinates.",
            "no-derivative",
        ),
        (
            rf"{WHICH} the graph of \(y = g(t)\) against t {span}",
            _integral(a, b, _one_and(g[1])),
            "This is the length of the graph of g against t.",
            "sum-not-root",
        ),
        (
            rf"{WHICH} the graph of \(y = h(t)\) against t, where \(h'(t) = g(t)\), {span}",
            _integral(a, b, _one_and(g[0])),
            "This is the length of a graph whose derivative is g.",
            "no-derivative",
        ),
    )
    functions = rf"f(t) = {f[0]}, \quad g(t) = {g[0]}"
    rows = [
        Asked(
            ["Two functions are given below.", shown(functions), question],
            _said(answer),
            said,
            trap,
            work(
                "The length is the integral of the square root of the sum of the squares of the "
                "two derivatives.",
                answer,
            ),
        )
        for question, answer, said, trap in cases
    ]
    return asked(rng, rows, "The two derivatives of the coordinates, squared, added and rooted.")


def _m_curve(rng: Random) -> Draft:
    """Which x and which y."""
    first, other = _part(rng), _part(rng)
    third, fourth = _part(rng), _part(rng)
    if len({p[0] for p in (first, other, third, fourth)}) != 4:
        raise Reject("one function twice")
    a = rng.choice((0, 1, 2))
    b = a + rng.randint(1, 3)
    xs, ys = (first, other), (third, fourth)
    # Every one of the four curves needs one such coordinate.
    if not (all(map(_rises, xs)) or all(map(_rises, ys))):
        raise Reject("a curve may go back over itself")
    _apart([lambda t, x=x, y=y: mpmath.hypot(x[3](t), y[3](t)) for x in xs for y in ys], a, b)
    made = []
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            answer = _integral(a, b, _squares(x[1], y[1]))
            made.append(
                Row(
                    (i, j),
                    [
                        "A curve is given by the parametric equations below.",
                        shown(rf"x = {x[0]}, \quad y = {y[0]}"),
                        rf"{WHICH} the curve for \({a} \le t \le {b}\)?",
                    ],
                    _said(answer),
                    work("Differentiate each coordinate, square, add and take the root.", answer),
                )
            )
    words = [
        ("This has the derivative of the other formula for x.",) * 2 + ("chain-factor",),
        ("This has the derivative of the other formula for y.",) * 2 + ("chain-factor",),
    ]
    return square(rng, made, words, "Each coordinate is differentiated, then squared.")


CHOICE_FORMS = {"easy": (_e_setup,), "medium": (_m_curve,)}


def _which(rng: Random, level: str) -> Draft:
    return drawn(CHOICE_FORMS[level], rng, level)


# -- t2 --------------------------------------------------------------------------

TRIPLES = ((3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15), (7, 24, 25))
LENGTH = "What is the length of the curve?"
TIMES_PI = r"The length of the curve is \(k\pi\). What is k?"
TIMES_ROOT = r"The length of the curve is \(c\sqrt{2}\). What is c?"


def _curve_stem(x: str, y: str, low: str, high: str, question: str) -> list:
    return [
        math(rf"x = {x}, \quad y = {y}", display=True),
        rf"A curve is given by these equations for \({low} \le t \le {high}\).",
        question,
    ]


def _e_segment(rng: Random) -> Draft:
    p, q, h = rng.choice(TRIPLES)
    if rng.random() < 0.5:
        p, q = q, p
    m, n = p * rng.choice((1, -1)), q * rng.choice((1, -1))
    c, d = rng.randint(-9, 9), rng.randint(-9, 9)
    a = rng.randint(0, 3)
    b = a + rng.randint(2, 7)
    x, y = mathwrite.polynomial({1: m, 0: c}, "t"), mathwrite.polynomial({1: n, 0: d}, "t")
    key = h * (b - a)
    mistakes = [
        (h, "The length of the time interval is still to be used.", "no-derivative"),
        ((p + q) * (b - a), "The two changes are squared before they are added.", "sum-not-root"),
        (h * b, "The interval does not start at 0.", None),
        (h * h * (b - a), "The square root is still to be taken.", "sum-not-root"),
    ]
    return typed(
        _curve_stem(x, y, str(a), str(b), LENGTH),
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "The integrand is constant.",
            rf"\sqrt{{\left({m}\right)^{{2}} + \left({n}\right)^{{2}}}} \cdot {b - a} = {key}",
        ),
        identity=f"segment {x} {y} {a} {b}",
    )


def _e_circle(rng: Random) -> Draft:
    r, k = rng.randint(2, 9), rng.randint(2, 6)
    # At most one full turn, so the circle is not gone over twice.
    turned = rng.choice((Fraction(1, 2), Fraction(1), Fraction(3, 2), Fraction(2)))
    part = turned / k
    key = r * turned
    x = rf"{r}\cos {k}t"
    y = rf"{r}\sin {k}t"
    mistakes = [
        (r * part, rf"The inside brings the factor {k}.", "chain-factor"),
        (r * r * k * k * part, "The square root is still to be taken.", "sum-not-root"),
        (k * part, rf"The radius {r} is missing.", "chain-factor"),
        (2 * r * k * part, "This counts the speed twice.", "sum-not-root"),
    ]
    return typed(
        _curve_stem(x, y, "0", pi_times(part), TIMES_PI),
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "The integrand is the constant radius times the inner factor.",
            rf"{r * k} \cdot {pi_times(part)} = {pi_times(key)}",
        ),
        identity=f"circle {r} {k} {part}",
    )


def _m_square(rng: Random) -> Draft:
    """x = t^3/3 - c^2 t and y = c t^2: the root is t^2 + c^2."""
    c, end = rng.randint(1, 5), rng.randint(1, 6)
    x = rf"\frac{{t^{{3}}}}{{3}} - {mathwrite.term(c * c, 't')}"
    y = mathwrite.term(c, "t^{2}")
    key = Fraction(end**3, 3) + c * c * end
    mistakes = [
        (Fraction(end**3, 3) - c * c * end, "This is the change in x.", "no-derivative"),
        (c * end * end, "This is the change in y.", "no-derivative"),
        (end * end + c * c, "This is the integrand at the end. It has to be integrated.", None),
    ]
    return typed(
        _curve_stem(x, y, "0", str(end), LENGTH),
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "The sum under the root is a perfect square.",
            rf"\sqrt{{\left(t^{{2}} - {c * c}\right)^{{2}} + \left({2 * c}t\right)^{{2}}}} = "
            rf"t^{{2}} + {c * c}, \quad \text{{length}} = {mathwrite.number(key)}",
        ),
        identity=f"square {c} {end}",
    )


SUBSTITUTIONS = tuple(
    (u // 2, Fraction(v, 3), h)
    for u, v, h in (
        (4, 3, 5),
        (8, 6, 10),
        (12, 9, 15),
        (16, 12, 20),
        (8, 15, 17),
        (6, 8, 10),
        (12, 5, 13),
        (10, 24, 26),
        (24, 7, 25),
        (12, 16, 20),
        (16, 30, 34),
        (20, 15, 25),
        (20, 21, 29),
        (24, 10, 26),
    )
)


def _m_substitution(rng: Random) -> Draft:
    """x = kt^2 and y = t^3, where 4k^2 + 9T^2 is a square."""
    k, end, h = rng.choice(SUBSTITUTIONS)
    sign = rng.choice((1, -1))
    x = mathwrite.term(sign * k, "t^{2}")
    y = mathwrite.term(rng.choice((1, -1)), "t^{3}")
    key = Fraction(h**3 - (2 * k) ** 3, 27)
    mistakes = [
        (Fraction(h**3, 27), "The value at the lower limit is missing.", None),
        (k * end * end + end**3, "The changes in x and y are not added.", "sum-not-root"),
        (Fraction(h**3 - (2 * k) ** 3, 9), "The substitution brings a factor of one third.", None),
    ]
    return typed(
        _curve_stem(x, y, "0", mathwrite.number(end), LENGTH),
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Take t out of the root and substitute u for what is left under it.",
            rf"\int_{{0}}^{{{mathwrite.number(end)}}} t\sqrt{{{4 * k * k} + 9t^{{2}}}}\,dt = "
            rf"{mathwrite.number(key)}",
        ),
        identity=f"substitution {x} {y} {end}",
    )


def _h_spiral(rng: Random) -> Draft:
    a, k, n = rng.randint(1, 9), rng.randint(1, 3), rng.randint(2, 7)
    head = "" if a == 1 else str(a)
    rate = "" if k == 1 else str(k)
    growth = f"e^{{{rate}t}}"
    x = rf"{head}{growth}\cos {rate}t"
    y = rf"{head}{growth}\sin {rate}t"
    high = rf"\ln {n}" if k == 1 else rf"\frac{{\ln {n}}}{{{k}}}"
    key = a * (n - 1)
    mistakes = [
        (a * n, "The value at the lower limit is missing.", None),
        (
            2 * a * (n - 1),
            "The sum of the squares gives 2, whose root stays outside.",
            "sum-not-root",
        ),
        (a * (n - 1) * k, "The integral of the exponential divides by its rate.", "chain-factor"),
    ]
    return typed(
        _curve_stem(x, y, "0", high, TIMES_ROOT),
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "The squares add to a single exponential times 2.",
            rf"\int_{{0}}^{{{high}}} {'' if a * k == 1 else a * k}\sqrt{{2}}\,{growth}\,dt = "
            rf"{'' if key == 1 else key}\sqrt{{2}}",
        ),
        identity=f"spiral {a} {k} {n}",
    )


ASTROID = (
    (Fraction(1, 2), 1),
    (Fraction(1), 2),
    (Fraction(3, 2), 3),
    (Fraction(2), 4),
)


def _h_astroid(rng: Random) -> Draft:
    a = rng.randint(2, 12)
    span, quarters = rng.choice(ASTROID)
    key = Fraction(3 * a * quarters, 2)
    x, y = rf"{a}\cos^{{3}} t", rf"{a}\sin^{{3}} t"
    mistakes = [
        (Fraction(3 * a, 2), "That is one quarter turn only.", "lost-size"),
        (
            Fraction(3 * a * (quarters % 2), 2),
            "The root is a size: it cannot be negative.",
            "lost-size",
        ),
        (
            quarters * a,
            "The factor 3 from the cube and one half from the integral are missing.",
            "chain-factor",
        ),
    ]
    return typed(
        _curve_stem(x, y, "0", pi_times(span), LENGTH),
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "The root is the size of 3a sin t cos t, so integrate one quarter turn at a time.",
            rf"3 \cdot {a}\left|\sin t\cos t\right| \text{{ gives }} "
            rf"{mathwrite.number(Fraction(3 * a, 2))} \text{{ on each quarter}}, "
            rf"\quad \text{{length}} = {mathwrite.number(key)}",
        ),
        identity=f"astroid {a} {span}",
    )


VALUE_FORMS = {
    "easy": (_e_segment, _e_circle),
    "medium": (_m_square, _m_substitution),
    "hard": (_h_spiral, _h_astroid),
}


def _value(rng: Random, level: str) -> Draft:
    return drawn([unprinted(family) for family in VALUE_FORMS[level]], rng, level)


# -- solving from the printed question ------------------------------------------


def _of_t(tex: str):
    expr = mathread.read_expr(tex)
    return lambda t: expr(t=t) if expr.variables else expr()


def _polyline(point, a, b, pieces: int) -> mpmath.mpf:
    places = [point(a + (b - a) * mpmath.mpf(i) / pieces) for i in range(pieces + 1)]
    return mpmath.fsum(mpmath.hypot(u[0] - v[0], u[1] - v[1]) for u, v in zip(places, places[1:]))


def _length(point, a, b) -> mpmath.mpf:
    """Richardson's step on two polylines, whose error falls as the square of the step."""
    coarse, fine = _polyline(point, a, b, 1024), _polyline(point, a, b, 2048)
    return fine + (fine - coarse) / 3


def _climb(rate, a, b, pieces: int):
    """The positions whose derivative is ``rate``, by Simpson's rule on each piece."""
    size = mpmath.mpf(b - a) / pieces
    table = [mpmath.mpf(0)]
    for i in range(pieces):
        left = a + size * i
        table.append(
            table[-1] + size * (rate(left) + 4 * rate(left + size / 2) + rate(left + size)) / 6
        )
    return lambda t: table[int(mpmath.nint((t - a) / size))]


def _evaluate(tex: str) -> mpmath.mpf:
    found = fit(r"\\int_\{(\d+)\}\^\{(\d+)\} (.*)\\,dt", tex)
    f = _of_t(found[3])
    a, b = int(found[1]), int(found[2])
    # In short pieces: where one derivative is near 0 and the other small, the integrand has a
    # sharp dip, which one rule over the whole interval gets wrong by one part in 10,000.
    return mpmath.quad(f, mpmath.linspace(a, b, 8 * (b - a) + 1))


def _solve_which(q: Printed) -> list[str]:
    stem = q.stem
    lead = plain_text(stem[:1])
    last = plain_text(stem[2:])
    with mpmath.workdps(20):
        if lead == "Two functions are given below.":
            given = fit(r"f\(t\) = (.*), \\quad g\(t\) = (.*)", stem[1]["tex"])
            f, g = _of_t(given[1]), _of_t(given[2])
            asked_for = fit(
                WHICH + r" the (.*) for \\\((\d+) \\le t \\le (\d+)\\\)\?",
                last.replace(", for ", " for "),
            )
            what, a, b = asked_for[1], int(asked_for[2]), int(asked_for[3])
            if what == r"curve \(x = f(t)\), \(y = g(t)\)":

                def point(t):
                    return f(t), g(t)

            elif what == r"curve with \(\frac{dx}{dt} = f(t)\) and \(\frac{dy}{dt} = g(t)\)":
                x, y = _climb(f, a, b, 2048), _climb(g, a, b, 2048)

                def point(t):
                    return x(t), y(t)

            elif what == r"graph of \(y = g(t)\) against t":

                def point(t):
                    return t, g(t)

            elif what == r"graph of \(y = h(t)\) against t, where \(h'(t) = g(t)\)":
                h = _climb(g, a, b, 2048)

                def point(t):
                    return t, h(t)

            else:
                raise ValueError("a question this does not know")
        else:
            if lead != "A curve is given by the parametric equations below.":
                raise ValueError("a question this does not know")
            given = fit(r"x = (.*), \\quad y = (.*)", stem[1]["tex"])
            f, g = _of_t(given[1]), _of_t(given[2])
            asked_for = fit(WHICH + r" the curve for \\\((\d+) \\le t \\le (\d+)\\\)\?", last)
            a, b = int(asked_for[1]), int(asked_for[2])

            def point(t):
                return f(t), g(t)

        truth = _length(point, a, b)
        found = []
        for identifier, content in q.options:
            tex = fit(r"\\\((.*)\\\) units", content[0]["text"])[1]
            # The options are at least 3% apart, and a polyline is weakest at a sharp bend.
            if near(_evaluate(tex), truth, "1e-4"):
                found.append(identifier)
    return found


def _rational(value) -> Fraction:
    exact = Fraction(mpmath.nstr(value, 30)).limit_denominator(1000)
    if not near(mpmath.mpf(exact.numerator) / exact.denominator, value, "1e-6"):
        raise ValueError(f"not a simple number: {value}")
    return exact


def _solve_value(q: Printed):
    given = fit(r"x = (.*), \\quad y = (.*)", q.stem[0]["tex"])
    x, y = _of_t(given[1]), _of_t(given[2])
    span = fit(
        r"A curve is given by these equations for \\\((.*) \\le t \\le (.*)\\\)\.",
        plain_text(q.stem[1:2]),
    )
    question = plain_text(q.stem[2:])
    with mpmath.workdps(20):
        a, b = mathread.read_expr(span[1])(), mathread.read_expr(span[2])()
        # Corners, such as the astroid's, fall on ends of pieces.
        total = _length(lambda t: (x(t), y(t)), a, b)
        if question == LENGTH:
            return _rational(total)
        if question == TIMES_PI:
            return _rational(total / mpmath.pi)
        if question == TIMES_ROOT:
            return _rational(total / mpmath.sqrt(2))
    raise ValueError("a question this does not know")


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium"),
        _which,
        _solve_which,
        est_seconds={"easy": 45, "medium": 60},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        _value,
        _solve_value,
        est_seconds={"easy": 50, "medium": 120, "hard": 150},
        author=AUTHOR,
    ),
]
