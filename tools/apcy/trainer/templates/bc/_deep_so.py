"""Machine checks of the deeper hand-written questions of bc-u10-series-operations."""

# ruff: noqa: E501

import mpmath as mp

from apcy.trainer.templates.bc._deep625 import asked, diff, option

CHECKS = {
    "s08": asked(
        [
            "The function \\\\\\(f\\(x\\) = \\\\sum_\\{n=0\\}\\^\\{\\\\infty\\} a_\\{n\\}x\\^\\{n\\}\\\\\\) has the first coefficients below\\.",
            "\\\\\\(a_\\{n\\}\\\\\\) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?)",
            "What is the coefficient of \\\\\\(x\\^\\{3\\}\\\\\\) in the series for \\\\\\(f\\(\\-(-?\\d+(?:\\.\\d+)?)x\\)\\\\\\)\\?",
        ],
        lambda n, q: n[3] * (-n[4]) ** 3,
    ),
    "s10": asked(
        [
            "The functions \\\\\\(f\\\\\\) and \\\\\\(g\\\\\\) have Maclaurin series with the coefficients below\\.",
            "coefficient of \\\\\\(x\\^\\{n\\}\\\\\\) in \\\\\\(f\\\\\\) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?) \\| coefficient of \\\\\\(x\\^\\{n\\}\\\\\\) in \\\\\\(g\\\\\\) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?)",
            "What is \\\\\\(\\\\lim_\\{x \\\\to 0\\} \\\\dfrac\\{f\\(x\\)\\}\\{g\\(x\\)\\}\\\\\\)\\?",
        ],
        lambda n, q: (n[2] + n[3] * mp.mpf("1e-30")) / (n[6] + n[7] * mp.mpf("1e-30")),
    ),
    "s11": asked(
        [
            "For \\\\\\(\\|x\\| < 1\\\\\\), \\\\\\(\\\\sum_\\{n=0\\}\\^\\{\\\\infty\\} x\\^\\{n\\} = \\\\dfrac\\{1\\}\\{1 \\- x\\}\\\\\\)\\.",
            "What is \\\\\\(\\\\sum_\\{n=1\\}\\^\\{\\\\infty\\} n \\\\left\\(\\\\dfrac\\{1\\}\\{(-?\\d+(?:\\.\\d+)?)\\}\\\\right\\)\\^\\{n\\-1\\}\\\\\\)\\?",
        ],
        lambda n, q: mp.nsum(lambda k: k / n[0] ** (k - 1), [1, mp.inf]),
    ),
    "s12": asked(
        [
            "What is the sum of the series below\\?",
            "\\\\sum_\\{n=1\\}\\^\\{\\\\infty\\} \\\\frac\\{1\\}\\{n \\\\cdot 2\\^\\{n\\}\\}",
        ],
        lambda n, q: option(q, mp.nsum(lambda k: 1 / (k * mp.mpf(2) ** k), [1, mp.inf])),
    ),
    "s13": asked(
        [
            "Let \\\\\\(g\\(x\\) = \\\\dfrac\\{f\\(x\\)\\}\\{1 \\- x\\}\\\\\\), where \\\\\\(f\\(x\\) = \\\\sum_\\{n=0\\}\\^\\{\\\\infty\\} a_\\{n\\}x\\^\\{n\\}\\\\\\)\\.",
            "\\\\\\(a_\\{n\\}\\\\\\) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?)",
            "What is the coefficient of \\\\\\(x\\^\\{3\\}\\\\\\) in the Maclaurin series for \\\\\\(g\\\\\\)\\?",
        ],
        lambda n, q: (
            diff(lambda x: (n[0] + n[1] * x + n[2] * x**2 + n[3] * x**3) / (1 - x), 0, 3) / 6
        ),
    ),
    "s15": asked(
        [
            "The Maclaurin series of \\\\\\(\\\\ln\\(1 \\+ x\\)\\\\\\) is \\\\\\(x \\- \\\\dfrac\\{x\\^\\{2\\}\\}\\{2\\} \\+ \\\\dfrac\\{x\\^\\{3\\}\\}\\{3\\} \\- \\\\cdots\\\\\\)\\.",
            "What is the coefficient of \\\\\\(x\\^\\{5\\}\\\\\\) in the Maclaurin series for \\\\\\(\\\\ln\\\\left\\(\\\\dfrac\\{1 \\+ x\\}\\{1 \\- x\\}\\\\right\\)\\\\\\)\\?",
        ],
        lambda n, q: diff(lambda x: mp.log((1 + x) / (1 - x)), 0, 5) / 120,
    ),
}
