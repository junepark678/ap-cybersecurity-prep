"""Machine checks of the deeper hand-written questions of bc-u10-taylor-series."""

# ruff: noqa: E501

import mpmath as mp

from apcy.trainer.templates.bc._deep625 import asked, diff, option, root

CHECKS = {
    "s09": asked(
        [
            "Let \\\\\\(f\\(x\\) = \\\\sqrt\\{x\\}\\\\\\)\\.",
            "What is the coefficient of \\\\\\(\\(x \\- (-?\\d+(?:\\.\\d+)?)\\)\\^\\{3\\}\\\\\\) in the Taylor series for \\\\\\(f\\\\\\) about \\\\\\(x = 4\\\\\\)\\?",
            "Give a fraction or an exact decimal\\.",
        ],
        lambda n, q: diff(mp.sqrt, n[0], 3) / 6,
    ),
    "s12": asked(
        [
            "Consider the series below\\.",
            "\\\\sum_\\{n=0\\}\\^\\{\\\\infty\\} \\\\frac\\{n \\+ 1\\}\\{n!\\}",
            "What is its sum\\?",
        ],
        lambda n, q: option(q, mp.nsum(lambda k: (k + 1) / mp.factorial(k), [0, mp.inf])),
    ),
    "s14": asked(
        [
            "The function \\\\\\(f\\\\\\) equals its Taylor series about \\\\\\(x = 1\\\\\\) for every \\\\\\(x\\\\\\)\\. The table gives \\\\\\(f\\^\\{\\(n\\)\\}\\(1\\)\\\\\\), and the pattern continues\\.",
            "\\\\\\(n\\\\\\) \\| 0 \\| 1 \\| 2 \\| 3 \\| 4 \\| \\\\\\(f\\^\\{\\(n\\)\\}\\(1\\)\\\\\\) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?) \\| (4) \\| (8) \\| (16)",
            "What is \\\\\\(f\\\\left\\(1 \\+ \\\\ln 5\\\\right\\)\\\\\\)\\?",
        ],
        lambda n, q: mp.nsum(
            lambda k: (n[1] / n[0]) ** k * mp.log(5) ** k / mp.factorial(k), [0, mp.inf]
        ),
    ),
    "s15": asked(
        [
            "For a positive constant \\\\\\(k\\\\\\), the coefficient of \\\\\\(x\\^\\{4\\}\\\\\\) in the Maclaurin series for \\\\\\(f\\(x\\) = \\\\cos\\(kx\\)\\\\\\) is \\\\\\(\\\\dfrac\\{(-?\\d+(?:\\.\\d+)?)\\}\\{(-?\\d+(?:\\.\\d+)?)\\}\\\\\\)\\.",
            "What is \\\\\\(k\\\\\\)\\?",
        ],
        lambda n, q: root(lambda k: diff(lambda x: mp.cos(k * x), 0, 4) / 24 - n[0] / n[1], 1, 5),
    ),
    "s10": asked(
        [
            "The figure shows the coefficients \\\\\\(c_\\{n\\}\\\\\\) of the Maclaurin series of \\\\\\(f\\\\\\) for \\\\\\(n\\\\\\) from 0 to 6\\. The pattern goes on in the same way\\.",
            "Points \\(n, c_n\\), where c_n is the coefficient of x to the n in the Maclaurin series of f\\. c_0 = (-?\\d+(?:\\.\\d+)?), c_1 = (-?\\d+(?:\\.\\d+)?), c_2 = (-?\\d+(?:\\.\\d+)?), c_3 = (-?\\d+(?:\\.\\d+)?), c_4 = (-?\\d+(?:\\.\\d+)?), c_5 = (-?\\d+(?:\\.\\d+)?), c_6 = (-?\\d+(?:\\.\\d+)?)\\. Plot of the Maclaurin coefficients c_n of a function for n from 0 to 6\\.",
            "What is \\\\\\(f\\\\left\\(\\\\dfrac\\{(-?\\d+(?:\\.\\d+)?)\\}\\{(-?\\d+(?:\\.\\d+)?)\\}\\\\right\\)\\\\\\)\\?",
            "Give a fraction or a decimal to three places\\.",
        ],
        lambda n, q: (
            sum(n[k] * (n[7] / n[8]) ** k for k in range(7))
            + (n[7] / n[8]) ** 7 * (n[5] + n[6] * n[7] / n[8]) / (1 - (n[7] / n[8]) ** 2)
        ),
    ),
}
