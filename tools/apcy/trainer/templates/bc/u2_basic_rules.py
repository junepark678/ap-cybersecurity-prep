"""The power, sum, exponential and logarithm rules: the templates of ``bc-u2-basic-rules``.

A typed slope is solved by a numeric derivative of the printed formula at the printed point, and a
missing constant from two such derivatives, since the slope is linear in it. A formula answer is
solved by comparing each option with the numeric derivative at positive points.

``_find_constant`` is marked hard and is medium at most: one derivative and one linear equation. A
blind solver found it easy. ``_rewrite`` is the hard form of its level.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from fractions import Fraction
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
from apcy.trainer.templates.bc._shared import (
    agree,
    drawn,
    frac,
    function_of_x,
    match,
    nonzero,
    sqrt,
    tidy,
    typed,
    unprinted,
    work,
)

SKILL = "bc-u2-basic-rules"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

EXPONENT = "exponent-slip"
CONSTANT = "constant-rule"
BASE = "wrong-rule-for-base"
REWRITE = "rewrite-first"

SLOPE_AT = r"What is \(f'({})\)?"
SLOPE_IS = r"For what value of \(k\) is \(f'({}) = {}\)?"
WHICH = r"Which of these is \(f'(x)\)?"


def _sum(*terms: str) -> str:
    """Printed terms joined with their own signs."""
    text = ""
    for term in terms:
        if not text:
            text = term
        elif term.startswith("-"):
            text += f" - {term[1:]}"
        else:
            text += f" + {term}"
    return text


def _times(coefficient: int, factor: str) -> str:
    return mathwrite.term(coefficient, factor)


# -- t1: a slope at a point ---------------------------------------------------


def _ask(formula: str, point: str, key, mistakes: list, explanation: list) -> Draft:
    return typed(
        [math(rf"f(x) = {tidy(formula)}", display=True), SLOPE_AT.format(point)],
        key,
        mistakes,
        explanation,
    )


def _negative_power(rng: Random) -> Draft:
    # At 4 the top is a multiple of 4^n, so that the slope has a small bottom.
    r, n = rng.choice(((1, 1), (1, 2), (1, 3), (2, 1), (2, 2)))
    a = r * r
    k = nonzero(rng, -9, 9) if a == 1 else rng.choice((-2, -1, 1, 2)) * a**n
    m = rng.choice((2, 4, 6, 8, -2, -4, -6))
    formula = _sum(
        ("-" if k < 0 else "") + frac(str(abs(k)), "x" if n == 1 else f"x^{{{n}}}"),
        _times(m, r"\sqrt{x}"),
    )
    first = Fraction(-n * k, a ** (n + 1))
    second = Fraction(m, 2 * r)
    key = first + second
    mistakes = [
        (
            -first + second,
            "A power in the bottom is a negative power: its derivative is negative.",
            EXPONENT,
        ),
        (
            first + Fraction(m, r),
            r"\(\sqrt{x} = x^{\frac{1}{2}}\), so its derivative has a \(\frac{1}{2}\).",
            EXPONENT,
        ),
        (
            Fraction(-n * k, a ** max(n - 1, 0)) + second,
            "Lowering a negative exponent by 1 moves it away from 0.",
            EXPONENT,
        ),
        (
            Fraction(k, a**n) + m * r,
            "That is the value of the function, not the derivative.",
            REWRITE,
        ),
    ]
    return _ask(
        formula,
        str(a),
        key,
        mistakes,
        work(
            "Write both terms as powers, then use the power rule.",
            rf"f'({a}) = {mathwrite.number(first)} {'+' if second > 0 else '-'} "
            rf"{mathwrite.number(abs(second))} = {mathwrite.number(key)}",
        ),
    )


def _polynomial(rng: Random) -> Draft:
    p, q = nonzero(rng, -5, 5), nonzero(rng, -7, 7)
    r, c = nonzero(rng, -9, 9), nonzero(rng, -9, 9)
    a = rng.choice((-3, -2, -1, 1, 2, 3))
    formula = mathwrite.polynomial({3: p, 2: q, 1: r, 0: c})
    key = 3 * p * a * a + 2 * q * a + r
    mistakes = [
        (key + c, "The derivative of a constant is 0.", CONSTANT),
        (p * a * a + q * a + r, "Each power also comes down in front.", EXPONENT),
        (
            p * a**3 + q * a * a + r * a + c,
            "That is the value of the function, not its slope.",
            REWRITE,
        ),
        (
            3 * p * a * a + 2 * q * a,
            "The derivative of the term in x is its coefficient.",
            CONSTANT,
        ),
        (3 * p * a**3 + 2 * q * a * a + r * a, "Each exponent goes down by 1.", EXPONENT),
    ]
    return _ask(
        formula,
        str(a),
        key,
        mistakes,
        work("Differentiate term by term.", rf"f'({a}) = {key}"),
    )


def _waves(rng: Random) -> Draft:
    p, q = nonzero(rng, -7, 7), nonzero(rng, -7, 7)
    r = nonzero(rng, -9, 9)
    point, sine, cosine = rng.choice((("0", 0, 1), (r"\pi", 0, -1), (r"\frac{\pi}{2}", 1, 0)))
    formula = _sum(_times(p, r"\sin x"), _times(q, r"\cos x"), _times(r, "x"))
    key = p * cosine - q * sine + r
    mistakes = [
        (p * cosine + q * sine + r, r"The derivative of \(\cos x\) is \(-\sin x\).", BASE),
        (-p * cosine + q * sine + r, "The signs of the two wave derivatives are swapped.", BASE),
        (p * sine + q * cosine + r, "The waves have not been differentiated.", BASE),
        (
            p * cosine - q * sine,
            r"The term in \(x\) has derivative equal to its coefficient.",
            CONSTANT,
        ),
    ]
    return _ask(
        formula,
        point,
        key,
        mistakes,
        work(
            r"\(\sin' = \cos\) and \(\cos' = -\sin\).",
            rf"f'(x) = {_sum(_times(p, r'\cos x'), _times(-q, r'\sin x'), str(r))}",
        ),
    )


def _exp_log(rng: Random) -> Draft:
    p, q = nonzero(rng, -7, 7), nonzero(rng, -7, 7)
    r = nonzero(rng, -9, 9)
    if rng.random() < 0.5:
        a = 0
        formula = _sum(_times(p, "e^{x}"), _times(q, "x^{2}"), _times(r, "x"))
        key = p + r
        mistakes = [
            (r, rf"\(e^{{0}} = 1\), so the first term has slope \({p}\).", BASE),
            (p + q + r, r"The derivative of \(x^{2}\) is \(2x\), which is 0 at 0.", EXPONENT),
            (p, r"The term in \(x\) has slope equal to its coefficient.", CONSTANT),
        ]
        derivative = _sum(_times(p, "e^{x}"), _times(2 * q, "x"), str(r))
    else:
        a = rng.choice((2, 3, 4, 5))
        formula = _sum(_times(p, r"\ln x"), _times(q, "x^{2}"), _times(r, "x"))
        key = Fraction(p, a) + 2 * q * a + r
        mistakes = [
            (p * a + 2 * q * a + r, r"The derivative of \(\ln x\) is \(\frac{1}{x}\).", BASE),
            (Fraction(p, a) + q * a + r, r"The derivative of \(x^{2}\) is \(2x\).", EXPONENT),
            (p + 2 * q * a + r, r"\(\frac{1}{x}\) is taken at the point too.", BASE),
            (
                Fraction(p, a) + 2 * q * a,
                r"The term in \(x\) has slope equal to its coefficient.",
                CONSTANT,
            ),
        ]
        derivative = _sum(
            ("-" if p < 0 else "") + frac(str(abs(p)), "x"), _times(2 * q, "x"), str(r)
        )
    return _ask(
        formula,
        str(a),
        key,
        mistakes,
        work("Differentiate term by term, then put in the point.", rf"f'(x) = {derivative}"),
    )


def _rewrite(rng: Random) -> Draft:
    """A quotient or product that is a sum of powers in disguise."""
    r = rng.choice((1, 2, 3))
    a = r * r
    c = nonzero(rng, -9, 9)
    k = rng.choice((1, 2, 3, 4))
    over = rng.random() < 0.5
    top = mathwrite.polynomial({2: k, 0: c})
    if over:
        # (kx^2 + c)/sqrt x = k x^(3/2) + c x^(-1/2)
        formula = frac(top, r"\sqrt{x}")
        key = Fraction(3 * k * r, 2) - Fraction(c, 2 * r**3)
        mistakes = [
            (
                Fraction(2 * k * a) / Fraction(1, 2 * r),
                "The derivative of a quotient is not the quotient of derivatives.",
                REWRITE,
            ),
            (
                Fraction(3 * k * r, 2) + Fraction(c, 2 * r**3),
                "The second term has a negative exponent.",
                EXPONENT,
            ),
            (
                Fraction(3 * k * r, 2),
                r"The constant over \(\sqrt{x}\) is not a constant.",
                CONSTANT,
            ),
            (
                Fraction(3 * k * r, 2) - Fraction(c, 2 * r),
                r"\(-\frac{1}{2} - 1 = -\frac{3}{2}\).",
                EXPONENT,
            ),
        ]
        rewritten = _sum(_times(k, r"x^{\frac{3}{2}}"), _times(c, r"x^{-\frac{1}{2}}"))
    else:
        formula = rf"\sqrt{{x}} ({top})"
        key = Fraction(5 * k * r**3, 2) + Fraction(c, 2 * r)
        mistakes = [
            (
                Fraction(2 * k * a, 2 * r),
                "The derivative of a product is not the product of derivatives.",
                REWRITE,
            ),
            (
                Fraction(5 * k * r**3, 2) - Fraction(c, 2 * r),
                "Check the sign of the second term.",
                EXPONENT,
            ),
            (
                Fraction(5 * k * r**3, 2),
                r"The constant times \(\sqrt{x}\) has a derivative too.",
                CONSTANT,
            ),
            (
                Fraction(5 * k * r, 2) + Fraction(c, 2 * r),
                r"\(\frac{5}{2} - 1 = \frac{3}{2}\).",
                EXPONENT,
            ),
        ]
        rewritten = _sum(_times(k, r"x^{\frac{5}{2}}"), _times(c, r"x^{\frac{1}{2}}"))
    if key.denominator > 8 or abs(key.numerator) > 200:
        raise Reject("a slope that is slow to type")
    return _ask(
        formula,
        str(a),
        key,
        mistakes,
        work(
            "Rewrite as a sum of powers, then use the power rule.",
            rf"f(x) = {rewritten}, \quad f'({a}) = {mathwrite.number(key)}",
        ),
    )


def _find_constant(rng: Random) -> Draft:
    a = rng.choice((1, 4, 9))
    r = {1: 1, 4: 2, 9: 3}[a]
    k = nonzero(rng, -9, 9)
    m = nonzero(rng, -12, 12)
    n = rng.choice((2, 3))
    q = nonzero(rng, -5, 5)
    slope = Fraction(k, 2 * r) + q * n * a ** (n - 1)
    if slope.denominator > 2:
        raise Reject("an awkward slope")
    formula = _sum(rf"k{sqrt('x')}", _times(q, f"x^{{{n}}}"), str(m))
    mistakes = [
        (
            Fraction(k, r),
            r"The derivative of \(k\sqrt{x}\) is \(\frac{k}{2\sqrt{x}}\): divide at the point.",
            EXPONENT,
        ),
        (
            (slope - q * n * a ** (n - 1)) * r,
            r"The derivative of \(\sqrt{x}\) has a \(\frac{1}{2}\).",
            EXPONENT,
        ),
        (
            (slope - q * n * a ** (n - 1) - m) * 2 * r,
            "The derivative of a constant is 0.",
            CONSTANT,
        ),
        (
            (slope - q * a**n) * 2 * r,
            "Differentiate the second term before you put in the point.",
            REWRITE,
        ),
    ]
    return typed(
        [
            math(rf"f(x) = {tidy(formula)}", display=True),
            SLOPE_IS.format(a, mathwrite.number(slope)),
        ],
        k,
        mistakes,
        work(
            "Differentiate, put in the point and solve for k.",
            _sum(rf"\frac{{k}}{{{2 * r}}}", str(q * n * a ** (n - 1)))
            + f" = {mathwrite.number(slope)}",
        ),
    )


# -- t2: which formula is the derivative --------------------------------------


def _square(first: tuple, second: tuple, build: Callable, why: str) -> Choices:
    """Four formulas from two decisions, each ``(right, wrong, feedback, trap)``."""
    options = []
    for i, one in enumerate(first[:2]):
        for j, other in enumerate(second[:2]):
            said, traps = [], []
            for wrong, decision in ((i, first), (j, second)):
                if wrong:
                    said.append(decision[2])
                    traps.append(decision[3])
            options.append(
                Option(
                    math(tidy(build(one, other))),
                    " ".join(said) or why,
                    not said,
                    (traps or [None])[0],
                )
            )
    values = [function_of_x(option.content["tex"]) for option in options]
    for i, one in enumerate(values):
        if any(agree(one, other, POSITIVE) for other in values[i + 1 :]):
            raise Reject("two options alike")
    return Choices(tuple(options))


def _formula(formula: str, answer: Choices, explanation: list) -> Draft:
    return Draft(
        stem=[math(rf"f(x) = {tidy(formula)}", display=True), paragraph(WHICH)],
        answer=answer,
        explanation=explanation,
        identity=formula,
    )


POSITIVE = (0.37, 0.81, 1.23, 1.9, 2.6, 3.4, 4.7, 5.3, 6.1, 7.7)


def _powers(rng: Random) -> Draft:
    p = nonzero(rng, -7, 7)
    n = rng.choice((3, 4, 5, 6, 7))
    q = rng.randint(2, 9)
    m = rng.choice((3, 4, 5, 6))
    formula = _sum(_times(p, f"x^{{{n}}}"), frac(str(q), f"x^{{{m}}}"))
    why = r"Each term by the power rule: \((x^{n})' = n x^{n - 1}\), also for negative \(n\)."

    def build(first: str, second: str) -> str:
        return _sum(first, second)

    answer = _square(
        (
            _times(p * n, f"x^{{{n - 1}}}"),
            _times(p * n, f"x^{{{n}}}"),
            "The exponent goes down by 1.",
            EXPONENT,
        ),
        (
            "-" + frac(str(q * m), f"x^{{{m + 1}}}"),
            "-" + frac(str(q * m), f"x^{{{m - 1}}}"),
            r"\(-m - 1\) is further from 0 than \(-m\).",
            EXPONENT,
        ),
        build,
        why,
    )
    derivative = build(_times(p * n, f"x^{{{n - 1}}}"), "-" + frac(str(q * m), f"x^{{{m + 1}}}"))
    return _formula(formula, answer, work(why, rf"f'(x) = {derivative}"))


def _constant_factor(rng: Random) -> Draft:
    """A number such as pi^2 is a constant, not a power of x."""
    n = rng.choice((3, 4, 5, 6))
    p = rng.choice((1, 2, 3, 4, 5))
    name = rng.choice((r"\pi", "e"))
    m = rng.choice((2, 3, 4))
    constant = f"{name}^{{{m}}}"
    formula = _sum(_times(p, f"x^{{{n}}}"), rf"{constant} x")
    why = rf"\({constant}\) is a number, so the derivative of \({constant} x\) is \({constant}\)."
    slipped = f"{m}{name}" if m == 2 else f"{m}{name}^{{{m - 1}}}"

    def build(first: str, second: str) -> str:
        return _sum(first, second)

    answer = _square(
        (
            _times(p * n, f"x^{{{n - 1}}}"),
            _times(p, f"x^{{{n - 1}}}"),
            "The exponent comes down in front.",
            EXPONENT,
        ),
        (constant, slipped, rf"\({name}\) is a constant: no power rule for it.", CONSTANT),
        build,
        why,
    )
    return _formula(
        formula, answer, work(why, rf"f'(x) = {build(_times(p * n, f'x^{{{n - 1}}}'), constant)}")
    )


def _base(rng: Random) -> Draft:
    b = rng.choice((2, 3, 5, 6, 7, 10))
    p, q = rng.choice((2, 3, 4, 5)), nonzero(rng, -7, 7)
    n = rng.choice((2, 3, 4))
    formula = _sum(rf"{p} \cdot {b}^{{x}}", _times(q, f"x^{{{n}}}"))
    why = rf"\(({b}^{{x}})' = {b}^{{x}} \ln {b}\): the variable is in the exponent."

    def build(first: str, second: str) -> str:
        return _sum(first, second)

    right = rf"{p} \cdot {b}^{{x}} \ln {b}"
    wrong = rf"{p} x \cdot {b}^{{x - 1}}"
    answer = _square(
        (right, wrong, "The power rule is for a variable base, not a variable exponent.", BASE),
        (
            _times(q * n, f"x^{{{n - 1}}}" if n > 2 else "x"),
            _times(q, f"x^{{{n - 1}}}" if n > 2 else "x"),
            "The exponent comes down in front.",
            EXPONENT,
        ),
        build,
        why,
    )
    return _formula(
        formula,
        answer,
        work(why, rf"f'(x) = {build(right, _times(q * n, f'x^{{{n - 1}}}' if n > 2 else 'x'))}"),
    )


def _log_base(rng: Random) -> Draft:
    b = rng.choice((2, 3, 5, 7, 10))
    p = rng.choice((2, 3, 4, 5, 6))
    q = nonzero(rng, -7, 7)
    formula = _sum(rf"{p}\log_{{{b}}} x", _times(q, "e^{x}"))
    why = rf"\((\log_{{{b}}} x)' = \frac{{1}}{{x \ln {b}}}\), and \((e^{{x}})' = e^{{x}}\)."

    def build(first: str, second: str) -> str:
        return _sum(first, second)

    right = frac(str(p), rf"x \ln {b}")
    wrong = frac(str(p), "x")
    answer = _square(
        (right, wrong, rf"A logarithm to base {b} brings \(\ln {b}\) into the bottom.", BASE),
        (_times(q, "e^{x}"), _times(q, "x e^{x - 1}"), r"\(e^{x}\) is its own derivative.", BASE),
        build,
        why,
    )
    return _formula(formula, answer, work(why, rf"f'(x) = {build(right, _times(q, 'e^{x}'))}"))


def _split(rng: Random) -> Draft:
    """A quotient to divide out before differentiating."""
    p, q = rng.choice((2, 3, 4, 5)), nonzero(rng, -9, 9)
    r = nonzero(rng, -9, 9)
    formula = frac(mathwrite.polynomial({4: p, 2: r, 0: q}), "x^{2}")
    why = "Divide each term of the top by the bottom, then use the power rule."

    def build(first: str, second: str) -> str:
        return _sum(first, second)

    right = _times(2 * p, "x")
    if rng.random() < 0.5:
        wrong = (_times(p, "x"), r"The exponent 2 comes down: \((x^{2})' = 2x\).", EXPONENT)
    else:
        wrong = (
            _times(2 * p, "x^{2}"),
            "The derivative of a quotient is not the quotient of derivatives: divide first.",
            REWRITE,
        )
    good = ("-" if q > 0 else "") + frac(str(abs(2 * q)), "x^{3}")
    bad = good[1:] if good.startswith("-") else "-" + good
    answer = _square(
        (right, *wrong),
        (good, bad, r"The term \(x^{-2}\) has derivative \(-2x^{-3}\): watch the sign.", EXPONENT),
        build,
        why,
    )
    rewritten = _sum(
        _times(p, "x^{2}"), str(r), ("-" if q < 0 else "") + frac(str(abs(q)), "x^{2}")
    )
    return _formula(
        formula,
        answer,
        work(why, rf"f(x) = {rewritten}, \quad f'(x) = {build(right, good)}"),
    )


def _lookalikes(rng: Random) -> Draft:
    """x to a constant beside a constant to the x."""
    name = rng.choice(("e", r"\pi"))
    other = rng.choice((2, 3, 4, 5))
    p = rng.choice((1, 2, 3, 4, 5, 6))
    power = rf"x^{{{name}}}"
    expo = rf"{other}^{{x}}"
    formula = _sum(_times(p, power), expo, f"{name}^{{{name}}}")
    why = (
        rf"\({power}\) is a power: \(({power})' = {name} x^{{{name} - 1}}\). \({expo}\) is an "
        rf"exponential. \({name}^{{{name}}}\) is a constant."
    )
    front = "" if p == 1 else str(p)
    right_power = rf"{front} {name} x^{{{name} - 1}}".strip()
    wrong_power = rf"{front} x^{{{name}}} \ln x".strip()
    right_expo = rf"{expo} \ln {other}"
    wrong_expo = rf"x \cdot {other}^{{x - 1}}"

    def build(first: str, second: str) -> str:
        return _sum(first, second)

    answer = _square(
        (right_power, wrong_power, "The exponent here is a constant: use the power rule.", BASE),
        (right_expo, wrong_expo, "The base here is a constant: use the exponential rule.", BASE),
        build,
        why,
    )
    return _formula(formula, answer, work(why, rf"f'(x) = {build(right_power, right_expo)}"))


# -- solvers ------------------------------------------------------------------


def _definition(q: Printed) -> str:
    return match(r"f\(x\) = (.*)", formulas([q.stem[0]])[0])[1]


def _solve_t1(q: Printed) -> mpmath.mpf:
    question = plain_text([q.stem[-1]])
    expr = mathread.read_expr(_definition(q))
    with mpmath.workdps(mathread.DPS):
        found = re.fullmatch(r"What is \\\(f'\((.*)\)\\\)\?", question)
        if found:
            a = mathread.read_expr(found[1])()
            value = mpmath.diff(lambda x: expr(x=x), a)
        else:
            found = match(r"For what value of \\\(k\\\) is \\\(f'\((\d+)\) = (.*)\\\)\?", question)
            a, wanted = int(found[1]), mathread.read_expr(found[2])()
            zero, one = (mpmath.diff(lambda x, k=k: expr(x=x, k=k), a) for k in (0, 1))
            value = (wanted - zero) / (one - zero)
        near = Fraction(float(value)).limit_denominator(1000)
        return mpmath.mpf(near.numerator) / near.denominator


def _solve_t2(q: Printed) -> list[str]:
    if plain_text([q.stem[-1]]) != WHICH:
        raise ValueError("a question this does not know")
    function = function_of_x(_definition(q))
    right = []
    with mpmath.workdps(mathread.DPS):
        for identifier, content in q.options:
            (block,) = content
            other = function_of_x(block["tex"])
            if all(
                mathread.close(mpmath.diff(function, x), other(x))
                for x in map(mpmath.mpf, POSITIVE)
            ):
                right.append(identifier)
    return right


FAMILIES = {
    "t1": {
        "easy": (_negative_power, _polynomial),
        "medium": (_waves, _exp_log),
        "hard": (_rewrite, _find_constant),
    },
    "t2": {
        "easy": (_powers, _constant_factor),
        "medium": (_base, _log_base),
        "hard": (_split, _lookalikes),
    },
}


def _draw_t1(rng: Random, level: str) -> Draft:
    return drawn([unprinted(family) for family in FAMILIES["t1"][level]], rng, level)


def _draw_t2(rng: Random, level: str) -> Draft:
    return drawn(FAMILIES["t2"][level], rng, level)


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        _draw_t1,
        _solve_t1,
        est_seconds={"easy": 40, "medium": 50, "hard": 90},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        _draw_t2,
        _solve_t2,
        est_seconds={"easy": 35, "medium": 45, "hard": 70},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ----------------------------


def _fraction(value: mpmath.mpf) -> str:
    return str(Fraction(float(value)).limit_denominator(1000))


def _s01(q) -> str:
    table = q.stem[1]
    rows = {row[0]: [int(cell) for cell in row[1:]] for row in table["rows"]}
    found = match(
        r"Let \\\(h\(x\) = (\d+) f\(x\) - k g\(x\) \+ x\^\{3\}\\\), where \\\(k\\\) is a "
        r"constant\. The graph of \\\(h\\\) has a horizontal tangent line at "
        r"\\\(x = (\d+)\\\)\. What is \\\(k\\\)\?",
        plain_text([q.stem[-1]]),
    )
    times, a = int(found[1]), found[2]
    _, df, _, dg = rows[a]
    with mpmath.workdps(mathread.DPS):
        power = mpmath.diff(lambda x: x**3, int(a))
        return _fraction((times * df + power) / dg)


def _s02(q) -> str:
    found = match(
        r"The graph of \\\(y = ax\^\{2\} \+ bx \+ (\d+)\\\) passes through the point "
        r"\\\(\((\d+), (\d+)\)\\\) and has slope (\d+) there\.",
        plain_text([q.stem[0]]),
    )
    c, x, y, slope = map(int, found.groups())
    with mpmath.workdps(mathread.DPS):

        def curve(a, b, t):
            return a * t * t + b * t + c

        rows, right = [], []
        for kind in ("value", "slope"):
            seen = [
                curve(a, b, x) if kind == "value" else mpmath.diff(lambda t: curve(a, b, t), x)  # noqa: B023
                for a, b in ((0, 0), (1, 0), (0, 1))
            ]
            rows.append([seen[1] - seen[0], seen[2] - seen[0]])
            right.append((y if kind == "value" else slope) - seen[0])
        a, _ = mpmath.lu_solve(mpmath.matrix(rows), mpmath.matrix(right))
        return _fraction(a)


def _s04(q) -> str:
    found = match(
        r"Which function has the greatest slope at \\\(x = (\d+)\\\)\?", plain_text([q.stem[-1]])
    )
    at = int(found[1])
    with mpmath.workdps(mathread.DPS):
        slopes = {}
        for identifier, content in q.options.items():
            (block,) = content
            function = function_of_x(match(r"\\\((.*)\\\)", block["text"])[1])
            slopes[identifier] = mpmath.diff(function, at)
    best, second = sorted(slopes, key=slopes.get, reverse=True)[:2]
    if mathread.close(slopes[best], slopes[second]):
        raise ValueError("two greatest slopes")
    return best


def _s05(q) -> str:
    found = match(
        r"Let \\\(f\(x\) = (.*)\\\), where \\\(a\\\) and \\\(b\\\) are constants\. The graph of "
        r"\\\(f\\\) has horizontal tangent lines at \\\(x = (\d+)\\\) and at \\\(x = (\d+)\\\)\.",
        plain_text([q.stem[0]]),
    )
    body, first, second = found[1], int(found[2]), int(found[3])
    match(r"At what other value .* horizontal tangent line\?", plain_text([q.stem[-1]]))
    expr = mathread.read_expr(body)
    with mpmath.workdps(mathread.DPS):

        def slope(x, a, b):
            return mpmath.diff(lambda t: expr(x=t, a=a, b=b), x)

        points = (first, second)
        base = [slope(x, 0, 0) for x in points]
        matrix = mpmath.matrix(
            [[slope(x, 1, 0) - y, slope(x, 0, 1) - y] for x, y in zip(points, base)]
        )
        a, b = mpmath.lu_solve(matrix, mpmath.matrix([-y for y in base]))
        others = []
        for start in (-10, -5, -2, 0, 5, 10):
            root = mpmath.findroot(lambda x, a=a, b=b: slope(x, a, b), start)
            if all(abs(root - x) > mpmath.mpf("0.001") for x in (*points, *others)):
                others.append(root)
        (only,) = others
        return _fraction(only)


CHECKS = {"s01": _s01, "s02": _s02, "s04": _s04, "s05": _s05}
