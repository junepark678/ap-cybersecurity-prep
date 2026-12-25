r"""Unit 10 geometric series: the first term, the ratio, the sum and where it holds.

``t1`` is typed: the sum of a printed series or of listed terms (easy), of a series with a shifted
or doubled exponent or of two series together (medium), the whole path of a bouncing ball, or the x
for which a series has a given sum (hard). ``t2`` is a choice: which series has a sum, or which
series the listed terms are (easy); where a series converges, or a finite sum from a given index
(medium); the sum as a function of x together with where it holds, or which of four disguised
series behaves as asked (hard).

``draw`` builds each series from its first term and ratio and uses the formula for the sum. The
solvers read the printed terms and add them up, or follow the ball bounce by bounce.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from fractions import Fraction
from math import gcd
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import (
    Choices,
    Draft,
    Option,
    Printed,
    Reject,
    formulas,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.bc._shared import bracket, frac, nonzero, typed, work
from apcy.trainer.templates.bc._u10 import (
    asked,
    exact_term,
    named,
    read_named,
    read_series,
    real_term,
    series,
    templates,
    when_asked,
)

SKILL = "bc-u10-geometric"

FIRST = "first-term"
RATIO = "wrong-ratio"
NONE = "no-convergence"
SIGN = "sign"

SUM_Q = "What is the sum of this series?"
HAS_Q = "Which of these series has the sum \\({}\\)?"
LISTED_Q = "Which of these is the series below?"
WHERE_Q = "For which values of \\(x\\) does this series converge?"
PARTIAL_Q = "Which of these equals this sum for every large \\(n\\)?"
FUNCTION_Q = (
    "Which of these gives the sum of this series as a function of \\(x\\), and where it holds?"
)
BEHAVES = {
    "above": "Which of these series converges to a sum greater than its first term?",
    "below": "Which of these series converges to a sum less than its first term?",
    "grows": "Which of these series has partial sums that grow without bound and stay positive?",
    "swings": "Which of these series diverges with partial sums of both signs?",
}
BALL_Q = re.compile(
    r"A ball is dropped from a height of (\d+) meters\. Each time it hits the ground it rises to "
    r"\\\((\\frac\{\d+\}\{\d+\})\\\) of the height it last fell from\. What total distance, in "
    r"meters, does it travel\?"
)
SOLVE_Q = re.compile(r"For what value of \\\(x\\\) is the sum of this series \\\((.*)\\\)\?")


def _power(ratio: Fraction, exponent: str = "n") -> str:
    """ratio^exponent, in brackets where it needs them."""
    base = mathwrite.number(ratio)
    if ratio < 0 or ratio.denominator > 1:
        base = rf"\left({base}\right)"
    return f"{base}^{{{exponent}}}"


def _geometric(first: Fraction, ratio: Fraction, exponent: str = "n") -> str:
    """first * ratio^exponent."""
    power = _power(ratio, exponent)
    if first == 1:
        return power
    dot = r" \cdot " if power[0].isdigit() else " "
    return mathwrite.number(first) + dot + power


def _plus(values: list) -> str:
    return mathwrite.signed_sum((v, "1") for v in values)


def _ratio(rng: Random, top: int = 6, negative: bool = True) -> Fraction:
    """A ratio of size below 1."""
    while True:
        p, q = rng.randint(1, top - 1), rng.randint(2, top)
        if p < q and gcd(p, q) == 1:
            sign = rng.choice((1, -1)) if negative else 1
            return Fraction(sign * p, q)


def _sum_steps(first: Fraction, ratio: Fraction) -> str:
    below = f"1 - {bracket(mathwrite.number(ratio))}"
    return rf"{frac(mathwrite.number(first), below)} = {mathwrite.number(first / (1 - ratio))}"


# -- t1 easy ----------------------------------------------------------------


def _sum_series(rng: Random) -> Draft:
    a, r, s = rng.randint(1, 12), _ratio(rng), rng.choice((0, 1, 1, 2))
    first = a * r**s
    key = first / (1 - r)
    mistakes = []
    if s:
        mistakes.append(
            (
                a / (1 - r),
                rf"The first term is the one at \(n = {s}\), not {a}.",
                FIRST,
            )
        )
    mistakes.append((first / (1 + r), "The formula subtracts the ratio from 1.", SIGN))
    if r < 0:
        mistakes.append(
            (first / (1 - abs(r)), "The ratio keeps its sign: the terms alternate.", SIGN)
        )
    mistakes.append((first, "That is the first term alone."))
    if a != 1:
        mistakes.append((r**s / (1 - r), f"The factor {a} of every term was left out."))
    return typed(
        [math(series(_geometric(Fraction(a), r), s), display=True), SUM_Q],
        key,
        mistakes,
        work(
            "The sum is the first term over 1 less the ratio.",
            rf"a_{{{s}}} = {mathwrite.number(first)}, \quad r = {mathwrite.number(r)}",
            _sum_steps(first, r),
        ),
        identity=f"{a} {r} {s}",
    )


def _sum_listed(rng: Random) -> Draft:
    r = _ratio(rng, 5)
    first = Fraction(rng.randint(1, 6) * r.denominator**2)
    shown = [first * r**k for k in range(4)]
    key = first / (1 - r)
    mistakes = [
        (first / (1 + r), "The ratio is a later term over the one before, with its sign.", SIGN),
        (sum(shown), "Those are the four terms shown. The series goes on forever."),
        (first / (1 - 1 / r), "The ratio is a term over the one before it, not after it.", RATIO),
    ]
    return typed(
        [math(_plus(shown) + r" + \cdots", display=True), SUM_Q],
        key,
        mistakes,
        work(
            "Each term is the one before times the same number.",
            rf"r = {mathwrite.number(r)}",
            _sum_steps(first, r),
        ),
        identity=f"{first} {r}",
    )


# -- t1 medium --------------------------------------------------------------


def _shifted(rng: Random) -> Draft:
    c, s = rng.randint(1, 9), rng.choice((0, 1, 2))
    i, step = rng.choice((0, 1, 2)), rng.choice((1, 2, 2))
    d = rng.randint(2, 7)
    b = rng.randint(2, d**step - 1) if d**step > 2 else 1
    if b == 1 or gcd(b, d) > 1 or gcd(c, d) > 1 or (not i and step == 1):
        raise Reject("nothing shifted")
    r = Fraction(b, d**step)
    above = f"{b}^{{n + {i}}}" if i else f"{b}^{{n}}"
    if c > 1:
        above = rf"{c} \cdot {above}"
    body = frac(above, f"{d}^{{{step}n}}" if step > 1 else f"{d}^{{n}}")
    first = c * Fraction(b) ** (s + i) / Fraction(d) ** (step * s)
    key = first / (1 - r)
    if key.numerator > 500 or key.denominator > 200:
        raise Reject("too long by hand")
    mistakes = [
        (
            Fraction(c) / (1 - r),
            rf"The first term is the whole term at \(n = {s}\).",
            FIRST,
        ),
        (first, "That is the first term alone."),
    ]
    if step == 2 and b < d:
        mistakes.append(
            (
                first / (1 - Fraction(b, d)),
                rf"\({d}^{{2n}}\) is \({d * d}^{{n}}\), so the ratio has {d * d} below.",
                RATIO,
            )
        )
    mistakes.append((first / (1 + r), "The formula subtracts the ratio from 1.", SIGN))
    if i:
        mistakes.append(
            (
                c * Fraction(b) ** s / Fraction(d) ** (step * s) / (1 - r),
                rf"The exponent \(n + {i}\) puts {i} more factors of {b} in every term.",
                FIRST,
            )
        )
    return typed(
        [math(series(body, s), display=True), SUM_Q],
        key,
        mistakes,
        work(
            "Find the term at the first index, then the number that takes one term to the next.",
            rf"a_{{{s}}} = {mathwrite.number(first)}, \quad r = {mathwrite.number(r)}",
            _sum_steps(first, r),
        ),
        identity=f"{body} {s}",
    )


def _two_series(rng: Random) -> Draft:
    c, s = rng.randint(3, 9), rng.choice((0, 1, 1, 2))
    a, b = rng.sample(range(1, c), 2)
    if gcd(a, c) > 1 or gcd(b, c) > 1:
        raise Reject("an unreduced fraction")
    sign = rng.choice((1, -1))
    ra, rb = Fraction(a, c), Fraction(b, c)

    def part(r: Fraction, start: int) -> Fraction:
        return r**start / (1 - r)

    key = part(ra, s) + sign * part(rb, s)
    top = f"{'1' if a == 1 else f'{a}^{{n}}'} {'+' if sign > 0 else '-'} " + (
        "1" if b == 1 else f"{b}^{{n}}"
    )
    mistakes = [
        (
            part(ra, s) - sign * part(rb, s),
            "The two sums are combined with the sign between the two powers.",
            SIGN,
        ),
        (part(ra, s), "That is the sum of the first power alone."),
    ]
    if s:
        mistakes.insert(
            0,
            (
                part(ra, 0) + sign * part(rb, 0),
                rf"Both series start at \(n = {s}\), so each first term has that power.",
                FIRST,
            ),
        )
    joined = Fraction(a + sign * b, c)
    if 0 < abs(joined) < 1:
        mistakes.append(
            (
                joined**s / (1 - joined),
                "The two powers are separate series with separate ratios.",
                RATIO,
            )
        )
    return typed(
        [math(series(frac(top, f"{c}^{{n}}"), s), display=True), SUM_Q],
        key,
        mistakes,
        work(
            "Split the fraction into two geometric series and find each sum. Then "
            + ("add them." if sign > 0 else "take the second from the first."),
            rf"{_sum_steps(ra**s, ra)}, \qquad {_sum_steps(rb**s, rb)}",
            rf"\text{{sum}} = {mathwrite.number(key)}",
        ),
        identity=f"{a} {b} {c} {s} {sign}",
    )


# -- t1 hard ----------------------------------------------------------------


def _ball(rng: Random) -> Draft:
    r = _ratio(rng, 8, negative=False)
    h = rng.randint(2, 60)
    key = h * (1 + r) / (1 - r)
    mistakes = [
        (h / (1 - r), "That adds the falls only. The ball also rises.", None),
        (2 * h / (1 - r), "The first fall has no rise before it, so it counts once.", FIRST),
        (h * r / (1 - r), "That adds the rises only. The ball also falls.", None),
        (2 * h * r / (1 - r), "The first fall, before any bounce, was left out.", FIRST),
    ]
    return typed(
        [
            f"A ball is dropped from a height of {h} meters. Each time it hits the ground it rises "
            rf"to \(\frac{{{r.numerator}}}{{{r.denominator}}}\) of the height it last fell from. "
            "What total distance, in meters, does it travel?",
        ],
        key,
        mistakes,
        work(
            "After the first fall each height is covered twice, up and down.",
            rf"{h} + 2 \cdot {h} \cdot {frac(mathwrite.number(r), f'1 - {mathwrite.number(r)}')}"
            f" = {mathwrite.number(key)}",
        ),
        identity=f"{h} {r}",
    )


def _x_for_sum(rng: Random) -> Draft:
    c, s = rng.randint(1, 9), rng.choice((0, 1))
    total = Fraction(rng.randint(1, 12), rng.choice((1, 1, 2, 3, 4)))
    if rng.random() < 0.25:
        total = -total / 30
    if s == 0 and total <= Fraction(1, 2) or s == 1 and total <= Fraction(-1, 2):
        raise Reject("no x gives that sum")
    ratio = 1 - 1 / total if s == 0 else total / (1 + total)
    key = c * ratio
    other = total / (1 + total) if s == 0 else 1 - 1 / total
    body = rf"\left(\frac{{x}}{{{c}}}\right)^{{n}}" if c > 1 else "x^{n}"
    first = "1" if s == 0 else r"\frac{x}{%d}" % c if c > 1 else "x"
    mistakes = [
        (c * other, rf"The first term, at \(n = {s}\), is \({first}\).", FIRST),
        (c * total, "The sum is not the ratio. Solve the sum formula for x.", RATIO),
    ]
    if c > 1:
        mistakes.append((ratio, rf"That is the ratio. It is \(x\) over {c}.", RATIO))
    under = rf"1 - \frac{{x}}{{{c}}}" if c > 1 else "1 - x"
    return typed(
        [
            math(series(body, s), display=True),
            rf"For what value of \(x\) is the sum of this series \({mathwrite.number(total)}\)?",
        ],
        key,
        mistakes,
        work(
            "Write the sum in terms of x and set it equal to the number given.",
            rf"{frac(first, under)} = {mathwrite.number(total)}",
            rf"x = {mathwrite.number(key)}",
        ),
        identity=f"{c} {s} {total}",
    )


# -- t2 easy ----------------------------------------------------------------


def _which_has_sum(rng: Random) -> Draft:
    # Two signs of the ratio by two first indices: the key is each of the four as often.
    a, r = rng.randint(2, 12), _ratio(rng, 6, negative=False)
    rows = [(s, sign) for s in (0, 1) for sign in (1, -1)]
    key_row = rng.choice(rows)

    def value(row: tuple) -> Fraction:
        s, sign = row
        return a * (sign * r) ** s / (1 - sign * r)

    options = []
    for row in rows:
        s, sign = row
        options.append(
            Option(
                named(_geometric(Fraction(a), sign * r), s),
                rf"Its sum is \({mathwrite.number(value(row))}\).",
                row == key_row,
                None if row == key_row else SIGN if s == key_row[0] else FIRST,
            )
        )
    s, sign = key_row
    return Draft(
        stem=[paragraph(HAS_Q.format(mathwrite.number(value(key_row))))],
        answer=Choices(tuple(options)),
        explanation=work(
            "Each sum is the first term over 1 less the ratio.",
            _sum_steps(a * (sign * r) ** s, sign * r),
        ),
        identity=f"{a} {r} {key_row}",
    )


def _which_is_listed(rng: Random) -> Draft:
    # The ratio or 1 over it, with either sign. The listed terms shrink as often as they grow.
    base = _ratio(rng, 6, negative=False)
    r = base if rng.random() < 0.5 else 1 / base
    r *= rng.choice((1, -1))
    first = Fraction(rng.randint(1, 5) * r.denominator**2)
    s = rng.choice((0, 1))
    exponent = "n" if not s else "n - 1"
    shown = [first * r**k for k in range(4)]
    rows = [
        (r, "Its terms are the ones listed."),
        (-r, "Its signs do not match: check a term over the one before."),
        (1 / r, "Its ratio is turned over: the second term is not the listed one."),
        (-1 / r, "Its ratio is turned over and has the other sign."),
    ]
    options = [
        Option(
            named(_geometric(first, ratio, exponent), s),
            why,
            not place,
            None if not place else SIGN if ratio == -r else RATIO,
        )
        for place, (ratio, why) in enumerate(rows)
    ]
    return Draft(
        stem=[
            paragraph(LISTED_Q),
            math(_plus(shown) + r" + \cdots", display=True),
        ],
        answer=Choices(tuple(options)),
        explanation=work(
            "The first term is the one listed first, and the ratio is a term over the one before.",
            rf"a = {mathwrite.number(first)}, \quad r = {mathwrite.number(r)}",
        ),
        identity=f"{first} {r} {s}",
    )


# -- t2 medium --------------------------------------------------------------


def _interval(low: Fraction, high: Fraction) -> str:
    return f"{mathwrite.number(low)} < x < {mathwrite.number(high)}"


def _where(rng: Random) -> Draft:
    # The radius m/k or k/m, the centre b/k or its mirror image. m and k are drawn alike, so
    # neither radius looks more likely.
    m, k = rng.sample(range(2, 10), 2)
    b = k * nonzero(rng, -6, 6)  # a whole center, so no end's denominator tells the radius
    if gcd(m, k) > 1:
        raise Reject("a common factor")
    inner = mathwrite.linear(k, -b)
    center, radius = Fraction(b, k), Fraction(m, k)
    turned = "The distance is turned over: solve the inequality for x again."
    moved = rf"The center is where \({inner}\) is 0."
    rows = [
        (center, radius, "The ratio has size below 1 exactly here.", None),
        (center, 1 / radius, turned, RATIO),
        (-center, radius, moved, SIGN),
        (-center, 1 / radius, f"{moved} {turned}", SIGN),
    ]
    options = [
        Option(math(_interval(c - d, c + d)), why, not place, trap)
        for place, (c, d, why, trap) in enumerate(rows)
    ]
    body = rf"\left({frac(inner, str(m))}\right)^{{n}}"
    return Draft(
        stem=[math(series(body, rng.choice((0, 1))), display=True), paragraph(WHERE_Q)],
        answer=Choices(tuple(options)),
        explanation=work(
            "A geometric series converges exactly when the size of its ratio is below 1.",
            rf"\left|{inner}\right| < {m}",
            _interval(center - radius, center + radius),
        ),
        identity=f"{m} {k} {b}",
    )


def _partial(rng: Random) -> Draft:
    a, s = rng.randint(1, 9), rng.randint(1, 6)
    r = rng.choice(
        tuple(Fraction(p, q) for p, q in ((1, 2), (1, 3), (2, 3), (1, 4), (3, 4), (2, 1), (3, 1)))
    )
    # The first term and the number of terms, each right or one off, up or down alike.
    other_first = rng.choice((s - 1, s + 1))
    count = 1 - s  # the number of terms is n + count
    other_count = count + rng.choice((-1, 1))

    def said(power: int, terms: int) -> str:
        exponent = "n" if not terms else f"n {'+' if terms > 0 else '-'} {abs(terms)}"
        below = f"1 - {mathwrite.number(r)}"
        top = a * r**power
        head = "" if top == 1 else mathwrite.number(top)
        inner = rf"\left(1 - {_power(r, exponent)}\right)"
        return frac(f"{head}{inner}", below)

    firsts = rf"The first term is the one at \(k = {s}\)."
    counts = (
        f"From {s} to n there are n {'+' if count > 0 else '-'} {abs(count)} terms."
        if count
        else ("From 1 to n there are n terms.")
    )
    rows = [
        (s, count, "The first term and the number of terms are both right.", None),
        (other_first, count, firsts, FIRST),
        (s, other_count, counts, FIRST),
        (other_first, other_count, f"{firsts} {counts}", FIRST),
    ]
    options = [
        Option(math(said(power, terms)), why, not place, trap)
        for place, (power, terms, why, trap) in enumerate(rows)
    ]
    body = _geometric(Fraction(a), r, "k")
    return Draft(
        stem=[
            math(rf"\sum_{{k={s}}}^{{n}} {body}", display=True),
            paragraph(PARTIAL_Q),
        ],
        answer=Choices(tuple(options)),
        explanation=work(
            "A finite geometric sum is the first term times 1 less r to the number of terms, over "
            "1 less r.",
            said(s, count),
        ),
        identity=f"{a} {r} {s}",
    )


# -- t2 hard ----------------------------------------------------------------


def _as_function(rng: Random) -> Draft:
    m, k = rng.sample(range(2, 10), 2)
    c, s = nonzero(rng, -9, 9), rng.choice((0, 1))
    if gcd(m, k) > 1:
        raise Reject("a common factor")
    center, radius = Fraction(c), Fraction(m, k)

    def total(middle: int, start: int) -> str:
        """The sum of the series centered there that starts at this index."""
        step = rf"{k}({mathwrite.shift('x', middle)})"
        return frac(str(m) if not start else step, f"{m} - {step}")

    # Each function goes with its own interval, so neither half of an option vouches for the other.
    inner = mathwrite.linear(k, -k * c)
    moved = rf"The center is where \({inner}\) is 0, so it is {c}."
    opening = "1" if not s else frac(inner, str(m))
    started = rf"The series starts at \(n = {s}\), so its first term is \({opening}\)."
    rows = [
        (c, s, "The sum and the interval are both right.", None),
        (c, 1 - s, started, FIRST),
        (-c, s, moved, SIGN),
        (-c, 1 - s, f"{started} {moved}", FIRST),
    ]
    options = [
        Option(
            rf"\({total(middle, start)}\) for \({_interval(middle - radius, middle + radius)}\)",
            why,
            not place,
            trap,
        )
        for place, (middle, start, why, trap) in enumerate(rows)
    ]
    body = rf"\left({frac(inner, str(m))}\right)^{{n}}"
    return Draft(
        stem=[math(series(body, s), display=True), paragraph(FUNCTION_Q)],
        answer=Choices(tuple(options)),
        explanation=work(
            "The sum is the first term over 1 less the ratio, where the ratio has size below 1.",
            rf"{total(c, s)}, \qquad {_interval(center - radius, center + radius)}",
        ),
        identity=f"{m} {k} {c} {s}",
    )


# a number that can also be written as a power
AS_POWER = {4: "2^{2n}", 8: "2^{3n}", 9: "3^{2n}", 16: "2^{4n}", 25: "5^{2n}", 27: "3^{3n}"}
NUMBERS = (2, 3, 4, 5, 7, 8, 9, 10, 11, 16, 25, 27)


def _behaving(rng: Random, kind: str) -> tuple[str, Fraction]:
    small, large = sorted(rng.sample(NUMBERS, 2))
    if gcd(small, large) > 1:
        raise Reject("a common factor")
    top, bottom = (small, large) if kind in ("above", "below") else (large, small)
    negative = kind in ("below", "swings")
    above = AS_POWER.get(top) if rng.random() < 0.7 else None
    under = AS_POWER.get(bottom) if rng.random() < 0.7 else None
    above = above or f"{top}^{{n}}"
    under = under or f"{bottom}^{{n}}"
    if negative:
        above = rf"(-1)^{{n}} \cdot {above}"
    lead = rng.randint(1, 9)
    if gcd(lead, bottom) > 1:
        raise Reject("an unreduced fraction")
    if lead > 1:
        above = rf"{lead} \cdot {above}"
    return frac(above, under), Fraction(-top if negative else top, bottom)


def _which_behaves(rng: Random) -> Draft:
    wanted = rng.choice(tuple(BEHAVES))
    kinds = [wanted, *[kind for kind in BEHAVES if kind != wanted]]
    rows = [(kind, *_behaving(rng, kind)) for kind in kinds]
    said = {
        "above": "its sum is above its first term",
        "below": "its sum is below its first term",
        "grows": "its partial sums grow without bound",
        "swings": "its partial sums change sign and grow",
    }
    options = [
        Option(
            named(body, 0),
            rf"Its ratio is \({mathwrite.number(r)}\), so {said[kind]}.",
            kind == wanted,
            None if kind == wanted else NONE if kind in ("grows", "swings") else SIGN,
        )
        for kind, body, r in rows
    ]
    return Draft(
        stem=[paragraph(BEHAVES[wanted])],
        answer=Choices(tuple(options)),
        explanation=work(
            "Write each term as one number to the power n. A ratio of size below 1 gives a sum, "
            "above the first term for a positive ratio and below it for a negative one.",
            rf"r = {mathwrite.number(rows[0][2])}",
        ),
        identity=wanted + "".join(sorted(body for _, body, _ in rows)),
    )


# -- solvers ------------------------------------------------------------------


def _added(term: Callable, first: int):
    """The terms added until they no longer matter."""
    total, n = mpmath.mpf(0), first
    while True:
        value = term(n)
        total += value
        n += 1
        if n > first + 20 and abs(value) < mpmath.mpf("1e-45"):
            return total
        if n > first + 20000:
            raise ValueError("the terms do not die away")


def _rational(value) -> Fraction:
    found = Fraction(mpmath.nstr(value, 40)).limit_denominator(10**7)
    if abs(value - mpmath.mpf(found.numerator) / found.denominator) > mpmath.mpf("1e-25"):
        raise ValueError(f"not a simple number: {value}")
    return found


def _displayed(q: Printed) -> str:
    (tex,) = [block["tex"] for block in q.stem if block["type"] == "math-display"]
    return tex


def _listed_values(tex: str) -> list[Fraction]:
    body = tex.removesuffix(r" + \cdots")
    if body == tex:
        raise ValueError("the terms do not go on")
    parts = re.findall(r"(^-?|[+-] )(\\frac\{\d+\}\{\d+\}|\d+)", body)
    values = [
        mathread.read_expr(number).exact() * (-1 if "-" in sign else 1) for sign, number in parts
    ]
    ratio = values[1] / values[0]
    if any(b / a != ratio for a, b in zip(values, values[1:])):
        raise ValueError("not geometric")
    return values


def _solve_typed(q: Printed) -> Fraction:
    q = asked(q)
    question = plain_text([q.stem[-1]])
    with mpmath.workdps(60):
        ball = BALL_Q.fullmatch(question)
        if ball:
            height = mpmath.mpf(int(ball[1]))
            back = mathread.read_expr(ball[2]).exact()
            back = mpmath.mpf(back.numerator) / back.denominator
            return _rational(height + 2 * _added(lambda n: height * back**n, 1))
        wanted = SOLVE_Q.fullmatch(question)
        if wanted:
            first, body = read_series(_displayed(q))
            total = mathread.read_expr(wanted[1]).exact()
            expr = mathread.read_expr(body)
            edge = next(Fraction(c) for c in range(1, 40) if not converges_value(expr, first, c))
            goal = mpmath.mpf(total.numerator) / total.denominator

            high = mpmath.mpf(edge.numerator) * (1 - mpmath.mpf("1e-6"))
            x = mpmath.findroot(
                lambda x: _closed(expr, first, x) - goal, (-high, high), solver="anderson"
            )
            if abs(_added(lambda n: expr(n=n, x=x), first) - goal) > mpmath.mpf("1e-15"):
                raise ValueError("the terms do not add to the sum")
            return _rational(x)
        if question != SUM_Q:
            raise ValueError("a question this does not know")
        tex = _displayed(q)
        if tex.startswith(r"\sum"):
            first, body = read_series(tex)
            return _rational(_added(real_term(body), first))
        values = _listed_values(tex)
        ratio = values[1] / values[0]
        step = mpmath.mpf(ratio.numerator) / ratio.denominator
        start = mpmath.mpf(values[0].numerator) / values[0].denominator
        return _rational(_added(lambda n: start * step**n, 0))


def _solve_choice(q: Printed) -> list[str]:
    q = asked(q)
    question = plain_text([q.stem[-1]])
    head = plain_text([q.stem[0]])
    with mpmath.workdps(60):
        has = re.fullmatch(r"Which of these series has the sum \\\((.*)\\\)\?", question)
        if has:
            total = mathread.read_expr(has[1]).exact()
            found = []
            for identifier, content in q.options:
                first, body = read_named(content)
                if _rational(_added(real_term(body), first)) == total:
                    found.append(identifier)
            return found
        if head == LISTED_Q:
            values = _listed_values(_displayed(q))
            found = []
            for identifier, content in q.options:
                first, body = read_named(content)
                term = exact_term(body)
                if all(term(first + k) == value for k, value in enumerate(values)):
                    found.append(identifier)
            return found
        if question == WHERE_Q:
            _, body = read_series(_displayed(q))
            expr = mathread.read_expr(body)
            sets = {identifier: _read_between(block["tex"]) for identifier, (block,) in q.options}
            points = _probes(sets.values())
            truth = {x: converges_value(expr, 1, x) for x in points}
            return [
                identifier
                for identifier, (low, high) in sets.items()
                if all((low < x < high) == truth[x] for x in points)
            ]
        if question == PARTIAL_Q:
            tex = _displayed(q)
            found_sum = re.fullmatch(r"\\sum_\{k=(\d+)\}\^\{n\} (.*)", tex)
            low, body = int(found_sum[1]), mathread.read_expr(found_sum[2])
            direct = {n: sum(body.exact(k=k) for k in range(low, n + 1)) for n in range(7, 13)}
            found = []
            for identifier, (block,) in q.options:
                option = mathread.read_expr(block["tex"])
                if all(option.exact(n=n) == value for n, value in direct.items()):
                    found.append(identifier)
            return found
        if question == FUNCTION_Q:
            first, body = read_series(_displayed(q))
            expr = mathread.read_expr(body)
            sets, totals = {}, {}
            for identifier, content in q.options:
                said = re.fullmatch(r"\\\((.*)\\\) for \\\((.*)\\\)", plain_text(content))
                totals[identifier] = mathread.read_expr(said[1])
                sets[identifier] = _read_between(said[2])
            points = _probes(sets.values())
            truth = {x: converges_value(expr, first, x) for x in points}
            found = []
            for identifier, (low, high) in sets.items():
                if not all((low < x < high) == truth[x] for x in points):
                    continue
                middle = (low + high) / 2
                for step in (Fraction(1, 5), Fraction(1, 3), Fraction(-1, 2)):  # not the center
                    x = middle + step * (high - low) / 2
                    at = mpmath.mpf(x.numerator) / x.denominator
                    added = _added(lambda n, at=at: expr(n=n, x=at), first)
                    if not mathread.close(totals[identifier](x=at), added):
                        break
                else:
                    found.append(identifier)
            return found
        wanted = next((kind for kind, line in BEHAVES.items() if line == question), None)
        if wanted is None:
            raise ValueError("a question this does not know")
        found = []
        for identifier, content in q.options:
            first, body = read_named(content)
            term = exact_term(body)
            start, ratio = term(first), term(first + 1) / term(first)
            if any(term(first + k + 1) != ratio * term(first + k) for k in range(1, 6)):
                raise ValueError("not geometric")
            if abs(ratio) < 1:
                total = _added(real_term(body), first)
                kind = (
                    "above" if total > mpmath.mpf(start.numerator) / start.denominator else "below"
                )
            else:
                partial = [sum(term(first + j) for j in range(k + 1)) for k in range(40, 44)]
                kind = "grows" if all(value > 0 for value in partial) else "swings"
            if kind == wanted:
                found.append(identifier)
        return found


def converges_value(expr, first: int, x) -> bool:
    """Whether a printed series in n and x converges at this x, by its own terms."""
    at = mpmath.mpf(x.numerator) / x.denominator

    def term(n: int):
        return expr(n=n, x=at)

    if term(first + 1) == 0:
        return True
    return abs(term(first + 2) / term(first + 1)) < 1 - mpmath.mpf("1e-30")


def _read_between(tex: str) -> tuple[Fraction, Fraction]:
    found = re.fullmatch(r"(.*) < x < (.*)", tex)
    low, high = (mathread.read_expr(found[i]).exact() for i in (1, 2))
    return low, high


def _probes(sets) -> set:
    """Points at, just inside and just outside every end, and between them."""
    ends = sorted({value for pair in sets for value in pair})
    points = set()
    for value in ends:
        points |= {value, value + Fraction(1, 997), value - Fraction(1, 997)}
    points |= {(a + b) / 2 for a, b in zip(ends, ends[1:])}
    points |= {ends[0] - 5, ends[-1] + 5}
    return points


def _closed(expr, first: int, x):
    """first term over 1 less the ratio, both read from the printed term at x."""
    a, b = expr(n=first, x=x), expr(n=first + 1, x=x)
    return a / (1 - b / a) if a else a


TYPED = {
    "easy": (_sum_series, _sum_listed),
    "medium": (_shifted, _two_series),
    "hard": (_ball, _x_for_sum),
}
CHOICE = {
    "easy": (_which_has_sum, _which_is_listed),
    "medium": (_where, _partial),
    "hard": (_as_function, _which_behaves),
}

TEMPLATES = templates(
    TYPED,
    CHOICE,
    _solve_typed,
    _solve_choice,
    {"easy": 45, "medium": 75, "hard": 110},
)


# -- machine checks of the hand-written questions ----------------------------


def _s02(q) -> Fraction:
    """The body followed dose by dose."""
    text = plain_text(q.stem[:1])
    dose = int(re.search(r"takes (\d+) milligrams", text)[1])
    left = Fraction(int(re.search(r"(\d+) percent", text)[1]), 100)
    held = mpmath.mpf(0)
    for _ in range(400):
        held = held * left.numerator / left.denominator + dose
    return _rational(held)


def _s03(q) -> Fraction:
    """The ratio found by halving, from the two sums, then the first term."""
    total, squares = (int(found) for found in re.findall(r"has sum (\d+)", plain_text(q.stem[:1])))
    low, high = Fraction(-999, 1000), Fraction(999, 1000)
    for _ in range(80):
        middle = (low + high) / 2
        first = total * (1 - middle)
        if first**2 / (1 - middle**2) > squares:
            low = middle
        else:
            high = middle
    ratio = low.limit_denominator(1000)
    first = total * (1 - ratio)
    if sum(first * ratio**k for k in range(80)) - total > Fraction(1, 10**9):
        raise ValueError("the terms do not add to the sum")
    if first**2 / (1 - ratio**2) != squares:
        raise ValueError("no whole answer")
    return first


def _s04(q) -> str:
    """Each function against the terms added at two points inside."""
    _, body = read_series(_displayed(q))
    expr = mathread.read_expr(body)
    right = []
    with mpmath.workdps(60):
        for identifier, content in q.options.items():
            ((tex,),) = [formulas(content)]
            option = mathread.read_expr(tex)
            if all(
                mathread.close(option(x=x), _added(lambda n, x=x: expr(n=n, x=x), 0))
                for x in (mpmath.mpf(1), mpmath.mpf(-2))
            ):
                right.append(identifier)
    (only,) = right
    return only


def _s05(q) -> str:
    """Each series added up, against the decimal the question repeats."""
    block = re.search(r"block (\d+) repeats", plain_text(q.stem[:1]))[1]
    wanted = Fraction(int(block), 10 ** len(block) - 1)
    right = []
    with mpmath.workdps(60):
        for identifier, content in q.options.items():
            first, body = read_named(content)
            term = real_term(body)
            if (
                term(first + 40) < term(first) * mpmath.mpf("1e-9")
                and _rational(_added(term, first)) == wanted
            ):
                right.append(identifier)
    (only,) = right
    return only


CHECKS = {
    "s02": when_asked(
        r"A patient takes \d+ milligrams of a medicine at the same time every day\. After one "
        r"day, \d+ percent of whatever was in the body is still there\. As the days go on, the "
        r"amount in the body just after a dose approaches a limit\. What is that limit, in "
        r"milligrams\?",
        _s02,
    ),
    "s03": when_asked(
        r"A geometric series has sum \d+\. The series made of the squares of its terms has sum "
        r"\d+\. What is the first term of the original series\?",
        _s03,
    ),
    "s04": when_asked(
        r"For \\\(\\left\|x\\right\| < 3\\\), which function is the sum of this series\?",
        _s04,
    ),
    "s05": when_asked(
        r"Which of these series has the sum \\\(0\.272727\\ldots\\\), where the block \d+ "
        r"repeats forever\?",
        _s05,
    ),
}
