"""Machine checks of the deeper hand-written questions of bc-u9-parametric-arc-length."""

# ruff: noqa: E501

import mpmath as mp

from apcy.trainer.templates.bc._deep625 import asked, option, quad, root

CHECKS = {
    "s07": asked(
        [
            "The figure shows a curve with its two end points\\.",
            "A smooth curve starts at the point \\((-?\\d+(?:\\.\\d+)?), (-?\\d+(?:\\.\\d+)?)\\) and ends at the point \\((-?\\d+(?:\\.\\d+)?), (-?\\d+(?:\\.\\d+)?)\\), wandering above and below the straight line between them\\. A curve from the point \\(−2, −1\\) to the point \\(4, 7\\)\\.",
            "What can the length of the curve not be smaller than\\?",
        ],
        lambda n, q: mp.sqrt((n[2] - n[0]) ** 2 + (n[3] - n[1]) ** 2),
    ),
    "s09": asked(
        [
            "The graphs show the derivatives of the coordinates of a curve\\.",
            "Graphs against t\\. x′\\(t\\), solid, is (-?\\d+(?:\\.\\d+)?) for 0 ≤ t < (-?\\d+(?:\\.\\d+)?) and (-?\\d+(?:\\.\\d+)?) for 2 < t ≤ (-?\\d+(?:\\.\\d+)?)\\. y′\\(t\\), dashed, is (-?\\d+(?:\\.\\d+)?) for 0 ≤ t < 2 and (-?\\d+(?:\\.\\d+)?) for 2 < t ≤ 3\\. Graphs of x′\\(t\\) and y′\\(t\\), each constant on two intervals\\.",
            "What is the length of the curve for \\\\\\(0 \\\\le t \\\\le 3\\\\\\)\\?",
        ],
        lambda n, q: (
            mp.sqrt(n[0] ** 2 + n[4] ** 2) * n[1] + mp.sqrt(n[2] ** 2 + n[5] ** 2) * (n[3] - n[1])
        ),
    ),
    "s12": asked(
        [
            "A curve is given by \\\\\\(x = t\\^\\{2\\}\\\\\\), \\\\\\(y = t\\^\\{3\\}\\\\\\) for \\\\\\(\\-1 \\\\le t \\\\le 1\\\\\\)\\.",
            "What is its length\\?",
        ],
        lambda n, q: option(q, quad(lambda t: mp.sqrt(4 * t**2 + 9 * t**4), -1, 0, 1)),
    ),
    "s14": asked(
        [
            "A curve is given by \\\\\\(x = \\\\dfrac\\{t\\^\\{3\\}\\}\\{3\\} \\- t\\\\\\), \\\\\\(y = t\\^\\{2\\}\\\\\\)\\. Its length for \\\\\\(0 \\\\le t \\\\le T\\\\\\) is \\\\\\(\\\\dfrac\\{(-?\\d+(?:\\.\\d+)?)\\}\\{(-?\\d+(?:\\.\\d+)?)\\}\\\\\\)\\.",
            "What is \\\\\\(T\\\\\\)\\?",
        ],
        lambda n, q: root(
            lambda T: quad(lambda t: mp.sqrt((t**2 - 1) ** 2 + (2 * t) ** 2), 0, T) - n[0] / n[1],
            0.1,
            10,
        ),
    ),
}
