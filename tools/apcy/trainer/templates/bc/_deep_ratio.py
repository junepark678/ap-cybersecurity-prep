"""Machine checks of the deeper hand-written questions of bc-u10-ratio."""

# ruff: noqa: E501

import mpmath as mp

from apcy.trainer.templates.bc._deep625 import asked

CHECKS = {
    "s05": asked(
        [
            "The figure shows the first terms of a series\\. The ratio of each term to the one before stays the same for every later term\\.",
            "Points \\(n, a_n\\): \\(1, (-?\\d+(?:\\.\\d+)?)\\), \\(2, (-?\\d+(?:\\.\\d+)?)\\), \\(3, (4)\\) and \\(4, (2)\\)\\. Plot of the first four terms of a series: 16, 8, 4 and 2\\.",
            "What is \\\\\\(\\\\lim_\\{n \\\\to \\\\infty\\} \\\\left\\|\\\\dfrac\\{a_\\{n\\+1\\}\\}\\{a_\\{n\\}\\}\\\\right\\|\\\\\\)\\?",
        ],
        lambda n, q: n[1] / n[0],
    ),
    "s08": asked(
        [
            "For \\\\\\(n \\\\ge 1\\\\\\),",
            "a_\\{n\\} = \\\\frac\\{1 \\\\cdot 3 \\\\cdot 5 \\\\cdots \\(2n\\-1\\)\\}\\{n! \\\\cdot (-?\\d+(?:\\.\\d+)?)\\^\\{n\\}\\}",
            "What is \\\\\\(\\\\lim_\\{n \\\\to \\\\infty\\} \\\\dfrac\\{a_\\{n\\+1\\}\\}\\{a_\\{n\\}\\}\\\\\\)\\?",
            "Give a fraction or a decimal to three places\\.",
        ],
        lambda n, q: mp.limit(lambda k: (2 * k + 1) / ((k + 1) * n[0]), mp.inf),
    ),
    "s14": asked(
        [
            "The ratio \\\\\\(\\\\dfrac\\{a_\\{n\\+1\\}\\}\\{a_\\{n\\}\\}\\\\\\) of a sequence of positive numbers approaches \\\\\\(\\\\dfrac\\{(-?\\d+(?:\\.\\d+)?)\\}\\{(-?\\d+(?:\\.\\d+)?)\\}\\\\\\)\\. Let \\\\\\(b_\\{n\\} = a_\\{2n\\}\\\\\\)\\.",
            "What is \\\\\\(\\\\lim \\\\dfrac\\{b_\\{n\\+1\\}\\}\\{b_\\{n\\}\\}\\\\\\)\\?",
        ],
        lambda n, q: (n[0] / n[1]) ** 2,
    ),
    "s09": asked(
        [
            "A series has the terms below\\.",
            "a_\\{n\\} = \\\\frac\\{(-?\\d+(?:\\.\\d+)?)\\^\\{n\\} \\+ (-?\\d+(?:\\.\\d+)?)\\^\\{n\\}\\}\\{(-?\\d+(?:\\.\\d+)?)\\^\\{n\\} \\+ (-?\\d+(?:\\.\\d+)?)\\^\\{n\\}\\}",
            "Which number does the quotient of each term by the one before it approach\\?",
            "Give a fraction or a decimal to three places\\.",
        ],
        lambda n, q: mp.mpf(max(n[0], n[1])) / max(n[2], n[3]),
    ),
}
