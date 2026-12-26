"""Machine checks of the deeper hand-written questions of bc-u10-integral-p."""

# ruff: noqa: E501

from apcy.trainer.templates.bc._deep625 import asked

CHECKS = {
    "s13": asked(
        [
            "The number \\\\\\(k\\\\\\) is a whole number\\.",
            "For how many \\\\\\(k\\\\\\) do both \\\\\\(\\\\sum n\\^\\{\\-k/(-?\\d+(?:\\.\\d+)?)\\}\\\\\\) and \\\\\\(\\\\sum n\\^\\{k/(-?\\d+(?:\\.\\d+)?) \\- (-?\\d+(?:\\.\\d+)?)\\}\\\\\\) converge\\?",
        ],
        lambda n, q: sum(1 for k in range(-100, 200) if k / n[0] > 1 and k / n[1] - n[2] < -1),
    ),
    "s15": asked(
        [
            "Consider the three series below\\.",
            "\\\\sum \\\\frac\\{1\\}\\{n\\^\\{p/(-?\\d+(?:\\.\\d+)?)\\}\\}, \\\\quad \\\\sum \\\\frac\\{1\\}\\{n\\^\\{p \\- (-?\\d+(?:\\.\\d+)?)\\}\\}, \\\\quad \\\\sum_\\{n=2\\}\\^\\{\\\\infty\\} \\\\frac\\{1\\}\\{n \\(\\\\ln n\\)\\^\\{p \\- (-?\\d+(?:\\.\\d+)?)\\}\\}",
            "What is the least whole number \\\\\\(p\\\\\\) for which all three converge\\?",
        ],
        lambda n, q: next(
            p for p in range(1, 100) if p / n[0] > 1 and p - n[1] > 1 and p - n[2] > 1
        ),
    ),
}
