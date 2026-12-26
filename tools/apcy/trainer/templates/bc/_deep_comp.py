"""Machine checks of the deeper hand-written questions of bc-u10-comparison."""

# ruff: noqa: E501

import mpmath as mp

from apcy.trainer.templates.bc._deep625 import asked

CHECKS = {
    "s13": asked(
        [
            "Let \\\\\\(a_\\{n\\} = \\\\dfrac\\{n \\+ (-?\\d+(?:\\.\\d+)?)\\}\\{n\\^\\{3\\} \\- (-?\\d+(?:\\.\\d+)?)\\}\\\\\\) for \\\\\\(n \\\\ge 2\\\\\\)\\.",
            "What is the least whole number \\\\\\(C\\\\\\) with \\\\\\(a_\\{n\\} \\\\le \\\\dfrac\\{C\\}\\{n\\^\\{2\\}\\}\\\\\\) for every \\\\\\(n \\\\ge 2\\\\\\)\\?",
        ],
        lambda n, q: max(mp.ceil(k**2 * (k + n[0]) / (k**3 - n[1])) for k in range(2, 400)),
    ),
}
