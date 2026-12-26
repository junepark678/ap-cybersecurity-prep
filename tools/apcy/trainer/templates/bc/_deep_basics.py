"""Machine checks of the deeper hand-written questions of bc-u10-series-basics."""

# ruff: noqa: E501

import mpmath as mp

from apcy.trainer.templates.bc._deep625 import asked, option

CHECKS = {
    "s06": asked(
        [
            "The figure shows partial sums of a series \\\\\\(\\\\sum a_\\{n\\}\\\\\\), and the plot goes on in the same way\\.",
            "Partial sums S_n plotted for n = 1 to 10\\. They rise, fall and rise by smaller and smaller amounts, closing in on the height 3, marked by a dashed line\\. The plot goes on in the same way\\. Plot of the partial sums of a series for n from 1 to 10, leveling off near 3\\.",
            "What is \\\\\\(\\\\lim_\\{n \\\\to \\\\infty\\} a_\\{n\\}\\\\\\)\\?",
        ],
        lambda n, q: mp.mpf(0),
    ),
    "s08": asked(
        [
            "The terms of a series are \\\\\\(a_\\{n\\} = \\\\dfrac\\{1\\}\\{n\\(n\\+1\\)\\}\\\\\\), and \\\\\\(S_\\{n\\}\\\\\\) is the sum of the first \\\\\\(n\\\\\\) terms\\.",
            "What is the least \\\\\\(n\\\\\\) with \\\\\\(S_\\{n\\} > (-?\\d+(?:\\.\\d+)?)\\\\\\)\\?",
        ],
        lambda n, q: next(
            k
            for k in range(1, 100)
            if sum(mp.mpf(1) / (j * (j + 1)) for j in range(1, k + 1)) > n[0] + mp.mpf("1e-12")
        ),
    ),
    "s10": asked(
        [
            "A series has \\\\\\(\\\\sum_\\{n=1\\}\\^\\{\\\\infty\\} a_\\{n\\} = (-?\\d+(?:\\.\\d+)?)\\\\\\)\\. The table gives its first two partial sums\\.",
            "\\\\\\(n\\\\\\) \\| 1 \\| 2 \\| \\\\\\(S_\\{n\\}\\\\\\) \\| (4) \\| (-?\\d+(?:\\.\\d+)?)",
            "What is \\\\\\(\\\\sum_\\{n=1\\}\\^\\{\\\\infty\\} 2a_\\{n\\+2\\}\\\\\\)\\?",
        ],
        lambda n, q: 2 * (n[0] - n[2]),
    ),
    "s11": asked(
        [
            "What is the sum of the series below\\?",
            "\\\\sum_\\{n=2\\}\\^\\{\\\\infty\\} \\\\ln\\\\left\\(1 \\- \\\\frac\\{1\\}\\{n\\^\\{2\\}\\}\\\\right\\)",
        ],
        lambda n, q: option(q, mp.log(mp.nprod(lambda k: 1 - 1 / k**2, [2, mp.inf]))),
    ),
    "s13": asked(
        [
            "The table gives values of \\\\\\(b_\\{n\\}\\\\\\), and \\\\\\(b_\\{n\\}\\\\\\) approaches (-?\\d+(?:\\.\\d+)?) as \\\\\\(n \\\\to \\\\infty\\\\\\)\\.",
            "\\\\\\(n\\\\\\) \\| 1 \\| 2 \\| 3 \\| 4 \\| \\\\\\(b_\\{n\\}\\\\\\) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?) \\| (4) \\| (3\\.4)",
            "What is \\\\\\(\\\\sum_\\{n=1\\}\\^\\{\\\\infty\\} \\(b_\\{n\\} \\- b_\\{n\\+2\\}\\)\\\\\\)\\?",
        ],
        lambda n, q: n[1] + n[2] - 2 * n[0],
    ),
}
