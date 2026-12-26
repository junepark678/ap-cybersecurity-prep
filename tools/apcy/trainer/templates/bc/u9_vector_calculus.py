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

import itertools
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
from apcy.trainer.templates.bc._b549_draw import offered, placed, shown, vector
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


CHAIN = "no-inner-derivative"
AGAIN = "wrong-order"


def _function(rng: Random) -> tuple:
    """A component with its first two derivatives, and the slips in each of the two. A slip is
    ``(terms, what is said of it, trap)``."""
    kind = rng.choice(("cubic", "quartic", "exp", "sin", "cos", "ln"))
    k = rng.randint(2, 7)
    down = "the power does not come down"
    short = ("one derivative short", AGAIN)
    if kind == "cubic":
        f = [(1, "t^{3}"), (k, "t")]
        first, second = [(3, "t^{2}"), (k, "")], [(6, "t")]
        slips = {
            1: [
                ([(1, "t^{2}"), (k, "")], down, None),
                ([(3, "t^{2}"), (k, "t")], "the last term is not differentiated", None),
                ([(3, "t^{2}")], rf"the derivative of \({k}t\) is {k}, not 0", None),
            ],
            2: [
                ([(3, "t")], down, None),
                ([(6, "t"), (k, "")], rf"the constant {k} is not differentiated", None),
                (first, *short),
            ],
        }
    elif kind == "quartic":
        f = [(1, "t^{4}"), (-k, "t^{2}")]
        first, second = [(4, "t^{3}"), (-2 * k, "t")], [(12, "t^{2}"), (-2 * k, "")]
        slips = {
            1: [
                ([(1, "t^{3}"), (-2 * k, "t")], down, None),
                ([(4, "t^{3}"), (-k, "t")], down, None),
                ([(4, "t^{3}"), (-k, "t^{2}")], "the last term is not differentiated", None),
            ],
            2: [
                ([(4, "t^{2}"), (-2 * k, "")], down, None),
                ([(12, "t^{2}"), (-k, "")], down, None),
                (first, *short),
            ],
        }
    elif kind == "exp":
        term = f"e^{{{k}t}}"
        f, first, second = [(1, term)], [(k, term)], [(k * k, term)]
        lost = rf"the factor {k} from \({k}t\) is missing"
        slips = {
            1: [
                (f, lost, CHAIN),
                ([(k, f"te^{{{k}t - 1}}")], "an exponential does not follow the power rule", None),
            ],
            2: [(first, *short), (f, lost, CHAIN), ([(2 * k, term)], f"{k} is not squared", CHAIN)],
        }
    elif kind in ("sin", "cos"):
        sin, cos = rf"\sin {k}t", rf"\cos {k}t"
        own, other = (sin, cos) if kind == "sin" else (cos, sin)
        s = 1 if kind == "sin" else -1
        f, first, second = [(1, own)], [(s * k, other)], [(-k * k, own)]
        lost = rf"the factor {k} from \({k}t\) is missing"
        slips = {
            1: [
                ([(s, other)], lost, CHAIN),
                ([(-s * k, other)], "the sign is wrong", None),
                ([(s * k, own)], "the function is not differentiated", None),
            ],
            2: [
                (first, *short),
                ([(-k, own)], rf"the factor {k} comes twice", CHAIN),
                ([(k * k, own)], "the sign is wrong", None),
            ],
        }
    else:
        f = [(k, r"\ln t")]
        over_t, over_square = rf"\frac{{{k}}}{{t}}", rf"\frac{{{k}}}{{t^{{2}}}}"
        first, second = [(1, over_t)], [(-1, over_square)]
        slips = {
            1: [
                ([(1, r"\frac{1}{t}")], rf"the factor {k} is missing", None),
                (f, "the logarithm is not differentiated", None),
                (second, "one derivative too many", AGAIN),
            ],
            2: [
                (first, *short),
                ([(1, over_square)], "the sign is wrong", None),
                ([(-1, r"\frac{1}{t^{2}}")], rf"the factor {k} is missing", None),
            ],
        }
    return f, first, second, slips


def _spoiled(key: str, parts: list, slips: list, swapped: str) -> list[tuple]:
    """The wrong options of a vector: a slip in one component or in both, and the two exchanged.
    ``parts`` are the right components and ``slips`` the wrong ones of each, as
    ``(printed, said, trap)``."""
    pool = [
        (
            swapped,
            "The two components are exchanged.",
            "mixed-components",
        )
    ]
    for i, name in enumerate(NAMES):
        for wrong, said_of, trap in slips[i]:
            held = list(parts)
            held[i] = wrong
            pool.append((vector(*held), f"In the {name} component {said_of}.", trap))
    for one, other in itertools.product(*slips):
        said_of = f"In the first component {one[1]}. In the second {other[1]}."
        pool.append((vector(one[0], other[0]), said_of, one[2] or other[2]))
    return [row for row in pool if row[0] != key]


def _e_derivative(rng: Random) -> Draft:
    """r' or r'': slips in the components."""
    f, g = _function(rng), _function(rng)
    order = rng.choice((1, 2))
    parts = [said(f[order]), said(g[order])]
    key = vector(*parts)
    slips = [[(said(terms), why, trap) for terms, why, trap in h[3][order]] for h in (f, g)]
    pool = _spoiled(key, parts, slips, vector(parts[1], parts[0]))
    return offered(
        [shown(rf"r(t) = {pair(f[0], g[0])}"), ASKED[order]],
        key,
        "Each component is differentiated on its own.",
        placed(rng, key, pool),
        work(
            "Each component is differentiated on its own.",
            rf"r'(t) = {pair(f[1], g[1])}",
            *([rf"r''(t) = {pair(f[2], g[2])}"] if order == 2 else []),
        ),
    )


def _velocity(rng: Random) -> tuple:
    """A velocity component, an antiderivative and its value at 0, and antiderivatives with a
    wrong factor, each with its value at 0."""
    kind = rng.choice(("power", "exp", "cos", "sin", "cubic", "reciprocal", "shrunk"))
    k = rng.randint(2, 7)
    exp, sin, cos = f"e^{{{k}t}}", rf"\sin {k}t", rf"\cos {k}t"
    if kind == "power":
        return [(2 * k, "t")], [(k, "t^{2}")], Fraction(0), [([(2 * k, "t^{2}")], Fraction(0))]
    if kind == "exp":
        return [(k, exp)], [(1, exp)], Fraction(1), [([(k * k, exp)], Fraction(k * k))]
    if kind == "cos":
        wrong = [([(k * k, sin)], Fraction(0)), ([(-1, sin)], Fraction(0))]
        return [(k, cos)], [(1, sin)], Fraction(0), wrong
    if kind == "sin":
        wrong = [([(1, cos)], Fraction(1)), ([(-k * k, cos)], Fraction(-k * k))]
        return [(k, sin)], [(-1, cos)], Fraction(-1), wrong
    if kind == "cubic":
        wrong = [([(3, "t^{3}"), (k, "t")], Fraction(0))]
        return [(3, "t^{2}"), (k, "")], [(1, "t^{3}"), (k, "t")], Fraction(0), wrong
    if kind == "reciprocal":
        under = r"\ln\left(t + 1\right)"
        wrong = [([(1, under)], Fraction(0))]
        return [(1, rf"\frac{{{k}}}{{t + 1}}")], [(k, under)], Fraction(0), wrong
    wrong = [([(k, exp)], Fraction(k)), ([(1, exp)], Fraction(1))]
    return [(1, exp)], [(Fraction(1, k), exp)], Fraction(1, k), wrong


def _start(rng: Random) -> tuple[int, int]:
    a, b = rng.sample(range(-6, 8), 2)
    return a, b


def _by_slip(key: str, built, kinds: dict, swapped: str) -> list[tuple]:
    """The wrong options of an integration: one slip made in the first component, in the second or
    in both, and the two components exchanged. ``built(i, kind)`` prints component ``i`` with that
    slip, or gives None where the slip cannot be made there."""
    right = [built(0, None), built(1, None)]
    pool = [(swapped, "The two components are exchanged.", "mixed-components")]
    for kind, (said_of, trap) in kinds.items():
        wrong = [built(0, kind), built(1, kind)]
        for i, name in enumerate((*NAMES, "both")):
            held = list(right)
            for j in (0, 1) if name == "both" else (i,):
                held[j] = wrong[j]
            if None in held or held == right:
                continue
            where = "In both components" if name == "both" else f"In the {name} component"
            pool.append((vector(*held), f"{where} {said_of}", trap))
    return [row for row in pool if row[0] != key]


def _m_position(rng: Random) -> Draft:
    """r from r' and r(0): slips in the constant and in the factor."""
    f, g = _velocity(rng), _velocity(rng)
    if not f[2] and not g[2]:
        raise Reject("the constants need no work")
    start = _start(rng)
    factor = [rng.choice(h[3]) for h in (f, g)]

    def built(i: int, kind: str | None) -> str | None:
        _, terms, at_0, _ = (f, g)[i]
        if kind == "factor":
            terms, at_0 = factor[i]
        constant = start[i] - at_0
        if kind == "as given":
            constant = start[i]
        if kind == "dropped":
            constant = 0
        if kind == "added":
            constant = start[i] + at_0
        return said([*terms, (constant, "")])

    key = vector(built(0, None), built(1, None))
    kinds = {
        "as given": (
            r"the constant is taken to be the number in \(r(0)\), though the antiderivative is "
            r"not 0 at 0.",
            "wrong-constant",
        ),
        "dropped": ("the constant of integration is missing.", "wrong-constant"),
        "added": (
            r"the value of the antiderivative at 0 is added to \(r(0)\) instead of taken from it.",
            "wrong-constant",
        ),
        "factor": (
            "the antiderivative has the wrong factor: differentiate it to check.",
            CHAIN,
        ),
    }
    pool = _by_slip(key, built, kinds, vector(built(1, None), built(0, None)))
    return offered(
        [
            rf"A function \(r\) has the derivative below, and "
            rf"\(r(0) = {vector(*map(str, start))}\).",
            shown(rf"r'(t) = {pair(f[0], g[0])}"),
            WHICH_R,
        ],
        key,
        "Each component is integrated, with its own constant.",
        placed(rng, key, pool),
        work(
            "Integrate each component and choose its constant so that r(0) is right.",
            rf"r(t) = {key}",
        ),
    )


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
    """r from r'', r'(0) and r(0): slips in the two constants."""
    f, g = _acceleration(rng), _acceleration(rng)
    if not (f[2] or f[3]) or not (g[2] or g[3]):
        raise Reject("a component whose constants need no work")
    slope, place = _start(rng), _start(rng)
    if slope == place:
        raise Reject("one vector twice")

    def built(i: int, kind: str | None) -> str:
        _, terms, at_0, rise = (f, g)[i]
        first, second = slope[i] - rise, place[i] - at_0
        if kind == "place as given":
            second = place[i]
        if kind == "slope as given":
            first = slope[i]
        if kind == "both as given":
            first, second = slope[i], place[i]
        if kind == "exchanged":
            first, second = place[i] - rise, slope[i] - at_0
        if kind == "exchanged and as given":
            first, second = place[i], slope[i]
        if kind == "no t":
            first = 0
        return said([*terms, (first, "t"), (second, "")])

    key = vector(built(0, None), built(1, None))
    given = "is taken as given, though the antiderivative is not 0 at 0."
    kinds = {
        "place as given": (rf"the number from \(r(0)\) {given}", "wrong-constant"),
        "slope as given": (rf"the number from \(r'(0)\) {given}", "wrong-constant"),
        "both as given": (
            "both constants are taken as given, though the antiderivatives are not 0 at 0.",
            "wrong-constant",
        ),
        "exchanged": (r"\(r'(0)\) and \(r(0)\) are exchanged.", "wrong-constant"),
        "exchanged and as given": (
            r"\(r'(0)\) and \(r(0)\) are exchanged and taken as the constants.",
            "wrong-constant",
        ),
        "no t": ("the first constant of integration is missing.", "wrong-constant"),
    }
    pool = _by_slip(key, built, kinds, vector(built(1, None), built(0, None)))
    return offered(
        [
            rf"A function \(r\) has the second derivative below, with "
            rf"\(r'(0) = {vector(*map(str, slope))}\) and "
            rf"\(r(0) = {vector(*map(str, place))}\).",
            shown(rf"r''(t) = {pair(f[0], g[0])}"),
            WHICH_R,
        ],
        key,
        "Two integrations, each with its own constant vector.",
        placed(rng, key, pool),
        work("Integrate twice, and fit a new constant each time.", rf"r(t) = {key}"),
    )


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
