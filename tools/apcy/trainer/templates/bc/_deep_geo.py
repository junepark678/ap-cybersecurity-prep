"""Machine checks of the deeper hand-written questions of bc-u10-geometric."""

# ruff: noqa: E501

import mpmath as mp

from apcy.trainer.templates.bc._deep625 import asked

CHECKS = {
    "s06": asked(
        [
            "The table gives three terms of a geometric series \\\\\\(\\\\sum_\\{n=1\\}\\^\\{\\\\infty\\} a_\\{n\\}\\\\\\)\\.",
            "\\\\\\(n\\\\\\) \\| 2 \\| 3 \\| 4 \\| \\\\\\(a_\\{n\\}\\\\\\) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?) \\| \\\\\\(\\\\dfrac\\{(16)\\}\\{(3)\\}\\\\\\)",
            "What is the sum of the series\\?",
        ],
        lambda n, q: (n[0] / (n[1] / n[0])) / (1 - n[1] / n[0]),
    ),
    "s08": asked(
        [
            "The figure shows the first three partial sums of a geometric series\\.",
            "Points plotted against n\\. The first partial sum is (-?\\d+(?:\\.\\d+)?) at n = 1, the second is (-?\\d+(?:\\.\\d+)?) at n = 2, and the third is (37) at n = 3\\. Plot of the first three partial sums of a series: 16, 28 and 37\\.",
            "What is the sum of the series\\?",
        ],
        lambda n, q: n[0] / (1 - (n[1] - n[0]) / n[0]),
    ),
    "s09": asked(
        [
            "A geometric series \\\\\\(\\\\sum_\\{n=1\\}\\^\\{\\\\infty\\} a_\\{n\\}\\\\\\) has \\\\\\(a_\\{2\\} = (-?\\d+(?:\\.\\d+)?)\\\\\\) and \\\\\\(a_\\{5\\} = \\\\dfrac\\{(-?\\d+(?:\\.\\d+)?)\\}\\{(-?\\d+(?:\\.\\d+)?)\\}\\\\\\)\\.",
            "What is the sum of the series\\?",
        ],
        lambda n, q: (n[0] / mp.cbrt((n[1] / n[2]) / n[0])) / (1 - mp.cbrt((n[1] / n[2]) / n[0])),
    ),
    "s10": asked(
        [
            "The figure shows the first squares of a pattern that goes on without end\\. Each square joins the midpoints of the sides of the one before\\.",
            "A square with side (-?\\d+(?:\\.\\d+)?)\\. Inside it a second square joins the midpoints of its sides, a third joins the midpoints of the second, and so on without end\\. Squares nested inside one another, each joining the midpoints of the sides of the one before\\.",
            "What is the sum of the areas of all the squares\\?",
        ],
        lambda n, q: n[0] ** 2 * mp.nsum(lambda k: mp.mpf(1) / 2**k, [0, mp.inf]),
    ),
    "s11": asked(
        [
            "For the series below, let \\\\\\(S\\\\\\) be its sum and \\\\\\(S_\\{N\\}\\\\\\) the sum of its first \\\\\\(N\\\\\\) terms\\.",
            "12 \\+ 6 \\+ 3 \\+ 1\\.5 \\+ \\\\cdots",
            "What is the least \\\\\\(N\\\\\\) with \\\\\\(S \\- S_\\{N\\} < (-?\\d+(?:\\.\\d+)?)\\\\\\)\\?",
        ],
        lambda n, q: next(
            N for N in range(1, 60) if 24 - sum(mp.mpf(12) / 2**k for k in range(N)) < float(n[0])
        ),
    ),
    "s13": asked(
        [
            "A geometric series has sum (-?\\d+(?:\\.\\d+)?), and the sum of its first two terms is (-?\\d+(?:\\.\\d+)?)\\.",
            "What is the greatest possible value of its first term\\?",
        ],
        lambda n, q: max(n[0] * (1 - s * mp.sqrt(1 - n[1] / n[0])) for s in (1, -1)),
    ),
    "s14": asked(
        [
            "The terms of the series below alternate between two patterns that continue\\.",
            "6 \\+ 3 \\+ 2 \\+ 1 \\+ \\\\frac\\{2\\}\\{3\\} \\+ \\\\frac\\{1\\}\\{3\\} \\+ \\\\cdots",
            "What is its sum\\?",
        ],
        lambda n, q: mp.nsum(lambda k: (6 + 3) / mp.mpf(3) ** k, [0, mp.inf]),
    ),
    "s15": asked(
        [
            "The figure shows the curve \\\\\\(y = 2\\^\\{\\-x\\}\\\\\\) and the first rectangles of a row that goes on in the same way without end\\.",
            "The curve y = 2 to the power −x, with rectangles of width (-?\\d+(?:\\.\\d+)?) side by side from x = 0 on, continuing without end\\. Each rectangle has the height of the curve at its left edge\\. Rectangles of width 2 along a falling curve y = 2\\^\\(\\-x\\), each as high as the curve at its left edge\\.",
            "What is the total area of all the rectangles\\?",
            "Give a fraction or a decimal to three places\\.",
        ],
        lambda n, q: mp.nsum(lambda k: n[0] * mp.mpf(2) ** (-n[0] * k), [0, mp.inf]),
    ),
}
