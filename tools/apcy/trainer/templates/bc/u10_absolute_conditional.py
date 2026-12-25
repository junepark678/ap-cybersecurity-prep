r"""Unit 10 absolute and conditional convergence.

``t1`` is typed: the boundary value of p for absolute convergence, or how many whole p give
conditional convergence (easy); the largest whole k at which a series converges absolutely, or at
all (medium); the sum of all whole p at which a series converges conditionally (hard). ``t2`` is a
choice: which of four series converges conditionally, or absolutely, with plain powers (easy),
rational and root terms (medium), or terms whose size takes work (hard). No option says only that
a series converges.

``draw`` knows each verdict from the way it builds the term. The solvers settle each printed
series from its terms far out (``_u10.settle``), which tells the three verdicts apart.
"""

from __future__ import annotations

import re
from fractions import Fraction
from math import gcd
from random import Random

import mpmath

from apcy.trainer import mathwrite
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
from apcy.trainer.templates.bc._shared import frac, typed, work
from apcy.trainer.templates.bc._u10 import (
    LOOKS,
    asked,
    n_to,
    named,
    read_named,
    read_series,
    real_term,
    series,
    settle,
    templates,
    when_asked,
)

SKILL = "bc-u10-absolute-conditional"

UNTESTED = "sizes-not-tested"
ABS_TEST = "abs-test"
TERMS = "terms-zero"

ABOVE_Q = (
    r"This series converges absolutely exactly when \(p\) is greater than a certain number. What "
    "is that number?"
)
COUNT_Q = r"For how many positive integers \(p\) does this series converge conditionally?"
LARGEST_ABS_Q = (
    r"What is the largest positive integer \(k\) for which this series converges absolutely?"
)
LARGEST_ANY_Q = r"What is the largest positive integer \(k\) for which this series converges?"
SUM_Q = (
    r"What is the sum of all positive integers \(p\) for which this series converges "
    "conditionally?"
)
CONDITIONAL_Q = "Which of these series converges conditionally?"
ABSOLUTE_Q = "Which of these series converges absolutely?"

VERDICT = {CONDITIONAL_Q: "conditional", ABSOLUTE_Q: "absolute"}


def _alternating(rest: str) -> str:
    return r"(-1)^{n} " + rest


def _over(top: str, degree: int) -> str:
    return rf"\sqrt{{{top}}}" if degree == 2 else rf"\sqrt[{degree}]{{{top}}}"


# -- t1 easy ----------------------------------------------------------------


def _absolute_above(rng: Random) -> Draft:
    a, b = rng.randint(1, 6), rng.randint(-5, 6)
    if not b or gcd(a, b) > 1:
        raise Reject("no shift")
    exponent = mathwrite.linear(a, -b, "p")
    key = Fraction(1 + b, a)
    mistakes = [
        (Fraction(b, a), "Above that the series converges, but not yet absolutely.", UNTESTED),
        (Fraction(1 - b, a), "The sign of the number in the exponent is lost."),
        (
            Fraction(1, a),
            f"The exponent is \\({exponent}\\), not \\({mathwrite.linear(a, 0, 'p')}\\).",
        ),
    ]
    return typed(
        [math(series(_alternating(frac("1", f"n^{{{exponent}}}"))), display=True), ABOVE_Q],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Take the sizes of the terms. They give a p-series, which needs an exponent above 1.",
            rf"{exponent} > 1",
            rf"p > {mathwrite.number(key)}",
        ),
        identity=f"{a} {b}",
    )


def _count_conditional(rng: Random) -> Draft:
    k, c, a = rng.randint(5, 60), rng.randint(1, 9), rng.randint(0, 3)
    q = rng.choice((2, 3, 4, 5))
    if gcd(q, k) > 1:
        raise Reject("reduces")
    exponent = frac(f"{q}p", str(k))
    top = "1" if not a else n_to(Fraction(a))
    body = _alternating(frac(top, f"n^{{{exponent}}} + {c}"))
    # q p has to lie above low and at or below high.
    low, high = a * k, (a + 1) * k
    last = high // q
    key = last - low // q
    if not 2 <= key <= 25 or key in (q, a, c):
        raise Reject("out of range, or a number that is printed")
    mistakes = [
        (k, f"The {q} beside p was left out."),
        (last, "Every p up to that one was counted, those with no sum too.", TERMS),
    ]
    if high % q == 0:
        why = "At the upper end the sizes are like 1 over n, which still counts."
        mistakes.append((key - 1, why, UNTESTED))
    if low and low % q == 0:
        mistakes.append((key + 1, "At the lower end the sizes do not go to 0.", TERMS))
    return typed(
        [math(series(body), display=True), COUNT_Q],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Conditional convergence needs sizes that go to 0 and have no sum of their own, so "
            "the sizes fall like a power of n that is above 0 and at most 1.",
            rf"0 < {exponent}{f' - {a}' if a else ''} \le 1",
            rf"{mathwrite.number(Fraction(low, q))} < p \le {mathwrite.number(Fraction(high, q))}",
        ),
        identity=f"{q} {k} {a}",
    )


# -- t1 medium --------------------------------------------------------------


def _largest(rng: Random, absolute: bool) -> Draft:
    degree, m, c = rng.choice((1, 2, 3)), rng.randint(3, 40), rng.randint(1, 9)
    bottom = f"n^{{{m}}} + {c}"
    body = _alternating(frac("n^{k}", bottom if degree == 1 else _over(bottom, degree)))
    fall = Fraction(m, degree)
    # Absolute needs fall - k > 1, and any convergence fall - k > 0.
    bound = fall - (1 if absolute else 0)
    key = int(bound) - (1 if bound.denominator == 1 else 0)
    if not 1 <= key <= 20:
        raise Reject("out of range")
    other = key + 1 if absolute else key - 1
    mistakes = [
        (
            other,
            "At that k the series still converges, but its sizes have no sum."
            if absolute
            else "A larger k still gives a sum: alternating signs need only sizes that fall to 0.",
            UNTESTED,
        ),
        (key + (2 if absolute else 1), "At that k the sizes of the terms do not go to 0.", TERMS),
        (m - (2 if absolute else 1), "The root on the bottom was left out."),
    ]
    condition = r"> 1" if absolute else r"> 0"
    fell = rf"{m} - k" if degree == 1 else rf"\frac{{{m}}}{{{degree}}} - k"
    return typed(
        [math(series(body), display=True), LARGEST_ABS_Q if absolute else LARGEST_ANY_Q],
        key,
        [row for row in mistakes if row[0] > 0 and row[0] != key],
        work(
            "The sizes fall like a power of n. Absolute convergence needs that power above 1. "
            "With alternating signs any power above 0 gives a sum, since the sizes then fall to 0.",
            rf"{fell} {condition}",
        ),
        identity=f"{degree} {m} {absolute}",
    )


def _largest_absolute(rng: Random) -> Draft:
    return _largest(rng, True)


def _largest_any(rng: Random) -> Draft:
    return _largest(rng, False)


# -- t1 hard ----------------------------------------------------------------


def _sum_rational(rng: Random) -> Draft:
    degree, a, c = rng.randint(2, 6), rng.randint(1, 4), rng.randint(1, 9)
    bottom = _over(f"n^{{p}} + {c}", degree)
    body = _alternating(frac(n_to(Fraction(a)), bottom))
    values = range(degree * a + 1, degree * (a + 1) + 1)
    key = sum(values)
    mistakes = [
        (key - values[-1], "The last p gives sizes like 1 over n, which counts.", UNTESTED),
        (key + degree * a, "At the lowest end the sizes do not go to 0.", TERMS),
        (sum(range(1, degree * (a + 1) + 1)), "Small p give sizes that do not go to 0.", TERMS),
    ]
    return typed(
        [math(series(body), display=True), SUM_Q],
        key,
        mistakes,
        work(
            "The sizes fall like n to a power. Conditional convergence needs that power above 0 "
            "and at most 1.",
            rf"0 < \frac{{p}}{{{degree}}} - {a} \le 1",
            rf"{degree * a} < p \le {degree * (a + 1)}",
        ),
        identity=f"{degree} {a}",
    )


def _sum_angle(rng: Random) -> Draft:
    k, a = rng.randint(2, 9), rng.randint(1, 4)
    cosine = rng.random() < 0.7
    angle = frac("1", f"n^{{{frac('p', str(k))}}}")
    inner = (
        rf"\left(1 - \cos\left({angle}\right)\right)" if cosine else rf"\sin\left({angle}\right)"
    )
    body = _alternating(n_to(Fraction(a)) + " " + inner)
    low = Fraction(a * k, 2 if cosine else 1)
    high = Fraction((a + 1) * k, 2 if cosine else 1)
    values = range(int(low) + 1, int(high) + 1)
    key = sum(values)
    if not values:
        raise Reject("none")
    plain = sum(range(a * k + 1, (a + 1) * k + 1))
    mistakes = [
        (
            plain if cosine else sum(range(a * k // 2 + 1, (a + 1) * k // 2 + 1)),
            r"\(1 - \cos u\) behaves like \(\dfrac{u^{2}}{2}\), not like \(u\)."
            if cosine
            else r"\(\sin u\) behaves like \(u\), not like \(u^{2}\).",
        ),
        (key - values[-1], "The last p gives sizes like 1 over n, which counts.", UNTESTED),
        (sum(range(1, int(high) + 1)), "Small p give sizes that do not go to 0.", TERMS),
    ]
    rows, seen = [], {key}
    for row in mistakes:
        if row[0] > 0 and row[0] not in seen:
            rows.append(row)
            seen.add(row[0])
    behaves = r"\dfrac{u^{2}}{2}" if cosine else "u"
    function = r"1 - \cos u" if cosine else r"\sin u"
    fall = rf"\frac{{2p}}{{{k}}}" if cosine else rf"\frac{{p}}{{{k}}}"
    return typed(
        [math(series(body), display=True), SUM_Q],
        key,
        rows,
        work(
            rf"For a small \(u\), \({function}\) behaves like \({behaves}\). The sizes then fall "
            "like a power of n, which must be above 0 and at most 1.",
            rf"0 < {fall} - {a} \le 1",
            rf"{mathwrite.number(low)} < p \le {mathwrite.number(high)}",
        ),
        identity=f"{k} {a} {cosine}",
    )


# -- t2 ----------------------------------------------------------------------

WHY = {
    "absolute": "The sizes of its terms have a sum, so it converges absolutely.",
    "conditional": "It converges by the alternating series test, but its sizes have no sum: "
    "conditionally.",
    "diverges": "Its terms do not go to 0, so it diverges.",
    "one sign": "Its terms keep one sign and fall too slowly to have a sum, so it diverges.",
}


def _four(rng: Random, question: str, term, explanation: str) -> Draft:
    """Four series, one with the verdict asked. The others have the other two verdicts, drawn
    apart from one another."""
    wanted = VERDICT[question]
    others = [verdict for verdict in ("absolute", "conditional", "diverges") if verdict != wanted]
    verdicts = [wanted, *(rng.choice(others) for _ in range(3))]
    bodies = term(rng, verdicts)
    if len(set(bodies)) != 4:
        raise Reject("a term twice")
    options = []
    for place, (body, verdict) in enumerate(zip(bodies, verdicts)):
        trap = None
        if place:
            trap = TERMS if verdict == "diverges" else UNTESTED
        why = "one sign" if verdict == "diverges" and "(-1)" not in body else verdict
        options.append(Option(named(body), WHY[why], not place, trap))
    return Draft(
        stem=[paragraph(question)],
        answer=Choices(tuple(options)),
        explanation=[paragraph(explanation)],
        identity=question + "".join(sorted(bodies)),
    )


# The same digits on both sides of 1, so that no sort of exponent stands apart by how it looks.
ABOVE = ("5/4", "3/2", "4/3", "5/3", "7/4", "2")
BELOW = ("4/5", "2/3", "3/4", "3/5", "4/7", "1/2")


def _power(rng: Random, verdict: str, signs: bool) -> str:
    c, k = rng.randint(2, 9), rng.choice((1, 1, 3, 5))
    if verdict == "diverges":
        if not signs:
            q = Fraction(rng.choice((*BELOW, "1")))
            return frac(str(k), f"{n_to(q)} + {c}")
        degree = Fraction(rng.choice(("1/2", "1", "3/2", "2")))
        return _alternating(frac(n_to(degree), f"{n_to(degree)} + {c}"))
    q = Fraction(rng.choice(ABOVE if verdict == "absolute" else (*BELOW, "1")))
    body = frac(str(k), f"{n_to(q)} + {c}")
    return _alternating(body) if signs else body


def _plain_terms(rng: Random, verdicts: list[str]) -> list[str]:
    # A series with no signs stands among the absolutely convergent and the divergent ones.
    return [
        _power(rng, verdict, verdict == "conditional" or rng.random() < 0.7) for verdict in verdicts
    ]


def _rational_term(rng: Random, verdict: str) -> str:
    """A rational or root term whose size falls like n to the minus the gap of its two powers."""
    gap = {
        "absolute": Fraction(rng.choice(("3/2", "2", "3"))),
        "conditional": Fraction(rng.choice(("1/2", "2/3", "1"))),
        "diverges": Fraction(0),
    }[verdict]
    top = Fraction(rng.choice(("0", "1/2", "1", "3/2", "2")))
    if verdict == "diverges" and not top:
        top = Fraction(1)
    c, d = rng.randint(2, 9), rng.randint(2, 9)
    bottom = top + gap
    if bottom.denominator == 6 or (bottom.denominator == 3 and top.denominator == 2):
        raise Reject("an awkward root")

    def grown(power: Fraction, constant: int) -> str:
        if not power:
            return str(constant)
        if power.denominator == 1:
            return f"{n_to(power)} + {constant}"
        return _over(f"{n_to(Fraction(power.numerator))} + {constant}", power.denominator)

    if gap == 0 and c == d:
        raise Reject("the same above and below")
    return _alternating(frac(grown(top, c), grown(bottom, d)))


def _rational_terms(rng: Random, verdicts: list[str]) -> list[str]:
    return [_rational_term(rng, verdict) for verdict in verdicts]


USUAL = {"absolute": ("3/2", "5/3", "4/3"), "conditional": ("2/3", "3/5", "3/4")}
# 1 - cos u is u^2 / 2, and a difference of roots halves the exponent under them.
EXPONENTS = {
    "cosine": {"absolute": ("3/4", "2/3", "4/5"), "conditional": ("1/2", "1/3", "2/5")},
    "roots": {"absolute": ("7/3", "5/2", "8/3"), "conditional": ("4/3", "3/2", "5/3")},
}


def _hard_terms(rng: Random, verdicts: list[str]) -> list[str]:
    bodies = []
    for name, verdict in zip(rng.sample(sorted(LOOKS), 4), verdicts):
        falls, stays = LOOKS[name]
        exponents = EXPONENTS.get(name, USUAL)
        if verdict == "diverges":
            look, exponent = stays, rng.choice(exponents[rng.choice(sorted(exponents))])
        else:
            look, exponent = falls, rng.choice(exponents[verdict])
        body = look.replace("Q", exponent).replace("C", str(rng.randint(2, 9)))
        bodies.append(_alternating(body))
    return bodies


def _plain(rng: Random, question: str) -> Draft:
    return _four(
        rng,
        question,
        _plain_terms,
        "Take the sizes first. If they have a sum, the convergence is absolute. If not, look at "
        "the signs.",
    )


def _rational(rng: Random, question: str) -> Draft:
    return _four(
        rng,
        question,
        _rational_terms,
        "Each size falls like n to the difference of the two powers. Above 1 the sizes have a "
        "sum; from above 0 up to 1 only the alternating signs give one.",
    )


def _hard(rng: Random, question: str) -> Draft:
    return _four(
        rng,
        question,
        _hard_terms,
        "Find how fast each size goes to 0, then apply the p-series test to the sizes and the "
        "alternating series test to the series.",
    )


def _plain_conditional(rng: Random) -> Draft:
    return _plain(rng, CONDITIONAL_Q)


def _plain_absolute(rng: Random) -> Draft:
    return _plain(rng, ABSOLUTE_Q)


def _rational_conditional(rng: Random) -> Draft:
    return _rational(rng, CONDITIONAL_Q)


def _rational_absolute(rng: Random) -> Draft:
    return _rational(rng, ABSOLUTE_Q)


def _hard_conditional(rng: Random) -> Draft:
    return _hard(rng, CONDITIONAL_Q)


def _hard_absolute(rng: Random) -> Draft:
    return _hard(rng, ABSOLUTE_Q)


# -- solvers ------------------------------------------------------------------


def _displayed(q: Printed) -> str:
    (tex,) = [block["tex"] for block in q.stem if block["type"] == "math-display"]
    return tex


def _verdict(body: str, first: int = 1, **constants) -> str:
    return settle(real_term(body, **constants), first)


def _solve_typed(q: Printed) -> Fraction:
    q = asked(q)
    question = plain_text([q.stem[-1]])
    first, body = read_series(_displayed(q))
    if question == ABOVE_Q:
        candidates = sorted(
            {
                Fraction(top, bottom)
                for bottom in range(1, 7)
                for top in range(-6 * bottom, 9 * bottom)
            }
        )
        low, high = 0, len(candidates) - 1
        while high - low > 1:
            middle = (low + high) // 2
            if _verdict(body, first, p=candidates[middle]) == "absolute":
                high = middle
            else:
                low = middle
        return candidates[low]
    if question in (COUNT_Q, SUM_Q):
        found, seen = [], False
        for p in range(1, 200):
            verdict = _verdict(body, first, p=p)
            if verdict == "conditional":
                found.append(p)
                seen = True
            elif verdict == "absolute":
                break
            elif seen:
                raise ValueError("conditional values that do not run together")
        else:
            raise ValueError("no end to the conditional values")
        return Fraction(len(found) if question == COUNT_Q else sum(found))
    if question in (LARGEST_ABS_Q, LARGEST_ANY_Q):
        last = 0
        for k in range(1, 60):
            verdict = _verdict(body, first, k=k)
            holds = verdict == "absolute" if question == LARGEST_ABS_Q else verdict != "diverges"
            if not holds:
                return Fraction(last)
            last = k
        raise ValueError("it never stops")
    raise ValueError("a question this does not know")


def _solve_choice(q: Printed) -> list[str]:
    q = asked(q)
    wanted = VERDICT.get(plain_text([q.stem[-1]]))
    if wanted is None:
        raise ValueError("a question this does not know")
    found = []
    for identifier, content in q.options:
        first, body = read_named(content)
        if _verdict(body, first) == wanted:
            found.append(identifier)
    return found


TYPED = {
    "easy": (_absolute_above, _count_conditional),
    "medium": (_largest_absolute, _largest_any),
    "hard": (_sum_rational, _sum_angle),
}
CHOICE = {
    "easy": (_plain_conditional, _plain_absolute),
    "medium": (_rational_conditional, _rational_absolute),
    "hard": (_hard_conditional, _hard_absolute),
}

TEMPLATES = templates(
    TYPED,
    CHOICE,
    _solve_typed,
    _solve_choice,
    {"easy": 50, "medium": 80, "hard": 120},
)


# -- the hand-written questions ------------------------------------------------

NUMERALS = ("I", "II", "III")


def _picked(q, true: dict[str, bool]) -> str:
    """The one option whose statement holds, each option found by its own words."""
    stated = {identifier: plain_text(content) for identifier, content in q.options.items()}
    if set(stated.values()) != set(true):
        raise ValueError("options this check does not know")
    (only,) = [identifier for identifier, said in stated.items() if true[said]]
    return only


def _shown(q) -> list[str]:
    return [block["tex"] for block in q.stem if block["type"] == "math-display"]


def _which_of_three(q) -> str:
    """The option that names just the series the judge finds convergent."""
    holding = []
    for numeral, block in zip(NUMERALS, q.stem[1:], strict=True):
        said = re.fullmatch(rf"{numeral}\. \\\((.*)\\\)", plain_text([block]))
        first, body = read_series(said[1].replace(r"\dfrac", r"\frac"))
        if _verdict(body, first) != "diverges":
            holding.append(numeral)
    if not 0 < len(holding) < 3:
        wanted = "I, II, and III" if holding else "none"
    else:
        wanted = " and ".join(holding) + " only"
    (only,) = [i for i, content in q.options.items() if plain_text(content) == wanted]
    return only


def _s03(q) -> str:
    # A series with summable sizes, with alternating signs and with one sign.
    both = [_verdict(r"\frac{(-1)^{n}}{n^{2}}"), _verdict(r"\frac{1}{n^{2}}")]
    return _picked(
        q,
        {
            "It converges.": all(v != "diverges" for v in both),
            "It converges conditionally.": all(v == "conditional" for v in both),
            "It diverges if its signs alternate.": both[0] == "diverges",
            "It may converge or diverge.": "diverges" in both,
        },
    )


def _s04(q) -> str:
    # What each claim does for two absolutely convergent series.
    claims = {
        r"The sum of \(a_{n}^{2}\)": lambda a, n: a(n) ** 2,
        r"The sum of \(\sqrt{\left|a_{n}\right|}\)": lambda a, n: mpmath.sqrt(abs(a(n))),
        r"The sum of \(n a_{n}\)": lambda a, n: n * a(n),
        r"The sum of \(a_{n} + \dfrac{1}{n}\)": lambda a, n: a(n) + mpmath.mpf(1) / n,
    }
    examples = [real_term(r"\frac{1}{n^{2}}"), real_term(r"\frac{(-1)^{n}}{n^{2}}")]
    true = {}
    for said, make in claims.items():
        verdicts = []
        for a in examples:
            try:
                verdicts.append(settle(lambda n, a=a, make=make: make(a, n), 1))
            except ValueError:
                # No pattern of signs: not shown to converge for every such series.
                verdicts.append("diverges")
        true[said] = all(v != "diverges" for v in verdicts)
    return _picked(q, true)


def _s05(q) -> str:
    (tex,) = _shown(q)
    if tex != r"\sum_{n=1}^{\infty} \frac{\sin n}{n^{2}}":
        raise ValueError("another series")
    with mpmath.workdps(30):
        below = all(abs(mpmath.sin(n)) / n**2 <= mpmath.mpf(1) / n**2 for n in range(1, 500))
        alternate = all(mpmath.sin(n) * mpmath.sin(n + 1) < 0 for n in range(1, 30))
    absolute = below and _verdict(r"\frac{1}{n^{2}}") == "absolute"
    return _picked(
        q,
        {
            "It converges absolutely.": absolute,
            "It converges conditionally.": not absolute,
            "It diverges, since its signs follow no pattern.": not absolute and not alternate,
            "It converges by the alternating series test.": alternate,
        },
    )


def _s06(q) -> int:
    shown = _shown(q)
    if len(shown) != 5:
        raise ValueError("five series were printed")
    return sum(_verdict(body, first) == "conditional" for first, body in map(read_series, shown))


def _s07(q) -> int:
    first, body = read_series(*_shown(q))
    (only,) = [p for p in range(1, 9) if _verdict(body, first, p=p) == "conditional"]
    return only


def _s08(q) -> int:
    first, body = read_series(*_shown(q))
    low, high = map(int, re.search(r"(-?\d+) \\le p \\le (-?\d+)", plain_text(q.stem[:1])).groups())
    return sum(_verdict(body, first, p=p) == "absolute" for p in range(low, high + 1))


THREE = r"Which of the series below converge\?\nI\. \\\(.*\\\)\nII\. \\\(.*\\\)\nIII\. \\\(.*\\\)"
CHECKS = {
    "s01": when_asked(THREE, _which_of_three),
    "s02": when_asked(THREE, _which_of_three),
    "s03": when_asked(
        r"The sum of \\\(\\left\|a_\{n\}\\right\|\\\) converges\. Which statement about the sum "
        r"of the \\\(a_\{n\}\\\) must be true\?",
        _s03,
    ),
    "s04": when_asked(
        r"The sum of the \\\(a_\{n\}\\\) converges absolutely\. Which of these sums must also "
        r"converge\?",
        _s04,
    ),
    "s05": when_asked(r"Which statement about the series below is correct\?", _s05),
    "s06": when_asked(r"How many of the five series below converge conditionally\?", _s06),
    "s07": when_asked(
        r"For which positive integer \\\(p\\\) does the series below converge conditionally\?",
        _s07,
    ),
    "s08": when_asked(
        r"For how many integers \\\(p\\\) with \\\(-?\d+ \\le p \\le -?\d+\\\) does the series "
        r"below converge absolutely\?",
        _s08,
    ),
}


def _s09(q) -> Fraction:
    """Each printed series judged from its terms."""
    bodies = [read_series(b["tex"]) for b in q.stem if b["type"] == "math-display"]
    return Fraction(sum(settle(real_term(body), first) == "conditional" for first, body in bodies))


CHECKS["s09"] = when_asked(r"How many of these three series converge conditionally\?", _s09)
