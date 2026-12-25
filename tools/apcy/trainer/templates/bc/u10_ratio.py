r"""Unit 10 ratio test: the limit of |a_{n+1}/a_n|, and what it settles.

``t1`` is typed: the limit for powers against exponentials and for alternating terms (easy), for
two factorials and for an exponent 2n (medium), and for three factorials, or the last integer k at
which the test still shows convergence (hard). ``t2`` is a choice: the simplified quotient with
one factorial, or the limit and the verdict together (easy); the same with factorials of 2n
(medium); a rule for a_{n+1} whose first quotients mislead, or which of four series the test
settles (hard). ``draw`` knows each limit from the factorials and bases it put in. The solvers
read the printed term, take exact quotients of consecutive terms, find the rational function of n
behind them, and hold the verdict against exact partial sums (``_u10``). No question needs a power
series or (1 + 1/n)^n, which belong elsewhere or outside the course.
"""

from __future__ import annotations

import itertools
import re
from collections.abc import Callable
from fractions import Fraction
from math import ceil, floor, gcd
from random import Random

from apcy.trainer import distract, mathread, mathwrite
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
from apcy.trainer.templates.bc._shared import bracket, drawn, frac, tidy, typed, work
from apcy.trainer.templates.bc._u10 import (
    body_of,
    confirm_by_sums,
    converges_at,
    quotient_of,
    ratio_limit,
    series,
    when_asked,
)

SKILL = "bc-u10-ratio"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

COUNT_SLIP = "factorial-count"
UPSIDE = "upside-down"
OTHER = "not-the-limit"
ONE = "one-decides"

LIMIT_Q = (
    r"With \(a_{n}\) the \(n\)th term of this series, what is "
    r"\(\lim_{n \to \infty} \left|\frac{a_{n+1}}{a_{n}}\right|\)?"
)
LARGEST_Q = r"What is the largest integer \(k\) for which the ratio test shows convergence?"
SMALLEST_Q = r"What is the smallest integer \(k\) for which the ratio test shows convergence?"
K_INTRO = r"In the series below, \(k\) is a positive integer."
SIMPLE_Q = r"Which of these equals \(\left|\frac{a_{n+1}}{a_{n}}\right|\)?"
TERM_INTRO = r"For every \(n \geq 1\),"
SHOWS_Q = "Which statement does the ratio test support?"
ASK = {
    "converges": r"For which of these series \(\sum a_{n}\) does the ratio test show convergence?",
    "diverges": r"For which of these series \(\sum a_{n}\) does the ratio test show divergence?",
    "nothing": r"For which of these series \(\sum a_{n}\) does the ratio test decide nothing?",
}

# No longer and no shorter than the statements beside it, so its length does not mark it.
UNDECIDED = "The limit of the ratio is 1, so the test cannot decide."
UPSIDE_FB = r"This is \(a_{n}\) over \(a_{n+1}\). The later term goes on top."
TERMS_FB = (
    "This is where the terms themselves go. The test takes the quotient of one term over the one "
    "before."
)
NOT_ZERO_FB = "The quotient of one term over the one before tends to a number that is not 0."
BOUNDED_FB = (
    "The quotient of one term over the one before tends to a number. It does not grow without "
    "bound."
)


def _n_power(p: int) -> str:
    return mathwrite.power("n", p) if p else ""


def _exp(base: int, exponent: str = "n") -> str:
    return "" if base == 1 else f"{base}^{{{exponent}}}"


def _product(*parts: str) -> str:
    return r" \cdot ".join(part for part in parts if part)


def _reduced(value: Fraction | None) -> str:
    return r"\infty" if value is None else mathwrite.number(value)


def _typed_limit(body: str, key: Fraction, mistakes: list, words: str, *steps: str) -> Draft:
    return typed(
        [math(series(tidy(body)), display=True), LIMIT_Q],
        key,
        mistakes,
        work(words, *steps),
    )


def _to_limit(shown: str, limit: Fraction) -> str:
    return rf"\left|\frac{{a_{{n+1}}}}{{a_{{n}}}}\right| = {shown} \to {_reduced(limit)}"


# -- t1 easy ----------------------------------------------------------------


def _power_exponential(rng: Random) -> Draft:
    p, b, d = rng.randint(1, 4), rng.randint(1, 9), rng.randint(2, 9)
    if b == d or gcd(b, d) > 1:
        raise Reject("alike")
    key = Fraction(b, d)
    body = frac(_product(_n_power(p), _exp(b)), _exp(d))
    mistakes = [(Fraction(d, b), UPSIDE_FB, UPSIDE)]
    if b > 1:
        mistakes += [
            (
                Fraction(b),
                rf"The bottom also changes: \({d}^{{n}}\) over \({d}^{{n+1}}\) leaves "
                rf"\(\frac{{1}}{{{d}}}\).",
            ),
            (Fraction(1, d), rf"\({b}^{{n+1}}\) over \({b}^{{n}}\) leaves {b}, not 1."),
        ]
    mistakes += [
        (
            1,
            "The powers of n alone give 1. The exponentials do not cancel and give the limit.",
            OTHER,
        ),
        (0, TERMS_FB if b < d else "The exponentials keep the quotient away from 0.", OTHER),
    ]
    grown = frac(bracket("n+1"), "n") if p else ""
    grown = mathwrite.power(rf"\left({frac('n+1', 'n')}\right)", p) if grown else ""
    return _typed_limit(
        body,
        key,
        mistakes,
        r"Divide the next term by this one. The power of \(n\) goes to 1.",
        _to_limit(rf"{grown} \cdot {frac(str(b), str(d))}", key),
    )


def _alternating(rng: Random) -> Draft:
    d = rng.randint(2, 9)
    sign_fb = "The absolute value removes the alternating sign, so the limit is not negative."
    if rng.random() < 0.5:
        p, q = rng.randint(2, 7), rng.randint(1, 9)
        key = Fraction(1, d)
        line = mathwrite.linear(p, q, "n")
        body = frac(rf"(-1)^{{n}} \left({line}\right)", _exp(d))
        mistakes = [
            (-key, sign_fb),
            (Fraction(d), UPSIDE_FB, UPSIDE),
            (
                1,
                rf"The linear factor alone gives 1. The \({d}^{{n}}\) below gives "
                rf"\(\frac{{1}}{{{d}}}\).",
                OTHER,
            ),
            (0, TERMS_FB, OTHER),
        ]
        later = mathwrite.linear(p, p + q, "n")
        shown = rf"{frac(later, line)} \cdot {frac('1', str(d))}"
    else:
        c, q = rng.randint(2, 9), rng.randint(1, 6)
        if c == d or gcd(c, d) > 1:
            raise Reject("alike")
        key = Fraction(c, d)
        body = frac(rf"(-{c})^{{n}}", _product(bracket(f"n + {q}"), _exp(d)))
        mistakes = [
            (-key, sign_fb),
            (1 / key, UPSIDE_FB, UPSIDE),
            (Fraction(c), rf"The \({d}^{{n}}\) below also changes and leaves 1 over {d}."),
            (1, "The factors with n added give 1. The two exponentials give the limit.", OTHER),
        ]
        if c < d:
            mistakes.append((0, TERMS_FB, OTHER))
        shown = rf"{frac(f'n + {q}', f'n + {q + 1}')} \cdot {frac(str(c), str(d))}"
    return _typed_limit(
        body,
        key,
        mistakes,
        "Take absolute values, then divide the next term by this one.",
        _to_limit(shown, key),
    )


# -- t1 medium --------------------------------------------------------------


def _two_factorials(rng: Random) -> Draft:
    c, p = rng.randint(2, 12), rng.choice((0, 0, 1, 2))
    if c == 4:
        raise Reject("the limit and its slips meet at 1")
    short = (
        "The factorial of 2n + 2 over the factorial of 2n is (2n + 2)(2n + 1), not (n + 2)(n + 1)."
    )
    half = r"\((2n+2)(2n+1)\) grows like \(4n^{2}\), not \(2n^{2}\)."
    power = mathwrite.power(rf"\left({frac('n+1', 'n')}\right)", p) if p else ""
    if rng.random() < 0.5:
        key = Fraction(c, 4)
        body = frac(_product(_n_power(p), r"\left(n!\right)^{2}", _exp(c)), "(2n)!")
        mistakes = [
            (Fraction(4, c), UPSIDE_FB, UPSIDE),
            (Fraction(c), short, COUNT_SLIP),
            (Fraction(c, 2), half, COUNT_SLIP),
            (
                0,
                r"\((n+1)!\) over \(n!\) is squared here: two factors on top match the two below, "
                "so the quotient does not go to 0.",
                COUNT_SLIP,
            ),
        ]
        shown = frac(rf"{c}(n+1)^{{2}}", "(2n+2)(2n+1)")
    else:
        key = Fraction(4, c)
        body = frac(_product(_n_power(p), "(2n)!"), _product(r"\left(n!\right)^{2}", _exp(c)))
        mistakes = [
            (Fraction(c, 4), UPSIDE_FB, UPSIDE),
            (Fraction(1, c), short, COUNT_SLIP),
            (Fraction(2, c), half, COUNT_SLIP),
            (
                Fraction(4),
                rf"The \({c}^{{n}}\) below also changes and leaves 1 over {c}.",
            ),
        ]
        shown = frac("(2n+2)(2n+1)", rf"{c}(n+1)^{{2}}")
    return _typed_limit(
        body,
        key,
        mistakes,
        "Write the next factorials as this one times their new factors, then cancel.",
        _to_limit(rf"{power} \cdot {shown}" if power else shown, key),
    )


def _even_exponent(rng: Random) -> Draft:
    c, d, p = rng.randint(2, 6), rng.randint(2, 40), rng.choice((1, 1, 2, 3))
    if d in (c, c * c) or d % c == 0 and d < c * c and rng.random() < 0.5:
        raise Reject("alike")
    key = Fraction(c * c, d)
    above = rng.random() < 0.5
    if above:
        body = frac(_product(_n_power(p), _exp(c, "2n")), _exp(d))
    else:
        body = frac(_exp(c, "2n"), _product(_n_power(p), _exp(d)))
    step = rf"\({c}^{{2n+2}}\) is \({c}^{{2n}}\) times \({c}^{{2}}\)"
    mistakes = [
        (Fraction(c, d), f"One factor of {c} is missing: {step}.", COUNT_SLIP),
        (
            Fraction(2 * c, d),
            f"The exponent grows by 2, which multiplies by {c} twice, not by 2 and by {c}.",
            COUNT_SLIP,
        ),
        (1 / key, UPSIDE_FB, UPSIDE),
        (Fraction(c * c), rf"The \({d}^{{n}}\) below also changes and leaves 1 over {d}."),
        (1, "The powers of n alone give 1. The exponentials give the limit.", OTHER),
    ]
    return _typed_limit(
        body,
        key,
        mistakes,
        r"From \(n\) to \(n + 1\) the exponent \(2n\) grows by 2. The power of \(n\) goes to 1.",
        _to_limit(frac(rf"{c}^{{2}}", str(d)), key),
    )


# -- t1 hard ----------------------------------------------------------------

# name: what stands above and below, the limit of the factorials' quotient, and what the same
# limit comes to with one slip in counting the new factors
FACTORIALS = {
    "square": (r"\left(n!\right)^{2}", "(2n)!", Fraction(1, 4), Fraction(1, 2)),
    "central": ("(2n)!", r"\left(n!\right)^{2}", Fraction(4), Fraction(2)),
    "cube": ("(3n)!", r"\left(n!\right)^{3}", Fraction(27), Fraction(3)),
    "cube-under": (r"\left(n!\right)^{3}", "(3n)!", Fraction(1, 27), Fraction(1, 3)),
    "mixed-under": ("n! (2n)!", "(3n)!", Fraction(4, 27), Fraction(4, 3)),
    "mixed": ("(3n)!", "n! (2n)!", Fraction(27, 4), Fraction(3, 4)),
}
THREES = ("cube", "cube-under", "mixed-under", "mixed")
MISCOUNT = (
    "Each new factor of the factorial of 3n + 3 is about 3n, so the three give 27n^3, not 3n^3."
)


def _boundary(rng: Random) -> Draft:
    name = rng.choice(tuple(FACTORIALS))
    above, below, t, slipped = FACTORIALS[name]
    b, p = rng.randint(1, 8), rng.choice((0, 0, 1, 2))
    up = rng.random() < 0.5  # k^n above, so a larger k gives a larger limit
    top = _product(_n_power(p), above, "k^{n}" if up else _exp(b))
    bottom = _product(below, _exp(b) if up else "k^{n}")
    bound = b / t if up else t * b
    other = b / slipped if up else slipped * b
    key = ceil(bound) - 1 if up else floor(bound) + 1
    if not 2 <= key <= 999:
        raise Reject("no room for a slip")
    whole = bound.denominator == 1
    edge = r"At this \(k\) the limit is exactly 1, where the ratio test says nothing."
    past = "At this k the limit is above 1, so the test shows divergence."
    miscounted = (
        MISCOUNT if name in THREES else r"\((2n+2)(2n+1)\) grows like \(4n^{2}\), not \(2n^{2}\)."
    )
    lost = "The limit of the factorials' quotient was left out. It is not 1."
    mistakes = []
    if whole:
        mistakes.append((int(bound), edge, ONE))
        mistakes.append((int(bound) + (1 if up else -1), past))
    else:
        mistakes.append((floor(bound) + (1 if up else 0), past))
    slip_key = ceil(other) - 1 if up else floor(other) + 1
    mistakes.append((slip_key, miscounted, COUNT_SLIP))
    mistakes.append((b - 1 if up else b + 1, lost, OTHER))
    mistakes = [row for row in mistakes if row[0] > 0]
    limit = (
        mathwrite.term(t / b, "k")
        if up
        else frac(str((t * b).numerator), mathwrite.term((t * b).denominator, "k"))
    )
    sense = "<" if up else ">"
    return typed(
        [
            K_INTRO,
            math(series(tidy(frac(top, bottom))), display=True),
            LARGEST_Q if up else SMALLEST_Q,
        ],
        key,
        mistakes,
        work(
            r"The test shows convergence where the limit is less than 1. At 1 it says nothing, "
            r"so the inequality is strict.",
            rf"\lim_{{n \to \infty}} \left|\frac{{a_{{n+1}}}}{{a_{{n}}}}\right| = {limit} < 1",
            rf"k {sense} {mathwrite.number(bound)}",
        ),
    )


def _three_factorials(rng: Random) -> Draft:
    name = rng.choice(THREES)
    above, below, t, slipped = FACTORIALS[name]
    c, p = rng.randint(2, 24), rng.choice((0, 0, 1))
    up = rng.random() < 0.5
    top = _product(_n_power(p), above, _exp(c) if up else "")
    bottom = _product(below, "" if up else _exp(c))
    key = t * c if up else t / c
    if key == 1:
        raise Reject("the boundary")
    mistakes = [
        (1 / key, UPSIDE_FB, UPSIDE),
        (slipped * c if up else slipped / c, MISCOUNT, COUNT_SLIP),
        (
            t,
            rf"The \({c}^{{n}}\) was left out. It changes by a factor of {c} from one term to "
            "the next.",
        ),
    ]
    if name in ("cube", "mixed"):
        mistakes.append(
            (
                0,
                "Only one new factor was taken for the factorial of 3n + 3. There are three.",
                COUNT_SLIP,
            )
        )
    threes = "(3n+3)(3n+2)(3n+1)"
    parts = {
        "cube": (threes, r"(n+1)^{3}"),
        "cube-under": (r"(n+1)^{3}", threes),
        "mixed-under": (r"(n+1)(2n+2)(2n+1)", threes),
        "mixed": (threes, r"(n+1)(2n+2)(2n+1)"),
    }[name]
    over, under = parts
    shown = frac(rf"{c} {over}" if up else over, under if up else rf"{c} {under}")
    return _typed_limit(
        frac(top, bottom),
        key,
        mistakes,
        r"The factorial of \(3n + 3\) is that of \(3n\) times three new factors.",
        _to_limit(shown, key),
    )


# -- t2: the simplified quotient ---------------------------------------------


def _factor(m: int, step: int = 1) -> str:
    """step n + m."""
    return mathwrite.linear(step, m, "n")


def _quotient_options(
    rng: Random, term: str, key: tuple[str, str], mistakes: list, why: str, shown: str
) -> Draft:
    """A choice among quotients; the key and mistakes are (top, bottom)."""
    answer = distract.choices(
        tidy(frac(*key)),
        [(tidy(frac(*value)), *rest) for value, *rest in mistakes],
        why=why,
        show=math,
        rng=rng,
    )
    return Draft(
        stem=[
            paragraph(TERM_INTRO),
            math(f"a_{{n}} = {tidy(term)}", display=True),
            paragraph(SIMPLE_Q),
        ],
        answer=answer,
        explanation=work(why, rf"\left|\frac{{a_{{n+1}}}}{{a_{{n}}}}\right| = {shown}"),
        identity=term,
    )


def _one_factorial(rng: Random) -> Draft:
    k, b = rng.randint(0, 4), rng.randint(2, 9)
    shift = rng.choice((k, k + 2))  # a slip on either side, so no size marks the key
    under = rng.random() < 0.5  # the factorial is below
    fact = f"{bracket(_factor(k))}!" if k else "n!"
    term = frac(_exp(b), fact) if under else frac(fact, _exp(b))

    def pair(m: int, flipped: bool) -> tuple[str, str]:
        parts = (str(b), _factor(m))
        if under == flipped:
            parts = parts[::-1]
        return parts

    step = (
        rf"The factorials of \(n + {k + 1}\) and of \({_factor(k)}\) differ by the one factor "
        rf"\({_factor(k + 1)}\)."
    )
    return _quotient_options(
        rng,
        term,
        pair(k + 1, False),
        [
            (pair(shift, False), step, COUNT_SLIP),
            (pair(k + 1, True), UPSIDE_FB, UPSIDE),
            (pair(shift, True), f"{UPSIDE_FB} {step}", UPSIDE),
        ],
        step + " The powers leave one factor of the base.",
        frac(*pair(k + 1, False)),
    )


def _double_factorial(rng: Random) -> Draft:
    k, b = rng.randint(0, 3), rng.randint(2, 9)
    under = rng.random() < 0.5
    inner = _factor(k, 2)
    fact = f"{bracket(inner)}!" if k else "(2n)!"
    term = frac(_exp(b), fact) if under else frac(fact, _exp(b))

    def times(*shifts: int) -> str:
        if len(shifts) == 1:
            return _factor(shifts[0], 2)
        return "".join("2n" if not m else bracket(_factor(m, 2)) for m in sorted(shifts))

    def pair(shifts: tuple[int, ...], flipped: bool) -> tuple[str, str]:
        if len(shifts) == 1 and gcd(b, gcd(2, shifts[0])) > 1:
            raise Reject("an unreduced single factor")
        parts = (str(b), times(*shifts))
        if under == flipped:
            parts = parts[::-1]
        return parts

    right = (k + 2, k + 1)
    # As often a slip with larger shifts than the key's as one with smaller, or a single factor.
    wrong = rng.choice(((k + 3, k + 2), rng.choice(((k + 1, k), (k + 1,), (k + 2,)))))
    step = (
        rf"From the factorial of \({inner}\) to that of \({_factor(k + 2, 2)}\) there are two new "
        rf"factors, \({_factor(k + 2, 2)}\) and \({_factor(k + 1, 2)}\)."
    )
    return _quotient_options(
        rng,
        term,
        pair(right, False),
        [
            (pair(wrong, False), step, COUNT_SLIP),
            (pair(right, True), UPSIDE_FB, UPSIDE),
            (pair(wrong, True), f"{UPSIDE_FB} {step}", UPSIDE),
        ],
        rf"Replacing \(n\) with \(n + 1\) turns \({inner}\) into \({_factor(k + 2, 2)}\). " + step,
        frac(*pair(right, False)),
    )


# -- t2: the limit and the verdict ----------------------------------------


def _says(value: Fraction | None) -> str:
    if value is None:
        return "The ratio grows without bound, so the series diverges."
    if value == 1:
        return UNDECIDED
    verdict = "converges" if value < 1 else "diverges"
    return rf"The limit of the ratio is \({mathwrite.number(value)}\), so the series {verdict}."


def _size(value: Fraction | None) -> float:
    return float("inf") if value is None else float(value)


def _picked(rng: Random, key: Fraction | None, pool: list[tuple], outer: float) -> list[tuple]:
    """Three of the wrong limits: with the key they include 1, a smaller and a larger value. The
    key's place in order of size is drawn first. A key of 1 is always in the middle, so other keys
    take the outer place (smallest if below 1, largest if above) with the chance ``outer``."""
    seen, rows = [key], []
    for row in pool:
        if row[0] not in seen:
            seen.append(row[0])
            rows.append(row)
    fitting = []
    for triple in itertools.combinations(rows, 3):
        sizes = [_size(value) for value, *_ in triple] + [_size(key)]
        if 1 in sizes and min(sizes) < 1 < max(sizes):
            fitting.append(triple)
    if not fitting:
        raise Reject("no honest four")
    if key == 1:
        place = rng.choice((1, 2))
    else:
        below = key is not None and key < 1
        if rng.random() < outer:
            place = 0 if below else 3
        else:
            place = rng.choice((1, 2))
    rng.shuffle(fitting)
    return list(min(fitting, key=lambda t: abs(sum(_size(v) < _size(key) for v, *_ in t) - place)))


def _verdict_draft(
    rng: Random,
    stem: list,
    key: Fraction | None,
    pool: list,
    explanation: list,
    identity: str,
    outer: float = 0.5,
) -> Draft:
    why = "The quotient has this limit, and less than 1 means convergence, more means divergence."
    if key == 1:
        why = "At a limit of 1 the ratio test says nothing: series of both kinds give 1."
    options = [Option(_says(key), why, True)]
    options += [
        Option(_says(value), feedback, False, trap)
        for value, feedback, trap in _picked(rng, key, pool, outer)
    ]
    return Draft(
        stem=[*stem, paragraph(SHOWS_Q)],
        answer=Choices(tuple(options)),
        explanation=explanation,
        identity=identity,
    )


def _shown_verdict(body: str, key: Fraction | None, words: str) -> list:
    to = r"\to \infty" if key is None else rf"\to {mathwrite.number(key)}"
    return work(words, rf"\left|\frac{{a_{{n+1}}}}{{a_{{n}}}}\right| = {body} {to}")


def _exponential_verdict(rng: Random) -> Draft:
    # Whatever the key, the options are a limit, the same limit turned over, 1, and 0 or no limit
    # at all, so the set of four says nothing about which is right. An option that is one part of
    # another (5 beside 5/7) would point at the fraction it is part of.
    p = rng.randint(1, 4)
    fourth = rng.choice((Fraction(0), None))  # drawn apart from the key, so it says nothing of it
    if rng.random() < 0.36:  # both parts are powers of n, so the limit is 1: a third of the keys
        q = rng.choice([n for n in range(1, 7) if n != p])
        c = rng.randint(1, 9)
        body = frac(_n_power(p), f"{mathwrite.power('n', q)} + {c}")
        key = Fraction(1)
        ratio = Fraction(p, q)
        # Most quotients of two small exponents are a whole number or one over it, and few
        # quotients of two bases are. Most of the first are dropped, or such a pair would say 1.
        if 1 in (ratio.numerator, ratio.denominator) and rng.random() < 0.7:
            raise Reject("a whole quotient of exponents")
        exponents = "The exponents do not form the limit. Each power of n gives a quotient of 1."
        pool = [
            (ratio, exponents, OTHER),
            (1 / ratio, exponents, OTHER),
            (fourth, BOUNDED_FB if fourth is None else TERMS_FB if p < q else NOT_ZERO_FB, OTHER),
        ]
        words = "Both parts grow like powers of n, so each part's quotient goes to 1."
        later = f"{mathwrite.power(bracket('n+1'), q)} + {c}"
        grown = mathwrite.power(bracket(frac("n+1", "n")), p)
        shown = rf"{grown} \cdot {frac(f'{mathwrite.power("n", q)} + {c}', later)}"
    else:
        # Either base may be 1, so a whole number is the key as often as one over a whole number.
        b, d = rng.randint(1, 9), rng.randint(1, 9)
        if b == d or gcd(b, d) > 1:
            raise Reject("alike")
        key = Fraction(b, d)
        top = _product(_n_power(p), _exp(b))
        body = frac(top, _exp(d)) if d > 1 else top
        pool = [
            (1 / key, UPSIDE_FB, UPSIDE),
            (
                Fraction(1),
                "That is the limit of the powers of n alone. The exponentials remain.",
                OTHER,
            ),
            (fourth, BOUNDED_FB if fourth is None else TERMS_FB if b < d else NOT_ZERO_FB, OTHER),
        ]
        words = "The power of n gives a quotient that goes to 1, and the exponentials remain."
        lead = frac(str(b), str(d)) if d > 1 else str(b)
        shown = lead + rf" \cdot {mathwrite.power(bracket(frac('n+1', 'n')), p)}"
    return _verdict_draft(
        rng,
        [math(series(tidy(body)), display=True)],
        key,
        pool,
        _shown_verdict(shown, key, words),
        body,
    )


def _factorial_verdict(rng: Random) -> Draft:
    verdict = rng.choice(("converges", "diverges", "nothing"))
    family = {
        "converges": ("square", "central", "power"),
        "diverges": ("square", "central", "under"),
        "nothing": ("shifted",),
    }[verdict]
    name = rng.choice(family)
    b = rng.randint(2, 12)
    short = "The new factors of the larger factorial were miscounted."
    balance = (
        "A limit of 1 needs the new factors of the factorials and the new power to balance. Here "
        "they do not."
    )
    if name in ("square", "central"):
        if (name == "square") == (verdict == "converges"):
            b = rng.randint(2, 3)
        else:
            b = rng.randint(5, 12)
    if name == "square":
        key = Fraction(b, 4)
        body = frac(_product(r"\left(n!\right)^{2}", _exp(b)), "(2n)!")
        pool = [
            (Fraction(4, b), UPSIDE_FB, UPSIDE),
            (Fraction(b), short, COUNT_SLIP),
            (Fraction(b, 2), short, COUNT_SLIP),
            (Fraction(0), TERMS_FB, OTHER) if b < 4 else (Fraction(0), short, COUNT_SLIP),
            (Fraction(1), balance, OTHER),
        ]
        shown = frac(rf"{b}(n+1)^{{2}}", "(2n+2)(2n+1)")
    elif name == "central":
        key = Fraction(4, b)
        body = frac("(2n)!", _product(r"\left(n!\right)^{2}", _exp(b)))
        pool = [
            (Fraction(b, 4), UPSIDE_FB, UPSIDE),
            (Fraction(1, b), short, COUNT_SLIP),
            (Fraction(2, b), short, COUNT_SLIP),
            (Fraction(0), TERMS_FB, OTHER) if b > 4 else (Fraction(0), short, COUNT_SLIP),
            (Fraction(1), balance, OTHER),
        ]
        shown = frac("(2n+2)(2n+1)", rf"{b}(n+1)^{{2}}")
    elif name in ("power", "under"):
        b = rng.randint(2, 40)
        fact = r"\((n+1)!\) over \(n!\) leaves \(n + 1\), which grows."
        if name == "power":
            key = Fraction(0)
            body = frac(_exp(b), "n!")
            pool = [
                (Fraction(b), f"Only the powers were compared. {fact}", COUNT_SLIP),
                (Fraction(1, b), f"Only the powers were compared, upside down. {fact}", UPSIDE),
                (Fraction(1), f"The factorials do not cancel to 1. {fact}", COUNT_SLIP),
                (None, UPSIDE_FB, UPSIDE),
            ]
            shown = frac(str(b), "n+1")
        else:
            key = None
            body = frac("n!", _exp(b))
            pool = [
                (Fraction(1, b), f"Only the powers were compared. {fact}", COUNT_SLIP),
                (Fraction(b), f"Only the powers were compared, upside down. {fact}", UPSIDE),
                (Fraction(1), f"The factorials do not cancel to 1. {fact}", COUNT_SLIP),
                (Fraction(0), UPSIDE_FB, UPSIDE),
            ]
            shown = frac("n+1", str(b))
    else:
        low, high = rng.randint(0, 2), rng.randint(3, 6)
        key = Fraction(1)
        first = f"{bracket(_factor(low))}!" if low else "n!"
        body = frac(first, f"{bracket(_factor(high))}!")
        early = Fraction(2 + low, 2 + high)
        pool = [
            (Fraction(0), TERMS_FB, OTHER),
            (early, r"This is \(a_{2}\) over \(a_{1}\). The limit is taken far along.", OTHER),
            (1 / early, r"This is \(a_{1}\) over \(a_{2}\). The limit is taken far along.", UPSIDE),
            (None, "The factorials differ by a fixed number of factors on each side.", COUNT_SLIP),
        ]
        shown = frac(_factor(low + 1), _factor(high + 1))
    return _verdict_draft(
        rng,
        [math(series(tidy(body)), display=True)],
        key,
        pool,
        _shown_verdict(shown, key, "Cancel the factorials in the quotient, then take the limit."),
        body,
    )


# -- t2 hard ----------------------------------------------------------------


def _recursive(rng: Random) -> Draft:
    p, r = rng.randint(2, 9), rng.randint(2, 9)
    if rng.random() < 0.33:  # the two leading coefficients alike: the limit is 1
        r = p
    q = rng.choice([n for n in range(1 - p, 10) if n])
    s = rng.choice([n for n in range(1 - r, 10) if n])
    a1 = rng.randint(1, 9)
    key, early = Fraction(p, r), Fraction(p + q, r + s)
    misleads = early != 1 if key == 1 else (key - 1) * (early - 1) < 0
    if not misleads or gcd(p, q) > 1 or gcd(r, s) > 1:
        raise Reject("the first quotient does not mislead")
    # A key that is shorter to print than the first quotient is kept only half the time.
    if len(mathwrite.number(key)) < len(mathwrite.number(early)) and rng.random() < 0.5:
        raise Reject("short")
    top, bottom = mathwrite.linear(p, q, "n"), mathwrite.linear(r, s, "n")
    rule = tidy(rf"a_{{n+1}} = {frac(top, bottom)} a_{{n}}")
    pool = [
        (early, r"This is \(a_{2}\) over \(a_{1}\). The test takes the limit, far along.", OTHER),
        (1 / key, UPSIDE_FB, UPSIDE),
        (
            Fraction(1),
            rf"\({p}n\) over \({r}n\) tends to \({mathwrite.number(key)}\), not to 1.",
            ONE,
        ),
        (1 / early, r"This is \(a_{1}\) over \(a_{2}\), a first quotient turned over.", UPSIDE),
    ]
    if q * s > 0:
        pool.append((Fraction(q, s), "The constants matter only for the first terms.", OTHER))
    start = paragraph(
        rf"A series \(\sum a_{{n}}\) with positive terms has \(a_{{1}} = {a1}\) and, for every "
        r"\(n \geq 1\),"
    )
    return _verdict_draft(
        rng,
        [start, math(rule, display=True)],
        key,
        pool,
        _shown_verdict(
            frac(top, bottom),
            key,
            "The first quotients do not decide. Take the limit of the rule's quotient.",
        ),
        rule,
    )


def _term(rng: Random, kind: str) -> tuple[str, Fraction | None]:
    """A term and the limit of its quotient, of the kind asked."""
    if kind == "converges":
        name = rng.choice(("power", "factorial", "square", "bases"))
        if name == "power":
            p, b = rng.randint(3, 12), rng.randint(2, 4)
            return frac(mathwrite.power("n", p), _exp(b)), Fraction(1, b)
        if name == "factorial":
            return frac(_exp(rng.randint(5, 90)), "n!"), Fraction(0)
        if name == "square":
            b = rng.randint(2, 3)
            return frac(_product(r"\left(n!\right)^{2}", _exp(b)), "(2n)!"), Fraction(b, 4)
        b, d = rng.choice(((3, 4), (4, 5), (5, 7), (7, 9), (2, 3), (5, 6)))
        return frac(_product("n", _exp(b)), _exp(d)), Fraction(b, d)
    if kind == "diverges":
        name = rng.choice(("factorial", "power", "central", "bases"))
        if name == "factorial":
            return frac("n!", _exp(rng.randint(10, 90))), None
        if name == "power":
            p, b = rng.randint(3, 12), rng.randint(2, 4)
            return frac(_exp(b), mathwrite.power("n", p)), Fraction(b)
        if name == "central":
            b = rng.randint(2, 3)
            return frac("(2n)!", _product(r"\left(n!\right)^{2}", _exp(b))), Fraction(4, b)
        b, d = rng.choice(((4, 3), (5, 4), (7, 5), (9, 7), (3, 2), (6, 5)))
        return frac(_exp(b), _product("n", _exp(d))), Fraction(b, d)
    name = rng.choice(("factorials", "powers", "twice"))
    if name == "factorials":
        m = rng.randint(2, 5)
        return frac("n!", f"{bracket(_factor(m))}!"), Fraction(1)
    if name == "powers":
        p, q, c = rng.randint(2, 8), rng.randint(2, 9), rng.randint(1, 9)
        return frac(mathwrite.power("n", p), f"{mathwrite.power('n', q)} + {c}"), Fraction(1)
    m = rng.randint(1, 3)
    return frac("(2n)!", f"{bracket(_factor(m, 2))}!"), Fraction(1)


WHY = {
    "converges": "Here the limit of the quotient is less than 1.",
    "diverges": "Here the limit of the quotient is more than 1.",
    "nothing": "Here the limit of the quotient is exactly 1.",
}


def _kind(limit: Fraction | None) -> str:
    if limit == 1:
        return "nothing"
    return "converges" if limit is not None and limit < 1 else "diverges"


def _which_series(rng: Random) -> Draft:
    asked = rng.choice(tuple(ASK))
    others = [kind for kind in ASK if kind != asked]
    kinds = [asked, *others, rng.choice(others)]
    rows = [(kind, *_term(rng, kind)) for kind in kinds]
    if len({body for _, body, _ in rows}) != 4:
        raise Reject("a term twice")
    options = []
    for place, (kind, body, limit) in enumerate(rows):
        said = (
            "grows without bound" if limit is None else rf"tends to \({mathwrite.number(limit)}\)"
        )
        if kind == asked:
            feedback, trap = f"Its quotient {said}. {WHY[asked]}", None
        elif kind == "nothing":
            feedback = "Its quotient tends to 1, where the test says nothing either way."
            trap = ONE
        else:
            verdict = "convergence" if kind == "converges" else "divergence"
            feedback = f"Its quotient {said}, so the test shows {verdict}."
            trap = OTHER
        options.append(Option(math(f"a_{{n}} = {tidy(body)}"), feedback, place == 0, trap))
    shown = ", ".join(_reduced(limit) for _, _, limit in rows[1:])
    only = {"converges": "less than 1", "diverges": "more than 1", "nothing": "exactly 1"}
    return Draft(
        stem=[paragraph(ASK[asked])],
        answer=Choices(tuple(options)),
        explanation=work(
            f"Only the quotient of this term has a limit of {only[asked]}.",
            rf"\left|\frac{{a_{{n+1}}}}{{a_{{n}}}}\right| \to {_reduced(rows[0][2])} \quad "
            rf"\text{{for}} \quad a_{{n}} = {rows[0][1]}",
        )
        + [paragraph(rf"The other three limits are \({shown}\).")],
        identity=asked + "".join(sorted(body for _, body, _ in rows)),
    )


# -- solvers ------------------------------------------------------------------


def _exact_term(tex: str) -> Callable:
    expr = mathread.read_expr(tex)
    if set(expr.variables) - {"n"}:
        raise ValueError(f"a term in more than n: {tex!r}")
    return lambda n: expr.exact(n=n) if expr.variables else expr.exact()


def _settled(term: Callable) -> Fraction | None:
    limit = ratio_limit(quotient_of(term))
    confirm_by_sums(term, limit)
    return limit


def _displayed(q: Printed) -> list[str]:
    return [block["tex"] for block in q.stem if block["type"] == "math-display"]


def _solve_typed(q: Printed) -> Fraction:
    question = plain_text([q.stem[-1]])
    (tex,) = _displayed(q)
    body = body_of(tex)
    if question == LIMIT_Q:
        limit = _settled(_exact_term(body))
        if limit is None:
            raise ValueError("no finite limit")
        return limit
    if question not in (LARGEST_Q, SMALLEST_Q) or plain_text([q.stem[0]]) != K_INTRO:
        raise ValueError("a question this does not know")
    expr = mathread.read_expr(body)
    if set(expr.variables) != {"k", "n"}:
        raise ValueError("the term should hold n and k")

    def shows(k: int) -> bool:
        limit = ratio_limit(quotient_of(lambda n: expr.exact(n=n, k=k)))
        return limit is not None and limit < 1

    largest = question == LARGEST_Q
    if shows(1) != largest:
        raise ValueError("the convergent values are not on the side the question says")
    low, high = 1, 2
    while shows(high) == largest:
        low, high = high, 2 * high
        if high > 4000:
            raise ValueError("no boundary found")
    while high - low > 1:
        middle = (low + high) // 2
        low, high = (middle, high) if shows(middle) == largest else (low, middle)
    found = low if largest else high
    _settled(lambda n: expr.exact(n=n, k=found))
    return Fraction(found)


def _says_of(text: str) -> tuple[Fraction | None, str]:
    """A printed statement as (the limit it claims, the verdict it draws)."""
    if text == "The ratio grows without bound, so the series diverges.":
        return None, "diverges"
    if text == UNDECIDED:
        return Fraction(1), "nothing"
    found = re.fullmatch(
        r"The limit of the ratio is \\\((.*)\\\), so the series (converges|diverges)\.", text
    )
    if found is None:
        raise ValueError(f"a statement this does not know: {text!r}")
    return mathread.read_expr(found[1]).exact(), found[2]


def _recursive_term(first: Fraction, rule: str) -> Callable:
    found = re.fullmatch(r"a_\{n\+1\} = (.*) a_\{n\}", rule)
    if found is None:
        raise ValueError("not a rule this knows")
    factor = mathread.read_expr(found[1])
    terms = [first]

    def term(n: int) -> Fraction:
        while len(terms) < n:
            terms.append(terms[-1] * factor.exact(n=len(terms)))
        return terms[n - 1]

    return term


def _solve_choice(q: Printed) -> list[str]:
    question = plain_text([q.stem[-1]])
    if question == SIMPLE_Q:
        (tex,) = _displayed(q)
        term = _exact_term(tex.removeprefix("a_{n} = "))
        quotient = quotient_of(term)
        found = []
        for identifier, content in q.options:
            (block,) = content
            option = mathread.read_expr(block["tex"])
            if all(option.exact(n=n) == quotient(n) for n in range(3, 12)):
                found.append(identifier)
        return found
    if question == SHOWS_Q:
        (tex,) = _displayed(q)
        if tex.startswith(r"\sum"):
            term = _exact_term(body_of(tex))
        else:
            start = re.fullmatch(
                r"A series \\\(\\sum a_\{n\}\\\) with positive terms has \\\(a_\{1\} = (\d+)\\\) "
                r"and, for every \\\(n \\geq 1\\\),",
                plain_text([q.stem[0]]),
            )
            term = _recursive_term(Fraction(int(start[1])), tex)
        limit = _settled(term)
        verdict = _kind(limit)
        found = []
        for identifier, content in q.options:
            claimed, drawn_verdict = _says_of(plain_text(content))
            if claimed == limit and drawn_verdict == verdict:
                found.append(identifier)
        return found
    asked = next((kind for kind, line in ASK.items() if line == question), None)
    if asked is None:
        raise ValueError("a question this does not know")
    found = []
    for identifier, content in q.options:
        (block,) = content
        term = _exact_term(block["tex"].removeprefix("a_{n} = "))
        if _kind(_settled(term)) == asked:
            found.append(identifier)
    return found


TYPED = {
    "easy": (_power_exponential, _alternating),
    "medium": (_two_factorials, _even_exponent),
    "hard": (_boundary, _three_factorials),
}
CHOICE = {
    "easy": (_one_factorial, _exponential_verdict),
    "medium": (_double_factorial, _factorial_verdict),
    "hard": (_recursive, _which_series),
}


def _draw_typed(rng: Random, level: str) -> Draft:
    draft = drawn(TYPED[level], rng, level)
    # A key with no exact decimal is marked to within 0.001, far too wide for a small one.
    if draft.answer.tolerance and abs(Fraction(draft.answer.accept)) < Fraction(1, 20):
        raise Reject("too small to mark")
    return draft


def _draw_choice(rng: Random, level: str) -> Draft:
    return drawn(CHOICE[level], rng, level)


TEMPLATES = [
    Template(
        key,
        1,
        ("easy", "medium", "hard"),
        draw,
        solve,
        est_seconds={"easy": 45, "medium": 70, "hard": 100},
        author=AUTHOR,
    )
    for key, draw, solve in (
        ("t1", _draw_typed, _solve_typed),
        ("t2", _draw_choice, _solve_choice),
    )
]


# -- machine checks of the hand-written questions ----------------------------


def _s02(q) -> int:
    """The least n whose next term is smaller, by the exact terms themselves."""
    (tex,) = _displayed(q)
    head, _, side = tex.partition(" = ")
    if head != "a_{n}":
        raise ValueError("a sequence this does not read")
    term = _exact_term(side)
    return next(n for n in range(1, 200) if term(n + 1) < term(n))


def _s04(q) -> str:
    """The pair whose ratios both approach 1 and of which exactly one converges."""
    right = []
    for identifier, content in q.options.items():
        bodies = [body_of(tex) for tex in formulas(content)]
        first, second = (_exact_term(body) for body in bodies)
        if ratio_limit(quotient_of(first)) != 1 or ratio_limit(quotient_of(second)) != 1:
            continue
        outcomes = {
            converges_at(lambda n, body=body: mathread.read_expr(body)(n=n)) for body in bodies
        }
        if len(outcomes) == 2:
            right.append(identifier)
    (only,) = right
    return only


CHECKS = {
    "s02": when_asked(
        r"The series with these terms converges by the ratio test\.\n"
        r"What is the least positive integer \\\(n\\\) for which \\\(a_\{n\+1\} < a_\{n\}\\\)\?",
        _s02,
    ),
    "s04": when_asked(
        r"Which pair of series shows that when the limit of "
        r"\\\(\\left\|\\dfrac\{a_\{n\+1\}\}\{a_\{n\}\}\\right\|\\\) is 1, "
        r"a series may converge and may diverge\?",
        _s04,
    ),
}
