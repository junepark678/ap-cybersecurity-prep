r"""Unit 10 integral test and p-series.

``t1`` is typed: the boundary value of p, or how many whole k give divergence (easy); the least
whole exponent that gives convergence, or the boundary with a power of ln n (medium); the boundary
after a substitution, or how many k converge when ln n helps (hard). ``t2`` is a choice: which of
four disguised p-series converges, or diverges (easy); the same with series that hold ln n
(medium); the least or greatest of four values of p at which a series converges or diverges, and
which of four series close to the boundary does (hard). No question asks for a bound on a sum, or
only for the value of an improper integral.

``draw`` knows each exponent from the way it builds the term. The solvers settle each printed
series from its terms far out (``_u10.settle``), and find a boundary by trying fractions.
"""

from __future__ import annotations

import re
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
from apcy.trainer.templates.bc._shared import frac, typed, work
from apcy.trainer.templates.bc._u10 import (
    asked,
    n_to,
    named,
    read_named,
    read_series,
    real_term,
    root_of,
    series,
    settle,
    templates,
    when_asked,
)

SKILL = "bc-u10-integral-p"

BOUNDARY = "p-boundary"
CONDITIONS = "conditions"
LOG_FACTOR = "log-factor"

ABOVE_Q = (
    r"This series converges exactly when \(p\) is greater than a certain number. What is that "
    "number?"
)
COUNT_Q = r"For how many positive integers \(k\) does this series diverge?"
LEAST_Q = r"What is the least positive integer \(k\) for which this series converges?"
UP_TO_Q = re.compile(
    r"For how many of the integers \\\(k = 1, 2, \\dots, (\d+)\\\) does this series converge\?"
)
CONVERGES_Q = "Which of these series converges?"
DIVERGES_Q = "Which of these series diverges?"
FOR_P_Q = {
    True: r"Which is the least of these values of \(p\) for which this series converges?",
    False: r"Which is the greatest of these values of \(p\) for which this series diverges?",
}


def _linear_in_p(k: int, shift: int) -> str:
    return mathwrite.linear(k, shift, "p")


# -- t1 easy ----------------------------------------------------------------


def _boundary_p(rng: Random) -> Draft:
    a, b = rng.randint(1, 6), rng.randint(-5, 7)
    if not b or gcd(a, b) > 1:
        raise Reject("no shift")
    exponent = _linear_in_p(a, -b)
    body = frac("1", f"n^{{{exponent}}}")
    key = Fraction(1 + b, a)
    mistakes = [
        (
            Fraction(b, a),
            r"That makes the exponent 0. A p-series needs an exponent above 1.",
            BOUNDARY,
        ),
        (Fraction(1, a), f"The exponent is \\({exponent}\\), not \\({_linear_in_p(a, 0)}\\)."),
        (Fraction(1 - b, a), "The sign of the number in the exponent is lost."),
        (Fraction(1), "The boundary 1 is for the whole exponent, not for p.", BOUNDARY),
    ]
    return typed(
        [math(series(body), display=True), ABOVE_Q],
        key,
        mistakes,
        work(
            "A p-series converges exactly when its exponent is greater than 1.",
            rf"{exponent} > 1",
            rf"p > {mathwrite.number(key)}",
        ),
        identity=f"{a} {b}",
    )


def _count_diverging(rng: Random) -> Draft:
    m, c = rng.randint(2, 30), rng.randint(1, 9)
    exponent = frac(mathwrite.shift("k", c), str(m))
    body = frac("1", f"n^{{{exponent}}}")
    key = m + c
    mistakes = [
        (key - 1, "At an exponent of exactly 1 the series is harmonic, so it diverges.", BOUNDARY),
        (key + 1, "That takes one k whose exponent is above 1.", BOUNDARY),
        (m, "The number taken from k was left out."),
    ]
    return typed(
        [math(series(body), display=True), COUNT_Q],
        key,
        mistakes,
        work(
            "The series diverges exactly when the exponent is at most 1.",
            rf"{exponent} \le 1",
            rf"k \le {key}",
        ),
        identity=f"{m} {c}",
    )


# -- t1 medium --------------------------------------------------------------


def _least_exponent(rng: Random) -> Draft:
    a, b, c = rng.randint(1, 30), rng.randint(2, 6), rng.randint(1, 9)
    d = rng.choice((1, 2, 3))  # a root on top
    if gcd(a, d) > 1:
        raise Reject("the root comes out")
    top = n_to(Fraction(a)) if d == 1 else root_of(a, d)
    bottom = rf"\left(n^{{{b}}} + {c}\right)^{{k}}"
    power = Fraction(a, d)
    need = (power + 1) / b
    key = int(need) + 1
    if key < 2 or key > 60:
        raise Reject("too easy or too large")
    exact = need.denominator == 1
    mistakes = [
        (
            key - 1,
            "At that k the term behaves like 1 over n, so the series diverges."
            if exact
            else "At that k the exponent is still not above 1.",
            BOUNDARY,
        ),
        (key + 1, "A smaller k already gives an exponent above 1.", BOUNDARY),
        (int(power) + 2, f"The bottom grows like n to the {b}k, not n to the k."),
    ]
    mistakes = [row for row in mistakes if row[0] > 0 and row[0] != key]
    return typed(
        [math(series(frac(top, bottom)), display=True), LEAST_Q],
        key,
        mistakes,
        work(
            "Far out the term behaves like n to the difference of the two powers. It converges "
            "when the bottom's power is more than 1 above the top's.",
            rf"{b}k - {mathwrite.number(power)} > 1",
            rf"k > {mathwrite.number(need)}",
        ),
        identity=f"{a} {b} {d}",
    )


def _log_boundary(rng: Random) -> Draft:
    k, m = rng.randint(1, 6), rng.randint(-5, 6)
    if not m or gcd(k, m) > 1:
        raise Reject("no shift")
    exponent = _linear_in_p(k, -m)
    body = frac("1", rf"n \left(\ln n\right)^{{{exponent}}}")
    key = Fraction(1 + m, k)
    mistakes = [
        (
            Fraction(m, k),
            "At that value the power of ln n is 0 and the series is harmonic.",
            BOUNDARY,
        ),
        (Fraction(1), "The boundary 1 is for the whole power of ln n, not for p.", BOUNDARY),
        (Fraction(1 - m, k), "The sign of the number in the exponent is lost."),
        (Fraction(1, k), f"The exponent is \\({exponent}\\), not \\({_linear_in_p(k, 0)}\\)."),
    ]
    return typed(
        [math(series(body, 2), display=True), ABOVE_Q],
        key,
        mistakes,
        work(
            r"With \(u = \ln n\) the integral test turns this into the integral of \(u\) to the "
            "minus that power, which is finite exactly when the power is above 1.",
            rf"{exponent} > 1",
            rf"p > {mathwrite.number(key)}",
        ),
        identity=f"{k} {m}",
    )


# -- t1 hard ----------------------------------------------------------------


def _power_over_power(rng: Random) -> Draft:
    j, t = rng.randint(2, 3), rng.randint(1, 6)
    k, a, c = rng.randint(1, 3), rng.randint(-4, 5), rng.randint(1, 9)
    # A top that is the derivative of the bracket would let the bare exponent above 1 pass.
    if j * k > 6 or not a or gcd(k, a) > 1 or t == j - 1:
        raise Reject("a bottom too long, no shift, or the top is the derivative")
    exponent = _linear_in_p(k, -a)
    body = frac(n_to(Fraction(t)), rf"\left(n^{{{j}}} + {c}\right)^{{{exponent}}}")
    key = (Fraction(1 + t, j) + a) / k
    mistakes = [
        (
            Fraction(1 + a, k),
            "That makes the power of the bracket 1. The powers of n on top and in the bracket "
            "count too.",
            BOUNDARY,
        ),
        ((Fraction(1, j) + a) / k, "The power of n on top was left out of the comparison."),
        (
            (Fraction(t, j) + a) / k,
            "There top and bottom grow alike. The bottom's power has to be more than 1 above.",
            BOUNDARY,
        ),
        ((Fraction(1 + t, j) - a) / k, "The sign of the number in the exponent is lost."),
    ]
    return typed(
        [math(series(body), display=True), ABOVE_Q],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Far out the term behaves like n to the top's power less the bottom's, so the series "
            "converges exactly when the bottom's power is more than 1 above.",
            rf"{j}\left({exponent}\right) - {t} > 1",
            rf"p > {mathwrite.number(key)}",
        ),
        identity=f"{j} {t} {k} {a}",
    )


def _count_up_to(rng: Random) -> Draft:
    c, last = rng.randint(2, 15), rng.randint(20, 90)
    exponent = frac("k", str(c))
    body = frac("1", rf"n^{{{exponent}}} \left(\ln n\right)^{{2}}")
    key = last - c + 1
    mistakes = [
        (
            key - 1,
            rf"At \(k = {c}\) the factor \((\ln n)^{{2}}\) still makes it converge.",
            BOUNDARY,
        ),
        (last, r"The logarithm cannot make up for a power of n below 1.", LOG_FACTOR),
        (key + 1, "One k too many has a power of n below 1.", BOUNDARY),
    ]
    return typed(
        [
            math(series(body, 2), display=True),
            rf"For how many of the integers \(k = 1, 2, \dots, {last}\) does this series converge?",
        ],
        key,
        mistakes,
        work(
            r"Above exponent 1 it converges. At exponent 1 it is \(1\) over \(n (\ln n)^{2}\), "
            "which converges too. Below 1 it diverges.",
            rf"k \ge {c}",
        ),
        identity=f"{c} {last}",
    )


# -- t2 easy and medium -----------------------------------------------------


def _power_term(rng: Random, exponent: Fraction) -> str:
    """A term that falls like n to the minus this exponent, written so that it does not show."""
    look = rng.choice(("root-top", "power-top", "root-under", "split"))
    a = str(rng.randint(1, 9))
    if look == "root-under":
        if exponent.denominator == 1:
            raise Reject("no root")
        return frac(a, root_of(exponent.numerator, exponent.denominator))
    degree = rng.choice((2, 3, 4))
    if look == "split":
        split = Fraction(rng.randint(1, 5), degree)
        rest = exponent - split
        if rest <= 0 or split.denominator == 1:
            raise Reject("nothing to split")
        return frac(a, rf"{n_to(rest)} \cdot {root_of(split.numerator, split.denominator)}")
    top = Fraction(rng.randint(1, 2 * degree), degree)
    if (top.denominator == 1) != (look == "power-top"):
        raise Reject("not this look")
    bottom = exponent + top
    if look == "power-top":
        return frac(n_to(top), n_to(bottom))
    return frac(root_of(top.numerator, top.denominator), n_to(bottom))


SMALL = tuple(Fraction(x) for x in "1/3 1/2 2/3 3/4 1 1".split())
LARGE = tuple(Fraction(x) for x in "6/5 5/4 4/3 3/2 5/3 2".split())


def _four_powers(rng: Random, question: str) -> Draft:
    converge = question == CONVERGES_Q
    exponents = [rng.choice(LARGE if converge else SMALL)]
    exponents += rng.sample(SMALL if converge else LARGE, 3)
    bodies = [_power_term(rng, e) for e in exponents]
    if len(set(bodies)) != 4:
        raise Reject("a term twice")
    options = [
        Option(
            named(body),
            rf"Its terms fall like n to the power \(-{mathwrite.number(e)}\).",
            not place,
            None if not place else BOUNDARY,
        )
        for place, (body, e) in enumerate(zip(bodies, exponents))
    ]
    return Draft(
        stem=[paragraph(question)],
        answer=Choices(tuple(options)),
        explanation=[
            paragraph(
                "Write each term as one power of n. The series converges exactly when the power "
                "below is greater than 1."
            )
        ],
        identity=question + "".join(sorted(bodies)),
    )


def _which_power_converges(rng: Random) -> Draft:
    return _four_powers(rng, CONVERGES_Q)


def _which_power_diverges(rng: Random) -> Draft:
    return _four_powers(rng, DIVERGES_Q)


def _log_term(rng: Random, shape: str, kind: bool) -> tuple[str, str]:
    """A term with ln n that has a sum (True) or has none, and what settles it. Each shape has both
    sorts, written at the same length."""
    a = str(rng.randint(1, 9))
    big, small = rng.choice(("2", "3", "3/2", "4/3")), rng.choice(("1/2", "1/3", "2/3", "3/4"))
    # A power of n of exactly 1 is where the logarithm has to be looked at.
    if not kind and shape in ("log-top", "root-log", "plain") and rng.random() < 0.5:
        small = "1"
    power = big if kind else small
    below = n_to(Fraction(power))
    shown = rf"\({mathwrite.number(Fraction(power))}\)"
    spare = rng.choice(("2", "3"))
    if shape == "log":
        why = (
            f"At power 1 of n that of ln n decides, and {shown} is {'' if kind else 'not '}above 1."
        )
        return frac(a, rf"n \left(\ln n\right)^{{{power}}}"), why
    if power == "1" and shape == "plain":
        why = "At power 1 of n that of ln n decides, and it is 1, not above 1: no sum."
    elif power == "1":
        why = r"Far out \(\ln n > 1\), so its terms are above those of 1 over n: no sum."
    else:
        why = (
            f"The power of n below is {shown}, {'above' if kind else 'below'} 1, and that settles "
            f"it: {'a' if kind else 'no'} sum, whatever the logarithm."
        )
    if shape == "log-top":
        return frac(rf"\left(\ln n\right)^{{{spare}}}", below), why
    if shape == "both":
        return frac(a, rf"{below} \left(\ln n\right)^{{{spare}}}"), why
    if shape == "root-log":
        return frac(r"\sqrt{\ln n}", below), why
    return frac(a, rf"{below} \ln n"), why


LOGS = ("log", "log-top", "both", "root-log", "plain")


def _four_logs(rng: Random, question: str) -> Draft:
    converge = question == CONVERGES_Q
    kinds = [converge, not converge, not converge, not converge]
    drawn = [_log_term(rng, shape, kind) for shape, kind in zip(rng.sample(LOGS, 4), kinds)]
    bodies, reasons = zip(*drawn)
    if len(set(bodies)) != 4:
        raise Reject("a term twice")
    options = [
        Option(
            named(body, 2),
            reason,
            not place,
            None if not place else LOG_FACTOR,
        )
        for place, (body, reason) in enumerate(zip(bodies, reasons))
    ]
    return Draft(
        stem=[paragraph(question)],
        answer=Choices(tuple(options)),
        explanation=[
            paragraph(
                "Look first at the power of n below the line. Above 1 the series has a sum and "
                "below 1 it has none, whatever the power of ln n. At exactly 1 the logarithm "
                "decides: it must stand below too, with a power above 1."
            )
        ],
        identity=question + "".join(sorted(bodies)),
    )


def _which_log_converges(rng: Random) -> Draft:
    return _four_logs(rng, CONVERGES_Q)


def _which_log_diverges(rng: Random) -> Draft:
    return _four_logs(rng, DIVERGES_Q)


# -- t2 hard ----------------------------------------------------------------


def _values_of_p(rng: Random) -> Draft:
    j, m, c = rng.randint(2, 11), rng.randint(2, 7), rng.randint(1, 9)
    if gcd(j + 1, m) > 1:
        raise Reject("an end that reduces")
    converge = rng.random() < 0.5
    body = frac(n_to(Fraction(j)), rf"\left(n^{{{m}}} + {c}\right)^{{p}}")
    bound = Fraction(j + 1, m)
    step = Fraction(1, m)
    # The listed values run in steps of 1/m, and the key may stand at any place among them.
    if converge:
        below = rng.choice((1, 2, 3))
        key = bound + step
        values = [bound - step * i for i in range(below)]
        values += [key + step * i for i in range(4 - below)]
    else:
        below = rng.choice((0, 1, 2))
        key = bound
        values = [bound - step * i for i in range(below + 1)]
        values += [bound + step * i for i in range(1, 4 - below)]
    if min(values) <= 0:
        raise Reject("not positive")
    options = []
    for value in values:
        if value > bound:
            why = "It converges there, since the bottom's power is more than 1 above the top's."
        elif value == bound:
            why = "There the term behaves like 1 over n, so the series diverges."
        else:
            why = "It diverges there: the bottom's power is less than 1 above the top's."
        options.append(
            Option(
                math(mathwrite.number(value)),
                why,
                value == key,
                None if value == key else BOUNDARY,
            )
        )
    return Draft(
        stem=[
            math(series(body), display=True),
            paragraph(FOR_P_Q[converge]),
        ],
        answer=Choices(tuple(options)),
        explanation=work(
            "Far out the term behaves like n to the top's power less the bottom's, so the series "
            "converges exactly when the bottom's power is more than 1 above.",
            rf"{m}p - {j} > 1",
            rf"p > {mathwrite.number(bound)}",
        ),
        identity=f"{j} {m} {below} {converge}",
    )


def _edge_term(rng: Random, shape: str, kind: bool) -> tuple[str, str]:
    """A term close to the boundary that has a sum (True) or has none, and what settles it."""
    a, c = rng.randint(1, 9), rng.randint(1, 9)
    k = rng.choice((100, 50, 20, 10))
    step = 1 if kind else -1
    near = f"{k + step}/{k}"
    side = "just above 1, so it has a sum." if kind else "just below 1, so it has no sum."
    why = rf"The power of n that counts is \(\frac{{{k + step}}}{{{k}}}\), {side}"
    if shape == "power":
        return frac(str(a), f"n^{{{near}}}"), why
    if shape == "log":
        why = rf"At power 1 of n that of ln n decides. It is \(\frac{{{k + step}}}{{{k}}}\), {side}"
        return frac(str(a), rf"n \left(\ln n\right)^{{{near}}}"), why
    if shape == "power-log":
        return frac(str(a), rf"n^{{{near}}} \ln n"), why
    if shape == "log-top":
        return frac(r"\ln n", f"n^{{{near}}}"), why
    return frac("n", rf"n^{{{2 * k + step}/{k}}} + {c}"), why


EDGES = ("power", "log", "power-log", "log-top", "quotient")


def _edge(rng: Random) -> Draft:
    converge = rng.random() < 0.5
    kinds = [converge, not converge, not converge, not converge]
    shapes = rng.sample(EDGES, 4)
    drawn = [_edge_term(rng, shape, kind) for shape, kind in zip(shapes, kinds)]
    bodies, reasons = zip(*drawn)
    if len(set(bodies)) != 4:
        raise Reject("a term twice")
    options = [
        Option(
            named(body, 2),
            reason,
            not place,
            None if not place else BOUNDARY,
        )
        for place, (body, reason) in enumerate(zip(bodies, reasons))
    ]
    question = CONVERGES_Q if converge else DIVERGES_Q
    return Draft(
        stem=[paragraph(question)],
        answer=Choices(tuple(options)),
        explanation=[
            paragraph(
                "A power of n below the line above 1, however little, gives a sum. At exactly 1 "
                "a logarithm needs a power above 1."
            )
        ],
        identity=question + "".join(sorted(bodies)),
    )


# -- solvers ------------------------------------------------------------------


def _displayed(q: Printed) -> str:
    (tex,) = [block["tex"] for block in q.stem if block["type"] == "math-display"]
    return tex


def _holding(body: str, first: int, **constants) -> bool:
    return settle(real_term(body, **constants), first) != "diverges"


def _boundary_of(body: str, first: int) -> Fraction:
    """The largest p for which a series in p diverges, found among fractions with small bottoms.
    It diverges below and converges above."""
    candidates = sorted(
        {Fraction(top, bottom) for bottom in range(1, 7) for top in range(-6 * bottom, 9 * bottom)}
    )
    low, high = 0, len(candidates) - 1
    if _holding(body, first, p=candidates[low]) or not _holding(body, first, p=candidates[high]):
        raise ValueError("no boundary in reach")
    while high - low > 1:
        middle = (low + high) // 2
        if _holding(body, first, p=candidates[middle]):
            high = middle
        else:
            low = middle
    return candidates[low]


def _solve_typed(q: Printed) -> Fraction:
    q = asked(q)
    question = plain_text([q.stem[-1]])
    first, body = read_series(_displayed(q))
    if question == ABOVE_Q:
        return _boundary_of(body, first)
    if question == COUNT_Q:
        count = 0
        for k in range(1, 200):
            if _holding(body, first, k=k):
                return Fraction(count)
            count += 1
        raise ValueError("it never converges")
    if question == LEAST_Q:
        return Fraction(next(k for k in range(1, 100) if _holding(body, first, k=k)))
    up_to = UP_TO_Q.fullmatch(question)
    if not up_to:
        raise ValueError("a question this does not know")
    last = int(up_to[1])
    start = next((k for k in range(1, last + 1) if _holding(body, first, k=k)), last + 1)
    # The series converges for every larger k, which the last one confirms.
    if start <= last and not _holding(body, first, k=last):
        raise ValueError("it does not go on converging")
    return Fraction(last - start + 1)


def _solve_choice(q: Printed) -> list[str]:
    q = asked(q)
    question = plain_text([q.stem[-1]])
    if question in (CONVERGES_Q, DIVERGES_Q):
        found = []
        for identifier, content in q.options:
            first, body = read_named(content)
            if _holding(body, first) == (question == CONVERGES_Q):
                found.append(identifier)
        return found
    converge = next((k for k, line in FOR_P_Q.items() if line == question), None)
    if converge is None:
        raise ValueError("a question this does not know")
    first, body = read_series(_displayed(q))
    values = {
        identifier: mathread.read_expr(block["tex"]).exact() for identifier, (block,) in q.options
    }
    wanted = [i for i, p in values.items() if _holding(body, first, p=p) == converge]
    return [(min if converge else max)(wanted, key=values.get)]


TYPED = {
    "easy": (_boundary_p, _count_diverging),
    "medium": (_least_exponent, _log_boundary),
    "hard": (_power_over_power, _count_up_to),
}
CHOICE = {
    "easy": (_which_power_converges, _which_power_diverges),
    "medium": (_which_log_converges, _which_log_diverges),
    "hard": (_values_of_p, _edge),
}

TEMPLATES = templates(
    TYPED,
    CHOICE,
    _solve_typed,
    _solve_choice,
    {"easy": 45, "medium": 70, "hard": 100},
)


# -- the hand-written questions ------------------------------------------------


def _s01(q) -> str:
    """The condition that the printed function fails, found by sampling it."""
    name, variable, formula = mathread.read_function(_displayed(q))
    if (name, variable) != ("f", "x"):
        raise ValueError("another function")
    points = [1 + i / 20 for i in range(4000)]
    heights = [formula(x=x) for x in points]
    near = [formula(x=x + 1e-7) for x in points]
    holds = {
        "It is not positive.": all(y > 0 for y in heights),
        "It is not continuous.": all(abs(a - b) < 1e-4 for a, b in zip(heights, near)),
        "It does not go to 0.": all(abs(formula(x=x)) < 1e-6 for x in (1e5, 1e6, 3e7)),
        "It does not stay decreasing.": all(b <= a for a, b in zip(heights, heights[1:])),
    }
    (failed,) = [line for line, true in holds.items() if not true]
    (only,) = [i for i, content in q.options.items() if plain_text(content) == failed]
    return only


def _s02(q) -> str:
    """The statement that two functions with the printed integral both bear out."""
    value = int(re.fullmatch(r"\\int_\{1\}\^\{\\infty\} f\(x\)\\,dx = (\d+)", _displayed(q))[1])
    # f = v / x^2 and 2v / x^3 are positive, decreasing and continuous with that integral.
    with mpmath.workdps(30):
        sums = [value * mpmath.zeta(2), 2 * value * mpmath.zeta(3)]
    stated = {
        "The sum of the a_n converges, and its sum is V.": all(s == value for s in sums),
        "The sum of the a_n converges, and its sum is less than V.": all(s < value for s in sums),
        "The sum of the a_n diverges, although the integral is finite.": False,
        "The sum of the a_n converges, and the number V is not its sum.": all(
            s > value for s in sums
        ),
    }
    right = []
    for identifier, content in q.options.items():
        said = plain_text(content).replace("\\(a_{n}\\)", "a_n").replace(str(value), "V")
        if stated[said]:
            right.append(identifier)
    (only,) = right
    return only


def _s03(q) -> int:
    """The k that the judge finds convergent."""
    first, body = read_series(_displayed(q))
    found = [k for k in range(1, 26) if _holding(body, first, k=k)]
    if found and found[-1] > 20:
        raise ValueError("it does not stop converging")
    return len(found)


def _s04(q) -> int:
    """How many of the printed series the judge finds convergent."""
    shown = [block["tex"] for block in q.stem if block["type"] == "math-display"]
    if len(shown) != 5:
        raise ValueError("five series were printed")
    return sum(_holding(body, first) for first, body in map(read_series, shown))


def _s05(q) -> str:
    """The statement that the judge bears out for the two printed series."""
    shown = [block["tex"] for block in q.stem if block["type"] == "math-display"]
    first, second = (_holding(body, start) for start, body in map(read_series, shown))
    word = {True: "converges", False: "diverges"}
    if first != second:
        wanted = f"P {word[first]} and Q {word[second]}."
    else:
        wanted = f"Both P and Q {'converge' if first else 'diverge'}."
    (only,) = [i for i, content in q.options.items() if plain_text(content) == wanted]
    return only


CHECKS = {
    "s01": when_asked(
        r"The integral test is to be used on the sum of \\\(f\(n\)\\\) from \\\(n = 1\\\) on, "
        r"with \\\(f\\\) below\. Which condition of the test does \\\(f\\\) fail for "
        r"\\\(x \\ge 1\\\)\?",
        _s01,
    ),
    "s02": when_asked(
        r"For \\\(x \\ge 1\\\) the function \\\(f\\\) is continuous, positive and decreasing, "
        r"\\\(a_\{n\} = f\(n\)\\\), and the integral below has the value shown\. Which statement "
        r"must be true\?",
        _s02,
    ),
    "s03": when_asked(
        r"For how many positive integers \\\(k\\\) does this series converge\?",
        _s03,
    ),
    "s04": when_asked(r"How many of the five series below converge\?", _s04),
    "s05": when_asked(
        r"Call the first series below P and the second Q\. Which statement is true\?",
        _s05,
    ),
}
