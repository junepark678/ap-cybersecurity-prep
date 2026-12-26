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
    "s10": asked(
        [
            "The figure shows the first five coefficients of the Maclaurin series of \\\\\\(f\\\\\\)\\.",
            "Points \\(n, c_n\\), where c_n is the coefficient of x to the n in the Maclaurin series of f\\. c_0 = (-?\\d+(?:\\.\\d+)?), c_1 = (-?\\d+(?:\\.\\d+)?), c_2 = (-?\\d+(?:\\.\\d+)?), c_3 = (-?\\d+(?:\\.\\d+)?), c_4 = (-?\\d+(?:\\.\\d+)?)\\.",
            "What is \\\\\\(f'''\\(0\\)\\\\\\)\\?",
        ],
        lambda n, q: 6 * n[3],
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
            "\\\\\\(f\\^\\{\\(n\\)\\}\\(1\\)\\\\\\) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?)",
            "What is \\\\\\(f\\\\left\\(1 \\+ \\\\dfrac\\{\\\\ln 3\\}\\{2\\}\\\\right\\)\\\\\\)\\?",
        ],
        lambda n, q: mp.nsum(
            lambda k: (n[1] / n[0]) ** k * (mp.log(3) / 2) ** k / mp.factorial(k), [0, mp.inf]
        ),
    ),
    "s15": asked(
        [
            "For a positive constant \\\\\\(k\\\\\\), the coefficient of \\\\\\(x\\^\\{4\\}\\\\\\) in the Maclaurin series for \\\\\\(f\\(x\\) = \\\\cos\\(kx\\)\\\\\\) is \\\\\\(\\\\dfrac\\{(-?\\d+(?:\\.\\d+)?)\\}\\{(-?\\d+(?:\\.\\d+)?)\\}\\\\\\)\\.",
            "What is \\\\\\(k\\\\\\)\\?",
        ],
        lambda n, q: root(lambda k: diff(lambda x: mp.cos(k * x), 0, 4) / 24 - n[0] / n[1], 1, 3),
    ),
}
