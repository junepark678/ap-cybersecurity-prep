"""Machine checks of the deeper hand-written questions of bc-u10-taylor-polynomial."""

# ruff: noqa: E501

import mpmath as mp

from apcy.trainer.templates.bc._deep625 import asked, diff, formula, quad

CHECKS = {
    "s10": asked(
        [
            "The second\\-degree Taylor polynomial of \\\\\\(f\\\\\\) about \\\\\\(x = 1\\\\\\) is below\\.",
            "P\\(x\\) = (-?\\d+(?:\\.\\d+)?) \\+ (-?\\d+(?:\\.\\d+)?)\\(x \\- 1\\) \\- (-?\\d+(?:\\.\\d+)?)\\(x \\- 1\\)\\^\\{2\\}",
            "Using \\\\\\(P'\\\\\\), what is the estimate of \\\\\\(f'\\(1\\.1\\)\\\\\\)\\?",
        ],
        lambda n, q: diff(lambda x: n[0] + n[1] * (x - 1) - n[2] * (x - 1) ** 2, 1.1),
    ),
    "s11": asked(
        [
            "The graph of \\\\\\(f'\\\\\\) is a line near 1, and \\\\\\(f\\(1\\) = (-?\\d+(?:\\.\\d+)?)\\\\\\)\\.",
            "A graph of f′, the derivative of f\\. It is a straight line through the points \\(1, (-?\\d+(?:\\.\\d+)?)\\) and \\(3, (-?\\d+(?:\\.\\d+)?)\\)\\.",
            "Which is the second\\-degree Taylor polynomial of \\\\\\(f\\\\\\) about \\\\\\(x = 1\\\\\\)\\?",
        ],
        lambda n, q: next(
            k
            for k, c in q.options.items()
            if all(
                abs(
                    formula(c, x=mp.mpf(t))
                    - (n[0] + n[1] * (t - 1) + (n[2] - n[1]) / 2 * (t - 1) ** 2 / 2)
                )
                < 1e-9
                for t in (0, 2, 3)
            )
        ),
    ),
    "s12": asked(
        [
            "The second\\-degree Taylor polynomial of \\\\\\(f\\\\\\) about \\\\\\(x = (-?\\d+(?:\\.\\d+)?)\\\\\\) is written below in powers of \\\\\\(x\\\\\\)\\.",
            "P\\(x\\) = (-?\\d+(?:\\.\\d+)?)x\\^\\{2\\} \\- (-?\\d+(?:\\.\\d+)?)x \\+ (-?\\d+(?:\\.\\d+)?)",
            "What is \\\\\\(f'\\(3\\)\\\\\\)\\?",
        ],
        lambda n, q: diff(lambda x: n[1] * x**2 - n[2] * x + n[3], n[0]),
    ),
    "s13": asked(
        [
            "The function \\\\\\(f\\\\\\) has derivatives of all orders, with \\\\\\(f\\(0\\) = (-?\\d+(?:\\.\\d+)?)\\\\\\), \\\\\\(f'\\(0\\) = (-?\\d+(?:\\.\\d+)?)\\\\\\) and \\\\\\(f''\\(0\\) = (-?\\d+(?:\\.\\d+)?)\\\\\\)\\.",
            "What is \\\\\\(\\\\lim_\\{x \\\\to 0\\} \\\\dfrac\\{f\\(x\\) \\- (-?\\d+(?:\\.\\d+)?) \\- (-?\\d+(?:\\.\\d+)?)x\\}\\{x\\^\\{2\\}\\}\\\\\\)\\?",
        ],
        lambda n, q: diff(lambda x: n[0] + n[1] * x + n[2] * x**2 / 2 - n[3] - n[4] * x, 0, 2) / 2,
    ),
    "s14": asked(
        [
            "The table gives values for \\\\\\(f\\\\\\) at 0, and \\\\\\(g\\(x\\) = \\\\int_\\{0\\}\\^\\{x\\} f\\(t\\) \\\\, dt\\\\\\)\\.",
            "\\\\\\(f\\^\\{\\(n\\)\\}\\(0\\)\\\\\\) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?)",
            "What is the value at \\\\\\(x = 1\\\\\\) of the third\\-degree Taylor polynomial of \\\\\\(g\\\\\\) about 0\\?",
            "Give a fraction or a decimal to three places\\.",
        ],
        lambda n, q: quad(lambda t: n[0] + n[1] * t + n[2] / 2 * t**2, 0, 1),
    ),
}
