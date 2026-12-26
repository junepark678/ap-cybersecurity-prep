r"""Variants for Calculus BC, ``bc-u5-evt-critical``.

``t1`` mixes typed numbers and choices; every form takes two steps or more, so none is easy.
Medium: the greatest or least critical point of a cubic; an absolute extreme value of a quadratic
or a cubic on a closed interval; which numbers are critical points of f, given f' and the domain
of f; a constant found from an extreme value. Hard: the difference of the two extreme values.

The four sets of the critical point form hold the same numbers in every draw: the zero of one
factor, and with it none, one or both of two special points, one where f' does not exist and one
where f' is zero. The domain printed in the stem decides which of the two count, each case as
often as the others, so the options alone say nothing.

``draw`` starts from the critical points. ``solve`` reads the print and works by numbers: it
looks for changes of sign of the derivative and compares the values at them and at the ends, and
for the sets it tests each number that the options name against the domain.
"""

from __future__ import annotations

import math
import re
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import Draft, Printed, Reject, Template, formulas, plain_text
from apcy.trainer.templates.bc._shared import drawn, factor, match, nonzero, poly, unprinted, work
from apcy.trainer.templates.bc._u5_u8 import asked, drawn_curve
from apcy.trainer.templates.bc._u5_u8_draw import four, number
from apcy.trainer.templates.bc._u5_u8_read import function, grid, settled, sign_changes

SKILL = "bc-u5-evt-critical"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

ENDS = "ends-forgotten"
PLACE = "place-for-value"
DOMAIN = None  # no trap of its own on the sheet
UNDEFINED = "derivative-undefined"

FUNCTION = r"The function \(f\) is defined by \(f(x) = {}\)."
CRITICAL = r"What is the {} critical point of \(f\)?"
VALUE = r"What is the absolute {} value of \(f\) on \([{}, {}]\)?"
POINTS = r"Which gives all the critical points of \(f\)?"
CONSTANT = (
    r"Let \(f(x) = {} + k\), where \(k\) is a constant. The absolute {} value of \(f\) on "
    r"\([{}, {}]\) is \({}\)."
)
FIND_K = r"What is the value of \(k\)?"
RANGE = r"What is \(M - m\)?"


def _sign(value) -> int:
    return (value > 0) - (value < 0)


def _at(coefficients, x) -> Fraction:
    total = Fraction(0)
    for c in coefficients:
        total = total * x + c
    return total


def _cubic(rng: Random) -> tuple:
    """(coefficients, the two critical points) of a cubic with critical points p < q."""
    p, q = sorted(rng.sample(range(-4, 5), 2))
    if (p + q) % 2:
        raise Reject("fractional coefficients")
    a = rng.choice((1, -1, 2))
    # f' = 3a(x - p)(x - q)
    b = Fraction(-3 * a * (p + q), 2)
    c = 3 * a * p * q
    d = rng.randint(-9, 9)
    return (a, int(b), c, d), (p, q)


def _interval(rng: Random, points) -> tuple[int, int]:
    """A closed interval with whole ends that holds at least one of the points, an end of the
    interval being no critical point."""
    low = rng.randint(min(points) - 3, max(points))
    high = rng.randint(low + 2, max(points) + 3)
    if low in points or high in points or not any(low < p < high for p in points):
        raise Reject("an end that is a critical point, or none inside")
    return low, high


def _candidates(coefficients, points, low: int, high: int) -> dict:
    """x to f(x) at the ends and the critical points inside."""
    xs = [low, high, *(p for p in points if low < p < high)]
    return {x: _at(coefficients, x) for x in xs}


def _extreme_draft(rng: Random, coefficients, points, shown: str, identity: str) -> Draft:
    low, high = _interval(rng, points)
    word = rng.choice(("maximum", "minimum"))
    best = max if word == "maximum" else min
    values = _candidates(coefficients, points, low, high)
    key = best(values.values())
    places = [x for x, v in values.items() if v == key]
    inside = [p for p in points if low < p < high]
    # half of the draws have the extreme at an end
    at_end = places[0] in (low, high)
    if at_end != (rng.random() < 0.5):
        raise Reject("keeps the two places even")
    slips = [
        (places[0], rf"This is where the absolute {word} is, not its value.", PLACE),
    ]
    if at_end:
        slips += [
            (
                best(_at(coefficients, p) for p in inside),
                rf"This looks at the critical points only. The ends \(x = {low}\) and "
                rf"\(x = {high}\) count too.",
                ENDS,
            )
        ]
    else:
        slips += [
            (
                best(_at(coefficients, low), _at(coefficients, high)),
                r"This looks at the ends only. A critical point inside gives a "
                rf"{'larger' if word == 'maximum' else 'smaller'} value.",
                ENDS,
            )
        ]
    slips += [
        (
            _at(coefficients, x),
            rf"This is \(f({x})\), but it is not the {word} on the interval.",
            None,
        )
        for x in (*inside, low, high)
        if _at(coefficients, x) != key
    ]
    slips += [
        (
            _at(coefficients, p),
            rf"\(x = {p}\) is outside \([{low}, {high}]\), so \(f\) does not take that value "
            "there.",
            DOMAIN,
        )
        for p in points
        if not low < p < high
    ]
    listed = ", ".join(rf"f({x}) = {values[x]}" for x in sorted(values))
    return number(
        [FUNCTION.format(shown), VALUE.format(word, low, high)],
        key,
        slips,
        [
            "Compare the values at the critical points inside the interval and at the two ends.",
            rf"\({listed}\), so the {word} is \({key}\).",
        ],
        identity=f"{identity} {low} {high} {word}",
    )


def _shape(coefficients: tuple) -> tuple:
    """The coefficients of x^3, x^2 and x without a common factor: a multiple of a cubic has the
    same critical points."""
    common = math.gcd(*coefficients[:3]) or 1
    return tuple(c // common for c in coefficients[:3])


# -- medium: one function, two steps ------------------------------------------


def _m_critical(rng: Random) -> Draft:
    coefficients, (p, q) = _cubic(rng)
    word = rng.choice(("greatest", "least"))
    key, other = (q, p) if word == "greatest" else (p, q)
    a, b = coefficients[0], coefficients[1]
    middle = Fraction(p + q, 2)
    slips = [
        (other, rf"This is the other zero of \(f'\). Take the {word} one.", None),
        (-key, "This reads the zero of a factor with the wrong sign.", None),
        (middle, r"This is where \(f''(x) = 0\). A critical point has \(f'(x) = 0\).", None),
        (p + q, r"This is the sum of the two critical points.", None),
    ]
    derived = mathwrite.polynomial({2: 3 * a, 1: 2 * b, 0: coefficients[2]})
    return number(
        [FUNCTION.format(poly(*coefficients)), CRITICAL.format(word)],
        key,
        slips,
        work(
            r"Solve \(f'(x) = 0\).",
            rf"f'(x) = {derived} = {3 * a}{factor(p)}{factor(q)}",
        ),
        identity=f"critical {_shape(coefficients)} {word}",
    )


def _m_quadratic(rng: Random) -> Draft:
    a = rng.choice((1, -1, 2, -2))
    h = rng.randint(-4, 4)
    k = rng.randint(-9, 9)
    coefficients = (a, -2 * a * h, a * h * h + k)
    return _extreme_draft(rng, coefficients, (h,), poly(*coefficients), f"quadratic {a} {h}")


# -- medium -----------------------------------------------------------------


def _m_points(rng: Random) -> Draft:
    a, p, q = rng.sample(range(-7, 8), 3)
    # p: f' does not exist there; q: f' is zero there; a: a critical point in every case
    keep_p, keep_q = rng.choice((True, False)), rng.choice((True, False))
    # q lies beyond the other two in every case, so that its place says nothing
    side = 1 if q < min(a, p) - 1 else -1 if q > max(a, p) + 1 else 0
    if not side:
        raise Reject("no room for the end of a domain")
    m = q + side
    numerator = factor(a) + factor(q)
    printed = rf"\frac{{{numerator}}}{{\sqrt[3]{{{mathwrite.shift('x', p)}}}}}"
    relation = ">" if side > 0 else "<"
    hole = rf"x \neq {p}"
    if keep_p and keep_q:
        domain = r"\(f\) is continuous for all real numbers \(x\)"
    elif keep_q:
        domain = rf"The domain of \(f\) is all \({hole}\), and \(f\) is continuous on it"
    elif keep_p:
        domain = rf"The domain of \(f\) is all \(x {relation} {m}\), and \(f\) is continuous on it"
    else:
        domain = (
            rf"The domain of \(f\) is all \(x {relation} {m}\) with \({hole}\), and \(f\) is "
            "continuous on it"
        )

    def shown(*values) -> str:
        listed = ", ".join(rf"\(x = {v}\)" for v in sorted(values))
        return listed + (" only" if len(values) == 1 else "")

    def told(has_p: bool, has_q: bool) -> str:
        said = []
        for value, has, keep, text in (
            (p, has_p, keep_p, rf"\(f'\) does not exist at {p}"),
            (q, has_q, keep_q, rf"\(f'({q}) = 0\)"),
        ):
            if has and not keep:
                said.append(rf"\(x = {value}\) is not in the domain of \(f\)")
            elif keep and not has:
                said.append(rf"{text}, and \(x = {value}\) is in the domain")
        return ". ".join(s[0].upper() + s[1:] if s[0] != "\\" else s for s in said) + "."

    cases = {
        (x, y): shown(*[a, *([p] if x else []), *([q] if y else [])])
        for x in (True, False)
        for y in (True, False)
    }
    order = [(keep_p, keep_q), *(c for c in cases if c != (keep_p, keep_q))]
    rows = []
    for case in order:
        if case == (keep_p, keep_q):
            feedback = (
                r"A critical point is a point of the domain where \(f'\) is 0 or does not exist."
            )
            rows.append((cases[case], feedback, None))
        else:
            trap = DOMAIN if (case[0] and not keep_p) or (case[1] and not keep_q) else UNDEFINED
            rows.append((cases[case], told(*case), trap))
    zero_q = rf"\(f'\) is zero at \(x = {a}\) and \(x = {q}\) and does not exist at \(x = {p}\)."
    return four(
        [domain + rf", and \(f'(x) = {printed}\).", POINTS],
        rows,
        [
            "A critical point is a point of the domain where the derivative is 0 or does not "
            "exist.",
            zero_q + " Keep those that are in the domain.",
        ],
        identity=f"points {a} {p} {q} {keep_p} {keep_q} {side}",
    )


def _m_cubic(rng: Random) -> Draft:
    coefficients, points = _cubic(rng)
    return _extreme_draft(
        rng, coefficients, points, poly(*coefficients), f"cubic {coefficients[:3]}"
    )


# -- hard -------------------------------------------------------------------


def _h_constant(rng: Random) -> Draft:
    coefficients, points = _cubic(rng)
    *front, d = coefficients
    base = (*front, 0)
    low, high = _interval(rng, points)
    word = rng.choice(("maximum", "minimum"))
    best = max if word == "maximum" else min
    values = _candidates(base, points, low, high)
    extreme = best(values.values())
    k = nonzero(rng, -12, 12)
    target = extreme + k
    if abs(target) > 60 or target == 0:
        raise Reject("an awkward target")
    others = [x for x in values if values[x] != extreme]
    slips = [
        (
            target - values[x],
            rf"This makes \(f({x})\) equal to {target}, but \(x = {x}\) does not give the "
            rf"{word}.",
            None if x in (low, high) else ENDS,
        )
        for x in others
    ]
    slips += [
        (extreme - target, r"The sign is wrong: add \(k\) to the value and solve.", None),
        (target, r"This is the value of \(f\), not the constant.", None),
    ]
    shown = poly(*base)
    listed = ", ".join(rf"f({x}) = {values[x]} + k" for x in sorted(values))
    return number(
        [CONSTANT.format(shown, word, low, high, target), FIND_K],
        k,
        slips,
        [
            rf"Compare the candidates: \({listed}\).",
            rf"The {word} is \({extreme} + k = {target}\), so \(k = {k}\).",
        ],
        identity=f"constant {base} {low} {high} {word}",
    )


def _taken(value) -> str:
    """A number that is subtracted, in parentheses where it has a sign."""
    return f"({value})" if value < 0 else str(value)


def _h_range(rng: Random) -> Draft:
    coefficients, points = _cubic(rng)
    low, high = _interval(rng, points)
    values = _candidates(coefficients, points, low, high)
    top, bottom = max(values.values()), min(values.values())
    ends = (_at(coefficients, low), _at(coefficients, high))
    key = top - bottom
    if key == abs(ends[1] - ends[0]):
        raise Reject("the ends alone give it")
    slips = [
        (
            abs(ends[1] - ends[0]),
            r"This takes the difference of the two ends. The greatest and least values can be "
            "inside.",
            ENDS,
        ),
        (top, r"This is \(M\). Subtract the least value.", None),
        (top + bottom, r"This adds the two values. The question asks for \(M - m\).", None),
        (bottom, r"This is \(m\). Subtract it from the greatest value.", None),
    ]
    listed = ", ".join(rf"f({x}) = {values[x]}" for x in sorted(values))
    return number(
        [
            FUNCTION.format(poly(*coefficients)),
            rf"Let \(M\) and \(m\) be the absolute maximum and minimum values of \(f\) on "
            rf"\([{low}, {high}]\).",
            RANGE,
        ],
        key,
        slips,
        [
            "Compare the values at the critical points inside the interval and at the two ends.",
            rf"\({listed}\), so \(M - m = {top} - {_taken(bottom)} = {key}\).",
        ],
        identity=f"range {_shape(coefficients)} {low} {high}",
    )


_T1 = {
    "medium": (_m_critical, _m_quadratic, _m_points, _m_cubic, _h_constant),
    "hard": (_h_range,),
}


def draw(rng: Random, level: str) -> Draft:
    return drawn([unprinted(f) for f in _T1[level]], rng, level)


# -- solving ------------------------------------------------------------------

_TEX = r"((?:(?!\\\)).)*)"
_FUNCTION = r"The function \\\(f\\\) is defined by \\\(f\(x\) = " + _TEX + r"\\\)\."
_VALUE = (
    r"What is the absolute (maximum|minimum) value of \\\(f\\\) on \\\(\[(-?\d+), (-?\d+)\]\\\)\?"
)


def _extreme(f, low: int, high: int, word: str) -> mpmath.mpf:
    """The greatest or least value of f on [low, high]: at the ends and where f' changes
    sign."""
    low, high = mpmath.mpf(low), mpmath.mpf(high)
    inner = [low + (high - low) * (i + mpmath.mpf("0.37")) / 400 for i in range(400)]
    turns = [x for x, _ in sign_changes(lambda x: mpmath.diff(f, x), inner)]
    best = max if word == "maximum" else min
    return best(f(x) for x in (low, high, *turns))


def _points(q: Printed) -> list[str]:
    stem = plain_text([q.stem[0]])
    found = match(
        r"(.*), and \\\(f'\(x\) = " + _TEX + r"\\\)\.",
        stem,
    )
    domain, formula = found[1], found[2]
    hole = re.search(r"x \\neq (-?\d+)", domain)
    bound = re.search(r"x ([<>]) (-?\d+)", domain)
    shape = (
        r"\\\(f\\\) is continuous for all real numbers \\\(x\\\)|The domain of \\\(f\\\) is all "
        r"\\\(x (?:\\neq -?\d+|[<>] -?\d+)\\\)(?: with \\\(x \\neq -?\d+\\\))?, and \\\(f\\\) is "
        r"continuous on it"
    )
    match(shape, domain)

    def within(x: int) -> bool:
        if hole and x == int(hole[1]):
            return False
        if bound:
            return x > int(bound[2]) if bound[1] == ">" else x < int(bound[2])
        return True

    derivative = function(formula)
    # an even root of a negative number has no real value: such a stem contradicts its domain
    for x in grid(-12, 12, 48):
        if within(x) and abs(mpmath.im(derivative(x))) > mpmath.mpf("1e-9"):
            raise ValueError("f' is not real on the domain")

    def critical(x: int) -> bool:
        try:
            return within(x) and abs(derivative(mpmath.mpf(x))) < mpmath.mpf("1e-9")
        except (ArithmeticError, ValueError):
            return within(x)

    every = set()
    listed = {}
    for identifier, content in q.options:
        values = {int(match(r"x = (-?\d+)", tex)[1]) for tex in formulas(content)}
        listed[identifier] = values
        every |= values
    # every whole number that could be one, listed or not
    truth = {x for x in every | set(range(-30, 31)) if critical(x)}
    return [identifier for identifier, values in listed.items() if values == truth]


def solve(q: Printed):
    last = plain_text([q.stem[-1]])
    if last == r"Which gives all the critical points of \(f\)?":
        return _points(q)
    if last == r"What is the value of \(k\)?":
        found = match(
            r"Let \\\(f\(x\) = (.*?) \+ k\\\), where \\\(k\\\) is a constant\. The absolute "
            r"(maximum|minimum) value of \\\(f\\\) on \\\(\[(-?\d+), (-?\d+)\]\\\) is "
            r"\\\((-?\d+)\\\)\.",
            plain_text([q.stem[0]]),
        )
        f = function(found[1])
        return settled(int(found[5]) - _extreme(f, int(found[3]), int(found[4]), found[2]))
    text = plain_text([q.stem[0]])
    f = function(match(_FUNCTION, text)[1])
    if last == r"What is \(M - m\)?":
        found = match(
            r"Let \\\(M\\\) and \\\(m\\\) be the absolute maximum and minimum values of "
            r"\\\(f\\\) on \\\(\[(-?\d+), (-?\d+)\]\\\)\.",
            plain_text([q.stem[1]]),
        )
        low, high = int(found[1]), int(found[2])
        return int(
            mpmath.nint(_extreme(f, low, high, "maximum") - _extreme(f, low, high, "minimum"))
        )
    if found := re.fullmatch(r"What is the (greatest|least) critical point of \\\(f\\\)\?", last):
        zeros = [x for x, _ in sign_changes(lambda x: mpmath.diff(f, x), grid(-20, 20, 800))]
        return settled(max(zeros) if found[1] == "greatest" else min(zeros))
    found = match(_VALUE, last)
    value = _extreme(f, int(found[2]), int(found[3]), found[1])
    return settled(value)


TEMPLATES = [
    Template(
        "t1",
        1,
        ("medium", "hard"),
        draw,
        solve,
        est_seconds={"medium": 80, "hard": 110},
        author=AUTHOR,
        count={"medium": 20, "hard": 12},
    ),
]


# -- machine checks of the hand-written questions ------------------------------

_SHOWN_F = r"The graph of a function \(f\) is shown for \(-3 \le x \le 4\)."
_SHOWN_D = (
    r"The graph of \(f'\) is shown for \(0 \le x \le 8\), and \(f(0) = §\). The function "
    r"\(f\) is continuous."
)


def _s03(q, found) -> int:
    return round(min(y for _, y in drawn_curve(SKILL, q)))


def _s04(q, found) -> int:
    (rows,) = [block["rows"] for block in q.stem if block["type"] == "table"]
    return max(int(value) for _, value in rows)


def _s05(q, found) -> int:
    """The corners of the drawn graph, which has no level piece."""
    points = drawn_curve(SKILL, q)
    slopes = [(y1 - y0) / (x1 - x0) for (x0, y0), (x1, y1) in zip(points, points[1:])]
    return sum(abs(a - b) > 1e-6 for a, b in zip(slopes, slopes[1:]))


def _s14(q, found) -> int:
    return round(max(drawn_curve(SKILL, q), key=lambda point: point[1])[0])


def _heights(q, start: int) -> list:
    """(x, f(x)) at many points, f' integrated from the drawing."""
    points = drawn_curve(SKILL, q)

    def slope(x):
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            if x0 <= x <= x1:
                return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        raise ValueError("outside the drawing")

    found, total = [(0.0, float(start))], float(start)
    for i in range(800):
        total += slope((i + 0.5) / 100) / 100
        found.append(((i + 1) / 100, total))
    return found


def _s10(q, found) -> int:
    return round(max(value for _, value in _heights(q, int(found[1]))))


def _s11(q, found) -> int:
    return round(min(_heights(q, int(found[1])), key=lambda row: row[1])[0])


def _option_at(q, value) -> str:
    (only,) = [
        identifier
        for identifier, content in q.options.items()
        if abs(mathread.read_expr(formulas(content)[0])() - value) < mpmath.mpf("1e-9")
    ]
    return only


def _s09(q, found) -> str:
    f = function(found[1])
    return _option_at(q, _extreme(f, int(found[2]), int(found[3]), "minimum"))


def _s12(q, found) -> str:
    f = function(found[1])
    return _option_at(q, _extreme(f, int(found[2]), int(found[3]), "maximum"))


def _s13(q, found) -> str:
    f = function(found[1])
    return _option_at(q, _extreme(f, 0, 2 * mpmath.pi, "maximum"))


def _s17(q, found) -> Fraction:
    f = function(found[1])
    a, b = int(found[2]), int(found[3])
    return settled(min(f(a + mpmath.mpf(b - a) * i / 4000) for i in range(4001)))


def _s18(q, found) -> Fraction:
    a, b, at, value = (int(found[i]) for i in (1, 2, 3, 4))
    if (a, b) != (int(found[5]), int(found[6])):
        raise ValueError("two different intervals")
    points = drawn_curve(SKILL, q, "f")

    def slope(x):
        (x0, y0), (x1, y1) = next(p for p in zip(points, points[1:]) if p[0][0] <= x <= p[1][0])
        return y0 + (x - x0) * (y1 - y0) / (x1 - x0)

    step = 0.001
    running, low, known = 0.0, 0.0, None
    for i in range(round((b - a) / step) + 1):
        x = a + i * step
        if known is None and x >= at - 1e-9:
            known = running
        low = min(low, running)
        if x < b - 1e-9:
            running += slope(x + step / 2) * step
    return Fraction(round(value - known + low, 2)).limit_denominator(100)


CHECKS = {
    "s03": asked(
        _SHOWN_F, r"What is the absolute minimum value of \(f\) on \([-3, 4]\)?", check=_s03
    ),
    "s04": asked(
        r"The function \(f\) is differentiable, and \(f'(x) = 0\) on \((-2, 5)\) only at "
        r"\(x = 0\) and \(x = 3\). The table gives some values of \(f\).",
        r"What is the absolute maximum value of \(f\) on \([-2, 5]\)?",
        check=_s04,
    ),
    "s05": asked(
        r"Here is the graph of \(f\) on \([-3, 4]\), made of straight pieces.",
        r"How many critical points does \(f\) have in the interval \((-3, 4)\)?",
        check=_s05,
    ),
    "s09": asked(
        r"Let \(f(x) = §\).",
        r"What is the absolute minimum value of \(f\) on \([§, §]\)?",
        check=_s09,
    ),
    "s10": asked(
        _SHOWN_D, r"What is the absolute maximum value of \(f\) on \([0, 8]\)?", check=_s10
    ),
    "s11": asked(
        r"A continuous function \(f\) starts at \(f(0) = §\), and its derivative is drawn for "
        r"\(0 \le x \le 8\).",
        r"At what value of \(x\) does \(f\) have its absolute minimum on \([0, 8]\)?",
        check=_s11,
    ),
    "s12": asked(
        r"Let \(f(x) = §\).",
        r"What is the absolute maximum value of \(f\) on \([§, §]\)?",
        check=_s12,
    ),
    "s13": asked(
        r"Let \(f(x) = §\) for \(0 \le x \le 2\pi\).",
        r"What is the absolute maximum value of \(f\) on \([0, 2\pi]\)?",
        check=_s13,
    ),
    "s14": asked(
        _SHOWN_F,
        r"At what value of \(x\) does \(f\) have its absolute maximum on \([-3, 4]\)?",
        check=_s14,
    ),
    "s17": asked(
        r"Let \(f(x) = §\). What is the absolute minimum value of \(f\) on \([§, §]\)?",
        check=_s17,
    ),
    "s18": asked(
        r"The function \(f\) is continuous, its derivative is shown for \(§ \le x \le §\), "
        r"and \(f(§) = §\). What is the absolute minimum value of \(f\) on \([§, §]\)?",
        check=_s18,
    ),
}
