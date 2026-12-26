r"""Variants for Calculus BC, ``bc-u6-algebraic-prep``.

``t1`` chooses an antiderivative that needs a rewriting first: a fraction split over one term or a
square expanded (easy), long division by a linear bottom (medium), a completed square under an
arctangent (hard). ``t2`` takes the step itself: the exponent after a root is rewritten, typed
(easy), the method for an integral or the result of a division (medium), an arcsine after
completing the square or a fraction split between a logarithm and an arctangent (hard).

``draw`` writes each rewriting. ``solve`` compares values, differentiates options, and for the
method looks at the printed integrand's degrees, roots and derivative.
"""

from __future__ import annotations

import re
from fractions import Fraction
from math import gcd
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
    INTEGRAL_IS,
    by_level,
    joined,
    options,
    scaled,
    solve_antiderivative,
    two_by_two,
    value_typed,
    when_asked,
)

SKILL = "bc-u6-algebraic-prep"
AUTHOR = "sonnet-5.6"

ALGEBRA = "bad-algebra"
METHOD = "wrong-method"
CONSTANT = "lost-constant"

SAME = "Which of these is equal to it?"
STEP = "Which method is the one to start with?"
DIVIDED = "Which of these is equal to the integrand?"

SUBSTITUTION = "Substitution"
PARTS = "Integration by parts"
FRACTIONS = "Partial fractions"
DIVISION = "Long division"
SQUARE = "Completing the square"
METHODS = (SUBSTITUTION, PARTS, FRACTIONS, DIVISION, SQUARE)


def _ln(inside: str) -> str:
    return rf"\ln\left|{inside}\right|"


def _anti(tex: str, key: str, wrong: list, words: str) -> Draft:
    return options(
        [math(rf"\int {tex}\,dx", display=True), INTEGRAL_IS],
        key,
        wrong,
        "Its derivative is the integrand.",
        work(words, rf"\int {tex}\,dx = {key}"),
    )


# -- t1 easy ----------------------------------------------------------------


def _pair(rng: Random, factor: int, most: int = 2) -> tuple:
    """A right coefficient and a wrong one that differ by ``factor``. Either may be the larger,
    so the size of a coefficient says nothing."""
    small = nonzero(rng, -most, most)
    pair = [small, small * factor]
    rng.shuffle(pair)
    return pair[0], pair[1]


def _split_over_term(rng: Random) -> Draft:
    """(px^3 + qx^2 + r)/x, divided term by term."""
    high, wrong_high = _pair(rng, 3)
    low, wrong_low = _pair(rng, 2, most=3)
    r = nonzero(rng, -7, 7)
    top = mathwrite.polynomial({3: 3 * high, 2: 2 * low, 0: r})

    def form(first: int, second: int) -> str:
        return (
            joined(
                mathwrite.term(first, "x^{3}"),
                mathwrite.term(second, "x^{2}"),
                scaled(r, r"\ln\left|x\right|"),
            )
            + " + C"
        )

    key, wrong = two_by_two(
        form,
        (high, wrong_high, "The second power of x integrates to a third of the third.", ALGEBRA),
        (low, wrong_low, "The first power of x integrates to half of its square.", ALGEBRA),
    )
    return _anti(rf"\frac{{{top}}}{{x}}", key, wrong, "Divide each term by x first.")


def _expand_square(rng: Random) -> Draft:
    m, c = rng.choice((2, 3, 4, 5)), nonzero(rng, -6, 6)
    if abs(c) == 1:
        raise Reject("a factor of 1")
    inside = joined(f"x^{{{m}}}", str(c))
    tex = rf"\left({inside}\right)^{{2}}"

    def form(sign: int, twice: int) -> str:
        return (
            joined(
                scaled(Fraction(1, 2 * m + 1), f"x^{{{2 * m + 1}}}"),
                scaled(Fraction(sign * twice * c, m + 1), f"x^{{{m + 1}}}"),
                mathwrite.term(c * c, "x"),
            )
            + " + C"
        )

    key, wrong = two_by_two(
        form,
        (1, -1, "The middle term of a square has the sign of the number.", ALGEBRA),
        (
            2,
            rng.choice((1, 4)),
            "The square of a sum has twice the product in the middle.",
            ALGEBRA,
        ),
    )
    return _anti(tex, key, wrong, "Expand the square, then integrate term by term.")


# -- t1 medium --------------------------------------------------------------


def _log_term(front: int, d: int) -> str:
    return scaled(front, _ln(mathwrite.shift("x", -d)))


def _long_division(rng: Random) -> Draft:
    """(x^2 + bx + c)/(x + d)."""
    b, d, r = nonzero(rng, -8, 8), nonzero(rng, -5, 5), nonzero(rng, -12, 12)
    # (x + d)(x + q) + r
    q = b - d
    c = q * d + r
    other_q = b + d
    if not q or not other_q or abs(c) > 40:
        raise Reject("a term missing")
    tex = rf"\frac{{{mathwrite.polynomial({2: 1, 1: b, 0: c})}}}{{{mathwrite.shift('x', -d)}}}"

    def form(linear: int, rest: int) -> str:
        return (
            joined(scaled(Fraction(1, 2), "x^{2}"), mathwrite.term(linear, "x"), _log_term(rest, d))
            + " + C"
        )

    key, wrong = two_by_two(
        form,
        (q, other_q, "Multiply the quotient back to check its second term.", ALGEBRA),
        (r, -r, "Take the quotient times the bottom from the top, not the other way.", ALGEBRA),
    )
    return _anti(tex, key, wrong, "Divide first, then integrate the quotient and the remainder.")


def _linear_over_linear(rng: Random) -> Draft:
    """(ax + b)/(kx + d): a number plus a remainder over the bottom."""
    k, d = rng.choice((2, 3)), nonzero(rng, -5, 5)
    if gcd(k, d) > 1:
        raise Reject("a bottom with a common factor")
    whole, wrong_whole = _pair(rng, k)
    log, wrong_log = _pair(rng, k)
    a, r = whole * k, log * k
    b = whole * d + r
    if not b or abs(b) > 40:
        raise Reject("a term missing")
    bottom = mathwrite.linear(k, d)
    tex = rf"\frac{{{mathwrite.linear(a, b)}}}{{{bottom}}}"

    def form(first: int, second: int) -> str:
        return joined(mathwrite.term(first, "x"), scaled(second, _ln(bottom))) + " + C"

    key, wrong = two_by_two(
        form,
        (whole, wrong_whole, f"The quotient is {a} divided by {k}, once.", ALGEBRA),
        (log, wrong_log, f"The logarithm of {bottom} comes with 1/{k}, once.", CONSTANT),
    )
    return _anti(tex, key, wrong, "Write the top as a multiple of the bottom plus a remainder.")


# -- t1 hard ----------------------------------------------------------------


def _arctan(front: Fraction, inside: str, below: int) -> str:
    argument = inside if below == 1 else rf"\frac{{{inside}}}{{{below}}}"
    body = r"\arctan x" if argument == "x" else rf"\arctan\left({argument}\right)"
    return scaled(front, body) + " + C"


def _completed(rng: Random) -> Draft:
    h, m = nonzero(rng, -5, 5), rng.choice((2, 3, 4, 5))
    c = rng.randint(1, 12)
    bottom = mathwrite.polynomial({2: 1, 1: 2 * h, 0: h * h + m * m})
    tex = rf"\frac{{{c}}}{{{bottom}}}"
    size = Fraction(c, m)
    other = Fraction(c) if rng.random() < 0.5 else Fraction(c, m * m)
    key, wrong = two_by_two(
        lambda front, shift: _arctan(front, mathwrite.shift("x", -shift), m),
        (size, other, rf"The arctangent form brings \(\frac{{1}}{{{m}}}\).", CONSTANT),
        (h, -h, "Check the completed square by expanding it.", ALGEBRA),
    )
    return _anti(tex, key, wrong, "Complete the square, then use the arctangent form.")


def _stretched(rng: Random) -> Draft:
    """c over k^2 x^2 + m^2."""
    k, m = rng.sample((2, 3, 4, 5, 7), 2)
    if gcd(k, m) > 1:
        raise Reject("a fraction that cancels")
    size = Fraction(rng.choice((1, 2, 3, 4, 5, 6, 8, 10, 12)), rng.choice((1, k, m, k * m)))
    c = size * k * m
    if c.denominator != 1 or c > 60 or gcd(int(c), k * k, m * m) > 1:
        raise Reject("a fraction that cancels")
    tex = rf"\frac{{{c}}}{{{k * k}x^{{2}} + {m * m}}}"
    # One factor lost, or one taken twice: the wrong size is larger as often as smaller.
    other = size * rng.choice((k, m, Fraction(1, k), Fraction(1, m)))

    def form(front: Fraction, inside: tuple) -> str:
        top, below = inside
        return _arctan(front, mathwrite.term(top, "x"), below)

    key, wrong = two_by_two(
        form,
        (size, other, rf"Divide by {m} for the form and by {k} for the inside.", CONSTANT),
        (
            (k, m),
            (m, k),
            "The inside is the root of the x term over the root of the number.",
            ALGEBRA,
        ),
    )
    return _anti(tex, key, wrong, "Write the bottom as a square plus a square.")


# -- t2 easy ----------------------------------------------------------------

ROOTS = (
    (r"\sqrt{x}", Fraction(1, 2)),
    (r"\sqrt[4]{x}", Fraction(1, 4)),
    (r"x\sqrt{x}", Fraction(3, 2)),
)
ASKED = r"In the form \(x^{a} + cx^{b}\), what is \(a\)?"


def _exponent(tex: str, p: int, key: Fraction, wrong: list, words: str) -> Draft:
    return value_typed(
        [math(tex, display=True), paragraph(ASKED)],
        key,
        wrong,
        work(words, rf"a = {mathwrite.number(key)}"),
        printed=tex,
    )


def _root_quotient(rng: Random) -> Draft:
    p, c = rng.choice((2, 3, 4, 5, 6, 7)), nonzero(rng, -9, 9)
    root, r = rng.choice(ROOTS)
    if c == 1:
        raise Reject("two terms that cannot be told apart")
    top = joined(f"x^{{{p}}}", str(c))
    wrong = [
        (p + r, "Dividing powers subtracts the exponents.", ALGEBRA),
        (p / r, "The exponents are not divided.", ALGEBRA),
        (-r, "This is the exponent of the other term.", ALGEBRA),
        (Fraction(p), "The root divides this term too.", ALGEBRA),
    ]
    return _exponent(
        rf"\frac{{{top}}}{{{root}}}",
        p,
        p - r,
        wrong,
        "Write the root as a power of x and subtract the exponents.",
    )


def _root_product(rng: Random) -> Draft:
    p, c = rng.choice((2, 3, 4, 5, 6, 7)), nonzero(rng, -9, 9)
    root, r = rng.choice(ROOTS)
    if c == 1:
        raise Reject("two terms that cannot be told apart")
    inside = joined(f"x^{{{p}}}", str(c))
    wrong = [
        (p - r, "Multiplying powers adds the exponents.", ALGEBRA),
        (p * r, "The exponents are not multiplied.", ALGEBRA),
        (r, "This is the exponent of the other term.", ALGEBRA),
        (Fraction(p), "The root multiplies this term too.", ALGEBRA),
    ]
    return _exponent(
        rf"{root}\left({inside}\right)",
        p,
        p + r,
        wrong,
        "Write the root as a power of x and add the exponents.",
    )


# -- t2 medium --------------------------------------------------------------


def _integrand(rng: Random, method: str) -> str:
    """An integrand whose first step is ``method``."""
    if method == SUBSTITUTION:
        a, b = nonzero(rng, -6, 6), rng.randint(5, 20)
        kind = rng.choice(("log", "exp", "wave", "root"))
        if kind == "log":
            bottom = mathwrite.polynomial({2: 1, 1: 2 * a, 0: a * a + b})
            return rf"\frac{{{mathwrite.linear(2, 2 * a)}}}{{{bottom}}}"
        if kind == "exp":
            return rf"x e^{{x^{{2}} + {b}}}"
        if kind == "wave":
            return rf"x\cos\left(x^{{2}} + {b}\right)"
        return rf"\frac{{x}}{{\sqrt{{x^{{2}} + {b}}}}}"
    if method == PARTS:
        k = rng.choice((2, 3, 4, 5, 6))
        return rng.choice(
            (
                rf"x e^{{{k}x}}",
                rf"x\cos\left({k}x\right)",
                rf"x^{{{k}}}\ln x",
                rf"x\sin\left({k}x\right)",
            )
        )
    c = rng.randint(2, 9)
    if method == FRACTIONS:
        p, q = rng.sample(range(-6, 7), 2)
        if p + q == 0 or p * q == 0:
            raise Reject("an incomplete quadratic")
        return rf"\frac{{{c}}}{{{mathwrite.polynomial({2: 1, 1: -(p + q), 0: p * q})}}}"
    if method == DIVISION:
        a, d = nonzero(rng, -6, 6), nonzero(rng, -6, 6)
        return rf"\frac{{{mathwrite.polynomial({2: 1, 1: a, 0: c})}}}{{{mathwrite.shift('x', -d)}}}"
    h, m = nonzero(rng, -5, 5), rng.choice((2, 3, 4, 5))
    return rf"\frac{{{c}}}{{{mathwrite.polynomial({2: 1, 1: 2 * h, 0: h * h + m * m})}}}"


WHY = {
    SUBSTITUTION: "One part of the integrand is the derivative of another.",
    PARTS: "It is a product of two unrelated kinds of function.",
    FRACTIONS: "The bottom factors into different linear factors.",
    DIVISION: "The top has as high a degree as the bottom or higher.",
    SQUARE: "The bottom does not factor: it is a square plus a number.",
}


def _first_step(rng: Random) -> Draft:
    key = rng.choice(METHODS)
    tex = _integrand(rng, key)
    wrong = [
        (name, f"Look again. {WHY[key]}", METHOD)
        for name in rng.sample([name for name in METHODS if name != key], 3)
    ]
    return options(
        [math(rf"\int {tex}\,dx", display=True), STEP],
        key,
        wrong,
        WHY[key],
        [paragraph(WHY[key])],
        words=True,
    )


def _divided(rng: Random) -> Draft:
    """The result of a division, as the form to integrate."""
    b, d, r = nonzero(rng, -8, 8), nonzero(rng, -5, 5), nonzero(rng, -12, 12)
    q = b - d
    c = q * d + r
    other_q = b + d
    if not q or not other_q or abs(c) > 40:
        raise Reject("a term missing")
    bottom = mathwrite.shift("x", -d)
    tex = rf"\frac{{{mathwrite.polynomial({2: 1, 1: b, 0: c})}}}{{{bottom}}}"

    def form(second: int, rest: int) -> str:
        sign = "-" if rest < 0 else "+"
        return rf"{mathwrite.linear(1, second)} {sign} \frac{{{abs(rest)}}}{{{bottom}}}"

    key, wrong = two_by_two(
        form,
        (q, other_q, "Multiply the quotient back to check its second term.", ALGEBRA),
        (r, -r, "Take the quotient times the bottom from the top, not the other way.", ALGEBRA),
    )
    return options(
        [math(tex, display=True), paragraph(DIVIDED)],
        key,
        wrong,
        "Multiplying back gives the top.",
        work("Divide the top by the bottom.", rf"{tex} = {key}"),
    )


# -- t2 hard ----------------------------------------------------------------


def _arcsine(rng: Random) -> Draft:
    m = rng.choice((3, 4, 5, 6, 7))
    # Both centres must share part of their domains, to be told apart.
    h = nonzero(rng, 2 - m, m - 2)
    c, other = _pair(rng, m, most=3)
    c, other = abs(c), abs(other)
    inside = mathwrite.polynomial({2: -1, 1: 2 * h, 0: m * m - h * h})
    tex = rf"\frac{{{c}}}{{\sqrt{{{inside}}}}}"

    def form(front: Fraction, centre: int) -> str:
        return scaled(
            front, rf"\arcsin\left(\frac{{{mathwrite.shift('x', centre)}}}{{{m}}}\right)"
        ) + (" + C")

    key, wrong = two_by_two(
        form,
        (Fraction(c), Fraction(other), "The arcsine form has no factor in front.", CONSTANT),
        (h, -h, "Check the completed square by expanding it.", ALGEBRA),
    )
    return _anti(tex, key, wrong, "Complete the square under the root: a square is taken away.")


def _split_fraction(rng: Random) -> Draft:
    """(ax + b)/(x^2 + m^2): a logarithm and an arctangent."""
    m = rng.choice((2, 3))
    ln_size, ln_other = _pair(rng, 2, most=3)
    at_size, at_other = _pair(rng, m, most=2)
    a, b = 2 * ln_size, m * at_size
    tex = rf"\frac{{{mathwrite.linear(a, b)}}}{{x^{{2}} + {m * m}}}"

    def form(log: int, angle: int) -> str:
        return (
            joined(
                scaled(log, rf"\ln\left(x^{{2}} + {m * m}\right)"),
                scaled(angle, rf"\arctan\left(\frac{{x}}{{{m}}}\right)"),
            )
            + " + C"
        )

    key, wrong = two_by_two(
        form,
        (
            ln_size,
            ln_other,
            r"\(du = 2x\,dx\), so the logarithm has half of the factor of x.",
            CONSTANT,
        ),
        (at_size, at_other, rf"The arctangent form brings \(\frac{{1}}{{{m}}}\).", CONSTANT),
    )
    return _anti(tex, key, wrong, "Split the fraction into a part with x and a number.")


T1 = {
    "easy": (_split_over_term, _expand_square),
    "medium": (_long_division, _linear_over_linear),
    "hard": (_completed, _stretched),
}
T2 = {
    "easy": (_root_quotient, _root_product),
    "medium": (_first_step, _divided),
    "hard": (_arcsine, _split_fraction),
}


def draw_antiderivative(rng: Random, level: str) -> Draft:
    return by_level(rng, T1, level)


def draw_step(rng: Random, level: str) -> Draft:
    return by_level(rng, T2, level)


# -- solving ----------------------------------------------------------------

_POINTS = ("0.7", "1.9", "3.1", "7.3", "11.9")


def _method(tex: str) -> str:
    """Which method the printed integrand asks for, from its shape and its numbers."""
    integrand = mathread.read_expr(tex)

    def f(x):
        return integrand(x=x)

    found = re.fullmatch(r"\\frac\{(.*)\}\{(.*)\}", tex)
    if found and r"\sqrt" not in tex:
        top, bottom = mathread.read_expr(found[1]), mathread.read_expr(found[2])

        def value(part, x):
            return part(x=x) if part.variables else part()

        far = mpmath.mpf(10) ** 6
        degrees = [
            int(mpmath.nint(mpmath.log10(abs(value(part, 10 * far) / value(part, far)))))
            for part in (top, bottom)
        ]
        if degrees[0] >= degrees[1]:
            return DIVISION
        ratios = [
            value(top, x) / mathread.derivative(lambda t: value(bottom, t), x)
            for x in (mpmath.mpf("1.3"), mpmath.mpf("2.9"), mpmath.mpf("4.7"))
        ]
        if max(ratios) - min(ratios) < mpmath.mpf("1e-6"):
            return SUBSTITUTION
        low, at, high = (value(bottom, mpmath.mpf(x)) for x in (-1, 0, 1))
        second, first = (high + low) / 2 - at, (high - low) / 2
        return FRACTIONS if first**2 - 4 * second * at > 0 else SQUARE
    # A substitution of this shape has the square inside a function; in parts it stands outside.
    inside = re.search(r"(e\^\{|\\left\(|\\sqrt\{)x\^\{2\}", tex)
    return SUBSTITUTION if inside else PARTS


def _solve_exponent(tex: str) -> Fraction:
    """The larger of the two powers, read from how fast the integrand grows."""
    integrand = mathread.read_expr(tex)
    with mpmath.workdps(60):
        far = mpmath.mpf(10) ** 12
        ratio = integrand(x=100 * far) / integrand(x=far)
        return Fraction(int(mpmath.nint(4 * mpmath.log10(abs(ratio)) / 2)), 4)


def solve_step(q: Printed):
    question = plain_text(q.stem[-1:])
    if question.startswith("In the form"):
        return _solve_exponent(q.stem[0]["tex"])
    if question == INTEGRAL_IS:
        return solve_antiderivative(q)
    tex = q.stem[0]["tex"]
    if question == STEP:
        wanted = _method(tex.removeprefix(r"\int ").removesuffix(r"\,dx"))
        return [name for name, content in q.options if plain_text(content) == wanted]
    if question not in (SAME, DIVIDED):
        raise ValueError("a question this does not know")
    target = mathread.read_expr(tex)
    right = []
    for name, content in q.options:
        (body,) = formulas(content)
        option = mathread.read_expr(body)
        if all(
            abs(option(x=Fraction(x)) - target(x=Fraction(x)))
            < mpmath.mpf("1e-9") * max(1, abs(target(x=Fraction(x))))
            for x in _POINTS
        ):
            right.append(name)
    return right


TEMPLATES = [
    Template(
        key="t1",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_antiderivative,
        solve=solve_antiderivative,
        est_seconds={"easy": 70, "medium": 100, "hard": 110},
        author=AUTHOR,
    ),
    Template(
        key="t2",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_step,
        solve=solve_step,
        est_seconds={"easy": 40, "medium": 45, "hard": 120},
        author=AUTHOR,
    ),
]


def _true_equation(q) -> str:
    """The option whose two sides agree at several positive x."""
    right = []
    for name, content in q.options.items():
        left, other = (mathread.read_expr(side) for side in content[0]["tex"].split("="))
        if all(abs(left(x=x) - other(x=x)) < mpmath.mpf("1e-12") for x in (1, 2, 5, 9)):
            right.append(name)
    (name,) = right
    return name


def _over_a_root(q) -> mpmath.mpf:
    (tex,) = re.findall(r"\\\((.*)\\\)", plain_text(q.stem[-1:]))
    return mpmath.nint(mathread.read_integral(tex) * 10**9) / 10**9


def _multiple_of_pi(q) -> mpmath.mpf:
    said = re.fullmatch(
        r"It is true that \\\((.*) = k\\pi\\\) for a rational number \\\(k\\\)\.",
        plain_text(q.stem[:1]),
    )
    return mpmath.nint(mathread.read_integral(said[1]) / mpmath.pi * 10**9) / 10**9


def _by_quadrature(q) -> mpmath.mpf:
    low, high, body, _ = deep.integral(deep.tex(q)[-1])
    f = deep.function(body)
    a, z = deep.number(low), deep.number(high)
    # A removable gap at an end and a kink inside are stepped around.
    return mpmath.quad(f, [a, *(c for c in (mpmath.mpf(1),) if a < c < z), z])


def _form_of_the_graph(q) -> str:
    curves, _ = deep.drawn_points(SKILL, q.stem[0])
    points = [point for curve in curves for point in curve]

    def same(text):
        f = deep.function(text)
        return all(abs(f(mpmath.mpf(x)) - y) < 0.05 for x, y in points)

    return deep.pick(q, same)


def _square_of_the_line(q) -> mpmath.mpf:
    (curve,), _ = deep.drawn_points(SKILL, q.stem[0])
    (x0, y0), (x1, y1) = curve[0], curve[-1]
    y0, y1, x0, x1 = (mpmath.nint(mpmath.mpf(v) * 100) / 100 for v in (y0, y1, x0, x1))
    low, high, _, _ = deep.integral(deep.tex(q)[-1])
    return deep.area(lambda x: (y0 + (y1 - y0) * (x - x0) / (x1 - x0)) ** 2, int(low), int(high))


def _over_the_quadratic(q) -> mpmath.mpf:
    """The quadratic through three of the drawn points."""
    (curve,), _ = deep.drawn_points(SKILL, q.stem[0])
    chosen = [curve[0], curve[len(curve) // 2], curve[-1]]
    matrix = mpmath.matrix([[x**2, x, 1] for x, _ in chosen])
    a, b, c = (
        mpmath.nint(v) for v in mpmath.lu_solve(matrix, mpmath.matrix([y for _, y in chosen]))
    )
    (low,), (high,) = [(v,) for v in deep.shown(q, r"\\int_\{(\d+)\}\^\{(\d+)\}")]
    return mpmath.quad(lambda x: 1 / (a * x**2 + b * x + c), [int(low), int(high)])


def _printed_integral(q) -> mpmath.mpf:
    return deep.definite(deep.tex(q)[0])


CHECKS = {
    "s01": when_asked(r"Which of these equations is true for every \(x > 0\)?", _true_equation),
    "s03": when_asked(r"What is \(\int_{1}^{4} \frac{3x + 1}{\sqrt{x}}\,dx\)?", _over_a_root),
    "s04": when_asked(r"What is \(k\)?", _multiple_of_pi),
    "s05": when_asked(
        r"What is \(\int_{0}^{1} \frac{e^{2x} - 1}{e^{x} - 1}\,dx\)? Take the integrand's limit "
        "at 0 as its value there. Give a decimal to three places.",
        _by_quadrature,
    ),
    "s06": when_asked(
        r"Which form of \(f(x)\) is ready to integrate and matches the graph?", _form_of_the_graph
    ),
    "s07": when_asked(
        r"What is \(\int_{0}^{\pi/4} \tan^{2} x\,dx\)? Give a decimal to three places.",
        _by_quadrature,
    ),
    "s08": when_asked(
        r"What is \(\int_{0}^{1} \frac{\left(e^{x} + 1\right)^{2}}{e^{x}}\,dx\)? Give a decimal "
        "to three places.",
        _by_quadrature,
    ),
    "s09": when_asked(
        "What is the value of this integral? Give a decimal to three places.", _printed_integral
    ),
    "s10": when_asked(
        r"What is \(\int_{0}^{2} \frac{x^{3}}{x^{2} + 4}\,dx\)? Give a decimal to three places.",
        _by_quadrature,
    ),
    "s11": when_asked(
        r"What is \(\int_{\pi/3}^{\pi/2} \frac{1}{1 + \cos x}\,dx\)? "
        "Give a decimal to three places.",
        _by_quadrature,
    ),
    "s13": when_asked(
        r"What is \(\int_{0}^{3} \sqrt{x^{4} - 2x^{2} + 1}\,dx\)? Give a decimal to three places.",
        _by_quadrature,
    ),
    "s15": when_asked(r"What is \(\int_{0}^{3} \left(g(x)\right)^{2}\,dx\)?", _square_of_the_line),
    "s16": when_asked(
        r"What is \(\int_{1}^{3} \frac{dx}{q(x)}\)? Give a decimal to three places.",
        _over_the_quadratic,
    ),
}
