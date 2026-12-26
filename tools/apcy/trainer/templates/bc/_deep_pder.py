"""Machine checks of the deeper hand-written questions of bc-u9-polar-derivative."""

# ruff: noqa: E501

import mpmath as mp

from apcy.trainer.templates.bc._deep625 import asked, diff, option

CHECKS = {
    "s08": asked(
        [
            "A polar curve \\\\\\(r = f\\(\\\\theta\\)\\\\\\) has \\\\\\(f\\\\left\\(\\\\dfrac\\{\\\\pi\\}\\{4\\}\\\\right\\) = (3)\\\\\\) and \\\\\\(f'\\\\left\\(\\\\dfrac\\{\\\\pi\\}\\{4\\}\\\\right\\) = (-?\\d+(?:\\.\\d+)?)\\\\\\)\\.",
            "What is the slope of the curve at \\\\\\(\\\\theta = \\\\dfrac\\{\\\\pi\\}\\{4\\}\\\\\\)\\?",
        ],
        lambda n, q: (
            (n[1] * mp.sin(mp.pi / 4) + n[0] * mp.cos(mp.pi / 4))
            / (n[1] * mp.cos(mp.pi / 4) - n[0] * mp.sin(mp.pi / 4))
        ),
    ),
    "s09": asked(
        [
            "The figure shows a polar curve \\\\\\(r = f\\(\\\\theta\\)\\\\\\) for \\\\\\(0 \\\\le \\\\theta \\\\le \\\\dfrac\\{\\\\pi\\}\\{2\\}\\\\\\)\\.",
            "A polar curve starts at the point on the positive x\\-axis at distance (-?\\d+(?:\\.\\d+)?) from the pole, marked at θ = 0, and ends at the point on the positive y\\-axis at distance (-?\\d+(?:\\.\\d+)?) from the pole, marked at θ = π/2\\. A polar curve from angle 0 to π/2 with its two end points marked\\.",
            "What is the average rate of change of \\\\\\(r\\\\\\) with respect to \\\\\\(\\\\theta\\\\\\) over this interval\\?",
        ],
        lambda n, q: option(q, (n[1] - n[0]) / (mp.pi / 2)),
    ),
    "s10": asked(
        [
            "The figure shows part of a polar curve \\\\\\(r = f\\(\\\\theta\\)\\\\\\) and the line tangent to it where \\\\\\(\\\\theta = \\\\dfrac\\{\\\\pi\\}\\{2\\}\\\\\\)\\.",
            "A polar curve crosses the positive y\\-axis at \\(0, (-?\\d+(?:\\.\\d+)?)\\), where θ = π/2\\. The tangent line drawn there passes through \\(0, 4\\) and \\((-?\\d+(?:\\.\\d+)?), 0\\)\\. A polar curve crossing the positive y\\-axis, with the tangent line there\\.",
            "What is \\\\\\(f'\\\\left\\(\\\\dfrac\\{\\\\pi\\}\\{2\\}\\\\right\\)\\\\\\)\\?",
            "Give a fraction or a decimal to three places\\.",
        ],
        lambda n, q: -((0 - n[0]) / n[1]) * n[0],
    ),
    "s12": asked(
        [
            "A particle moves along \\\\\\(r = (-?\\d+(?:\\.\\d+)?) \\- (-?\\d+(?:\\.\\d+)?)\\\\cos\\\\theta\\\\\\)\\. When \\\\\\(\\\\theta = \\\\dfrac\\{\\\\pi\\}\\{2\\}\\\\\\), its distance from the origin is increasing at (-?\\d+(?:\\.\\d+)?) units per second\\.",
            "What is \\\\\\(\\\\dfrac\\{dx\\}\\{dt\\}\\\\\\) at that moment\\?",
        ],
        lambda n, q: (
            diff(lambda u: (n[0] - n[1] * mp.cos(u)) * mp.cos(u), mp.pi / 2)
            * n[2]
            / diff(lambda u: n[0] - n[1] * mp.cos(u), mp.pi / 2)
        ),
    ),
    "s13": asked(
        [
            "A polar curve \\\\\\(r = f\\(\\\\theta\\)\\\\\\), with \\\\\\(x = r\\\\cos\\\\theta\\\\\\) and \\\\\\(y = r\\\\sin\\\\theta\\\\\\), has these derivatives at one angle\\.",
            "\\\\\\(\\\\theta\\\\\\) \\| \\\\\\(\\\\dfrac\\{dx\\}\\{d\\\\theta\\}\\\\\\) \\| \\\\\\(\\\\dfrac\\{dy\\}\\{d\\\\theta\\}\\\\\\) \\| \\\\\\(\\\\dfrac\\{\\\\pi\\}\\{3\\}\\\\\\) \\| (-?\\d+(?:\\.\\d+)?) \\| \\\\\\((-?\\d+(?:\\.\\d+)?)\\\\sqrt\\{3\\}\\\\\\)",
            "What is \\\\\\(f'\\\\left\\(\\\\dfrac\\{\\\\pi\\}\\{3\\}\\\\right\\)\\\\\\)\\?",
        ],
        lambda n, q: n[0] * mp.cos(mp.pi / 3) + n[1] * mp.sqrt(3) * mp.sin(mp.pi / 3),
    ),
    "s15": asked(
        [
            "Consider the polar curve \\\\\\(r = (-?\\d+(?:\\.\\d+)?) \\+ \\\\cos\\\\theta\\\\\\) for \\\\\\(0 \\\\le \\\\theta < 2\\\\pi\\\\\\), with its point at the pole included\\.",
            "At how many of its points is the tangent line vertical\\?",
        ],
        lambda n, q: sum(
            1
            for u in [0, 2 * mp.pi / 3, mp.pi, 4 * mp.pi / 3]
            if abs(diff(lambda v: (n[0] + mp.cos(v)) * mp.cos(v), u)) < 1e-9
            and abs(diff(lambda v: (n[0] + mp.cos(v)) * mp.sin(v), u)) > 1e-9
        ),
    ),
}
