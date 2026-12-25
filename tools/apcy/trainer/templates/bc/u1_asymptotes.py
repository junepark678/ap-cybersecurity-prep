"""Limits at infinity and asymptotes: the templates of ``bc-u1-asymptotes``.

Typed limits are solved by ``solve_value``, the statements about a limit by ``solve_statement``.
The questions about lines have their own solver, because a logarithm grows too slowly for the
limit test of ``_shared``. It argues by growth order: far out a power has beaten a logarithm and
an exponential has beaten a power, so it reads the printed formula at 10^30 and 10^40 for the two
ends, and at 10^-40 and 10^-80 from a candidate vertical line. It looks for vertical lines at the
integers of the print only.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from fractions import Fraction
from random import Random

import mpmath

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
from apcy.trainer.templates.bc._shared import (
    DESCRIBES,
    INF,
    MINUS_INF,
    VALUE,
    drawn,
    frac,
    lim,
    limit_of,
    match,
    nonzero,
    poly,
    says_infinite,
    says_number,
    solve_statement,
    solve_value,
    sqrt,
    statement,
    tidy,
    typed,
    typed_limit,
    unprinted,
    work,
)

SKILL = "bc-u1-asymptotes"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

COMPARE = "wrong-comparison"
SIGN = "lost-sign"
END = "one-end"
BOTTOM = "bottom-zero"

ASK_H = r"Which list gives every horizontal asymptote of the graph of \(f\)?"
ASK_V = r"Which list gives every vertical asymptote of the graph of \(f\)?"
ASK_ALL = r"Which list gives every horizontal and vertical asymptote of the graph of \(f\)?"
APPROACHES = r"The graph of \(f\) approaches the line below as \(x\) goes to \({}\)."
APPROACHES_READ = (
    r"The graph of \\\(f\\\) approaches the line below as \\\(x\\\) goes to "
    r"\\\((-?\\infty)\\\)\."
)
ASK_K = r"What is \(k\)?"


def _equal_degrees(rng: Random) -> Draft:
    p, r = nonzero(rng, -9, 9), rng.choice((1, 2, 4, 5))
    q, s = nonzero(rng, -9, 9), nonzero(rng, -9, 9)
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
    return typed_limit(
        lim(target, frac(top, bottom)),
        key,
        mistakes,
        work(
            "The degrees are equal, so the leading coefficients decide.",
            rf"\frac{{{mathwrite.term(p, mathwrite.power('x', degree))}}}"
            rf"{{{mathwrite.term(r, mathwrite.power('x', degree))}}} = {mathwrite.number(key)}",
        ),
    )


def _times_out(rng: Random) -> Draft:
    """Equal degrees that show only after the top is multiplied out."""
    p, r = nonzero(rng, -9, 9), rng.choice((2, 3, 4, 5))
    q, s = nonzero(rng, -9, 9), nonzero(rng, -9, 9)
    outer, inner = rng.choice((1, 2)), rng.choice((1, 2))
    degree = outer + inner
    power = mathwrite.power("x", outer)
    top = rf"{power}({mathwrite.polynomial({inner: p, 0: q})})"
    bottom = mathwrite.polynomial({degree: r, 0: s})
    target = rng.choice((r"\infty", r"-\infty"))
    key = Fraction(p, r)
    mistakes = [
        (
            0,
            "Multiply out the top first: its highest power is the same as the bottom's.",
            COMPARE,
        ),
        (
            Fraction(q, s),
            "These are the numbers without the highest power. Far out, the highest powers decide.",
            COMPARE,
        ),
        (Fraction(r, p), "The quotient is upside down: the top's coefficient goes on top."),
    ]
    return typed_limit(
        lim(target, frac(top, bottom)),
        key,
        mistakes,
        work(
            "Multiplied out, both have the same degree, so the leading coefficients decide.",
            rf"\frac{{{mathwrite.term(p, mathwrite.power('x', degree))}}}"
            rf"{{{mathwrite.term(r, mathwrite.power('x', degree))}}} = {mathwrite.number(key)}",
        ),
    )


def _root_far(rng: Random) -> Draft:
    """A root against a polynomial as x goes to -infinity."""
    r = rng.choice((2, 3, 4, 5))
    p = nonzero(rng, -9, 9)
    q, s = nonzero(rng, -7, 7), rng.randint(1, 12)
    shape = rng.choice(("linear", "linear", "flipped", "square"))
    if shape == "square":
        # x^2 and the root of x^4 keep their sign: no flip.
        top = mathwrite.polynomial({2: p, 0: q})
        bottom = sqrt(mathwrite.polynomial({4: r * r, 0: s}))
        key, unit = Fraction(p, r), 1
    else:
        top = mathwrite.polynomial({1: p, 0: q})
        bottom = sqrt(mathwrite.polynomial({2: r * r, 0: s}))
        key, unit = Fraction(-p, r), -1
    if shape == "flipped":
        top, bottom, key = bottom, top, Fraction(-r, p)
    body = frac(top, bottom)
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
    quotient = frac(rootpart, first) if shape == "flipped" else frac(first, rootpart)
    return typed_limit(
        lim(MINUS_INF, body),
        key,
        mistakes,
        work(
            r"Far to the left the root behaves like its leading term, and \(" + like + r"\).",
            rf"{quotient} = {mathwrite.number(key)}",
        ),
    )


def _degrees(rng: Random) -> Draft:
    """Degrees at infinity, where the answer may be unbounded."""
    r = rng.choice((1, 2, 4, 5))
    p = nonzero(rng, -9, 9)
    q, s = nonzero(rng, -7, 7), nonzero(rng, -7, 7)
    gap = rng.choice((1, 1, 2, -1, 0))
    low = 1 if gap == 2 else rng.choice((1, 2))
    top_degree, bottom_degree = low + max(gap, 0), low + max(-gap, 0)
    top = mathwrite.polynomial({top_degree: p, 0: q})
    bottom = mathwrite.polynomial({bottom_degree: r, 0: s})
    target = rng.choice((r"\infty", r"-\infty"))
    ratio = Fraction(p, r)
    tex = lim(target, tidy(frac(top, bottom)))
    end = -1 if target.startswith("-") else 1
    sign = (1 if p > 0 else -1) * (end if gap % 2 else 1)
    options = []
    if gap > 0:
        why = (
            rf"The quotient behaves like \({mathwrite.term(ratio, mathwrite.power('x', gap))}\), "
            rf"and \(x\) goes to \({target}\)."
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
                r"The sign was not carried through: check the sign of \(x\), its power, and the "
                "leading coefficients.",
                SIGN,
            )
        else:
            fb, trap = (
                "The top does not outgrow the bottom, so the quotient stays bounded.",
                COMPARE,
            )
        options.append((says_infinite(candidate), fb, right, trap))
    if key == ratio:
        options.append((says_number(ratio), why, True, None))
    else:
        options.append(
            (
                says_number(ratio),
                "The ratio of leading coefficients is the limit only when the degrees are equal.",
                False,
                COMPARE,
            )
        )
    options.append(
        (
            says_number(0),
            why if key == 0 else r"\(\frac{\infty}{\infty}\) is not 0: compare the degrees.",
            key == 0,
            None if key == 0 else COMPARE,
        )
    )
    return statement([math(tex, display=True)], options, work(why), tex)


def _exp_end(rng: Random) -> Draft:
    """A quotient of exponentials has one level at each end; either may be asked."""
    a, b = nonzero(rng, -9, 9), nonzero(rng, -9, 9)
    c, d = rng.randint(1, 6), rng.randint(1, 6)
    if Fraction(a, c) == Fraction(b, d):
        raise Reject("the same level at both ends")
    up = rng.choice((1, -1))  # e^{x} or e^{-x}
    growth = "e^{x}" if up > 0 else "e^{-x}"
    top = tidy(mathwrite.signed_sum([(a, growth), (b, "")]))
    bottom = tidy(mathwrite.signed_sum([(c, growth), (d, "")]))
    # The end at which the exponential dies, mostly: there the constants are left.
    dies = rng.random() < 0.65
    target = MINUS_INF if (up > 0) == dies else INF
    near_end, other = (Fraction(b, d), Fraction(a, c)) if dies else (Fraction(a, c), Fraction(b, d))
    mistakes = [
        (
            other,
            rf"That is the limit at the other end. Here \({growth}\) "
            + ("goes to 0." if dies else "grows without bound."),
            END,
        ),
        (
            Fraction(a + b, c + d),
            r"That is \(f(0)\), where the exponential is 1. Far out it is not 1.",
            END,
        ),
        (1 / near_end, "The quotient is upside down.", COMPARE),
        (1, r"\(\frac{\infty}{\infty}\) is not 1. Compare the terms that lead.", COMPARE),
    ]
    why = (
        rf"Here \({growth}\) goes to 0, so only the constants are left."
        if dies
        else rf"Here \({growth}\) grows, so its two coefficients decide."
    )
    top_left, bottom_left = (b, d) if dies else (a, c)
    line = rf"\frac{{{top_left}}}{{{bottom_left}}}"
    value = mathwrite.number(near_end)
    return typed_limit(
        lim(target, frac(top, bottom)),
        near_end,
        mistakes,
        work(why, value if line == value else f"{line} = {value}"),
    )


def _product_top(rng: Random) -> Draft:
    """A squared or multiplied top: the leading coefficient must be worked out first."""
    a, c = rng.choice((2, 3, 4, 5)), rng.choice((2, 3, 4, 5, 8))
    b, e = nonzero(rng, -7, 7), nonzero(rng, -7, 7)
    first = mathwrite.linear(a, b)
    if rng.random() < 0.5:
        top = rf"({first})^{{2}}"
        lead = Fraction(a * a)
        constant = Fraction(b * b)
        unsquared = (Fraction(a, c), "The square applies to the leading coefficient too.", COMPARE)
    else:
        m = rng.choice((2, 3, 4))
        n = nonzero(rng, -7, 7)
        top = rf"({first})({mathwrite.linear(m, n)})"
        lead = Fraction(a * m)
        constant = Fraction(b * n)
        unsquared = (
            Fraction(a + m, c),
            "Leading coefficients of a product are multiplied, not added.",
            COMPARE,
        )
    bottom = mathwrite.polynomial({2: c, 0: e})
    key = lead / c
    target = rng.choice((INF, MINUS_INF))
    mistakes = [
        unsquared,
        (
            constant / e,
            "These come from the constants. Far out, the highest powers decide.",
            COMPARE,
        ),
        (Fraction(c) / lead, "The quotient is upside down.", COMPARE),
        (0, "Multiplied out, the top has degree 2, like the bottom.", COMPARE),
    ]
    return typed_limit(
        lim(target, frac(top, bottom)),
        key,
        mistakes,
        work(
            "Both have degree 2, so the coefficients of \\(x^{2}\\) decide.",
            rf"\frac{{{mathwrite.term(lead, 'x^{2}')}}}{{{mathwrite.term(c, 'x^{2}')}}}"
            rf" = {mathwrite.number(key)}",
        ),
    )


def _root_constant(rng: Random) -> Draft:
    """The constant that gives a root quotient a level asked for, mostly on the left."""
    r = rng.choice((2, 3, 4, 5))
    level = Fraction(nonzero(rng, -6, 6), rng.choice((1, 1, 2, 3)))
    b, s = nonzero(rng, -9, 9), rng.randint(1, 12)
    left = rng.random() < 0.7
    key = -level * r if left else level * r
    target = MINUS_INF if left else INF
    top = mathwrite.signed_sum([(1, "kx"), (b, "")])
    bottom = sqrt(mathwrite.polynomial({2: r * r, 0: s}))
    turned = (
        r"\(\sqrt{x^{2}}\) is \(-x\) on the left, which turns the sign."
        if left
        else r"On the right \(\sqrt{x^{2}}\) is \(x\): no sign turns here."
    )
    mistakes = [
        (-key, turned, SIGN),
        (
            -level if left else level,
            rf"The root of \({r * r}x^{{2}}\) is \({r}|x|\): the {r} stays in the bottom.",
            COMPARE,
        ),
        (
            -level * r * r if left else level * r * r,
            rf"Take the root of \({r * r}\) too.",
            COMPARE,
        ),
        (
            -level / r if left else level / r,
            "Solve for the constant: multiply by the coefficient, do not divide.",
            COMPARE,
        ),
    ]
    stem = [
        math(rf"f(x) = {tidy(frac(top, bottom))}", display=True),
        APPROACHES.format(target),
        math(rf"y = {mathwrite.number(level)}", display=True),
        ASK_K,
    ]
    slope = "-" if left else ""
    return typed(
        stem,
        key,
        mistakes,
        work(
            "Far out the root behaves like " + rf"\({r}|x|\), so the quotient tends to "
            rf"\({slope}\frac{{k}}{{{r}}}\).",
            rf"{slope}\frac{{k}}{{{r}}} = {mathwrite.number(level)}"
            rf" \quad \Rightarrow \quad k = {mathwrite.number(key)}",
        ),
    )


# -- lists of asymptotes ------------------------------------------------------
#
# Apart from the single horizontal line, the four options have one shape and differ in two
# things that the question decides, so the options alone do not say which is right.

ASK_BREAKS = r"Which pair of lines are both asymptotes of the graph of \(f\)?"
ASK_ENDS = r"Which of these gives the behavior of \(f\) at its two ends?"


def _line(line: tuple) -> str:
    name, value = line
    return rf"\({name} = {mathwrite.number(value)}\)"


def _listing(lines: tuple) -> dict:
    """The option that names exactly these lines."""
    shown = [_line(line) for line in lines]
    if len(shown) == 1:
        return paragraph(f"{shown[0]} only")
    return paragraph(f"{', '.join(shown[:-1])} and {shown[-1]}")


def _lines(*lines) -> tuple:
    """A set of lines in printing order: x before y, then by value, each once."""
    return tuple(sorted({(name, Fraction(value)) for name, value in lines}))


def _question(formula: str, ask: str, answer: Choices, explanation: list) -> Draft:
    stem = [math(rf"f(x) = {tidy(formula)}", display=True), paragraph(ask)]
    return Draft(stem=stem, answer=answer, explanation=explanation, identity=formula + ask)


def _square(first: tuple, second: tuple, show: Callable, why: str) -> Choices:
    """Four options from two decisions. Each decision is ``(right, wrong, feedback, trap)``."""
    options = []
    for i, one in enumerate(first[:2]):
        for j, other in enumerate(second[:2]):
            said, traps = [], []
            for wrong, decision in ((i, first), (j, second)):
                if wrong:
                    said.append(decision[2])
                    traps.append(decision[3])
            options.append(
                Option(show(one, other), " ".join(said) or why, not said, (traps or [None])[0])
            )
    if len({str(option.content) for option in options}) != 4:
        raise Reject("two options alike")
    return Choices(tuple(options))


def _distinct_numbers(rng: Random, count: int) -> list[int]:
    """Nonzero integers no two of which are equal or opposite."""
    sizes = rng.sample(range(1, 8), count)
    return [size * rng.choice((1, -1)) for size in sizes]


def _level(rng: Random) -> Draft:
    """The horizontal line of a rational function."""
    p, r = nonzero(rng, -9, 9), rng.choice((2, 3, 4, 5, 7))
    q, s = nonzero(rng, -9, 9), nonzero(rng, -9, 9)
    equal = rng.random() < 0.6
    low = 2 if equal else 1
    top = mathwrite.polynomial({low: p, 0: q})
    bottom = mathwrite.polynomial({2: r, 0: abs(s)})  # never 0, so no vertical line
    key = Fraction(p, r) if equal else Fraction(0)
    constants = Fraction(q, abs(s))
    mistakes = []
    for value, fb, trap in (
        (
            Fraction(p, r),
            "That is the ratio of leading coefficients, which needs equal degrees.",
            COMPARE,
        ),
        (0, "The top grows as fast as the bottom, so the quotient does not shrink to 0.", COMPARE),
        (constants, "These are the constant terms, which is where the graph meets the axis.", END),
        (Fraction(r, p), "The quotient is upside down.", COMPARE),
        (-Fraction(p, r), "Check the signs of the two leading coefficients.", SIGN),
        (p, "The leading coefficient of the bottom divides it.", COMPARE),
    ):
        mistakes.append((_lines(("y", value)), fb, trap))
    why = (
        "The degrees are equal, so the leading coefficients give the level."
        if equal
        else "The bottom has the higher degree, so the values go to 0."
    )
    return _question(
        frac(top, bottom),
        ASK_H,
        distract.choices(_lines(("y", key)), mistakes, why=why, show=_listing, rng=rng),
        work(why, rf"y = {mathwrite.number(key)}"),
    )


def _walls(rng: Random) -> Draft:
    """The vertical lines of a factored quotient: whose zeros, and with which signs."""
    a, b, c, d = _distinct_numbers(rng, 4)
    top = rf"({mathwrite.shift('x', a)})({mathwrite.shift('x', d)})"
    bottom = rf"({mathwrite.shift('x', b)})({mathwrite.shift('x', c)})"

    def show(pair: tuple, sign: int) -> dict:
        return _listing(_lines(("x", sign * pair[0]), ("x", sign * pair[1])))

    why = "Neither factor of the bottom cancels, so each of its zeros gives a vertical line."
    answer = _square(
        ((b, c), (a, d), "A zero of the top is a zero of the function, not an asymptote.", BOTTOM),
        (1, -1, r"A factor \(x - b\) is 0 at \(b\), not at \(-b\).", SIGN),
        show,
        why,
    )
    return _question(frac(top, bottom), ASK_V, answer, work(why, rf"x = {b}, \quad x = {c}"))


def _cancelled(rng: Random) -> Draft:
    """One vertical and one horizontal line, past a factor that the top shares."""
    a, b, c = _distinct_numbers(rng, 3)
    p, q = rng.sample((1, 2, 3, 4, 5, 6), 2)
    twice = rng.random() < 0.4  # the shared factor is in the bottom twice
    top = poly(p, -p * (a + b), p * a * b)
    second = a if twice else c  # the zeros of the bottom are a and this
    bottom = poly(q, -q * (a + second), q * a * second)
    if twice:
        wall, other = a, b
        said = "The factor is in the bottom twice and cancels once; the top's zero gives no line."
    else:
        wall, other = c, a
        said = "A factor that the top shares cancels and leaves a gap, not an asymptote."
    level = Fraction(p, q)
    constants = Fraction(p * b, q * second)
    level_wrong = rng.choice(
        (
            (constants, "The constant terms do not decide far out; the squares do."),
            (Fraction(0), "The degrees are equal, so the values do not shrink to 0."),
            (1 / level, "The quotient of the leading coefficients is upside down."),
        )
    )
    under = mathwrite.shift("x", wall)
    reduced = frac(
        mathwrite.term(p, rf"({mathwrite.shift('x', b)})"),
        under if q == 1 else mathwrite.term(q, rf"({under})"),
    )
    why = "Factor and cancel to find the vertical line; the leading terms give the level."

    def show(x: int, y) -> dict:
        return _listing(_lines(("x", x), ("y", y)))

    answer = _square(
        (wall, other, said, BOTTOM),
        (level, level_wrong[0], level_wrong[1], COMPARE),
        show,
        why,
    )
    return _question(
        frac(top, bottom),
        ASK_BREAKS,
        answer,
        work(why, rf"f(x) = {reduced} \quad (x \ne {a})"),
    )


def _ends(right, left) -> dict:
    return paragraph(
        rf"\(f(x) \to {mathwrite.number(right)}\) as \(x \to \infty\), and "
        rf"\(f(x) \to {mathwrite.number(left)}\) as \(x \to -\infty\)"
    )


def _two_exponentials(rng: Random) -> Draft:
    """An exponential leads on the right and a power on the left."""
    p, q = nonzero(rng, -9, 9), nonzero(rng, -9, 9)
    r, s = rng.randint(2, 6), rng.randint(2, 6)
    power = mathwrite.power("x", rng.choice((1, 2, 2, 3)))
    top = tidy(mathwrite.signed_sum([(p, "e^{x}"), (q, power)]))
    bottom = tidy(mathwrite.signed_sum([(r, "e^{x}"), (s, power)]))
    right, left, added = Fraction(p, r), Fraction(q, s), Fraction(p + q, r + s)
    if right == left:
        raise Reject("one level")
    mixed = (added, "No end adds all the coefficients: one pair of terms leads.", COMPARE)
    wrong_right = rng.choice(
        (mixed, (1 / right, "On the right the quotient is upside down.", COMPARE))
    )
    wrong_left = rng.choice(
        (
            mixed,
            (1 / left, "On the left the quotient is upside down.", COMPARE),
            (right, r"On the left \(e^{x}\) goes to 0 and the powers lead.", END),
        )
    )
    if wrong_right[0] == right or wrong_left[0] == left:
        raise Reject("a slip that is right")
    why = r"On the right \(e^{x}\) leads; on the left it dies and the powers lead."
    answer = _square((right, *wrong_right), (left, *wrong_left), _ends, why)
    return _question(
        frac(top, bottom),
        ASK_ENDS,
        answer,
        work(
            why,
            rf"{mathwrite.number(right)} \text{{ on the right}}, \quad "
            rf"{mathwrite.number(left)} \text{{ on the left}}",
        ),
    )


def _two_roots(rng: Random) -> Draft:
    """A root beside x: the two levels are not each other's opposites."""
    r = rng.choice((2, 3, 4, 5))
    a = nonzero(rng, -7, 7)
    m = rng.choice((1, 2, 3, 4))
    s, n = rng.randint(1, 12), nonzero(rng, -9, 9)
    if abs(a) == r:
        raise Reject("one level is 0")
    root = sqrt(mathwrite.polynomial({2: r * r, 0: s}))
    top = tidy(f"{root} {'+' if a > 0 else '-'} {mathwrite.term(abs(a), 'x')}")
    bottom = mathwrite.linear(m, n)
    right, left = Fraction(a + r, m), Fraction(a - r, m)
    wrong_right = rng.choice(
        (
            (Fraction(a, m), r"The root grows as fast as \(x\) and counts too.", COMPARE),
            (Fraction(a + r * r, m), rf"The root of \({r * r}x^{{2}}\) is \({r}|x|\).", COMPARE),
        )
    )
    wrong_left = rng.choice(
        (
            (-right, "Only the root changes sign on the left, not the whole quotient.", SIGN),
            (right, r"On the left \(\sqrt{x^{2}}\) is \(-x\), which gives another level.", END),
            (Fraction(r - a, m), r"Dividing by \(-x\) changes the sign of the bottom too.", SIGN),
        )
    )
    if len({right, wrong_right[0]}) < 2 or len({left, wrong_left[0]}) < 2:
        raise Reject("a slip that is right")
    why = rf"The root behaves like \({r}|x|\): \({r}x\) on the right and \(-{r}x\) on the left."
    answer = _square((right, *wrong_right), (left, *wrong_left), _ends, why)
    return _question(
        frac(top, bottom),
        ASK_ENDS,
        answer,
        work(
            why,
            rf"{mathwrite.number(right)} \text{{ on the right}}, \quad "
            rf"{mathwrite.number(left)} \text{{ on the left}}",
        ),
    )


def _cross(x: int, y) -> dict:
    """A vertical line, and a horizontal one or the word that there is none."""
    second = "no horizontal asymptote" if y is None else rf"horizontal asymptote \(y = {y}\)"
    return paragraph(rf"Vertical asymptote \(x = {x}\); {second}")


def _log_power(rng: Random) -> Draft:
    """A logarithm against a power, either way up."""
    c, k = nonzero(rng, -8, 8), rng.choice((2, 3, 4, 5, 6))
    if abs(c) == k:
        raise Reject("one number for two things")
    power = rng.choice(("x", "x^{2}", r"\sqrt{x}"))
    over = rng.random() < 0.5  # ln x over the power
    body = frac(rf"{k}\ln x", power) if over else frac(mathwrite.term(k, power), r"\ln x")
    formula = tidy(
        f"{c} + {body}" if rng.random() < 0.5 else f"{body} {'+' if c > 0 else '-'} {abs(c)}"
    )
    if over:
        why = (
            r"Near 0 the values are unbounded; far out the power beats the logarithm, "
            rf"so the values tend to \({c}\)."
        )
        vertical = (0, 1, r"At 1 the logarithm is 0, which leaves \(f\) bounded.", BOTTOM)
        level = rng.choice(
            (
                (c, k, "The quotient goes to 0, so the added constant is what stays.", END),
                (c, None, "Far out the power beats the logarithm, which gives a level.", COMPARE),
            )
        )
    else:
        why = (
            r"The bottom is 0 at \(x = 1\). Near 0 the quotient goes to 0, and far out the power "
            "beats the logarithm, so there is no level."
        )
        vertical = (1, 0, r"Near 0 the quotient goes to 0: \(\ln x\) is 0 at 1.", BOTTOM)
        shown = rng.choice((c, c, k))
        level = (None, shown, "The power outgrows the logarithm, so no level.", COMPARE)
    answer = _square(vertical, level, _cross, why)
    return _question(formula, ASK_ALL, answer, work(why))


def _two_ended(rng: Random) -> Draft:
    """A level of its own at each end: two forms, so that the logarithm has half the level."""
    return drawn((_two_exponentials, _two_roots), rng, "hard")


# -- solvers ------------------------------------------------------------------


def _solve_typed(q: Printed) -> mpmath.mpf:
    if plain_text([q.stem[-1]]) == VALUE:
        return solve_value(q)
    if plain_text([q.stem[-1]]) != ASK_K or len(q.stem) != 4:
        raise ValueError("a question this does not know")
    definition, level = formulas([q.stem[0]])[0], formulas([q.stem[2]])[0]
    found = re.fullmatch(
        APPROACHES_READ,
        plain_text([q.stem[1]]),
    )
    if found is None:
        raise ValueError("an introduction this does not know")
    target = mpmath.inf if found[1] == INF else -mpmath.inf
    _, _, expr = mathread.read_function(definition)
    wanted = mathread.read_expr(match(r"y = (.*)", level)[1])()
    reached = []
    for k in (0, 1):
        kind, *value = limit_of(lambda x, k=k: expr(x=x, k=k), target)
        if kind != "value":
            raise ValueError("no finite limit")
        reached.append(value[0])
    slope = reached[1] - reached[0]
    if mathread.close(slope, 0):
        raise ValueError("the constant does not move the level")
    return (wanted - reached[0]) / slope


def _sample(function, x):
    try:
        value = function(x)
    except (ZeroDivisionError, mathread.ReadError):  # outside the domain
        return None
    if isinstance(value, mpmath.mpc):
        if abs(value.imag) > mpmath.mpf(10) ** -100:
            return None
        value = value.real
    return value


def _level_at(function, sign: int):
    """The level at one end, or None where the values grow without bound or do not exist."""
    near, far = (_sample(function, sign * mpmath.mpf(10) ** k) for k in (30, 40))
    if near is None or far is None:
        return None
    if abs(far) > 100 * abs(near) and abs(far) > 10**6:
        return None
    if abs(far - near) > mpmath.mpf(10) ** -9 * (1 + abs(far)):
        raise ValueError("growth this cannot judge")
    return far


def _unbounded_at(function, a: int) -> bool:
    for side in (1, -1):
        near, far = (_sample(function, a + side * mpmath.mpf(10) ** -k) for k in (40, 80))
        if near is None or far is None:
            continue
        if abs(far) > 100 * abs(near) and abs(far) > 10**6:
            return True
        if abs(far) > 2 * abs(near) and abs(far) > 10:
            raise ValueError("growth this cannot judge")
    return False


def _walls_found(function, candidates: list) -> list:
    return [a for a in candidates if _unbounded_at(function, a)]


def _same_set(claimed: set, truth: list) -> bool:
    return len(claimed) == len(truth) and all(
        any(mathread.close(one, other) for other in truth) for one in claimed
    )


def _solve_lines(q: Printed) -> list[str]:
    question = plain_text([q.stem[-1]])
    if question not in (ASK_H, ASK_V, ASK_ALL, ASK_BREAKS, ASK_ENDS):
        raise ValueError("a question this does not know")
    definition = formulas([q.stem[0]])[0]
    _, _, expr = mathread.read_function(definition)

    def function(x):
        return expr(x=x)

    def number(tex: str):
        return mathread.read_expr(tex)()

    candidates = {int(n) for n in re.findall(r"\d+", definition)} | set(range(-9, 10))
    candidates = sorted(candidates | {-n for n in candidates})
    with mpmath.workdps(200):
        if question == ASK_ENDS:
            levels = [_level_at(function, sign) for sign in (1, -1)]
            right = []
            for identifier, content in q.options:
                found = match(
                    r"\\\(f\(x\) \\to (.*)\\\) as \\\(x \\to \\infty\\\), and "
                    r"\\\(f\(x\) \\to (.*)\\\) as \\\(x \\to -\\infty\\\)",
                    plain_text(content),
                )
                said = [number(tex) for tex in found.groups()]
                if all(
                    level is not None and mathread.close(one, level)
                    for one, level in zip(said, levels)
                ):
                    right.append(identifier)
            return right
        walls = [] if question == ASK_H else _walls_found(function, candidates)
        levels = []
        if question != ASK_V:
            for sign in (1, -1):
                level = _level_at(function, sign)
                if level is not None and not any(mathread.close(level, other) for other in levels):
                    levels.append(level)
        right = []
        for identifier, content in q.options:
            text = plain_text(content)
            found = re.findall(r"\\\(([xy]) = ([^()]*?)\\\)", text)
            if not found:
                raise ValueError("an option without a line")
            xs = {number(value) for name, value in found if name == "x"}
            ys = {number(value) for name, value in found if name == "y"}
            if question == ASK_BREAKS:  # a pair of lines, not the whole list
                if (
                    len(xs) == len(ys) == 1
                    and all(any(mathread.close(x, w) for w in walls) for x in xs)
                    and all(any(mathread.close(y, lv) for lv in levels) for y in ys)
                ):
                    right.append(identifier)
            elif _same_set(xs, walls) and _same_set(ys, levels):
                right.append(identifier)
        return right


def _solve_choice(q: Printed) -> list[str]:
    if plain_text([q.stem[-1]]) == DESCRIBES:
        return solve_statement(q)
    return _solve_lines(q)


FAMILIES = {
    "t1": {
        "easy": (_equal_degrees, _times_out),
        "medium": (_exp_end, _product_top),
        "hard": (_root_far, _root_constant),
    },
    "t2": {
        "easy": (_level, _walls),
        "medium": (_degrees, _cancelled),
        "hard": (_two_ended, _log_power),
    },
}


def _draw_typed(rng: Random, level: str) -> Draft:
    return drawn([unprinted(family) for family in FAMILIES["t1"][level]], rng, level)


def _draw_listed(rng: Random, level: str) -> Draft:
    return drawn(FAMILIES["t2"][level], rng, level)


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        _draw_typed,
        _solve_typed,
        est_seconds={"easy": 40, "medium": 60, "hard": 90},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        _draw_listed,
        _solve_choice,
        est_seconds={"easy": 40, "medium": 60, "hard": 90},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ----------------------------


def _s02(q) -> str:
    match(
        r"The graph of \\\(f\\\) crosses its horizontal asymptote once\. "
        r"What is the \\\(x\\\)-coordinate of that point\?",
        plain_text([q.stem[-1]]),
    )
    _, _, expr = mathread.read_function(formulas([q.stem[0]])[0])
    with mpmath.workdps(mathread.DPS):
        kind, *level = limit_of(lambda x: expr(x=x), mpmath.inf)
        if kind != "value":
            raise ValueError("no horizontal asymptote")
        roots = []
        for start in (-30, -3, 0, 3, 30):
            try:
                root = mpmath.findroot(lambda x: expr(x=x) - level[0], start)
            except (ValueError, ZeroDivisionError):
                continue
            if abs(root) < 10**6 and not any(mathread.close(root, other) for other in roots):
                roots.append(root)
        (found,) = roots
    return str(Fraction(float(found)).limit_denominator(100))


def _s03(q) -> str:
    match(
        r"For some values of the constant \\\(b\\\), the graph of \\\(f\\\) has exactly one "
        r"vertical asymptote\. What is the sum of all such values of \\\(b\\\)\?",
        plain_text([q.stem[-1]]),
    )
    _, _, expr = mathread.read_function(formulas([q.stem[0]])[0])
    with mpmath.workdps(mathread.DPS):
        # The bottom's zeros, found where the function cannot be evaluated.
        walls = []
        for a in range(-20, 21):
            try:
                expr(x=mpmath.mpf(a), b=0)
            except (ZeroDivisionError, mathread.ReadError):
                walls.append(a)
        total = Fraction(0)
        for a in walls:
            # The value of b at which the top is 0 here, from the top's two values near a.
            near = a + mpmath.mpf(10) ** -30
            at_zero, at_one = (expr(x=near, b=b) for b in (0, 1))
            b = -at_zero / (at_one - at_zero)
            b = Fraction(float(b)).limit_denominator(100)
            value = mpmath.mpf(b.numerator) / b.denominator
            unbounded = [
                limit_of(lambda x: expr(x=x, b=value), mpmath.mpf(w), 1)[0] == "inf" for w in walls
            ]
            if sum(unbounded) == 1:
                total += b
    return str(total)


def _s04(q) -> str:
    match(
        r"Which of these functions grows without bound as \\\(x \\to \\infty\\\)\?",
        plain_text([q.stem[-1]]),
    )
    grows = []
    with mpmath.workdps(200):
        for identifier, content in q.options.items():
            (block,) = content
            function = mathread.read_expr(block["tex"])
            near, far = (function(x=mpmath.exp(k)) for k in (500, 1000))
            if far > 100 * near and far > 10**6:
                grows.append(identifier)
    (only,) = grows
    return only


def _s05(q) -> str:
    match(
        r"Which of these gives the behavior of \\\(f\\\) at its two ends\?",
        plain_text([q.stem[-1]]),
    )
    _, _, expr = mathread.read_function(formulas([q.stem[0]])[0])
    right = []
    with mpmath.workdps(60):
        ends = [expr(x=sign * mpmath.mpf(10) ** 30) for sign in (1, -1)]
        for identifier, content in q.options.items():
            said = match(
                r"\\\(f\(x\) \\to (.*)\\\) as \\\(x \\to \\infty\\\), and "
                r"\\\(f\(x\) \\to (.*)\\\) as \\\(x \\to -\\infty\\\)",
                plain_text(content),
            )
            claims = [mathread.read_expr(tex)() for tex in said.groups()]
            if all(abs(one - end) < mpmath.mpf(10) ** -20 for one, end in zip(claims, ends)):
                right.append(identifier)
    (only,) = right
    return only


CHECKS = {"s02": _s02, "s03": _s03, "s04": _s04, "s05": _s05}
