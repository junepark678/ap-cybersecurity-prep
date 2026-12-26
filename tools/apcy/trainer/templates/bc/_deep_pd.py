"""Machine checks of the deeper hand-written questions of bc-u9-parametric-derivative."""

# ruff: noqa: E501

from apcy.trainer.templates.bc._deep625 import asked, diff, root

CHECKS = {
    "s06": asked(
        [
            "The graphs of \\\\\\(x\\(t\\)\\\\\\) and \\\\\\(y\\(t\\)\\\\\\) for a curve are lines\\. \\\\\\(x\\(t\\)\\\\\\) is solid and \\\\\\(y\\(t\\)\\\\\\) is dashed\\.",
            "Two straight lines on axes with t across\\. x\\(t\\), solid, goes through \\(1, (-?\\d+(?:\\.\\d+)?)\\) and \\(3, (-?\\d+(?:\\.\\d+)?)\\)\\. y\\(t\\), dashed, goes through \\(1, (-?\\d+(?:\\.\\d+)?)\\) and \\(3, (-?\\d+(?:\\.\\d+)?)\\)\\. Graphs of x\\(t\\) and y\\(t\\) for t from 0 to 4, two line segments\\.",
            "What is the slope of the curve at \\\\\\(t = (2)\\\\\\)\\?",
        ],
        lambda n, q: ((n[3] - n[2]) / 2) / ((n[1] - n[0]) / 2),
    ),
    "s07": asked(
        [
            "The line tangent to a curve at the point where \\\\\\(t = 2\\\\\\) is \\\\\\(y = (-?\\d+(?:\\.\\d+)?) \\- (-?\\d+(?:\\.\\d+)?)x\\\\\\)\\. At that time \\\\\\(x\\(2\\) = (-?\\d+(?:\\.\\d+)?)\\\\\\)\\.",
            "What is \\\\\\(y\\(2\\)\\\\\\)\\?",
        ],
        lambda n, q: n[0] - n[1] * n[2],
    ),
    "s08": asked(
        [
            "A curve is given by \\\\\\(x = t\\^\\{2\\} \\+ kt\\\\\\) and \\\\\\(y = t\\^\\{3\\}\\\\\\), where \\\\\\(k\\\\\\) is a constant\\. The line tangent to the curve at \\\\\\(t = (-?\\d+(?:\\.\\d+)?)\\\\\\) is parallel to the line \\\\\\(y = (-?\\d+(?:\\.\\d+)?)x \\+ 5\\\\\\)\\.",
            "What is k\\?",
        ],
        lambda n, q: 3 * n[0] ** 2 / n[1] - 2 * n[0],
    ),
    "s09": asked(
        [
            "A curve is shown with its tangent line at the point \\\\\\(P\\\\\\), where \\\\\\(t = 1\\\\\\)\\.",
            "A curve in the xy\\-plane bends upward through the point \\(2, 3\\), marked P, where t = 1\\. The straight line tangent there is drawn through \\(0, (-?\\d+(?:\\.\\d+)?)\\) and \\((-?\\d+(?:\\.\\d+)?), 0\\)\\. A curve with its tangent line at the point where t = 1\\.",
            "At \\\\\\(t = 1\\\\\\), \\\\\\(\\\\dfrac\\{dx\\}\\{dt\\} = (-?\\d+(?:\\.\\d+)?)\\\\\\)\\. What is \\\\\\(\\\\dfrac\\{dy\\}\\{dt\\}\\\\\\) at \\\\\\(t = 1\\\\\\)\\?",
        ],
        lambda n, q: (0 - n[0]) / n[1] * n[2],
    ),
    "s11": asked(
        [
            "The table gives points of a curve for three times\\.",
            "\\\\\\(t\\\\\\) \\| \\\\\\(x\\(t\\)\\\\\\) \\| \\\\\\(y\\(t\\)\\\\\\) \\| (2) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?) \\| (3) \\| (5) \\| (13) \\| (4) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?)",
            "Using the times 2 and 4, what is the best estimate of the slope of the curve at \\\\\\(t = 3\\\\\\)\\?",
        ],
        lambda n, q: (n[8] - n[2]) / (n[7] - n[1]),
    ),
    "s12": asked(
        [
            "A curve is given by the parametric equations below\\.",
            "x = t\\^\\{2\\}, \\\\quad y = t\\^\\{3\\}",
            "For which \\\\\\(t\\\\\\) with \\\\\\(0 < t < (-?\\d+(?:\\.\\d+)?)\\\\\\) is the tangent line parallel to the line through the points of the curve at \\\\\\(t = 0\\\\\\) and \\\\\\(t = 2\\\\\\)\\?",
            "Give a fraction or a decimal to three places\\.",
        ],
        lambda n, q: root(
            lambda t: diff(lambda s: s**3, t) / diff(lambda s: s**2, t) - (n[0] ** 3) / (n[0] ** 2),
            0.1,
            1.9,
        ),
    ),
    "s13": asked(
        [
            "A curve has the derivatives drawn here: \\\\\\(x'\\(t\\)\\\\\\) solid, \\\\\\(y'\\(t\\)\\\\\\) dashed\\.",
            "Two straight lines on axes with t across\\. x′\\(t\\), solid, goes through \\(0, (-?\\d+(?:\\.\\d+)?)\\) and \\(4, (-?\\d+(?:\\.\\d+)?)\\)\\. y′\\(t\\), dashed, goes through \\(0, (-?\\d+(?:\\.\\d+)?)\\) and \\(4, (-?\\d+(?:\\.\\d+)?)\\)\\. Graphs of x′\\(t\\) and y′\\(t\\) for t from 0 to 4, two straight lines\\.",
            "There is one time at which the tangent to the curve rises 2 units for each unit to the right\\. Find that time\\.",
        ],
        lambda n, q: root(
            lambda t: (n[2] + (n[3] - n[2]) / 4 * t) - 2 * (n[0] + (n[1] - n[0]) / 4 * t), 0, 4
        ),
    ),
    "s14": asked(
        [
            "A curve is given by \\\\\\(x = t\\^\\{3\\}\\\\\\) and \\\\\\(y = t\\^\\{2\\}\\\\\\)\\.",
            "At which time \\\\\\(t \\\\neq 0\\\\\\) is the tangent line perpendicular to the tangent line at \\\\\\(t = (-?\\d+(?:\\.\\d+)?)\\\\\\)\\?",
            "Give a fraction or a decimal to three places\\.",
        ],
        lambda n, q: root(lambda t: (2 / (3 * t)) * (2 / (3 * float(n[0]))) + 1, -1, -0.01),
    ),
}
