r"""Variants for Calculus BC, ``bc-u9-planar-motion``: a point moving in the plane.

``t1`` asks which way a particle is moving at a time (easy) and which expression gives a distance
(medium): the total distance or the distance from start to end, from a velocity or from a
position. Four related questions share their answers. ``t2`` asks for a number: a speed (easy), a
coordinate, a speed from an acceleration or the time at rest (medium), and a least speed or a
distance over a path that turns back (hard). ``draw`` uses the formulas of motion.

The solvers read only the printed question. They differentiate and integrate numerically, take the
length of a path as that of a polyline through many of its points, and search for the least speed.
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
)
from apcy.trainer.templates.bc._b549_draw import (
    Asked,
    asked,
    plain_squares,
    shown,
    vector,
)
from apcy.trainer.templates.bc._b549_read import fit, near
from apcy.trainer.templates.bc._b549_read import vector as components
from apcy.trainer.templates.bc._shared import drawn, nonzero, tidy, typed, unprinted, work

SKILL = "bc-u9-planar-motion"
AUTHOR = "sonnet-5.6"

PLANE = "A particle moves in the xy-plane"

# -- t1 --------------------------------------------------------------------------

HEADINGS = (
    (1, 1, "It is moving to the right and up."),
    (1, -1, "It is moving to the right and down."),
    (-1, 1, "It is moving to the left and up."),
    (-1, -1, "It is moving to the left and down."),
)


def _factored(rng: Random) -> dict:
    """A quadratic with two positive zeros, as ``{power: coefficient}``."""
    p, q = rng.sample(range(1, 10), 2)
    sign = rng.choice((1, -1))
    return {2: sign, 1: -sign * (p + q), 0: sign * p * q}


def _value(poly: dict, t) -> int:
    return sum(c * t**p for p, c in poly.items())


def _e_heading(rng: Random) -> Draft:
    """Four times of one velocity, one for each pair of signs."""
    f, g = _factored(rng), _factored(rng)
    by_sign: dict = {}
    for t in range(0, 12):
        u, w = _value(f, t), _value(g, t)
        if u and w:
            by_sign.setdefault((1 if u > 0 else -1, 1 if w > 0 else -1), []).append(t)
    if len(by_sign) != 4:
        raise Reject("a pair of signs does not occur")
    first, second = (tidy(mathwrite.polynomial(p, "t")) for p in (f, g))
    rows = []
    for sign_x, sign_y, sentence in HEADINGS:
        t = rng.choice(by_sign[sign_x, sign_y])
        rows.append(
            Asked(
                [
                    PLANE + " with the velocity below.",
                    shown(rf"v(t) = {vector(first, second)}"),
                    rf"Which describes its motion at \(t = {t}\)?",
                ],
                {"type": "paragraph", "text": sentence},
                "One of the two components has the other sign at this time.",
                "components",
                [
                    {
                        "type": "paragraph",
                        "text": "The sign of the first component gives right or left, and the sign "
                        "of the second gives up or down.",
                    },
                    shown(rf"v({t}) = {vector(str(_value(f, t)), str(_value(g, t)))}"),
                ],
            )
        )
    return asked(
        rng,
        rng.sample(rows, len(rows)),
        "The signs of the two velocity components give the direction.",
    )


def _path_part(rng: Random) -> tuple:
    """A function of t and its derivative as TeX, the function written out at a number, and both
    as numbers."""
    kind = rng.choice(("square", "cube", "sin", "cos", "ln", "root"))
    k = rng.randint(2, 6)
    if kind == "square":
        return (
            f"t^{{2}} + {k}t",
            f"2t + {k}",
            lambda n: f"{n}^{{2}} + {k} \\cdot {n}",
            lambda t: t * t + k * t,
            lambda t: 2 * t + k,
        )
    if kind == "cube":
        return (
            f"t^{{3}} - {k}t",
            f"3t^{{2}} - {k}",
            lambda n: f"{n}^{{3}} - {k} \\cdot {n}",
            lambda t: t**3 - k * t,
            lambda t: 3 * t * t - k,
        )
    if kind == "sin":
        return (
            rf"\sin {k}t",
            rf"{k}\cos {k}t",
            lambda n: rf"\sin {k * n}",
            lambda t: mpmath.sin(k * t),
            lambda t: k * mpmath.cos(k * t),
        )
    if kind == "cos":
        return (
            rf"\cos {k}t",
            rf"-{k}\sin {k}t",
            lambda n: rf"\cos {k * n}",
            lambda t: mpmath.cos(k * t),
            lambda t: -k * mpmath.sin(k * t),
        )
    if kind == "ln":
        return (
            rf"\ln\left(t + {k}\right)",
            rf"\frac{{1}}{{t + {k}}}",
            lambda n: rf"\ln {n + k}",
            lambda t: mpmath.log(t + k),
            lambda t: 1 / mpmath.mpf(t + k),
        )
    return (
        rf"\sqrt{{t + {k}}}",
        rf"\frac{{1}}{{2\sqrt{{t + {k}}}}}",
        lambda n: rf"\sqrt{{{n + k}}}",
        lambda t: mpmath.sqrt(t + k),
        lambda t: 1 / (2 * mpmath.sqrt(t + k)),
    )


def _apart(f: tuple, g: tuple, a: int, b: int) -> None:
    """Refuse a path that turns so little that two of the four distances nearly agree."""
    values = []
    with mpmath.workdps(12):
        for i in (3, 4):
            u, w = f[i], g[i]
            values.append(mpmath.quad(lambda t: mpmath.hypot(u(t), w(t)), [a, b], maxdegree=5))
        totals = [mpmath.quad(h[3], [a, b], maxdegree=5) for h in (f, g)]
        values.append(mpmath.hypot(*totals))
        values.append(mpmath.hypot(*(h[3](b) - h[3](a) for h in (f, g))))
        for n, first in enumerate(values):
            for second in values[n + 1 :]:
                if abs(first - second) < mpmath.mpf("0.03") * max(first, second):
                    raise Reject("two of the distances nearly agree")


QUANTITIES = (
    "the total distance the particle travels",
    "the distance between the points where the particle starts and ends",
)


def _integral(a: int, b: int, inside: str) -> str:
    return rf"\int_{{{a}}}^{{{b}}} {inside}\,dt"


def _squares(first: str, second: str) -> str:
    return rf"\sqrt{{\left({first}\right)^{{2}} + \left({second}\right)^{{2}}}}"


def _change(end: str, start: str) -> str:
    """``end - start``, with brackets only where the start is more than one term."""
    several = start.startswith("-") or " + " in start or " - " in start
    return rf"{end} - \left({start}\right)" if several else f"{end} - {start}"


def _m_distance(rng: Random) -> Draft:
    """A distance from a velocity or a position: which was given, and which distance."""
    f, g = _path_part(rng), _path_part(rng)
    if f[0] == g[0]:
        raise Reject("one function twice")
    a = rng.choice((0, 1, 2))
    b = a + rng.randint(1, 2)
    _apart(f, g, a, b)
    moved = [_change(part[2](b), part[2](a)) for part in (f, g)]
    options = {
        ("velocity", 0): _integral(a, b, _squares(f[0], g[0])),
        ("velocity", 1): _squares(_integral(a, b, f[0]), _integral(a, b, g[0])),
        ("position", 0): _integral(a, b, _squares(f[1], g[1])),
        ("position", 1): _squares(*moved),
    }
    said = {
        ("velocity", 0): "This is the total distance when the pair is the velocity.",
        ("velocity", 1): "This is the distance from start to end when the pair is the velocity.",
        ("position", 0): "This is the total distance when the pair is the position.",
        ("position", 1): "This is the distance from start to end when the pair is the position.",
    }
    # An option is now a formula alone, so the engine compares the four by value.
    for answer in options.values():
        try:
            mathread.read_expr(tidy(answer))()
        except mathread.ReadError as error:
            raise Reject("an integral cannot be evaluated closely") from error
    rows = []
    for (given, which), answer in options.items():
        rows.append(
            Asked(
                [
                    rf"{PLANE} for \({a} \le t \le {b}\). Its {given} at time \(t\) is below.",
                    shown(vector(f[0], g[0])),
                    f"Which expression is {QUANTITIES[which]}?",
                ],
                {"type": "math-inline", "tex": tidy(answer)},
                said[given, which],
                "wrong-level" if given == "position" else "displacement",
                work(
                    "Total distance is the integral of the speed. From start to end, only the two "
                    "positions count.",
                    answer,
                ),
            )
        )
    return asked(rng, rows, "What is given decides what has to be differentiated or integrated.")


CHOICE_FORMS = {"easy": (_e_heading,), "medium": (_m_distance,)}


def _which(rng: Random, level: str) -> Draft:
    return drawn(CHOICE_FORMS[level], rng, level)


# -- t2 --------------------------------------------------------------------------

TRIPLES = ((3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15), (7, 24, 25))


def _triple(rng: Random) -> tuple[int, int, int]:
    p, q, h = rng.choice(TRIPLES)
    if rng.random() < 0.5:
        p, q = q, p
    return p * rng.choice((1, -1)), q * rng.choice((1, -1)), h


def _speed_typed(stem: list, p: int, q: int, h: int, shown_line: str, identity: str) -> Draft:
    mistakes = [
        (p + q, "The components are not added. Square, add and take the root.", "components"),
        (abs(p) + abs(q), "The sizes of the components are not added.", "components"),
        (h * h, "The square root is still to be taken.", "components"),
        (abs(p), "This is one component only.", "components"),
    ]
    return typed(
        stem,
        h,
        [row for row in mistakes if row[0] != h],
        work("The speed is the length of the velocity vector.", shown_line),
        identity=identity,
    )


def _e_speed_velocity(rng: Random) -> Draft:
    p, q, h = _triple(rng)
    a, m, n = rng.randint(1, 4), nonzero(rng, -5, 5), nonzero(rng, -3, 3)
    first = mathwrite.polynomial({1: m, 0: p - m * a}, "t")
    second = mathwrite.polynomial({2: n, 0: q - n * a * a}, "t")
    if rng.random() < 0.5:
        first, second = second, first
        p, q = q, p
    return _speed_typed(
        [
            PLANE + " with the velocity below.",
            math(rf"v(t) = {vector(first, second)}", display=True),
            rf"What is the speed of the particle at \(t = {a}\)?",
        ],
        p,
        q,
        h,
        plain_squares(rf"\sqrt{{\left({p}\right)^{{2}} + \left({q}\right)^{{2}}}} = {h}"),
        f"speed velocity {first} {second} {a}",
    )


def _e_speed_position(rng: Random) -> Draft:
    p, q, h = _triple(rng)
    a = rng.randint(1, 3)
    b, c = nonzero(rng, -3, 3), nonzero(rng, -5, 5)
    first = mathwrite.polynomial({2: b, 1: p - 2 * b * a}, "t")
    second = mathwrite.polynomial({3: 1, 1: q - 3 * a * a, 0: c}, "t")
    return _speed_typed(
        [
            PLANE + " and is at the point below at time t.",
            math(vector(tidy(first), tidy(second)), display=True),
            rf"What is its speed at \(t = {a}\)?",
        ],
        p,
        q,
        h,
        plain_squares(rf"\sqrt{{\left({p}\right)^{{2}} + \left({q}\right)^{{2}}}} = {h}"),
        f"speed position {first} {second} {a}",
    )


def _m_coordinate(rng: Random) -> Draft:
    p, q = nonzero(rng, -3, 3), nonzero(rng, -6, 6)
    r, s = nonzero(rng, -3, 3), nonzero(rng, -6, 6)
    x0, y0 = nonzero(rng, -9, 9), nonzero(rng, -9, 9)
    a, i = rng.randint(1, 4), rng.randrange(2)
    first = mathwrite.polynomial({2: 3 * p, 0: q}, "t")
    second = mathwrite.polynomial({1: 2 * r, 0: s}, "t")
    moved = (p * a**3 + q * a, r * a * a + s * a)
    start = (x0, y0)
    key = start[i] + moved[i]
    name = "xy"[i]
    rate = (3 * p * a * a + q, 2 * r * a + s)
    mistakes = [
        (moved[i], "The starting position was left out.", "wrong-level"),
        (start[1 - i] + moved[i], "This starts from the other coordinate.", "components"),
        (start[1 - i] + moved[1 - i], "This is the other coordinate.", "components"),
        (
            start[i] + rate[i],
            "The velocity at the end is not the change in position.",
            "wrong-level",
        ),
    ]
    return typed(
        [
            rf"{PLANE} with velocity \(v(t) = {vector(first, second)}\). At \(t = 0\) it is at "
            rf"\(\left({x0}, {y0}\right)\).",
            rf"What is its {name}-coordinate at \(t = {a}\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Add the integral of that velocity component to the starting value.",
            rf"{name}({a}) = {start[i]} + \int_{{0}}^{{{a}}} "
            rf"\left({(first, second)[i]}\right)\,dt = {key}",
        ),
        identity=f"coordinate {first} {second} {x0} {y0} {a} {i}",
    )


def _m_accelerated(rng: Random) -> Draft:
    p, q, h = _triple(rng)
    a = rng.randint(1, 3)
    m, n = nonzero(rng, -4, 4), nonzero(rng, -3, 3)
    u0, w0 = p - m * a, q - n * a * a
    if not u0 or not w0:
        raise Reject("an initial component of 0")
    accel = vector(str(m), mathwrite.polynomial({1: 2 * n}, "t"))
    mistakes = [
        (p + q, "The components are not added. Square, add and take the root.", "components"),
        (h * h, "The square root is still to be taken.", "components"),
    ]
    lone = (m * a) ** 2 + (n * a * a) ** 2
    root = mpmath.sqrt(lone)
    if root == int(root):
        mistakes.append((int(root), "The initial velocity was left out.", "wrong-level"))
    mistakes.append((abs(p), "This is one component only.", "components"))
    return typed(
        [
            rf"{PLANE} with acceleration \(a(t) = {accel}\), and its velocity at \(t = 0\) is "
            rf"\({vector(str(u0), str(w0))}\).",
            rf"What is its speed at \(t = {a}\)?",
        ],
        h,
        [row for row in mistakes if row[0] != h],
        work(
            "Integrate the acceleration, add the initial velocity and take the length.",
            plain_squares(
                rf"v({a}) = {vector(str(p), str(q))}, \quad \sqrt{{\left({p}\right)^{{2}} + "
                rf"\left({q}\right)^{{2}}}} = {h}"
            ),
        ),
        identity=f"accelerated {m} {n} {u0} {w0} {a}",
    )


def _m_rest(rng: Random) -> Draft:
    """x' and y' share one zero."""
    both, first_only, second_only = rng.sample(range(1, 12), 3)
    scale = rng.choice((1, 2, 3))

    def poly(u: int, v: int) -> str:
        return mathwrite.polynomial({2: scale, 1: -scale * (u + v), 0: scale * u * v}, "t")

    first, second = poly(both, first_only), poly(both, second_only)
    mistakes = [
        (first_only, "Only the first component is 0 then.", "one-zero"),
        (second_only, "Only the second component is 0 then.", "one-zero"),
        (Fraction(both + first_only, 2), "The first component is least there, not 0.", None),
    ]
    return typed(
        [
            PLANE + " with the velocity below.",
            math(rf"v(t) = {vector(first, second)}", display=True),
            "At what time is the particle at rest?",
        ],
        both,
        [row for row in mistakes if row[0] != both],
        work(
            "At rest both components are 0 at the same time.",
            rf"{first} = 0 \text{{ at }} t = {min(both, first_only)}, {max(both, first_only)}; "
            rf"\quad {second} = 0 \text{{ at }} t = {min(both, second_only)}, "
            rf"{max(both, second_only)}",
        ),
        identity=f"rest {first} {second}",
    )


def _h_slowest(rng: Random) -> Draft:
    """v = <3t + p, 4t + q> up to order and sign: the least speed is rational, and it is taken
    at a whole number or a half."""
    lead = rng.choice(((3, 4), (4, 3), (6, 8), (8, 6), (5, 12), (12, 5)))
    m, n = lead[0] * rng.choice((1, -1)), lead[1] * rng.choice((1, -1))
    size = m * m + n * n
    starts = [
        (p, q)
        for p in range(-25, 26)
        for q in range(-25, 26)
        if p and q and m * p + n * q < 0 and (2 * (m * p + n * q)) % size == 0
    ]
    if not starts:
        raise Reject("no plain time")
    p, q = rng.choice(starts)
    time = Fraction(-(m * p + n * q), size)
    length = int(mpmath.sqrt(size))
    key = Fraction(abs(m * q - n * p), length)
    if not key or time > 6:
        raise Reject("at rest, or far off")
    first = mathwrite.polynomial({1: m, 0: p}, "t")
    second = mathwrite.polynomial({1: n, 0: q}, "t")
    u, v = m * time + p, n * time + q
    square = mathwrite.polynomial({2: size, 1: 2 * (m * p + n * q), 0: p * p + q * q}, "t")
    slope = mathwrite.polynomial({1: 2 * size, 0: 2 * (m * p + n * q)}, "t")
    mistakes = [
        (time, "This is the time of the least speed, not the speed.", None),
        (key * key, "The square root is still to be taken.", "components"),
        (min(abs(p), abs(q)), "One component at the start is not the least speed.", "one-zero"),
    ]
    return typed(
        [
            PLANE + " with the velocity below.",
            math(rf"v(t) = {vector(first, second)}", display=True),
            r"What is the least speed of the particle for \(t \ge 0\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        [
            *work(
                "The speed is least where its square is least.",
                rf"|v(t)|^{{2}} = \left({first}\right)^{{2}} + \left({second}\right)^{{2}} "
                rf"= {square}",
            ),
            *work(
                "Set the derivative to 0.",
                rf"{slope} = 0, \quad t = {mathwrite.number(time)}",
            ),
            *work(
                "Put this time into the velocity and take its size.",
                rf"v = {vector(mathwrite.number(u), mathwrite.number(v))}, \quad "
                rf"\text{{speed}} = {mathwrite.number(key)}",
            ),
        ],
        identity=f"slowest {first} {second}",
    )


def _h_turning(rng: Random) -> Draft:
    """Both components hold one quadratic factor, so the path runs back along a line. The factor
    6 in front makes every part of the integral a whole number."""
    unit_x, unit_y, length = rng.choice(((3, 4, 5), (4, 3, 5)))
    signs = rng.choice((1, -1)), rng.choice((1, -1))
    p = rng.randint(1, 2)
    q = p + rng.randint(1, 3)
    end = q + rng.choice((0, 1))
    scale = 6

    def area(t: int) -> Fraction:
        return Fraction(t**3, 3) - Fraction((p + q) * t * t, 2) + p * q * t

    stops = sorted({0, p, q, end})
    parts = [scale * length * abs(area(high) - area(low)) for low, high in zip(stops, stops[1:])]
    key = sum(parts)
    net = scale * length * abs(area(end))
    if key == net:
        raise Reject("no turning back")
    components_tex = [
        tidy(
            mathwrite.polynomial({2: u * scale, 1: -u * scale * (p + q), 0: u * scale * p * q}, "t")
        )
        for u in (unit_x * signs[0], unit_y * signs[1])
    ]
    quadratic = mathwrite.polynomial({2: 1, 1: -(p + q), 0: p * q}, "t")
    speed = rf"{scale * length}\left|{quadratic}\right|"
    pieces = [
        rf"\int_{{{low}}}^{{{high}}} {speed} \, dt = {mathwrite.number(part)}"
        for low, high, part in zip(stops, stops[1:], parts)
    ]
    total = " + ".join(mathwrite.number(part) for part in parts)
    mistakes = [
        (net, "This is the distance from start to end. The particle turns back.", "displacement"),
        (
            key / length * (unit_x + unit_y),
            "The speed is not the sum of the components.",
            "components",
        ),
        (key / length * unit_x, "This is the distance moved in x only.", "components"),
    ]
    return typed(
        [
            PLANE + " with the velocity below.",
            math(rf"v(t) = {vector(*components_tex)}", display=True),
            rf"What is the total distance it travels for \(0 \le t \le {end}\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        [
            *work(
                "The speed is a multiple of the size of one quadratic.",
                rf"|v(t)| = {speed}",
            ),
            *work(
                rf"The quadratic changes sign at \(t = {p}\) and at \(t = {q}\), so integrate "
                "each part by itself and count each as positive.",
                *pieces,
            ),
            *work("Add the parts.", rf"{total} = {mathwrite.number(key)}"),
        ],
        identity=f"turning {unit_x * signs[0]} {unit_y * signs[1]} {p} {q} {end}",
    )


VALUE_FORMS = {
    "easy": (_e_speed_velocity, _e_speed_position),
    "medium": (_m_coordinate, _m_accelerated, _m_rest),
    "hard": (_h_slowest, _h_turning),
}


def _typed_value(rng: Random, level: str) -> Draft:
    return drawn([unprinted(family) for family in VALUE_FORMS[level]], rng, level)


# -- solving from the printed question ------------------------------------------


def _functions(tex: str) -> list:
    return [
        (lambda t, e=mathread.read_expr(part): e(t=t) if e.variables else e())
        for part in components(tex)
    ]


def _integral_of(tex: str) -> tuple:
    found = fit(r"\\int_\{(\d+)\}\^\{(\d+)\} (.*)\\,dt", tex)
    expr = mathread.read_expr(found[3])
    return int(found[1]), int(found[2]), lambda t: expr(t=t) if expr.variables else expr()


def _evaluate(tex: str) -> mpmath.mpf:
    """One of the four printed expressions for a distance."""
    if tex.startswith(r"\int"):
        a, b, f = _integral_of(tex)
        return mpmath.quad(f, [a, b])
    found = re.fullmatch(
        r"\\sqrt\{\\left\((\\int.*?\\,dt)\\right\)\^\{2\} \+ "
        r"\\left\((\\int.*?\\,dt)\\right\)\^\{2\}\}",
        tex,
    )
    if found:
        totals = [_evaluate(part) for part in (found[1], found[2])]
        return mpmath.hypot(*totals)
    return mathread.read_expr(tex)()


def _polyline(point, a: int, b: int, pieces: int = 1500) -> mpmath.mpf:
    places = [point(a + mpmath.mpf(b - a) * i / pieces) for i in range(pieces + 1)]
    return mpmath.fsum(mpmath.hypot(u[0] - v[0], u[1] - v[1]) for u, v in zip(places, places[1:]))


def _solve_which(q: Printed) -> list[str]:
    stem = q.stem
    found = []
    with mpmath.workdps(20):
        if plain_text(stem[:1]) == PLANE + " with the velocity below.":
            f, g = _functions(fit(r"v\(t\) = (.*)", stem[1]["tex"])[1])
            at = int(
                fit(r"Which describes its motion at \\\(t = (\d+)\\\)\?", plain_text(stem[2:]))[1]
            )
            # Where the particle goes in a short time from then.
            moves = [mpmath.quad(h, [at, at + mpmath.mpf("1e-6")]) for h in (f, g)]
            wanted = (
                f"It is moving to the {'right' if moves[0] > 0 else 'left'} and "
                f"{'up' if moves[1] > 0 else 'down'}."
            )
            return [i for i, content in q.options if plain_text(content) == wanted]
        lead = fit(
            PLANE + r" for \\\((\d+) \\le t \\le (\d+)\\\)\. Its (position|velocity) at time "
            r"\\\(t\\\) is below\.",
            plain_text(stem[:1]),
        )
        a, b, given = int(lead[1]), int(lead[2]), lead[3]
        f, g = _functions(stem[1]["tex"])
        which = fit(r"Which expression is (.*)\?", plain_text(stem[2:]))[1]
        if which not in QUANTITIES:
            raise ValueError("a question this does not know")
        if given == "position":

            def point(t):
                return f(t), g(t)

        else:
            steps = 1500
            size = mpmath.mpf(b - a) / steps
            table = [(mpmath.mpf(0), mpmath.mpf(0))]
            for i in range(steps):
                middle = a + size * (i + mpmath.mpf("0.5"))
                table.append((table[-1][0] + f(middle) * size, table[-1][1] + g(middle) * size))

            def point(t):
                return table[int(mpmath.nint((t - a) / size))]

        if which == QUANTITIES[0]:
            truth = _polyline(point, a, b)
        else:
            first, last = point(mpmath.mpf(a)), point(mpmath.mpf(b))
            truth = mpmath.hypot(last[0] - first[0], last[1] - first[1])
        for identifier, content in q.options:
            tex = content[0]["tex"]
            if near(_evaluate(tex), truth, "1e-3"):
                found.append(identifier)
    return found


def _rational(value, tolerance: str = "1e-12") -> Fraction:
    exact = Fraction(mpmath.nstr(value, 30)).limit_denominator(1000)
    if not near(mpmath.mpf(exact.numerator) / exact.denominator, value, tolerance):
        raise ValueError(f"not a simple number: {value}")
    return exact


def _start_of(tex: str) -> list[int]:
    return [int(v) for v in components(tex)]


def _solve_value(q: Printed):
    stem = q.stem
    lead, last = plain_text(stem[:1]), plain_text(stem[-1:])
    with mpmath.workdps(30):
        if stem[1]["type"] == "math-display":
            tex = stem[1]["tex"]
            velocity = tex.startswith("v(t) = ")
            f, g = _functions(tex.removeprefix("v(t) = "))
            if not velocity:
                at = int(fit(r"What is its speed at \\\(t = (\d+)\\\)\?", last)[1])
                return _rational(mpmath.hypot(mpmath.diff(f, at), mpmath.diff(g, at)))
            if found := re.fullmatch(
                r"What is the speed of the particle at \\\(t = (\d+)\\\)\?", last
            ):
                at = int(found[1])
                return _rational(mpmath.hypot(f(at), g(at)))
            if last == "At what time is the particle at rest?":
                times = [t for t in range(0, 40) if abs(f(t)) < 1e-9 and abs(g(t)) < 1e-9]
                (at,) = times
                return Fraction(at)
            if last == r"What is the least speed of the particle for \(t \ge 0\)?":
                low, high = mpmath.mpf(0), mpmath.mpf(100)
                for _ in range(150):
                    left, right = low + (high - low) / 3, high - (high - low) / 3
                    if mpmath.hypot(f(left), g(left)) < mpmath.hypot(f(right), g(right)):
                        high = right
                    else:
                        low = left
                return _rational(mpmath.hypot(f(low), g(low)), "1e-9")
            end = int(
                fit(
                    r"What is the total distance it travels for \\\(0 \\le t \\le (\d+)\\\)\?", last
                )[1]
            )
            # A break at every quarter, so that the corners of the speed are ends of pieces.
            breaks = [mpmath.mpf(i) / 4 for i in range(4 * end + 1)]
            total = mpmath.quad(lambda t: mpmath.hypot(f(t), g(t)), breaks, maxdegree=4)
            return _rational(total, "1e-10")
        if found := re.fullmatch(
            PLANE + r" with velocity \\\(v\(t\) = (.*)\\\)\. At \\\(t = 0\\\) it is at "
            r"\\\(\\left\((-?\d+), (-?\d+)\\right\)\\\)\.",
            lead,
        ):
            asked_for = fit(r"What is its ([xy])-coordinate at \\\(t = (\d+)\\\)\?", last)
            i = "xy".index(asked_for[1])
            f = _functions(found[1])[i]
            return _rational(int(found[2 + i]) + mpmath.quad(f, [0, int(asked_for[2])]))
        found = fit(
            PLANE + r" with acceleration \\\(a\(t\) = (.*)\\\), and its velocity at "
            r"\\\(t = 0\\\) is \\\((.*)\\\)\.",
            lead,
        )
        at = int(fit(r"What is its speed at \\\(t = (\d+)\\\)\?", last)[1])
        start = _start_of(found[2])
        end = [s + mpmath.quad(h, [0, at]) for s, h in zip(start, _functions(found[1]))]
        return _rational(mpmath.hypot(*end))


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium"),
        _which,
        _solve_which,
        est_seconds={"easy": 40, "medium": 80},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        _typed_value,
        _solve_value,
        est_seconds={"easy": 45, "medium": 80, "hard": 130},
        author=AUTHOR,
    ),
]
