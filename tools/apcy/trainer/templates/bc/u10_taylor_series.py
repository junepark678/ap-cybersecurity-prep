r"""Unit 10 Taylor and Maclaurin series: the whole series, its general term and the known series.

``t1`` is typed: the coefficient of a power in a constant times a known series, or the degree of
its nth nonzero term (easy); a derivative at 0 from a series, or a coefficient from a rule for the
derivatives (medium); two derivatives of neighboring orders about a point, one of them 0, or
the value of a known series (hard).
``t2`` is a choice: the series that begins with the printed terms, or the terms of a printed
series (easy); the series from a rule for the derivatives, or the value of a known series
(medium); a high derivative or coefficient left unworked, or the series of a reciprocal about a
point (hard). Substituting into a series, differentiating one and integrating one belong to
series operations.

The solvers work from the printed function or series: they take its Taylor coefficients or its
derivatives numerically, or add its terms.
"""

from __future__ import annotations

import re
from fractions import Fraction
from math import factorial, gcd
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import (
    Draft,
    Printed,
    Reject,
    math,
    plain_text,
)
from apcy.trainer.templates.bc._shared import typed, work
from apcy.trainer.templates.bc._u10 import (
    asked,
    four,
    known,
    named,
    read_named,
    read_series,
    series,
    templates,
    when_asked,
)

SKILL = "bc-u10-taylor-series"

FACTORIAL = "factorial"
FIRST = "first-index"
CENTER = "center"
POWER = "power"

KNOWN = {"e": "e^{x}", "sin": r"\sin x", "cos": r"\cos x"}
NTH = ("third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth")


def _shift(a: int) -> str:
    """x - a as a factor."""
    return rf"\left({mathwrite.shift('x', a)}\right)" if a else "x"


def _raised(base: str, exponent: str) -> str:
    """base to an exponent such as n, 2n or 2n + 1; an exponent of 1 is not written."""
    if exponent == "0":
        return ""
    return base if exponent == "1" else f"{base}^{{{exponent}}}"


def _linear(a: int, b: int) -> str:
    """an + b."""
    head = "n" if a == 1 else f"{a}n"
    return head if b == 0 else f"{head} {'+' if b > 0 else '-'} {abs(b)}"


# -- typed: easy ----------------------------------------------------------------


def _taylor_coefficient(kind: str, k: int) -> Fraction:
    if kind == "e":
        return Fraction(1, factorial(k))
    if k % 2 != (1 if kind == "sin" else 0):
        return Fraction(0)
    return Fraction((-1) ** (k // 2), factorial(k))


def _scaled(rng: Random) -> Draft:
    kind = rng.choice(("e", "sin", "cos"))
    k = rng.choice({"e": (2, 3, 4, 5, 6), "sin": (3, 5, 7), "cos": (2, 4, 6)}[kind])
    wanted = Fraction(rng.randint(1, 9), rng.choice((1, 1, 2, 4, 5)))
    scale = wanted * factorial(k)
    if scale.denominator != 1 or not 1 < scale <= 6000:
        raise Reject("the constant is not a whole number")
    key = scale * _taylor_coefficient(kind, k)
    early = Fraction(int(scale), factorial(k - 1)) * (1 if key > 0 else -1)
    rows = [
        (early, rf"That divides by \({k - 1}!\). The power \(x^{{{k}}}\) goes with \({k}!\).",
         FACTORIAL),
        (scale * (1 if key > 0 else -1), rf"The term also divides by \({k}!\).", FACTORIAL),
    ]  # fmt: skip
    if kind != "e":
        rows.append((-key, "The signs alternate, and this is the sign of the next term.", FIRST))
    written = rf"{scale}{'' if kind == 'e' else ' '}{KNOWN[kind]}"
    return typed(
        [
            rf"What is the coefficient of \(x^{{{k}}}\) in the Maclaurin series for this function?",
            math(f"f(x) = {written}", display=True),
        ],
        key,
        rows,
        work(
            rf"Take the \(x^{{{k}}}\) term of \({KNOWN[kind]}\) and multiply it by "
            rf"\({scale}\).",
            rf"{scale} \cdot \frac{{{'-' if key < 0 else ''}1}}{{{k}!}} = {mathwrite.number(key)}",
        ),
    )


# The degree of the nth nonzero term, n counted from 1.
DEGREES = {
    r"\sin x": lambda n: 2 * n - 1,
    r"\cos x": lambda n: 2 * n - 2,
    "e^{x}": lambda n: n - 1,
    "e^{x} - 1": lambda n: n,
    r"1 - \cos x": lambda n: 2 * n,
    r"\sin x - x": lambda n: 2 * n + 1,
    "e^{x} - 1 - x": lambda n: n + 1,
}


def _degree_of_term(rng: Random) -> Draft:
    text = rng.choice(list(DEGREES))
    place = rng.randrange(len(NTH))
    n, degree = place + 3, DEGREES[text]
    key = degree(n)
    rows = [
        (degree(n + 1), "That is the degree of the term after it.", FIRST),
        (degree(n - 1), "That is the degree of the term before it.", FIRST),
    ]
    if n not in (key, degree(n + 1), degree(n - 1)):
        rows.append((n, "That is how many terms there are, not the degree of the last.", POWER))
    return typed(
        [
            rf"What is the degree of the {NTH[place]} nonzero term of the Maclaurin series for "
            "this function?",
            math(f"f(x) = {text}", display=True),
        ],
        key,
        rows,
        work(
            "List the powers that appear, in order, and count only the terms that are not 0. "
            f"The {NTH[place]} one has this degree.",
            str(key),
        ),
    )


# -- typed: medium ---------------------------------------------------------------


def _at_zero_shape(rng: Random):
    """A series about 0 as (term, N, the coefficient of x^N, the n that gives it)."""
    shape = rng.choice("abcd")
    m = rng.randint(1, 5)
    if shape == "a":
        k = rng.randint(3, 7)
        term = rf"\frac{{x^{{n}}}}{{n + {m}}}"
        return term, k, lambda n: Fraction(1, n + m), k
    if shape == "b":
        c, k = rng.randint(2, 5), rng.randint(3, 5)
        term = rf"\frac{{(-1)^{{n}} (n + {m}) x^{{n}}}}{{{c}^{{n}}}}"
        return term, k, lambda n: Fraction((-1) ** n * (n + m), c**n), k
    if shape == "c":
        q = rng.randint(2, 4)
        term = rf"\frac{{x^{{2n}}}}{{(n + {m})!}}"
        return term, 2 * q, lambda n: Fraction(1, factorial(n + m)), q
    q = rng.randint(1, 3)
    term = rf"\frac{{(-1)^{{n}} x^{{2n + 1}}}}{{n + {m}}}"
    return term, 2 * q + 1, lambda n: Fraction((-1) ** n, n + m), q


def _derivative_at_zero(rng: Random) -> Draft:
    term, order, coefficient, n = _at_zero_shape(rng)
    value = coefficient(n)
    key = factorial(order) * value
    rows = [(value, rf"That is the coefficient of \(x^{{{order}}}\). The derivative is "
             rf"\({order}!\) times it.", FACTORIAL)]  # fmt: skip
    if n != order:
        rows.append(
            (factorial(order) * coefficient(order),
             rf"The power \(x^{{{order}}}\) comes from \(n = {n}\), not \(n = {order}\).", POWER)
        )  # fmt: skip
    rows.append(
        (factorial(order - 1) * value,
         rf"The factor is \({order}!\), the factorial of the order of the derivative.", FACTORIAL)
    )  # fmt: skip
    return typed(
        [
            rf"The Maclaurin series for \(f\) is below. What is \(f^{{({order})}}(0)\)?",
            math(rf"f(x) = {series(term, 0)}", display=True),
        ],
        key,
        rows,
        work(
            rf"The coefficient of \(x^{{{order}}}\) is "
            rf"\(\dfrac{{f^{{({order})}}(0)}}{{{order}!}}\). It comes from \(n = {n}\).",
            rf"f^{{({order})}}(0) = {order}! \cdot \left({mathwrite.number(value)}\right) = "
            rf"{mathwrite.number(key)}",
        ),
    )


def _rule_shape(rng: Random):
    """A rule for f^(n)(a) as (tex, its value)."""
    shape = rng.choice("abc")
    m = rng.randint(1, 4)
    if shape == "a":
        c = rng.randint(2, 4)
        return (
            rf"\frac{{(n + {m})!}}{{{c}^{{n}}}}",
            lambda n: Fraction(factorial(n + m), c**n),
        )
    if shape == "b":
        return rf"(-1)^{{n}} (n + {m})!", lambda n: Fraction((-1) ** n * factorial(n + m))
    c = rng.randint(2, 4)
    return (
        rf"\frac{{(-{c})^{{n}} \cdot n!}}{{n + {m}}}",
        lambda n: Fraction((-c) ** n * factorial(n), n + m),
    )


def _coefficient_from_rule(rng: Random) -> Draft:
    tex, rule = _rule_shape(rng)
    a, k = rng.choice((-4, -3, -2, -1, 1, 2, 3, 4, 5)), rng.randint(2, 5)
    key = rule(k) / factorial(k)
    rows = [
        (rule(k), rf"That is \(f^{{({k})}}({a})\). The coefficient divides it by \({k}!\).",
         FACTORIAL),
        (rule(k - 1) / factorial(k - 1),
         rf"That is the coefficient of the power before. Use \(n = {k}\).", FIRST),
        (key / factorial(k), rf"Divide by \({k}!\) once.", FACTORIAL),
    ]  # fmt: skip
    return typed(
        [
            rf"For every \(n \ge 0\), the derivatives of \(f\) at \(x = {a}\) follow this rule. "
            rf"What is the coefficient of \({_raised(_shift(a), str(k))}\) in the Taylor series "
            rf"for \(f\) about \(x = {a}\)?",
            math(rf"f^{{(n)}}({a}) = {tex}", display=True),
        ],
        key,
        rows,
        work(
            rf"The coefficient is \(\dfrac{{f^{{({k})}}({a})}}{{{k}!}}\).",
            rf"\frac{{{mathwrite.number(rule(k))}}}{{{k}!}} = {mathwrite.number(key)}",
        ),
    )


# -- typed: hard -------------------------------------------------------------------


def _derivative_pair(rng: Random) -> Draft:
    """Two derivatives of neighboring orders, where the powers of the series skip one of them."""
    a = rng.choice((-3, -2, -1, 1, 2, 3, 4))
    step, m = rng.choice((2, 3)), rng.randint(0, 3)
    r = rng.randrange(step)
    q = rng.randint(2, 4 if step == 2 else 2)
    order = step * q + r  # this power is in the series
    missing = order + rng.choice((-1, 1))  # and this one is not
    low = min(order, missing)
    alternate = rng.random() < 0.5
    sign = (-1) ** q if alternate else 1
    bottom = "n!" if m == 0 else f"(n + {m})!"
    exponent = f"{step}n" if r == 0 else f"{step}n + {r}"
    top = _raised(_shift(a), exponent)
    if alternate:
        top = f"(-1)^{{n}} {top}"
    term = rf"\frac{{{top}}}{{{bottom}}}"
    value = Fraction(sign, factorial(q + m))
    key = factorial(order) * value
    if abs(key) > 100_000 or q + m > 7:
        raise Reject("too large to type")
    other = factorial(missing) * value
    rows = [
        (value, rf"That is the coefficient of the power. The derivative is \({order}!\) "
         "times it.", FACTORIAL),
        (key + other, rf"No term of the series has the power {missing}, so that derivative "
         "is 0.", POWER),
        (factorial(order) * Fraction((-1) ** order if alternate else 1, factorial(order + m)),
         rf"The power {order} comes from \(n = {q}\), not \(n = {order}\).", POWER),
    ]  # fmt: skip
    return typed(
        [
            rf"The Taylor series for \(f\) about \(x = {a}\) is below. What is "
            rf"\(f^{{({low})}}({a}) + f^{{({low + 1})}}({a})\)?",
            math(rf"f(x) = {series(term, 0)}", display=True),
        ],
        key,
        rows,
        work(
            rf"The powers of \({_shift(a)}\) in the series are \({exponent}\). No \(n\) gives "
            rf"{missing}, so \(f^{{({missing})}}({a}) = 0\). The power {order} comes from "
            rf"\(n = {q}\), and that derivative is \({order}!\) times its coefficient.",
            rf"f^{{({order})}}({a}) = \frac{{{'-' if sign < 0 else ''}{order}!}}{{{q + m}!}} = "
            f"{mathwrite.number(key)}",
        ),
    )


def _known_value(rng: Random) -> Draft:
    """A series whose value is rational: (term, value of the whole series from 0, first term,
    what it is in words and formula)."""
    d = rng.randint(2, 9)
    if rng.random() < 0.6:
        c, down = rng.randint(2, 9), rng.random() < 0.4
        top = rf"\left(-\ln {c}\right)^{{n}}" if down else rf"\left(\ln {c}\right)^{{n}}"
        term = rf"\frac{{{d} {top}}}{{n!}}"
        whole, head = d * Fraction(1, c) if down else Fraction(d * c), Fraction(d)
        inside = rf"-\ln {c}" if down else rf"\ln {c}"
        shown = rf"{d} e^{{{inside}}}"
    else:
        angle, whole_of = rng.choice(
            (("\\pi", -1), ("2\\pi", 1), ("3\\pi", -1), ("\\frac{\\pi}{3}", Fraction(1, 2)),
             ("\\frac{2\\pi}{3}", Fraction(-1, 2)), ("4\\pi", 1))
        )  # fmt: skip
        term = rf"\frac{{{d} (-1)^{{n}} \left({angle}\right)^{{2n}}}}{{(2n)!}}"
        whole, head = d * Fraction(whole_of), Fraction(d)
        shown = rf"{d} \cos\left({angle}\right)"
    first = rng.choice((0, 1))
    key = whole - first * head
    other = whole - (1 - first) * head
    rows = [
        (other, "The series starts at the other value of " + r"\(n\). Check whether the term "
         r"with \(n = 0\) is in it.", FIRST),
        (key / d, rf"Keep the factor {d}.", FACTORIAL),
        (-key, "Check the sign of each term.", POWER),
    ]  # fmt: skip
    note = "" if first == 0 else rf" The term with \(n = 0\), which is {d}, is left out."
    return typed(
        [
            "What is the value of this series?",
            math(series(term, first), display=True),
        ],
        key,
        rows,
        work(
            "This is a known series at a particular number." + note,
            rf"{shown}{f' - {d}' if first else ''} = {mathwrite.number(key)}",
        ),
    )


# -- choice: easy ------------------------------------------------------------------


def _pair(rng: Random, lows: tuple[int, ...]) -> tuple[int, int]:
    """Two neighbouring values, the key first: either may be the key."""
    low = rng.choice(lows)
    return (low, low + 1) if rng.random() < 0.5 else (low + 1, low)


def _power_term(step: int, b: int, d: int, alternate: bool, a_of_x: str = "x") -> str:
    top = _raised(a_of_x, _linear(step, b)) or "1"
    if alternate:
        top = f"(-1)^{{n+1}} {top}"
    inside = _linear(step, d)
    bottom = "n!" if inside == "n" else f"({inside})!"
    return rf"\frac{{{top}}}{{{bottom}}}"


def _listed_at(
    step: int, b: int, d: int, alternate: bool, start: int, inside: int | None = None
) -> str:
    """The first three terms from n = start; ``inside`` is the multiple of n in the factorial."""
    text = ""
    for place in range(3):
        n = start + place
        minus = alternate and n % 2 == 0
        top = _raised("x", str(step * n + b)) or "1"
        under = (step if inside is None else inside) * n + d
        piece = top if under == 0 else rf"\frac{{{top}}}{{{under}!}}"
        text += (
            ("-" if minus else "") + piece if place == 0 else (" - " if minus else " + ") + piece
        )
    return text + (r" - \cdots" if alternate and (start + 3) % 2 == 0 else r" + \cdots")


def _general_term(rng: Random) -> Draft:
    step, alternate = rng.choice((1, 2)), rng.random() < 0.5
    b, b_off = _pair(rng, (0, 1))
    d, d_off = _pair(rng, (0, 1))
    rows = []
    for power in (b, b_off):
        for under in (d, d_off):
            right = power == b and under == d
            wrong = []
            if power != b:
                wrong.append(rf"At \(n = 1\) its power of \(x\) is {step + power}, not {step + b}.")
            if under != d:
                wrong.append(rf"At \(n = 1\) it divides by \({step + under}!\), not "
                             rf"\({step + d}!\).")  # fmt: skip
            rows.append(
                (
                    named(_power_term(step, power, under, alternate)),
                    "Each term matches." if right else " ".join(wrong),
                    right,
                    FACTORIAL if power == b else POWER,
                )
            )
    return Draft(
        [
            "Which of these is the series that begins with these terms and keeps their pattern?",
            math(_listed_at(step, b, d, alternate, 1), display=True),
        ],
        four(rows),
        work(
            r"Put \(n = 1\), 2 and 3 into the term and compare the powers, factorials and signs.",
            series(_power_term(step, b, d, alternate)),
        ),
    )


def _listed_terms(rng: Random) -> Draft:
    step, alternate = 2, rng.random() < 0.5
    b, d = rng.randint(0, 3), rng.randint(1, 2)
    start = rng.choice((0, 1))
    term = _power_term(step, b, d, alternate)
    # A misread factorial, as often too large as too small, so that its size marks neither:
    # 2n + d taken as 2(n + d), or else the d or the 2 left out.
    slip = (step, step * d) if rng.random() < 0.5 else rng.choice(((step, 0), (1, d)))
    rows = []
    for first in (start, 1 - start):
        for inside, added in ((step, d), slip):
            right = first == start and (inside, added) == (step, d)
            wrong = []
            if first != start:
                wrong.append(rf"The sum starts at \(n = {start}\), not \(n = {first}\).")
            if (inside, added) != (step, d):
                wrong.append(
                    rf"The factorial is \(({_linear(step, d)})!\), so the first term divides by "
                    rf"\({step * start + d}!\)."
                )
            rows.append(
                (
                    math(_listed_at(step, b, added, alternate, first, inside)),
                    "These are the three terms." if right else " ".join(wrong),
                    right,
                    FACTORIAL if first == start else FIRST,
                )
            )
    return Draft(
        [
            "Which of these lists the first three terms of this series?",
            math(series(term, start), display=True),
        ],
        four(rows),
        work(
            rf"Put \(n = {start}\), {start + 1} and {start + 2} into the term.",
            _listed_at(step, b, d, alternate, start),
        ),
    )


# -- choice: medium ------------------------------------------------------------------


def _g_shape(rng: Random):
    """g(n) as (its numerator factors, its denominator, a sign flag, the rule's text)."""
    c, m = rng.randint(2, 5), rng.randint(1, 4)
    shape = rng.choice("abcd")
    if shape == "a":
        return "", f"{c}^{{n}}", False, rf"\frac{{1}}{{{c}^{{n}}}}"
    if shape == "b":
        return f"(n + {m + 1})", f"{c}^{{n}}", False, rf"\frac{{n + {m + 1}}}{{{c}^{{n}}}}"
    if shape == "c":
        return f"{c}^{{n}}", f"n + {m}", False, rf"\frac{{{c}^{{n}}}}{{n + {m}}}"
    return "", f"{c}^{{n}}", True, rf"\frac{{(-1)^{{n}}}}{{{c}^{{n}}}}"


def _coefficient_term(top: str, bottom: str, alternate: bool, a: int, divided: bool) -> str:
    power = _raised(_shift(a), "n")
    pieces = [p for p in ("(-1)^{n}" if alternate else "", top, power) if p]
    under = bottom
    if divided:
        under = f"n! ({bottom})" if "n + " in bottom else rf"{bottom} \cdot n!"
    return rf"\frac{{{' '.join(pieces)}}}{{{under}}}"


def _about_a(rng: Random) -> Draft:
    top, bottom, alternate, rule = _g_shape(rng)
    a = rng.choice((-5, -4, -3, -2, -1, 1, 2, 3, 4, 5))
    has_factorial = rng.random() < 0.5
    if has_factorial:
        rule = rf"{rule} \cdot n!"
    key_divided = not has_factorial
    rows = []
    for divided in (True, False):
        for center in (a, -a):
            right = divided == key_divided and center == a
            wrong = []
            if divided != key_divided:
                wrong.append(r"The coefficient is \(f^{(n)}(a)\) divided by \(n!\), once.")
            if center != a:
                wrong.append(rf"About \(x = {a}\) the powers are of \({mathwrite.shift('x', a)}\).")
            rows.append(
                (
                    named(_coefficient_term(top, bottom, alternate, center, divided), 0),
                    "This is the series." if right else " ".join(wrong),
                    right,
                    CENTER if divided == key_divided else FACTORIAL,
                )
            )
    return Draft(
        [
            rf"For every \(n \ge 0\), the derivatives of \(f\) at \(x = {a}\) follow this rule. "
            rf"Which is the Taylor series for \(f\) about \(x = {a}\)?",
            math(rf"f^{{(n)}}({a}) = {rule}", display=True),
        ],
        four(rows),
        work(
            r"Divide \(f^{(n)}(a)\) by \(n!\) and multiply by the nth power of \(x - a\).",
            series(_coefficient_term(top, bottom, alternate, a, key_divided), 0),
        ),
    )


def _value_choice(rng: Random) -> Draft:
    kind = rng.choice(("e", "cos", "sin"))
    # e to a large power and one less than it are the same number to a reader.
    c = rng.randint(2, 4 if kind == "e" else 7)
    k, k_off = _pair(rng, (1,))
    first = rng.choice((0, 1))
    if kind == "e":
        term = rf"\frac{{{c}^{{{_linear(k, 0)}}}}}{{n!}}"
    elif kind == "cos":
        term = rf"\frac{{(-1)^{{n}} \cdot {c}^{{{2 * k}n}}}}{{(2n)!}}"
    else:
        term = rf"\frac{{(-1)^{{n}} \cdot {c}^{{{_linear(2 * k, k)}}}}}{{(2n+1)!}}"

    def value(power: int, dropped: int) -> str:
        at = c**power
        whole = {"e": f"e^{{{at}}}", "cos": rf"\cos {at}", "sin": rf"\sin {at}"}[kind]
        head = at if kind == "sin" else 1
        return f"{whole} - {head}" if dropped else whole

    rows = []
    for power in (k, k_off):
        for dropped in (first, 1 - first):
            right = power == k and dropped == first
            wrong = []
            if power != k:
                wrong.append(rf"The terms hold powers of \({c}^{{{k}}}\), so that is the number "
                             "put into the known series.")  # fmt: skip
            if dropped != first:
                wrong.append(
                    rf"The sum starts at \(n = {first}\), so the term with \(n = 0\) "
                    + ("is left out." if first else "is in it.")
                )
            rows.append(
                (
                    math(value(power, dropped)),
                    "This is the value." if right else " ".join(wrong),
                    right,
                    POWER if power != k else FIRST,
                )
            )
    return Draft(
        [
            "What is the value of this series?",
            math(series(term, first), display=True),
        ],
        four(rows),
        work(
            "Find the known series and the number put into it. Then see which term is missing.",
            value(k, first),
        ),
    )


# -- choice: hard -------------------------------------------------------------------


# g(n), for coefficients that fall and for coefficients that rise, so that the size of an option
# says nothing about which index or which factor is right.
FAR_SHAPES = ("over-factorial", "over", "falling", "plain", "rising", "steep")


def _far_derivative(rng: Random) -> Draft:
    a = rng.choice((-3, -2, -1, 1, 2, 3, 4, 5))
    step = rng.choice((2, 3, 4))
    q = rng.randint(4, 9)
    order = step * q
    m = rng.randint(1, 4)
    c = rng.choice((2, 3, 5, 7))
    shape = rng.choice(FAR_SHAPES)
    power = _raised(_shift(a), f"{step}n")
    term = {
        "over-factorial": rf"\frac{{{power}}}{{(n + {m})!}}",
        "over": rf"\frac{{{power}}}{{n + {m}}}",
        "falling": rf"\frac{{(n + {m}) {power}}}{{{c}^{{n}}}}",
        "plain": rf"(n + {m}) {power}",
        "rising": rf"\frac{{{c}^{{n}} {power}}}{{n + {m}}}",
        "steep": rf"(n + {m}) \cdot {c}^{{n}} {power}",
    }[shape]
    derivative = rng.random() < 0.5

    def written(n: int, times: bool) -> str:
        if shape in ("falling", "rising") and gcd(n + m, c) > 1:
            raise Reject("unreduced")
        coefficient = {
            "over-factorial": rf"\frac{{1}}{{{n + m}!}}",
            "over": rf"\frac{{1}}{{{n + m}}}",
            "falling": rf"\frac{{{n + m}}}{{{c}^{{{n}}}}}",
            "plain": f"{n + m}",
            "rising": rf"\frac{{{c}^{{{n}}}}}{{{n + m}}}",
            "steep": rf"{n + m} \cdot {c}^{{{n}}}",
        }[shape]
        return rf"{order}! \cdot {coefficient}" if times else coefficient

    rows = []
    for n in (q, order):
        for times in (True, False):
            right = n == q and times == derivative
            wrong = []
            if n != q:
                wrong.append(rf"The power {order} comes from \(n = {q}\), not \(n = {n}\).")
            if times != derivative:
                wrong.append(
                    rf"The derivative is \({order}!\) times the coefficient."
                    if derivative
                    else rf"The coefficient is asked, so no factor \({order}!\) belongs."
                )
            rows.append(
                (
                    math(written(n, times)),
                    "This is it." if right else " ".join(wrong),
                    right,
                    POWER if n != q else FACTORIAL,
                )
            )
    what = (
        rf"Which of these is \(f^{{({order})}}({a})\)?"
        if derivative
        else rf"Which of these is the coefficient of \({_raised(_shift(a), str(order))}\) in "
        "that series?"
    )
    return Draft(
        [
            rf"The Taylor series for \(f\) about \(x = {a}\) is below. {what}",
            math(rf"f(x) = {series(term, 0)}", display=True),
        ],
        four(rows),
        work(
            rf"The power \({_raised(_shift(a), str(order))}\) comes from \(n = {q}\). The "
            rf"coefficient is \(\dfrac{{f^{{({order})}}({a})}}{{{order}!}}\).",
            written(q, derivative),
        ),
    )


def _rational_about(rng: Random) -> Draft:
    # The denominator at a, and the constant in the function: either may be the larger, so the
    # one that belongs to the series cannot be told from the options.
    low = rng.randint(2, 6)
    far, other = rng.sample((low, low + rng.choice((1, 2, 3))), 2)
    m = rng.choice((1, 2))
    plus = rng.random() < 0.5
    # 1/(x + c)^m or 1/(c - x)^m, which is 1/far^m at x = a.
    a = far - other if plus else other - far
    inside = mathwrite.linear(1, other, "x") if plus else rf"{other} - x"
    function = rf"\frac{{1}}{{{inside}}}" if m == 1 else rf"\frac{{1}}{{({inside})^{{2}}}}"

    def written(base: int, alternate: bool) -> str:
        top = [] if m == 1 else ["(n+1)"]
        if alternate:
            top.insert(0, "(-1)^{n}")
        top.append(_raised(_shift(a), "n"))
        under = _raised(str(base), _linear(1, m))
        return rf"\frac{{{' '.join(top)}}}{{{under}}}"

    rows = []
    for base in (far, other):
        for alternate in (plus, not plus):
            right = base == far and alternate == plus
            wrong = []
            if base != far:
                wrong.append(
                    rf"At \(x = {a}\) the series must give \(f({a})\), which is "
                    rf"\(\dfrac{{1}}{{{far**m}}}\)."
                )
            if alternate != plus:
                wrong.append(
                    rf"Since \(f'({a})\) is "
                    + ("negative" if plus else "positive")
                    + ", the signs "
                    + ("alternate." if plus else "do not alternate.")
                )
            rows.append(
                (
                    named(written(base, alternate), 0),
                    "This is the series." if right else " ".join(wrong),
                    right,
                    CENTER if base != far else None,
                )
            )
    return Draft(
        [
            rf"Which of these is the Taylor series for \(f\) about \(x = {a}\)?",
            math(f"f(x) = {function}", display=True),
        ],
        four(rows),
        work(
            rf"Write \(f\) in powers of \({mathwrite.shift('x', a)}\). Check it with "
            rf"\(f({a})\) and the sign of \(f'({a})\).",
            series(written(far, plus), 0),
        ),
    )


# -- reading a question ------------------------------------------------------------


def _formula(q: Printed) -> str:
    (tex,) = [b["tex"] for b in q.stem if b["type"] == "math-display"]
    return tex


def _function(q: Printed):
    return mathread.read_function(_formula(q))[2]


def _of_series(q: Printed):
    """The printed f(x) = series as (first index, term as a function of n and x)."""
    tex = _formula(q).removeprefix("f(x) = ")
    first, body = read_series(tex)
    expr = mathread.read_expr(body)

    def term(n, x=None):
        given = {"n": n}
        if "x" in expr.variables:
            given["x"] = x
        return expr(**given)

    return first, term


def _derivative(first: int, term, at, order: int):
    """The derivative of the given order at ``at``, of enough terms of the series."""
    coefficient = mpmath.taylor(
        lambda x: mpmath.fsum(term(n, x) for n in range(first, order + 3)),
        at,
        order,
        singular=True,  # never at x = a itself, where (x - a)^0 has no value
    )[order]
    return coefficient * mpmath.factorial(order)


def _fraction(value) -> Fraction:
    found = Fraction(mpmath.nstr(value, 40)).limit_denominator(10**6)
    if abs(mpmath.mpf(found.numerator) / found.denominator - value) > mpmath.mpf("1e-18") * max(
        1, abs(value)
    ):
        raise ValueError(f"not a fraction: {value}")
    return found


_ABOUT = r"The Taylor series for \(f\) about \(x = #\) is below. "
_RULE = r"For every \(n \ge 0\), the derivatives of \(f\) at \(x = #\) follow this rule. "
_VALUE_ASK = "What is the value of this series?"
_TYPED_ASKS = (
    r"What is the coefficient of \(x^{#}\) in the Maclaurin series for this function?",
    r"What is the degree of the ~ nonzero term of the Maclaurin series for this function?",
    r"The Maclaurin series for \(f\) is below. What is \(f^{(#)}(0)\)?",
    _RULE + r"What is the coefficient of \(@\) in the Taylor series for \(f\) about \(x = #\)?",
    _ABOUT + r"What is \(f^{(#)}(#) + f^{(#)}(#)\)?",
    _VALUE_ASK,
)
_CHOICE_ASKS = (
    "Which of these is the series that begins with these terms and keeps their pattern?",
    "Which of these lists the first three terms of this series?",
    _RULE + r"Which is the Taylor series for \(f\) about \(x = #\)?",
    _VALUE_ASK,
    _ABOUT + r"Which of these is \(f^{(#)}(#)\)?",
    _ABOUT + r"Which of these is the coefficient of \(@\) in that series?",
    r"Which of these is the Taylor series for \(f\) about \(x = #\)?",
)


def _solve_typed(q: Printed) -> Fraction:
    q = asked(q)
    said = known(q, _TYPED_ASKS)
    with mpmath.workdps(60):
        if said.startswith("What is the coefficient of"):
            k = int(re.search(r"\\\(x\^\{(\d+)\}\\\)", said)[1])
            function = _function(q)
            return _fraction(mpmath.taylor(lambda x: function(x=x), 0, k)[k])
        if said.startswith("What is the degree of the"):
            place = NTH.index(re.search(r"degree of the (\w+) nonzero", said)[1]) + 3
            function = _function(q)
            found = mpmath.taylor(lambda x: function(x=x), 0, 24)
            degrees = [
                k for k, c in enumerate(found) if abs(c) * mpmath.factorial(k) > mpmath.mpf("0.5")
            ]
            return Fraction(degrees[place - 1])
        if said.startswith("The Maclaurin series for"):
            order = int(re.search(r"f\^\{\((\d+)\)\}\(0\)", said)[1])
            return _fraction(_derivative(*_of_series(q), 0, order))
        if "follow this rule" in said:
            a = int(re.search(r"about \\\(x = (-?\d+)\\\)", said)[1])
            power = re.search(r"coefficient of \\\((.*?)\\\) in", said)[1]
            k = int(re.search(r"\^\{(\d+)\}$", power)[1])
            rule = mathread.read_expr(_formula(q).split(" = ", 1)[1])
            assert _formula(q).startswith(f"f^{{(n)}}({a}) = ")
            return _fraction(rule(n=k) / mpmath.factorial(k))
        if said.startswith("The Taylor series for"):
            a = int(re.search(r"about \\\(x = (-?\d+)\\\)", said)[1])
            orders = [int(found) for found in re.findall(r"f\^\{\((\d+)\)\}", said)]
            series_of = _of_series(q)
            return sum(_fraction(_derivative(*series_of, a, order)) for order in orders)
        if said == "What is the value of this series?":
            first, body = read_series(_formula(q))
            expr = mathread.read_expr(body)
            return _fraction(mpmath.fsum(expr(n=n) for n in range(first, 90)))
    raise ValueError(f"not a question this solver knows: {said!r}")


def _listed_values(tex: str, x) -> list:
    """The three printed terms of a list, at x."""
    body = re.sub(r" [+-] \\cdots$", "", tex)
    pieces = re.split(r" (?=[+-] )", body)
    return [mathread.read_expr(piece.replace(" ", "", 1))(x=x) for piece in pieces]


def _term_values(body: str, first: int, x, count: int = 6) -> list:
    expr = mathread.read_expr(body)
    return [
        expr(**{k: v for k, v in (("n", n), ("x", x)) if k in expr.variables})
        for n in range(first, first + count)
    ]


def _near_list(left: list, right: list) -> bool:
    return all(abs(a - b) <= mpmath.mpf("1e-30") * max(1, abs(b)) for a, b in zip(left, right))


def _solve_choice(q: Printed) -> list[str]:
    q = asked(q)
    said = known(q, _CHOICE_ASKS)
    with mpmath.workdps(60):
        x = mpmath.mpf(7) / 10
        if said.startswith("Which of these is the series that begins"):
            shown = _listed_values(_formula(q), x)
            found = []
            for i, (block,) in q.options:
                first, body = read_named([block])
                if _near_list(_term_values(body, first, x, 3), shown):
                    found.append(i)
            return found
        if said.startswith("Which of these lists"):
            first, body = read_series(_formula(q))
            want = _term_values(body, first, x, 3)
            return [
                i for i, (block,) in q.options if _near_list(_listed_values(block["tex"], x), want)
            ]
        if "follow this rule" in said:
            a = int(re.search(r"about \\\(x = (-?\d+)\\\)", said)[1])
            rule = mathread.read_expr(_formula(q).split(" = ", 1)[1])
            step = mpmath.mpf(3) / 10
            want = [rule(n=n) / mpmath.factorial(n) * step**n for n in range(6)]
            found = []
            for i, (block,) in q.options:
                first, body = read_named([block])
                if first == 0 and _near_list(_term_values(body, 0, a + step), want):
                    found.append(i)
            return found
        if said == "What is the value of this series?":
            first, body = read_series(_formula(q))
            expr = mathread.read_expr(body)
            total = mpmath.fsum(expr(n=n) for n in range(first, 400))
            return [
                i
                for i, (block,) in q.options
                if abs(mathread.read_expr(block["tex"])() - total) < mpmath.mpf("1e-20")
            ]
        if said.startswith("The Taylor series for"):
            a = int(re.search(r"about \\\(x = (-?\d+)\\\)", said)[1])
            first, term = _of_series(q)
            derivative = re.search(r"f\^\{\((\d+)\)\}", said)
            if derivative:
                order = int(derivative[1])
            else:
                order = int(re.search(r"coefficient of \\\(.*\^\{(\d+)\}\\\)", said)[1])
            # The term of the asked order, found by the power of x - a that it holds.
            step = mpmath.mpf(2)
            (value,) = [
                term(n, a + 1)
                for n in range(first, order + 1)
                if abs(term(n, a + step) / term(n, a + 1) / step**order - 1) < mpmath.mpf("1e-30")
            ]
            if derivative:
                value *= mpmath.factorial(order)
            return [
                i
                for i, (block,) in q.options
                if abs(mathread.read_expr(block["tex"])() / value - 1) < mpmath.mpf("1e-30")
            ]
        if said.startswith("Which of these is the Taylor series"):
            a = int(re.search(r"about \\\(x = (-?\d+)\\\)", said)[1])
            function = _function(q)
            step = mpmath.mpf(3) / 10
            want = [c * step**n for n, c in enumerate(mpmath.taylor(lambda x: function(x=x), a, 5))]
            found = []
            for i, (block,) in q.options:
                first, body = read_named([block])
                values = _term_values(body, 0, a + step)
                if first == 0 and all(
                    abs(p - r) < mpmath.mpf("1e-25") for p, r in zip(values, want)
                ):
                    found.append(i)
            return found
    raise ValueError(f"not a question this solver knows: {said!r}")


TYPED = {
    "easy": (_scaled, _degree_of_term),
    "medium": (_derivative_at_zero, _coefficient_from_rule),
    "hard": (_derivative_pair, _known_value),
}

CHOICE = {
    "easy": (_general_term, _listed_terms),
    "medium": (_about_a, _value_choice),
    "hard": (_far_derivative, _rational_about),
}

TEMPLATES = templates(
    TYPED,
    CHOICE,
    _solve_typed,
    _solve_choice,
    {"easy": 60, "medium": 90, "hard": 120},
)


# -- the hand-written questions ------------------------------------------------


def _stem_formula(q) -> str:
    (tex,) = [b["tex"] for b in q.stem if b["type"] == "math-display"]
    return tex


def _inline_of(content) -> str:
    """The one formula of an option written in words and formula."""
    return re.fullmatch(r"(?:The series )?\\\((.*)\\\)", plain_text(content))[1]


def _by_value(q, total, point) -> str:
    """The one option whose function has the value ``total`` at ``point``."""
    (found,) = [
        identifier
        for identifier, content in q.options.items()
        if abs(
            mathread.read_expr(_inline_of(content).replace(r"\dfrac", r"\frac"))(x=point) - total
        )
        < mpmath.mpf("1e-18")
    ]
    return found


def _s01(q) -> str:
    """Each function at a point near 0, where the printed terms fix it to many places."""
    with mpmath.workdps(40):
        x = mpmath.mpf(1) / 100
        return _by_value(q, mpmath.fsum(_listed_values(_stem_formula(q), x)), x)


def _s02(q) -> Fraction:
    said = plain_text([b for b in q.stem if b["type"] == "paragraph"])
    below = int(re.search(r"\\frac\{\\pi\}\{(\d+)\}", said)[1])
    first, body = read_series(_stem_formula(q).removeprefix("f(x) = "))
    expr = mathread.read_expr(body)
    with mpmath.workdps(60):
        x = mpmath.pi / below
        return _fraction(mpmath.pi * mpmath.fsum(expr(n=n, x=x) for n in range(first, 40)))


def _s03(q) -> Fraction:
    first, body = read_series(_stem_formula(q))
    expr = mathread.read_expr(body)
    with mpmath.workdps(60):
        return _fraction(mpmath.fsum(expr(n=n) for n in range(first, 90)))


def _s04(q) -> Fraction:
    said = plain_text(q.stem)
    found = re.search(r"first (\w+) nonzero terms .* for \\\((.*?)\\\) make", said)
    wanted = {"two": 2, "three": 3, "four": 4, "five": 5}[found[1]]
    function = mathread.read_expr(found[2])
    with mpmath.workdps(40):
        coefficients = mpmath.taylor(lambda x: function(x=x), 0, 16)
        degrees = [
            k
            for k, c in enumerate(coefficients)
            if abs(c) * mpmath.factorial(k) > mpmath.mpf("0.5")
        ]
    return Fraction(degrees[wanted - 1])


def _s05(q) -> str:
    first, body = read_series(_stem_formula(q))
    expr = mathread.read_expr(body)
    with mpmath.workdps(40):
        x = mpmath.mpf(7) / 10
        return _by_value(q, mpmath.fsum(expr(n=n, x=x) for n in range(first, 40)), x)


def _s06(q) -> str:
    """Each series added up against the function named."""
    name = re.search(r"series for \\\((.*?)\\\)\?", plain_text(q.stem))[1]
    function = mathread.read_expr(name)
    with mpmath.workdps(40):
        x = mpmath.mpf(7) / 10
        found = []
        for identifier, content in q.options.items():
            first, body = read_series(_inline_of(content))
            expr = mathread.read_expr(body)
            total = mpmath.fsum(expr(n=n, x=x) for n in range(first, 40))
            if abs(total - function(x=x)) < mpmath.mpf("1e-30"):
                found.append(identifier)
    (one,) = found
    return one


CHECKS = {
    "s01": when_asked(
        r"For \\\(x \\ne 0\\\), which function has the series that begins with these terms and "
        r"keeps their pattern\?",
        _s01,
    ),
    "s02": when_asked(
        r"The function \\\(f\\\) is given by the series below\. What is "
        r"\\\(\\pi f\\left\(\\frac\{\\pi\}\{\d+\}\\right\)\\\)\?",
        _s02,
    ),
    "s03": when_asked(r"What is the value of this series\?", _s03),
    "s04": when_asked(
        r"The first \w+ nonzero terms of the Maclaurin series for \\\(.*\\\) make a Taylor "
        r"polynomial\. What is its degree\?",
        _s04,
    ),
    "s05": when_asked(r"Which function is the sum of this series\?", _s05),
    "s06": when_asked(r"Which of these is the Maclaurin series for \\\(.*\\\)\?", _s06),
}
