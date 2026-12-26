"""Machine checks of the deeper hand-written questions of bc-u9-polar-area-between."""

# ruff: noqa: E501

import mpmath as mp

from apcy.trainer.templates.bc._deep625 import asked, option, quad

CHECKS = {
    "s06": asked(
        [
            "The continuous functions \\\\\\(f\\\\\\) and \\\\\\(g\\\\\\) satisfy \\\\\\(0 < g\\(\\\\theta\\) < f\\(\\\\theta\\)\\\\\\) for \\\\\\(0 \\\\le \\\\theta \\\\le \\\\pi\\\\\\), and",
            "\\\\int_\\{0\\}\\^\\{\\\\pi\\} f\\(\\\\theta\\)\\^\\{2\\} \\\\, d\\\\theta = (-?\\d+(?:\\.\\d+)?), \\\\qquad \\\\int_\\{0\\}\\^\\{\\\\pi\\} g\\(\\\\theta\\)\\^\\{2\\} \\\\, d\\\\theta = (-?\\d+(?:\\.\\d+)?)",
            "What is the area between the curves \\\\\\(r = f\\(\\\\theta\\)\\\\\\) and \\\\\\(r = g\\(\\\\theta\\)\\\\\\) over these angles\\?",
        ],
        lambda n, q: (n[0] - n[1]) / 2,
    ),
    "s08": asked(
        [
            "The table gives two radii at the midpoints of three equal parts of \\\\\\(0 \\\\le \\\\theta \\\\le \\\\pi\\\\\\)\\.",
            "\\\\\\(\\\\theta\\\\\\) \\| \\\\\\(\\\\dfrac\\{\\\\pi\\}\\{6\\}\\\\\\) \\| \\\\\\(\\\\dfrac\\{\\\\pi\\}\\{2\\}\\\\\\) \\| \\\\\\(\\\\dfrac\\{5\\\\pi\\}\\{6\\}\\\\\\) \\| outer r \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?) \\| inner r \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?) \\| (-?\\d+(?:\\.\\d+)?)",
            "Using a midpoint sum, what is the estimate of the area between the two curves\\?",
        ],
        lambda n, q: option(q, sum(n[i] ** 2 - n[i + 3] ** 2 for i in range(3)) * mp.pi / 6),
    ),
    "s09": asked(
        [
            "For a constant \\\\\\(c > (-?\\d+(?:\\.\\d+)?)\\\\\\), the area between the circles \\\\\\(r = c\\\\\\) and \\\\\\(r = 2\\\\\\) equals the area inside \\\\\\(r = 2\\\\\\)\\.",
            "What is \\\\\\(c\\\\\\)\\?",
        ],
        lambda n, q: option(q, mp.sqrt(2 * n[0] ** 2)),
    ),
    "s12": asked(
        [
            "The figure shows \\\\\\(r = 2\\\\cos 2\\\\theta\\\\\\) and \\\\\\(r = 1\\\\\\)\\.",
            "The rose r = 2 cos 2θ has four petals of length 2 along the axes\\. The circle r = 1 is centered at the pole\\. The four parts of the petals that lie outside the circle are shaded\\. A four\\-petaled rose and the circle of radius 1\\. The parts of the petals outside the circle are shaded\\.",
            "What is the total area of the shaded regions\\?",
        ],
        lambda n, q: option(
            q, 4 * quad(lambda t: (4 * mp.cos(2 * t) ** 2 - 1) / 2, -mp.pi / 6, mp.pi / 6)
        ),
    ),
    "s13": asked(
        [
            "The curve \\\\\\(r = (-?\\d+(?:\\.\\d+)?)\\\\sin 3\\\\theta\\\\\\) lies inside the circle \\\\\\(r = (-?\\d+(?:\\.\\d+)?)\\\\\\)\\.",
            "The area inside the circle and outside the curve is \\\\\\(k\\\\pi\\\\\\)\\. What is \\\\\\(k\\\\\\)\\?",
        ],
        lambda n, q: (
            (n[1] ** 2 * mp.pi - quad(lambda t: (n[0] * mp.sin(3 * t)) ** 2 / 2, 0, mp.pi)) / mp.pi
        ),
    ),
    "s14": asked(
        [
            "The graphs show \\\\\\(r = f\\(\\\\theta\\)\\\\\\), solid, and \\\\\\(r = g\\(\\\\theta\\)\\\\\\), dashed\\. The function \\\\\\(f\\\\\\) has the form \\\\\\(a \\+ b\\\\cos\\\\theta\\\\\\), and \\\\\\(g\\\\\\) is constant\\.",
            "Graphs with θ across\\. f, solid, falls from (-?\\d+(?:\\.\\d+)?) at θ = 0 through (-?\\d+(?:\\.\\d+)?) at θ = π/2 to (-?\\d+(?:\\.\\d+)?) at θ = π, and has the form a \\+ b cos θ\\. g, dashed, is level at the height (-?\\d+(?:\\.\\d+)?)\\. Graphs of r = f\\(θ\\) and r = g\\(θ\\) against θ from 0 to π\\. They cross at π/2\\.",
            "What is the total area of the regions between the two polar curves for \\\\\\(0 \\\\le \\\\theta \\\\le \\\\pi\\\\\\)\\?",
        ],
        lambda n, q: quad(
            lambda t: abs((n[1] + (n[0] - n[2]) / 2 * mp.cos(t)) ** 2 - n[3] ** 2) / 2,
            0,
            mp.pi / 2,
            mp.pi,
        ),
    ),
    "s15": asked(
        [
            "The shaded region is bounded by the spiral \\\\\\(r = \\\\theta\\\\\\), \\\\\\(0 \\\\le \\\\theta \\\\le \\\\pi\\\\\\), the circle \\\\\\(r = \\\\pi\\\\\\) and the positive x\\-axis\\.",
            "The spiral r = θ for 0 ≤ θ ≤ π starts at the pole and ends on the negative x\\-axis\\. The half circle centered at the pole with the same end point runs above it, from the positive x\\-axis to the negative x\\-axis\\. The region bounded by the half circle, the spiral and the positive x\\-axis is shaded\\. The spiral r = θ and part of the circle that meets it on the negative x\\-axis\\. The region between them above the x\\-axis is shaded\\.",
            "Its area is \\\\\\(k\\\\pi\\^\\{3\\}\\\\\\)\\. What is \\\\\\(k\\\\\\)\\?",
            "Give a fraction or a decimal to three places\\.",
        ],
        lambda n, q: quad(lambda t: (mp.pi**2 - t**2) / 2, 0, mp.pi) / mp.pi**3,
    ),
}
