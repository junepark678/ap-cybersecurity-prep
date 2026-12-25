r"""Variants for Calculus BC, ``bc-u9-vector-calculus``: derivatives and integrals of vector-valued
functions.

``t1`` asks for a vector: r' or r'' (easy), r from r' and r(0) (medium) and r from r'' with two
starting vectors (hard). Each question has four related set-ups, and their four answers are the
options. ``t2`` asks for one component as a number: of a derivative (easy), of a definite integral
or of the derivative of a composed function from a table (medium), and of a value fixed by two
conditions at two times (hard). ``draw`` uses the rules of differentiation and integration.

The solvers read only the printed question. They differentiate and integrate numerically, and
solve for the constants from the printed conditions.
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
from apcy.trainer.templates.bc._b549_draw import Row, shown, square, vector
from apcy.trainer.templates.bc._b549_read import fit, near
from apcy.trainer.templates.bc._b549_read import vector as components
from apcy.trainer.templates.bc._shared import drawn, nonzero, tidy, typed, unprinted, work

SKILL = "bc-u9-vector-calculus"
AUTHOR = "sonnet-5.6"

ASKED = {1: r"Which of these is \(r'(t)\)?", 2: r"Which of these is \(r''(t)\)?"}
WHICH_R = r"Which of these is \(r(t)\)?"


def said(pairs) -> str:
    """A sum from ``(coefficient, term)`` pairs."""
    return tidy(mathwrite.signed_sum(pairs))


def pair(first, second) -> str:
    return vector(said(first), said(second))


# -- t1 --------------------------------------------------------------------------


def _function(rng: Random) -> tuple:
    """A component with its first two derivatives."""
    kind = rng.choice(("cubic", "quartic", "exp", "sin", "cos", "ln"))
    k = rng.randint(2, 7)
    if kind == "cubic":
        return [(1, "t^{3}"), (k, "t")], [(3, "t^{2}"), (k, "")], [(6, "t")]
    if kind == "quartic":
        return (
            [(1, "t^{4}"), (-k, "t^{2}")],
            [(4, "t^{3}"), (-2 * k, "t")],
            [(12, "t^{2}"), (-2 * k, "")],
        )
    if kind == "exp":
        term = f"e^{{{k}t}}"
        return [(1, term)], [(k, term)], [(k * k, term)]
    if kind == "sin":
        sin, cos = rf"\sin {k}t", rf"\cos {k}t"
        return [(1, sin)], [(k, cos)], [(-k * k, sin)]
    if kind == "cos":
        sin, cos = rf"\sin {k}t", rf"\cos {k}t"
        return [(1, cos)], [(-k, sin)], [(-k * k, cos)]
    return [(k, r"\ln t")], [(k, r"\frac{1}{t}")], [(-k, r"\frac{1}{t^{2}}")]


def _e_derivative(rng: Random) -> Draft:
    """r' or r'', and which component is which."""
    f, g = _function(rng), _function(rng)
    made = []
    for second in (0, 1):
        for swapped in (0, 1):
            first, other = (g, f) if swapped else (f, g)
            order = 2 if second else 1
            answer = pair(first[order], other[order])
            made.append(
                Row(
                    (second, swapped),
                    [shown(rf"r(t) = {pair(first[0], other[0])}"), ASKED[order]],
                    answer,
                    work(
                        "Each component is differentiated on its own.",
                        rf"r'(t) = {pair(first[1], other[1])}",
                        *([rf"r''(t) = {pair(first[2], other[2])}"] if second else []),
                    ),
                )
            )
    words = [
        (
            r"This is \(r''(t)\): one derivative more than is asked.",
            r"This is \(r'(t)\): the derivative has to be taken once more.",
            "wrong-order",
        ),
        (
            "The two components are exchanged.",
            "The two components are exchanged.",
            "mixed-components",
        ),
    ]
    return square(rng, made, words, "Each component is differentiated on its own.")


def _velocity(rng: Random) -> tuple:
    """A velocity component, an antiderivative and its value at 0."""
    kind = rng.choice(("power", "exp", "cos", "sin", "cubic", "reciprocal", "shrunk"))
    k = rng.randint(2, 7)
    if kind == "power":
        return [(2 * k, "t")], [(k, "t^{2}")], Fraction(0)
    if kind == "exp":
        return [(k, f"e^{{{k}t}}")], [(1, f"e^{{{k}t}}")], Fraction(1)
    if kind == "cos":
        return [(k, rf"\cos {k}t")], [(1, rf"\sin {k}t")], Fraction(0)
    if kind == "sin":
        return [(k, rf"\sin {k}t")], [(-1, rf"\cos {k}t")], Fraction(-1)
    if kind == "cubic":
        return [(3, "t^{2}"), (k, "")], [(1, "t^{3}"), (k, "t")], Fraction(0)
    if kind == "reciprocal":
        return [(k, r"\frac{1}{t + 1}")], [(k, r"\ln\left(t + 1\right)")], Fraction(0)
    return [(1, f"e^{{{k}t}}")], [(Fraction(1, k), f"e^{{{k}t}}")], Fraction(1, k)


def _start(rng: Random) -> tuple[int, int]:
    a, b = rng.sample(range(-6, 8), 2)
    return a, b


def _m_position(rng: Random) -> Draft:
    """r from r' and r(0): which component is which, and which number starts which."""
    f, g = _velocity(rng), _velocity(rng)
    if not f[2] and not g[2]:
        raise Reject("the constants need no work")
    a, b = _start(rng)
    made = []
    for swapped in (0, 1):
        for crossed in (0, 1):
            first, second = (g, f) if swapped else (f, g)
            p, q = (b, a) if crossed else (a, b)
            answer = vector(
                said([*first[1], (p - first[2], "")]), said([*second[1], (q - second[2], "")])
            )
            made.append(
                Row(
                    (swapped, crossed),
                    [
                        rf"A function \(r\) has the derivative below, and "
                        rf"\(r(0) = {vector(str(p), str(q))}\).",
                        shown(rf"r'(t) = {pair(first[0], second[0])}"),
                        WHICH_R,
                    ],
                    answer,
                    work(
                        "Integrate each component and choose its constant so that r(0) is right.",
                        rf"r(t) = {answer}",
                    ),
                )
            )
    words = [
        (
            "The two components are exchanged.",
            "The two components are exchanged.",
            "mixed-components",
        ),
        (
            r"This has the two numbers of \(r(0)\) exchanged.",
            r"This has the two numbers of \(r(0)\) exchanged.",
            "wrong-constant",
        ),
    ]
    return square(rng, made, words, "Each component is integrated, with its own constant.")


def _acceleration(rng: Random) -> tuple:
    """A second derivative, a second antiderivative and its value and slope at 0."""
    kind = rng.choice(("six", "twelve", "two", "exp", "sin", "cos"))
    k = rng.randint(2, 5)
    if kind == "six":
        return [(6 * k, "t")], [(k, "t^{3}")], 0, 0
    if kind == "twelve":
        return [(12 * k, "t^{2}")], [(k, "t^{4}")], 0, 0
    if kind == "two":
        return [(2 * k, "")], [(k, "t^{2}")], 0, 0
    if kind == "exp":
        return [(k * k, f"e^{{{k}t}}")], [(1, f"e^{{{k}t}}")], 1, k
    if kind == "sin":
        return [(-k * k, rf"\sin {k}t")], [(1, rf"\sin {k}t")], 0, k
    return [(-k * k, rf"\cos {k}t")], [(1, rf"\cos {k}t")], 1, 0


def _h_twice(rng: Random) -> Draft:
    """r from r'': which component is which, and which vector is r'(0)."""
    f, g = _acceleration(rng), _acceleration(rng)
    if not (f[2] or f[3] or g[2] or g[3]):
        raise Reject("the constants need no work")
    u, w = _start(rng), _start(rng)
    if u == w:
        raise Reject("one vector twice")
    made = []
    for swapped in (0, 1):
        for crossed in (0, 1):
            first, second = (g, f) if swapped else (f, g)
            slope, place = (w, u) if crossed else (u, w)
            parts = [
                said([*part[1], (slope[i] - part[3], "t"), (place[i] - part[2], "")])
                for i, part in enumerate((first, second))
            ]
            answer = vector(*parts)
            made.append(
                Row(
                    (swapped, crossed),
                    [
                        rf"A function \(r\) has the second derivative below, with "
                        rf"\(r'(0) = {vector(*map(str, slope))}\) and "
                        rf"\(r(0) = {vector(*map(str, place))}\).",
                        shown(rf"r''(t) = {pair(first[0], second[0])}"),
                        WHICH_R,
                    ],
                    answer,
                    work("Integrate twice, and fit a new constant each time.", rf"r(t) = {answer}"),
                )
            )
    words = [
        (
            "The two components are exchanged.",
            "The two components are exchanged.",
            "mixed-components",
        ),
        (
            r"This exchanges \(r'(0)\) and \(r(0)\).",
            r"This exchanges \(r'(0)\) and \(r(0)\).",
            "wrong-constant",
        ),
    ]
    return square(rng, made, words, "Two integrations, each with its own constant vector.")


CHOICE_FORMS = {"easy": (_e_derivative,), "medium": (_m_position,), "hard": (_h_twice,)}


def _which(rng: Random, level: str) -> Draft:
    return drawn(CHOICE_FORMS[level], rng, level)


# -- t2 --------------------------------------------------------------------------

NAMES = ("first", "second")


def _component(order: str) -> str:
    return rf"What is the {order} component of"


def _e_polynomial(rng: Random) -> Draft:
    f = {3: nonzero(rng, -4, 4), 1: nonzero(rng, -9, 9)}
    g = {4: nonzero(rng, -3, 3), 2: nonzero(rng, -6, 6)}
    i, order, a = rng.randrange(2), rng.choice((1, 2)), rng.choice((-2, -1, 1, 2, 3))

    def diff(poly, times):
        for _ in range(times):
            poly = {p - 1: c * p for p, c in poly.items() if p}
        return poly

    def value(poly):
        return sum(c * a**p for p, c in poly.items())

    parts = (f, g)
    key = value(diff(parts[i], order))
    mark = "'" if order == 1 else "''"
    mistakes = [
        (value(diff(parts[1 - i], order)), "This is the other component.", "mixed-components"),
        (value(diff(parts[i], 3 - order)), "This is another derivative.", "wrong-order"),
        (value(parts[i]), r"This is the component of \(r\) itself.", "wrong-order"),
    ]
    return typed(
        [
            math(
                rf"r(t) = {vector(mathwrite.polynomial(f, 't'), mathwrite.polynomial(g, 't'))}",
                display=True,
            ),
            rf"{_component(NAMES[i])} \(r{mark}({a})\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Differentiate that component and put in the value of t.",
            mathwrite.polynomial(diff(parts[i], order), "t")
            + rf", \quad \text{{which is }} {key} \text{{ at }} t = {a}",
        ),
        identity=f"poly {f} {g} {i} {order} {a}",
    )


def _e_logarithm(rng: Random) -> Draft:
    k, m, a = rng.randint(2, 12), rng.randint(2, 30), rng.randint(2, 6)
    i = rng.randrange(2)
    keys = (Fraction(k, a), Fraction(-m, a * a))
    key = keys[i]
    mistakes = [
        (keys[1 - i], "This is the other component.", "mixed-components"),
        (-key, "The sign is wrong.", None),
        (
            Fraction(m, a) if i else Fraction(k, a * a),
            "The power of t in the derivative is wrong.",
            None,
        ),
    ]
    return typed(
        [
            math(rf"r(t) = {vector(rf'{k}\ln t', rf'\frac{{{m}}}{{t}}')}", display=True),
            rf"{_component(NAMES[i])} \(r'({a})\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Differentiate each component.",
            rf"r'(t) = {vector(rf'\frac{{{k}}}{{t}}', rf'-\frac{{{m}}}{{t^{{2}}}}')}",
        ),
        identity=f"log {k} {m} {a} {i}",
    )


def _m_integral(rng: Random) -> Draft:
    p, q, s = nonzero(rng, -3, 3), nonzero(rng, -5, 5), nonzero(rng, -7, 7)
    m, a, i = rng.randint(2, 24), rng.randint(1, 5), rng.randrange(2)
    first = mathwrite.polynomial({2: 3 * p, 1: 2 * q, 0: s}, "t")
    second = rf"\frac{{{m}}}{{\left(t + 1\right)^{{2}}}}"
    whole = p * a**3 + q * a**2 + s * a
    other = Fraction(m * a, a + 1)
    keys = (Fraction(whole), other)
    key = keys[i]
    at_a = (Fraction(3 * p * a * a + 2 * q * a + s), Fraction(m, (a + 1) ** 2))
    mistakes = [
        (keys[1 - i], "This is the other component.", "mixed-components"),
        (at_a[i], "This is the integrand at the end. It has to be integrated.", "wrong-order"),
    ]
    if i:
        mistakes.append(
            (Fraction(-m, a + 1), "The value at the lower limit was left out.", "wrong-constant")
        )
    else:
        mistakes.append(
            (6 * p * a + 2 * q, "This is the derivative, not the integral.", "wrong-order")
        )
    return typed(
        [
            math(rf"r(t) = {vector(first, second)}", display=True),
            rf"{_component(NAMES[i])} \(\int_{{0}}^{{{a}}} r(t)\,dt\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Integrate that component from 0.",
            rf"\int_{{0}}^{{{a}}} "
            + (second if i else rf"\left({first}\right)")
            + rf"\,dt = {mathwrite.number(key)}",
        ),
        identity=f"integral {p} {q} {s} {m} {a} {i}",
    )


def _m_table(rng: Random) -> Draft:
    a, i = rng.choice((2, 3)), rng.randrange(2)
    rows = {t: [nonzero(rng, -9, 9) for _ in range(4)] for t in (a, a * a)}
    near_row, far_row = rows[a], rows[a * a]
    keys = (2 * a * far_row[1], near_row[2] + a * near_row[3])
    key = keys[i]
    if i:
        mistakes = [
            (a * near_row[3], "The product rule has two terms.", "no-inner-derivative"),
            (near_row[3], "This differentiates only g, and drops t.", "no-inner-derivative"),
            (keys[0], "This is the other component.", "mixed-components"),
        ]
    else:
        mistakes = [
            (far_row[1], "The inside brings its derivative 2t.", "no-inner-derivative"),
            (
                2 * a * near_row[1],
                rf"The table is read at \(t^{{2}} = {a * a}\).",
                "no-inner-derivative",
            ),
            (keys[1], "This is the other component.", "mixed-components"),
        ]
    cells = [[str(t), *map(str, row)] for t, row in sorted(rows.items())]
    return typed(
        [
            r"Let \(r(t) = \left\langle f(t^{2}), t\,g(t) \right\rangle\), where the table gives "
            r"values of the differentiable functions \(f\) and \(g\).",
            table((r"\(t\)", r"\(f(t)\)", r"\(f'(t)\)", r"\(g(t)\)", r"\(g'(t)\)"), cells),
            rf"{_component(NAMES[i])} \(r'({a})\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Use the chain rule on the first component and the product rule on the second.",
            r"r'(t) = \left\langle 2t\,f'(t^{2}), g(t) + t\,g'(t) \right\rangle",
        ),
        identity=f"table {a} {i} {near_row} {far_row}",
    )


def _twice(rng: Random) -> tuple:
    """x = t^3 + mt^2 + ct + d and y = nt^2 + et + f, so that r'' is short."""
    m, c, d = rng.randint(-4, 4), nonzero(rng, -9, 9), nonzero(rng, -9, 9)
    n, e, f = nonzero(rng, -5, 5), nonzero(rng, -9, 9), nonzero(rng, -9, 9)
    x, y = {3: 1, 2: m, 1: c, 0: d}, {2: n, 1: e, 0: f}
    accel = vector(mathwrite.polynomial({1: 6, 0: 2 * m}, "t"), str(2 * n))
    return x, y, accel


def _at(poly: dict, t: int, times: int = 0) -> int:
    for _ in range(times):
        poly = {p - 1: c * p for p, c in poly.items() if p}
    return sum(c * t**p for p, c in poly.items())


def _h_slope_and_place(rng: Random) -> Draft:
    x, y, accel = _twice(rng)
    t1, t2, t3 = rng.sample((0, 1, 2, 3), 3)
    i = rng.randrange(2)
    parts = (x, y)
    slope = [_at(p, t1, 1) for p in parts]
    place = [_at(p, t2) for p in parts]
    part = parts[i]
    key = _at(part, t3)
    second = {p: c for p, c in part.items() if p >= 2}
    wrong_c = slope[i]
    mistakes = [
        (
            _at(second, t3) + wrong_c * t3 + place[i] - _at(second, t2) - wrong_c * t2,
            r"The first constant is not \(r'\) at that time: the integral is not 0 there.",
            "wrong-constant",
        ),
        (
            _at(second, t3) + part[1] * t3 + place[i],
            r"The second constant is not \(r\) at that time: the other terms are not 0 there.",
            "wrong-constant",
        ),
        (_at(parts[1 - i], t3), "This is the other component.", "mixed-components"),
    ]
    return typed(
        [
            rf"A function \(r\) has \(r''(t) = {accel}\), "
            rf"\(r'({t1}) = {vector(*map(str, slope))}\) and "
            rf"\(r({t2}) = {vector(*map(str, place))}\).",
            rf"{_component(NAMES[i])} \(r({t3})\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            r"Integrate once and use r', then integrate again and use r.",
            rf"r(t) = {vector(mathwrite.polynomial(x, 't'), mathwrite.polynomial(y, 't'))}",
        ),
        identity=f"slope and place {x} {y} {t1} {t2} {t3} {i}",
    )


def _h_two_places(rng: Random) -> Draft:
    x, y, accel = _twice(rng)
    end, s = rng.choice((2, 3, 4)), rng.choice((0, 1, 2, 3))
    i = rng.randrange(2)
    parts = (x, y)
    start = [_at(p, 0) for p in parts]
    finish = [_at(p, end) for p in parts]
    part = parts[i]
    key = _at(part, s, 1)
    second = {p: c for p, c in part.items() if p >= 2}
    mistakes = [
        (
            _at(second, s, 1),
            r"This takes \(r'(0)\) to be 0, but it is not given.",
            "wrong-constant",
        ),
        (
            Fraction(finish[i] - start[i], end),
            "This is the average rate between the two times.",
            "wrong-order",
        ),
        (_at(parts[1 - i], s, 1), "This is the other component.", "mixed-components"),
    ]
    return typed(
        [
            rf"A function \(r\) has \(r''(t) = {accel}\), \(r(0) = {vector(*map(str, start))}\) "
            rf"and \(r({end}) = {vector(*map(str, finish))}\).",
            rf"{_component(NAMES[i])} \(r'({s})\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            r"Integrate twice with two unknown constants, and fit them to the two places.",
            rf"r(t) = {vector(mathwrite.polynomial(x, 't'), mathwrite.polynomial(y, 't'))}",
        ),
        identity=f"two places {x} {y} {end} {s} {i}",
    )


VALUE_FORMS = {
    "easy": (_e_polynomial, _e_logarithm),
    "medium": (_m_integral, _m_table),
    "hard": (_h_slope_and_place, _h_two_places),
}


def _value(rng: Random, level: str) -> Draft:
    return drawn([unprinted(family) for family in VALUE_FORMS[level]], rng, level)


# -- solving from the printed question ------------------------------------------

POINTS = ("0.37", "0.81", "1.6")
INDEX = {"first": 0, "second": 1}


def _functions(tex: str) -> list:
    return [
        (lambda t, e=mathread.read_expr(part): e(t=t) if e.variables else e())
        for part in components(tex)
    ]


def _start_of(tex: str) -> list[int]:
    return [int(v) for v in components(tex)]


def _after(tex: str, head: str) -> str:
    return fit(re.escape(head) + r" = (.*)", tex)[1]


def _solve_which(q: Printed) -> list[str]:
    stem = q.stem
    answers = [(identifier, _functions(content[0]["tex"])) for identifier, content in q.options]
    found = []
    with mpmath.workdps(40):
        points = [mpmath.mpf(p) for p in POINTS]
        if len(stem) == 2:
            order = 2 if plain_text(stem[1:]) == ASKED[2] else 1
            if plain_text(stem[1:]) not in ASKED.values():
                raise ValueError("a question this does not know")
            given = _functions(_after(stem[0]["tex"], "r(t)"))
            truth = [[mpmath.diff(f, t, order) for f in given] for t in points]
            for identifier, option in answers:
                if all(
                    near(option[j](t), truth[n][j]) for n, t in enumerate(points) for j in (0, 1)
                ):
                    found.append(identifier)
            return found
        lead = plain_text(stem[:1])
        if plain_text(stem[2:]) != WHICH_R:
            raise ValueError("a question this does not know")
        if match := re.fullmatch(
            r"A function \\\(r\\\) has the derivative below, and \\\(r\(0\) = (.*)\\\)\.", lead
        ):
            order, starts = 1, [_start_of(match[1])]
            given = _functions(_after(stem[1]["tex"], "r'(t)"))
        else:
            match = fit(
                r"A function \\\(r\\\) has the second derivative below, with "
                r"\\\(r'\(0\) = (.*)\\\) and \\\(r\(0\) = (.*)\\\)\.",
                lead,
            )
            order, starts = 2, [_start_of(match[2]), _start_of(match[1])]
            given = _functions(_after(stem[1]["tex"], "r''(t)"))
        for identifier, option in answers:
            good = True
            for j in (0, 1):
                for d, start in enumerate(starts):
                    value = mpmath.diff(option[j], 0, d) if d else option[j](mpmath.mpf(0))
                    good = good and near(value, start[j], "1e-10")
                good = good and all(
                    near(mpmath.diff(option[j], t, order), given[j](t), "1e-10") for t in points
                )
            if good:
                found.append(identifier)
    return found


def _rational(value) -> Fraction:
    exact = Fraction(mpmath.nstr(value, 30)).limit_denominator(100000)
    if not near(mpmath.mpf(exact.numerator) / exact.denominator, value, "1e-12"):
        raise ValueError(f"not a simple number: {value}")
    return exact


def _solve_value(q: Printed):
    last = plain_text(q.stem[-1:])
    asked = fit(r"What is the (first|second) component of \\\((.*)\\\)\?", last)
    j, what = INDEX[asked[1]], asked[2]
    with mpmath.workdps(40):
        if q.stem[0]["type"] == "math-display":
            tex = _after(q.stem[0]["tex"], "r(t)")
            if found := re.fullmatch(r"\\int_\{0\}\^\{(\d+)\} r\(t\)\\,dt", what):
                return _rational(mpmath.quad(_functions(tex)[j], [0, int(found[1])]))
            found = fit(r"r('{1,2})\((-?\d+)\)", what)
            return _rational(mpmath.diff(_functions(tex)[j], int(found[2]), len(found[1])))
        lead = plain_text(q.stem[:1])
        if q.stem[1]["type"] == "table":
            if not lead.startswith(r"Let \(r(t) = \left\langle f(t^{2}), t\,g(t) \right\rangle\)"):
                raise ValueError("a question this does not know")
            a = int(fit(r"r'\((\d+)\)", what)[1])
            rows = {int(r[0]): [int(v) for v in r[1:]] for r in q.stem[1]["rows"]}
            # Straight lines with the table's values and slopes, then a numerical derivative.
            if j:
                g, slope = rows[a][2], rows[a][3]
                return _rational(mpmath.diff(lambda t: t * (g + slope * (t - a)), a))
            f, slope = rows[a * a][0], rows[a * a][1]
            return _rational(mpmath.diff(lambda t: f + slope * (t * t - a * a), a))
        parts = fit(
            r"A function \\\(r\\\) has \\\(r''\(t\) = (.*?)\\\), "
            r"\\\((r'?)\((\d+)\) = (.*?)\\\) and \\\(r\((\d+)\) = (.*?)\\\)\.",
            lead,
        )
        accel = _functions(parts[1])[j]
        order1, t1 = len(parts[2]) - 1, int(parts[3])
        value1, t2 = _start_of(parts[4])[j], int(parts[5])
        value2 = _start_of(parts[6])[j]

        def once(t):
            return mpmath.quad(accel, [0, t])

        def twice(t):
            return mpmath.quad(lambda s: (t - s) * accel(s), [0, t])

        # r(t) = twice(t) + ct + d: two linear conditions for c and d.
        if order1:
            row1, rhs1 = (1, 0), value1 - once(t1)
        else:
            row1, rhs1 = (t1, 1), value1 - twice(t1)
        row2, rhs2 = (t2, 1), value2 - twice(t2)
        det = row1[0] * row2[1] - row1[1] * row2[0]
        c = (rhs1 * row2[1] - row1[1] * rhs2) / det
        d = (row1[0] * rhs2 - rhs1 * row2[0]) / det
        found = fit(r"r('?)\((\d+)\)", what)
        s = int(found[2])
        return _rational(once(s) + c if found[1] else twice(s) + c * s + d)


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        _which,
        _solve_which,
        est_seconds={"easy": 45, "medium": 75, "hard": 110},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        _value,
        _solve_value,
        est_seconds={"easy": 45, "medium": 75, "hard": 150},
        author=AUTHOR,
    ),
]
