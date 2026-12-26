"""Machine checks of the deeper hand-written questions of bc-u10-integral-p."""

# ruff: noqa: E501

import mpmath as mp

from apcy.trainer.templates.bc._deep625 import asked, root

CHECKS = {
    "s15": asked(
        [
            "Consider the three series below\\.",
            "\\\\sum \\\\frac\\{1\\}\\{n\\^\\{p/(-?\\d+(?:\\.\\d+)?)\\}\\}, \\\\quad \\\\sum \\\\frac\\{1\\}\\{n\\^\\{p \\- (-?\\d+(?:\\.\\d+)?)\\}\\}, \\\\quad \\\\sum_\\{n=2\\}\\^\\{\\\\infty\\} \\\\frac\\{1\\}\\{n \\(\\\\ln n\\)\\^\\{p \\- (-?\\d+(?:\\.\\d+)?)\\}\\}",
            "What is the least whole number \\\\\\(p\\\\\\) for which all three converge\\?",
        ],
        lambda n, q: next(
            p for p in range(1, 100) if p / n[0] > 1 and p - n[1] > 1 and p - n[2] > 1
        ),
    ),
    "s13": asked(
        [
            "For one value of the constant \\\\\\(c\\\\\\), the series below converges\\.",
            "\\\\sum_\\{n=1\\}\\^\\{\\\\infty\\} \\\\left\\(\\\\frac\\{c\\}\\{(-?\\d+(?:\\.\\d+)?)n \\+ 1\\} \\- \\\\frac\\{(-?\\d+(?:\\.\\d+)?)\\}\\{n \\+ 4\\}\\\\right\\)",
            "What is \\\\\\(c\\\\\\)\\?",
        ],
        lambda n, q: root(
            lambda c: (
                mp.mpf(10) ** 9 * (c / (n[0] * mp.mpf(10) ** 9 + 1) - n[1] / (mp.mpf(10) ** 9 + 4))
            ),
            0.5,
            20,
        ),
    ),
}
