r"""Variants for Calculus BC, ``bc-u5-concavity``.

``t1`` mixes typed numbers and choices of intervals; every form takes two steps or more, so none
is easy. Medium: where a cubic has its point of inflection; where the graph is concave up or down
from a factored f''; how many points of inflection a factored f'' gives; where the concavity
changes on a graph of f' given by its corner points; on which intervals such a graph makes f
concave up or down. Hard: the point of inflection of a function of ln x; a constant found from a
point of inflection; where the concavity changes, from a formula for f' with a repeated factor.

The four interval options of the table form are the sets where the drawn f' rises, falls, is
positive and is negative, with one turn and one change of sign at corners drawn alike, so the
options alone do not tell which pair answers the question.

``draw`` starts from the zeros. ``solve`` reads the print and works by numbers: it takes the
second derivative numerically, or the given one, finds changes of sign on a grid, and accepts an
interval option only where it is exactly the set of samples that answer the question.
"""

from __future__ import annotations

import functools
import itertools
import re
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import Draft, Printed, Reject, Template, paragraph, plain_text
from apcy.trainer.templates.bc._shared import (
    drawn,
    factor,
    match,
    nonzero,
    poly,
    tidy,
    unprinted,
    work,
)
from apcy.trainer.templates.bc._u5_u8 import asked, crossings, drawn_curve
from apcy.trainer.templates.bc._u5_u8_draw import (
    CORNERS,
    TABLE,
    four,
    number,
    table_stem,
    union,
)
from apcy.trainer.templates.bc._u5_u8_read import (
    corner_table,
    exactly,
    function,
    grid,
    settled,
    sign_changes,
)

SKILL = "bc-u5-concavity"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

SIGN = "second-sign"
READ = "factor-sign"
ZERO = "zero-not-change"
GRAPH = "slope-not-height"

FUNCTION = r"The function \(f\) is defined by \(f(x) = {}\)."
SECOND = r"The second derivative of a function \(f\) is \(f''(x) = {}\)."
DERIVATIVE = r"The derivative of a function \(f\) is \(f'(x) = {}\)."
POSITIVE_X = r"The function \(f\) is defined by \(f(x) = {}\) for \(x > 0\)."
AT = r"At what value of \(x\) does the graph of \(f\) have a point of inflection?"
COUNT = r"How many points of inflection does the graph of \(f\) have?"
CHANGE = (
    r"At what value of \(x\) in \((0, 8)\) does the graph of \(f\) change from concave {} to "
    r"concave {}?"
)
ON = r"Which gives all the intervals on which the graph of \(f\) is concave {}?"
TURN = r"At what value of \(x\) does the graph of \(f\) change from concave {} to concave {}?"
AS_POWER = (
    r"The graph of \(f\) has a point of inflection at \(x = e^{k}\). What is the value of \(k\)?"
)
CONSTANTS = (
    r"Let \(f(x) = x^{{3}} + ax^{{2}} + bx{}\), where \(a\) and \(b\) are constants. The graph "
    r"of \(f\) has a point of inflection at \(({}, {})\)."
)
FIND_B = r"What is the value of \(b\)?"


def _front(c: int) -> str:
    return "" if c == 1 else "-" if c == -1 else str(c)


def _factored(c: int, zeros, powers) -> str:
    rows = sorted(zip(zeros, powers), key=lambda row: row[0] != 0)
    return tidy(_front(c) + "".join(mathwrite.power(factor(z), p) for z, p in rows))


def _word(wanted: int) -> tuple[str, str]:
    return ("up", "positive") if wanted > 0 else ("down", "negative")


def _pair(rng: Random) -> tuple[int, int]:
    a, b = sorted(rng.sample(range(-7, 8), 2))
    if a == -b or not a or not b:
        raise Reject("a zero and its negative, or zero")
    return a, b


# -- medium: from a formula ---------------------------------------------------


def _m_cubic(rng: Random) -> Draft:
    a = rng.choice((1, 1, 2, -1, -2))
    p = nonzero(rng, -5, 5)
    b = -3 * a * p
    c = nonzero(rng, -9, 9)
    d = rng.randint(-9, 9)
    printed = poly(a, b, c, d)
    slips = [
        (
            -p,
            r"The sign was lost in solving \(f''(x) = 0\).",
            READ,
        ),
        (
            2 * p,
            rf"\(f'\) has the term \({mathwrite.term(3 * a, 'x^{2}')}\), and its derivative is "
            rf"\({mathwrite.term(6 * a, 'x')}\): the power multiplies too.",
            None,
        ),
        (
            Fraction(p, 2),
            rf"\(f'\) has the term \({mathwrite.term(2 * b, 'x')}\), whose derivative is "
            rf"\({2 * b}\), not \({b}\).",
            None,
        ),
    ]
    return number(
        [FUNCTION.format(printed), AT],
        p,
        slips,
        work(
            r"Set \(f''(x) = 0\) and check that \(f''\) changes sign.",
            rf"f''(x) = {mathwrite.linear(6 * a, 2 * b)} = 0 \text{{ at }} x = {p}",
        ),
        identity=f"cubic {a} {b}",
    )


def _concave_options(a: int, b: int, inside: bool, wanted: int) -> list:
    """The four interval sets where f'' is zero at a < b: the zeros right or with their signs
    turned, between them or outside."""
    word, sign = _word(wanted)
    other = "negative" if wanted > 0 else "positive"
    mirrored = "The zeros of the factors were read with the wrong signs."

    def shown(within: bool, low: int, high: int) -> str:
        return union((low, high)) if within else union((None, low), (high, None))

    where = "between the two zeros" if inside else "outside the two zeros"
    return [
        (
            shown(inside, a, b),
            rf"\(f''\) is {sign} {where}, so the graph is concave {word} there.",
            None,
        ),
        (
            shown(not inside, a, b),
            rf"On this set \(f''\) is {other}, so the graph is not concave {word} there.",
            SIGN,
        ),
        (shown(inside, -b, -a), mirrored, READ),
        (shown(not inside, -b, -a), mirrored + " The side is also the wrong one.", READ),
    ]


def _m_factored(rng: Random) -> Draft:
    a, b = _pair(rng)
    c = rng.choice((1, 1, 2, 3, -1, -2, -3))
    wanted = rng.choice((1, -1))
    inside = (c > 0) == (wanted < 0)
    word, sign = _word(wanted)
    printed = _factored(c, rng.sample((a, b), 2), (1, 1))
    return four(
        [SECOND.format(printed), ON.format(word)],
        _concave_options(a, b, inside, wanted),
        [
            *work(
                rf"The graph of \(f\) is concave {word} where \(f''\) is {sign}. The zeros of "
                rf"\(f''\) are \({a}\) and \({b}\); test a value between them.",
                rf"f''({(a + b) // 2 if b - a > 1 else Fraction(a + b, 2)}) "
                rf"{'<' if c > 0 else '>'} 0",
            ),
            paragraph(rf"So \(f''\) is {sign} {'between' if inside else 'outside'} the zeros."),
        ],
        identity=f"f'' {a} {b} {c > 0} {wanted}",
    )


# -- medium -----------------------------------------------------------------


def _m_count(rng: Random) -> Draft:
    wanted = rng.choice((0, 1, 2, 3))
    count = rng.randint(max(wanted, 1), 3)
    zeros = rng.sample(range(-6, 7), count)
    odd = set(rng.sample(range(count), wanted))
    powers = [rng.choice((1, 3)) if i in odd else 2 for i in range(count)]
    if sum(powers) > 6 or (count == 1 and powers[0] == 1):
        raise Reject("too long, or a single plain factor")
    extra = rng.choice(("", r"e^{x}", r"\left(x^{2} + 1\right)", r"\left(x^{2} + 4\right)"))
    printed = _factored(rng.choice((1, 1, 2, -1, -3)), zeros, powers) + extra
    even = count - wanted
    slips = [
        (
            count,
            r"Not every zero of \(f''\) is a point of inflection: at a squared factor \(f''\) "
            "keeps its sign.",
            ZERO,
        ),
        (
            sum(powers),
            r"This is the degree of the factors. Each zero is one point at most.",
            None,
        ),
    ]
    if even:
        slips.insert(1, (even, r"These are the zeros where \(f''\) keeps its sign.", ZERO))
    if extra:
        slips.append(
            (wanted + 1, r"A factor that is never zero gives no point of inflection.", None)
        )
    changes = [z for z, p in zip(zeros, powers) if p % 2]
    listed = ", ".join(str(z) for z in sorted(changes))
    return number(
        [SECOND.format(printed), COUNT],
        wanted,
        slips,
        [
            paragraph(
                r"A point of inflection needs a change of sign of \(f''\), which a zero gives "
                r"only when its factor has an odd power."
            ),
            paragraph(
                rf"Here that happens at \(x = {listed}\)."
                if changes
                else r"Here \(f''\) never changes sign."
            ),
        ],
        identity=f"count {sorted(zip(zeros, powers))} {extra}",
    )


def _two_turns(rng: Random) -> tuple:
    """f' at the corners with exactly two turns."""
    values = [rng.choice((-3, -2, -1, 0, 1, 2, 3)) for _ in CORNERS]
    steps = [b - a for a, b in zip(values, values[1:])]
    if not all(steps):
        raise Reject("a level piece")
    turns = [
        (CORNERS[i], 1 if steps[i - 1] > 0 else -1)
        for i in range(1, len(steps))
        if (steps[i - 1] > 0) != (steps[i] > 0)
    ]
    if len(turns) != 2:
        raise Reject("not two turns")
    return values, turns


def _m_table_inflection(rng: Random) -> Draft:
    values, turns = _two_turns(rng)
    way = rng.choice((1, -1))  # 1: up to down, at a greatest value of f'
    (key,) = [x for x, kind in turns if kind == way]
    first, second = ("up", "down") if way > 0 else ("down", "up")
    slips = [
        (
            x,
            rf"At \(x = {x}\) the graph changes from concave {second} to concave {first}.",
            SIGN,
        )
        for x, kind in turns
        if kind != way
    ]
    for i, (x, v) in enumerate(zip(CORNERS, values)):
        if not v and 0 < x < 8:
            slips.append(
                (
                    x,
                    r"\(f'\) is zero there. Concavity changes where \(f'\) turns, not where it "
                    "is zero.",
                    GRAPH,
                )
            )
    for (x0, v0), (x1, v1) in zip(zip(CORNERS, values), zip(CORNERS[1:], values[1:])):
        if v0 * v1 < 0:
            where = x0 + Fraction(2 * v0, v0 - v1)
            slips.append(
                (
                    where,
                    r"\(f'\) changes sign there, which gives an extremum of \(f\), not a point "
                    "of inflection.",
                    GRAPH,
                )
            )
    return number(
        table_stem(values, CHANGE.format(first, second)),
        key,
        slips,
        [
            paragraph(
                rf"The graph of \(f\) is concave {first} where \(f'\) "
                rf"{'increases' if way > 0 else 'decreases'} and concave {second} where it "
                rf"{'decreases' if way > 0 else 'increases'}. The values of \(f'\) at 0, 2, 4, "
                rf"6 and 8 are {', '.join(map(str, values))}, so that change is at \(x = {key}\)."
            )
        ],
        identity=f"inflection table {values} {way}",
    )


@functools.cache
def _one_turn_rows() -> dict:
    """Every strictly monotone-then-monotone f' at the corners whose one change of sign is a
    corner with value 0, by (turn, zero, whether it rises first)."""
    found = {}
    for values in itertools.product(range(-4, 5), repeat=len(CORNERS)):
        rises = [b > a for a, b in zip(values, values[1:])]
        if any(a == b for a, b in zip(values, values[1:])):
            continue
        turns = [i for i in range(1, len(rises)) if rises[i - 1] != rises[i]]
        zeros = [i for i, v in enumerate(values) if not v]
        if len(turns) != 1 or len(zeros) != 1 or zeros == turns or zeros[0] in (0, len(values) - 1):
            continue
        signs = [v > 0 for v in values if v]
        if sum(a != b for a, b in zip(signs, signs[1:])) != 1:
            continue
        key = (CORNERS[turns[0]], CORNERS[zeros[0]], rises[0])
        found.setdefault(key, []).append(values)
    return found


def _one_turn(rng: Random) -> tuple:
    """f' with one turn and one change of sign, both at corners drawn alike:
    (values, turn, zero, whether f' rises first)."""
    turn, zero = rng.sample((2, 4, 6), 2)
    rising = rng.random() < 0.5
    values = rng.choice(_one_turn_rows()[turn, zero, rising])
    return list(values), turn, zero, rising


def _m_table_intervals(rng: Random) -> Draft:
    values, turn, zero, rising = _one_turn(rng)
    wanted = rng.choice((1, -1))
    word, _ = _word(wanted)
    first_half = (wanted > 0) == rising  # the wanted set is before the turn
    positive_after = (zero < turn) == rising
    key = (0, turn) if first_half else (turn, 8)
    other = (turn, 8) if first_half else (0, turn)
    above = (zero, 8) if positive_after else (0, zero)
    below = (0, zero) if positive_after else (zero, 8)
    moves = "increases" if wanted > 0 else "decreases"
    rows = [
        (union(key), rf"\(f'\) {moves} here, so the graph of \(f\) is concave {word}.", None),
        (
            union(other),
            rf"Here \(f'\) {'decreases' if wanted > 0 else 'increases'}, so the graph is concave "
            rf"{'down' if wanted > 0 else 'up'}.",
            SIGN,
        ),
        (
            union(above),
            r"This is where \(f'\) is positive, so \(f\) increases there. Concavity depends on "
            r"whether \(f'\) rises or falls.",
            GRAPH,
        ),
        (
            union(below),
            r"This is where \(f'\) is negative, so \(f\) decreases there. Concavity depends on "
            r"whether \(f'\) rises or falls.",
            GRAPH,
        ),
    ]
    return four(
        table_stem(values, ON.format(word)),
        rows,
        [
            paragraph(
                rf"The graph of \(f\) is concave {word} where \(f'\) {moves}. The values of "
                rf"\(f'\) turn at \(x = {turn}\), so that is \({key[0]} < x < {key[1]}\)."
            )
        ],
        identity=f"concave table {values} {wanted}",
    )


# -- hard -------------------------------------------------------------------


def _h_ln(rng: Random) -> Draft:
    c = rng.choice((1, 1, 2, -1, -2))
    a = nonzero(rng, -8, 8)
    key = Fraction(2 * c - a, 2 * c)
    if abs(key) > 4:
        raise Reject("far out")
    square = mathwrite.term(c, r"(\ln x)^{2}")
    printed = mathwrite.signed_sum([(1, square), (a, r"\ln x")])
    top = mathwrite.signed_sum([(1, str(2 * c - a)), (-2 * c, r"\ln x")])
    slips = [
        (
            Fraction(-a, 2 * c),
            r"This is where \(f'(x) = 0\). A point of inflection is where \(f''\) changes sign.",
            GRAPH,
        ),
        (
            Fraction(2 * c + a, 2 * c),
            r"The minus sign of the quotient rule belongs to every term of the numerator of "
            r"\(f'(x)\), not only the first.",
            None,
        ),
        (
            1,
            r"This ignores the term in \(\ln x\). It changes \(f''\).",
            None,
        ),
    ]
    return number(
        [POSITIVE_X.format(printed), AS_POWER],
        key,
        slips,
        work(
            r"Differentiate twice, with the quotient rule the second time, and set the numerator "
            "to 0.",
            rf"f'(x) = \frac{{{mathwrite.linear(2 * c, a, r'\ln x')}}}{{x}}",
            rf"f''(x) = \frac{{{top}}}{{x^{{2}}}} = 0 \text{{ at }} \ln x = {key}",
        ),
        identity=f"ln {c} {a}",
    )


def _h_constant(rng: Random) -> Draft:
    p = rng.choice((-3, -2, -1, 1, 2, 3))
    b = nonzero(rng, -9, 9)
    d = rng.choice((0, 0, 1, -1, 2, -2, 4, 5))
    a = -3 * p
    q = p**3 + a * p**2 + b * p + d
    if abs(q) > 60 or q == b:
        raise Reject("an awkward point")
    tail = "" if not d else (f" + {d}" if d > 0 else f" - {-d}")

    def with_a(wrong: int) -> Fraction:
        return Fraction(q - d - p**3 - wrong * p**2, p)

    slips = [
        (
            with_a(-6 * p),
            r"\(f''(x) = 6x + 2a\), with \(2a\) and not \(a\).",
            None,
        ),
        (with_a(3 * p), r"\(a\) has the wrong sign: solve \(6x + 2a = 0\) again.", READ),
        (
            3 * p * p,
            r"This sets \(f'\) to 0 at the point. A point of inflection does not need that.",
            GRAPH,
        ),
        (a, r"This is \(a\). The question asks for \(b\).", None),
    ]
    return number(
        [CONSTANTS.format(tail, p, q), FIND_B],
        b,
        slips,
        work(
            r"\(f''\) is zero at the point, which gives \(a\). The point is on the graph, which "
            r"gives \(b\).",
            rf"f''({p}) = 6({p}) + 2a = 0 \text{{ gives }} a = {a}",
            rf"f({p}) = {q} \text{{ gives }} b = {b}",
        ),
        identity=f"constant {p} {b} {d}",
    )


def _h_fprime(rng: Random) -> Draft:
    """Where the concavity changes one way, from a factored f' with a squared factor. The key
    is mostly the zero of f'' that is not printed."""
    a = nonzero(rng, -7, 7)
    b = nonzero(rng, -7, 7)
    if a == b or (a - b) % 3:
        raise Reject("no whole second zero")
    r = (a + 2 * b) // 3
    c = rng.choice((1, 1, 2, -1, -2))
    wanted = rng.choice((1, -1))  # 1 asks for the change from concave down to concave up
    key, other = (max(a, r), min(a, r)) if (c > 0) == (wanted > 0) else (min(a, r), max(a, r))
    if (key == r) != rng.choice((True, True, True, False)):
        raise Reject("keeps the printed zero from being the usual key")
    half, turned = Fraction(a + b, 2), Fraction(2 * a + b, 3)
    if len({Fraction(v) for v in (key, other, b, half, turned)}) < 5:
        raise Reject("two answers alike")
    before, after = _word(-wanted)[0], _word(wanted)[0]
    square = rf"\(({mathwrite.shift('x', a)})^{{2}}\)"
    slips = [
        (
            other,
            rf"The graph of \(f\) changes there too, but from concave {after} to concave "
            rf"{before}.",
            SIGN,
        ),
        (
            b,
            r"This is a zero of \(f'\). The concavity changes where \(f''\) changes sign.",
            GRAPH,
        ),
        (
            half,
            rf"The derivative of {square} is \(2({mathwrite.shift('x', a)})\). The factor 2 is "
            r"missing.",
            None,
        ),
        (
            turned,
            rf"The 2 belongs to the term that keeps the factor \({mathwrite.shift('x', b)}\).",
            None,
        ),
    ]
    printed = _factored(c, (a, b), (2, 1))
    inner = mathwrite.linear(3, -(a + 2 * b))
    return number(
        [DERIVATIVE.format(printed), TURN.format(before, after)],
        key,
        slips,
        work(
            rf"Differentiate and factor. The zeros of \(f''\) are \({a}\) and \({r}\), and "
            rf"\(f''\) goes from {_word(-wanted)[1]} to {_word(wanted)[1]} at \(x = {key}\).",
            rf"f''(x) = {_front(c)}({mathwrite.shift('x', a)})({inner})",
        ),
        identity=f"f' repeated {a} {b} {c > 0} {wanted}",
    )


_T1 = {
    "medium": (_m_cubic, _m_factored, _m_count, _m_table_inflection, _m_table_intervals),
    "hard": (_h_ln, _h_constant, _h_fprime),
}


def draw(rng: Random, level: str) -> Draft:
    # the key of these is a place or a count read from what is printed
    read = (_m_table_inflection, _m_count, _h_fprime)
    forms = [f if f in read else unprinted(f) for f in _T1[level]]
    return drawn(forms, rng, level)


# -- solving ------------------------------------------------------------------

_TEX = r"((?:(?!\\\)).)*)"
_FUNCTION = r"The function \\\(f\\\) is defined by \\\(f\(x\) = " + _TEX + r"\\\)\."
_POSITIVE_X = _FUNCTION[:-2] + r" for \\\(x > 0\\\)\."
_SECOND = r"The second derivative of a function \\\(f\\\) is \\\(f''\(x\) = " + _TEX + r"\\\)\."
_FIRST = r"The derivative of a function \\\(f\\\) is \\\(f'\(x\) = " + _TEX + r"\\\)\."


def _second_of(text: str):
    """f'' as a function, from whichever formula is printed."""
    if found := re.fullmatch(_SECOND, text):
        return function(found[1])
    if found := re.fullmatch(_FIRST, text):
        first = function(found[1])
        return lambda x: mpmath.diff(first, x)
    f = function(match(_FUNCTION, text)[1])
    return lambda x: mpmath.diff(f, x, 2)


def _slopes(q):
    """The sign of f'' from the printed table: the slope of the segment over x."""
    points = corner_table(q)

    def slope(x):
        for (x0, v0), (x1, v1) in zip(points, points[1:]):
            if x0 <= x <= x1:
                return mpmath.mpf(v1 - v0) / (x1 - x0)
        raise ValueError("outside the table")

    return slope


def _solve_intervals(q: Printed, wanted: str) -> list[str]:
    want = 1 if wanted == "up" else -1
    if any(block["type"] == "table" for block in q.stem):
        match(re.escape(plain_text([paragraph(TABLE)])), plain_text(q.stem[:1]))
        second, points = _slopes(q), grid(0, 8, 160)
    else:
        second, points = _second_of(plain_text(q.stem[:-1])), grid(-30, 30, 600)
    return exactly(q.options, lambda x: mpmath.sign(second(x)) == want, points)


def solve(q: Printed):
    last = plain_text([q.stem[-1]])
    if found := re.fullmatch(
        r"Which gives all the intervals on which the graph of \\\(f\\\) is concave (up|down)\?",
        last,
    ):
        return _solve_intervals(q, found[1])
    text = plain_text(q.stem[:-1])
    if found := re.fullmatch(
        r"At what value of \\\(x\\\) does the graph of \\\(f\\\) change from concave (up|down) "
        r"to concave (up|down)\?",
        last,
    ):
        if found[1] == found[2]:
            raise ValueError("no change of concavity")
        want = 1 if found[2] == "up" else -1
        match(_FIRST, text)
        (x,) = [x for x, way in sign_changes(_second_of(text), grid(-30, 30, 600)) if way == want]
        return settled(x)
    if last == plain_text([paragraph(AT)]):
        ((x, _),) = sign_changes(_second_of(text), grid(-30, 30, 600))
        return mpmath.mpf(round(x * 1000)) / 1000
    if last == plain_text([paragraph(COUNT)]):
        return len(sign_changes(_second_of(text), grid(-30, 30, 600)))
    if found := re.fullmatch(
        r"At what value of \\\(x\\\) in \\\(\(0, 8\)\\\) does the graph of \\\(f\\\) change "
        r"from concave (up|down) to concave (up|down)\?",
        last,
    ):
        match(re.escape(plain_text([paragraph(TABLE)])), plain_text(q.stem[:1]))
        if found[1] == found[2]:
            raise ValueError("no change of concavity")
        want = -1 if found[1] == "up" else 1
        (x,) = [x for x, way in sign_changes(_slopes(q), grid(0, 8, 160)) if way == want]
        return settled(x)
    if last == plain_text([paragraph(AS_POWER)]):
        f = function(match(_POSITIVE_X, text)[1])
        ((t, _),) = sign_changes(lambda t: mpmath.diff(f, mpmath.exp(t), 2), grid(-7, 7, 280))
        return mpmath.mpf(round(t * 1000)) / 1000
    if last == plain_text([paragraph(FIND_B)]):
        found = match(
            r"Let \\\(f\(x\) = " + _TEX + r"\\\), where \\\(a\\\) and \\\(b\\\) are constants\. "
            r"The graph of \\\(f\\\) has a point of inflection at \\\(\((-?\d+), (-?\d+)\)\\\)\.",
            text,
        )
        expr = mathread.read_expr(found[1])
        p, q_ = int(found[2]), int(found[3])

        def miss(a, b):
            f = lambda x: expr(x=x, a=a, b=b)  # noqa: E731
            return mpmath.matrix([mpmath.diff(f, p, 2), f(mpmath.mpf(p)) - q_])

        base = miss(0, 0)
        by_a, by_b = miss(1, 0) - base, miss(0, 1) - base
        system = mpmath.matrix([[by_a[0], by_b[0]], [by_a[1], by_b[1]]])
        b = mpmath.lu_solve(system, -base)[1]
        return settled(b)
    raise ValueError(f"an unknown question: {last!r}")


TEMPLATES = [
    Template(
        "t1",
        1,
        ("medium", "hard"),
        draw,
        solve,
        est_seconds={"medium": 75, "hard": 110},
        author=AUTHOR,
        count={"medium": 20, "hard": 12},
    ),
]


# -- machine checks of the hand-written questions ------------------------------

_SHOWN = (
    r"The graph of \(f'\), the derivative of a function \(f\), is shown for \(-3 \le x \le 6\)."
)
_SHOWN_SECOND = r"Here it is the second derivative \(f''\) that is drawn, for \(-3 \le x \le 6\)."


def _turns(points: list) -> int:
    """How often the drawn graph passes between rising and falling or back; a level stretch
    ends nothing by itself."""
    ways = [
        1 if y1 > y0 else -1 for (_, y0), (_, y1) in zip(points, points[1:]) if abs(y1 - y0) > 1e-6
    ]
    return sum(a != b for a, b in zip(ways, ways[1:]))


def _rising(skill_points: list, extra: float):
    """Whether f' plus ``extra`` times x rises at x, from the drawn f'."""

    def holds(x):
        for (x0, y0), (x1, y1) in zip(skill_points, skill_points[1:]):
            if x0 <= x <= x1:
                return (y1 - y0) / (x1 - x0) + extra > 0.05
        raise ValueError("outside the drawing")

    return holds


def _s01(q, found) -> list[str]:
    points = drawn_curve(SKILL, q)
    (only,) = exactly(q.options.items(), _rising(points, 0), grid(-3, 6, 180))
    return only


def _s02(q, found) -> int:
    return _turns(drawn_curve(SKILL, q))


def _s03(q, found) -> int:
    return len(crossings(drawn_curve(SKILL, q)))


def _s05(q, found) -> list[str]:
    points = drawn_curve(SKILL, q)
    extra = 2 * int(found[1] == "2")
    (only,) = exactly(q.options.items(), _rising(points, extra), grid(-3, 6, 180))
    return only


def _s09(q, found) -> int:
    f = function(found[1])
    return len(sign_changes(lambda x: mpmath.diff(f, x, 2), grid(-30, 30, 600)))


def _s10(q, found) -> list[str]:
    f = function(found[1])
    points = grid(0, 2 * mpmath.pi, 180)
    (only,) = exactly(q.options.items(), lambda x: mpmath.diff(f, x, 2) < 0, points)
    return only


def _s16(q, found) -> str:
    (table,) = [block for block in q.stem if block["type"] == "table"]
    before, after = (row[1] for row in table["rows"])
    kinds = {("negative", "positive"): "minimum", ("positive", "negative"): "maximum"}
    truth = f"has a relative {kinds[before, after]} at"
    (identifier,) = [i for i, content in q.options.items() if truth in plain_text(content)]
    return identifier


def _s18(q, found) -> str:
    (table,) = [block for block in q.stem if block["type"] == "table"]
    value, slope, bend = (mpmath.mpf(cell) for cell in table["rows"][0])
    power, at = int(found[1]), mpmath.mpf(found[2])
    if found[2] != found[3]:
        raise ValueError("two different points")
    g = lambda x: x**power * (value + slope * (x - at) + bend * (x - at) ** 2 / 2)  # noqa: E731
    first, second = mpmath.diff(g, at), mpmath.diff(g, at, 2)
    if abs(first) > 1e-9:
        truth = "has no relative extremum"
    else:
        truth = f"has a relative {'maximum' if second < 0 else 'minimum'}"
    (identifier,) = [i for i, content in q.options.items() if truth in plain_text(content)]
    return identifier


def _s19(q, found) -> str:
    c = int(found[1])

    def none(k):
        # f'' = 12x^2 + 6kx + 2c keeps one sign when it has no two zeros
        return (6 * k) ** 2 - 4 * 12 * 2 * c <= 1e-9

    probes = [Fraction(i, 4) for i in range(-40, 41)]
    sets = {
        r"\(-4 < k < 4\)": lambda k: -4 < k < 4,
        r"\(-4 \le k \le 4\)": lambda k: -4 <= k <= 4,
        r"\(k < -4\) or \(k > 4\)": lambda k: k < -4 or k > 4,
        r"\(-2 \le k \le 2\)": lambda k: -2 <= k <= 2,
    }
    (identifier,) = [
        i
        for i, content in q.options.items()
        if all(sets[plain_text(content)](k) == none(float(k)) for k in probes)
    ]
    return identifier


CHECKS = {
    "s01": asked(_SHOWN, ON.format("up"), check=_s01),
    "s02": asked(
        _SHOWN,
        r"How many points of inflection does the graph of \(f\) have on \((-3, 6)\)?",
        check=_s02,
    ),
    "s03": asked(
        _SHOWN_SECOND,
        r"At how many values of \(x\) in \((-3, 6)\) does the concavity of the graph of "
        r"\(f\) change?",
        check=_s03,
    ),
    "s05": asked(
        r"A second function is built from \(f\), whose derivative is graphed above: "
        r"\(g(x) = f(x) + x^{§}\).",
        r"Which gives all the intervals on which the graph of \(g\) is concave up?",
        check=_s05,
    ),
    "s09": asked(
        r"Let \(f(x) = §\). How many points of inflection does the graph of \(f\) have?",
        check=_s09,
    ),
    "s10": asked(
        r"Let \(f(x) = §\) for \(0 \le x \le 2\pi\).",
        r"Which gives all the intervals on which the graph of \(f\) is concave down?",
        check=_s10,
    ),
    "s16": asked(
        r"The function \(f\) is twice differentiable, \(f'(3) = 0\) and \(f''(3) = 0\). The "
        r"table gives the sign of \(f'\). Which must be true?",
        check=_s16,
    ),
    "s18": asked(
        r"The function \(f\) is twice differentiable, and \(g(x) = x^{§} f(x)\). The table "
        r"gives values at \(x = §\). Which is true of \(g\) at \(x = §\)?",
        check=_s18,
    ),
    "s19": asked(
        r"Let \(f(x) = x^{4} + kx^{3} + §x^{2}\). Which describes all values of the constant "
        r"\(k\) for which the graph of \(f\) has no point of inflection?",
        check=_s19,
    ),
}
