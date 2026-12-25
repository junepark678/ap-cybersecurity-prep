"""Machine checks of the computable questions of ``bc-u4-rate-meaning``.

Each reads the printed formula or sentence and takes the derivative numerically.
"""

from __future__ import annotations

from fractions import Fraction

import mpmath

from apcy.trainer import mathread
from apcy.trainer.template import plain_text
from apcy.trainer.templates.bc._shared import match


def _fraction(value) -> str:
    return str(Fraction(float(value)).limit_denominator(1000))


def _s06(q) -> str:
    formula = match(
        r"A burning candle has mass \\\(m\(t\) = (.*)\\\) grams after \\\(t\\\) hours, for .*",
        plain_text([q.stem[0]]),
    )[1]
    at = int(
        match(
            r"At what rate, in grams per hour, is the mass decreasing at \\\(t = (\d+)\\\)\?",
            plain_text([q.stem[-1]]),
        )[1]
    )
    mass = mathread.read_expr(formula)
    with mpmath.workdps(mathread.DPS):
        return _fraction(-mpmath.diff(lambda t: mass(t=t), at))


def _s07(q) -> str:
    formula = match(
        r"A sunflower is \\\(h\(t\) = (.*)\\\) centimeters tall \\\(t\\\) weeks after .*",
        plain_text([q.stem[0]]),
    )[1]
    rate = int(
        match(
            r"How tall is it, in centimeters, when it is growing at (\d+) centimeters per week\?",
            plain_text([q.stem[-1]]),
        )[1]
    )
    height = mathread.read_expr(formula)
    with mpmath.workdps(mathread.DPS):
        when = mpmath.findroot(lambda t: mpmath.diff(lambda s: height(t=s), t) - rate, 1)
        return _fraction(height(t=when))


def _s08(q) -> str:
    factor = mpmath.mpf(
        match(r".*satisfies \\\(A'\(t\) = (-?[\d.]+) A\(t\)\\\)\.", plain_text([q.stem[0]]))[1]
    )
    mass = int(
        match(
            r"What is \\\(A''\(t\)\\\) at a time when \\\(A\(t\) = (\d+)\\\)\?",
            plain_text([q.stem[-1]]),
        )[1]
    )
    with mpmath.workdps(mathread.DPS):
        # the solution through that mass at time 0, differentiated twice
        return _fraction(mpmath.diff(lambda t: mass * mpmath.exp(factor * t), 0, 2))


def _s09(q) -> str:
    revenue, cost = map(
        int,
        match(
            r".*revenue is rising at (\d+) thousand dollars per month, and its cost is rising at "
            r"(\d+) thousand dollars per month\.",
            plain_text([q.stem[0]]),
        ).groups(),
    )
    match(
        r".*is its profit changing then\? Profit is revenue minus cost\.", plain_text([q.stem[-1]])
    )
    with mpmath.workdps(mathread.DPS):
        return _fraction(mpmath.diff(lambda t: revenue * t - cost * t, 0))


CHECKS = {"s06": _s06, "s07": _s07, "s08": _s08, "s09": _s09}
