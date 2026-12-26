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

import itertools
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import (
    Draft,
    Printed,
    Reject,
    Template,
    math,
    plain_text,
)
from apcy.trainer.templates.bc._b549_draw import (
    ORDERS,
    offered,
    pi_times,
    placed,
    plain_squares,
    shown,
)
from apcy.trainer.templates.bc._b549_read import fit, near
from apcy.trainer.templates.bc._shared import drawn, tidy, typed, unprinted, work

SKILL = "bc-u9-parametric-arc-length"
AUTHOR = "sonnet-5.6"

WHICH = "Which integral is the length of"


def _inline(tex: str) -> dict:
    return {"type": "math-inline", "tex": tidy(tex)}


def _integral(a: int, b: int, inside: str) -> str:
    return rf"\int_{{{a}}}^{{{b}}} {inside}\,dt"


def _squares(first: str, second: str) -> str:
    return rf"\sqrt{{\left({first}\right)^{{2}} + \left({second}\right)^{{2}}}}"


def _one_and(second: str) -> str:
    return rf"\sqrt{{1 + \left({second}\right)^{{2}}}}"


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


def _readable(*integrals: str) -> None:
    """Refuse an integral that the engine cannot evaluate closely enough to compare."""
    for tex in integrals:
        try:
            mathread.read_expr(tidy(tex))()
        except mathread.ReadError as error:
            raise Reject("an integral cannot be evaluated closely") from error


def _unlike_key(key: str, others: list) -> None:
    """Refuse a wrong integral within 0.1% of the length: where one derivative is small beside
    the other, a slip in it barely moves the value, and no numerical check can tell the two."""
    length, *values = (mathread.read_expr(tidy(tex))() for tex in (key, *others))
    if any(abs(value - length) < abs(length) / 1000 for value in values):
        raise Reject("a wrong length nearly agrees")


def _spoiled(part: tuple) -> tuple[str, str] | None:
    """A wrong derivative of the part with what is said of it, where the part has one."""
    printed, derivative = part[0], part[1]
    if printed.startswith((r"\sin", r"\cos")):
        lost = derivative.lstrip("-")
        number = lost[: lost.index("\\")]
        return (
            derivative.replace(number, "", 1),
            f"The factor {number} from the inside of the function is missing.",
        )
    if printed.startswith(r"\sqrt"):
        return derivative.replace("{2", "{", 1), "The one half from the square root is missing."
    if printed.startswith("t^{2}"):
        return derivative.replace("2t", "t", 1), "The 2 from the square is missing."
    if printed.startswith("t^{3}"):
        return derivative.replace("3t^{2}", "t^{2}", 1), "The 3 from the cube is missing."
    return None


def _unlowered(part: tuple) -> tuple[str, str] | None:
    """The derivative of a power with the power left as it was."""
    printed, derivative = part[0], part[1]
    for power, kept in (("t^{2}", ("2t", "2t^{2}")), ("t^{3}", ("3t^{2}", "3t^{3}"))):
        if printed.startswith(power):
            return derivative.replace(*kept, 1), "The power is lowered by one in a derivative."
    return None


def _e_curve(rng: Random) -> Draft:
    """The coordinates are given: slips in the derivatives and in the root of their squares."""
    x, y = _part(rng), _part(rng)
    if x[0] == y[0]:
        raise Reject("one function twice")
    if not (_rises(x) or _rises(y)):
        raise Reject("the curve may go back over itself")
    a = rng.choice((0, 1, 2))
    b = a + rng.randint(1, 2)
    u, v = x[1], y[1]
    key = _integral(a, b, _squares(u, v))
    # One of two sums without squares: the two agree where both derivatives are positive.
    added = rng.choice(
        (
            (
                rf"\left({u} {'-' if v.startswith('-') else '+'} {v.removeprefix('-')}\right)",
                "The derivatives are added, not squared, added and rooted.",
            ),
            (
                rf"\left(\sqrt{{\left({u}\right)^{{2}}}} + \sqrt{{\left({v}\right)^{{2}}}}\right)",
                "The root of a sum is not the sum of the roots of its terms.",
            ),
        )
    )
    pool = [
        (_integral(a, b, added[0]), added[1], "sum-not-root"),
        (
            _integral(a, b, _squares(x[0], y[0])),
            "This squares the coordinates. Their derivatives are needed.",
            "no-derivative",
        ),
        (
            _integral(a, b, rf"\left(\left({u}\right)^{{2}} + \left({v}\right)^{{2}}\right)"),
            "The square root is missing.",
            "sum-not-root",
        ),
        (
            _integral(a, b, _one_and(v)),
            "This has 1 for the derivative of x, which is right only for a graph.",
            "no-derivative",
        ),
        (
            _integral(
                a,
                b,
                rf"\sqrt{{1 + \left({u}\right)^{{2}} + \left({v}\right)^{{2}}}}",
            ),
            "The 1 belongs to the formula for a graph. Here the two squares are the whole sum.",
            "sum-not-root",
        ),
    ]
    # Wrong derivatives singly and in pairs: with single slips only, the key would be the one
    # option that differs from every other in a single place.
    found = [
        [(None, "", None)]
        + [(*slip, trap) for slip, trap in ((_spoiled(part), "chain-factor"),) if slip]
        + [(*slip, None) for slip in (_unlowered(part),) if slip]
        for part in (x, y)
    ]
    for first, second in itertools.product(*found):
        if first[0] is None and second[0] is None:
            continue
        said = " ".join(row[1] for row in (first, second) if row[0])
        held = _squares(first[0] or u, second[0] or v)
        pool.append((_integral(a, b, held), said, first[2] or second[2]))
    # The likeness order twice: single and paired slips pull the key to the middle.
    wrong = placed(rng, key, pool, (*ORDERS, distract.sharing, distract.sharing))
    _readable(key, *(row[0] for row in wrong))
    _unlike_key(key, [row[0] for row in wrong])
    return offered(
        [
            "A curve is given by the parametric equations below.",
            shown(rf"x = {x[0]}, \quad y = {y[0]}"),
            rf"{WHICH} the curve for \({a} \le t \le {b}\)?",
        ],
        _inline(key),
        "Each coordinate is differentiated, then squared, and one root is taken of the sum.",
        [(_inline(tex), said, trap) for tex, said, trap in wrong],
        work("Differentiate each coordinate, square, add and take the root.", key),
    )


def _m_setup(rng: Random) -> Draft:
    """Two functions, each given as a coordinate or as a derivative. The options are the four
    ways to take them, so the question line alone says which is meant."""
    f, g = _part(rng), _part(rng)
    if f[0] == g[0]:
        raise Reject("one function twice")
    if not (_rises(f) or _rises(g)):
        raise Reject("the curve may go back over itself")
    a = rng.choice((0, 1, 2))
    b = a + rng.randint(1, 3)
    _apart(
        [lambda t, i=i, j=j: mpmath.hypot(f[i](t), g[j](t)) for i in (2, 3) for j in (2, 3)],
        a,
        b,
    )
    span = rf"for \({a} \le t \le {b}\)?"
    given = {
        (True, True): r"the curve \(x = f(t)\), \(y = g(t)\)",
        (False, False): r"the curve with \(\frac{dx}{dt} = f(t)\) and \(\frac{dy}{dt} = g(t)\)",
        (True, False): r"the curve with \(x = f(t)\) and \(\frac{dy}{dt} = g(t)\)",
        (False, True): r"the curve with \(\frac{dx}{dt} = f(t)\) and \(y = g(t)\)",
    }
    right = rng.choice(tuple(given))
    wrong, key = [], None
    for taken in given:  # whether f and g are differentiated
        tex = _integral(a, b, _squares(f[1 if taken[0] else 0], g[1 if taken[1] else 0]))
        if taken == right:
            key = tex
            continue
        said = []
        for name, coordinate, differentiated in zip("fg", right, taken):
            if coordinate and not differentiated:
                said.append(f"{name} is a coordinate, so it has to be differentiated.")
            if differentiated and not coordinate:
                said.append(f"{name} is already a derivative, so it is used as it is.")
        wrong.append((_inline(tex), " ".join(said), "no-derivative"))
    _readable(*(option["tex"] for option, _, _ in wrong), key)
    functions = rf"f(t) = {f[0]}, \quad g(t) = {g[0]}"
    return offered(
        ["Two functions are given below.", shown(functions), f"{WHICH} {given[right]} {span}"],
        _inline(key),
        "The two derivatives of the coordinates, squared, added and rooted.",
        wrong,
        work(
            "The length is the integral of the square root of the sum of the squares of the two "
            "derivatives.",
            key,
        ),
    )


CHOICE_FORMS = {"easy": (_e_curve,), "medium": (_m_setup,)}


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
            plain_squares(
                rf"\sqrt{{\left({m}\right)^{{2}} + \left({n}\right)^{{2}}}} \cdot {b - a} = {key}"
            ),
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
        (8, 15, 17),
        (6, 8, 10),
        (12, 5, 13),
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
    # Without the bars the integral is 0 or one quarter's worth, so that slip is named first.
    mistakes = [
        (
            Fraction(3 * a * (quarters % 2), 2),
            "The root is a size: it cannot be negative.",
            "lost-size",
        ),
        (Fraction(3 * a, 2), "That is one quarter turn only.", "lost-size"),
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
        identity=f"astroid {span}",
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
            asked_for = fit(WHICH + r" the curve (.*) for \\\((\d+) \\le t \\le (\d+)\\\)\?", last)
            what, a, b = asked_for[1], int(asked_for[2]), int(asked_for[3])
            x_of = r"\(x = f(t)\)"
            y_of = r"\(y = g(t)\)"
            dx = r"\(\frac{dx}{dt} = f(t)\)"
            dy = r"\(\frac{dy}{dt} = g(t)\)"
            kinds = {
                f"{x_of}, {y_of}": (True, True),
                f"with {dx} and {dy}": (False, False),
                f"with {x_of} and {dy}": (True, False),
                f"with {dx} and {y_of}": (False, True),
            }
            if what not in kinds:
                raise ValueError("a question this does not know")
            x, y = (
                h if coordinate else _climb(h, a, b, 2048)
                for h, coordinate in zip((f, g), kinds[what])
            )

            def point(t):
                return x(t), y(t)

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
            tex = content[0]["tex"]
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
