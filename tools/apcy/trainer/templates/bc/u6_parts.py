r"""Variants for Calculus BC, ``bc-u6-parts``.

``t1`` has at each level one antiderivative that is chosen and one coefficient that is typed: x
times an exponential or a wave (easy), a power times ln x or arctan alone (medium), x squared
times an exponential or a wave (hard). ``t2`` takes a definite integral: values with e or pi
chosen (easy), two functions known from a table (medium, typed), x f'' from a table (hard,
typed) or a logarithm up to e (hard, chosen).

``draw`` applies the rule for parts. ``solve`` differentiates every option, integrates the printed
integral numerically, fits the printed terms to it for a coefficient, and for a table builds
functions that have its values.
"""

from __future__ import annotations

import re
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import (
    Draft,
    Printed,
    Template,
    formulas,
    math,
    paragraph,
    plain_text,
    table,
)
from apcy.trainer.templates.bc import _deep as deep
from apcy.trainer.templates.bc._shared import nonzero, work
from apcy.trainer.templates.bc._u6 import (
    INTEGRAL_IS,
    by_level,
    definite,
    joined,
    options,
    read_graph,
    scaled,
    solve_antiderivative,
    value_typed,
    when_asked,
)

SKILL = "bc-u6-parts"
AUTHOR = "sonnet-5.6"

SIGN = "parts-sign"
FACTOR = "lost-constant"
SPLIT = "product-rule"

VALUE = "What is the value of this integral?"


def _inner(k: Fraction) -> str:
    """kx as it is printed inside a function: 3x, x/2, -x."""
    return scaled(k, "x")


def _exp(k: Fraction) -> str:
    return f"e^{{{_inner(k)}}}"


def _wave(name: str, k: Fraction) -> str:
    if k.denominator == 1 and k == 1:
        return rf"\{name} x"
    return rf"\{name}\left({_inner(k)}\right)"


def _integral(body: str) -> str:
    return rf"\int {body}\,dx"


def _choose(tex: str, key: str, wrong: list, steps: str) -> Draft:
    return options(
        [math(tex, display=True), INTEGRAL_IS],
        key,
        wrong,
        "Its derivative is the integrand.",
        work(steps, rf"{tex} = {key}"),
    )


def _rate(rng: Random) -> Fraction:
    """A rate whose reciprocal is sometimes larger and sometimes smaller than 1, and whose
    reciprocal to any power is a finite decimal."""
    return Fraction(rng.choice((2, 4, 5, -2, -4, -5, Fraction(1, 2), Fraction(1, 4))))


def _three(rng: Random, step: int, over: Fraction, build, off: str = "") -> tuple:
    """(the stem's number, key, wrong). The stem's number is u, u times the step or u times its
    square, and the number in front of the answer is that over ``over``. Three options are right
    antiderivatives, or right values, for the three stem numbers, and the fourth slips a sign
    beside one of them. So the options do not show which number the stem has. The slip stands
    beside the key's number in one draw of four, so that the key is not the option with most in
    common with the others more often than chance."""
    u = rng.choice((1, 3, 5, 7))
    numbers = [u * step**n for n in range(3)]
    number = rng.choice(numbers)
    wrong = [
        (
            build(other / over, True),
            off or "A factor from one of the antiderivatives came in too often or too seldom.",
            FACTOR,
        )
        for other in numbers
        if other != number
    ]
    beside = number if rng.randrange(4) == 0 else rng.choice([n for n in numbers if n != number])
    slipped = build(beside / over, False)
    words = "Follow the minus of the rule through every term."
    if beside != number:
        words += " The constant in front is wrong too."
    wrong.append((slipped, words, SIGN))
    return number, build(number / over, True), wrong


def _turn(rng: Random) -> tuple:
    """A rate and the factor that it or its reciprocal is."""
    n = rng.choice((2, 3))
    return rng.choice((Fraction(n), Fraction(-n), Fraction(1, n))), n


def _lead(number: int) -> str:
    return {1: "", -1: "-"}.get(number, str(number))


def _plus(*terms: str) -> str:
    return joined(*terms) + " + C"


def _coefficient(tex: str, form: str, letter: str, key: Fraction, wrong: list) -> Draft:
    stem = [
        math(tex, display=True),
        paragraph(rf"An antiderivative is \({form}\) plus a constant."),
        paragraph(rf"What is \({letter}\)?"),
    ]
    return value_typed(
        stem,
        key,
        wrong,
        work("Use parts, then match the terms.", rf"{letter} = {mathwrite.number(key)}"),
        printed=tex,
    )


# -- t1 easy ----------------------------------------------------------------


def _x_exp(rng: Random) -> Draft:
    k, n = _turn(rng)

    def build(front: Fraction, fine: bool) -> str:
        second = -front / k if fine else front / k
        return _plus(scaled(front, "x" + _exp(k)), scaled(second, _exp(k)))

    c, key, wrong = _three(rng, n, k, build)
    body = f"{_lead(c)}x{_exp(k)}"
    return _choose(_integral(body), key, wrong, "Take u = x and dv the exponential.")


def _x_wave(rng: Random) -> Draft:
    k, c = abs(_rate(rng)), nonzero(rng, -6, 6)  # no test prints sin(-4x)
    name = rng.choice(("sin", "cos"))
    other = "cos" if name == "sin" else "sin"
    lead = -c / k if name == "sin" else c / k
    key = c / k**2
    wrong = [
        (-key, rf"Check the sign of the antiderivative of {name}.", SIGN),
        (c / k, "The second integration divides by the rate once more.", FACTOR),
        (lead, "This is the number on the other term.", SPLIT),
        (c * k**2, "Each antiderivative divides by the rate.", FACTOR),
    ]
    body = f"{'' if c == 1 else '-' if c == -1 else c}x {_wave(name, k)}"
    form = f"A x{_wave(other, k)} + B{_wave(name, k)}"
    return _coefficient(_integral(body), form, "B", key, wrong)


# -- t1 medium --------------------------------------------------------------


def _power_ln(rng: Random) -> Draft:
    n, c = rng.choice((1, 3, 4)), nonzero(rng, -12, 12)
    top = f"x^{{{n + 1}}}"
    key = Fraction(-c, (n + 1) ** 2)
    wrong = [
        (-key, "The second integral is subtracted.", SIGN),
        (Fraction(-c, n + 1), "The power left after parts is integrated too.", FACTOR),
        (Fraction(c, n + 1), "This is the number on the other term.", SPLIT),
        (
            Fraction(-c, n**2) if n > 1 else Fraction(-c),
            "Integrating raises the power by one.",
            FACTOR,
        ),
    ]
    power = "x" if n == 1 else f"x^{{{n}}}"
    body = f"{'' if c == 1 else '-' if c == -1 else c}{power} " + r"\ln x"
    return _coefficient(_integral(body), rf"A {top}\ln x + B {top}", "B", key, wrong)


def _inverse(rng: Random) -> Draft:
    """arctan(kx) alone: dv = dx, then a logarithm with its constant."""
    k, c = rng.choice((2, 4, 5)), nonzero(rng, -12, 12)
    key = Fraction(-c, 2 * k)
    wrong = [
        (-key, "The integral left after parts is subtracted.", SIGN),
        (
            Fraction(-c, 2 * k * k),
            "The derivative of arctan carries the rate as a chain factor.",
            FACTOR,
        ),
        (
            Fraction(-c, k),
            r"The derivative of the inside brings down a 2, which divides too.",
            FACTOR,
        ),
        (Fraction(-c * k, 2), rf"The logarithm's inside has \({k}^{{2}}\), which divides.", FACTOR),
    ]
    inside = rf"\arctan\left({k}x\right)"
    body = f"{'' if c == 1 else '-' if c == -1 else c}{inside}"
    form = rf"A x{inside} + B\ln\left(1 + {k * k}x^{{2}}\right)"
    return _coefficient(_integral(body), form, "B", key, wrong)


# -- t1 hard ----------------------------------------------------------------


def _square_exp(rng: Random) -> Draft:
    k, n = _turn(rng)

    def build(front: Fraction, fine: bool) -> str:
        middle = -2 * front / k if fine else 2 * front / k
        third = 2 * front / k**2
        inside = joined(
            scaled(front, "x^{2}"),
            scaled(middle, "x"),
            mathwrite.number(third),
        )
        return rf"{_exp(k)}\left({inside}\right) + C"

    c, key, wrong = _three(rng, n, k, build)
    body = f"{_lead(c)}x^{{2}}{_exp(k)}"
    return _choose(_integral(body), key, wrong, "Use parts twice.")


def _square_wave(rng: Random) -> Draft:
    k, c = abs(_rate(rng)), nonzero(rng, -5, 5)
    name = rng.choice(("sin", "cos"))
    other = "cos" if name == "sin" else "sin"
    key = (2 if name == "sin" else -2) * c / k**3
    wrong = [
        (-key, "Check the sign of the last antiderivative.", SIGN),
        (key / 2, "The second use of parts keeps the 2 from the square.", FACTOR),
        (key * k, "The third integration divides by the rate once more.", FACTOR),
        (2 * c / k**2, "This is the number on the middle term.", SPLIT),
    ]
    body = f"{'' if c == 1 else '-' if c == -1 else c}x^{{2}} {_wave(name, k)}"
    form = f"A x^{{2}}{_wave(other, k)} + B x{_wave(name, k)} + C{_wave(other, k)}"
    return _coefficient(_integral(body), form, "C", key, wrong)


# -- t2 easy ----------------------------------------------------------------


def _value_of(tex: str, key: str, wrong: list, words: str) -> Draft:
    return options(
        [math(tex, display=True), VALUE],
        key,
        wrong,
        "Parts, then the values at both limits.",
        work(words, rf"{tex} = {key}"),
    )


def _exp_value(rng: Random) -> Draft:
    n = rng.choice((2, 3))
    k = n * rng.choice((1, -1))

    def build(front: Fraction, fine: bool) -> str:
        first = scaled(front * (k - 1), f"e^{{{k}}}")
        return joined(first, mathwrite.number(front if fine else -front))

    c, key, wrong = _three(rng, n, Fraction(k * k), build)
    tex = definite(0, 1, f"{_lead(c)}xe^{{{k}x}}")
    return _value_of(tex, key, wrong, "Take u = x, then use both limits.")


def _wave_value(rng: Random) -> Draft:
    """x cos kx up to the first zero of the cosine: a part with pi and a part without."""
    k = rng.choice((2, 3, 4, 5))

    def build(front: Fraction, fine: bool) -> str:
        second = -front if fine else front
        return joined(scaled(front / 2, r"\pi"), mathwrite.number(second))

    c, key, wrong = _three(rng, k, Fraction(k * k), build)
    tex = definite(0, rf"\pi/{2 * k}", f"{_lead(c)}x " + rf"\cos\left({k}x\right)")
    return _value_of(tex, key, wrong, "Take u = x, then use both limits.")


# -- t2 medium and hard: tables ---------------------------------------------


def _ends(rng: Random) -> tuple:
    a = rng.randint(-2, 3)
    return a, a + rng.randint(1, 5)


def _table(a: int, b: int, rows: list) -> dict:
    return table(
        [r"\(x\)", rf"\({a}\)", rf"\({b}\)"],
        [[rf"\({name}(x)\)", rf"\({one}\)", rf"\({two}\)"] for name, one, two in rows],
    )


def _from_table(rng: Random, reverse: bool) -> Draft:
    a, b = _ends(rng)
    f0, f1, g0, g1 = (nonzero(rng, -6, 7) for _ in range(4))
    given = nonzero(rng, -15, 18)
    boundary = f1 * g1 - f0 * g0
    key = boundary - given
    known, wanted = ("f(x)g'(x)", "f'(x)g(x)") if reverse else ("f'(x)g(x)", "f(x)g'(x)")
    stem = [
        _table(a, b, [("f", f0, f1), ("g", g0, g1)]),
        paragraph(rf"Suppose that \({definite(a, b, known)} = {given}\)."),
        math(definite(a, b, wanted), display=True),
        paragraph(VALUE),
    ]
    wrong = [
        (boundary + given, "The known integral is subtracted.", SIGN),
        (given - boundary, "The two parts are the other way round.", SIGN),
        (f1 * g1 - given, rf"The product at {a} was not subtracted.", SIGN),
        (-given, "The product of f and g at the ends is missing.", SPLIT),
        (f1 * g1 + f0 * g0 - given, "The product at the lower limit is subtracted.", SIGN),
    ]
    return value_typed(
        stem,
        key,
        wrong,
        work(
            "Parts turns one integral into the product at the ends less the other.",
            rf"\left(({f1})({g1}) - ({f0})({g0})\right) - ({given}) = {key}",
        ),
        printed=f"{given} {a} {b}",
    )


def _known_product(rng: Random) -> Draft:
    return _from_table(rng, False)


def _other_product(rng: Random) -> Draft:
    return _from_table(rng, True)


def _x_derivative(rng: Random) -> Draft:
    """x f'(x) from the values of f at the ends and the integral of f: one use of the formula."""
    a, b = _ends(rng)
    p, q = (nonzero(rng, -6, 7) for _ in range(2))
    given = nonzero(rng, -15, 18)
    ends = b * q - a * p
    key = ends - given
    stem = [
        paragraph(
            rf"The function \(f\) has a continuous derivative, with \(f({a}) = {p}\), "
            rf"\(f({b}) = {q}\) and \({definite(a, b, 'f(x)')} = {given}\)."
        ),
        math(definite(a, b, "x f'(x)"), display=True),
        paragraph(VALUE),
    ]
    wrong = [
        (ends + given, "The integral of f is subtracted.", SIGN),
        (given - ends, "The product at the ends comes first.", SIGN),
        (ends, "The integral of f is still to be subtracted.", SPLIT),
        (b * q - given, "The value of x f(x) at the lower limit was not subtracted.", SIGN),
        (q - p, "This is the integral of f' alone: the factor x was dropped.", SPLIT),
    ]
    return value_typed(
        stem,
        key,
        wrong,
        work(
            "Take u = x and dv = f'(x) dx.",
            r"\left[x f(x)\right] - \int f(x)\,dx",
            rf"(({b})({q}) - ({a})({p})) - ({given}) = {key}",
        ),
        printed=f"{a} {b} {p} {q} {given}",
    )


def _second_derivative(rng: Random) -> Draft:
    a, b = _ends(rng)
    f0, f1, d0, d1 = (nonzero(rng, -6, 7) for _ in range(4))
    key = (b * d1 - f1) - (a * d0 - f0)
    stem = [
        _table(a, b, [("f", f0, f1), ("f'", d0, d1)]),
        paragraph(r"The function \(f\) has a continuous second derivative."),
        math(definite(a, b, "x f''(x)"), display=True),
        paragraph(VALUE),
    ]
    wrong = [
        (b * d1 - a * d0, "The integral of f' is still to be subtracted.", SPLIT),
        ((b * d1 + f1) - (a * d0 + f0), "The integral of f' is subtracted.", SIGN),
        ((b * d1 - a * d0) - (d1 - d0), "The integral of f' is f, not f'.", SPLIT),
        (d1 - d0, "The factor x was dropped.", SPLIT),
    ]
    return value_typed(
        stem,
        key,
        wrong,
        work(
            "Take u = x and dv = f''(x) dx.",
            r"\left[x f'(x) - f(x)\right]",
            rf"(({b})({d1}) - ({f1})) - (({a})({d0}) - ({f0})) = {key}",
        ),
        printed=f"{a} {b}",
    )


def _log_value(rng: Random) -> Draft:
    n = rng.choice((1, 2, 3))
    power = f"e^{{{n + 1}}}"

    def build(front: Fraction, fine: bool) -> str:
        second = front if fine else -front
        return joined(scaled(front * n, power), mathwrite.number(second))

    c, key, wrong = _three(rng, n + 1, Fraction((n + 1) ** 2), build)
    x = "x" if n == 1 else f"x^{{{n}}}"
    tex = definite(1, "e", f"{_lead(c)}{x} " + r"\ln x")
    return _value_of(tex, key, wrong, r"Take u = \(\ln x\).")


T1 = {
    "easy": (_x_exp, _x_wave),
    "medium": (_power_ln, _inverse),
    "hard": (_square_exp, _square_wave),
}
T2 = {
    "easy": (_exp_value, _wave_value),
    "medium": (_known_product, _other_product, _x_derivative, _x_derivative),
    "hard": (_second_derivative, _log_value),
}


def draw_antiderivative(rng: Random, level: str) -> Draft:
    return by_level(rng, T1, level)


def draw_value(rng: Random, level: str) -> Draft:
    return by_level(rng, T2, level)


# -- solving ----------------------------------------------------------------

_DEFINITE = re.compile(r"\\int_\{(.*?)\}\^\{(.*?)\} (.*)\\,dx")


def _cells(cells: list) -> list:
    return [cell.removeprefix(r"\(").removesuffix(r"\)") for cell in cells]


def _cubic(a: int, b: int, values: list, slopes: list):
    """The cubic with these values and slopes at the two ends."""
    width = mpmath.mpf(b - a)

    def f(x):
        t = (x - a) / width
        return (
            values[0] * (1 - 3 * t**2 + 2 * t**3)
            + values[1] * (3 * t**2 - 2 * t**3)
            + slopes[0] * width * (t - 2 * t**2 + t**3)
            + slopes[1] * width * (t**3 - t**2)
        )

    return f


def _solve_table(q: Printed) -> mpmath.mpf:
    block = q.stem[0]
    a, b = (int(x) for x in _cells(block["columns"][1:]))
    rows = {_cells(row[:1])[0]: [int(v) for v in _cells(row[1:])] for row in block["rows"]}
    wanted = q.stem[2]["tex"]
    with mpmath.workdps(30):
        if "f''" in wanted:
            f = _cubic(a, b, rows["f(x)"], rows["f'(x)"])
            return mpmath.quad(lambda x: x * mpmath.diff(f, x, 2), [a, b])
        known = re.fullmatch(
            r"Suppose that \\\(\\int_\{.*?\}\^\{.*?\} (.*)\\,dx = (-?\d+)\\\)\.",
            plain_text(q.stem[1:2]),
        )
        given = int(known[2])

        def pair(bend):
            # f and g with the table's values; bend changes f inside only.
            def f(x):
                t = (x - a) / mpmath.mpf(b - a)
                return rows["f(x)"][0] * (1 - t) + rows["f(x)"][1] * t + bend * t * (1 - t)

            def g(x):
                t = (x - a) / mpmath.mpf(b - a)
                return rows["g(x)"][0] * (1 - t) + rows["g(x)"][1] * t + 7 * t**2 * (1 - t)

            product = {
                "f'(x)g(x)": lambda x: mpmath.diff(f, x) * g(x),
                "f(x)g'(x)": lambda x: f(x) * mpmath.diff(g, x),
            }
            return [
                mpmath.quad(product[name], [a, b])
                for name in (known[1], _DEFINITE.fullmatch(wanted)[3])
            ]

        start, one = pair(0), pair(1)
        if abs(one[0] - start[0]) < mpmath.mpf("1e-9"):
            raise ValueError("no choice of f changes the known integral")
        bend = (given - start[0]) / (one[0] - start[0])
        return pair(bend)[1]


def _solve_values(q: Printed) -> mpmath.mpf:
    """x f'(x), for the quadratic f that has the values and the integral stated."""
    said = re.fullmatch(
        r"The function \\\(f\\\) has a continuous derivative, with \\\(f\((-?\d+)\) = (-?\d+)\\\), "
        r"\\\(f\((-?\d+)\) = (-?\d+)\\\) and \\\(\\int_\{\1\}\^\{\3\} f\(x\)\\,dx = (-?\d+)\\\)\.",
        plain_text(q.stem[:1]),
    )
    a, p, b, value, given = (mpmath.mpf(n) for n in said.groups())
    if q.stem[1]["tex"] != rf"\int_{{{said[1]}}}^{{{said[3]}}} x f'(x)\,dx":
        raise ValueError("an integral this does not know")
    # f is the line through the two values, bent by a multiple of (x - a)(x - b).
    bend = ((p + value) * (b - a) / 2 - given) / ((b - a) ** 3 / 6)

    def f(x):
        line = p + (value - p) * (x - a) / (b - a)
        return line + bend * (x - a) * (x - b)

    return mpmath.quad(lambda x: x * mpmath.diff(f, x), [a, b])


def _solve_coefficient(q: Printed, letter: str) -> Fraction:
    """The integral from 1 to a few points, matched by the printed terms."""
    body = q.stem[0]["tex"].removeprefix(r"\int ").removesuffix(r"\,dx")
    form = re.fullmatch(
        r"An antiderivative is \\\((.*)\\\) plus a constant\.", plain_text(q.stem[1:2])
    )
    terms = re.split(r" \+ (?=[B-D])", form[1])
    names = [term[0] for term in terms]
    parts = [mathread.read_expr(term[1:].strip()) for term in terms]
    integrand = mathread.read_expr(body)
    with mpmath.workdps(40):
        start = mpmath.mpf(1)
        points = [start + mpmath.mpf(n) / 3 for n in (1, 2, 4)][: len(parts)]
        rows = mpmath.matrix([[part(x=x) - part(x=start) for part in parts] for x in points])
        values = mpmath.matrix(
            [mpmath.quad(lambda x: integrand(x=x), [start, end]) for end in points]
        )
        solved = mpmath.lu_solve(rows, values)
        return Fraction(mpmath.nstr(solved[names.index(letter)], 15)).limit_denominator(1000)


def solve_antiderivative_form(q: Printed):
    asked = re.fullmatch(r"What is \\\(([A-D])\\\)\?", plain_text(q.stem[-1:]))
    if asked:
        return _solve_coefficient(q, asked[1])
    return solve_antiderivative(q)


def solve_value(q: Printed):
    if plain_text(q.stem[-1:]) != VALUE:
        raise ValueError("a question this does not know")
    if q.stem[0]["type"] == "table":
        with mpmath.workdps(30):
            return mpmath.nint(_solve_table(q) * 10**6) / 10**6
    if q.stem[0]["type"] == "paragraph":
        with mpmath.workdps(30):
            return mpmath.nint(_solve_values(q) * 10**6) / 10**6
    low, high, body = _DEFINITE.fullmatch(q.stem[0]["tex"]).groups()
    expr = mathread.read_expr(body)
    with mpmath.workdps(30):
        truth = mpmath.quad(
            lambda x: expr(x=x),
            [mathread.read_expr(low)(), mathread.read_expr(high)()],
        )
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
        draw=draw_antiderivative,
        solve=solve_antiderivative_form,
        est_seconds={"easy": 80, "medium": 90, "hard": 130},
        author=AUTHOR,
    ),
    Template(
        key="t2",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_value,
        solve=solve_value,
        est_seconds={"easy": 100, "medium": 80, "hard": 110},
        author=AUTHOR,
    ),
]


def _from_moment(q) -> mpmath.mpf:
    """A polynomial with the two facts given, its x² term free, and then its integral."""
    said = re.fullmatch(
        r"The function \\\(f\\\) has a continuous derivative, \\\(f\((\d+)\) = (-?\d+)\\\), and "
        r"\\\(\\int_\{0\}\^\{(\d+)\} x f'\(x\)\\,dx = (-?\d+)\\\)\.",
        plain_text(q.stem[:1]),
    )
    end, value, top, moment = map(int, said.groups())
    if end != top:
        raise ValueError("the value is not given at the end of the interval")
    found = []
    for bend in (0, 7):
        # p + s x + bend x²: the moment fixes s, then the value at the end fixes p.
        slope = (moment - bend * mpmath.mpf(2) * end**3 / 3) * 2 / end**2
        start = value - slope * end - bend * end**2
        found.append(mpmath.quad(lambda x: start + slope * x + bend * x**2, [0, end]))
    if abs(found[0] - found[1]) > mpmath.mpf("1e-10"):
        raise ValueError("the facts do not settle the integral")
    return mpmath.nint(found[0] * 10**9) / 10**9


def _cycle(q) -> mpmath.mpf:
    said = re.fullmatch(
        r"What is \\\((.*)\\\)\? Give a decimal to three places\.", plain_text(q.stem)
    )
    return mathread.read_integral(said[1])


def _after_one_step(q) -> str:
    """Each option's first term, differentiated, less what it still integrates."""
    _, body = deep.tex(q)[1].split(r"\int ")
    wanted = deep.function(body.removesuffix(r"\,dx"))

    def same(text):
        sign = "+" if r" + \int" in text else "-"
        first, rest = text.split(rf" {sign} \int ")
        f, g = deep.function(first), deep.function(rest.removesuffix(r"\,dx"))
        s = 1 if sign == "+" else -1
        return all(abs(mpmath.diff(f, x) + s * g(x) - wanted(x)) < 1e-6 for x in (0.3, 0.9, 1.2))

    return deep.pick(q, same)


def _integral_of_line(q) -> mpmath.mpf:
    return deep.definite(deep.tex(q)[-1])


def _parts_twice(q) -> mpmath.mpf:
    """A cubic with the two end values and the given integral, then the asked integral."""
    values = deep.table(q)["f(x)"]
    (known,) = deep.shown(q, r"f\(x\)\\sin x\\,dx = (-?\d+)\\\)")
    a, b = values.values()

    def weight(x):
        return x * (mpmath.pi - x)

    def line(x):
        return a + (b - a) * x / mpmath.pi

    missing = int(known) - deep.area(lambda x: line(x) * mpmath.sin(x), 0, mpmath.pi)
    scale = missing / deep.area(lambda x: weight(x) * mpmath.sin(x), 0, mpmath.pi)

    def second(x):
        return -2 * scale

    return mpmath.nint(deep.area(lambda x: second(x) * mpmath.sin(x), 0, mpmath.pi) * 10**8) / 10**8


def _of_the_inverse(q) -> mpmath.mpf:
    f, xs = read_graph(SKILL, q.stem[0])
    low, high, _, _ = deep.integral(deep.tex(q)[-1])

    def inverse(y):
        a, b = xs[0], xs[-1]
        for _ in range(60):
            m = (a + b) / 2
            a, b = (m, b) if f(m) < y else (a, m)
        return a

    cuts = [f(x) for x in xs]
    return mpmath.nint(deep.area(inverse, int(low), int(high), cuts) * 10**8) / 10**8


def _exponential_times_sum(q) -> mpmath.mpf:
    """A straight f through the two values."""
    values = deep.table(q)["f(x)"]
    low, high, body, _ = deep.integral(deep.tex(q)[-1])
    if body != r"e^{x}\left(f(x) + f'(x)\right)":
        raise ValueError("another integrand")
    a, b = deep.number(low), deep.number(high)
    slope = (values[b] - values[a]) / (b - a)
    return deep.area(lambda x: mpmath.exp(x) * (values[a] + slope * (x - a) + slope), a, b)


def _antiderivatives_in_turn(q) -> mpmath.mpf:
    """p is read from its rows; F3 is the quintic with the values of F1, F2 and F3 at both ends."""
    values = deep.table(q)
    p0, p1, p2 = (values[name][0] for name in ("p(x)", "p'(x)", "p''(x)"))

    def p(x):
        return p0 + p1 * x + p2 * x**2 / 2

    if p(1) != values["p(x)"][1] or p1 + p2 != values["p'(x)"][1] or p2 != values["p''(x)"][1]:
        raise ValueError("the rows of p do not belong to one quadratic")
    rows, known = [], []
    for name, order in (("F_3(x)", 0), ("F_2(x)", 1), ("F_1(x)", 2)):
        for x in (0, 1):
            rows.append(
                [
                    mpmath.ff(k, order) * mpmath.mpf(x) ** (k - order) if k >= order else 0
                    for k in range(6)
                ]
            )
            known.append(values[name][x])
    quintic = mpmath.lu_solve(mpmath.matrix(rows), mpmath.matrix(known))

    def f(x):
        return sum(mpmath.ff(k, 3) * quintic[k] * x ** (k - 3) for k in range(3, 6))

    return mpmath.nint(deep.area(lambda x: p(x) * f(x), 0, 1) * 10**8) / 10**8


def _factor_behind_the_step(q) -> str:
    """g from the two sides of the step: x g is the derivative of uv less v."""
    right = q.stem[1]["tex"].split(" = ", 1)[1]
    product, left_over = right.split(r" - \int ")
    uv, v = deep.function(product), deep.function(left_over.removesuffix(r"\,dx"))
    points = [mpmath.mpf(n) / 7 for n in (2, 5, 11)]

    def fits(text):
        g = deep.function(text)
        return all(abs(x * g(x) - (mpmath.diff(uv, x) - v(x))) < 1e-8 for x in points)

    return deep.one([name for name, c in q.options.items() if fits(deep.option(c))])


CHECKS = {
    "s02": when_asked(r"What is \(\int_{0}^{2} f(x)\,dx\)?", _from_moment),
    "s03": _cycle,
    "s05": when_asked("Which of these is the result of that step?", _after_one_step),
    "s09": when_asked(r"What is \(g(x)\)?", _factor_behind_the_step),
    "s11": when_asked(
        r"What is \(\int_{0}^{1} x^{3} e^{x}\,dx\)? Give a decimal to three places.",
        _integral_of_line,
    ),
    "s12": when_asked(
        r"What is \(\int_{0}^{\pi} f''(x)\sin x\,dx\)?",
        _parts_twice,
        r"\(f''\) is continuous, \(\int_{0}^{\pi} f(x)\sin x\,dx = 9\), and \(f\) "
        r"takes these values.",
    ),
    "s13": when_asked(
        r"What is \(\int_{0}^{4} e^{\sqrt{x}}\,dx\)? Give a decimal to three places.",
        _integral_of_line,
    ),
    "s15": when_asked(
        r"What is \(\int_{1}^{e} \left(\ln x\right)^{2}\,dx\)? Give a decimal to three places.",
        _integral_of_line,
    ),
    "s16": when_asked(
        r"What is \(\int_{2}^{7} g(y)\,dy\)?",
        _of_the_inverse,
        r"The graph of \(f\) is shown, and \(g\) is the inverse of \(f\).",
    ),
    "s17": when_asked(
        r"What is \(\int_{0}^{2} e^{x}\left(f(x) + f'(x)\right)\,dx\)? Give a decimal to three "
        "places.",
        _exponential_times_sum,
    ),
    "s19": when_asked(r"What is \(\int_{0}^{1} p(x) f(x)\,dx\)?", _antiderivatives_in_turn),
}
