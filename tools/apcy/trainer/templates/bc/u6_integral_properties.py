r"""Variants for Calculus BC, ``bc-u6-integral-properties``.

``t1`` is typed: splitting and combining integrals (easy), reversed limits with an added constant
or a middle piece (medium), an even or odd function or a shifted graph (hard). ``t2`` is chosen:
which statement always holds (easy), which expression is equal (medium), a value that may not be
determined, or the integral of an absolute value (hard).

``draw`` uses the rules. ``solve`` uses none: it builds functions that have the printed integrals
and integrates what is asked for each of them, and it tries every printed statement on several
pairs of functions.
"""

from __future__ import annotations

import re
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import (
    Draft,
    Printed,
    Reject,
    Template,
    formulas,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.bc._shared import chosen, nonzero, work
from apcy.trainer.templates.bc._u6 import (
    by_level,
    definite,
    options,
    seldom,
    three,
    value_typed,
    when_asked,
)

SKILL = "bc-u6-integral-properties"
AUTHOR = "sonnet-5.6"

PIECES = "interval-order"
CONSTANT = "constant-term"
FALSE = "false-rule"
AREA = "area-sign"

VALUE = "What is the value of this integral?"
UNKNOWN = "It cannot be found from what is given."


def _int(low, high, body: str = "f(x)") -> str:
    return definite(low, high, body)


def _joined(first: str, second: str) -> str:
    return f"{first} - {second[1:]}" if second.startswith("-") else f"{first} + {second}"


def _given(*rows) -> str:
    """``Suppose that \\(...\\) and \\(...\\).``"""
    said = " and ".join(rf"\({left} = {right}\)" for left, right in rows)
    return f"Suppose that {said}."


def _typed(given: str, asked: str, key, mistakes, steps) -> Draft:
    return value_typed(
        [paragraph(given), math(asked, display=True), paragraph(VALUE)],
        key,
        mistakes,
        steps,
        printed=f"{given} {asked}",
    )


# -- t1 easy ----------------------------------------------------------------


def _split(rng: Random) -> Draft:
    """Join two pieces, or take one piece from the whole."""
    a = rng.randint(-4, 3)
    b = a + rng.randint(1, 4)
    c = b + rng.randint(1, 4)
    one, two = nonzero(rng, -12, 15), nonzero(rng, -12, 15)
    if rng.random() < 0.5:
        given = _given((_int(a, b), one), (_int(b, c), two))
        asked, key = _int(a, c), one + two
        wrong = [
            (one - two, "Pieces that follow each other are added.", PIECES),
            (two - one, "Pieces that follow each other are added.", PIECES),
            (-(one + two), "The limits run upward here, as in both pieces.", PIECES),
            (one, rf"This is only the piece up to {b}.", PIECES),
        ]
        rule = rf"{_int(a, c)} = {one} + {mathwrite.number(two) if two > 0 else f'({two})'}"
    else:
        total = one + two
        if not total:
            raise Reject("a zero")
        given = _given((_int(a, c), total), (_int(a, b), one))
        asked, key = _int(b, c), two
        wrong = [
            (total + one, "Take the first piece away from the whole.", PIECES),
            (one - total, "It is the whole minus the piece, not the other way round.", PIECES),
            (total, "This is the whole interval.", PIECES),
            (-(total + one), "Take the first piece away from the whole.", PIECES),
        ]
        rule = rf"{_int(b, c)} = {total} - {one if one > 0 else f'({one})'}"
    return _typed(given, asked, key, wrong, work("Integrals over adjoining intervals add.", rule))


def _multiple(rng: Random) -> Draft:
    """A difference of multiples of two functions."""
    a = rng.randint(-3, 3)
    b = a + rng.randint(2, 6)
    one, two = nonzero(rng, -9, 9), nonzero(rng, -9, 9)
    k, m = rng.choice((2, 3, 4, 5)), rng.choice((2, 3, 4))
    body = rf"\left({k} f(x) - {m} g(x)\right)"
    key = k * one - m * two
    wrong = [
        (k * one + m * two, "The second term is subtracted.", FALSE),
        (one - two, "Each constant multiplies its own integral.", CONSTANT),
        (k * (one - two), rf"The second integral is multiplied by {m}, not by {k}.", CONSTANT),
        (m * two - k * one, "The order of the difference was turned round.", PIECES),
        (k * one - two, rf"The {m} in front of g was lost.", CONSTANT),
    ]
    return _typed(
        _given((_int(a, b), one), (_int(a, b, "g(x)"), two)),
        _int(a, b, body),
        key,
        wrong,
        work(
            "An integral of a sum splits, and a constant factor comes out.",
            rf"{k}({one}) - {m}({two}) = {key}",
        ),
    )


# -- t1 medium --------------------------------------------------------------


def _reverse(rng: Random) -> Draft:
    """Limits swapped, and a constant inside."""
    a = rng.randint(-4, 3)
    b = a + rng.randint(2, 7)
    value, c = nonzero(rng, -12, 15), nonzero(rng, -6, 6)
    width = b - a
    body = rf"\left(f(x) {'+' if c > 0 else '-'} {abs(c)}\right)"
    key = -(value + c * width)
    wrong = [
        (value + c * width, "The limits run downward, so the sign changes.", PIECES),
        (-value + c, "The constant is integrated over the whole interval.", CONSTANT),
        (-value + c * width, "The sign changes for the constant too.", PIECES),
        (-(value + c), "The constant is integrated over the whole interval.", CONSTANT),
    ]
    return _typed(
        _given((_int(a, b), value)),
        _int(b, a, body),
        key,
        wrong,
        work(
            "Swap the limits and change the sign, then integrate the constant over the width.",
            rf"-\left({value} + {c if c > 0 else f'({c})'} \cdot {width}\right) = {key}",
        ),
    )


def _middle(rng: Random) -> Draft:
    """A piece in the middle from the whole and two ends, one of them printed backwards."""
    a = rng.randint(-3, 2)
    b = a + rng.randint(1, 3)
    c = b + rng.randint(1, 3)
    d = c + rng.randint(1, 3)
    total, left, right = nonzero(rng, -9, 15), nonzero(rng, -9, 9), nonzero(rng, -9, 9)
    # The last is given from d down to c.
    key = total - left + right
    wrong = [
        (total - left - right, rf"The limits run from {d} down to {c}: change that sign.", PIECES),
        (total + left - right, "Both end pieces are taken away from the whole.", PIECES),
        (total + left + right, "Both end pieces are taken away from the whole.", PIECES),
        (total - left, rf"The piece from {c} to {d} is still in this.", PIECES),
        (left - right, "Start from the whole integral.", PIECES),
    ]
    return _typed(
        _given((_int(a, d), total), (_int(a, b), left), (_int(d, c), right)),
        _int(b, c),
        key,
        wrong,
        work(
            "The middle is the whole less both ends; a backwards integral has the other sign.",
            rf"{_int(c, d)} = {-right}",
            rf"{total} - ({left}) - ({-right}) = {key}",
        ),
    )


# -- t1 hard ----------------------------------------------------------------


def _parity(rng: Random) -> Draft:
    """An even or odd f, one integral across 0 and one from 0."""
    even = rng.random() < 0.5
    a = rng.randint(1, 4)
    b = a + rng.randint(1, 4)
    across, right = nonzero(rng, -12, 15), nonzero(rng, -12, 15)
    name = "even" if even else "odd"
    given = rf"The function \(f\) is {name}. " + _given((_int(-a, b), across), (_int(0, b), right))
    if even:
        inner = across - right
        key = 2 * inner
        wrong = [
            (
                inner,
                rf"This is the integral from 0 to {a}. An even f gives the same on the left.",
                PIECES,
            ),
            (
                across - 2 * right,
                rf"Only the part from \(-{a}\) to 0 has a mirror image here.",
                PIECES,
            ),
            (0, "An even function does not cancel across 0: an odd one does.", PIECES),
            (2 * (right - across), "The order of the difference is turned round.", PIECES),
            (2 * right, rf"This goes up to {b}, not to {a}.", PIECES),
        ]
        asked = _int(-a, a)
        rule = rf"{_int(-a, 0)} = {across} - ({right}) = {inner}"
        words = "An even f has the same integral on both sides of 0."
    else:
        key = right - across
        wrong = [
            (
                across - right,
                rf"An odd f has on \(-{a}\) to 0 the negative of its integral from 0 to {a}.",
                PIECES,
            ),
            (
                across + right,
                rf"Take the integral from \(-{a}\) to {b} away from the one from 0 to {b}.",
                PIECES,
            ),
            (0, rf"The interval from 0 to {a} is not symmetric about 0.", PIECES),
            (across, rf"This is the integral from {a} to {b}.", PIECES),
            (-right - across, "Check the sign of each piece.", PIECES),
        ]
        asked = _int(0, a)
        rule = rf"{_int(a, b)} = {across}, \quad {right} - ({across}) = {key}"
        words = "For an odd f the parts on the two sides of 0 cancel."
    stem = [paragraph(given), math(asked, display=True), paragraph(VALUE)]
    return value_typed(stem, key, wrong, work(words, rule), printed=f"{given} {asked}")


def _shift(rng: Random) -> Draft:
    """f(x - h) over shifted limits, scaled, with a constant."""
    a = rng.randint(-2, 3)
    b = a + rng.randint(2, 5)
    h = rng.choice((1, 2, 3, 4)) * rng.choice((1, -1))
    value, k, c = nonzero(rng, -9, 12), rng.choice((2, 3, 4)), nonzero(rng, -5, 5)
    inner = mathwrite.shift("x", h)
    body = rf"\left({k} f\left({inner}\right) {'+' if c > 0 else '-'} {abs(c)}\right)"
    width = b - a
    key = k * value + c * width
    wrong = [
        (k * value + c, "The constant is integrated over the whole interval.", CONSTANT),
        (value + c * width, rf"The factor {k} was lost.", CONSTANT),
        (k * (value + c * width), "Only f is multiplied by the factor in front of it.", CONSTANT),
        (
            k * value + c * width + k * h * width,
            "A shift of the graph does not change the area.",
            PIECES,
        ),
        (k * value, "The constant has its own integral.", CONSTANT),
    ]
    return _typed(
        _given((_int(a, b), value)),
        _int(a + h, b + h, body),
        key,
        wrong,
        work(
            "The graph and the interval move together, so the area of f is unchanged.",
            rf"\int_{{{a + h}}}^{{{b + h}}} f\left({inner}\right)\,dx = {value}",
            rf"{k}({value}) + ({c}) \cdot {width} = {key}",
        ),
    )


# -- t2 easy ----------------------------------------------------------------


def _laws(a: int, b: int, c: int, k: int) -> tuple:
    """(true statements, false statements with what is wrong) on printed limits."""
    f, g = "f(x)", "g(x)"
    whole, other = _int(a, b), _int(a, b, g)
    true = [
        rf"{_int(a, b, rf'\left({f} + {g}\right)')} = {whole} + {other}",
        rf"{_int(a, b, rf'\left({f} - {g}\right)')} = {whole} - {other}",
        rf"{_int(a, b, f'{k} {f}')} = {k} {whole}",
        rf"{_int(b, a)} = -{whole}",
        rf"{_int(a, c)} + {_int(c, b)} = {whole}",
    ]
    false = [
        (rf"{_int(a, b, f'{f} {g}')} = {whole} \cdot {other}", "A product does not split.", FALSE),
        (
            rf"{_int(a, b, rf'\left({f} + {k}\right)')} = {whole} + {k}",
            "The constant is integrated over the interval.",
            CONSTANT,
        ),
        (
            rf"{_int(a, b, rf'\left|{f}\right|')} = \left|{whole}\right|",
            "Not when f changes sign.",
            AREA,
        ),
        (
            rf"{_int(a, b, rf'\left({f}\right)^{{2}}')} = \left({whole}\right)^{{2}}",
            "A power does not come out.",
            FALSE,
        ),
        (
            rf"{_int(a, b, f'x {f}')} = x {whole}",
            "Only a constant comes out of an integral.",
            CONSTANT,
        ),
        (rf"{_int(b, a)} = {whole}", "Swapping the limits changes the sign.", PIECES),
        (rf"{_int(a, c)} - {_int(c, b)} = {whole}", "Adjoining pieces are added.", PIECES),
    ]
    return true, false


def _always(rng: Random) -> Draft:
    a = rng.randint(-2, 3)
    b = a + rng.randint(2, 5)
    c = rng.randint(a - 2, b + 3)
    if c in (a, b):
        raise Reject("a piece of no width")
    k = rng.choice((2, 3, 4, 5))
    true, false = _laws(a, b, c, k)
    key = rng.choice(true)
    wrong = rng.sample(false, 3)
    seldom(rng, key, [row[0] for row in wrong], "longest")
    stem = [
        paragraph(r"The functions \(f\) and \(g\) are continuous for all x."),
        paragraph("Which of these is true for every such pair?"),
    ]
    return options(
        stem,
        key,
        wrong,
        "This one holds for every pair of continuous functions.",
        work("Sums, constant factors and adjoining intervals are the rules that hold.", key),
        identity=f"{key} {[row[0] for row in sorted(wrong)]}",
    )


# -- t2 medium --------------------------------------------------------------


def _equal(rng: Random) -> Draft:
    """The integral of kf + c: the factor and the constant can each go wrong."""
    a = rng.randint(1, 4)
    b = a + rng.randint(2, 6)
    k = rng.choice((2, 3, 4, 5))
    c = nonzero(rng, -7, 7)
    body = rf"\left({k} f(x) {'+' if c > 0 else '-'} {abs(c)}\right)"
    whole = _int(a, b)
    width = b - a

    def form(front: str, tail: int) -> str:
        return _joined(front, str(tail))

    scaled, added = f"{k} {whole}", rf"{whole} + {k}"
    factor = "The factor multiplies the integral. It is not added to it."
    constant = rf"The constant is integrated from {a} to {b}, which gives {c * width}."
    key = form(scaled, c * width)
    # The other constant term is now smaller and now larger than the right one.
    other, said = rng.choice(
        (
            (c, constant),
            (c, constant),
            (c, constant),
            (c * b, f"{constant} The upper limit alone is not the width."),
            (k * c * width, f"The {k} multiplies f(x) only, not the constant."),
        )
    )
    wrong = [
        (form(scaled, other), said, CONSTANT),
        (form(added, c * width), factor, CONSTANT),
        (form(added, other), f"{factor} {said}", CONSTANT),
    ]
    stem = [math(_int(a, b, body), display=True), paragraph("Which of these is equal to it?")]
    return options(
        stem,
        key,
        wrong,
        "The factor comes out, and the constant is integrated over the interval.",
        work("Split the sum.", rf"{_int(a, b, body)} = {key}"),
    )


def _shifted(rng: Random) -> Draft:
    """Which integral has the value of the given one after a shift."""
    a = rng.randint(1, 4)
    b = a + rng.randint(2, 5)
    h = rng.choice((1, 2, 3, 5))
    way = rng.choice((1, -1))  # the sign of h in x - h
    d = way * h

    def form(shift: int, move: int) -> str:
        inner = mathwrite.shift("x", shift) if shift else "x"
        return _int(a + move, b + move, rf"f\left({inner}\right)")

    key = form(d, d)
    low, high = a + d, b + d
    feeds = rf"Here f is fed numbers from {a} to {b} only if the limits move the other way."
    pool = [
        (
            form(d, -d),
            rf"f is fed numbers from {a - 2 * d} to {b - 2 * d}, not {a} to {b}.",
            PIECES,
        ),
        (form(-d, d), rf"f is fed numbers from {a + 2 * d} to {b + 2 * d}.", PIECES),
        (
            form(0, d),
            rf"f is fed numbers from {low} to {high}: the inside was not shifted.",
            PIECES,
        ),
        (form(d, 0), rf"The inside moved and the limits did not: {feeds}", PIECES),
        (form(-d, 0), rf"f is fed numbers from {a + d} to {b + d}.", PIECES),
    ]
    wrong = three(rng, key, pool)
    seldom(rng, key, [row[0] for row in wrong], "shared", "longest", odds=0.75)
    stem = [
        math(_int(a, b), display=True),
        paragraph("Which of these has the same value for every continuous f?"),
    ]
    return options(
        stem,
        key,
        wrong,
        rf"f is fed the numbers from {a} to {b}, as before.",
        work(
            "Read off what f is fed at each limit.",
            rf"{key} = {_int(a, b)}",
        ),
    )


# -- t2 hard ----------------------------------------------------------------


def _determine(rng: Random) -> Draft:
    """A value that follows from one integral of f, or does not."""
    a = rng.randint(0, 2)
    b = a + rng.randint(2, 4)
    value = nonzero(rng, -9, 12)
    k, c = rng.choice((2, 3)), nonzero(rng, -4, 4)
    width = b - a
    known = rng.random() < 0.75
    sign = "+" if c > 0 else "-"
    if known:
        kind = rng.choice(("back", "linear", "shift"))
        if kind == "back":
            body, lo, hi = rf"{k} f(x)", b, a
            key = -k * value
            slips = [k * value, -value, value + k, -value - k, -k * value * width]
        elif kind == "linear":
            body, lo, hi = rf"\left(f(x) {sign} {abs(c)}\right)", a, b
            key = value + c * width
            slips = [value + c, value, value - c * width, value + c * b, k * value]
        else:
            h = rng.choice((1, 2, 3))
            body, lo, hi = rf"f\left(x - {h}\right)", a + h, b + h
            key = value
            slips = [value - h * width, value + h * width, value - h, value + h, -value]
        asked = _int(lo, hi, body)
    else:
        kind = rng.choice(("square", "shift", "times", "abs", "double"))
        body, lo, hi, slips = {
            "square": (
                r"\left(f(x)\right)^{2}",
                a,
                b,
                [value**2, 2 * value, value, value**2 * width],
            ),
            "shift": (
                r"f\left(x + 1\right)",
                a,
                b,
                [value + width, value, value - width, value + 1],
            ),
            "times": (r"x f(x)", a, b, [value * b, value * width, value * a + value, value]),
            "abs": (r"\left|f(x)\right|", a, b, [abs(value), -value, value, 2 * abs(value)]),
            "double": (r"f\left(2x\right)", a, b, [2 * value, value, -value, value * width]),
        }[kind]
        asked = _int(lo, hi, body)
        key = None
    numbers = list(dict.fromkeys(n for n in slips if n != key))
    rows = []
    if known:
        if len(numbers) < 2:
            raise Reject("too few slips")
        words = {
            "back": "Swapping the limits changes the sign, and the factor multiplies.",
            "linear": "The constant is integrated over the interval and added.",
            "shift": "The graph and the interval move together.",
        }[kind]
        for n in rng.sample(numbers, 2):
            rows.append((rf"It equals \({n}\).", f"{words} Check both.", CONSTANT))
        rows.append((UNKNOWN, f"It can be found. {words}", FALSE))
        right = rf"It equals \({key}\)."
    else:
        if len(numbers) < 3:
            raise Reject("too few slips")
        for n in rng.sample(numbers, 3):
            rows.append(
                (
                    rf"It equals \({n}\).",
                    "No rule of integrals gives this from what is given.",
                    FALSE,
                )
            )
        right = UNKNOWN
    stem = [
        paragraph(rf"The function \(f\) is continuous and \({_int(a, b)} = {value}\)."),
        math(asked, display=True),
        paragraph("What can be said about this integral?"),
    ]
    return options(
        stem,
        right,
        rows,
        "This follows from what is given."
        if known
        else "Two functions with the given integral can differ here.",
        work(
            "Ask whether the integral can be rewritten as the given one with constants."
            if known
            else "The integral cannot be rewritten as the given one, so f itself is needed.",
            asked,
        ),
        words=True,
    )


def _absolute(rng: Random) -> Draft:
    """The integral of |f| from two signed pieces, f changing sign once."""
    a = rng.randint(-2, 2)
    b = a + rng.randint(1, 4)
    c = b + rng.randint(1, 4)
    up = rng.random() < 0.5  # f is positive first
    one, two = rng.randint(2, 12), rng.randint(2, 12)
    first = one if up else -one
    whole = first - two if up else first + two
    if not whole or one == two:
        raise Reject("pieces that cancel")
    key = one + two
    signs = ("positive", "negative") if up else ("negative", "positive")
    said = (
        rf"The function \(f\) is {signs[0]} for \({a} < x < {b}\) and {signs[1]} for "
        rf"\({b} < x < {c}\). " + _given((_int(a, b), first), (_int(a, c), whole))
    )
    second = whole - first
    wrong_piece = abs(whole + first)
    mistakes = [
        (str(abs(whole)), "The bars act on f inside the integral, not on the result.", AREA),
        (
            str(abs(first) + wrong_piece),
            f"The second piece is the whole less the first: here it is {second}.",
            PIECES,
        ),
        (
            str(abs(first) + abs(whole) + abs(second)),
            "The whole is not a third piece. Add the two pieces only.",
            PIECES,
        ),
        (str(abs(first) + 2 * abs(second)), "The second piece was counted twice.", PIECES),
        (str(2 * abs(first) + abs(second)), "The first piece was counted twice.", PIECES),
        (str(abs(second)), rf"This is only the piece from {b} to {c}.", PIECES),
        (str(abs(first)), rf"This is only the piece from {a} to {b}.", PIECES),
    ]
    mistakes = [row for row in mistakes if int(row[0]) not in (0, key)]
    return chosen(
        rng,
        [paragraph(said), math(_int(a, c, r"\left|f(x)\right|"), display=True), paragraph(VALUE)],
        str(key),
        mistakes,
        "Each piece counts with its size.",
        work(
            "Find the second piece, then add the sizes of the two.",
            rf"{_int(b, c)} = {whole} - ({first}) = {second}",
            rf"{abs(first)} + {abs(second)} = {key}",
        ),
    )


# -- levels -----------------------------------------------------------------

T1 = {
    "easy": (_split, _multiple),
    "medium": (_reverse, _middle),
    "hard": (_parity, _shift),
}
T2 = {
    "easy": (_always,),
    "medium": (_equal, _shifted),
    "hard": (_determine, _absolute),
}


def draw_typed(rng: Random, level: str) -> Draft:
    return by_level(rng, T1, level)


def draw_choice(rng: Random, level: str) -> Draft:
    return by_level(rng, T2, level)


# -- solving ----------------------------------------------------------------

_INTEGRAL = re.compile(r"\\int_\{(-?\d+)\}\^\{(-?\d+)\} (.*)\\,dx")


def _parts(tex: str) -> tuple:
    found = _INTEGRAL.fullmatch(tex)
    if found is None:
        raise ValueError(f"an integral this does not know: {tex!r}")
    return int(found[1]), int(found[2]), found[3]


def _substituted(tex: str, f: str, g: str) -> str:
    """The text with every f(...) and g(...) replaced by a formula."""

    def put(match):
        argument = match[2] or match[3]
        formula = f if match[1] == "f" else g
        return rf"\left({formula.replace('X', rf'\left({argument}\right)')}\right)"

    return re.sub(r"(?<![a-zA-Z\\])([fg])(?:\\left\((.*?)\\right\)|\((.*?)\))", put, tex)


# Every one changes sign within any interval of width 2, and none has a symmetry to hide a slip.
PAIRS = (
    (r"\sin\left(3 X\right) + \frac{X}{50}", r"X + 3"),
    (r"\cos\left(4 X\right) - \frac{1}{4}", r"\sin X + 2"),
    (r"\sin\left(5 X + 1\right)", r"2 - \frac{X^{2}}{5}"),
)


def _value(tex: str) -> mpmath.mpf:
    return mathread.read_expr(tex)()


def _holds(statement: str) -> bool:
    left, right = statement.split(" = ")
    for f, g in PAIRS:
        one, two = _substituted(left, f, g), _substituted(right, f, g)
        if "x " in two and "int" in two and re.match(r"x \\int", two):
            return False  # x stands outside the integral, so the two sides are not one number
        if abs(_value(one) - _value(two)) > mpmath.mpf("1e-6") * max(1, abs(_value(one))):
            return False
    return True


def _fits(rows: list, parity: str) -> list:
    """Polynomials with the printed integrals, each with other free coefficients."""
    powers = {"even": (0, 2, 4, 6, 8), "odd": (1, 3, 5, 7, 9), "": (0, 1, 2, 3, 4)}[parity]
    found = []
    for seed in (1, 2, 3):
        free = Random(seed)
        count = len(rows)
        rest = [mpmath.mpf(free.randint(-9, 9)) / 4 for _ in powers[count:]]

        def piece(power, low, high):
            return (mpmath.mpf(high) ** (power + 1) - mpmath.mpf(low) ** (power + 1)) / (power + 1)

        matrix = mpmath.matrix(
            [[piece(p, low, high) for p in powers[:count]] for low, high, _ in rows]
        )
        right = mpmath.matrix(
            [
                value - sum(c * piece(p, low, high) for c, p in zip(rest, powers[count:]))
                for low, high, value in rows
            ]
        )
        head = mpmath.lu_solve(matrix, right)
        coefficients = [*(head[i] for i in range(count)), *rest]
        found.append(
            lambda x, c=coefficients: sum(k * mpmath.mpf(x) ** p for k, p in zip(c, powers))
        )
    return found


def _asked(tex: str, f, g) -> mpmath.mpf:
    """The printed integral with functions for f and g: terms of constants, f and g."""
    low, high, body = _parts(tex)
    body = (
        body.removeprefix(r"\left(").removesuffix(r"\right)")
        if body.startswith(r"\left(")
        else body
    )
    terms = re.findall(
        r"(?:^|(?<= ))([+-] )?(?:(\d+) )?([fg](?:\\left\([^)]*\\right\)|\(x\))|\d+)", body
    )

    def total(x):
        out = mpmath.mpf(0)
        for sign, factor, term in terms:
            sign = -1 if sign.startswith("-") else 1
            factor = int(factor or 1)
            if term.isdigit():
                out += sign * factor * int(term)
                continue
            inside = term[1:].replace(r"\left(", "").replace(r"\right)", "").strip("()")
            shift = re.fullmatch(r"x(?: ([+-]) (\d+))?", inside)
            at = x + (0 if shift[1] is None else int(shift[2]) * (1 if shift[1] == "+" else -1))
            out += sign * factor * (f if term[0] == "f" else g)(at)
        return out

    return mpmath.quad(total, [low, high])


def solve_typed(q: Printed) -> mpmath.mpf:
    with mpmath.workdps(30):
        return mpmath.mpf(_typed_value_of(q))


def _typed_value_of(q: Printed) -> mpmath.mpf:
    said = plain_text(q.stem[:1])
    parity = ""
    if found := re.match(r"The function \\\(f\\\) is (even|odd)\. ", said):
        parity, said = found[1], said[found.end() :]
    if not re.fullmatch(r"Suppose that (\\\(.*?\\\) and )*\\\(.*?\\\)\.", said):
        raise ValueError("givens this does not know")
    rows = {"f": [], "g": []}
    for given in re.findall(r"\\\((.*?)\\\)", said):
        tex, value = given.rsplit(" = ", 1)
        low, high, body = _parts(tex)
        rows[body[0]].append((low, high, int(value)))
    if plain_text(q.stem[-1:]) != VALUE:
        raise ValueError("a question this does not know")
    others = _fits(rows["g"], "") if rows["g"] else [lambda x: mpmath.mpf(0)] * 3
    values = [_asked(q.stem[1]["tex"], f, g) for f, g in zip(_fits(rows["f"], parity), others)]
    if any(abs(v - values[0]) > mpmath.mpf("1e-6") * max(1, abs(v)) for v in values):
        raise ValueError("the givens do not decide this")
    return mpmath.nint(values[0] * 10**6) / 10**6


def _solve_determine(q: Printed) -> list[str]:
    said = plain_text(q.stem[:1])
    given = re.fullmatch(
        r"The function \\\(f\\\) is continuous and \\\((.*?) = (-?\d+)\\\)\.", said
    )
    low, high, _ = _parts(given[1])
    values = [_asked_any(q.stem[1]["tex"], f) for f in _fits([(low, high, int(given[2]))], "")]
    fixed = all(abs(v - values[0]) < mpmath.mpf("1e-6") * max(1, abs(v)) for v in values)
    right = []
    for name, content in q.options:
        text = plain_text(content)
        if text == UNKNOWN:
            if not fixed:
                right.append(name)
        else:
            stated = re.fullmatch(r"It equals \\\((-?\d+)\\\)\.", text)
            if fixed and abs(values[0] - int(stated[1])) < mpmath.mpf("1e-6"):
                right.append(name)
    return right


def _asked_any(tex: str, f) -> mpmath.mpf:
    """The integral of a formula in x and f, f a given function."""
    low, high, body = _parts(tex)
    factor = 1
    if found := re.fullmatch(r"(\d+) f\(x\)", body):
        factor, body = int(found[1]), "f(x)"
    shapes = {
        "f(x)": lambda x: f(x),
        r"\left(f(x)\right)^{2}": lambda x: f(x) ** 2,
        r"x f(x)": lambda x: x * f(x),
        r"\left|f(x)\right|": lambda x: abs(f(x)),
        r"f\left(2x\right)": lambda x: f(2 * x),
    }
    if found := re.fullmatch(r"f\\left\(x ([+-]) (\d+)\\right\)", body):
        step = int(found[2]) * (1 if found[1] == "+" else -1)
        inner = lambda x: f(x + step)  # noqa: E731
    elif found := re.fullmatch(r"\\left\(f\(x\) ([+-]) (\d+)\\right\)", body):
        step = int(found[2]) * (1 if found[1] == "+" else -1)
        inner = lambda x: f(x) + step  # noqa: E731
    else:
        inner = shapes[body]
    with mpmath.workdps(20):
        return factor * mpmath.quad(inner, mpmath.linspace(low, high, 9))


def _solve_absolute(q: Printed) -> mpmath.mpf:
    said = plain_text(q.stem[:1])
    found = re.fullmatch(
        r"The function \\\(f\\\) is (positive|negative) for \\\((-?\d+) < x < (-?\d+)\\\) and "
        r"(positive|negative) for \\\((-?\d+) < x < (-?\d+)\\\)\. Suppose that (.*)",
        said,
    )
    first, a, b, second, _, c, givens = found.groups()
    a, b, c = int(a), int(b), int(c)
    values = {}
    for given in re.findall(r"\\\((.*?)\\\)", givens):
        tex, value = given.rsplit(" = ", 1)
        low, high, _ = _parts(tex)
        values[low, high] = int(value)
    sign = {"positive": 1, "negative": -1}
    total = mpmath.mpf(0)
    for (low, high), name, area in (
        ((a, b), first, values[a, b]),
        ((b, c), second, values[a, c] - values[a, b]),
    ):
        if sign[name] * area <= 0:
            raise ValueError("a sign that the value cannot have")

        def piece(x, low=low, high=high, area=area):
            return (
                area
                * mpmath.pi
                / (2 * (high - low))
                * mpmath.sin(mpmath.pi * (x - low) / (high - low))
            )

        total += mpmath.quad(lambda x, piece=piece: abs(piece(x)), [low, high])
    return total


def solve_choice(q: Printed):
    question = plain_text(q.stem[-1:])
    if question == "Which of these is true for every such pair?":
        right = []
        for name, content in q.options:
            (tex,) = formulas(content)
            if _holds(tex):
                right.append(name)
        return right
    if question == "What can be said about this integral?":
        return _solve_determine(q)
    if question == VALUE:
        return _solve_absolute(q)
    target = q.stem[0]["tex"]
    right = []
    for name, content in q.options:
        (tex,) = formulas(content)
        if all(
            abs(_value(_substituted(tex, f, g)) - _value(_substituted(target, f, g)))
            < mpmath.mpf("1e-6") * max(1, abs(_value(_substituted(target, f, g))))
            for f, g in PAIRS
        ):
            right.append(name)
    return right


TEMPLATES = [
    Template(
        key="t1",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_typed,
        solve=solve_typed,
        est_seconds={"easy": 40, "medium": 70, "hard": 100},
        author=AUTHOR,
    ),
    Template(
        key="t2",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_choice,
        solve=solve_choice,
        est_seconds={"easy": 50, "medium": 70, "hard": 90},
        author=AUTHOR,
    ),
]

# -- hand-written -----------------------------------------------------------


def _one(names: list) -> str:
    (name,) = names
    return name


def _matching(q, truth) -> str:
    """The option whose formula has this value."""
    found = []
    for name, content in q.options.items():
        tex = content[0].get("tex")
        if tex is None:
            said = re.fullmatch(r"It equals \\\((.*)\\\)\.", content[0]["text"])
            if said is None:
                continue
            tex = said[1]
        if abs(mathread.read_expr(tex)() - truth) < mpmath.mpf("1e-9"):
            found.append(name)
    return _one(found)


def _half_disc(q) -> str:
    said = re.fullmatch(
        r"Think of \\\(\\int_\{(-?\d+)\}\^\{(-?\d+)\} (.*)\\,dx\\\) as an area\.",
        plain_text(q.stem[:1]),
    )
    body = mathread.read_expr(said[3])
    return _matching(q, mpmath.quad(lambda t: body(x=t), [int(said[1]), int(said[2])]))


def _tent(q) -> mpmath.mpf:
    low, high, body = _parts(q.stem[1]["tex"])
    formula = mathread.read_expr(body.removeprefix(r"\left(").removesuffix(r"\right)"))
    return mpmath.quad(lambda t: formula(x=t), [low, 0, high])


def _removed_point(q) -> str:
    said = re.fullmatch(
        r"Let \\\(f\(x\) = (.*)\\\) for \\\(x \\ne (\d+)\\\), and \\\(f\(\d+\) = -?\d+\\\)\.",
        plain_text(q.stem[:1]),
    )
    body, hole = mathread.read_expr(said[1]), int(said[2])
    return _matching(q, mpmath.quad(lambda t: body(x=t), [0, hole, 3]))


def _stepped(q) -> mpmath.mpf:
    """A function with the stated integral and the stated step, integrated."""
    said = re.fullmatch(
        r"The function \\\(f\\\) is continuous, "
        r"\\\(\\int_\{0\}\^\{(\d+)\} f\(x\)\\,dx = (\d+)\\\), and "
        r"\\\(f\(x \+ (\d+)\) = f\(x\) \+ (\d+)\\\) for every \\\(x\\\)\.",
        plain_text(q.stem[:1]),
    )
    width, area, period, rise = map(int, said.groups())
    if width != period:
        raise ValueError("another period")
    # The two ends differ by the rise, so the function has no jump.
    start = mpmath.mpf(area) / width - mpmath.mpf(rise) / 2

    def f(t):
        turns = mpmath.floor(t / period)
        return start + rise * (t - turns * period) / period + rise * turns

    return mpmath.quad(f, [0, period, 2 * period])


CHECKS = {
    "s01": when_asked("What is its value?", _half_disc),
    "s02": when_asked("What is its value?", _tent),
    "s03": when_asked(r"Which statement about \(\int_{0}^{3} f(x)\,dx\) is true?", _removed_point),
    "s05": when_asked(r"What is \(\int_{0}^{6} f(x)\,dx\)?", _stepped),
}
