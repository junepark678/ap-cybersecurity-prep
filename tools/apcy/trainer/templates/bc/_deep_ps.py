"""Machine checks of the deeper hand-written questions of bc-u9-parametric-second."""

# ruff: noqa: E501

from apcy.trainer.templates.bc._deep625 import asked, diff, root

CHECKS = {
    "s10": asked(
        [
            "A curve is given by \\\\\\(x = t\\^\\{2\\}\\\\\\) and \\\\\\(y = t\\^\\{3\\} \\+ kt\\\\\\) with \\\\\\(t > 0\\\\\\), where \\\\\\(k\\\\\\) is a constant\\. At \\\\\\(t = (-?\\d+(?:\\.\\d+)?)\\\\\\), \\\\\\(\\\\dfrac\\{d\\^\\{2\\}y\\}\\{dx\\^\\{2\\}\\} = 0\\\\\\)\\.",
            "What is k\\?",
        ],
        lambda n, q: root(lambda k: diff(lambda t: (3 * t**2 + k) / (2 * t), n[0]), 0.5, 40),
    ),
    "s11": asked(
        [
            "A curve is given by \\\\\\(x = t\\^\\{3\\}\\\\\\) and \\\\\\(y = t\\^\\{5\\}\\\\\\)\\.",
            "For which \\\\\\(t > 0\\\\\\) is \\\\\\(\\\\dfrac\\{d\\^\\{2\\}y\\}\\{dx\\^\\{2\\}\\} = \\\\dfrac\\{(-?\\d+(?:\\.\\d+)?)\\}\\{(-?\\d+(?:\\.\\d+)?)\\}\\\\\\)\\?",
        ],
        lambda n, q: root(
            lambda t: (
                diff(lambda s: diff(lambda u: u**5, s) / diff(lambda u: u**3, s), t)
                / diff(lambda u: u**3, t)
                - n[0] / n[1]
            ),
            0.5,
            20,
        ),
    ),
    "s12": asked(
        [
            "The table gives values for a curve whose coordinates are twice differentiable functions of \\\\\\(t\\\\\\)\\.",
            "\\\\\\(t\\\\\\) \\| \\\\\\(x\\\\\\) \\| \\\\\\(\\\\dfrac\\{dy\\}\\{dx\\}\\\\\\) \\| (1\\.9) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?) \\| (2\\.0) \\| (5\\.0) \\| (1\\.40) \\| (2\\.1) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?)",
            "What is the best estimate of \\\\\\(\\\\dfrac\\{d\\^\\{2\\}y\\}\\{dx\\^\\{2\\}\\}\\\\\\) at \\\\\\(t = 2\\\\\\) from the times 1\\.9 and 2\\.1\\?",
        ],
        lambda n, q: (n[8] - n[2]) / (n[7] - n[1]),
    ),
    "s14": asked(
        [
            "At \\\\\\(t = 1\\\\\\) a curve has \\\\\\(\\\\dfrac\\{dx\\}\\{dt\\} = (-?\\d+(?:\\.\\d+)?)\\\\\\), \\\\\\(\\\\dfrac\\{d\\^\\{2\\}x\\}\\{dt\\^\\{2\\}\\} = (-?\\d+(?:\\.\\d+)?)\\\\\\), \\\\\\(\\\\dfrac\\{dy\\}\\{dt\\} = (-?\\d+(?:\\.\\d+)?)\\\\\\) and \\\\\\(\\\\dfrac\\{d\\^\\{2\\}y\\}\\{dx\\^\\{2\\}\\} = (-?\\d+(?:\\.\\d+)?)\\\\\\)\\.",
            "What is \\\\\\(\\\\dfrac\\{d\\^\\{2\\}y\\}\\{dt\\^\\{2\\}\\}\\\\\\) at \\\\\\(t = 1\\\\\\)\\?",
        ],
        lambda n, q: root(lambda a: (a * n[0] - n[2] * n[1]) / n[0] ** 3 - n[3], -100, 100),
    ),
}
