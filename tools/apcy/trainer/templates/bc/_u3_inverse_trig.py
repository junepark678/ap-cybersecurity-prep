"""Machine checks of the hand-written questions on inverse trigonometric derivatives.

Each check differentiates numerically.
"""

from __future__ import annotations

from fractions import Fraction

import mpmath

from apcy.trainer import mathread
from apcy.trainer.templates.bc._b549_read import fit, near, one, texts, when_asked


def _matches(q, truths: list) -> str:
    """The one option that takes the given values."""
    right = []
    for identifier, content in q.options.items():
        (block,) = content
        option = mathread.read_expr(block["tex"])
        if all(near(option(**{n: x for n in option.variables}), v, "1e-12") for x, v in truths):
            right.append(identifier)
    return one(right)


def _s01(q) -> str:
    with mpmath.workdps(40):
        points = [mpmath.mpf(p) for p in ("-0.6", "0.2", "0.7")]
        return _matches(q, [(x, mpmath.diff(mpmath.acos, x)) for x in points])


def _s02(q) -> str:
    at = int(fit(r"What is \\\(g'\((\d+)\)\\\)\?", texts(q)[-1])[1])
    with mpmath.workdps(40):
        value = mpmath.diff(lambda t: t * mpmath.atan(t), mpmath.mpf(at))
        return _matches(q, [(mpmath.mpf(at), value)])


def _s03(q) -> str:
    """Each option is differentiated and compared with the printed derivative."""
    printed = mathread.read_expr(fit(r".*has derivative \\\((.*)\\\)\?", texts(q)[0])[1])
    right = []
    with mpmath.workdps(40):
        points = [mpmath.mpf(p) for p in ("-0.6", "0.2", "0.7")]
        for identifier, content in q.options.items():
            (block,) = content
            function = mathread.read_expr(block["tex"])
            if all(
                near(mpmath.diff(lambda t, f=function: f(x=t), x), printed(x=x), "1e-12")
                for x in points
            ):
                right.append(identifier)
    return one(right)


def _s04(q) -> int:
    at = int(fit(r"What is \\\(f'\((\d+)\)\\\)\?", texts(q)[-1])[1])
    with mpmath.workdps(40):
        value = mpmath.diff(lambda t: mpmath.atan(t) + mpmath.atan(1 / t), mpmath.mpf(at))
    if not near(value, 0, "1e-25"):
        raise ValueError("not 0")
    return 0


def _s05(q) -> Fraction:
    at = int(
        fit(
            r"The value of \\\(\\frac\{dy\}\{dx\}\\\) at \\\(x = (\d+)\\\) is "
            r"\\\(\\frac\{k\}\{\\pi\}\\\)\. What is \\\(k\\\)\?",
            texts(q)[-1],
        )[1]
    )
    with mpmath.workdps(40):
        value = mpmath.diff(lambda t: mpmath.log(mpmath.atan(t)), mpmath.mpf(at))
        return Fraction(mpmath.nstr(value * mpmath.pi, 25)).limit_denominator(1000)


CHECKS = {
    "s01": when_asked([r"Which of these is the derivative of \\\(\\arccos x\\\)\?"], _s01),
    "s02": when_asked(
        [r"Let \\\(g\(x\) = x\\arctan x\\\)\.", r"What is \\\(g'\(\d+\)\\\)\?"],
        _s02,
    ),
    "s03": when_asked([r"Which of these functions has derivative \\\(.*\\\)\?"], _s03),
    "s04": when_asked(
        [
            r"For \\\(x > 0\\\), let \\\(f\(x\) = \\arctan x \+ "
            r"\\arctan\\left\(\\frac\{1\}\{x\}\\right\)\\\)\.",
            r"What is \\\(f'\(\d+\)\\\)\?",
        ],
        _s04,
    ),
    "s05": when_asked(
        [
            r"Let \\\(y = \\ln\\left\(\\arctan x\\right\)\\\)\.",
            r"The value of \\\(\\frac\{dy\}\{dx\}\\\) at \\\(x = \d+\\\) is "
            r"\\\(\\frac\{k\}\{\\pi\}\\\)\. What is \\\(k\\\)\?",
        ],
        _s05,
    ),
}
