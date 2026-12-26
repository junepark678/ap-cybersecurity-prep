r"""Variants for Calculus BC, ``bc-u6-partial-fractions``.

``t1`` chooses: the decomposition (easy), an antiderivative with two logarithms, from a factored
or an expanded denominator (medium), a leading coefficient in a factor or a difference of squares
(hard). ``t2`` types one constant of a decomposition (easy), and chooses a definite integral as
logarithms (medium), an improper integral or a definite one with a linear numerator (hard).

``draw`` covers up each factor in turn. ``solve`` uses no decomposition: it compares values,
differentiates options and integrates the printed integrand numerically.
"""

from __future__ import annotations

import re
from fractions import Fraction
from math import log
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
    INTEGRAL_IS,
    by_level,
    definite,
    joined,
    options,
    scaled,
    solve_antiderivative,
    two_by_two,
    value_typed,
    when_asked,
)

SKILL = "bc-u6-partial-fractions"
AUTHOR = "sonnet-5.6"

CONSTANT = "wrong-constant"
ROOT = "wrong-root"
LOG = "log-rule"

VALUE = "What is the value of this integral?"
SAME = "Which of these is equal to it?"


def _line(root: int, lead: int = 1) -> str:
    return mathwrite.linear(lead, -root * lead if lead == 1 else -1)


def _over(value: Fraction, bottom: str) -> str:
    """A constant over one linear factor."""
    value = Fraction(value)
    sign = "-" if value < 0 else ""
    below = bottom if value.denominator == 1 else rf"{value.denominator}\left({bottom}\right)"
    return rf"{sign}\frac{{{abs(value.numerator)}}}{{{below}}}"


def _log(bottom: str) -> str:
    return r"\ln\left|x\right|" if bottom == "x" else rf"\ln\left|{bottom}\right|"


def _factors(p: int, q: int) -> str:
    one, two = _line(p), _line(q)
    if one == "x":
        return rf"x\left({two}\right)"
    if two == "x":
        return rf"x\left({one}\right)"
    return rf"\left({one}\right)\left({two}\right)"


def _roots(rng: Random) -> tuple:
    p, q = rng.sample(range(-6, 7), 2)
    return p, q


def _sizes(rng: Random, gap: int, most: int = 3) -> tuple:
    """A right constant and a wrong one that differ by the factor ``gap``. Either may be the
    larger, so the size of a constant says nothing."""
    if abs(gap) == 1:
        raise Reject("the gap changes nothing")
    small = nonzero(rng, -most, most)
    pair = [Fraction(small), Fraction(small * abs(gap))]
    rng.shuffle(pair)
    return pair[0], pair[1]


def _given(tex: str, ask: str = INTEGRAL_IS) -> list:
    return [math(tex, display=True), paragraph(ask)]


# -- t1 easy ----------------------------------------------------------------


def _decompose(tex: str, form, first: tuple, second: tuple) -> Draft:
    key, wrong = two_by_two(form, first, second)
    return options(
        _given(tex, SAME),
        key,
        wrong,
        "Cover a factor and put its root into the rest.",
        work("Find each constant at the root of its own factor.", rf"{tex} = {key}"),
    )


def _decompose_constant(rng: Random) -> Draft:
    p, q = _roots(rng)
    a, other = _sizes(rng, p - q)
    c = a * (p - q)
    if abs(c) > 48:
        raise Reject("a large numerator")

    def form(sign: int, size: Fraction) -> str:
        return joined(_over(sign * size, _line(p)), _over(-sign * size, _line(q)))

    return _decompose(
        rf"\frac{{{mathwrite.number(c)}}}{{{_factors(p, q)}}}",
        form,
        (1, -1, "The signs belong to the other factors.", ROOT),
        (a, other, "Add the two terms back: the numerator must come out.", CONSTANT),
    )


def _decompose_linear(rng: Random) -> Draft:
    p, q = _roots(rng)
    a, b = Fraction(nonzero(rng, -5, 5)), Fraction(nonzero(rng, -5, 5))
    r, s = a + b, -a * q - b * p
    if not r or not s or abs(a) == abs(b) or abs(s) > 40:
        raise Reject("a term missing")

    def form(swapped: bool, sign: int) -> str:
        one, two = (b, a) if swapped else (a, b)
        return joined(_over(sign * one, _line(p)), _over(sign * two, _line(q)))

    return _decompose(
        rf"\frac{{{mathwrite.linear(r, s)}}}{{{_factors(p, q)}}}",
        form,
        (False, True, "Each constant belongs to the other factor.", ROOT),
        (1, -1, "At each root, subtract the other root in that order.", CONSTANT),
    )


# -- t1 medium and hard -----------------------------------------------------


def _logs(first: Fraction, one: str, second: Fraction, two: str) -> str:
    return joined(scaled(first, _log(one)), scaled(second, _log(two))) + " + C"


def _antiderivative(tex: str, key: str, wrong: list) -> Draft:
    return options(
        [math(rf"\int {tex}\,dx", display=True), INTEGRAL_IS],
        key,
        wrong,
        "Its derivative is the integrand.",
        work(
            "Split into partial fractions, then each term gives a logarithm.",
            rf"\int {tex}\,dx = {key}",
        ),
    )


def _two_logs_of(rng: Random, expanded: bool) -> Draft:
    p, q = _roots(rng)
    a, other = _sizes(rng, p - q)
    c = a * (p - q)
    if abs(c) > 48:
        raise Reject("a large numerator")
    if expanded:
        if p + q == 0 or p * q == 0:
            raise Reject("a bottom that is not a full quadratic")
        bottom = mathwrite.polynomial({2: 1, 1: -(p + q), 0: p * q})
    else:
        bottom = _factors(p, q)
    tex = rf"\frac{{{mathwrite.number(c)}}}{{{bottom}}}"

    def form(swapped: bool, size: Fraction) -> str:
        size = size if not swapped else -size
        return _logs(size, _line(p), -size, _line(q))

    key, wrong = two_by_two(
        form,
        (False, True, "The signs belong to the other factors.", ROOT),
        (a, other, "Find the constant at a root: divide by the gap once.", CONSTANT),
    )
    return _antiderivative(tex, key, wrong)


def _two_logs(rng: Random) -> Draft:
    return _two_logs_of(rng, False)


def _factor_first(rng: Random) -> Draft:
    return _two_logs_of(rng, True)


def _leading(rng: Random) -> Draft:
    """A factor kx - 1: its logarithm comes with 1/k."""
    k = rng.choice((2, 3, 4))
    q = nonzero(rng, -5, 5)
    size, other = _sizes(rng, k, most=2)
    a, b = int(size) * k, nonzero(rng, -5, 5)
    # a/(kx - 1) + b/(x - q) over the common bottom.
    r, s = a + b * k, -a * q - b
    if not r or not s or abs(r) > 40 or abs(s) > 60:
        raise Reject("a term missing")
    first = mathwrite.linear(k, -1)
    tex = (
        rf"\frac{{{mathwrite.linear(r, s)}}}"
        rf"{{\left({first}\right)\left({_line(q)}\right)}}"
    )

    def form(front: Fraction, second: int) -> str:
        return _logs(front, first, second, _line(q))

    key, wrong = two_by_two(
        form,
        (size, other, f"The logarithm of {k}x - 1 comes with 1/{k}, once.", CONSTANT),
        (b, -b, "Check the sign of the second constant at its root.", ROOT),
    )
    return _antiderivative(tex, key, wrong)


def _squares(rng: Random) -> Draft:
    """x^2 - m^2 has to be factored, and the constants have 2m below."""
    m = rng.choice((2, 3, 4, 5, 6))
    u, v = nonzero(rng, -3, 3), nonzero(rng, -3, 3)
    size, other = rng.sample((1, 2), 2)
    a, b = size * u, size * v
    r, s = a + b, m * (a - b)
    if not r or not s or abs(a) == abs(b):
        raise Reject("a term missing")
    tex = rf"\frac{{{mathwrite.linear(r, s)}}}{{x^{{2}} - {m * m}}}"

    def form(swapped: bool, factor: int) -> str:
        one, two = (v, u) if swapped else (u, v)
        return _logs(Fraction(one * factor), _line(m), Fraction(two * factor), _line(-m))

    key, wrong = two_by_two(
        form,
        (False, True, "Each constant belongs to the other factor.", ROOT),
        (size, other, f"At a root the other factor is {2 * m} or -{2 * m}.", CONSTANT),
    )
    return _antiderivative(tex, key, wrong)


# -- t2 easy ----------------------------------------------------------------


def _find(rng: Random, lead: int) -> Draft:
    q = nonzero(rng, -5, 5)
    p = 0 if lead > 1 else nonzero(rng, -6, 6)
    if lead == 1 and p == q:
        raise Reject("one root")
    r, s = nonzero(rng, -7, 7), nonzero(rng, -12, 12)
    if lead == 1:
        first, key = _line(p), Fraction(r * p + s, p - q)
        swapped = Fraction(r * q + s, q - p)
        asked, raw, gap = "A", r * p + s, p - q
    else:
        first, key = mathwrite.linear(lead, -1), Fraction(r * q + s, lead * q - 1)
        swapped = Fraction(r + lead * s, 1 - lead * q)
        asked, raw, gap = "B", r * q + s, lead * q - 1
    one = first if first == "x" else rf"\left({first}\right)"
    left = rf"\frac{{{mathwrite.linear(r, s)}}}{{{one}\left({_line(q)}\right)}}"
    tex = rf"{left} = \frac{{A}}{{{first}}} + \frac{{B}}{{{_line(q)}}}"
    wrong = [
        (swapped, "This is the other constant.", ROOT),
        (Fraction(raw), "Divide by the other factor at the root.", CONSTANT),
        (-key, "Keep the sign of the other factor at the root.", CONSTANT),
        (Fraction(s, gap), "The numerator must be taken at the root too.", ROOT),
    ]
    return value_typed(
        [math(tex, display=True), paragraph(rf"What is \({asked}\)?")],
        key,
        wrong,
        work(
            "Multiply through and put in the root that removes the other constant.",
            rf"{asked} = {mathwrite.number(key)}",
        ),
        printed=tex,
    )


def _find_a(rng: Random) -> Draft:
    return _find(rng, 1)


def _find_b(rng: Random) -> Draft:
    return _find(rng, rng.choice((2, 3, 4)))


# -- t2 medium and hard -----------------------------------------------------


def _ln(value: Fraction) -> str:
    value = Fraction(value)
    if value.denominator == 1:
        return rf"\ln {value.numerator}"
    return rf"\ln\frac{{{value.numerator}}}{{{value.denominator}}}"


def _times_ln(size, inside: Fraction) -> str:
    """size ln(inside), written with a front that is not negative, as a test prints it."""
    return scaled(abs(size), _ln(inside if size > 0 else 1 / inside))


def _ln_value(tex: str, key: str, wrong: list, words: str) -> Draft:
    return options(
        [math(tex, display=True), VALUE],
        key,
        wrong,
        words,
        work(words, rf"{tex} = {key}"),
    )


def _definite_of(rng: Random, expanded: bool) -> Draft:
    p, q = rng.sample(range(-4, 5), 2)
    low = max(p, q) + rng.randint(1, 3)
    high = low + rng.randint(1, 4)
    a, other = _sizes(rng, p - q)
    c = a * (p - q)
    ratio = Fraction((high - p) * (low - q), (low - p) * (high - q))
    if ratio == 1 or abs(c) > 48:
        raise Reject("no logarithm")
    if expanded:
        if p + q == 0 or p * q == 0:
            raise Reject("a bottom that is not a full quadratic")
        bottom = mathwrite.polynomial({2: 1, 1: -(p + q), 0: p * q})
    else:
        bottom = _factors(p, q)
    tex = definite(low, high, rf"\frac{{{mathwrite.number(c)}}}{{{bottom}}}")
    key, wrong = two_by_two(
        _times_ln,
        (a, other, "Divide by the gap between the roots once.", CONSTANT),
        (ratio, 1 / ratio, "Subtract the logarithms in the order of the constants.", LOG),
    )
    return _ln_value(tex, key, wrong, "Partial fractions, then each logarithm at both limits.")


def _definite_ln(rng: Random) -> Draft:
    return _definite_of(rng, False)


def _definite_factored(rng: Random) -> Draft:
    return _definite_of(rng, True)


def _improper(rng: Random) -> Draft:
    p, q = rng.sample(range(-5, 4), 2)
    start = max(p, q) + rng.randint(1, 5)
    a, other = _sizes(rng, p - q)
    c = a * (p - q)
    ratio = Fraction(start - q, start - p)
    if abs(c) > 48:
        raise Reject("a large numerator")
    tex = definite(start, r"\infty", rf"\frac{{{mathwrite.number(c)}}}{{{_factors(p, q)}}}")
    key, wrong = two_by_two(
        _times_ln,
        (a, other, "Divide by the gap between the roots once.", CONSTANT),
        (
            ratio,
            1 / ratio,
            "The two logarithms go to 0 together at infinity; take the lower limit away.",
            LOG,
        ),
    )
    return _ln_value(tex, key, wrong, "Join the logarithms before letting the limit grow.")


def _definite_linear(rng: Random) -> Draft:
    p, q = rng.sample(range(-4, 4), 2)
    low = max(p, q) + rng.randint(1, 3)
    high = low + rng.randint(1, 4)
    a, b = nonzero(rng, -4, 4), nonzero(rng, -4, 4)
    r, s = a + b, -a * q - b * p
    if not r or not s or abs(a) == abs(b) or abs(s) > 30:
        raise Reject("a term missing")
    one, two = Fraction(high - p, low - p), Fraction(high - q, low - q)
    if one == two:
        raise Reject("one logarithm")
    here, there = (a * log(one) + b * log(two), b * log(one) + a * log(two))
    if min(abs(here), abs(there), abs(abs(here) - abs(there))) < 1e-9:
        raise Reject("two options of one value")
    tex = definite(low, high, rf"\frac{{{mathwrite.linear(r, s)}}}{{{_factors(p, q)}}}")

    def form(swapped: bool, sign: int) -> str:
        first, second = (b, a) if swapped else (a, b)
        return joined(scaled(sign * first, _ln(one)), scaled(sign * second, _ln(two)))

    key, wrong = two_by_two(
        form,
        (False, True, "Each constant belongs to the other factor.", ROOT),
        (1, -1, "At each root, subtract the other root in that order.", CONSTANT),
    )
    return _ln_value(tex, key, wrong, "Partial fractions, then each logarithm at both limits.")


T1 = {
    "easy": (_decompose_constant, _decompose_linear),
    "medium": (_two_logs, _factor_first),
    "hard": (_leading, _squares),
}
T2 = {
    "easy": (_find_a, _find_b),
    "medium": (_definite_ln, _definite_factored),
    "hard": (_improper, _definite_linear),
}


def draw_form(rng: Random, level: str) -> Draft:
    return by_level(rng, T1, level)


def draw_value(rng: Random, level: str) -> Draft:
    return by_level(rng, T2, level)


# -- solving ----------------------------------------------------------------

_DEFINITE = re.compile(r"\\int_\{(.*?)\}\^\{(.*?)\} (.*)\\,dx")
_POINTS = ("-9.7", "-7.3", "7.1", "8.9", "11.3")


def solve_form(q: Printed) -> list[str]:
    if plain_text(q.stem[-1:]) == INTEGRAL_IS:
        return solve_antiderivative(q)
    if plain_text(q.stem[-1:]) != SAME:
        raise ValueError("a question this does not know")
    target = mathread.read_expr(q.stem[0]["tex"])
    right = []
    for name, content in q.options:
        (tex,) = formulas(content)
        option = mathread.read_expr(tex)
        if all(
            abs(option(x=Fraction(x)) - target(x=Fraction(x))) < mpmath.mpf("1e-12")
            for x in _POINTS
        ):
            right.append(name)
    return right


def _solve_constant(q: Printed) -> Fraction:
    asked = re.fullmatch(r"What is \\\(([AB])\\\)\?", plain_text(q.stem[-1:]))[1]
    left, right = q.stem[0]["tex"].split(" = ")
    found = re.fullmatch(r"\\frac\{A\}\{(.*?)\} \+ \\frac\{B\}\{(.*)\}", right)
    target = mathread.read_expr(left)
    first, second = mathread.read_expr(found[1]), mathread.read_expr(found[2])
    points = (Fraction(71, 10), Fraction(113, 10))
    # Two points give two equations in A and B.
    rows = [(1 / first.exact(x=x), 1 / second.exact(x=x), target.exact(x=x)) for x in points]
    (a, b, m), (c, d, n) = rows
    det = a * d - b * c
    return (m * d - b * n) / det if asked == "A" else (a * n - m * c) / det


def solve_value(q: Printed):
    if plain_text(q.stem[-1:]).startswith("What is \\("):
        return _solve_constant(q)
    if plain_text(q.stem[-1:]) != VALUE:
        raise ValueError("a question this does not know")
    low, high, body = _DEFINITE.fullmatch(q.stem[0]["tex"]).groups()
    expr = mathread.read_expr(body)
    start = mathread.read_expr(low)()
    end = mpmath.inf if high == r"\infty" else mathread.read_expr(high)()
    with mpmath.workdps(30):
        truth = mpmath.quad(lambda x: expr(x=x), [start, end])
    right = []
    for name, content in q.options:
        (tex,) = formulas(content)
        if abs(mathread.read_expr(tex)() - truth) < mpmath.mpf("1e-9") * max(1, abs(truth)):
            right.append(name)
    return right


TEMPLATES = [
    Template(
        key="t1",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_form,
        solve=solve_form,
        est_seconds={"easy": 70, "medium": 100, "hard": 130},
        author=AUTHOR,
    ),
    Template(
        key="t2",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_value,
        solve=solve_value,
        est_seconds={"easy": 60, "medium": 110, "hard": 130},
        author=AUTHOR,
    ),
]


def _constant_over(q) -> mpmath.mpf:
    """The constant over x - 1, from the fraction itself close to 1."""
    said = re.fullmatch(
        r"It is true that \\\((.*) = c \+ \\frac\{A\}\{x - 1\} \+ \\frac\{B\}\{x \+ 1\}\\\) for "
        r"constants \\\(c\\\), \\\(A\\\) and \\\(B\\\)\.",
        plain_text(q.stem[:1]),
    )
    whole = mathread.read_expr(said[1])
    with mpmath.workdps(40):
        step = mpmath.mpf(10) ** -12
        value = step * whole(x=1 + step)
    return mpmath.nint(value * 10**6) / 10**6


def _log_of_k(q) -> mpmath.mpf:
    said = re.fullmatch(r"It is true that \\\((.*) = \\ln k\\\)\.", plain_text(q.stem[:1]))
    return mpmath.nint(mpmath.exp(mathread.read_integral(said[1])) * 10**9) / 10**9


def _chosen(q) -> str:
    """The one option whose derivative is the integrand."""
    (name,) = solve_antiderivative(Printed(q.stem, None, list(q.options.items()), None))
    return name


def _form_of_the_graph(q) -> str:
    """The option whose bottoms are 0 at the dashed lines."""
    _, _ = deep.drawn_points(SKILL, q.stem[0])
    raw = (_CONTENT / SKILL / q.stem[0]["src"]).read_text()
    poles = sorted(int(at) for at in re.findall(r'class="dashed-x" data-at="(-?\d+)"', raw))

    def same(text):
        bottoms = re.findall(r"\\frac\{[AB]\}\{x ([+-]) (\d+)\}", text)
        return sorted(int(n) if sign == "-" else -int(n) for sign, n in bottoms) == poles

    return deep.pick(q, same)


def _pole_from_residue(q) -> mpmath.mpf:
    (top,) = deep.shown(q, r"\\frac\{(\d+)\}\{x\^\{2\} - a\^\{2\}\}")
    (value,) = deep.shown(q, r"A = ([\d.]+)")

    def near(a):
        return int(top) / (a**2 * (1 + mpmath.mpf("1e-12")) ** 2 - a**2) * a * mpmath.mpf("1e-12")

    return mpmath.nint(mpmath.findroot(lambda a: near(a) - mpmath.mpf(value), 5) * 1000) / 1000


def _given_ratio(q) -> mpmath.mpf:
    """k from the two constants, each found at two points."""
    (five,) = deep.shown(q, r"\\frac\{kx \+ (\d+)\}\{\(x - 1\)\(x \+ 2\)\}")
    (ratio,) = deep.shown(q, r"B = (\d+)A")

    def constants(k):
        def f(x):
            return (k * x + int(five)) / ((x - 1) * (x + 2))

        rows = [[mpmath.mpf(1) / (x - 1), mpmath.mpf(1) / (x + 2)] for x in (3, 5)]
        return mpmath.lu_solve(mpmath.matrix(rows), mpmath.matrix([f(3), f(5)]))

    def gap(k):
        a, b = constants(k)
        return b - int(ratio) * a

    return mpmath.nint(mpmath.findroot(gap, 1) * 10**6) / 10**6


def _from_two_values(q) -> mpmath.mpf:
    values = deep.table(q)["f(x)"]
    rows = [[1 / (x - 1), 1 / (x + 1)] for x in values]
    a, b = mpmath.lu_solve(mpmath.matrix(rows), mpmath.matrix(list(values.values())))
    low, high, _, _ = deep.integral(deep.tex(q)[-1])
    return deep.area(lambda x: a / (x - 1) + b / (x + 1), int(low), int(high))


def _upper_limit(q) -> mpmath.mpf:
    (printed,) = [t for t in deep.tex(q) if r"\int" in t]
    low, _, body, _ = deep.integral(printed)
    (value,) = deep.shown(q, r"= \\ln ([\d.]+)")
    bottom = re.fullmatch(r"\\frac\{1\}\{x\(x - (\d+)\)\}", body)

    def f(x):
        return 1 / (x * (x - int(bottom[1])))

    def gap(k):
        return mpmath.quad(f, [int(low), k]) - mpmath.log(mpmath.mpf(value))

    return mpmath.nint(mpmath.findroot(gap, 3) * 10**6) / 10**6


def _value_of_the_integral(q) -> mpmath.mpf:
    return deep.definite(deep.tex(q)[-1])


def _the_convergent_one(q) -> mpmath.mpf:
    (right,) = deep.shown(q, r"\\frac\{k\}\{x - 1\} - \\frac\{(\d+)\}\{x \+ 1\}")
    k = int(right)
    return mpmath.quad(lambda x: k / (x - 1) - k / (x + 1), [2, 10, mpmath.inf])


def _signs_of_the_constants(q) -> str:
    curves, _ = deep.drawn_points(SKILL, q.stem[0])
    left, middle, right = curves
    first = mpmath.sign(middle[0][1])
    second = mpmath.sign(right[0][1])

    def same(text):
        a, b = re.findall(r"[AB] ([<>]) 0", text)
        return (1 if a == ">" else -1) == first and (1 if b == ">" else -1) == second

    return deep.pick(q, same)


def _from_the_marked_point(q) -> mpmath.mpf:
    (curve,), _ = deep.drawn_points(SKILL, q.stem[0])
    c = [y * x * (x - 4) for x, y in curve]
    if max(c) - min(c) > 0.3:
        raise ValueError("the curve is not of this form")
    c = mpmath.nint(sum(c) / len(c))
    low, high, _, _ = deep.integral(deep.tex(q)[-1])
    return deep.area(lambda x: c / (x * (x - 4)), int(low), int(high))


CHECKS = {
    "s02": when_asked(r"What is \(A\)?", _constant_over),
    "s03": _chosen,
    "s04": when_asked(r"What is \(k\)?", _log_of_k),
    "s06": when_asked(
        r"Which form can \(f(x)\) have, for constants \(A\) and \(B\)?", _form_of_the_graph
    ),
    "s07": when_asked(
        r"What is \(a\)?",
        _pole_from_residue,
        r"For a number \(a > 0\), \(\frac{30}{x^{2} - a^{2}} = \frac{A}{x - a} + "
        r"\frac{B}{x + a}\), and \(A = 2.5\).",
    ),
    "s08": when_asked(
        r"What is \(k\)?",
        _given_ratio,
        r"\(\frac{kx + 5}{(x - 1)(x + 2)} = \frac{A}{x - 1} + \frac{B}{x + 2}\) "
        r"for a constant \(k\), and \(B = 3A\).",
    ),
    "s09": when_asked(
        r"What is \(\int_{2}^{3} f(x)\,dx\)? Give a decimal to three places.",
        _from_two_values,
        r"\(f(x) = \frac{A}{x - 1} + \frac{B}{x + 1}\), where \(A\) and \(B\) are "
        r"constants. The table gives two values.",
    ),
    "s10": when_asked(r"What is \(k\)?", _upper_limit),
    "s12": when_asked(
        r"What is \(\int_{0}^{\ln 3} \frac{e^{x}}{\left(e^{x} + 1\right)\left(e^{x} + "
        r"2\right)}\,dx\)? Give a decimal to three places.",
        _value_of_the_integral,
    ),
    "s13": when_asked(
        r"What is \(\int_{2}^{3} \frac{x^{3} + 2}{x^{2} - 1}\,dx\)? Give a decimal to three "
        "places.",
        _value_of_the_integral,
    ),
    "s14": when_asked("What is its value? Give a decimal to three places.", _the_convergent_one),
    "s15": when_asked(
        r"Which gives the signs of \(A\) and \(B\)?",
        _signs_of_the_constants,
        r"The graph shows \(f(x) = \frac{A}{x + 1} + \frac{B}{x - 2}\).",
    ),
    "s16": when_asked(
        r"What is \(\int_{5}^{8} f(x)\,dx\)? Give a decimal to three places.",
        _from_the_marked_point,
    ),
}
