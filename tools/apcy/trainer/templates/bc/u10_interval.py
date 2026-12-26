r"""Unit 10 radius and interval of convergence.

``t1`` is typed: the radius where the powers are plain or carry a number (easy), where x has a
coefficient or the exponent is 2n (medium); and the radius from factorials with an exponent 2n, the
number of integers in an interval, which needs both ends, or the number of integers that two known
points settle or leave open (hard). ``t2`` is a choice: the interval where both ends behave alike,
or what a known radius forces (easy); the interval with one end in, or what two known points force
(medium); the interval with a coefficient on x, any ends, or which interval two known points allow
(hard).

``draw`` puts in the centre, the radius and the power of n at the ends, so it knows each end by
the p-series and alternating rules. The solvers use none of that. They take the quotient of the
printed terms far out, at points far from the centre, and solve for the two places where its limit
is 1. At each of those they measure how fast the terms fall and compare with that power of 1/n
(``_u10.converges_at``). Statements about unnamed series are judged by trying every radius in
steps of one quarter with every choice of ends.
"""

from __future__ import annotations

import itertools
import re
from collections.abc import Callable
from fractions import Fraction
from math import ceil, floor, gcd, isqrt
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import (
    Choices,
    Draft,
    Option,
    Printed,
    Reject,
    Template,
    formulas,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.bc._shared import bracket, drawn, frac, nonzero, tidy, typed, work
from apcy.trainer.templates.bc._u10 import (
    asked,
    body_of,
    converges_at,
    extrapolate,
    finish,
    series,
    when_asked,
)

SKILL = "bc-u10-interval"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

ENDS = "end-not-tested"
CENTER = "wrong-center"
SOLVE = "not-solved"
MIRROR = "mirror"

RADIUS_Q = "What is the radius of convergence of this series?"
COUNT_Q = "How many integers are in the interval of convergence of this series?"
INTERVAL_Q = "What is the interval of convergence of this series?"
MUST_Q = "Which of these must be true?"
COULD_Q = "Which of these could be its interval of convergence?"

HALF = Fraction(1, 2)


def _n_part(p: Fraction) -> str:
    return {0: "", HALF: r"\sqrt{n}", 1: "n", 2: "n^{2}"}[p]


def _power(inner: str, exponent: str = "n") -> str:
    base = inner if inner == "x" else bracket(inner)
    return f"{base}^{{{exponent}}}"


def _product(*parts: str) -> str:
    return r" \cdot ".join(part for part in parts if part)


def _joined(*parts: str) -> str:
    """Factors side by side, with a dot before one that starts with a number."""
    text = ""
    for part in filter(None, parts):
        text += (r" \cdot " if part[0].isdigit() else " ") + part if text else part
    return text


def _term(
    inner: str,
    p: Fraction,
    radius: int = 1,
    alternating: bool = False,
    exponent: str = "n",
    above: str = "",
) -> str:
    """A term such as (-1)^n (x - 3)^n / (n 4^n)."""
    top = _joined("(-1)^{n}" if alternating else "", above, _power(inner, exponent))
    below = _product(_n_part(p), f"{radius}^{{n}}" if radius > 1 else "")
    return tidy(frac(top, below) if below else top)


def _stem(body: str, question: str) -> list:
    return [math(series(body), display=True), paragraph(question)]


def _end(p: Fraction, alternating: bool) -> tuple[bool, str]:
    """Whether the series at an end converges, and the reason."""
    if p == 0:
        return False, "its terms do not go to 0"
    if p == 2:
        return True, r"its terms are \(\frac{1}{n^{2}}\) in size"
    if alternating:
        return True, "the signs alternate and the sizes of the terms fall to 0"
    if p == 1:
        return False, "its terms are those of the harmonic series, or their negatives"
    return False, r"it is a p-series with \(p = \frac{1}{2}\), or its negative"


def _told(ends: list[tuple[Fraction, tuple[bool, str]]]) -> str:
    """What the series does at these ends, said once where two ends behave alike."""
    if len(ends) == 2 and ends[0][1] == ends[1][1]:
        (first, verdict), (second, _) = ends
        word = "converges" if verdict[0] else "diverges"
        return (
            rf"At \(x = {mathwrite.number(first)}\) and at \(x = {mathwrite.number(second)}\) "
            f"the series {word}: {verdict[1]}."
        )
    return " ".join(
        rf"At \(x = {mathwrite.number(x)}\) the series "
        f"{'converges' if verdict[0] else 'diverges'}: {verdict[1]}."
        for x, verdict in ends
    )


def _interval(low: Fraction, high: Fraction, left: bool, right: bool) -> str:
    opening, closing = "[" if left else "(", "]" if right else ")"
    ends = f"{mathwrite.number(low)}, {mathwrite.number(high)}"
    if low.denominator > 1 or high.denominator > 1:
        return rf"\left{opening}{ends}\right{closing}"
    return f"{opening}{ends}{closing}"


# -- t1: the radius ---------------------------------------------------------


def _typed_radius(body: str, key: Fraction, mistakes: list, words: str, *lines: str) -> Draft:
    return typed(_stem(body, RADIUS_Q), key, mistakes, work(words, *lines))


def _radius_plain(rng: Random) -> Draft:
    c, radius = rng.randint(-9, 9), rng.randint(2, 9)
    p = rng.choice((Fraction(0), HALF, Fraction(1), Fraction(2)))
    inner = mathwrite.shift("x", c)
    mistakes = [
        (
            Fraction(1, radius),
            rf"The limit of the quotient is \(\left|{inner}\right|\) over {radius}. Set it below "
            "1 and solve.",
            SOLVE,
        ),
        (2 * radius, "That is the length of the whole interval. The radius is half of it."),
    ]
    if c:
        mistakes.append((abs(c), "That number places the center, not the radius.", CENTER))
    if c > 0:
        mistakes.append((c + radius, "That is the right end of the interval."))
    return _typed_radius(
        _term(inner, p, radius),
        Fraction(radius),
        mistakes,
        "The power of n gives a quotient that goes to 1. What is left must be below 1.",
        rf"\frac{{\left|{inner}\right|}}{{{radius}}} < 1",
        rf"\left|{inner}\right| < {radius}",
    )


def _radius_factor(rng: Random) -> Draft:
    c, k = rng.randint(-6, 6), rng.randint(2, 12)
    p = rng.choice((HALF, Fraction(1), Fraction(2)))
    inner = mathwrite.shift("x", c)
    key = Fraction(1, k)
    mistakes = [
        (k, rf"{k} multiplies the power, so it divides the distance from the center.", SOLVE),
        (Fraction(2, k), "That is the length of the whole interval. The radius is half of it."),
        (1, rf"The powers of n alone give 1. The \({k}^{{n}}\) changes it.", SOLVE),
    ]
    if c:
        mistakes.append((abs(c), "That number places the center, not the radius.", CENTER))
    return _typed_radius(
        _term(inner, p, above=f"{k}^{{n}}"),
        key,
        mistakes,
        "The quotient of the next term over this one has this limit, which must be below 1.",
        rf"{k}\left|{inner}\right| < 1",
        rf"\left|{inner}\right| < {mathwrite.number(key)}",
    )


def _radius_linear(rng: Random) -> Draft:
    k, m, b = rng.randint(2, 5), rng.randint(1, 9), nonzero(rng, -9, 9)
    if gcd(k, m) > 1 or gcd(k, b) > 1:
        raise Reject("a common factor")
    p = rng.choice((Fraction(0), HALF, Fraction(1), Fraction(2)))
    inner = mathwrite.linear(k, -b)
    key = Fraction(m, k)
    mistakes = [
        (m, rf"That bounds \(\left|{inner}\right|\). Divide by {k} to bound the distance.", SOLVE),
        (1 / key, "The quotient was turned over.", SOLVE),
        (2 * key, "That is the length of the whole interval. The radius is half of it."),
        (abs(Fraction(b, k)), "That number places the center, not the radius.", CENTER),
    ]
    return _typed_radius(
        _term(inner, p, m),
        key,
        mistakes,
        rf"Set the limit of the quotient below 1, then make the coefficient of x equal to 1 by "
        rf"dividing by {k}.",
        rf"\left|{inner}\right| < {m}",
        rf"\left|x {'-' if b > 0 else '+'} {mathwrite.number(abs(Fraction(b, k)))}\right| < "
        + mathwrite.number(key),
    )


def _radius_even(rng: Random) -> Draft:
    c, s = rng.randint(-6, 6), rng.randint(2, 9)
    p = rng.choice((HALF, Fraction(1), Fraction(2)))
    inner = mathwrite.shift("x", c)
    big = rng.random() < 0.5  # the square is below, so the radius is large
    square = bracket(inner) if c else "x"
    if big:
        key = Fraction(s)
        body = _term(inner, p, s * s, exponent="2n")
        bound = rf"{square}^{{2}} < {s * s}"
    else:
        key = Fraction(1, s)
        body = _term(inner, p, exponent="2n", above=f"{s * s}^{{n}}")
        bound = rf"{s * s}{square}^{{2}} < 1"
    mistakes = [
        (key**2, "The bound is on the square of the distance. Take its square root.", SOLVE),
        (1 / key, "The quotient was turned over.", SOLVE),
        (2 * key, "That is the length of the whole interval. The radius is half of it."),
        (1 / key**2, "The bound was turned over, and no square root was taken.", SOLVE),
    ]
    return _typed_radius(
        body,
        key,
        mistakes,
        r"Each step raises the exponent by 2, so the limit of the quotient holds the square.",
        bound,
        rf"\left|{inner}\right| < {mathwrite.number(key)}",
    )


# name: above, below, the limit of the quotient of the factorials, that limit miscounted
FACTORIALS = {
    "square": (r"\left(n!\right)^{2}", "(2n)!", Fraction(1, 4), Fraction(1, 2)),
    "central": ("(2n)!", r"\left(n!\right)^{2}", Fraction(4), Fraction(2)),
    "cube": ("(3n)!", r"\left(n!\right)^{3}", Fraction(27), Fraction(3)),
    "cube-under": (r"\left(n!\right)^{3}", "(3n)!", Fraction(1, 27), Fraction(1, 3)),
    "mixed-under": ("n! (2n)!", "(3n)!", Fraction(4, 27), Fraction(4, 3)),
    "mixed": ("(3n)!", "n! (2n)!", Fraction(27, 4), Fraction(3, 4)),
}


def _root(value: Fraction) -> Fraction | None:
    """The square root of a fraction that has one."""
    top, bottom = isqrt(value.numerator), isqrt(value.denominator)
    found = Fraction(top, bottom)
    return found if found * found == value else None


def _radius_factorial(rng: Random) -> Draft:
    name = rng.choice(tuple(FACTORIALS))
    above, below, t, slipped = FACTORIALS[name]
    # A number beside the factorials that leaves the limit a square, so the radius is a fraction.
    b = rng.choice((1, 9, 25, 36, 49) if name in ("square", "central") else (3, 12, 27, 75))
    c = rng.randint(-6, 6)
    up = rng.random() < 0.5
    inner = mathwrite.shift("x", c)
    growth = f"{b}^{{n}}" if b > 1 else ""
    top = _joined(above, growth if up else "", _power(inner, "2n"))
    bottom = _product(below, "" if up else growth)
    constant = t * b if up else t / b
    squared = 1 / constant
    key = _root(squared)
    if key is None or key == 1:
        raise Reject("no square root")
    mistakes = [
        (
            squared,
            "The bound is on the square of the distance. Take its square root.",
            SOLVE,
        ),
        (1 / key, "That is 1 over the radius. Solve the inequality for the distance.", SOLVE),
        (
            constant,
            "That is the limit of the coefficients' quotient, neither turned over nor rooted.",
            SOLVE,
        ),
        (2 * key, "That is the length of the whole interval. The radius is half of it."),
    ]
    miscounted = _root(1 / (slipped * b) if up else b / slipped)
    if miscounted is not None:
        mistakes.append(
            (miscounted, "A factorial's new factors were miscounted. Write out every one.")
        )
    square = bracket(inner) if c else "x"
    return _typed_radius(
        tidy(frac(top, bottom)),
        key,
        mistakes,
        "Cancel the factorials in the quotient of the next term over this one. The power grows by "
        "2 each time, so the limit holds the square of the distance.",
        rf"{mathwrite.term(constant, rf'{square}^{{2}}')} < 1",
        rf"\left|{inner}\right| < {mathwrite.number(key)}",
    )


def _count_known(rng: Random) -> Draft:
    c, r = rng.randint(-9, 9), rng.randint(3, 9)
    s = r + rng.randint(2, 8)
    side_p, side_q = rng.choice((-1, 1)), rng.choice((-1, 1))
    p, q = c + side_p * r, c + side_q * s
    must = rng.random() < 0.5
    if must:
        key = 2 * r
        ask = "At how many integers must the series converge?"
        mistakes = [
            (2 * r - 1, f"The point {p} is given: it converges there as well.", ENDS),
            (2 * r + 1, f"Only one end is given. Nothing is known at the other, {r} away.", ENDS),
            (r, "That is the least radius, not a number of integers."),
            (2 * s - 1, f"Points past {r} from the center need not converge.", SOLVE),
        ]
        words = (
            f"The radius is at least {r}, so the {2 * r - 1} integers nearer than that to {c} are "
            f"in, and so is {p}."
        )
    else:
        key = 2 * (s - r)
        ask = "At how many integers can this information not settle whether the series converges?"
        mistakes = [
            (key + 2, f"The points {p} and {q} are settled: one converges, one diverges.", ENDS),
            (key + 1, f"The points {p} and {q} are both given, so neither is in doubt.", ENDS),
            (s - r, "Both sides of the center have points in doubt."),
            (key - 2, f"The mirror images of {p} and of {q} are still in doubt.", MIRROR),
        ]
        words = (
            f"The radius is from {r} to {s}. The integers that far from {c}, on either side, are "
            f"in doubt, except {p} and {q}."
        )
    stem = [
        rf"A power series centered at \(x = {c}\) converges at \(x = {p}\) and diverges at "
        rf"\(x = {q}\). {ask}"
    ]
    return typed(
        stem,
        key,
        [row for row in mistakes if row[0] > 0],
        [paragraph(words), math(rf"{r} \le R \le {s}", display=True)],
    )


def _count_integers(rng: Random) -> Draft:
    pattern = rng.choice(((False, False), (True, True), (True, False), (False, True)))
    if pattern[0] == pattern[1]:
        p, alternating = Fraction(2 if pattern[0] else 0), rng.random() < 0.5
    else:
        p, alternating = rng.choice((HALF, Fraction(1))), pattern[1]
    if rng.random() < 0.5:
        k, c, radius = 1, rng.randint(-7, 7), rng.randint(2, 9)
        inner, low, high = mathwrite.shift("x", c), c - radius, c + radius
        m = radius
    else:
        k, m, b = rng.choice((2, 3)), rng.randint(2, 15), nonzero(rng, -15, 15)
        if (b + m) % k or (b - m) % k or gcd(k, gcd(b, m)) > 1:
            raise Reject("an end is not an integer")
        inner, low, high = mathwrite.linear(k, -b), (b - m) // k, (b + m) // k
    width = high - low
    if width < 2:
        raise Reject("too narrow")
    left, right = _end(p, not alternating), _end(p, alternating)
    assert (left[0], right[0]) == pattern
    key = width - 1 + left[0] + right[0]

    both = [(Fraction(low), left), (Fraction(high), right)]
    mistakes = []
    for count, inside in ((width + 1, True), (width - 1, False)):
        wrong = [(x, verdict) for x, verdict in both if verdict[0] != inside]
        mistakes.append((count, _told(wrong) if wrong else "", ENDS))
    if left[0] == right[0]:
        mistakes.append((width, f"The two ends behave alike here. {_told(both)}", ENDS))
    mistakes = [row for row in mistakes if row[1]]
    if not width % 2:  # an odd width has a radius that is no count
        mistakes.append((width // 2, "That is the radius, not the number of integers."))
    if k > 1:
        mistakes.append(
            (
                k * width - 1 + left[0] + right[0],
                rf"The coefficient of x was not divided out of \(\left|{inner}\right| < {m}\).",
                SOLVE,
            )
        )
    return typed(
        _stem(_term(inner, p, m, alternating), COUNT_Q),
        key,
        mistakes,
        [
            paragraph("The ratio test gives the open interval below. Then test each end."),
            math(rf"{low} < x < {high}", display=True),
            paragraph(_told(both)),
            paragraph(f"So {key} integers are in the interval."),
        ],
    )


# -- t2: the interval -------------------------------------------------------


def _four_intervals(
    rng: Random,
    body: str,
    key: tuple,
    ends: tuple,
    wrong_ends: list,
) -> Draft:
    """The key, the right ends with other brackets, and one slipped pair of ends with both."""
    low, high, left, right = key
    # A half-open key meets its mirror image, and an open or closed key meets the other of the two.
    # With any other partner the kind of bracket marks the key: in a form whose keys are all
    # half-open, the half-open pair of an open and a half-open pair is always the right one.
    other = (right, left) if left != right else (not left, not right)
    slip_low, slip_high, why, trap = rng.choice(wrong_ends)

    both = [(low, ends[0]), (high, ends[1])]

    def reason(brackets: tuple) -> str:
        return _told([row for row, inside in zip(both, brackets) if row[1][0] != inside])

    told = _told(both)
    options = (
        Option(math(_interval(*key)), told, True),
        Option(math(_interval(low, high, *other)), reason(other), False, ENDS),
        Option(math(_interval(slip_low, slip_high, left, right)), why, False, trap),
        Option(
            math(_interval(slip_low, slip_high, *other)),
            f"{why} The brackets are wrong too. {reason(other)}",
            False,
            trap,
        ),
    )
    if len({plain_text([option.content]) for option in options}) != 4:
        raise Reject("two options alike")
    return Draft(
        stem=_stem(body, INTERVAL_Q),
        answer=Choices(options),
        explanation=[
            paragraph("The ratio test gives the open interval below. Then test each end."),
            math(rf"{mathwrite.number(low)} < x < {mathwrite.number(high)}", display=True),
            paragraph(told),
        ],
        identity=body,
    )


def _centred(rng: Random, p: Fraction, alternating: bool) -> Draft:
    c, radius = nonzero(rng, -8, 8), rng.randint(2, 9)
    inner = mathwrite.shift("x", c)
    ends = (_end(p, not alternating), _end(p, alternating))
    wrong = [
        (
            Fraction(-c - radius),
            Fraction(-c + radius),
            rf"The center is where \({inner}\) is 0, so it is {c}.",
            CENTER,
        )
    ]
    # A wrong radius is twice the right one or half of it, each only where the other could have
    # made the same pair of intervals, so that neither the wider nor the narrower marks the key.
    if radius <= 4:
        wrong.append(
            (
                Fraction(c - 2 * radius),
                Fraction(c + 2 * radius),
                rf"This reaches {2 * radius} to each side. The distance from the center is less "
                f"than {radius}.",
                SOLVE,
            )
        )
    if radius in (4, 6, 8):
        wrong.append(
            (
                Fraction(c - radius // 2),
                Fraction(c + radius // 2),
                rf"This interval is {radius} long. The distance from the center is less than "
                f"{radius} to each side, so the interval is {2 * radius} long.",
                SOLVE,
            )
        )
    key = (Fraction(c - radius), Fraction(c + radius), ends[0][0], ends[1][0])
    return _four_intervals(rng, _term(inner, p, radius, alternating), key, ends, wrong)


def _interval_alike(rng: Random) -> Draft:
    return _centred(rng, Fraction(rng.choice((0, 2))), rng.random() < 0.5)


def _interval_one_end(rng: Random) -> Draft:
    return _centred(rng, rng.choice((HALF, Fraction(1))), rng.random() < 0.5)


def _interval_scaled(rng: Random) -> Draft:
    left, right = rng.choice(((False, False), (True, True), (True, False), (False, True)))
    if left == right:
        p, alternating = Fraction(2 if left else 0), rng.random() < 0.5
    else:
        p, alternating = rng.choice((HALF, Fraction(1))), right
    k, m, b = rng.randint(2, 4), rng.randint(1, 9), nonzero(rng, -9, 9)
    if gcd(k, m) > 1 and gcd(k, b) > 1:
        raise Reject("a common factor")
    inner = mathwrite.linear(k, -b)
    ends = (_end(p, not alternating), _end(p, alternating))
    low, high = Fraction(b - m, k), Fraction(b + m, k)
    divide = rf"The coefficient {k} of x must be divided out."
    centre = Fraction(b, k)
    wider = [
        (Fraction(b - m), Fraction(b + m), divide, SOLVE),
        (centre - m, centre + m, f"The center is right, but the radius is not. {divide}", SOLVE),
    ]
    moved = [
        (
            Fraction(-b - m, k),
            Fraction(-b + m, k),
            rf"The center is where \({inner}\) is 0, so it is \({mathwrite.number(centre)}\).",
            CENTER,
        )
    ]
    narrower = [
        (
            centre - Fraction(m, k * k),
            centre + Fraction(m, k * k),
            rf"The center is right. The coefficient {k} of x was divided out twice.",
            SOLVE,
        )
    ]
    # One slip is offered: as often a wider interval as a moved one or a narrower one.
    wrong = [rng.choice(rng.choice((wider, moved, narrower)))]
    return _four_intervals(
        rng, _term(inner, p, m, alternating), (low, high, left, right), ends, wrong
    )


# -- t2: what must be true ----------------------------------------------------


def _statement(*claims: tuple) -> str:
    said = [rf"{verdict} at \(x = {mathwrite.number(u)}\)" for verdict, u in claims]
    return f"The series {' and '.join(said)}."


def _must_draft(rng: Random, intro: str, sets: dict, explain: str) -> Draft:
    """One true statement among four: one point that converges, one that diverges and two pairs.
    Which of the three shapes holds the truth is drawn first. A set holds (point, why, trap): for
    "in" the series must converge, for "out" it must diverge, for "free" it may do either."""
    truth = rng.choice(("converges", "diverges", "pair"))

    def pick(*names: str) -> tuple:
        name = rng.choice(names)
        return (name, *rng.choice(sets[name]))

    def stated(claims: tuple) -> Option:
        """A statement from (verdict, row) claims, faulted by the first claim not forced."""
        right = {"converges": "in", "diverges": "out"}
        wrong = [row for verdict, row in claims if row[0] != right[verdict]]
        text = _statement(*((verdict, row[1]) for verdict, row in claims))
        if not wrong:
            return Option(text, " ".join(row[2] for _, row in claims), True)
        why = wrong[0][2]
        if len(claims) > 1:  # say which of the two points the reason is about
            why = rf"Look at \(x = {mathwrite.number(wrong[0][1])}\). {why}"
        return Option(text, why, False, wrong[0][3])

    options = [
        stated(
            (("converges", pick("in") if truth == "converges" else pick("free", "free", "out")),)
        ),
        stated((("diverges", pick("out") if truth == "diverges" else pick("free", "in")),)),
    ]
    shapes = [("in", "free"), ("free", "out"), ("free", "free")]
    rng.shuffle(shapes)
    pairs = [("in", "out") if truth == "pair" else shapes[0], shapes[1]]
    for first, second in pairs:
        u, v = pick(first), pick(second)
        if u[1] == v[1]:
            raise Reject("one point twice")
        options.append(stated((("converges", u), ("diverges", v))))
    if len({option.content for option in options}) != 4:
        raise Reject("a statement twice")
    if sum(option.correct for option in options) != 1:
        raise Reject("not one true statement")
    return Draft(
        stem=[paragraph(intro), paragraph(MUST_Q)],
        answer=Choices(tuple(options)),
        explanation=[paragraph(explain)],
        identity=intro + "".join(sorted(str(option.content) for option in options)),
    )


def _must_radius(rng: Random) -> Draft:
    # A wide range of centers, so that the size of a point says little about where it stands.
    c, radius = nonzero(rng, -30, 30), rng.randint(3, 8)
    edge = "At the distance R from the center a series may do either."
    near = rf"A point less than {radius} from {c} is inside, where the series converges."
    far = rf"A point more than {radius} from {c} is outside, where the series diverges."
    inside = [c + side * d for d in range(1, radius) for side in (-1, 1)]
    outside = [c + side * (radius + d) for d in range(1, 4) for side in (-1, 1)]
    ends = [c - radius, c + radius]
    truth = rng.choice(("converges", "diverges"))
    other = "diverges" if truth == "converges" else "converges"
    # One point to a statement: two say that it converges, two that it diverges.
    options = []
    points = []
    for place, verdict in enumerate((truth, truth, other, other)):
        holds, fails = (
            ((inside, near), (outside, far))
            if verdict == "converges"
            else ((outside, far), (inside, near))
        )
        if not place:
            u, why, trap = rng.choice(holds[0]), holds[1], None
        elif rng.random() < 0.5:
            u, why, trap = rng.choice(ends), edge, ENDS
        else:
            u, why, trap = rng.choice(fails[0]), fails[1], None
        points.append(u)
        options.append(Option(_statement((verdict, Fraction(u))), why, not place, trap))
    if len(set(points)) != 4:
        raise Reject("one point twice")
    intro = rf"A power series centered at \(x = {c}\) has radius of convergence {radius}."
    return Draft(
        stem=[paragraph(intro), paragraph(MUST_Q)],
        answer=Choices(tuple(options)),
        explanation=[
            paragraph(
                f"The series converges less than {radius} from {c} and diverges more than "
                f"{radius} from {c}. Exactly {radius} away nothing is known."
            )
        ],
        identity=intro + "".join(sorted(str(option.content) for option in options)),
    )


def _must_points(rng: Random) -> Draft:
    c, r = rng.randint(-6, 6), rng.randint(2, 5)
    s = r + rng.randint(2, 5)
    side_p, side_q = rng.choice((-1, 1)), rng.choice((-1, 1))
    p, q = c + side_p * r, c + side_q * s
    gap = f"The radius is at least {r} and at most {s}. A point between may do either."
    mirror_p = (
        f"A point as far from the center as {p} may be the other end, where nothing is known."
    )
    mirror_q = (
        f"A point as far from the center as {q} may be the other end, where the series may still "
        "converge."
    )
    near = f"A point less than {r} from {c} is inside the radius."
    far = f"A point more than {s} from {c} is outside the radius."
    between = [(Fraction(c + side * d), gap, MIRROR) for d in range(r + 1, s) for side in (-1, 1)]
    ends = [
        (Fraction(c - side_p * r), mirror_p, MIRROR),
        (Fraction(c - side_q * s), mirror_q, MIRROR),
    ]
    sets = {
        "in": [(Fraction(c + side * d), near, None) for d in range(1, r) for side in (-1, 1)],
        "out": [(Fraction(c + side * (s + d)), far, None) for d in range(1, 4) for side in (-1, 1)],
        # The mirror images are offered as often as all the points between.
        "free": ends * max(1, len(between) // 2) + between,
    }
    return _must_draft(
        rng,
        rf"A power series centered at \(x = {c}\) converges at \(x = {p}\) and diverges at "
        rf"\(x = {q}\).",
        sets,
        f"From the center {c}, the point {p} is {r} away and the point {q} is {s} away, so the "
        f"radius is at least {r} and at most {s}. Only points nearer than {r} or farther than "
        f"{s} are settled.",
    )


# -- t2: which interval is possible -------------------------------------------


def _could(rng: Random) -> Draft:
    c, r = nonzero(rng, -6, 6), rng.randint(2, 6)
    s = r + rng.choice((0, 1, 2, 3))
    side_p = rng.choice((-1, 1))
    side_q = -side_p if s == r else rng.choice((-1, 1))
    p, q = c + side_p * r, c + side_q * s

    def holds(low: int, high: int, left: bool, right: bool, x: int) -> bool:
        return low < x < high or (x == low and left) or (x == high and right)

    def around(centre: int, radius: int, closed: dict | None = None) -> tuple:
        flags = [rng.random() < 0.5, rng.random() < 0.5]
        for side, value in (closed or {}).items():
            flags[side > 0] = value
        return (centre - radius, centre + radius, *flags)

    radius = rng.randint(r, s)
    fixed = {}
    if radius == r:
        fixed[side_p] = True
    if radius == s:
        fixed[side_q] = False
    key = around(c, radius, fixed)

    def small():
        if rng.random() < 0.5:
            return around(c, r, {side_p: False})
        return around(c, rng.randint(1, r - 1))

    def big():
        if rng.random() < 0.5:
            return around(c, s, {side_q: True})
        return around(c, s + rng.randint(1, 3))

    def off():
        centre = c + rng.choice((-3, -2, -1, 1, 2, 3, -2 * c))
        return around(centre, rng.randint(1, s + 2))

    # The key is as often the narrowest or the widest as between.
    kinds = rng.choice(
        (
            (small, small, small),
            (small, small, big),
            (small, big, big),
            (big, big, big),
            (small, big, off),
            (small, small, off),
            (big, big, off),
        )
    )
    wrong = []
    for kind in kinds:
        low, high, left, right = kind()
        inside_p, inside_q = holds(low, high, left, right, p), holds(low, high, left, right, q)
        if kind is off:
            if low + high == 2 * c or not inside_p or inside_q:
                raise Reject("the shifted interval must fail only by its center")
            feedback = (
                f"Its midpoint is not {c}. The interval of a power series is centered there.",
                CENTER,
            )
        elif not inside_p:
            end = p in (low, high)
            feedback = (
                f"The series converges at {p}, which this leaves out.",
                ENDS if end else None,
            )
        elif inside_q:
            end = q in (low, high)
            feedback = (f"The series diverges at {q}, which this takes in.", ENDS if end else None)
        else:
            raise Reject("a second possible interval")
        wrong.append(((low, high, left, right), feedback))
    texts = [
        _interval(Fraction(row[0]), Fraction(row[1]), row[2], row[3])
        for row in (key, *(w[0] for w in wrong))
    ]
    if len(set(texts)) != 4:
        raise Reject("two options alike")
    options = [
        Option(
            math(texts[0]),
            f"It is centered at {c}, holds {p} and leaves out {q}.",
            True,
        )
    ]
    options += [
        Option(math(text), feedback, False, trap)
        for text, (_, (feedback, trap)) in zip(texts[1:], wrong)
    ]
    intro = (
        rf"A power series centered at \(x = {c}\) converges at \(x = {p}\) and diverges at "
        rf"\(x = {q}\)."
    )
    return Draft(
        stem=[paragraph(intro), paragraph(COULD_Q)],
        answer=Choices(tuple(options)),
        explanation=[
            paragraph(
                f"The interval must be centered at {c}. The radius is at least {r}, the distance "
                f"to {p}, and at most {s}, the distance to {q}. An end at one of those points "
                "must agree with what is given there."
            )
        ],
        identity=intro,
    )


# -- solvers ------------------------------------------------------------------


def _rational(value) -> Fraction:
    found = Fraction(mpmath.nstr(value, 40)).limit_denominator(2000)
    if abs(value - mpmath.mpf(found.numerator) / found.denominator) > mpmath.mpf("1e-12"):
        raise ValueError(f"not a simple number: {value}")
    return found


def _solved(tex: str) -> tuple[Fraction, Fraction, bool, bool]:
    """A printed series' interval of convergence: the ends, and whether each is in."""
    expr = mathread.read_expr(body_of(tex))
    if set(expr.variables) != {"n", "x"}:
        raise ValueError("the term should hold n and x")

    def growth(x):
        def quotient(n: int):
            return abs(expr(n=n + 1, x=x) / expr(n=n, x=x))

        if not mpmath.mpf("0.6") < quotient(1000) / quotient(500) < mpmath.mpf("1.7"):
            raise ValueError("no finite radius")
        return extrapolate(quotient)

    with mpmath.workdps(60):
        far = mpmath.mpf(10) ** 6
        above, below, twice = growth(far), growth(-far), growth(2 * far)
        power = int(mpmath.nint(mpmath.log(twice / above) / mpmath.log(2)))
        if power not in (1, 2):
            raise ValueError("the quotient is not a power of the distance")
        u, v = mpmath.root(above, power), mpmath.root(below, power)
        slope = (u + v) / (2 * far)
        centre = (v - u) / (2 * slope)
        low, high = _rational(centre - 1 / slope), _rational(centre + 1 / slope)
        flags = []
        for end in (low, high):
            x = mpmath.mpf(end.numerator) / end.denominator
            if abs(growth(x) - 1) > mpmath.mpf("1e-12"):
                raise ValueError("the quotient is not 1 at the end")
            flags.append(converges_at(lambda n, x=x: expr(n=n, x=x)))
    return low, high, flags[0], flags[1]


def _known(c: int, p: int, x_q: int, must: bool) -> Fraction:
    """Over every radius in steps of a quarter and every choice of ends that fits the two points,
    the integers where all converge, or where they do not agree."""
    models = [
        (Fraction(j, 4), left, right)
        for j in range(1, 121)
        for left, right in itertools.product((False, True), repeat=2)
        if _inside(Fraction(c), Fraction(j, 4), left, right, Fraction(p))
        and not _inside(Fraction(c), Fraction(j, 4), left, right, Fraction(x_q))
    ]
    found = 0
    for x in range(c - 40, c + 41):
        says = {_inside(Fraction(c), *model, Fraction(x)) for model in models}
        found += says == {True} if must else len(says) == 2
    return Fraction(found)


def _solve_typed(q: Printed) -> Fraction:
    q = asked(q)
    question = plain_text([q.stem[-1]])
    story = re.fullmatch(
        r"A power series centered at \\\(x = (-?\d+)\\\) converges at \\\(x = (-?\d+)\\\) and "
        r"diverges at \\\(x = (-?\d+)\\\)\. (At how many integers .*\?)",
        question,
    )
    if story:
        wanted = {
            "At how many integers must the series converge?": True,
            "At how many integers can this information not settle whether the series converges?": (
                False
            ),
        }
        return _known(int(story[1]), int(story[2]), int(story[3]), wanted[story[4]])
    (tex,) = formulas(q.stem[:-1])
    low, high, left, right = _solved(tex)
    if question == RADIUS_Q:
        return (high - low) / 2
    if question != COUNT_Q:
        raise ValueError("a question this does not know")
    return Fraction(
        sum(
            low < n < high or (n == low and left) or (n == high and right)
            for n in range(floor(low) - 1, ceil(high) + 2)
        )
    )


def _read_interval(tex: str) -> tuple[Fraction, Fraction, bool, bool]:
    bare = tex.replace(r"\left", "").replace(r"\right", "")
    found = re.fullmatch(r"([\[(])(.*), (.*)([\])])", bare)
    if found is None:
        raise ValueError(f"not an interval: {tex!r}")
    low, high = (mathread.read_expr(found[i]).exact() for i in (2, 3))
    return low, high, found[1] == "[", found[4] == "]"


def _inside(centre: Fraction, radius: Fraction, left: bool, right: bool, x: Fraction) -> bool:
    return (
        abs(x - centre) < radius
        or (x == centre - radius and left)
        or (x == centre + radius and right)
    )


def _solve_choice(q: Printed) -> list[str]:
    question = plain_text([q.stem[-1]])
    if question == INTERVAL_Q:
        (tex,) = formulas(q.stem[:-1])
        truth = _solved(tex)
        return [i for i, (block,) in q.options if _read_interval(block["tex"]) == truth]
    intro = plain_text(q.stem[:-1])
    number = r"\\\((?:x = )?(-?\d+)\\\)"
    with_radius = re.fullmatch(
        rf"A power series centered at {number} has radius of convergence (\d+)\.", intro
    )
    two = re.fullmatch(
        rf"A power series centered at {number} converges at {number} and diverges at {number}\.",
        intro,
    )
    if question == COULD_Q and two:
        centre, p, x_q = (Fraction(part) for part in two.groups())
        found = []
        for identifier, (block,) in q.options:
            low, high, left, right = _read_interval(block["tex"])
            middle, radius = (low + high) / 2, (high - low) / 2
            if (
                middle == centre
                and _inside(middle, radius, left, right, p)
                and not _inside(middle, radius, left, right, x_q)
            ):
                found.append(identifier)
        return found
    if question != MUST_Q or not (with_radius or two):
        raise ValueError("a question this does not know")
    if with_radius:
        centre, radii, given = Fraction(with_radius[1]), [Fraction(with_radius[2])], []
    else:
        centre, p, x_q = (Fraction(part) for part in two.groups())
        radii = [Fraction(j, 4) for j in range(1, 121)]
        given = [(p, True), (x_q, False)]
    models = [
        (radius, left, right)
        for radius in radii
        for left, right in itertools.product((False, True), repeat=2)
        if all(_inside(centre, radius, left, right, x) == yes for x, yes in given)
    ]
    if not models:
        raise ValueError("no series does that")
    found = []
    claim = r"(converges|diverges) at \\\(x = (.*?)\\\)"
    for identifier, content in q.options:
        text = plain_text(content)
        if not re.fullmatch(rf"The series {claim}(?: and {claim})?\.", text):
            raise ValueError(f"a statement this does not know: {text!r}")
        claims = [
            (mathread.read_expr(x).exact(), verdict == "converges")
            for verdict, x in re.findall(claim, text)
        ]
        if all(_inside(centre, *model, x) == yes for x, yes in claims for model in models):
            found.append(identifier)
    return found


TYPED = {
    "easy": (_radius_plain, _radius_factor),
    "medium": (_radius_linear, _radius_even),
    "hard": (_radius_factorial, _count_integers, _count_known),
}
CHOICE = {
    "easy": (_interval_alike, _must_radius),
    "medium": (_interval_one_end, _must_points),
    "hard": (_interval_scaled, _could),
}


def _draw_typed(rng: Random, level: str) -> Draft:
    return finish(drawn(TYPED[level], rng, level))


def _draw_choice(rng: Random, level: str) -> Draft:
    return drawn(CHOICE[level], rng, level)


TEMPLATES = [
    Template(
        key,
        1,
        ("easy", "medium", "hard"),
        draw,
        solve,
        est_seconds={"easy": 50, "medium": 80, "hard": 120},
        author=AUTHOR,
    )
    for key, draw, solve in (
        ("t1", _draw_typed, _solve_typed),
        ("t2", _draw_choice, _solve_choice),
    )
]


# -- machine checks of the hand-written questions ----------------------------


def _s02(q) -> Fraction:
    """The radius of one series that fits the statement, c_n = L^n, found from its own terms."""
    text = plain_text(q.stem[:1])
    centre = re.search(r"c_\{n\} \(x-(\d+)\)\^\{n\}", text)[1]
    top, bottom = re.search(r"= \\dfrac\{(\d+)\}\{(\d+)\}", text).groups()
    low, high, *_ = _solved(
        series(rf"\left(\frac{{{top}}}{{{bottom}}}\right)^{{n}} \left(x - {centre}\right)^{{n}}")
    )
    return (high - low) / 2


def _s04(q) -> str:
    """The option whose verdict is that of the series at the point and whose reason holds there."""
    at = int(re.search(r"x = (-?\d+)", plain_text(q.stem[:1]))[1])
    (tex,) = formulas(q.stem[1:])
    expr = mathread.read_expr(body_of(tex))

    def term(n: int):
        return expr(n=n, x=at)

    with mpmath.workdps(60):
        converges = converges_at(term)
        limit = extrapolate(lambda n: abs(term(n + 1) / term(n)))
        alternating = all(term(n) * term(n + 1) < 0 for n in range(1, 40))
        harmonic = all(mathread.close(abs(term(n)) * n, 1) for n in range(1, 40))
    one = abs(limit - 1) < mpmath.mpf("1e-12")
    reasons = {
        "by the alternating series test": alternating and converges,
        "because the ratio test gives a limit below 1": limit < 1 and not one,
        "because its terms are those of the harmonic series": harmonic and not alternating,
        "because the ratio test gives a limit of 1": one,
    }
    right = []
    for identifier, content in q.options.items():
        said = re.fullmatch(r"It (converges|diverges), (.*)\.", plain_text(content))
        if (said[1] == "converges") == converges and reasons[said[2]]:
            right.append(identifier)
    (only,) = right
    return only


def _s05(q) -> str:
    """The one series whose terms still shrink far out from its center, on both sides."""
    right = []
    for identifier, content in q.options.items():
        ((tex,),) = [formulas(content)]
        expr = mathread.read_expr(body_of(tex))
        with mpmath.workdps(40):
            shrinks = all(
                abs(expr(n=4001, x=x) / expr(n=4000, x=x)) < mpmath.mpf("0.5")
                for x in (-1000, 1000)
            )
        if shrinks:
            right.append(identifier)
    (only,) = right
    return only


def _figure(q) -> dict:
    (figure,) = [b for b in q.stem if b["type"] == "figure"]
    return figure


def _ends_drawn(q) -> tuple[int, int]:
    """The two ends of the bar that the long description of a number line names."""
    found = re.search(
        r"joins an? (?:filled|open) dot at (−?\d+) to an? (?:filled|open) dot at (−?\d+)\.",
        _figure(q)["long_description"],
    )
    return tuple(int(found[i].replace("−", "-")) for i in (1, 2))


def _number_option(q, value) -> str:
    (only,) = [
        identifier
        for identifier, content in q.options.items()
        if mathread.read_expr(content[0]["tex"])() == value
    ]
    return only


def _s06(q) -> str:
    """The x where the powered bracket of the printed series is 0."""
    (tex,) = formulas(q.stem[1:])
    inner = re.fullmatch(r"c_\{n\} \((.*)\)\^\{n\}", body_of(tex.replace("n=0", "n=1")))[1]
    expr = mathread.read_expr(inner)
    slope = expr(x=1) - expr(x=0)
    return _number_option(q, -expr(x=0) / slope)


def _s07(q) -> Fraction:
    low, high = _ends_drawn(q)
    return Fraction(high - low, 2)


def _s08(q) -> str:
    centre = int(re.search(r"centered at \\\(x = (-?\d+)\\\)", plain_text(q.stem))[1])
    right = []
    for identifier, content in q.options.items():
        ends = re.fullmatch(r"[\[(](-?\d+), (-?\d+)[\])]", content[0]["tex"])
        if int(ends[1]) + int(ends[2]) == 2 * centre:
            right.append(identifier)
    (only,) = right
    return only


def _s09(q) -> Fraction:
    """The centre and the radius that give every printed limit, searched for on a grid."""
    (table,) = [b for b in q.stem if b["type"] == "table"]
    points = [Fraction(str(c)[2:-2]) for c in table["columns"][1:]]
    limits = [Fraction(str(v)) for v in table["rows"][0][1:]]
    radii = []
    for step in range(-400, 401):
        centre = Fraction(step, 20)
        found = {abs(x - centre) / limit for x, limit in zip(points, limits)}
        if len(found) == 1:
            radii.append(found.pop())
    (radius,) = radii
    return radius


def _s12(q) -> Fraction:
    """The last centre on a grid for which some radius fits every verdict of the table."""
    (table,) = [b for b in q.stem if b["type"] == "table"]
    points = [int(str(c)[2:-2]) for c in table["columns"][1:]]
    verdicts = table["rows"][0][1:]
    fits = []
    for step in range(-200, 201):
        centre = Fraction(step, 4)
        inside = max(abs(x - centre) for x, v in zip(points, verdicts) if v == "converges")
        outside = min(abs(x - centre) for x, v in zip(points, verdicts) if v == "diverges")
        if inside <= outside:
            fits.append(centre)
    return max(fits)


def _s13(q) -> Fraction:
    """c_n = R^-n has the drawn radius; the second series is then solved from its own terms."""
    low, high = _ends_drawn(q)
    radius = Fraction(high - low, 2)
    tex = plain_text(q.stem[-1:])
    inner = re.search(r"c_\{n\} \((.*?)\)\^\{2n\}", tex)[1]
    start, end, *_ = _solved(
        series(rf"\left(\frac{{1}}{{{radius}}}\right)^{{n}} \left({inner}\right)^{{2n}}")
    )
    return (end - start) / 2


def _s14(q) -> Fraction:
    """Each whole k is tried: the terms at the point must add up while their sizes do not."""
    (tex,) = formulas(q.stem[1:])
    at = int(re.search(r"at \\\(x = (-?\d+)\\\)", plain_text(q.stem[:1]))[1])
    found = []
    for k in range(-40, 61):
        expr = mathread.read_expr(body_of(tex).replace("k", f"({k})"))

        def term(n: int, expr=expr):
            return expr(n=n, x=at)

        try:
            if converges_at(term) and not converges_at(lambda n: abs(term(n))):
                found.append(k)
        except (ValueError, ZeroDivisionError):
            continue
    (only,) = found
    return Fraction(only)


def _with_alt(alt: str, check: Callable) -> Callable:
    """``check``, refused when the figure says another thing to a screen reader."""

    def read(q):
        if [block["alt"] for block in q.stem if block["type"] == "figure"] != [alt]:
            raise ValueError("another figure")
        return check(q)

    return read


CHECKS = {
    "s05": when_asked(r"Which of these series converges for every real number \\\(x\\\)\?", _s05),
    "s02": when_asked(
        r"The coefficients of the power series "
        r"\\\(\\sum_\{n=1\}\^\{\\infty\} c_\{n\} \(x-\d+\)\^\{n\}\\\) are not 0, and "
        r"\\\(\\lim_\{n \\to \\infty\} \\left\|\\dfrac\{c_\{n\+1\}\}\{c_\{n\}\}\\right\| = "
        r"\\dfrac\{\d+\}\{\d+\}\\\)\.\n"
        r"What is the radius of convergence of the series\?",
        _s02,
    ),
    "s04": when_asked(
        r"Which statement about this series at \\\(x = -?\d+\\\) is true and gives a correct "
        r"reason\?",
        _s04,
    ),
    "s06": when_asked(
        r"Nothing is known about the numbers \\\(c_\{n\}\\\)\. At which value of \\\(x\\\) must "
        r"the series below converge\?",
        _s06,
    ),
    "s07": when_asked(
        r"The interval of convergence of a power series is shown\.\n"
        r"What is the radius of convergence of the series\?",
        _s07,
    ),
    "s08": when_asked(
        r"Which of these could be the interval of convergence of a power series centered at "
        r"\\\(x = -?\d+\\\)\?",
        _s08,
    ),
    "s09": when_asked(
        r"For a power series \\\(\\sum_\{n=1\}\^\{\\infty\} b_\{n\} \(x-c\)\^\{n\}\\\), let "
        r"\\\(L\(x\)\\\) be the limit of the size of the ratio of term \\\(n\+1\\\) to term "
        r"\\\(n\\\)\. The table gives three values\.\n"
        r"What is the radius of convergence of the series\?",
        _s09,
    ),
    "s12": when_asked(
        r"A power series was tested at four points\.\n"
        r"What is the greatest value that the center of the series can have\?",
        _s12,
    ),
    "s13": when_asked(
        r"The interval of convergence of \\\(\\sum_\{n=0\}\^\{\\infty\} c_\{n\} x\^\{n\}\\\) is "
        r"shown\.\nWhat is the radius of convergence of \\\(\\sum_\{n=0\}\^\{\\infty\} c_\{n\} "
        r"\([^)]*\)\^\{2n\}\\\)\?",
        _s13,
    ),
    "s14": when_asked(
        r"For which value of \\\(k\\\) does this series converge conditionally at "
        r"\\\(x = -?\d+\\\)\?",
        _s14,
    ),
}
CHECKS["s07"] = _with_alt(
    "A number line with the interval from −11 to −3 marked: a filled dot at −11 and "
    "an open dot at −3.",
    CHECKS["s07"],
)
CHECKS["s13"] = _with_alt(
    "A number line with the interval from −9 to 9 marked, with open dots at both ends.",
    CHECKS["s13"],
)
