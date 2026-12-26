r"""Variants for Calculus BC, ``bc-u6-integral-properties``.

``t1`` is typed: splitting and combining integrals (easy), reversed limits with an added constant
or a middle piece (medium), an even or odd function or a shifted graph (hard). ``t2``: which rule
is written right, or two pieces written as one (easy, chosen); the numbers that split a sum,
typed, or which integral a shift leaves alone, chosen (medium); a constant that gives a stated
value, or the integral of an absolute value (hard, typed).

``draw`` uses the rules. ``solve`` uses none: it builds functions that have the printed integrals
and integrates what is asked for each of them, and it tries every printed statement on several
pairs of functions.
"""

from __future__ import annotations

import hashlib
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
    formulas,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.bc import _deep as deep
from apcy.trainer.templates.bc._shared import nonzero, work
from apcy.trainer.templates.bc._u6 import (
    _CONTENT,
    _X_TICK,
    _Y_TICK,
    _scale,
    by_level,
    definite,
    graph_area,
    options,
    read_graph,
    two_by_two,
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
        (k * one + m * two, "The second term is subtracted.", None),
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
        doubled = [rf"{_int(-a, a)} = 2 \cdot ({inner}) = {key}"]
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
        doubled = []
    stem = [paragraph(given), math(asked, display=True), paragraph(VALUE)]
    steps = work(words, rule, *doubled)
    return value_typed(stem, key, wrong, steps, printed=f"{given} {asked}")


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


def _law(rng: Random, kind: str, a: int, b: int) -> tuple:
    """(a true statement, a false one of the same kind, what is wrong with it)."""
    c = rng.choice([n for n in range(a - 3, b + 4) if n not in (a, b)])
    k = rng.choice((2, 3, 4, 5))
    g = "g(x)"
    if kind == "add":
        whole = _int(a, b)
        return (
            rf"{_int(a, c)} + {_int(c, b)} = {whole}",
            rf"{_int(a, c)} + {_int(b, c)} = {whole}",
            "The second piece has to start where the first one ends.",
            PIECES,
        )
    if kind == "take":
        both = rf"{_int(a, b)} - {_int(a, c)}"
        return (
            rf"{both} = {_int(c, b)}",
            rf"{both} = {_int(b, c)}",
            "What is left runs from the end of the piece taken away to the end of the whole.",
            PIECES,
        )
    if kind == "shift":
        h = rng.choice((1, 2, 3)) * rng.choice((1, -1))
        inner = mathwrite.shift("x", h)
        left = _int(a, b, rf"f\left({inner}\right)")
        return (
            rf"{left} = {_int(a - h, b - h)}",
            rf"{left} = {_int(a + h, b + h)}",
            rf"f is fed \({inner}\), so the limits move the same way.",
            PIECES,
        )
    if kind == "constant":
        added = k * rng.choice((1, -1))
        left = _int(a, b, rf"\left(f(x) {'+' if added > 0 else '-'} {k}\right)")
        right = rf"{left} = {_int(a, b)}"
        area = added * (b - a)
        return (
            _joined(right, str(area)),
            _joined(right, str(added)),
            f"The constant is added all along the interval, so it counts {b - a} times: "
            "once for each unit of width.",
            CONSTANT,
        )
    if kind == "swap":
        left = _int(b, a, f"{k} f(x)")
        return (
            rf"{left} = -{k} {_int(a, b)}",
            rf"{left} = -{k} {_int(b, a)}",
            "A minus sign and swapped limits undo each other: change one of the two.",
            PIECES,
        )
    m = rng.choice([n for n in (2, 3, 4, 5) if n != k])
    left = _int(a, b, rf"\left({k} f(x) - {m} {g}\right)")
    # The false partner is the rule students invent for a product: it looks as natural as the
    # true one, which swapped coefficients did not.
    return (
        rf"{left} = {k} {_int(a, b)} - {m} {_int(a, b, g)}",
        rf"{_int(a, b, f'f(x) {g}')} = {_int(a, b)} \cdot {_int(a, b, g)}",
        "Sums and constant factors pass through an integral. A product does not.",
        FALSE,
    )


LAWS = ("add", "take", "shift", "constant", "swap", "combine")


def _always(rng: Random) -> Draft:
    """Four rules as they might be written for one pair of limits; one is written right."""
    a = rng.randint(-6, 4)
    b = a + rng.randint(2, 5)
    kinds = rng.sample(LAWS, 4)
    rows = [_law(rng, kind, a, b) for kind in kinds]
    key = rows[0][0]
    wrong = [(slipped, words, trap) for _, slipped, words, trap in rows[1:]]
    stem = [
        paragraph(r"The functions \(f\) and \(g\) are continuous for all x."),
        paragraph("Which of these is true for every such pair?"),
    ]
    return options(
        stem,
        key,
        wrong,
        "This one holds for every pair of continuous functions.",
        work("Check each limit, sign and factor against the rule.", key),
        identity=f"{key} {[row[0] for row in sorted(wrong)]}",
    )


def _pieces(rng: Random) -> Draft:
    """Two integrals that share a limit, written as one."""
    p, q, r = rng.sample(range(-5, 8), 3)
    if rng.random() < 0.5:
        stem_tex = rf"{_int(p, r)} + {_int(r, q)}"
        rule = "The pieces join at the limit they share."
    else:
        stem_tex = rf"{_int(p, r)} - {_int(q, r)}"
        rule = "Swapping the limits of the second piece turns its sign, and then the two join."
    key = _int(p, q)
    # One of the two pieces, either way round, so neither end of the key is the odd one.
    which, one, two = rng.choice((("first", p, r), ("second", r, q)))
    wrong = [
        (_int(q, p), "The limits are the wrong way round.", PIECES),
        (_int(one, two), f"The pieces join at {r}, so {r} is not an end of the result.", PIECES),
        (
            _int(two, one),
            f"The pieces join at {r}, so {r} is not an end of the result, and these limits are "
            "turned round.",
            PIECES,
        ),
    ]
    stem = [math(stem_tex, display=True), paragraph("Which of these is equal to it?")]
    return options(stem, key, wrong, rule, work(rule, rf"{stem_tex} = {key}"))


# -- t2 medium --------------------------------------------------------------


def _equal(rng: Random) -> Draft:
    """The integral of kf + c as p times the integral of f plus q."""
    a = rng.randint(-3, 4)
    b = a + rng.randint(2, 6)
    k = rng.choice((2, 3, 4, 5))
    c = nonzero(rng, -7, 7)
    body = rf"\left({k} f(x) {'+' if c > 0 else '-'} {abs(c)}\right)"
    width = b - a
    key = k + c * width
    given = (
        rf"For every continuous \(f\), this integral equals \(p {_int(a, b)} + q\) with "
        rf"numbers \(p\) and \(q\)."
    )
    stem = [
        math(_int(a, b, body), display=True),
        paragraph(given),
        paragraph(r"What is \(p + q\)?"),
    ]
    wrong = [
        (k + c, "The constant is integrated over the interval.", CONSTANT),
        (1 + c * width, f"The factor {k} is p.", CONSTANT),
        (k + k * c * width, f"The {k} multiplies f(x) only.", CONSTANT),
        (k - c * width, "Keep the sign of the constant.", CONSTANT),
    ]
    return value_typed(
        stem,
        key,
        [row for row in wrong if row[0] != key],
        work(
            "The factor comes out, and the constant is integrated over the interval.",
            rf"p = {k}, \quad q = ({c}) \cdot {width} = {c * width}",
        ),
        printed=f"{a} {b} {k} {abs(c)}",
    )


def _shifted(rng: Random) -> Draft:
    """Which integral has the value of the given one after a shift."""
    a = rng.randint(-6, 6)
    b = a + rng.randint(2, 5)
    d = rng.choice((1, 2, 3, 5)) * rng.choice((1, -1))  # the right side is f(x - d)
    moved = rng.choice((0, 2 * d))  # limits left in place, or moved twice

    def form(inner: int, move: int) -> str:
        return _int(a + move, b + move, rf"f\left({mathwrite.shift('x', inner)}\right)")

    key, wrong = two_by_two(
        form,
        (
            d,
            -d,
            rf"The inside must undo the move of the limits: \({mathwrite.shift('x', d)}\).",
            PIECES,
        ),
        (d, moved, rf"The limits move by {d}, as far as the graph does.", PIECES),
    )
    stem = [
        math(_int(a, b), display=True),
        paragraph("Which of these has the same value for every continuous f?"),
    ]
    return options(
        stem,
        key,
        wrong,
        rf"f is fed the numbers from {a} to {b}, as before.",
        work("Read off what f is fed at each limit.", rf"{key} = {_int(a, b)}"),
    )


# -- t2 hard ----------------------------------------------------------------


def _find_constant(rng: Random) -> Draft:
    """The constant that gives an integral written backwards a stated value."""
    a = rng.randint(-3, 3)
    b = a + rng.randint(2, 5)
    value, key = nonzero(rng, -9, 12), nonzero(rng, -6, 6)
    width = b - a
    result = -(value + key * width)
    if result in (0, value, -value):
        raise Reject("a result that gives the constant away")
    given = (
        _given((_int(a, b), value))
        + rf" The number \(k\) is such that \({_int(b, a, r'\left(f(x) + k\right)')} = {result}\)."
    )
    stem = [paragraph(given), paragraph(r"What is \(k\)?")]
    wrong = [
        (Fraction(result - value, width), "The limits run downward, so the sign changes.", PIECES),
        (-result - value, "The constant is integrated over the whole interval.", CONSTANT),
        (-key, "Check the sign after swapping the limits.", PIECES),
        (Fraction(value - result, width), "Swapping the limits turns both signs.", PIECES),
        (Fraction(-result, width), r"This leaves out the integral of \(f\).", CONSTANT),
    ]
    return value_typed(
        stem,
        key,
        [row for row in wrong if row[0] != key],
        work(
            "Swap the limits, split the integral and solve for k.",
            rf"-\left({value} + {width}k\right) = {result}, \quad k = {key}",
        ),
        printed=given,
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
    mistakes = [(int(value), words, trap) for value, words, trap in mistakes]
    return value_typed(
        [paragraph(said), math(_int(a, c, r"\left|f(x)\right|"), display=True), paragraph(VALUE)],
        key,
        [row for row in mistakes if row[0] not in (0, key)],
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
    "easy": (_always, _pieces),
    "medium": (_equal, _shifted),
    "hard": (_find_constant, _absolute),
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
    if "|f(x)" in q.stem[1]["tex"].replace(r"\left|", "|").replace(r"\right|", "|"):
        return _solve_absolute(q)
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


def _solve_parts(q: Printed) -> mpmath.mpf:
    """p and q from two functions with different integrals, then their sum."""
    low, high, body = _parts(q.stem[0]["tex"])
    stated = (
        rf"For every continuous \(f\), this integral equals \(p {_int(low, high)} + q\) with "
        rf"numbers \(p\) and \(q\)."
    )
    if plain_text(q.stem[1:2]) != stated:
        raise ValueError("a form this does not know")
    values = []
    for f, _ in PAIRS[:2]:
        whole = _value(_substituted(_int(low, high), f, f))
        values.append((whole, _value(_substituted(q.stem[0]["tex"], f, f))))
    (one, first), (two, second) = values
    p = (first - second) / (one - two)
    return mpmath.nint((p + first - p * one) * 10**6) / 10**6


def _solve_constant(q: Printed) -> mpmath.mpf:
    """The integral on a function with the given value, at k = 0 and k = 1."""
    said = re.fullmatch(
        r"Suppose that \\\(\\int_\{(-?\d+)\}\^\{(-?\d+)\} f\(x\)\\,dx = (-?\d+)\\\)\. The "
        r"number \\\(k\\\) is such that \\\((.*) = (-?\d+)\\\)\.",
        plain_text(q.stem[:1]),
    )
    a, b, value = int(said[1]), int(said[2]), int(said[3])
    # f is taken as its mean, and the printed integral is worked out at k = 0 and k = 1.
    mean = rf"\frac{{{value}}}{{{b - a}}}"
    at = [
        _value(
            re.sub(
                r"(?<![\\a-zA-Z])k(?![a-zA-Z])",
                rf"\\left({k}\\right)",
                _substituted(said[4], mean, mean),
            )
        )
        for k in (0, 1)
    ]
    if at[0] == at[1]:
        raise ValueError("the integral does not depend on k")
    return mpmath.nint((int(said[5]) - at[0]) / (at[1] - at[0]) * 10**6) / 10**6


def solve_choice(q: Printed):
    question = plain_text(q.stem[-1:])
    if question == "Which of these is true for every such pair?":
        right = []
        for name, content in q.options:
            (tex,) = formulas(content)
            if _holds(tex):
                right.append(name)
        return right
    if question == r"What is \(p + q\)?":
        return _solve_parts(q)
    if question == r"What is \(k\)?":
        return _solve_constant(q)
    if question == VALUE:
        return solve_typed(q)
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


def _balanced_end(q) -> mpmath.mpf:
    f, xs = read_graph(SKILL, q.stem[0])
    found = [
        mpmath.mpf(n) / 4
        for n in range(1, int(xs[-1]) * 4 + 1)
        if abs(graph_area(f, xs, 0, mpmath.mpf(n) / 4)) < 1e-9
    ]
    (end,) = found
    return end


def _greatest_integral(q) -> str:
    f, xs = read_graph(SKILL, q.stem[0])
    values = {}
    for name, content in q.options.items():
        low, high, _, _ = deep.integral(deep.option(content))
        values[name] = graph_area(f, xs, int(low), int(high))
    best = max(values.values())
    return deep.one([name for name, value in values.items() if value > best - 1e-9])


def _from_sum_and_difference(q) -> mpmath.mpf:
    plus, minus = deep.shown(
        q, r"f\(x\) \+ g\(x\)\\right\)\\,dx = (-?\d+).*f\(x\) - g\(x\)\\right\)\\,dx = (-?\d+)"
    )
    matrix = mpmath.matrix([[1, 1], [1, -1]])
    return mpmath.lu_solve(matrix, mpmath.matrix([int(plus), int(minus)]))[1]


def _lost_to_cancelling(q) -> mpmath.mpf:
    f, xs = read_graph(SKILL, q.stem[0])
    low, high = deep.shown(q, r"\\int_\{(\d+)\}\^\{(\d+)\} \\left\|f")
    size = sum(
        deep.area(lambda x: abs(f(x)), mpmath.mpf(n) / 4, mpmath.mpf(n + 1) / 4)
        for n in range(int(low) * 4, int(high) * 4)
    )
    return mpmath.nint((size - abs(graph_area(f, xs, int(low), int(high)))) * 10**8) / 10**8


def _the_positive_one(q) -> str:
    """With a function that is negative on the whole interval."""
    if r"f(x) < 0\)" not in deep.said(q):
        raise ValueError("another sign")

    def value(text):
        low, high, body, _ = deep.integral(text)
        inside = {
            r"f(x)": lambda x: -1 - x**2,
            r"2 f(x)": lambda x: -2 - 2 * x**2,
            r"\left|f(x)\right|": lambda x: 1 + x**2,
        }[body]
        return mpmath.quad(inside, [deep.number(low), deep.number(high)])

    return deep.one([name for name, c in q.options.items() if value(deep.option(c)) > 0])


def _even_and_raised(q) -> mpmath.mpf:
    f, xs = read_graph(SKILL, q.stem[0])
    low, high, body, _ = deep.integral(deep.tex(q)[-1])
    extra = int(re.fullmatch(r"\\left\(f\(x\) \+ (\d+)\\right\)", body)[1])
    cuts = [*xs, *(-x for x in xs)]
    return deep.area(lambda x: f(abs(x)) + extra, int(low), int(high), cuts)


def _mirrored_sum(q) -> mpmath.mpf:
    """With the constant f below the middle that has the given integral."""
    mirror, total = map(int, deep.shown(q, r"f\((\d+) - x\) = (\d+)"))
    end, value = deep.shown(q, r"\\int_\{0\}\^\{(\d+)\} f\(x\)\\,dx = (\d+)")
    low, high, _, _ = deep.integral(deep.tex(q)[-1])
    if (int(low), int(high), 2 * int(end)) != (int(end), mirror, mirror):
        raise ValueError("another interval")
    constant = mpmath.mpf(int(value)) / int(end)
    return deep.area(lambda x: total - constant, int(low), int(high))


def _between_bounds(q) -> str:
    """Both bounds are read from their lines in the figure."""
    block = q.stem[0]
    raw = (_CONTENT / SKILL / block["src"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != block["sha256"]:
        raise ValueError("the figure is not the one printed")
    svg = raw.decode()
    across = _scale(_X_TICK.findall(svg))
    up = _scale([(float(at) - 4, text) for at, text in _Y_TICK.findall(svg) if text != "0"])
    areas = []
    for kind in ("lower", "curve"):
        points = [
            (across(float(x)), up(float(y)))
            for x, y in (
                pair.split(",")
                for pair in re.search(rf'class="{kind}" points="([^"]+)"', svg)[1].split()
            )
        ]
        areas.append(sum((b - a) * (c + d) / 2 for (a, c), (b, d) in zip(points, points[1:])))
    least, most = areas
    return deep.pick(q, lambda text: least - 0.01 <= deep.number(text) <= most + 0.01)


CHECKS = {
    "s01": when_asked("What is its value?", _half_disc),
    "s02": when_asked("What is its value?", _tent),
    "s03": when_asked(r"Which statement about \(\int_{0}^{3} f(x)\,dx\) is true?", _removed_point),
    "s05": when_asked(r"What is \(\int_{0}^{6} f(x)\,dx\)?", _stepped),
    "s06": when_asked(r"For which \(k > 0\) is \(\int_{0}^{k} f(x)\,dx = 0\)?", _balanced_end),
    "s07": when_asked("Which of these integrals is greatest?", _greatest_integral),
    "s09": when_asked(
        r"What is \(\int_{1}^{3} g(x)\,dx\)?",
        _from_sum_and_difference,
        r"Suppose that \(\int_{1}^{3} \left(f(x) + g(x)\right)\,dx = 20\) and "
        r"\(\int_{1}^{3} \left(f(x) - g(x)\right)\,dx = 4\).",
    ),
    "s10": when_asked(
        r"By how much is \(\int_{0}^{6} \left|f(x)\right|\,dx\) greater than "
        r"\(\left|\int_{0}^{6} f(x)\,dx\right|\)?",
        _lost_to_cancelling,
    ),
    "s12": when_asked("Which of these is positive?", _the_positive_one),
    "s13": when_asked(
        r"What is \(\int_{-4}^{4} \left(f(x) + 1\right)\,dx\)?",
        _even_and_raised,
        r"The function \(f\) is even. Its graph for \(x \ge 0\) is shown.",
    ),
    "s14": when_asked(
        r"What is \(\int_{3}^{6} f(x)\,dx\)?",
        _mirrored_sum,
        r"A continuous function \(f\) satisfies \(f(x) + f(6 - x) = 7\) for every "
        r"\(x\), and \(\int_{0}^{3} f(x)\,dx = 4\).",
    ),
    "s15": when_asked(
        r"Which of these can be the value of \(\int_{0}^{4} f(x)\,dx\)?",
        _between_bounds,
        r"The function \(f\) is continuous, and on \([0, 4]\) its graph lies between the two "
        "graphs shown.",
    ),
}
