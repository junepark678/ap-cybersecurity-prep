"""Machine checks of the hand-written questions on vector-valued functions.

Each check works numerically, one component at a time.
"""

from __future__ import annotations

from fractions import Fraction

import mpmath

from apcy.trainer import mathread
from apcy.trainer.templates.bc._b549_read import (
    fit,
    formula,
    near,
    one,
    options,
    texts,
    vector,
    when_asked,
)


def _parts(tex: str) -> list:
    return [
        (lambda t, e=mathread.read_expr(part): e(t=t) if e.variables else e())
        for part in vector(tex)
    ]


def _whole(value) -> Fraction:
    exact = Fraction(mpmath.nstr(value, 20)).limit_denominator(100)
    if not near(mpmath.mpf(exact.numerator) / exact.denominator, value, "1e-10"):
        raise ValueError(f"not a simple number: {value}")
    return exact


def _matching(q, truth: list) -> str:
    """The option whose two components take these values."""
    right = []
    for identifier, content in options(q):
        pair = [mathread.read_expr(part)() for part in vector(formula(content))]
        if all(near(a, b, "1e-10") for a, b in zip(pair, truth)):
            right.append(identifier)
    return one(right)


def _s01(q) -> str:
    parts = _parts(fit(r"r\(t\) = (.*)", texts(q)[0])[1])
    with mpmath.workdps(60):
        return _matching(q, [f(mpmath.mpf("1e-25")) for f in parts])


def _s02(q) -> Fraction:
    parts = _parts(fit(r"r\(t\) = (.*)", texts(q)[0])[1])
    at = int(fit(r"What is the second component of \\\(r'\((\d+)\)\\\)\?", texts(q)[1])[1])
    with mpmath.workdps(40):
        return _whole(mpmath.diff(parts[1], at))


def _s03(q) -> Fraction:
    given = fit(
        r"A function \\\(r\\\) has \\\(r'\(t\) = (.*)\\\) and \\\(r\(0\) = (.*)\\\)\.", texts(q)[0]
    )
    end = int(fit(r"What is the second component of \\\(r\(\\ln (\d+)\)\\\)\?", texts(q)[1])[1])
    start = int(vector(given[2])[1])
    with mpmath.workdps(40):
        return _whole(start + mpmath.quad(_parts(given[1])[1], [0, mpmath.log(end)]))


def _s04(q) -> str:
    found = fit(r"Which of these is \\\(\\int_\{0\}\^\{(\d+)\} (.*) dt\\\)\?", texts(q)[0])
    with mpmath.workdps(40):
        return _matching(q, [mpmath.quad(f, [0, int(found[1])]) for f in _parts(found[2])])


def _s05(q) -> Fraction:
    given = fit(
        r"A function \\\(r\\\) has \\\(r''\(t\) = (.*)\\\), \\\(r\(0\) = (.*)\\\) and "
        r"\\\(r\((\d+)\) = (.*)\\\)\.",
        texts(q)[0],
    )
    at = int(fit(r"What is the first component of \\\(r'\((\d+)\)\\\)\?", texts(q)[1])[1])
    accel = _parts(given[1])[0]
    start, end = int(vector(given[2])[0]), int(given[3])
    finish = int(vector(given[4])[0])
    with mpmath.workdps(40):
        # r(t) = start + ct + the double integral, and c is fixed at the end.
        def double(t):
            return mpmath.quad(lambda s: (t - s) * accel(s), [0, t])

        c = (finish - start - double(end)) / end
        return _whole(c + mpmath.quad(accel, [0, at]))


CHECKS = {
    "s01": when_asked([r"r\(t\) = .*", r"What is \\\(\\lim_\{t \\to 0\} r\(t\)\\\)\?"], _s01),
    "s02": when_asked(
        [r"r\(t\) = .*", r"What is the second component of \\\(r'\(\d+\)\\\)\?"], _s02
    ),
    "s03": when_asked(
        [
            r"A function \\\(r\\\) has \\\(r'\(t\) = .*\\\) and \\\(r\(0\) = .*\\\)\.",
            r"What is the second component of \\\(r\(\\ln \d+\)\\\)\?",
        ],
        _s03,
    ),
    "s04": when_asked([r"Which of these is \\\(\\int_\{0\}\^\{\d+\} .* dt\\\)\?"], _s04),
    "s05": when_asked(
        [
            r"A function \\\(r\\\) has \\\(r''\(t\) = .*\\\), \\\(r\(0\) = .*\\\) and "
            r"\\\(r\(\d+\) = .*\\\)\.",
            r"What is the first component of \\\(r'\(\d+\)\\\)\?",
        ],
        _s05,
    ),
}
