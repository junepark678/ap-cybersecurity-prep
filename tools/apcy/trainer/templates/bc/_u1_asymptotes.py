"""Limits at infinity, kept for ``bc-u1-asymptotes``.

They left ``bc-u1-limit-algebraic`` because that skill does not practise another skill's title.
The underscore keeps the engine from loading them until the skill has its sheet and its other
forms; the module then loses it and gains SKILL and TEMPLATES, solved by ``solve_value`` and
``solve_statement`` of ``_shared``.
"""

from __future__ import annotations

from fractions import Fraction
from random import Random

from apcy.trainer import mathwrite
from apcy.trainer.template import Draft, math
from apcy.trainer.templates.bc._shared import (
    MINUS_INF,
    frac,
    lim,
    nonzero,
    says_infinite,
    says_number,
    sqrt,
    statement,
    tidy,
    typed_limit,
    work,
)

COMPARE = "wrong-comparison"
SIGN = "lost-sign"
ZERO = "zero-over-zero"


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


def _lower_degree(rng: Random) -> Draft:
    p, r = nonzero(rng, -9, 9), rng.choice((1, 2, 4, 5))
    q, s = nonzero(rng, -9, 9), nonzero(rng, -9, 9)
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
    return typed_limit(
        lim(target, frac(top, bottom)),
        0,
        mistakes,
        work(
            "The bottom has the higher degree, so it outgrows the top and the quotient goes to 0."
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
            None if key == 0 else ZERO,
        )
    )
    return statement([math(tex, display=True)], options, work(why), tex)


EASY = (_equal_degrees, _lower_degree)
MEDIUM_CHOICE = (_degrees,)
HARD = (_root_far,)
