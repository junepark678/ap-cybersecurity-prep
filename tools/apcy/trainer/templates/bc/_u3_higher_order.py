"""Machine checks of the hand-written questions on higher-order derivatives.

Each check differentiates numerically.
"""

from __future__ import annotations

from fractions import Fraction

import mpmath

from apcy.trainer import mathread
from apcy.trainer.templates.bc._b549_read import fit, near, one, texts, when_asked


def _exact(value) -> Fraction:
    return Fraction(mpmath.nstr(value, 20)).limit_denominator(1000)


def _s01(q) -> str:
    """Each option is differentiated twice and compared with -c times itself."""
    factor = int(fit(r".*satisfies \\\(y'' = -(\d+)y\\\) for every \\\(x\\\)\?", texts(q)[0])[1])
    right = []
    with mpmath.workdps(40):
        for identifier, content in q.options.items():
            (block,) = content
            f = mathread.read_expr(block["tex"])
            if all(
                near(mpmath.diff(lambda t, f=f: f(x=t), x, 2), -factor * f(x=x), "1e-12")
                for x in (mpmath.mpf("0.3"), mpmath.mpf("1.1"), mpmath.mpf("2.3"))
            ):
                right.append(identifier)
    return one(right)


def _s02(q) -> Fraction:
    at = int(fit(r"What is \\\(f'''\((\d+)\)\\\)\?", texts(q)[-1])[1])
    with mpmath.workdps(40):
        return _exact(mpmath.diff(mpmath.log, mpmath.mpf(at), 3))


def _s03(q) -> str:
    """The upper half of the circle is differentiated twice, and each option evaluated on it."""
    found = fit(r"(\d+)x\^\{2\} \+ y\^\{2\} = (\d+)", texts(q)[1])
    across, constant = int(found[1]), int(found[2])

    def height(t):
        return mpmath.sqrt(constant - across * t * t)

    right = []
    with mpmath.workdps(40):
        points = [mpmath.mpf(p) for p in ("-1.3", "0.4", "2.2")]
        truths = [mpmath.diff(height, x, 2) for x in points]
        for identifier, content in q.options.items():
            (block,) = content
            option = mathread.read_expr(block["tex"])
            if all(
                near(
                    option(**{n: {"x": x, "y": height(x)}[n] for n in option.variables}),
                    v,
                    "1e-12",
                )
                for x, v in zip(points, truths)
            ):
                right.append(identifier)
    return one(right)


def _s04(q) -> int:
    """y is solved numerically from its rule and differentiated three times."""
    start = fit(r".*and \\\(y = (-?\d+)\\\) when \\\(x = (-?\d+)\\\)\.", texts(q)[0])
    y0, x0 = mpmath.mpf(start[1]), mpmath.mpf(start[2])
    rule = mathread.read_expr(fit(r"\\frac\{dy\}\{dx\} = (.*)", texts(q)[1])[1])
    with mpmath.workdps(30):
        h = mpmath.mpf("1e-4")

        def solve(to):
            x, y, steps = x0, y0, 40
            size = (to - x0) / steps
            for _ in range(steps):
                k1 = rule(x=x, y=y)
                k2 = rule(x=x + size / 2, y=y + size * k1 / 2)
                k3 = rule(x=x + size / 2, y=y + size * k2 / 2)
                k4 = rule(x=x + size, y=y + size * k3)
                y += size * (k1 + 2 * k2 + 2 * k3 + k4) / 6
                x += size
            return y

        values = {k: solve(x0 + k * h) for k in (-2, -1, 1, 2)}
        third = (values[2] - 2 * values[1] + 2 * values[-1] - values[-2]) / (2 * h**3)
    if not near(third, mpmath.nint(third), "1e-4"):
        raise ValueError(f"not a whole number: {third}")
    return int(mpmath.nint(third))


def _s05(q) -> int:
    order = int(fit(r"What is \\\(f\^\{\((\d+)\)\}\(0\)\\\)\?", texts(q)[-1])[1])
    function = mathread.read_expr(fit(r"Let \\\(f\(x\) = (.*)\\\)\.", texts(q)[0])[1])
    with mpmath.workdps(60):
        value = mpmath.diff(lambda t: function(x=t), 0, order)
    return int(mpmath.nint(value))


CHECKS = {
    "s01": when_asked(
        [r"Which of these functions satisfies \\\(y'' = -\d+y\\\) for every \\\(x\\\)\?"], _s01
    ),
    "s02": when_asked([r"Let \\\(f\(x\) = \\ln x\\\)\.", r"What is \\\(f'''\(\d+\)\\\)\?"], _s02),
    "s03": when_asked(
        [
            r"The function \\\(y\\\) is differentiable and satisfies the equation below, with "
            r"\\\(y \\ne 0\\\)\.",
            r"\d+x\^\{2\} \+ y\^\{2\} = \d+",
            r"Which of these is \\\(\\frac\{d\^\{2\}y\}\{dx\^\{2\}\}\\\)\?",
        ],
        _s03,
    ),
    "s04": when_asked(
        [
            r"The function \\\(y\\\) satisfies the equation below, and \\\(y = -?\d+\\\) when "
            r"\\\(x = -?\d+\\\)\.",
            r"\\frac\{dy\}\{dx\} = .*",
            r"What is \\\(\\frac\{d\^\{3\}y\}\{dx\^\{3\}\}\\\) when \\\(x = 1\\\)\?",
        ],
        _s04,
    ),
    "s05": when_asked(
        [r"Let \\\(f\(x\) = .*\\\)\.", r"What is \\\(f\^\{\(\d+\)\}\(0\)\\\)\?"], _s05
    ),
}
