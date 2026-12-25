r"""Unit 10 sequences, partial sums and the divergence test.

``t1`` is typed: the limit of a sequence or a partial sum (easy), one term from a formula for the
partial sums, or the sum of a series that telescopes (medium), the sum from a later index, or a
telescoping series with a gap (hard). ``t2`` is a choice: which series the nth term test shows to
diverge, or for which it says nothing (easy); which series converges, or diverges though its terms
go to 0, or whose terms go to another number or nowhere, or the term that goes with a formula for
the partial sums (medium); which telescoping series has a given sum, or the partial sum of one
(hard).

``draw`` knows each limit and sum from the way it builds the terms. The solvers add up the printed
terms and extrapolate, and judge convergence from the terms far out (``_u10.settle``).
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
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.bc._shared import bracket, frac, typed, work
from apcy.trainer.templates.bc._u10 import (
    asked,
    exact_term,
    known,
    named,
    read_named,
    read_series,
    real_term,
    series,
    settle,
    templates,
    when_asked,
)

SKILL = "bc-u10-series-basics"

ZERO = "terms-zero"
PARTIAL = "partial-as-term"
INDEX = "index"

LIMIT_Q = "What is the limit of this sequence as \\(n\\) grows without bound?"
NTH_Q = "Which of these series does the nth term test show to diverge?"
SILENT_Q = "About which of these series does the nth term test say nothing?"
CLASSES = {
    "converges": "Which of these series converges?",
    "slow": "Which of these series diverges although its terms go to 0?",
    "level": "Which of these series has terms that go to a number other than 0?",
    "wild": "Which of these series has terms that do not approach any number?",
}
TERM_Q = {
    0: "Which of these is \\(a_{n}\\) for \\(n \\geq 2\\)?",
    1: "Which of these is \\(a_{n+1}\\) for \\(n \\geq 1\\)?",
}
HAS_Q = "Which of these series has the sum \\({}\\)?"
SUMS_Q = (
    "Which of these is the sum of the first \\(n\\) terms of this series, for every large \\(n\\)?"
)


def _poly(a: int, b: int, power: int = 1) -> str:
    """a n^power + b."""
    return mathwrite.signed_sum([(a, mathwrite.power("n", power)), (b, "1")])


def _over(top: int, shift: int) -> str:
    """top / (n + shift)."""
    return frac(str(top), _poly(1, shift))


# -- t1 easy ----------------------------------------------------------------


def _limit(rng: Random) -> Draft:
    form = rng.choice(("degrees", "roots", "powers"))
    a, c = rng.randint(2, 9), rng.randint(2, 9)
    b, d = rng.randint(1, 9), rng.randint(1, 9)
    if gcd(a, c) > 1 or gcd(a, b) > 1 or gcd(c, d) > 1:
        raise Reject("a common factor")
    if form == "degrees":
        power = rng.choice((1, 2, 3))
        body = frac(_poly(a, b, power), _poly(c, -d, power))
        key = Fraction(a, c)
        other = Fraction(-b, d)
        words = "Divide the top and the bottom by the highest power of n."
        swapped = "That is the quotient of the constants. The highest powers decide."
    elif form == "roots":
        a, c = a * a, rng.randint(2, 9)
        if gcd(a, c) > 1:
            raise Reject("a common factor")
        body = frac(rf"\sqrt{{{_poly(a, b, 2)}}}", _poly(c, d))
        root = int(a**0.5)
        key = Fraction(root, c)
        other = Fraction(a, c)
        words = "The top grows like n times the square root of its leading number."
        swapped = "The square root applies to the leading number too."
    else:
        low = rng.randint(2, 5)
        body = frac(
            rf"{a} \cdot {low + 1}^{{n}} + {low}^{{n}}", rf"{c} \cdot {low + 1}^{{n}} + {b}"
        )
        if gcd(a, c) > 1 or gcd(c, b) > 1:
            raise Reject("a common factor")
        key = Fraction(a, c)
        other = Fraction(1, b)
        words = f"Divide the top and the bottom by {low + 1} to the n."
        swapped = "The fastest power decides, not the slower one."
    mistakes = [
        (other, swapped),
        (1 / key, "The quotient is turned over."),
        (0, "The top grows as fast as the bottom, so the terms do not die away.", ZERO),
    ]
    return typed(
        [math(f"a_{{n}} = {body}", display=True), LIMIT_Q],
        key,
        mistakes,
        work(words, rf"\lim_{{n \to \infty}} a_{{n}} = {mathwrite.number(key)}"),
        identity=body,
    )


def _early_sum(rng: Random) -> Draft:
    form = rng.choice(("telescope", "alternate", "power"))
    n = rng.choice((3, 4, 5))
    c = rng.randint(1, 9)
    if form == "telescope":
        k = rng.randint(1, 4)
        body = (
            rf"\left({_over(c, k - 1)} - {_over(c, k)}\right)"
            if c > 1
            else (rf"\left(\frac{{1}}{{{_poly(1, k - 1)}}} - \frac{{1}}{{{_poly(1, k)}}}\right)")
        )
        value = lambda j: Fraction(c, j + k - 1) - Fraction(c, j + k)  # noqa: E731
    elif form == "alternate":
        k = rng.randint(1, 7)
        body = rf"(-1)^{{n}} \left({_poly(c, k)}\right)"
        value = lambda j: (-1) ** j * (c * j + k)  # noqa: E731
    else:
        b = rng.choice((2, 3))
        body = frac(f"{b}^{{n}}", _poly(c, 1)) if c > 1 else frac(f"{b}^{{n}}", "n + 1")
        value = lambda j: Fraction(b**j, c * j + 1)  # noqa: E731
    terms = [Fraction(value(j)) for j in range(1, n + 1)]
    key = sum(terms)
    if key.denominator > 60:
        raise Reject("too long by hand")
    mistakes = [
        (terms[-1], f"That is the term number {n}, not the sum of the first {n}.", PARTIAL),
        (sum(terms[:-1]), f"That stops one term early: add {n} terms.", INDEX),
        (key + Fraction(value(n + 1)), f"That takes one term too many: add {n} terms.", INDEX),
    ]
    return typed(
        [
            math(series(body), display=True),
            f"What is the sum of the first {n} terms of this series?",
        ],
        key,
        mistakes,
        work(
            f"Write out the first {n} terms and add them.",
            rf"{' + '.join(bracket(mathwrite.number(t)) for t in terms)} = {mathwrite.number(key)}",
        ),
        identity=f"{body} {n}",
    )


# -- t1 medium --------------------------------------------------------------


def _partial_formula(rng: Random) -> tuple[str, Callable, Fraction]:
    """S_n as TeX, as a function of n, and its limit."""
    a, c = rng.randint(1, 9), rng.randint(1, 5)
    b, d = rng.randint(-9, 9), rng.randint(1, 6)
    if gcd(a, c) > 1 or gcd(c, d) > 1 or gcd(a, b or c) > 1 or a * d == b * c:
        raise Reject("a common factor")
    tex = frac(_poly(a, b), _poly(c, d))
    return tex, lambda n: Fraction(a * n + b, c * n + d), Fraction(a, c)


def _term_of_sums(rng: Random) -> Draft:
    tex, sums, limit = _partial_formula(rng)
    k = rng.choice((2, 3, 4, 5))
    key = sums(k) - sums(k - 1)
    if key.denominator > 100:
        raise Reject("too long by hand")
    mistakes = [
        (sums(k), f"That is the sum of the first {k} terms, not term {k}.", PARTIAL),
        (sums(k + 1) - sums(k), f"That is term {k + 1}.", INDEX),
        (-key, "Take the earlier sum from the later one."),
        (limit, "That is the sum of the whole series.", PARTIAL),
    ]
    return typed(
        [
            r"The sum of the first \(n\) terms of \(\sum_{n=1}^{\infty} a_{n}\) is given "
            r"below.",
            math(f"S_{{n}} = {tex}", display=True),
            rf"What is \(a_{{{k}}}\)?",
        ],
        key,
        mistakes,
        work(
            "A term is the difference of two partial sums.",
            rf"a_{{{k}}} = S_{{{k}}} - S_{{{k - 1}}} = {mathwrite.number(sums(k))} - "
            rf"{bracket(mathwrite.number(sums(k - 1)))} = {mathwrite.number(key)}",
        ),
        identity=f"{tex} {k}",
    )


def _telescope(rng: Random) -> Draft:
    c, s = rng.randint(1, 12), rng.randint(0, 5)
    step = rng.choice((1, 1, 2))
    first, second = _poly(step, s), _poly(step, s + step)
    body = rf"\left({frac(str(c), first)} - {frac(str(c), second)}\right)"
    if step + s == 0 or gcd(c, gcd(step, s)) > 1 or gcd(c, gcd(step, s + step)) > 1:
        raise Reject("a term with 0 below, or an unreduced one")
    key = Fraction(c, step + s)
    mistakes = [
        (0, "The terms go to 0, but their sum does not have to be 0.", ZERO),
        (
            Fraction(c, step + s) - Fraction(c, 2 * step + s),
            "That is the first term alone.",
            PARTIAL,
        ),
        (c, f"Put n = 1 into the first piece: it is {c} over {step + s}."),
    ]
    if s:
        mistakes.append((Fraction(c, s), "The sum starts at n = 1, not 0.", INDEX))
    return typed(
        [math(series(body), display=True), "What is the sum of this series?"],
        key,
        mistakes,
        work(
            "Write out the partial sum: each second piece cancels the next first piece.",
            rf"S_{{n}} = {frac(str(c), str(step + s))} - {frac(str(c), _poly(step, s + step))}",
            rf"\lim_{{n \to \infty}} S_{{n}} = {mathwrite.number(key)}",
        ),
        identity=body,
    )


# -- t1 hard ----------------------------------------------------------------


def _later(rng: Random) -> Draft:
    tex, sums, limit = _partial_formula(rng)
    m = rng.choice((3, 4, 5, 6))
    key = limit - sums(m - 1)
    if key.denominator > 100:
        raise Reject("too long by hand")
    mistakes = [
        (limit - sums(m), f"That leaves out term {m} as well.", INDEX),
        (limit, "That is the sum from the first term on.", INDEX),
        (limit - (sums(m) - sums(m - 1)), f"Take away all the terms before term {m}.", PARTIAL),
        (sums(m - 1), "Those are the terms left out, not the ones asked for."),
    ]
    return typed(
        [
            r"The sum of the first \(n\) terms of \(\sum_{n=1}^{\infty} a_{n}\) is given "
            r"below.",
            math(f"S_{{n}} = {tex}", display=True),
            rf"What is \(\sum_{{n={m}}}^{{\infty}} a_{{n}}\)?",
        ],
        key,
        mistakes,
        work(
            "The whole sum is the limit of the partial sums. Take away the terms before the start.",
            rf"{mathwrite.number(limit)} - S_{{{m - 1}}} = {mathwrite.number(limit)} - "
            rf"{bracket(mathwrite.number(sums(m - 1)))} = {mathwrite.number(key)}",
        ),
        identity=f"{tex} {m}",
    )


def _gap(rng: Random) -> Draft:
    c, k, s = rng.randint(1, 12), rng.choice((2, 2, 3)), rng.randint(0, 2)
    low = f"(n + {s})" if s else "n"
    body = frac(str(c), f"{low} (n + {s + k})")
    pieces = [Fraction(1, s + j) for j in range(1, k + 1)]
    key = Fraction(c, k) * sum(pieces)
    mistakes = [
        (
            sum(pieces) * c,
            f"The split into two fractions divides by {k}.",
            None,
        ),
        (
            Fraction(c, k) * pieces[0],
            f"{k} of the first pieces stay, not one: the two parts are {k} steps apart.",
            INDEX,
        ),
        (
            Fraction(c, (s + 1) * (s + 1 + k)),
            "That is the first term alone.",
            PARTIAL,
        ),
        (0, "The terms go to 0, but their sum is not 0.", ZERO),
    ]
    return typed(
        [math(series(body), display=True), "What is the sum of this series?"],
        key,
        mistakes,
        work(
            "Split the term into two fractions and see which pieces survive.",
            rf"{body} = {frac(str(c), str(k))} \left(\frac{{1}}{{{_poly(1, s)}}} - "
            rf"\frac{{1}}{{{_poly(1, s + k)}}}\right)",
            rf"\text{{sum}} = {frac(str(c), str(k))} \left("
            + " + ".join(mathwrite.number(p) for p in pieces)
            + rf"\right) = {mathwrite.number(key)}",
        ),
        identity=body,
    )


# -- t2 easy ----------------------------------------------------------------


def _term_that(rng: Random, kind: str) -> str:
    """A term of the kind: it goes to 0 with a sum ("converges") or without ("slow"), to another
    number ("level") or nowhere ("wild"). The kinds share their looks, so the shape of a term
    does not tell its kind."""
    a, b, c = rng.randint(1, 9), rng.randint(1, 9), rng.randint(2, 7)
    if gcd(a, c) > 1 or gcd(a, b) > 1 or gcd(c, b) > 1:
        raise Reject("a common factor")
    root_n = r"\sqrt{n}"
    sign = r"(-1)^{n} \cdot "
    power = mathwrite.power("n", rng.choice((2, 3)))
    # Each kind is as often a quotient of two longer parts as a short term.
    if rng.random() < 0.5:
        looks = {
            "converges": (
                frac(_poly(a, b), _poly(1, b, 3)),
                frac(_poly(a, b, 2), _poly(c, b, 4)),
                sign + frac(_poly(a, b), _poly(1, b, 2)),
            ),
            "slow": (
                frac(_poly(a, b), _poly(c, b, 2)),
                frac(_poly(a, b, 2), _poly(c, b, 3)),
                frac("n", rf"\sqrt{{{_poly(1, b, 3)}}}"),
            ),
            "level": (
                frac(_poly(a, b), _poly(c, b)),
                frac(_poly(a, b, 2), _poly(c, -b, 2)),
                frac(rf"\sqrt{{{_poly(c * c, b, 2)}}}", _poly(a, b)),
            ),
            "wild": (
                frac(_poly(a, b, 2), _poly(1, b)),
                frac(rf"\sqrt{{{_poly(1, b, 3)}}}", _poly(a, b)),
                sign + frac(_poly(a, b), _poly(c, b)),
            ),
        }
    else:
        looks = {
            "converges": (
                frac(str(a), rng.choice((power, rf"{c}^{{n}}", r"n \sqrt{n}"))),
                rf"\sin\left(\frac{{{a}}}{{n^{{2}}}}\right)",
                sign + frac(str(a), rng.choice((_poly(1, b), root_n, power))),
                frac("n", rf"{c}^{{n}}"),
            ),
            "slow": (
                frac(str(a), _poly(1, b)),
                frac(str(a), root_n),
                rf"\sin\left(\frac{{{a}}}{{n}}\right)",
                rf"\sin\left(\frac{{{a}}}{{\sqrt{{n}}}}\right)",
            ),
            "level": (
                rf"\cos\left(\frac{{{a}}}{{n}}\right)",
                rf"\cos\left(\frac{{{a}}}{{n^{{2}}}}\right)",
                frac("n", _poly(1, b)),
                frac(rf"{c}^{{n}}", rf"{c}^{{n}} + {a}"),
            ),
            "wild": (
                sign + str(c),
                frac(rf"{c}^{{n}}", power),
                sign + rf"\cos\left(\frac{{{a}}}{{n}}\right)",
                root_n,
            ),
        }
    return rng.choice(looks[kind])


WHY = {
    "converges": "Its terms go to 0 fast enough to have a sum.",
    "signs": "Its terms go to 0 and change sign, so they cancel in part and have a sum.",
    "slow": "Its terms go to 0, yet its partial sums grow without bound.",
    "level": "Its terms go to a number that is not 0.",
    "wild": "Its terms do not approach any number.",
}


def _four_series(rng: Random, question: str, kinds: list, right: str) -> Draft:
    bodies = [_term_that(rng, kind) for kind in kinds]
    if len(set(bodies)) != 4:
        raise Reject("a term twice")
    reasons = [
        WHY["signs" if kind == "converges" and "(-1)" in body else kind]
        for kind, body in zip(kinds, bodies)
    ]
    options = [
        Option(named(body), why, kind == right and place == 0, None if not place else ZERO)
        for place, (kind, body, why) in enumerate(zip(kinds, bodies, reasons))
    ]
    return Draft(
        stem=[paragraph(question)],
        answer=Choices(tuple(options)),
        explanation=[
            paragraph(
                f"{reasons[0]} If the terms do not go to 0, the series diverges. If they do, the "
                "test says nothing."
            )
        ],
        identity=question + "".join(sorted(bodies)),
    )


def _diverging(rng: Random) -> Draft:
    kind = rng.choice(("level", "level", "wild"))
    others = rng.sample(("converges", "converges", "slow", "slow"), 3)
    return _four_series(rng, NTH_Q, [kind, *others], kind)


def _silent(rng: Random) -> Draft:
    kind = rng.choice(("converges", "slow"))
    others = rng.sample(("level", "level", "wild", "wild"), 3)
    return _four_series(rng, SILENT_Q, [kind, *others], kind)


# -- t2 medium --------------------------------------------------------------


def _classes(rng: Random) -> Draft:
    wanted = rng.choice(tuple(CLASSES))
    kinds = [wanted, *[kind for kind in CLASSES if kind != wanted]]
    return _four_series(rng, CLASSES[wanted], kinds, wanted)


def _term_expression(rng: Random) -> Draft:
    a, d = rng.randint(1, 12), rng.randint(3, 14)  # no shift that comes to 0 or below
    exponent = rng.choice((1, 1, 2))

    def part(shift: int) -> str:
        base = mathwrite.shift("n", -shift)
        below = (
            mathwrite.power(f"({base})", exponent)
            if shift and exponent > 1
            else (mathwrite.power(base, exponent))
        )
        return frac(str(a), below)

    # Term n or term n + 1 is asked, from the same four options, so that only the stem decides.
    ahead = rng.randint(0, 1)
    s_n, sums = part(d), {shift: part(d + shift) for shift in (-1, 0, 1)}
    later, earlier = sums[ahead], sums[ahead - 1]
    wrong_later, wrong_earlier = sums[1 - ahead], sums[-ahead]
    which = "term n" if ahead else "term n + 1"
    rows = [
        (rf"{later} - {earlier}", "A term is the sum up to it less the sum before it.", None),
        (rf"{wrong_later} - {wrong_earlier}", f"That is {which}.", INDEX),
        (rf"{earlier} - {later}", "Take the earlier sum from the later one.", PARTIAL),
        (rf"{wrong_earlier} - {wrong_later}", f"That is {which}, with its sign changed.", INDEX),
    ]
    options = [Option(math(tex), why, not i, trap) for i, (tex, why, trap) in enumerate(rows)]
    return Draft(
        stem=[
            paragraph(
                r"The sum of the first \(n\) terms of \(\sum_{n=1}^{\infty} a_{n}\) is given below."
            ),
            math(f"S_{{n}} = {s_n}", display=True),
            paragraph(TERM_Q[ahead]),
        ],
        answer=Choices(tuple(options)),
        explanation=work(
            "Each term is the difference of two partial sums.",
            (r"a_{n+1} = S_{n+1} - S_{n}" if ahead else r"a_{n} = S_{n} - S_{n-1}")
            + f" = {rows[0][0]}",
        ),
        identity=f"{s_n} {ahead}",
    )


# -- t2 hard ----------------------------------------------------------------


def _pair(c: int, s: int, g: int) -> str:
    return rf"\left({frac(str(c), _poly(1, s))} - {frac(str(c), _poly(1, s + g))}\right)"


def _value(c: int, s: int, g: int) -> Fraction:
    return c * sum(Fraction(1, s + j) for j in range(1, g + 1))


def _which_sum(rng: Random) -> Draft:
    # Two shifts by two gaps: the key is each of the four.
    c = rng.randint(1, 6)
    s, g = rng.randint(0, 2), rng.randint(1, 2)
    shifts, gaps = (s, s + rng.choice((1, 2))), (g, g + 1)
    rows = [(x, y) for x in shifts for y in gaps]
    key = rng.choice(rows)
    values = [_value(c, *row) for row in rows]
    if len(set(values)) != 4:
        raise Reject("two sums alike")
    options = [
        Option(
            named(_pair(c, *row)),
            rf"Its sum is \({mathwrite.number(_value(c, *row))}\): the first pieces that "
            "are never cancelled.",
            row == key,
            None if row == key else INDEX,
        )
        for row in rows
    ]
    total = _value(c, *key)
    return Draft(
        stem=[paragraph(HAS_Q.format(mathwrite.number(total)))],
        answer=Choices(tuple(options)),
        explanation=work(
            "A series of differences leaves only the first pieces that nothing cancels.",
            rf"{c if c > 1 else ''} \left("
            + " + ".join(mathwrite.number(Fraction(1, key[0] + j)) for j in range(1, key[1] + 1))
            + rf"\right) = {mathwrite.number(total)}",
        ),
        identity=f"{c} {shifts} {gaps} {key}",
    )


def _sums_of(rng: Random) -> Draft:
    c, s, g = rng.randint(1, 9), rng.randint(2, 7), rng.choice((2, 3))
    # The first pieces that stay: one too few or one too many. The last pieces: one step on or
    # one step back. Each as often as the other.
    kept = g + rng.choice((-1, 1))
    slip = 1 + rng.choice((-1, 1))

    def front(count: int) -> str:
        return mathwrite.number(c * sum(Fraction(1, s + j) for j in range(1, count + 1)))

    def tail(shift: int) -> str:
        parts = [frac(str(c), _poly(1, s + shift + j)) for j in range(g)]
        return "".join(f" - {part}" for part in parts)

    pieces = f"{g} first pieces are never cancelled, not {kept}."
    last = "The last pieces that stay are those from the last terms."
    rows = [
        (g, 1, f"{g} first pieces stay and {g} last pieces stay.", None),
        (kept, 1, pieces, INDEX),
        (g, slip, last, INDEX),
        (kept, slip, f"{pieces} {last}", INDEX),
    ]
    options = [
        Option(math(front(count) + tail(shift)), why, not i, trap)
        for i, (count, shift, why, trap) in enumerate(rows)
    ]
    return Draft(
        stem=[math(series(_pair(c, s, g)), display=True), paragraph(SUMS_Q)],
        answer=Choices(tuple(options)),
        explanation=work(
            f"Write out enough terms to see which pieces cancel: {g} stay at each end.",
            rf"S_{{n}} = {front(g)}{tail(1)}",
        ),
        identity=f"{c} {s} {g}",
    )


# -- solvers ------------------------------------------------------------------


def _displayed(q: Printed) -> str:
    (tex,) = [block["tex"] for block in q.stem if block["type"] == "math-display"]
    return tex


def _rational(value) -> Fraction:
    found = Fraction(mpmath.nstr(value, 40)).limit_denominator(10**6)
    if abs(value - mpmath.mpf(found.numerator) / found.denominator) > mpmath.mpf("1e-12"):
        raise ValueError(f"not a simple number: {value}")
    return found


def _limit_of(value: Callable[[int], mpmath.mpf]):
    """The limit of a quantity that settles like a series in 1/n, by Neville's scheme at h = 0."""
    ns = [400 + 200 * i for i in range(10)]
    steps = [mpmath.mpf(1) / n for n in ns]
    row = [value(n) for n in ns]
    for level in range(1, len(ns)):
        row = [
            (steps[i + level] * row[i] - steps[i] * row[i + 1]) / (steps[i + level] - steps[i])
            for i in range(len(ns) - level)
        ]
    return row[0]


def _sum_of(term: Callable, first: int = 1):
    """The sum of a series whose partial sums settle like a series in 1/n."""
    kept: dict[int, mpmath.mpf] = {first - 1: mpmath.mpf(0)}

    def partial(n: int):
        top = max(k for k in kept if k <= n)
        total = kept[top]
        for j in range(top + 1, n + 1):
            total += term(j)
        kept[n] = total
        return total

    return _limit_of(partial)


def _sums(tex: str) -> Callable[[int], Fraction]:
    expr = mathread.read_expr(tex.removeprefix("S_{n} = "))
    return lambda n: expr.exact(n=n)


_GIVEN = "The sum of the first \\(n\\) terms of \\(\\sum_{n=1}^{\\infty} a_{n}\\) is given below. "
_TYPED_ASKS = (
    LIMIT_Q,
    "What is the sum of the first # terms of this series?",
    _GIVEN + "What is \\(a_{#}\\)?",
    _GIVEN + "What is \\(\\sum_{n=#}^{\\infty} a_{n}\\)?",
    "What is the sum of this series?",
)
_CHOICE_ASKS = (
    NTH_Q,
    SILENT_Q,
    *CLASSES.values(),
    *(_GIVEN + line for line in TERM_Q.values()),
    HAS_Q.format("#"),
    SUMS_Q,
)


def _solve_typed(q: Printed) -> Fraction:
    q = asked(q)
    known(q, _TYPED_ASKS)
    question = plain_text([q.stem[-1]])
    with mpmath.workdps(60):
        if question == LIMIT_Q:
            body = _displayed(q).removeprefix("a_{n} = ")
            term = real_term(body)
            # A quotient of powers settles like a series in 1/n, or at once.
            if "^{n}" in body:
                return _rational(term(400))
            return _rational(_limit_of(term))
        first = re.fullmatch(r"What is the sum of the first (\d+) terms of this series\?", question)
        if first:
            start, body = read_series(_displayed(q))
            term = exact_term(body)
            return sum(term(j) for j in range(start, start + int(first[1])))
        one = re.fullmatch(r"What is \\\(a_\{(\d+)\}\\\)\?", question)
        if one:
            sums = _sums(_displayed(q))
            k = int(one[1])
            # The term that, added to the sum before it, gives the sum up to it.
            return sums(k) - sums(k - 1)
        rest = re.fullmatch(r"What is \\\(\\sum_\{n=(\d+)\}\^\{\\infty\} a_\{n\}\\\)\?", question)
        if rest:
            sums = _sums(_displayed(q))
            whole = _limit_of(lambda n: mpmath.mpf(sums(n).numerator) / sums(n).denominator)
            left = sums(int(rest[1]) - 1)
            return _rational(whole) - left
        if question != "What is the sum of this series?":
            raise ValueError("a question this does not know")
        start, body = read_series(_displayed(q))
        return _rational(_sum_of(real_term(body), start))


def _class_of(body: str, first: int) -> str:
    """The kind of a printed series, from its terms far out."""
    term = real_term(body)
    with mpmath.workdps(60):
        far = [term(n) for n in (10**6, 10**6 + 1, 10**12, 10**12 + 1)]
        if abs(far[2]) < mpmath.mpf("1e-4") and abs(far[2]) < abs(far[0]):
            return "slow" if settle(term, first) == "diverges" else "converges"
        level = all(abs(value - far[2]) < mpmath.mpf("1e-4") for value in far)
        return "level" if level else "wild"


def _solve_choice(q: Printed) -> list[str]:
    q = asked(q)
    known(q, _CHOICE_ASKS)
    question = plain_text([q.stem[-1]])
    with mpmath.workdps(60):
        kinds = {
            NTH_Q: ("level", "wild"),
            SILENT_Q: ("converges", "slow"),
            **{line: (kind,) for kind, line in CLASSES.items()},
        }
        if question in kinds:
            found = []
            for identifier, content in q.options:
                first, body = read_named(content)
                if _class_of(body, first) in kinds[question]:
                    found.append(identifier)
            return found
        if question in TERM_Q.values():
            ahead = int(question == TERM_Q[1])
            sums = _sums(_displayed(q))
            found = []
            for identifier, (block,) in q.options:
                option = mathread.read_expr(block["tex"])
                if all(
                    option.exact(n=n) == sums(n + ahead) - sums(n + ahead - 1)
                    for n in range(10, 16)
                ):
                    found.append(identifier)
            return found
        has = re.fullmatch(r"Which of these series has the sum \\\((.*)\\\)\?", question)
        if has:
            total = mathread.read_expr(has[1]).exact()
            found = []
            for identifier, content in q.options:
                first, body = read_named(content)
                if _rational(_sum_of(real_term(body), first)) == total:
                    found.append(identifier)
            return found
        if question != SUMS_Q:
            raise ValueError("a question this does not know")
        first, body = read_series(_displayed(q))
        term = exact_term(body)
        direct = {n: sum(term(j) for j in range(first, n + 1)) for n in range(8, 14)}
        found = []
        for identifier, (block,) in q.options:
            option = mathread.read_expr(block["tex"])
            if all(option.exact(n=n) == value for n, value in direct.items()):
                found.append(identifier)
        return found


TYPED = {
    "easy": (_limit, _early_sum),
    "medium": (_term_of_sums, _telescope),
    "hard": (_later, _gap),
}
CHOICE = {
    "easy": (_diverging, _silent),
    "medium": (_classes, _term_expression),
    "hard": (_which_sum, _sums_of),
}

TEMPLATES = templates(
    TYPED,
    CHOICE,
    _solve_typed,
    _solve_choice,
    {"easy": 45, "medium": 70, "hard": 110},
)


# -- machine checks of the hand-written questions ----------------------------


def _s01(q) -> str:
    """The one option whose terms go to 0 while the series diverges."""
    right = []
    for identifier, content in q.options.items():
        first, body = read_named(content)
        if _class_of(body, first) == "slow":
            right.append(identifier)
    (only,) = right
    return only


def _s02(q) -> str:
    """The statement that the limit of the printed partial sums bears out."""
    text = plain_text(q.stem[:1])
    top, bottom = re.search(r"S_\{n\} = \\dfrac\{(\d+n)\}\{(n\+\d+)\}", text).groups()
    sums = mathread.read_expr(rf"\frac{{{top}}}{{{bottom}}}")
    with mpmath.workdps(60):
        total = _rational(_limit_of(lambda n: sums(n=n)))
        terms_to = _rational(_limit_of(lambda n: sums(n=n) - sums(n=n - 1)))
    if terms_to != 0:
        raise ValueError("the terms do not go to 0")
    right = []
    for identifier, content in q.options.items():
        said = re.fullmatch(
            r"The series (converges, and its sum is|diverges, since its terms go to) (.*?)\.",
            plain_text(content),
        )
        value = said[2].removeprefix(r"\(").removesuffix(r"\)")
        if said[1].startswith("converges") and mathread.read_expr(value).exact() == total:
            right.append(identifier)
    (only,) = right
    return only


def _s03(q) -> Fraction:
    """The differences added far out, with each term taken from the partial sums."""
    text = plain_text(q.stem[:1])
    top, bottom = re.search(r"S_\{n\} = \\dfrac\{(n)\}\{(n\+\d+)\}", text).groups()
    sums = mathread.read_expr(rf"\frac{{{top}}}{{{bottom}}}")
    if _displayed(q) != r"\sum_{n=1}^{\infty} \left(a_{n} - a_{n+1}\right)":
        raise ValueError("another series")

    def term(n: int):
        return sums(n=n) - (sums(n=n - 1) if n > 1 else 0)

    with mpmath.workdps(60):
        return _rational(_sum_of(lambda n: term(n) - term(n + 1)))


def _s04(q) -> Fraction:
    """The fraction far out with terms that do have a sum."""
    found = re.search(r"\\dfrac\{a_\{n\}\+(\d+)\}\{a_\{n\}\+(\d+)\}", plain_text(q.stem[:1]))
    top, bottom = int(found[1]), int(found[2])
    with mpmath.workdps(60):
        value = _limit_of(lambda n: (mpmath.mpf(1) / n**2 + top) / (mpmath.mpf(1) / n**2 + bottom))
        return _rational(value)


CHECKS = {
    "s01": when_asked(
        r'A student says: "If the terms of a series go to 0, the series converges\." Which of '
        r"these series shows that the student is wrong\?",
        _s01,
    ),
    "s02": when_asked(
        r"The sum of the first \\\(n\\\) terms of \\\(.*?\\\) is \\\(S_\{n\} = .*?\\\)\. Which "
        r"statement is true\?",
        _s02,
    ),
    "s03": when_asked(
        r"The sum of the first \\\(n\\\) terms of \\\(.*?\\\) is \\\(S_\{n\} = .*?\\\)\. What "
        r"is the sum of the series below\?",
        _s03,
    ),
    "s04": when_asked(
        r"The series \\\(\\sum_\{n=1\}\^\{\\infty\} a_\{n\}\\\) converges\. What is the limit "
        r"of \\\(.*?\\\) as \\\(n\\\) grows without bound\?",
        _s04,
    ),
}
