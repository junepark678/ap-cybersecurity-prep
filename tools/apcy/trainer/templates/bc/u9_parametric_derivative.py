r"""Variants for Calculus BC, ``bc-u9-parametric-derivative``: slopes of parametric curves.

``t1`` asks for dy/dx as an expression in t (easy) or for a tangent line (medium). Each question
has four related curves, and their four answers are the options. ``t2`` asks for a number: a slope
at a given t from formulas or a table (easy), at a point whose t must be found or a tangent line
from dx/dt and dy/dt (medium), and the t of a level tangent or of a given slope (hard). ``draw``
divides dy/dt by dx/dt.

The solvers read only the printed curve. They differentiate x and y numerically, or check a
printed line against the point and the slope found that way.
"""

from __future__ import annotations

import re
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
    table,
)
from apcy.trainer.templates.bc._b549_draw import Row, over, shown, square
from apcy.trainer.templates.bc._b549_read import fit, near
from apcy.trainer.templates.bc._shared import drawn, nonzero, tidy, typed, unprinted, work

SKILL = "bc-u9-parametric-derivative"
AUTHOR = "sonnet-5.6"

CURVE = "A curve is given by the parametric equations below."
ASKED = r"Which of these is \(\frac{dy}{dx}\) in terms of \(t\)?"
DIVIDE = r"\(\frac{dy}{dx} = \frac{dy/dt}{dx/dt}\)."


def pair(x: str, y: str) -> str:
    return rf"x = {x}, \quad y = {y}"


def plus(head: str, c: int, tail: str = "t") -> str:
    """``head + c tail``."""
    return f"{head} {'+' if c > 0 else '-'} {mathwrite.term(abs(c), tail) if tail else abs(c)}"


# -- t1 --------------------------------------------------------------------------

# Functions of t with their derivatives, both as they print: f(kt) or a power.


def _other_part(rng: Random) -> tuple:
    kind = rng.choice(("exp", "sin", "cos", "ln", "cube"))
    k = rng.randint(2, 7)
    if kind == "exp":
        return f"e^{{{k}t}}", f"{k}e^{{{k}t}}"
    if kind == "sin":
        return rf"\sin {k}t", rf"{k}\cos {k}t"
    if kind == "cos":
        return rf"\cos {k}t", rf"-{k}\sin {k}t"
    if kind == "ln":
        return rf"\ln\left({k}t + 1\right)", over(str(k), f"{k}t + 1")
    return f"t^{{3}} + {k}t", f"3t^{{2}} + {k}"


def _e_expression(rng: Random) -> Draft:
    """A quadratic and another function of t: which is x, and the sign of the quadratic's linear
    term."""
    a = rng.randint(1, 9)
    other, slope = _other_part(rng)
    made = []
    for swapped in (0, 1):
        for negative in (0, 1):
            c = -a if negative else a
            quad, quad_slope = plus("t^{2}", c), plus("2t", c, "")
            x, y = (other, quad) if swapped else (quad, other)
            answer = over(quad_slope, slope) if swapped else over(slope, quad_slope)
            tidy(answer)
            made.append(
                Row(
                    (swapped, negative),
                    [CURVE, shown(pair(x, y)), ASKED],
                    answer,
                    [DIVIDE, shown(rf"\frac{{dy}}{{dx}} = {answer}")],
                )
            )
    words = [
        (
            r"This is \(\frac{dx}{dy}\): the derivative of \(y\) goes on top.",
            r"This is \(\frac{dx}{dy}\): the derivative of \(y\) goes on top.",
            "upside-down",
        ),
        (
            rf"This is for \(t^{{2}} - {mathwrite.term(a, 't')}\), but the equations have a plus.",
            rf"This is for \(t^{{2}} + {mathwrite.term(a, 't')}\), but the equations have a minus.",
            None,
        ),
    ]
    return square(rng, made, words, "The derivative of y over the derivative of x.")


def _line(x0: int, y0: int, slope: Fraction) -> str:
    rise = mathwrite.term(slope, rf"\left({mathwrite.shift('x', x0)}\right)")
    return f"{mathwrite.shift('y', y0)} = {rise}"


def _m_tangent(rng: Random) -> Draft:
    """The tangent at t = a: which formula is x, and t = a or t = -a."""
    a = rng.randint(1, 3)
    b, c = nonzero(rng, -5, 5), nonzero(rng, -5, 5)
    first = plus("t^{2}", b)
    second = plus("t^{3}", c)
    made, lines = [], set()
    for swapped in (0, 1):
        for negative in (0, 1):
            t = -a if negative else a
            u, v = t * t + b * t, t**3 + c * t
            du, dv = 2 * t + b, 3 * t * t + c
            if not du or not dv:
                raise Reject("level or upright")
            x0, y0 = (v, u) if swapped else (u, v)
            slope = Fraction(du, dv) if swapped else Fraction(dv, du)
            if slope.denominator > 20 or abs(slope) > 30:
                raise Reject("an awkward slope")
            x, y = (second, first) if swapped else (first, second)
            lines.add((slope, y0 - slope * x0))
            line = _line(x0, y0, slope)
            tidy(line)
            made.append(
                Row(
                    (swapped, negative),
                    [
                        CURVE,
                        shown(pair(x, y)),
                        rf"Which is the line tangent to the curve at \(t = {t}\)?",
                    ],
                    line,
                    [
                        rf"At \(t = {t}\) the point is \(\left({x0}, {y0}\right)\). " + DIVIDE,
                        shown(rf"\frac{{dy}}{{dx}} = {mathwrite.number(slope)}"),
                        shown(line),
                    ],
                )
            )
    if len(lines) != 4:
        raise Reject("two of the four lines are one line")
    words = [
        (
            "This line is for the curve with x and y exchanged.",
            "This line is for the curve with x and y exchanged.",
            "upside-down",
        ),
        (
            rf"This is the line at \(t = {-a}\).",
            rf"This is the line at \(t = {a}\).",
            "wrong-time",
        ),
    ]
    return square(rng, made, words, "The point at that t, and the slope dy/dt over dx/dt there.")


CHOICE_FORMS = {"easy": (_e_expression,), "medium": (_m_tangent,)}


def _which(rng: Random, level: str) -> Draft:
    return drawn(CHOICE_FORMS[level], rng, level)


# -- t2 --------------------------------------------------------------------------

UPSIDE = r"This is \(\frac{dx}{dy}\)."


def _e_formula(rng: Random) -> Draft:
    a, b, t = nonzero(rng, -7, 7), nonzero(rng, -7, 7), nonzero(rng, -3, 3)
    du, dv = 2 * t + a, 3 * t * t + b
    if not du or not dv or abs(Fraction(dv, du)) > 30:
        raise Reject("level or upright")
    x, y = plus("t^{2}", a), plus("t^{3}", b)
    key = Fraction(dv, du)
    x_at, y_at = t * t + a * t, t**3 + b * t
    mistakes = [
        (Fraction(du, dv), UPSIDE, "upside-down"),
        (dv, r"This is \(\frac{dy}{dt}\) alone. Divide it by \(\frac{dx}{dt}\).", "not-divided"),
        (dv - du, r"The two rates are divided, not subtracted.", "not-divided"),
    ]
    if x_at:
        mistakes.append(
            (Fraction(y_at, x_at), r"This is \(\frac{y}{x}\), not the derivatives.", "not-divided")
        )
    return typed(
        [CURVE, math(pair(x, y), display=True), rf"What is the slope of the curve at \(t = {t}\)?"],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            DIVIDE,
            rf"\frac{{dy}}{{dx}} = {over(plus('3t^{2}', b, ''), plus('2t', a, ''))}",
            rf"{mathwrite.number(key)}",
        ),
        identity=f"slope {a} {b} {t}",
    )


def _e_table(rng: Random) -> Draft:
    rows = {t: (nonzero(rng, -9, 9), nonzero(rng, -9, 9)) for t in (1, 2, 3, 4)}
    a, b = rng.sample((1, 2, 3, 4), 2)
    dx, dy = rows[a]
    key = Fraction(dy, dx)
    mistakes = [
        (Fraction(dx, dy), UPSIDE, "upside-down"),
        (dy - dx, "The two rates are divided, not subtracted.", "not-divided"),
        (Fraction(rows[b][1], rows[b][0]), rf"This is the slope at \(t = {b}\).", "wrong-time"),
        (dy, r"This is \(\frac{dy}{dt}\) alone.", "not-divided"),
    ]
    return typed(
        [
            "A curve has x and y as functions of t. The table gives values of their derivatives.",
            table(
                (r"\(t\)", r"\(x'(t)\)", r"\(y'(t)\)"),
                [[str(t), str(p), str(q)] for t, (p, q) in rows.items()],
            ),
            rf"What is the slope of the curve at \(t = {a}\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(DIVIDE, rf"\frac{{{dy}}}{{{dx}}} = {mathwrite.number(key)}"),
        identity=f"table {rows[a]} {rows[b]} {a}",
    )


def _m_point(rng: Random) -> Draft:
    """The t of a printed point is found first: x = t^3 + kt rises."""
    k, b, c = rng.randint(1, 7), nonzero(rng, -7, 7), rng.randint(-6, 6)
    t = nonzero(rng, -3, 3)
    x0, y0 = t**3 + k * t, t * t + b * t + c
    du, dv = 3 * t * t + k, 2 * t + b
    if not dv or x0 == t:
        raise Reject("level")
    key = Fraction(dv, du)
    x, y = (
        plus("t^{3}", k),
        plus("t^{2}", b) + ("" if not c else f" {'+' if c > 0 else '-'} {abs(c)}"),
    )
    at_x = 3 * x0 * x0 + k
    mistakes = [
        (
            Fraction(2 * x0 + b, at_x),
            rf"This puts \(t = {x0}\), the x-coordinate, for \(t\).",
            "wrong-time",
        ),
        (Fraction(du, dv), UPSIDE, "upside-down"),
        (dv, r"This is \(\frac{dy}{dt}\) alone.", "not-divided"),
        (du, r"This is \(\frac{dx}{dt}\) alone.", "not-divided"),
    ]
    return typed(
        [
            CURVE,
            math(pair(x, y), display=True),
            rf"What is the slope of the curve at the point \(\left({x0}, {y0}\right)\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            rf"\(x(t) = {x0}\) at \(t = {t}\), and \(x\) rises, so there is no other. " + DIVIDE,
            rf"\frac{{dy}}{{dx}} = {mathwrite.number(key)}",
        ),
        identity=f"point {k} {b} {c} {t}",
    )


def _m_intercept(rng: Random) -> Draft:
    """A tangent line from dx/dt, dy/dt and the point at one time."""
    a = rng.randint(1, 4)
    p, q = nonzero(rng, -7, 7), nonzero(rng, -7, 7)
    k, m = rng.randint(1, 4), rng.randint(1, 6)
    du, dv = k * a, 2 * a + m
    slope = Fraction(dv, du)
    key = q - slope * p
    xr, yr = mathwrite.term(k, "t"), f"2t + {m}"
    mistakes = [
        (p - slope * q, "The coordinates of the point are exchanged.", "wrong-time"),
        (q - Fraction(du, dv) * p, UPSIDE, "upside-down"),
        (
            q - dv * p,
            r"The slope is \(\frac{dy/dt}{dx/dt}\), not \(\frac{dy}{dt}\).",
            "not-divided",
        ),
        (q + slope * p, "The sign in the point-slope form is wrong.", None),
    ]
    return typed(
        [
            rf"A curve has \(\frac{{dx}}{{dt}} = {xr}\) and \(\frac{{dy}}{{dt}} = {yr}\), and "
            rf"at \(t = {a}\) it passes through \(\left({p}, {q}\right)\).",
            r"The line tangent to the curve there is \(y = mx + b\). What is \(b\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            DIVIDE,
            rf"m = {over(str(dv), str(du))} = {mathwrite.number(slope)}",
            rf"b = {q} - m\left({p}\right) = {mathwrite.number(key)}",
        ),
        identity=f"intercept {a} {p} {q} {k} {m}",
    )


def _product(u: int, v: int) -> str:
    return rf"6\left({mathwrite.shift('t', u)}\right)\left({mathwrite.shift('t', v)}\right)"


def _h_level(rng: Random) -> Draft:
    """y' and x' share a zero: there the tangent is not found by either."""
    both, level, upright = rng.sample(range(-4, 7), 3)

    def cubic(u: int, v: int) -> str:
        return mathwrite.polynomial({3: 2, 2: -3 * (u + v), 1: 6 * u * v}, "t")

    x, y = cubic(both, upright), cubic(both, level)
    mistakes = [
        (both, r"Here \(\frac{dx}{dt}\) is 0 as well, so the quotient is not 0.", "both-zero"),
        (upright, "The tangent line is upright there: dx/dt is the one that is 0.", "upside-down"),
        (Fraction(both + level, 2), "This is where dy/dt turns, not where it is 0.", None),
    ]
    return typed(
        [
            CURVE,
            math(pair(x, y), display=True),
            r"At one value of \(t\) the quotient \(\frac{dy/dt}{dx/dt}\) equals 0. What is that "
            r"value of \(t\)?",
        ],
        level,
        [row for row in mistakes if row[0] != level],
        work(
            "Set each derivative to 0 and keep the zero of dy/dt that is not a zero of dx/dt.",
            rf"\frac{{dy}}{{dt}} = {_product(both, level)}",
            rf"\frac{{dx}}{{dt}} = {_product(both, upright)}",
        ),
        identity=f"level {both} {level} {upright}",
    )


def _h_slope(rng: Random) -> Draft:
    """The positive t at which x = t^2, y = t^3 + bt has a given slope."""
    t = rng.randint(1, 9)
    m = rng.randint(-6, 12)
    b = 2 * m * t - 3 * t * t
    if not b or not m or abs(b) > 99:
        raise Reject("too plain")
    y = plus("t^{3}", b)
    other = Fraction(2 * m, 3) - t
    if other >= 0:
        raise Reject("two positive values")
    mistakes = [
        (other, r"This root is negative, and \(t > 0\) is asked.", "wrong-time"),
        (Fraction(m, 2), r"Only \(\frac{dx}{dt}\) was set to the slope.", "not-divided"),
        (m, r"This takes \(t\) to be the slope.", "wrong-time"),
    ]
    return typed(
        [
            CURVE,
            math(pair("t^{2}", y), display=True),
            rf"For which \(t > 0\) is the slope of the curve equal to \({m}\)?",
        ],
        t,
        [row for row in mistakes if row[0] != t],
        work(
            DIVIDE,
            rf"{over(plus('3t^{2}', b, ''), '2t')} = {m}",
            rf"{plus(plus('3t^{2}', -2 * m), b, '')} = 0, \quad t = {t}",
        ),
        identity=f"given slope {b} {m}",
    )


VALUE_FORMS = {
    "easy": (_e_formula, _e_table),
    "medium": (_m_point, _m_intercept),
    "hard": (_h_level, _h_slope),
}


def _value(rng: Random, level: str) -> Draft:
    return drawn([unprinted(family) for family in VALUE_FORMS[level]], rng, level)


# -- solving from the printed question ------------------------------------------


def _curve_of(tex: str) -> tuple:
    found = fit(r"x = (.*), \\quad y = (.*)", tex)
    x, y = mathread.read_expr(found[1]), mathread.read_expr(found[2])
    return (lambda t: x(t=t)), (lambda t: y(t=t))


def _slope(x, y, t) -> mpmath.mpf:
    return mpmath.diff(y, t) / mpmath.diff(x, t)


def _solve_which(q: Printed) -> list[str]:
    lead, curve, question = q.stem
    if plain_text([lead]) != CURVE:
        raise ValueError("a question this does not know")
    x, y = _curve_of(curve["tex"])
    asked = plain_text([question])
    found = []
    with mpmath.workdps(40):
        if asked == ASKED:
            points = [mpmath.mpf(p) for p in ("0.37", "0.81", "1.9")]
            truths = [(t, _slope(x, y, t)) for t in points]
            for identifier, content in q.options:
                option = mathread.read_expr(content[0]["tex"])
                if all(near(option(t=t), v, "1e-12") for t, v in truths):
                    found.append(identifier)
            return found
        at = int(fit(r"Which is the line tangent to the curve at \\\(t = (-?\d+)\\\)\?", asked)[1])
        x0, y0, slope = x(mpmath.mpf(at)), y(mpmath.mpf(at)), _slope(x, y, mpmath.mpf(at))
        for identifier, content in q.options:
            left, right = mathread.read_equation(content[0]["tex"])
            height = lambda v: right(x=v) - left(y=0)  # noqa: E731
            if near(height(x0), y0, "1e-12") and near(height(x0 + 1) - height(x0), slope, "1e-12"):
                found.append(identifier)
    return found


def _rational(value) -> Fraction:
    exact = Fraction(mpmath.nstr(value, 30)).limit_denominator(100000)
    if not near(mpmath.mpf(exact.numerator) / exact.denominator, value, "1e-12"):
        raise ValueError("not a simple number")
    return exact


def _solve_value(q: Printed):
    last = plain_text(q.stem[-1:])
    with mpmath.workdps(40):
        if found := re.fullmatch(r"What is the slope of the curve at \\\(t = (-?\d+)\\\)\?", last):
            at = int(found[1])
            if q.stem[1]["type"] == "table":
                rows = {int(t): (int(p), int(r)) for t, p, r in q.stem[1]["rows"]}
                dx, dy = rows[at]
                return Fraction(dy, dx)
            x, y = _curve_of(q.stem[1]["tex"])
            return _rational(_slope(x, y, mpmath.mpf(at)))
        if found := re.fullmatch(
            r"What is the slope of the curve at the point "
            r"\\\(\\left\((-?\d+), (-?\d+)\\right\)\\\)\?",
            last,
        ):
            x, y = _curve_of(q.stem[1]["tex"])
            x0, y0 = int(found[1]), int(found[2])
            times = [
                t
                for t in range(-20, 21)
                if near(x(mpmath.mpf(t)), x0) and near(y(mpmath.mpf(t)), y0)
            ]
            (at,) = times
            return _rational(_slope(x, y, mpmath.mpf(at)))
        if found := re.fullmatch(
            r"For which \\\(t > 0\\\) is the slope of the curve equal to \\\((-?\d+)\\\)\?", last
        ):
            x, y = _curve_of(q.stem[1]["tex"])
            m = int(found[1])
            roots = []
            for start in ("0.3", "1.7", "4.1", "8.3", "12.9"):
                root = mpmath.findroot(lambda t: _slope(x, y, t) - m, mpmath.mpf(start))
                if root > mpmath.mpf("0.01") and not any(
                    near(root, other, "1e-9") for other in roots
                ):
                    roots.append(root)
            (root,) = roots
            return _rational(root)
        if last.startswith(r"At one value of \(t\) the quotient"):
            x, y = _curve_of(q.stem[1]["tex"])
            found_at = []
            for t in range(-12, 13):
                dx, dy = mpmath.diff(x, t), mpmath.diff(y, t)
                if abs(dy) < mpmath.mpf("1e-20") and abs(dx) > mpmath.mpf("1e-10"):
                    found_at.append(t)
            (at,) = found_at
            return Fraction(at)
        first = fit(
            r"A curve has \\\(\\frac\{dx\}\{dt\} = (.*)\\\) and "
            r"\\\(\\frac\{dy\}\{dt\} = (.*)\\\), and at \\\(t = (\d+)\\\) it passes through "
            r"\\\(\\left\((-?\d+), (-?\d+)\\right\)\\\)\.",
            plain_text(q.stem[:1]),
        )
        if last != r"The line tangent to the curve there is \(y = mx + b\). What is \(b\)?":
            raise ValueError("a question this does not know")
        dx, dy = mathread.read_expr(first[1]), mathread.read_expr(first[2])
        at, p, r = (int(first[i]) for i in (3, 4, 5))
        # The curve near that time, from its two rates, and the line through two of its points.
        h = mpmath.mpf("1e-20")
        px = mpmath.quad(lambda t: dx(t=t), [at, at + h])
        py = mpmath.quad(lambda t: dy(t=t), [at, at + h])
        return _rational(r - p * (py / px))


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium"),
        _which,
        _solve_which,
        est_seconds={"easy": 45, "medium": 80},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        _value,
        _solve_value,
        est_seconds={"easy": 40, "medium": 80, "hard": 100},
        author=AUTHOR,
    ),
]
