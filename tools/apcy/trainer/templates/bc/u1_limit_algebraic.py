r"""Unit 1 limits of expressions: removable, one-sided, unbounded and at infinity.

``t1`` asks for a finite limit, typed: cancelling and limits at infinity (easy); a conjugate, a
fraction in a fraction, and cubes or two quadratics (medium); and a root as x goes to either
infinity, a conjugate with a factor, or a constant that makes the limit exist (hard).

``t2`` asks which of four statements describes a limit that may be unbounded or missing: a
piecewise function at its joint or a quotient on one side (easy); absolute values, a quotient whose
bottom goes to 0 and degrees at infinity (medium); and the same after a factor is cancelled (hard).

``draw`` works each key out by algebra: the factors, the conjugate, the leading terms. The solvers
read only the printed formula and approach the point numerically, from each side, at up to 200
digits. A numeric approach proves no limit. It relies on what these formulas are: quotients of
polynomials, roots and absolute values, which near a point and far out are monotone, so samples
that agree to 24 digits or keep growing show what the function does. It would not see a slow
oscillation, and no formula here has one.
"""

from __future__ import annotations

import re
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import (
    Choices,
    Draft,
    Numeric,
    Option,
    Printed,
    Reject,
    Template,
    formulas,
    math,
    paragraph,
    plain_text,
)

SKILL = "bc-u1-limit-algebraic"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

VALUE = "What is the value of this limit?"
CONSTANT = (
    r"For one value of the constant \(k\) this limit is a finite number. With that \(k\), "
    "what is the limit?"
)
DESCRIBES = "Which of these describes this limit?"
DEFINED = r"The function \(f\) is defined by the formula below."
NO_SIDES = "It does not exist: the two sides disagree."
NO_VALUE = r"It does not exist: \(f({})\) does not match the values nearby."
INF, MINUS_INF = r"\infty", r"-\infty"


def _drawn(families, rng: Random, level: str) -> Draft:
    """One family, drawn until it gives a question, so that a fussy family keeps its share."""
    family = rng.choice(families)
    for _ in range(500):
        try:
            return family(rng)
        except Reject:
            continue
    raise Reject(f"{level}: {family} gives nothing")


def _nonzero(rng: Random, low: int, high: int) -> int:
    return rng.choice([n for n in range(low, high + 1) if n])


def _bracket(tex: str) -> str:
    return rf"\left({tex}\right)"


def _paren(value) -> str:
    """A number that stands after a sign or a factor."""
    text = mathwrite.number(value)
    return _bracket(text) if value < 0 else text


def _tidy(tex: str) -> str:
    if mathwrite.faults(tex):
        raise Reject("untidy")
    return tex


def _lim(target: str, body: str) -> str:
    return rf"\lim_{{x \to {target}}} {body}"


def _at(point: int, side: int = 0) -> str:
    return f"{point}" + ("" if not side else "^{+}" if side > 0 else "^{-}")


def _poly(*coefficients) -> str:
    """From the highest power down: _poly(1, -5, 6) is x^2 - 5x + 6."""
    top = len(coefficients) - 1
    return mathwrite.polynomial({top - i: c for i, c in enumerate(coefficients)})


def _roots(a: int, b: int) -> str:
    """(x - a)(x - b), multiplied out."""
    return _poly(1, -(a + b), a * b)


def _factor(a: int) -> str:
    """x - a, bracketed unless it is just x."""
    return _bracket(mathwrite.shift("x", a)) if a else "x"


def _frac(top: str, bottom: str) -> str:
    return rf"\frac{{{top}}}{{{bottom}}}"


def _sqrt(tex: str) -> str:
    return rf"\sqrt{{{tex}}}"


def _abs(tex: str) -> str:
    return rf"\left|{tex}\right|"


def _terminates(value: Fraction) -> bool:
    rest = value.denominator
    for factor in (2, 5):
        while rest % factor == 0:
            rest //= factor
    return rest == 1


def _typed(tex: str, key, mistakes, explanation: list, question: str = VALUE) -> Draft:
    """A typed finite limit. A key with no exact decimal takes a small tolerance."""
    key = Fraction(key)
    near = distract.near(str(key), [(str(Fraction(v)), *rest) for v, *rest in mistakes])
    tolerance = None
    if not _terminates(key):
        tolerance = "0.001"
        if any(abs(Fraction(row.value) - key) <= Fraction(1, 100) for row in near):
            raise Reject("a slip too near the key")
    return Draft(
        stem=[math(_tidy(tex), display=True), paragraph(question)],
        answer=Numeric(str(key), near, tolerance=tolerance),
        explanation=explanation,
    )


def _say(text: str, *lines: str) -> list:
    return [paragraph(text), *(math(line, display=True) for line in lines)]


ZERO = "zero-over-zero"
SIGN = "lost-sign"
SIDE = "one-side"
COMPARE = "wrong-comparison"
NOT_ZERO = r"\(\frac{0}{0}\) is not a value, and it is not 0. Simplify first, then substitute."


# -- t1 easy ----------------------------------------------------------------


def _cancel(rng: Random) -> Draft:
    a, r = _nonzero(rng, -7, 7), _nonzero(rng, -9, 9)
    if r == a:
        raise Reject("a double root")
    top, bottom = _roots(a, r), mathwrite.shift("x", a)
    mistakes = [
        (0, NOT_ZERO, ZERO),
        (1, r"Both parts go to 0, but that does not make \(\frac{0}{0}\) equal to 1.", ZERO),
        (a + r, "A factor of the top has the wrong sign. Multiply your factors back out.", SIGN),
    ]
    return _typed(
        _lim(_at(a), _frac(top, bottom)),
        a - r,
        mistakes,
        _say(
            r"Substituting gives \(\frac{0}{0}\), so factor the top and cancel.",
            rf"{_frac(_factor(a) + _factor(r), bottom)} = {mathwrite.shift('x', r)}"
            rf" \quad (x \ne {a})",
            f"{a} - {_paren(r)} = {a - r}",
        ),
    )


def _equal_degrees(rng: Random) -> Draft:
    p, r = _nonzero(rng, -9, 9), rng.choice((1, 2, 4, 5))
    q, s = _nonzero(rng, -9, 9), _nonzero(rng, -9, 9)
    degree = rng.choice((1, 2, 3))
    top = mathwrite.polynomial({degree: p, 0: q})
    bottom = mathwrite.polynomial({degree: r, 0: s})
    target = rng.choice((r"\infty", r"\infty", r"-\infty"))
    key = Fraction(p, r)
    mistakes = [
        (
            0,
            "Top and bottom both grow, but at the same rate, so the quotient does not shrink.",
            COMPARE,
        ),
        (
            Fraction(q, s),
            "These are the constant terms. Far out, the highest powers decide.",
            COMPARE,
        ),
        (Fraction(r, p), "The quotient is upside down: the top's coefficient goes on top."),
    ]
    return _typed(
        _lim(target, _frac(top, bottom)),
        key,
        mistakes,
        _say(
            "The degrees are equal, so the leading coefficients decide.",
            rf"\frac{{{mathwrite.term(p, mathwrite.power('x', degree))}}}"
            rf"{{{mathwrite.term(r, mathwrite.power('x', degree))}}} = {mathwrite.number(key)}",
        ),
    )


def _lower_degree(rng: Random) -> Draft:
    p, r = _nonzero(rng, -9, 9), rng.choice((1, 2, 4, 5))
    q, s = _nonzero(rng, -9, 9), _nonzero(rng, -9, 9)
    low = rng.choice((0, 1, 2))
    high = low + rng.choice((1, 2))
    top = mathwrite.polynomial({low: p, 0: q}) if low else str(p)
    bottom = mathwrite.polynomial({high: r, 0: s})
    mistakes = [
        (
            Fraction(p, r),
            "The ratio of leading coefficients needs equal degrees. Here the bottom "
            "has the higher one.",
            COMPARE,
        ),
        (
            Fraction(q if low else p, s),
            "These are the constant terms. Far out, the highest powers decide.",
            COMPARE,
        ),
        (1, r"\(\frac{\infty}{\infty}\) is not 1. Compare how fast the two parts grow.", COMPARE),
    ]
    target = rng.choice((r"\infty", r"-\infty"))
    return _typed(
        _lim(target, _frac(top, bottom)),
        0,
        mistakes,
        _say(
            "The bottom has the higher degree, so it outgrows the top and the quotient goes to 0."
        ),
    )


# -- t1 medium --------------------------------------------------------------


def _conjugate(rng: Random) -> Draft:
    c, a = rng.choice((1, 2, 3, 4, 5)), _nonzero(rng, -6, 9)
    b = c * c - a
    if not b:
        raise Reject("nothing under the root but x")
    root = _sqrt(mathwrite.shift("x", -b))
    bottom = mathwrite.shift("x", a)
    flipped = rng.random() < 0.5
    top = f"{c} - {root}" if flipped else f"{root} - {c}"
    sign = -1 if flipped else 1
    key = Fraction(sign, 2 * c)
    mistakes = [
        (0, NOT_ZERO, ZERO),
        (
            -key,
            "The sign is reversed. Keep the order of the two terms when you use the conjugate.",
            SIGN,
        ),
        (
            Fraction(sign, c),
            rf"Only one root was counted. At \(x = {a}\) the conjugate is "
            rf"\({c} + {c}\).",
        ),
        (sign * 2 * c, "This is the reciprocal: the sum of the roots belongs in the bottom."),
    ]
    rng.shuffle(mistakes)
    conjugate = f"{c} + {root}" if flipped else f"{root} + {c}"
    lead = "-" if flipped else ""
    return _typed(
        _lim(_at(a), _frac(top, bottom)),
        key,
        mistakes,
        _say(
            r"Multiply top and bottom by the conjugate, then cancel \(" + bottom + r"\).",
            rf"{_frac(top, bottom)} \cdot {_frac(conjugate, conjugate)} = "
            rf"{lead}{_frac('1', root + ' + ' + str(c))}",
            rf"{lead}{_frac('1', f'{c} + {c}')} = {mathwrite.number(key)}",
        ),
    )


def _stacked(rng: Random) -> Draft:
    a = _nonzero(rng, -6, 7)
    s = rng.choice((-5, -4, -3, -2, 2, 3, 4, 5))
    b = s - a
    if not b:
        raise Reject("x alone")
    inner = mathwrite.shift("x", -b)
    bottom = mathwrite.shift("x", a)
    reciprocal = rf"\frac{{1}}{{{s}}}" if s > 0 else rf"\frac{{1}}{{{-s}}}"
    top = rf"\frac{{1}}{{{inner}}} " + ("- " if s > 0 else "+ ") + reciprocal
    key = Fraction(-1, s * s)
    mistakes = [
        (
            -key,
            rf"The sign is lost. \(\frac{{1}}{{{inner}}}\) falls as \(x\) grows, so this "
            "quotient is negative.",
            SIGN,
        ),
        (
            Fraction(-1, s),
            r"One factor of the common bottom is missing: the other also goes to "
            rf"\({s}\).",
        ),
        (0, NOT_ZERO, ZERO),
    ]
    return _typed(
        _lim(_at(a), _frac(top, bottom)),
        key,
        mistakes,
        _say(
            "Write the top as one fraction, then cancel.",
            rf"{top} = {_frac(f'-({bottom})' if s > 0 else bottom, f'{abs(s)}({inner})')}",
            rf"{_frac('-1' if s > 0 else '1', f'{abs(s)}({inner})')} \to "
            rf"{_frac('-1' if s > 0 else '1', f'{abs(s)} \\cdot {_paren(s)}')}"
            rf" = {mathwrite.number(key)}",
        ),
    )


def _two_quadratics(rng: Random) -> Draft:
    a, r, u = _nonzero(rng, -5, 6), _nonzero(rng, -7, 7), _nonzero(rng, -7, 7)
    if len({a, r, u}) < 3:
        raise Reject("repeated root")
    top, bottom = _roots(a, r), _roots(a, u)
    key = Fraction(a - r, a - u)
    mistakes = [
        (0, NOT_ZERO, ZERO),
        (1, r"The \(x^{2}\) terms do not decide at a point. That rule is for infinity.", COMPARE),
        (
            Fraction(r, u),
            "These are the constant terms over each other. Cancel the shared factor first.",
        ),
        (Fraction(a - u, a - r), "This is upside down."),
    ]
    rng.shuffle(mistakes)
    return _typed(
        _lim(_at(a), _frac(top, bottom)),
        key,
        mistakes,
        _say(
            r"Both parts are 0 at \(x = "
            + str(a)
            + r"\), so they share the factor \("
            + mathwrite.shift("x", a)
            + r"\).",
            rf"{_frac(_factor(a) + _factor(r), _factor(a) + _factor(u))} = "
            rf"{_frac(mathwrite.shift('x', r), mathwrite.shift('x', u))}",
            rf"{_frac(f'{a} - {_paren(r)}', f'{a} - {_paren(u)}')} = {mathwrite.number(key)}",
        ),
    )


def _cubes(rng: Random) -> Draft:
    a = rng.choice((-6, -5, -4, -3, -2, 2, 3, 4, 5, 6))
    top = mathwrite.polynomial({3: 1, 0: -(a**3)})
    bottom = mathwrite.polynomial({2: 1, 0: -a * a})
    key = Fraction(3 * a, 2)
    mistakes = [
        (0, NOT_ZERO, ZERO),
        (a, r"The difference of cubes has a middle term: \(x^{2} + ax + a^{2}\)."),
        (Fraction(a, 2), r"The middle term of this factor is added: \(x^{2} + ax + a^{2}\).", SIGN),
        (3 * a * a, "The bottom was cancelled but its other factor was left out."),
    ]
    rng.shuffle(mistakes)
    cubic = mathwrite.polynomial({2: 1, 1: a, 0: a * a})
    return _typed(
        _lim(_at(a), _frac(top, bottom)),
        key,
        mistakes,
        _say(
            r"Factor both parts and cancel \(" + mathwrite.shift("x", a) + r"\).",
            rf"{_frac(_factor(a) + _bracket(cubic), _factor(a) + _factor(-a))} = "
            rf"{_frac(cubic, mathwrite.shift('x', -a))}",
            rf"{_frac(str(3 * a * a), str(2 * a))} = {mathwrite.number(key)}",
        ),
    )


def _quadratics_or_cubes(rng: Random) -> Draft:
    return (_cubes if rng.random() < 0.35 else _two_quadratics)(rng)


# -- t1 hard ----------------------------------------------------------------


def _root_far(rng: Random) -> Draft:
    """A root against a polynomial as x goes to -infinity, or +infinity where noted."""
    r = rng.choice((2, 3, 4, 5))
    p = _nonzero(rng, -9, 9)
    q, s = _nonzero(rng, -7, 7), rng.randint(1, 12)
    shape = rng.choice(("linear", "linear", "flipped", "square"))
    if shape == "square":
        # x^2 and the root of x^4 keep their sign: no flip.
        top = mathwrite.polynomial({2: p, 0: q})
        bottom = _sqrt(mathwrite.polynomial({4: r * r, 0: s}))
        key, unit = Fraction(p, r), 1
    else:
        top = mathwrite.polynomial({1: p, 0: q})
        bottom = _sqrt(mathwrite.polynomial({2: r * r, 0: s}))
        key, unit = Fraction(-p, r), -1
    if shape == "flipped":
        top, bottom, key = bottom, top, Fraction(-r, p)
    body = _frac(top, bottom)
    flip_wrong = (
        -key,
        r"\(\sqrt{x^{2}}\) is \(|x|\), which is \(-x\) when \(x\) is negative."
        if unit < 0
        else r"\(x^{2}\) is positive at both ends, so no sign flips here.",
        SIGN,
    )
    if shape == "flipped":
        unrooted = (
            Fraction(-r * r, p),
            rf"The root of \({r * r}x^{{2}}\) is \({r}|x|\): "
            "take the root of the coefficient too.",
        )
    else:
        unrooted = (
            unit * Fraction(p, r * r),
            rf"The root of \({r * r}\) is needed: far out "
            "the root behaves like its leading term.",
            COMPARE,
        )
    mistakes = [
        flip_wrong,
        unrooted,
        (
            0,
            r"Top and bottom grow at the same rate here, so the quotient does not shrink.",
            COMPARE,
        ),
    ]
    like = r"|x| = -x" if unit < 0 else r"x^{2} \text{ is positive}"
    rootpart = mathwrite.term(r, "x^{2}") if shape == "square" else mathwrite.term(-r, "x")
    first = mathwrite.term(p, "x^{2}" if shape == "square" else "x")
    quotient = _frac(rootpart, first) if shape == "flipped" else _frac(first, rootpart)
    return _typed(
        _lim(MINUS_INF, body),
        key,
        mistakes,
        _say(
            r"Far to the left the root behaves like its leading term, and \(" + like + r"\).",
            rf"{quotient} = {mathwrite.number(key)}",
        ),
    )


def _root_gap(rng: Random) -> Draft:
    m = rng.choice((1, 2, 3, 5))
    b = _nonzero(rng, -12, 12)
    c = rng.choice((0, 1, 2, 5, 7))
    if abs(b) == 1 or b % m and not _terminates(Fraction(b, 2 * m)):
        raise Reject("awkward")
    inside = mathwrite.polynomial({2: m * m, 1: b, 0: c})
    root, line = _sqrt(inside), mathwrite.term(m, "x")
    flipped = rng.random() < 0.4
    sign = -1 if flipped else 1
    body = _bracket(f"{line} - {root}" if flipped else f"{root} - {line}")
    key = sign * Fraction(b, 2 * m)
    mistakes = [
        (
            0,
            r"\(\infty - \infty\) is not 0. Multiply by the conjugate to see what is left.",
            COMPARE,
        ),
        (
            sign * Fraction(b, m),
            rf"The bottom is the root plus \({line}\), about "
            rf"\({mathwrite.term(2 * m, 'x')}\), so a 2 is missing.",
        ),
        (-key, "The sign is reversed. Keep the order of the two terms in the conjugate.", SIGN),
    ]
    if m > 1:
        mistakes.insert(
            2, (sign * Fraction(b, 2), rf"The root behaves like \({line}\), not like \(x\).")
        )
    rng.shuffle(mistakes)
    top = mathwrite.polynomial({1: sign * b, 0: sign * c})
    return _typed(
        _lim(INF, body),
        key,
        mistakes,
        _say(
            "Multiply and divide by the conjugate. The squared terms cancel.",
            rf"{_frac(top, root + ' + ' + line)}",
            rf"{_frac(mathwrite.term(sign * b, 'x'), mathwrite.term(2 * m, 'x'))} = "
            rf"{mathwrite.number(key)}",
        ),
    )


def _conjugate_and_factor(rng: Random) -> Draft:
    a = rng.choice((-5, -3, -2, -1, 1, 2, 3, 5))
    c = rng.choice((1, 2, 3, 4, 5))
    b = c * c - a
    if not b or abs(4 * a * c) > 60:
        raise Reject("awkward")
    root = _sqrt(mathwrite.shift("x", -b))
    top = f"{root} - {c}"
    bottom = mathwrite.polynomial({2: 1, 0: -a * a})
    key = Fraction(1, 4 * a * c)
    mistakes = [
        (
            Fraction(1, 2 * c),
            rf"The bottom has a second factor, \({mathwrite.shift('x', -a)}\), "
            "which does not cancel.",
        ),
        (Fraction(1, 2 * a), "The conjugate stays in the bottom after you multiply by it."),
        (Fraction(1, 2 * a * c), rf"The conjugate is \({c} + {c}\) at this point, not \({c}\)."),
        (0, NOT_ZERO, ZERO),
    ]
    rng.shuffle(mistakes)
    conjugate = f"{root} + {c}"
    other = mathwrite.shift("x", -a)
    return _typed(
        _lim(_at(a), _frac(top, bottom)),
        key,
        mistakes,
        _say(
            r"Multiply by the conjugate and factor the bottom. Then \("
            + mathwrite.shift("x", a)
            + r"\) cancels.",
            _frac("1", _bracket(other) + _bracket(conjugate)),
            rf"{_frac('1', f'{_paren(2 * a)} \\cdot {2 * c}')} = {mathwrite.number(key)}",
        ),
    )


def _find_constant(rng: Random) -> Draft:
    a, r = _nonzero(rng, -5, 6), _nonzero(rng, -8, 8)
    if r in (a, -a):
        raise Reject("degenerate")
    k, m = -(a + r), a * r
    bottom = mathwrite.shift("x", a)
    if rng.random() < 0.5:  # the middle coefficient is unknown
        top = "x^{2} + kx " + ("+ " if m > 0 else "- ") + str(abs(m))
        middle = mathwrite.term(a, "k")
        middle = f"- {middle[1:]}" if middle.startswith("-") else f"+ {middle}"
        found = f"{a * a} {middle} {'+' if m > 0 else '-'} {abs(m)} = 0"
        constant = k
    else:  # the constant term is unknown
        top = mathwrite.polynomial({2: 1, 1: k}) + " + k"
        found = f"{a * a} {'+' if k * a > 0 else '-'} {abs(k * a)} + k = 0"
        constant = m
        if not k:
            raise Reject("no middle term")
    mistakes = [
        (constant, r"This is \(k\) itself. The question asks for the limit once \(k\) is known."),
        (a + r, "A factor of the top has the wrong sign. Multiply your factors back out.", SIGN),
        (0, NOT_ZERO, ZERO),
    ]
    return _typed(
        _lim(_at(a), _frac(top, bottom)),
        a - r,
        mistakes,
        _say(
            r"The bottom goes to 0, so a finite limit needs the top to be 0 at \(x = "
            + str(a)
            + r"\) too.",
            rf"{found} \quad \Rightarrow \quad k = {constant}",
            rf"{_frac(_factor(a) + _factor(r), bottom)} = {mathwrite.shift('x', r)} \to {a - r}",
        ),
        question=CONSTANT,
    )


_EASY = (_cancel, _cancel, _equal_degrees, _lower_degree)
_MEDIUM = (_conjugate, _stacked, _quadratics_or_cubes)
_HARD = (_root_far, _root_gap, _conjugate_and_factor, _find_constant)


def _draw_finite(rng: Random, level: str) -> Draft:
    families = {"easy": _EASY, "medium": _MEDIUM, "hard": _HARD}[level]
    return _drawn(families, rng, level)


# -- t2: which statement describes the limit --------------------------------


def _says(tex: str) -> dict:
    """One statement. In words: a bare -\\infty would be compared with the numbers as a formula."""
    return paragraph(rf"It equals \({tex}\).")


def _number_option(value) -> dict:
    return _says(mathwrite.number(value))


def _infinite_option(sign: int) -> dict:
    return _says(INF if sign > 0 else MINUS_INF)


def _choice(tex_blocks: list, options: list, explanation: list, identity: str) -> Draft:
    contents = [str(content) for content, *_ in options]
    if len(set(contents)) != 4:
        raise Reject("two options alike")
    return Draft(
        stem=[*tex_blocks, paragraph(DESCRIBES)],
        answer=Choices(tuple(Option(content, fb, key, trap) for content, fb, key, trap in options)),
        explanation=explanation,
        identity=identity,
    )


def _piecewise_tex(a: int, left: str, middle: int, right: str) -> str:
    return (
        rf"f(x) = \begin{{cases}} {left} & x < {a} \\ {middle} & x = {a} \\ "
        rf"{right} & x > {a} \end{{cases}}"
    )


def _piece(rng: Random, a: int, value: int) -> str:
    """A line or a small parabola that takes ``value`` at a."""
    if rng.random() < 0.5:
        m = rng.choice((-3, -2, -1, 2, 3))
        return mathwrite.linear(m, value - m * a)
    q = value - a * a
    return mathwrite.polynomial({2: 1, 0: q})


def _piecewise(rng: Random, two_sided: bool) -> Draft:
    a = _nonzero(rng, -3, 4)
    left_value = rng.randint(-6, 9)
    agree = two_sided and rng.random() < 0.65
    right_value = left_value if agree else rng.randint(-6, 9)
    middle = rng.randint(-6, 9)
    if middle in (left_value, right_value) or (not agree and right_value == left_value):
        raise Reject("values coincide")
    left, right = _piece(rng, a, left_value), _piece(rng, a, right_value)
    if left == right:
        raise Reject("one formula only")
    rule = _piecewise_tex(a, left, middle, right)
    for tex in (left, right):
        _tidy(tex)
    value_fb = rf"This is \(f({a})\), the value at the point. A limit uses only the values near it."
    no_value = paragraph(NO_VALUE.format(a))
    no_sides = paragraph(NO_SIDES)
    if not two_sided:
        side = rng.choice((-1, 1))
        key, other = (left_value, right_value) if side < 0 else (right_value, left_value)
        piece = left if side < 0 else right
        relation = "<" if side < 0 else ">"
        rel = "less" if side < 0 else "greater"
        options = [
            (
                _number_option(key),
                rf"For \(x {relation} {a}\) the values come from the "
                rf"matching piece, which approaches \({key}\).",
                True,
                None,
            ),
            (_number_option(other), "This comes from the piece on the other side.", False, SIDE),
            (_number_option(middle), value_fb, False, SIDE),
            (
                no_sides,
                "Only one side is asked for, so the other side does not matter.",
                False,
                SIDE,
            ),
        ]
        body = _lim(_at(a, side), "f(x)")
        explanation = _say(
            rf"Only \(x\) {rel} than \({a}\) counts, so use that piece and take \(x\) to \({a}\).",
            rf"{_lim(_at(a, side), '(' + piece + ')')} = {key}",
        )
    else:
        body = _lim(_at(a), "f(x)")
        if agree:
            options = [
                (_number_option(left_value), "Both sides approach this value.", True, None),
                (_number_option(middle), value_fb, False, SIDE),
                (
                    no_sides,
                    rf"Both pieces approach \({left_value}\) at \({a}\), so the sides "
                    "agree.",
                    False,
                    SIDE,
                ),
                (no_value, r"A limit does not depend on the value at the point.", False, SIDE),
            ]
            explanation = _say(
                rf"Both pieces approach \({left_value}\). The value \(f({a}) = {middle}\) does "
                "not matter.",
            )
        else:
            shown = rng.choice((left_value, right_value))
            options = [
                (
                    no_sides,
                    rf"The left piece approaches \({left_value}\) and the right piece "
                    rf"\({right_value}\), so no single number fits.",
                    True,
                    None,
                ),
                (
                    _number_option(shown),
                    "This is what one side approaches. The other side approaches something else.",
                    False,
                    SIDE,
                ),
                (_number_option(middle), value_fb, False, SIDE),
                (
                    no_value,
                    r"The value at the point is not the reason: compare the two sides.",
                    False,
                    SIDE,
                ),
            ]
            explanation = _say(
                rf"From the left the values approach \({left_value}\), from the right "
                rf"\({right_value}\). The two differ, so there is no limit.",
            )
    stem = [paragraph(DEFINED), math(rule, display=True), math(body, display=True)]
    return _choice(stem, options, explanation, rule + body)


def _one_sided_piece(rng: Random) -> Draft:
    return _piecewise(rng, False)


def _joint(rng: Random) -> Draft:
    return _piecewise(rng, True)


def _sign_of(value: int) -> str:
    return "positive" if value > 0 else "negative"


def _quotient_side(rng: Random) -> Draft:
    """A quotient whose bottom goes to 0, from one side. In a third the top goes to 0 too."""
    if rng.random() < 0.34:
        return _removable_side(rng)
    a = _nonzero(rng, -6, 7)
    p = rng.choice((1, 2, 3, 4, 5))
    b = _nonzero(rng, -9, 9)
    top_at = p * a + b
    if not top_at:
        raise Reject("removable")
    side = rng.choice((-1, 1))
    body = _frac(mathwrite.linear(p, b), mathwrite.shift("x", a))
    tex = _lim(_at(a, side), _tidy(body))
    sign = (1 if top_at > 0 else -1) * side
    reason = (
        rf"The top approaches \({top_at}\), which is {_sign_of(top_at)}, and the bottom is a "
        rf"small {_sign_of(side)} number."
    )
    options = [
        (_infinite_option(sign), reason, True, None),
        (
            _infinite_option(-sign),
            "The sign of the bottom on this side was read the wrong way.",
            False,
            SIGN,
        ),
        (
            _number_option(0),
            "A top that stays away from 0 over a bottom that goes to 0 grows without bound.",
            False,
            ZERO,
        ),
        (
            _number_option(p),
            "This is the ratio of the leading coefficients, the limit at infinity, not at a point.",
            False,
            COMPARE,
        ),
    ]
    return _choice(
        [math(tex, display=True)],
        options,
        _say(reason + " So the quotient grows without bound, with the sign of top times bottom."),
        tex,
    )


def _removable_side(rng: Random) -> Draft:
    a, r = _nonzero(rng, -6, 7), _nonzero(rng, -8, 8)
    if a == r or not a - r:
        raise Reject("double root")
    side = rng.choice((-1, 1))
    bottom = mathwrite.shift("x", a)
    tex = _lim(_at(a, side), _tidy(_frac(_roots(a, r), bottom)))
    why = (
        rf"The top is 0 at \(x = {a}\) too. Cancel \({bottom}\), and what is left approaches "
        rf"\({a - r}\)."
    )
    blind = "A bottom that goes to 0 does not settle it: here the top goes to 0 as well."
    options = [
        (_number_option(a - r), why, True, None),
        (_infinite_option(1), blind, False, ZERO),
        (_infinite_option(-1), blind, False, ZERO),
        (_number_option(0), r"\(\frac{0}{0}\) is not a value, and it is not 0.", False, ZERO),
    ]
    return _choice([math(tex, display=True)], options, _say(why), tex)


def _absolute(rng: Random) -> Draft:
    """Absolute values: a corner under the point, or one somewhere else."""
    a = _nonzero(rng, -6, 6)
    shape = rng.choice(("corner", "corner", "squares", "away"))
    side = rng.choice((-1, 1, 0))
    if shape == "away":
        c = a + rng.choice((-5, -4, -3, -2, 2, 3, 4, 5))
        k = rng.choice((1, 2, 3, 4, 5))
        inner = mathwrite.shift("x", c)
        top = mathwrite.term(k, _abs(inner))
        bottom = inner
        value = k if a > c else -k
        side = 0
        scale = k
        reason = (
            rf"Near \(x = {a}\) the inside \({inner}\) is {_sign_of(a - c)}, so the quotient is "
            rf"\({value}\) on both sides."
        )
    elif shape == "corner":
        k = rng.choice((1, 2, 3, 4, 5, 6))
        inner = mathwrite.shift("x", a)
        top, bottom = mathwrite.term(k, _abs(inner)), inner
        if rng.random() < 0.5:
            top, bottom = mathwrite.term(k, inner), _abs(inner)
        scale = k
        value = scale * side
        reason = (
            rf"Left of \({a}\), \(|{inner}| = -({inner})\), so the quotient is \({-k}\). "
            rf"Right of \({a}\) it is \({k}\)."
        )
    else:
        inner = mathwrite.shift("x", a)
        squares = mathwrite.polynomial({2: 1, 0: -a * a})
        if rng.random() < 0.5:
            top, bottom = squares, _abs(inner)
        else:
            top, bottom = _abs(squares), inner
        scale = 2 * abs(a)
        value = side * (2 * a if top == squares else 2 * abs(a))
        right_side = 2 * a if top == squares else 2 * abs(a)
        reason = (
            rf"The absolute value changes sign at \({a}\). After cancelling \({inner}\), the "
            rf"quotient approaches \({-right_side}\) from the left and \({right_side}\) from the "
            "right."
        )
    tex = _lim(_at(a, side), _tidy(_frac(top, bottom)))
    differ = shape != "away" and not side
    keys = {}
    if differ:
        keys["none"] = True
    else:
        keys[value] = True
    options = []
    for candidate in (scale, -scale, 0):
        right = not differ and candidate == value
        if right:
            why = reason
            trap = None
        elif candidate == 0 and shape == "away":
            why = rf"Near \(x = {a}\) the quotient stays at \({value}\). It does not come near 0."
            trap = None
        elif candidate == 0:
            why = r"At the point the quotient is \(\frac{0}{0}\), which is not the value 0."
            trap = ZERO
        elif differ:
            why = "This is what one side approaches. The other side has the opposite sign."
            trap = SIDE
        else:
            why = "The absolute value was given the wrong sign."
            trap = SIGN
        options.append((_number_option(candidate), why, right, trap))
    if differ:
        options.append(
            (
                paragraph(NO_SIDES),
                "The quotient is one number on the left of the "
                "point and its negative on the right.",
                True,
                None,
            )
        )
    else:
        options.append(
            (
                paragraph(NO_SIDES),
                "Only one side is asked for."
                if side
                else "The absolute value has its corner "
                "elsewhere, so both sides of this point agree.",
                False,
                SIDE,
            )
        )
    if differ:
        explanation = _say(reason + " The two sides differ, so there is no limit.")
    else:
        explanation = _say(reason)
    return _choice([math(tex, display=True)], options, explanation, tex)


def _unbounded(rng: Random) -> Draft:
    a = _nonzero(rng, -6, 7)
    b = _nonzero(rng, -9, 9)
    shape = rng.choice(("odd", "even", "one"))
    top = mathwrite.linear(1, b)
    top_at = a + b
    if not top_at or b in (a, -a):
        raise Reject("removable")
    if shape == "even":
        bottom = _bracket(mathwrite.shift("x", a)) + "^{2}"
        side, sign = 0, 1 if top_at > 0 else -1
        lead = "The bottom is squared, so it is small and positive on both sides."
    elif shape == "odd":
        bottom = mathwrite.shift("x", a)
        side, sign = 0, None
        lead = "The bottom changes sign at the point, and the top does not."
    else:
        bottom = mathwrite.polynomial({2: 1, 0: -a * a})
        side = rng.choice((-1, 1))
        sign = (1 if top_at > 0 else -1) * side * (1 if a > 0 else -1)
        lead = (
            rf"The bottom is \({_factor(a)}{_factor(-a)}\), and on this side it is small and "
            f"{_sign_of(side * a)}."
        )
    tex = _lim(_at(a, side), _tidy(_frac(top, bottom)))
    head = rf"Near \(x = {a}\) the top is close to \({top_at}\), which is {_sign_of(top_at)}."
    options = []
    for candidate in (1, -1):
        right = sign == candidate
        if right:
            why, trap = f"{head} {lead}", None
        elif sign is None:
            why = "This is what happens from one side only. The other side goes the other way."
            trap = SIDE
        else:
            why = "The sign of the bottom was read the wrong way."
            trap = SIGN
        options.append((_infinite_option(candidate), why, right, trap))
    options.append(
        (
            _number_option(0),
            "A top that stays away from 0 over a bottom that goes to 0 grows without bound.",
            False,
            ZERO,
        )
    )
    if sign is None:
        options.append(
            (
                paragraph(NO_SIDES),
                "One side grows without bound upward and the other downward.",
                True,
                None,
            )
        )
        explanation = _say(f"{head} {lead} So the two sides go to opposite infinities.")
    else:
        why = (
            "Only one side is asked for."
            if side
            else "A squared bottom has the same sign on both sides, so they agree."
        )
        options.append((paragraph(NO_SIDES), why, False, SIDE))
        explanation = _say(f"{head} {lead} The quotient grows without bound with that sign.")
    return _choice([math(tex, display=True)], options, explanation, tex)


def _degrees(rng: Random) -> Draft:
    """Degrees at infinity, where the answer may be unbounded."""
    r = rng.choice((1, 2, 4, 5))
    p = _nonzero(rng, -9, 9)
    q, s = _nonzero(rng, -7, 7), _nonzero(rng, -7, 7)
    gap = rng.choice((1, 1, 1, -1, 0))
    low = rng.choice((1, 2))
    top_degree, bottom_degree = low + max(gap, 0), low + max(-gap, 0)
    top = mathwrite.polynomial({top_degree: p, 0: q})
    bottom = mathwrite.polynomial({bottom_degree: r, 0: s})
    target = rng.choice((r"\infty", r"-\infty"))
    ratio = Fraction(p, r)
    tex = _lim(target, _tidy(_frac(top, bottom)))
    end = -1 if target.startswith("-") else 1
    sign = (1 if p > 0 else -1) * (end if gap % 2 else 1)
    options = []
    if gap > 0:
        why = (
            rf"The quotient behaves like \({mathwrite.term(ratio, 'x')}\), and \(x\) goes to "
            rf"\({target}\)."
        )
        key = "inf"
    elif gap == 0:
        why = "The degrees are equal, so the leading coefficients decide."
        key = ratio
    else:
        why = "The bottom has the higher degree, so the quotient goes to 0."
        key = 0
    for candidate in (1, -1):
        right = key == "inf" and candidate == sign
        if right:
            fb, trap = why, None
        elif key == "inf":
            fb, trap = (
                "The sign was not carried through: check what x is doing and the sign of the "
                "leading coefficients.",
                SIGN,
            )
        else:
            fb, trap = (
                "The top does not outgrow the bottom, so the quotient stays bounded.",
                COMPARE,
            )
        options.append((_infinite_option(candidate), fb, right, trap))
    if key == ratio:
        options.append((_number_option(ratio), why, True, None))
    else:
        options.append(
            (
                _number_option(ratio),
                "The ratio of leading coefficients is the limit only when the degrees are equal.",
                False,
                COMPARE,
            )
        )
    options.append(
        (
            _number_option(0),
            why if key == 0 else r"\(\frac{\infty}{\infty}\) is not 0: compare the degrees.",
            key == 0,
            None if key == 0 else ZERO,
        )
    )
    return _choice([math(tex, display=True)], options, _say(why), tex)


def _cancel_then_unbounded(rng: Random) -> Draft:
    """A factor cancels and one is still left below."""
    a, r = _nonzero(rng, -5, 6), _nonzero(rng, -8, 8)
    if a == r:
        raise Reject("triple root")
    top = _roots(a, r)
    left_squared = rng.random() < 0.5
    if left_squared:
        bottom = _bracket(mathwrite.shift("x", a)) + "^{3}"
        side = 0
        sign = 1 if a - r > 0 else -1
        rest = _frac(mathwrite.shift("x", r), _bracket(mathwrite.shift("x", a)) + "^{2}")
        lead = "What is left has a squared bottom, positive on both sides."
    else:
        bottom = mathwrite.polynomial({2: 1, 1: -2 * a, 0: a * a})
        side = rng.choice((-1, 1, 0))
        sign = (1 if a - r > 0 else -1) * side if side else None
        rest = _frac(mathwrite.shift("x", r), mathwrite.shift("x", a))
        lead = "One factor cancels and one stays below, so the quotient is unbounded."
    tex = _lim(_at(a, side), _tidy(_frac(top, bottom)))
    value = a - r
    head = rf"The top is near \({value}\) after one factor is cancelled."
    options = []
    for candidate in (1, -1):
        right = sign == candidate
        if right:
            fb, trap = f"{head} {lead}", None
        elif sign is None:
            fb, trap = "This is what one side does. The other side goes the other way.", SIDE
        else:
            fb, trap = "The sign on this side was read the wrong way.", SIGN
        options.append((_infinite_option(candidate), fb, right, trap))
    if left_squared:
        fb = r"\(\frac{0}{0}\) is not a value, and it is not 0. Factor and cancel first."
        options.append((_number_option(0), fb, False, ZERO))
    else:
        fb = (
            rf"This cancels \({mathwrite.shift('x', a)}\) twice from the bottom and once from "
            "the top. It cancels once from each."
        )
        options.append((_number_option(value), fb, False, ZERO))
    if sign is None:
        fb = "One side goes up without bound and the other down."
        options.append((paragraph(NO_SIDES), fb, True, None))
    else:
        fb = (
            "Only one side is asked for."
            if side
            else "A squared bottom has the same sign on both sides, so they agree."
        )
        options.append((paragraph(NO_SIDES), fb, False, SIDE))
    below = mathwrite.shift("x", a)
    if sign is None:
        ending = (
            rf"\({below}\) changes sign at \({a}\), so the two sides go to opposite infinities."
        )
    else:
        kind = "positive" if left_squared or side > 0 else "negative"
        ending = (
            rf"The bottom left over is a small {kind} number, so the quotient goes to "
            rf"\({INF if sign > 0 else MINUS_INF}\)."
        )
    explanation = [
        paragraph("Factor the top and cancel one factor. " + lead),
        math(rf"{_frac(_factor(a) + _factor(r), bottom)} = {rest}", display=True),
        paragraph(f"{head} {ending}"),
    ]
    return _choice([math(tex, display=True)], options, explanation, tex)


def _cancel_under_bars(rng: Random) -> Draft:
    """A factor to cancel under an absolute value."""
    a = _nonzero(rng, -5, 6)
    inner = mathwrite.shift("x", a)
    shape = rng.choice(("plain", "plain", "square"))
    if shape == "square":
        top, bottom = mathwrite.polynomial({2: 1, 1: -2 * a, 0: a * a}), _abs(inner)
        side = rng.choice((0, 0, 1, -1))
        value, differ = 0, False
        scale = rng.choice((1, 2))
        lead = (
            rf"The top is \(\left({inner}\right)^{{2}}\), so the quotient is \(|{inner}|\), "
            "which goes to 0."
        )
    else:
        r = _nonzero(rng, -8, 8)
        if r == a:
            raise Reject("double root")
        scale = abs(a - r)
        side = rng.choice((-1, 1, 0))
        other = mathwrite.shift("x", r)
        if rng.random() < 0.5:
            top, bottom = _roots(a, r), _abs(inner)
            right_side = a - r
        else:
            top, bottom = _abs(_roots(a, r)), inner
            right_side = abs(a - r)
        value = right_side * side
        lead = (
            rf"The absolute value changes sign at \({a}\). With \({inner}\) cancelled, what is "
            rf"left of \({other}\) gives \({-right_side}\) from the left and "
            rf"\({right_side}\) from the right."
        )
        differ = not side
    tex = _lim(_at(a, side), _tidy(_frac(top, bottom)))
    options = []
    for candidate in (scale, -scale, 0):
        right = not differ and candidate == value
        if right:
            fb, trap = lead, None
        elif candidate == 0 and shape != "square":
            fb, trap = (
                r"The quotient is \(\frac{0}{0}\) at the point, which is not the value 0.",
                ZERO,
            )
        elif shape == "square":
            fb, trap = (
                "The top has one more factor than the bottom. After one cancels, what is left "
                "still goes to 0.",
                ZERO,
            )
        elif differ:
            fb, trap = (
                "This is what one side approaches. The other side has the opposite sign.",
                SIDE,
            )
        else:
            fb, trap = "The sign of the inside was read the wrong way on the side asked for.", SIGN
        options.append((_number_option(candidate), fb, right, trap))
    if differ:
        fb = "The quotient approaches two numbers that are opposites."
        options.append((paragraph(NO_SIDES), fb, True, None))
        explanation = _say(lead + " The two sides differ, so there is no limit.")
    else:
        fb = "Only one side is asked for." if side else "Both sides approach the same value here."
        options.append((paragraph(NO_SIDES), fb, False, SIDE))
        explanation = _say(lead)
    return _choice([math(tex, display=True)], options, explanation, tex)


_EASY_CHOICE = (_one_sided_piece, _joint, _quotient_side)
_MEDIUM_CHOICE = (_absolute, _unbounded, _degrees)
_HARD_CHOICE = (_cancel_then_unbounded, _cancel_under_bars)


def _draw_described(rng: Random, level: str) -> Draft:
    families = {"easy": _EASY_CHOICE, "medium": _MEDIUM_CHOICE, "hard": _HARD_CHOICE}[level]
    return _drawn(families, rng, level)


# -- solvers: from the print alone, by approaching numerically --------------

_LIMIT = re.compile(r"\\lim_\{x \\to (-?\\infty|-?\d+)(?:\^\{([+-])\})?\} (.*)", re.DOTALL)


def _read_limit(tex: str) -> tuple:
    found = _LIMIT.fullmatch(tex)
    if found is None:
        raise ValueError(f"not a limit this reads: {tex!r}")
    target, side, body = found.groups()
    target = (
        mpmath.inf if target == r"\infty" else -mpmath.inf if "infty" in target else int(target)
    )
    return target, {"+": 1, "-": -1, None: 0}[side], body


def _one_side(function, target, side: int):
    """("inf", sign) where the values keep growing, else ("value", number)."""
    with mpmath.workdps(120):
        if mpmath.isinf(target):
            sign = 1 if target > 0 else -1
            samples = [sign * mpmath.mpf(10) ** k for k in (20, 30, 40)]
        else:
            samples = [target + side * mpmath.mpf(10) ** -k for k in (20, 30, 40)]
        values = [function(x) for x in samples]
    signs = {mpmath.sign(value) for value in values}
    growing = all(abs(b) > 10**5 * abs(a) for a, b in zip(values, values[1:]))
    if growing and abs(values[-1]) > 10**15 and len(signs) == 1:
        return "inf", int(signs.pop())
    return "value", mathread.limit(function, target, side)


def _behaviour(function, target, side: int):
    """The limit: ("value", v), ("inf", sign) or ("none",) where the sides disagree."""
    if mpmath.isinf(target) or side:
        return _one_side(function, target, side)
    below, above = _one_side(function, target, -1), _one_side(function, target, 1)
    if below[0] != above[0]:
        return ("none",)
    if below[0] == "inf":
        return below if below[1] == above[1] else ("none",)
    return below if mathread.close(below[1], above[1]) else ("none",)


def _function_of_x(body: str, extra: dict | None = None):
    expr = mathread.read_expr(body)

    def function(x):
        return expr(x=x, **(extra or {}))

    return function


def _split_fraction(body: str) -> str:
    """The numerator of a printed fraction."""
    if not body.startswith(r"\frac{"):
        raise ValueError("expected a fraction")
    depth = 0
    for i in range(len(r"\frac"), len(body)):
        depth += {"{": 1, "}": -1}.get(body[i], 0)
        if depth == 0:
            return body[len(r"\frac{") : i]
    raise ValueError("braces do not close")


def _solve_finite(q: Printed) -> mpmath.mpf:
    (tex,) = formulas(q.stem[:-1])
    question = plain_text([q.stem[-1]])
    target, side, body = _read_limit(tex)
    if side:
        raise ValueError("this asks only two-sided limits")
    extra = {}
    if question == CONSTANT:
        top = mathread.read_expr(_split_fraction(body))
        at_zero, at_one = top(x=target, k=0), top(x=target, k=1)
        k = -at_zero / (at_one - at_zero)
        if not mathread.close(top(x=target, k=k), 0):
            raise ValueError("no constant makes the top vanish")
        extra["k"] = k
    elif question != VALUE:
        raise ValueError("a question this does not know")
    kind, *value = _behaviour(_function_of_x(body, extra), target, 0)
    if kind != "value":
        raise ValueError("no finite limit")
    return value[0]


def _solve_described(q: Printed) -> list[str]:
    if plain_text([q.stem[-1]]) != DESCRIBES:
        raise ValueError("a question this does not know")
    found = formulas(q.stem[:-1])
    if len(found) == 1:
        target, side, body = _read_limit(found[0])
        function = _function_of_x(body)
    else:
        defined, asked = found[-2], found[-1]
        if plain_text([q.stem[0]]) != DEFINED:
            raise ValueError("an introduction this does not know")
        target, side, body = _read_limit(asked)
        if body != "f(x)":
            raise ValueError("a limit of something else")
        _, _, expr = mathread.read_function(defined)

        def function(x):
            return expr(x=x)

    truth = _behaviour(function, target, side)
    right = []
    for identifier, content in q.options:
        text = plain_text(content)
        stated = re.fullmatch(r"It equals \\\((.*)\\\)\.", text)
        if stated is None:
            if text == NO_SIDES:
                says = truth == ("none",)
            elif re.fullmatch(
                r"It does not exist: \\\(f\(-?\d+\)\\\) does not match the values "
                r"nearby\.",
                text,
            ):
                says = False  # a limit does not depend on the value at the point
            else:
                raise ValueError(f"an option this does not read: {text!r}")
        elif stated[1] in (INF, MINUS_INF):
            says = truth == ("inf", 1 if stated[1] == INF else -1)
        else:
            value = mathread.read_expr(stated[1])()
            says = truth[0] == "value" and mathread.close(value, truth[1])
        if says:
            right.append(identifier)
    return right


TEMPLATES = [
    Template(
        key,
        1,
        ("easy", "medium", "hard"),
        draw,
        solve,
        est_seconds={"easy": 40, "medium": 65, "hard": 90},
        author=AUTHOR,
    )
    for key, draw, solve in (
        ("t1", _draw_finite, _solve_finite),
        ("t2", _draw_described, _solve_described),
    )
]


# -- machine checks of the hand-written questions ----------------------------


def _s02(q) -> Fraction:
    """lim (sqrt(ax + b) - c)/x = d: find b from the top vanishing and a from the value."""
    ((tex,),) = [formulas(q.stem[:1])]
    found = re.fullmatch(
        r"\\lim_\{x \\to 0\} \\frac\{\\sqrt\{ax \+ b\} - (\d+)\}\{x\} = (\d+)", tex
    )
    if found is None or plain_text([q.stem[-1]]) != r"What is the value of \(a + b\)?":
        raise ValueError("another question")
    c, d = int(found[1]), int(found[2])
    b = c * c
    for a in range(1, 400):
        value = mathread.limit(lambda x, a=a: (mpmath.sqrt(a * x + b) - c) / x, mpmath.mpf(0), 0)
        if mathread.close(value, d):
            return Fraction(a + b)
    raise ValueError("no constant gives that limit")


def _s03(q) -> Fraction:
    """lim (f(x) - L)/(x - a) = m: the limit of a witness f, whose numbers come from the print."""
    text = plain_text(q.stem)
    found = re.search(r"\\lim_\{x \\to (\d+)\} \\frac\{f\(x\) - (\d+)\}\{x - (\d+)\} = (\d+)", text)
    if found is None or "What is" not in text:
        raise ValueError("another question")
    a, shift, minus, m = (int(part) for part in found.groups())
    if a != minus:
        raise ValueError("the bottom is not x minus the point")

    def witness(x):
        return shift + m * (x - a) + (x - a) ** 2

    return mathread.limit(witness, mpmath.mpf(a), 0)


CHECKS = {"s02": _s02, "s03": _s03}
