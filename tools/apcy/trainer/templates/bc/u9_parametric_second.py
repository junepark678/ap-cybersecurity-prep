r"""Variants for Calculus BC, ``bc-u9-parametric-second``: second derivatives of parametric curves.

``t1`` asks for d²y/dx² as a formula in t (medium) and for where a curve is concave up (hard).
Each form has four related curves whose answers are the options. ``t2`` asks for the number at
one time: from formulas or from dy/dx and dx/dt (easy), from formulas or a table (medium) and at
a point that has to be found first (hard). ``draw`` divides the derivative of dy/dx by dx/dt.

The solvers read only the printed curve. They take the second divided difference of y against x at
three neighbouring points of it.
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
from apcy.trainer.templates.bc._b549_draw import (
    offered,
    placed,
    plain_squares,
    shown,
)
from apcy.trainer.templates.bc._b549_read import fit, near
from apcy.trainer.templates.bc._shared import drawn, nonzero, tidy, typed, unprinted, work

SKILL = "bc-u9-parametric-second"
AUTHOR = "sonnet-5.6"

CURVE = "A curve is given by the parametric equations below."
ASKED = r"Which of these is \(\frac{d^{2}y}{dx^{2}}\) in terms of \(t\)?"
RULE = r"\(\frac{d^{2}y}{dx^{2}} = \frac{\frac{d}{dt}\left(\frac{dy}{dx}\right)}{dx/dt}\)."


def pair(x: str, y: str) -> str:
    return rf"x = {x}, \quad y = {y}"


# -- t1 --------------------------------------------------------------------------


def _power(coefficient: Fraction, power: int) -> str:
    """``coefficient * t^power``, with a negative power below the line."""
    if power >= 0:
        return mathwrite.term(coefficient, mathwrite.power("t", power) if power else "")
    top, bottom = abs(coefficient.numerator), coefficient.denominator
    below = mathwrite.power("t", -power)
    sign = "-" if coefficient < 0 else ""
    return rf"{sign}\frac{{{top}}}{{{mathwrite.term(bottom, below) if bottom > 1 else below}}}"


def _exponential(coefficient: int, rate: int) -> str:
    if not rate:
        return str(coefficient)
    return mathwrite.term(coefficient, f"e^{{{mathwrite.term(rate, 't')}}}")


DIVIDE_AGAIN = (
    r"This is \(\frac{d}{dt}\left(\frac{dy}{dx}\right)\). Divide it by \(\frac{dx}{dt}\)."
)
RATIO = (
    r"This is \(\frac{y''(t)}{x''(t)}\). Differentiate \(\frac{dy}{dx}\) with respect to t, "
    r"then divide by \(\frac{dx}{dt}\)."
)
OVER_SQUARE = (
    r"This divides \(y''(t)\) by \(\left(\frac{dx}{dt}\right)^{2}\), which leaves out the term "
    r"with \(x''(t)\)."
)
FIRST = r"This is \(\frac{dy}{dx}\). It has to be differentiated once more."
ONCE = r"This divides \(\frac{dy}{dx}\) by \(\frac{dx}{dt}\) without differentiating it first."


def _from_slips(rng: Random, x: str, y: str, key: str, slips: list) -> Draft:
    """The key and three slips in the way to it, ``(formula, feedback, trap)``."""
    tidy(key)
    pool = [row for row in slips if row[0] != key and not mathwrite.faults(row[0])]
    return offered(
        [CURVE, shown(pair(x, y)), ASKED],
        key,
        "Differentiate dy/dx with respect to t, then divide by dx/dt.",
        placed(rng, key, pool),
        [RULE, shown(rf"\frac{{d^{{2}}y}}{{dx^{{2}}}} = {key}")],
    )


def _m_powers(rng: Random) -> Draft:
    """x = t^2 or t^3 and y = t^m."""
    k, m = rng.choice((2, 3)), rng.randint(4, 15)
    if m in (k, 2 * k):
        raise Reject("a second derivative of 0, or a number")
    first = Fraction(m, k)
    key = _power(first * (m - k) / k, m - 2 * k)
    slips = [
        (_power(first * (m - k), m - k - 1), DIVIDE_AGAIN, "not-divided"),
        (_power(Fraction(m * (m - 1), k * (k - 1)), m - k), RATIO, "second-ratio"),
        (_power(Fraction(m * (m - 1), k * k), m - 2 * k), OVER_SQUARE, "second-ratio"),
        (_power(first, m - k), FIRST, "not-divided"),
        (_power(first / k, m - 2 * k + 1), ONCE, "not-divided"),
        (
            _power(first * (m - k) / (k * k), m - 3 * k + 1),
            r"This divides by \(\frac{dx}{dt}\) once more than the rule does.",
            "not-divided",
        ),
        (
            _power(Fraction(m * (m - 1), k**3), m - 3 * k + 1),
            r"This divides \(y''(t)\) by \(\left(\frac{dx}{dt}\right)^{3}\): the quotient rule "
            r"needs both of its terms.",
            "second-ratio",
        ),
        (
            _power(first * (m - k) * k, m + k - 2 - k),
            r"This multiplies by \(\frac{dx}{dt}\) where it should divide.",
            "not-divided",
        ),
    ]
    return _from_slips(rng, f"t^{{{k}}}", f"t^{{{m}}}", key, slips)


def _m_exponentials(rng: Random) -> Draft:
    """x = e^t or e^-t and y = e^mt."""
    s = rng.choice((1, -1))
    m = rng.choice((-8, -7, -6, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7, 8, 9))
    value = m * (m - s)
    if not value or m == 2 * s:
        raise Reject("a second derivative that is a number")
    key = _exponential(value, m - 2 * s)
    signed = r"A sign from \(\frac{dx}{dt}\) is lost."
    slips = [
        (_exponential(s * value, m - s), DIVIDE_AGAIN, "not-divided"),
        (_exponential(-value, m - 2 * s), signed, None),
        (_exponential(m * m, m - s), RATIO, "second-ratio"),
        (_exponential(m * m, m - 2 * s), OVER_SQUARE, "second-ratio"),
        (_exponential(s * m, m - s), FIRST, "not-divided"),
        (_exponential(m, m - 2 * s), ONCE, "not-divided"),
        (
            _exponential(value, m),
            r"This multiplies by \(\frac{dx}{dt}\) where it should divide.",
            "not-divided",
        ),
    ]
    x = "e^{t}" if s > 0 else "e^{-t}"
    return _from_slips(rng, x, f"e^{{{mathwrite.term(m, 't')}}}", key, slips)


def _h_concave(rng: Random) -> Draft:
    """dy/dx is zero at 0 and at 2p, and dx/dt is of one sign or changes it once."""
    p, q = rng.sample(range(1, 13), 2)
    scale = rng.choice((1, 2, 3))
    slope = mathwrite.polynomial({2: scale, 1: -2 * scale * p}, "t")
    low, high = min(p, q), max(p, q)
    outside = rf"t < {low} \text{{ or }} t > {high}"
    between = rf"{low} < t < {high}"
    after, before = rf"t > {p}", rf"t < {p}"
    rising = rf"t < 0 \text{{ or }} t > {2 * p}"
    falling = rf"0 < t < {2 * p}"
    kind = rng.choice(("plus", "minus", "exp", "negative exp"))
    rate, key, other = {
        "plus": (mathwrite.shift("t", q), outside, between),
        "minus": (f"{q} - t", between, outside),
        "exp": (r"e^{t}", after, before),
        "negative exp": (r"-e^{t}", before, after),
    }[kind]
    level = (
        r"This is where \(\frac{dy}{dx}\) is positive or negative. Concavity takes "
        r"\(\frac{d^{2}y}{dx^{2}}\)."
    )
    slips = [
        (other, r"This is where the curve is concave down: check the sign of dx/dt.", "sign-of-dx"),
        (rising, level, None),
        (falling, level, None),
    ]
    zero = (
        rf"\({2 * p}\) is where \(\frac{{dy}}{{dx}}\) is 0 again. Concavity changes where the "
        rf"derivative of \(\frac{{dy}}{{dx}}\) is 0, at \(t = {p}\)."
    )
    slips += [(rf"t > {2 * p}", zero, None), (rf"t < {2 * p}", zero, None)]
    if kind in ("plus", "minus"):
        ignored = r"This looks only at the top and leaves out the sign of \(\frac{dx}{dt}\)."
        slips += [(after, ignored, "sign-of-dx"), (before, ignored, "sign-of-dx")]
    return offered(
        [
            r"A curve \(x = x(t)\), \(y = y(t)\) has the derivatives below.",
            shown(rf"\frac{{dy}}{{dx}} = {slope}, \quad \frac{{dx}}{{dt}} = {rate}"),
            "For which values of t is the curve concave up?",
        ],
        key,
        "The sign of the quotient, including the sign of dx/dt.",
        placed(rng, key, slips),
        [
            RULE + " The curve is concave up where this is positive.",
            shown(
                rf"\frac{{d^{{2}}y}}{{dx^{{2}}}} = \frac{{{2 * scale}"
                rf"\left({mathwrite.shift('t', p)}\right)}}{{{rate}}} > 0: \quad {key}"
            ),
        ],
    )


CHOICE_FORMS = {"medium": (_m_powers, _m_exponentials), "hard": (_h_concave,)}


def _which(rng: Random, level: str) -> Draft:
    return drawn(CHOICE_FORMS[level], rng, level)


# -- t2 --------------------------------------------------------------------------

SECOND_OVER = (
    r"This is \(\frac{y''(t)}{x''(t)}\). Differentiate \(\frac{dy}{dx}\) and divide by "
    r"\(\frac{dx}{dt}\)."
)
NOT_DIVIDED = r"This is the derivative with respect to t. Divide once more by \(\frac{dx}{dt}\)."
Y_SECOND = r"This is \(y''(t)\). Divide by \(\frac{dx}{dt}\) twice."


def _ask(a) -> str:
    return rf"What is \(\frac{{d^{{2}}y}}{{dx^{{2}}}}\) at \(t = {a}\)?"


def _e_linear(rng: Random) -> Draft:
    m, c = rng.choice((2, 3, 4, 5, -2, -3)), rng.randint(-7, 7)
    p, q = nonzero(rng, -4, 4), nonzero(rng, -6, 6)
    a = nonzero(rng, -4, 4)
    x = mathwrite.polynomial({1: m, 0: c}, "t")
    y = mathwrite.polynomial({3: p, 2: q}, "t")
    second = 6 * p * a + 2 * q
    if not second:
        raise Reject("flat")
    key = Fraction(second, m * m)
    mistakes = [
        (second, Y_SECOND, "not-divided"),
        (Fraction(second, m), NOT_DIVIDED, "not-divided"),
        (Fraction(3 * p * a * a + 2 * q * a, m), r"This is \(\frac{dy}{dx}\).", "not-divided"),
    ]
    return typed(
        [CURVE, math(pair(x, y), display=True), _ask(a)],
        key,
        [row for row in mistakes if row[0] != key],
        work(RULE, rf"\frac{{{second}}}{{{m}^{{2}}}} = {mathwrite.number(key)}"),
        identity=f"linear {x} {y} {a}",
    )


def _e_given(rng: Random) -> Draft:
    """dy/dx and dx/dt are given."""
    p, q = nonzero(rng, -5, 5), nonzero(rng, -7, 7)
    m, n = rng.randint(1, 5), nonzero(rng, -7, 7)
    a = rng.randint(1, 5)
    slope = mathwrite.polynomial({2: p, 1: q}, "t")
    rate = mathwrite.polynomial({1: m, 0: n}, "t")
    top, bottom = 2 * p * a + q, m * a + n
    if not top or not bottom:
        raise Reject("zero")
    key = Fraction(top, bottom)
    mistakes = [
        (top, NOT_DIVIDED, "not-divided"),
        (top * bottom, r"Divide by \(\frac{dx}{dt}\), do not multiply.", "not-divided"),
        (Fraction(top, m), r"This divides by \(\frac{d^{2}x}{dt^{2}}\).", "second-ratio"),
    ]
    return typed(
        [
            r"A curve \(x = x(t)\), \(y = y(t)\) has the derivatives below.",
            math(rf"\frac{{dy}}{{dx}} = {slope}, \quad \frac{{dx}}{{dt}} = {rate}", display=True),
            _ask(a),
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(RULE, rf"\frac{{{top}}}{{{bottom}}} = {mathwrite.number(key)}"),
        identity=f"given {slope} {rate} {a}",
    )


def _m_square(rng: Random) -> Draft:
    c, p, q = rng.randint(-6, 6), nonzero(rng, -3, 3), nonzero(rng, -7, 7)
    a = nonzero(rng, -3, 3)
    x = mathwrite.polynomial({2: 1, 0: c}, "t")
    y = mathwrite.polynomial({3: p, 1: q}, "t")
    first, second = 3 * p * a * a + q, 6 * p * a
    key = Fraction(second * 2 * a - first * 2, (2 * a) ** 3)
    if not key:
        raise Reject("flat")
    mistakes = [
        (Fraction(second, 2), SECOND_OVER, "second-ratio"),
        (key * 2 * a, NOT_DIVIDED, "not-divided"),
        (Fraction(second, 4 * a * a), "The quotient rule needs both of its terms.", "second-ratio"),
    ]
    return typed(
        [CURVE, math(pair(x, y), display=True), _ask(a)],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            RULE,
            rf"\frac{{dy}}{{dx}} = \frac{{{mathwrite.polynomial({2: 3 * p, 0: q}, 't')}}}{{2t}}, "
            rf"\quad \frac{{d^{{2}}y}}{{dx^{{2}}}} = {mathwrite.number(key)}",
        ),
        identity=f"square {x} {y} {a}",
    )


def _m_table(rng: Random) -> Draft:
    rows = {t: [nonzero(rng, -6, 6) for _ in range(4)] for t in (1, 2, 3)}
    a = rng.choice((1, 2, 3))
    dx, dy, ddx, ddy = rows[a]
    key = Fraction(ddy * dx - dy * ddx, dx**3)
    if not key:
        raise Reject("flat")
    mistakes = [
        (Fraction(ddy, ddx), SECOND_OVER, "second-ratio"),
        (Fraction(ddy * dx - dy * ddx, dx**2), NOT_DIVIDED, "not-divided"),
        (Fraction(ddy, dx * dx), "The quotient rule needs both of its terms.", "second-ratio"),
    ]
    cells = [[str(t), *map(str, row)] for t, row in rows.items()]
    return typed(
        [
            "A curve has x and y as functions of t. The table gives values of their derivatives.",
            table((r"\(t\)", r"\(x'(t)\)", r"\(y'(t)\)", r"\(x''(t)\)", r"\(y''(t)\)"), cells),
            _ask(a),
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Apply the quotient rule to y'/x', then divide by x'.",
            plain_squares(
                rf"\frac{{\left({ddy}\right)\left({dx}\right) "
                rf"- \left({dy}\right)\left({ddx}\right)}}"
                rf"{{\left({dx}\right)^{{3}}}} = {mathwrite.number(key)}"
            ),
        ),
        identity=f"table {rows} {a}",
    )


def _h_level(rng: Random) -> Draft:
    """At the horizontal tangent the second derivative is y'' / x'^2."""
    k, p = rng.randint(1, 9), nonzero(rng, -4, 4)
    scale = rng.choice((1, 2, 3, -1, -2))
    x = mathwrite.polynomial({3: 1, 1: k}, "t")
    y = mathwrite.polynomial({2: scale, 1: -2 * scale * p}, "t")
    speed = 3 * p * p + k
    if speed > 10:
        raise Reject("an answer too small to type")
    key = Fraction(2 * scale, speed * speed)
    mistakes = [
        (2 * scale, Y_SECOND, "not-divided"),
        (Fraction(2 * scale, speed), NOT_DIVIDED, "not-divided"),
        (Fraction(2 * scale, 6 * p), SECOND_OVER, "second-ratio"),
    ]
    return typed(
        [
            CURVE,
            math(pair(x, y), display=True),
            r"What is \(\frac{d^{2}y}{dx^{2}}\) at the point where the tangent line is horizontal?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "The tangent is horizontal where dy/dt is 0, and there only one term of the quotient "
            "rule is left.",
            rf"t = {p}, \quad \frac{{{2 * scale}}}{{{speed}^{{2}}}} = {mathwrite.number(key)}",
        ),
        identity=f"level {x} {y}",
    )


def _h_place(rng: Random) -> Draft:
    """The t of a printed x is found first."""
    k, a = rng.randint(1, 6), nonzero(rng, -3, 3)
    p, q = nonzero(rng, -5, 5), nonzero(rng, -7, 7)
    x = mathwrite.polynomial({3: 1, 1: k}, "t")
    slope = mathwrite.polynomial({2: p, 1: q}, "t")
    where = a**3 + k * a
    top, rate = 2 * p * a + q, 3 * a * a + k
    if not top or where == a:
        raise Reject("flat or too plain")
    key = Fraction(top, rate)
    at_x = 3 * where * where + k
    mistakes = [
        (top, NOT_DIVIDED, "not-divided"),
        (Fraction(2 * p * where + q, at_x), "This puts the x-coordinate for t.", "wrong-point"),
        (Fraction(top, 6 * a), r"This divides by \(\frac{d^{2}x}{dt^{2}}\).", "second-ratio"),
    ]
    return typed(
        [
            rf"A curve has \(x = {x}\) and \(\frac{{dy}}{{dx}} = {slope}\).",
            rf"What is \(\frac{{d^{{2}}y}}{{dx^{{2}}}}\) at the point where \(x = {where}\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            rf"\(x = {where}\) at \(t = {a}\), and \(x\) rises, so there is no other. " + RULE,
            rf"\frac{{{top}}}{{{rate}}} = {mathwrite.number(key)}",
        ),
        identity=f"place {x} {slope} {a}",
    )


VALUE_FORMS = {
    "easy": (_e_linear, _e_given),
    "medium": (_m_square, _m_table),
    "hard": (_h_level, _h_place),
}


def _value(rng: Random, level: str) -> Draft:
    return drawn([unprinted(family) for family in VALUE_FORMS[level]], rng, level)


# -- solving from the printed question ------------------------------------------


def _of_t(tex: str):
    expr = mathread.read_expr(tex)
    return lambda t: expr(t=t) if expr.variables else expr()


def _second(x, y, t) -> mpmath.mpf:
    """The second divided difference of y against x around t."""
    h = mpmath.mpf("1e-15")
    xs, ys = [x(t - h), x(t), x(t + h)], [y(t - h), y(t), y(t + h)]
    first = (ys[1] - ys[0]) / (xs[1] - xs[0])
    second = (ys[2] - ys[1]) / (xs[2] - xs[1])
    return 2 * (second - first) / (xs[2] - xs[0])


def _from_slope(slope, rate, t) -> mpmath.mpf:
    """The change of dy/dx against the change of x, x being the integral of its rate."""
    h = mpmath.mpf("1e-15")
    return (slope(t + h) - slope(t - h)) / mpmath.quad(rate, [t - h, t + h])


def _derivatives(tex: str) -> tuple:
    found = fit(r"\\frac\{dy\}\{dx\} = (.*), \\quad \\frac\{dx\}\{dt\} = (.*)", tex)
    return _of_t(found[1]), _of_t(found[2])


def _curve_of(tex: str) -> tuple:
    found = fit(r"x = (.*), \\quad y = (.*)", tex)
    return _of_t(found[1]), _of_t(found[2])


def _solve_which(q: Printed) -> list[str]:
    stem = q.stem
    found = []
    with mpmath.workdps(60):
        lead = plain_text(stem[:1])
        if lead == CURVE:
            if plain_text(stem[2:]) != ASKED:
                raise ValueError("a question this does not know")
            x, y = _curve_of(stem[1]["tex"])
            points = [mpmath.mpf(p) for p in ("0.7", "1.3", "2.1")]
            truths = [_second(x, y, t) for t in points]
            for identifier, content in q.options:
                option = _of_t(content[0]["tex"])
                if all(near(option(t), v, "1e-12") for t, v in zip(points, truths)):
                    found.append(identifier)
            return found
        if (
            lead != r"A curve \(x = x(t)\), \(y = y(t)\) has the derivatives below."
            or plain_text(stem[2:]) != "For which values of t is the curve concave up?"
        ):
            raise ValueError("a question this does not know")
        slope, rate = _derivatives(stem[1]["tex"])
        places = [mpmath.mpf(n) + mpmath.mpf("0.5") for n in range(-3, 16)]
        truths = [_from_slope(slope, rate, t) > 0 for t in places]
        for identifier, content in q.options:
            member = _interval(content[0]["tex"])
            if all(member(t) == v for t, v in zip(places, truths)):
                found.append(identifier)
    return found


def _interval(tex: str):
    if found := re.fullmatch(r"t < (\d+) \\text\{ or \} t > (\d+)", tex):
        return lambda t: t < int(found[1]) or t > int(found[2])
    if found := re.fullmatch(r"(\d+) < t < (\d+)", tex):
        return lambda t: int(found[1]) < t < int(found[2])
    found = fit(r"t ([<>]) (\d+)", tex)
    return lambda t: t > int(found[2]) if found[1] == ">" else t < int(found[2])


def _rational(value) -> Fraction:
    exact = Fraction(mpmath.nstr(value, 30)).limit_denominator(100000)
    if not near(mpmath.mpf(exact.numerator) / exact.denominator, value, "1e-10"):
        raise ValueError(f"not a simple number: {value}")
    return exact


def _solve_value(q: Printed):
    stem = q.stem
    lead, last = plain_text(stem[:1]), plain_text(stem[-1:])
    with mpmath.workdps(60):
        if found := re.fullmatch(
            r"What is \\\(\\frac\{d\^\{2\}y\}\{dx\^\{2\}\}\\\) at \\\(t = (-?\d+)\\\)\?", last
        ):
            at = int(found[1])
            if stem[1]["type"] == "table":
                rows = {int(r[0]): [int(v) for v in r[1:]] for r in stem[1]["rows"]}
                dx, dy, ddx, ddy = rows[at]
                # The parabolas with these first and second derivatives.
                return _rational(
                    _second(
                        lambda t: dx * (t - at) + ddx * (t - at) ** 2 / 2,
                        lambda t: dy * (t - at) + ddy * (t - at) ** 2 / 2,
                        mpmath.mpf(at),
                    )
                )
            if lead == CURVE:
                return _rational(_second(*_curve_of(stem[1]["tex"]), mpmath.mpf(at)))
            return _rational(_from_slope(*_derivatives(stem[1]["tex"]), mpmath.mpf(at)))
        if last == (
            r"What is \(\frac{d^{2}y}{dx^{2}}\) at the point where the tangent line is horizontal?"
        ):
            x, y = _curve_of(stem[1]["tex"])
            turn = mpmath.findroot(lambda t: mpmath.diff(y, t), mpmath.mpf("0.3"))
            return _rational(_second(x, y, mpmath.mpf(int(mpmath.nint(turn)))))
        where = int(
            fit(
                r"What is \\\(\\frac\{d\^\{2\}y\}\{dx\^\{2\}\}\\\) at the point where "
                r"\\\(x = (-?\d+)\\\)\?",
                last,
            )[1]
        )
        given = fit(r"A curve has \\\(x = (.*)\\\) and \\\(\\frac\{dy\}\{dx\} = (.*)\\\)\.", lead)
        x, slope = _of_t(given[1]), _of_t(given[2])
        (at,) = [t for t in range(-12, 13) if near(x(mpmath.mpf(t)), where)]
        h = mpmath.mpf("1e-15")
        return _rational((slope(at + h) - slope(at - h)) / (x(at + h) - x(at - h)))


TEMPLATES = [
    Template(
        "t1",
        1,
        ("medium", "hard"),
        _which,
        _solve_which,
        est_seconds={"medium": 90, "hard": 110},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        _value,
        _solve_value,
        est_seconds={"easy": 50, "medium": 90, "hard": 120},
        author=AUTHOR,
    ),
]
