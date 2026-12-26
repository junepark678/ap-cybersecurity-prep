"""Machine checks of the deeper hand-written questions of bc-u9-vector-calculus."""

# ruff: noqa: E501

from apcy.trainer.templates.bc._deep625 import asked, diff, quad, root

CHECKS = {
    "s06": asked(
        [
            "Let \\\\\\(r\\(t\\) = \\\\left\\\\langle f\\(t\\), g\\(t\\) \\\\right\\\\rangle\\\\\\)\\. The graph of \\\\\\(f\\\\\\) is solid and the graph of \\\\\\(g\\\\\\) is dashed\\.",
            "Two straight lines on axes with t across\\. f\\(t\\), solid, goes through \\(0, (5)\\) and \\(4, (1)\\)\\. g\\(t\\), dashed, goes through \\(0, (-?\\d+(?:\\.\\d+)?)\\) and \\(4, (-?\\d+(?:\\.\\d+)?)\\)\\. Graphs of the two components f and g of a vector function, two straight lines\\.",
            "What is the second component of \\\\\\(r'\\((2)\\)\\\\\\)\\?",
        ],
        lambda n, q: (n[3] - n[2]) / 4,
    ),
    "s08": asked(
        [
            "A vector function is defined in two pieces and is differentiable at \\\\\\(t = 1\\\\\\)\\.",
            "r\\(t\\) = \\\\left\\\\langle t\\^\\{2\\}, (-?\\d+(?:\\.\\d+)?)t\\^\\{2\\} \\\\right\\\\rangle \\\\text\\{ for \\} t < 1, \\\\quad r\\(t\\) = \\\\left\\\\langle at \\+ b, ct \\+ d \\\\right\\\\rangle \\\\text\\{ for \\} t \\\\ge 1",
            "What is \\\\\\(b \\+ d\\\\\\)\\?",
        ],
        lambda n, q: (1 - 2) + (n[0] - 2 * n[0]),
    ),
    "s09": asked(
        [
            "The graphs show the two components of \\\\\\(r'\\(t\\)\\\\\\), and \\\\\\(r\\(0\\) = \\\\left\\\\langle (3), (-?\\d+(?:\\.\\d+)?) \\\\right\\\\rangle\\\\\\)\\.",
            "Axes with t across\\. The first component of r′\\(t\\), solid, is the straight line from \\(0, (1)\\) to \\(4, (1)\\)\\. The second component, dashed, is the straight segment from \\(0, (-?\\d+(?:\\.\\d+)?)\\) to \\(2, (-?\\d+(?:\\.\\d+)?)\\) followed by the straight segment from \\(2, 2\\) to \\(4, (-?\\d+(?:\\.\\d+)?)\\)\\. Graphs of the components x′\\(t\\) and y′\\(t\\) of r′\\(t\\) from t = 0 to t = 4\\.",
            "What is the second component of \\\\\\(r\\(4\\)\\\\\\)\\?",
        ],
        lambda n, q: (
            n[1]
            + quad(
                lambda t: (
                    n[4] + (n[5] - n[4]) * t / 2 if t < 2 else n[5] + (n[6] - n[5]) * (t - 2) / 2
                ),
                0,
                2,
                4,
            )
        ),
    ),
    "s11": asked(
        [
            "For a positive constant \\\\\\(k\\\\\\),",
            "\\\\int_\\{0\\}\\^\\{k\\} \\\\left\\\\langle 2t, 3t\\^\\{2\\} \\\\right\\\\rangle \\\\, dt = \\\\left\\\\langle m, (-?\\d+(?:\\.\\d+)?) \\\\right\\\\rangle",
            "What is m\\?",
        ],
        lambda n, q: root(lambda k: quad(lambda t: 3 * t**2, 0, k) - n[0], 0.1, 10) ** 2,
    ),
    "s13": asked(
        [
            "A vector function has \\\\\\(r'\\(t\\) = \\\\left\\\\langle kt, 6t\\^\\{2\\} \\\\right\\\\rangle\\\\\\) and \\\\\\(r\\(0\\) = \\\\left\\\\langle 0, (-?\\d+(?:\\.\\d+)?) \\\\right\\\\rangle\\\\\\), where \\\\\\(k\\\\\\) is a constant\\. The point \\\\\\(r\\((-?\\d+(?:\\.\\d+)?)\\)\\\\\\) lies on the line \\\\\\(y = (-?\\d+(?:\\.\\d+)?)x \\- (-?\\d+(?:\\.\\d+)?)\\\\\\)\\.",
            "What is k\\?",
        ],
        lambda n, q: root(
            lambda k: (
                n[0]
                + quad(lambda t: 6 * t**2, 0, n[1])
                - (n[2] * quad(lambda t: k * t, 0, n[1]) - n[3])
            ),
            0,
            10,
        ),
    ),
    "s14": asked(
        [
            "The graph shows the first component of \\\\\\(r\\(t\\)\\\\\\)\\.",
            "The first component of r\\(t\\) is graphed against t\\. It is the straight segment from \\(0, (-?\\d+(?:\\.\\d+)?)\\) to \\(2, (-?\\d+(?:\\.\\d+)?)\\) followed by the straight segment from \\(2, 0\\) to \\(5, (-?\\d+(?:\\.\\d+)?)\\)\\. Graph of the first component of r\\(t\\) from t = 0 to t = 5, shaped like a V\\.",
            "What is the first component of \\\\\\(\\\\int_\\{0\\}\\^\\{5\\} r\\(t\\) \\\\, dt\\\\\\)\\?",
        ],
        lambda n, q: quad(
            lambda t: n[0] + (n[1] - n[0]) * t / 2 if t < 2 else n[2] * (t - 2) / 3, 0, 2, 5
        ),
    ),
    "s15": asked(
        [
            "Let \\\\\\(r\\(t\\) = \\\\left\\\\langle t \\+ (-?\\d+(?:\\.\\d+)?), t\\^\\{2\\} \\+ (-?\\d+(?:\\.\\d+)?) \\\\right\\\\rangle\\\\\\)\\.",
            "At what \\\\\\(t > 0\\\\\\) is \\\\\\(r'\\(t\\)\\\\\\) parallel to \\\\\\(r\\(t\\)\\\\\\)\\?",
        ],
        lambda n, q: root(
            lambda t: (
                diff(lambda s: s + n[0], t) * (t**2 + n[1])
                - diff(lambda s: s**2 + n[1], t) * (t + n[0])
            ),
            0.5,
            10,
        ),
    ),
}
