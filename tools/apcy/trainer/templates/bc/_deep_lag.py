"""Machine checks of the deeper hand-written questions of bc-u10-lagrange."""

# ruff: noqa: E501

import mpmath as mp

from apcy.trainer.templates.bc._deep625 import asked


def _s13(n, q):
    """The integral of the bound M x^3 / 3! over the interval of the two integrals."""
    m, end, low, high, low_again, high_again = n
    if (low, high) != (low_again, high_again) or not 0 <= low < high <= end:
        raise ValueError("the two integrals differ, or leave the interval of the bound")
    return mp.quad(lambda t: m * t**3 / 6, [low, high])


CHECKS = {
    "s11": asked(
        [
            "Let \\\\\\(P_\\{1\\}\\\\\\) and \\\\\\(P_\\{2\\}\\\\\\) be the Taylor polynomials of \\\\\\(\\\\sin x\\\\\\) about 0 of degrees 1 and 2\\.",
            "The polynomials are equal\\. What is the smallest bound that the Lagrange form with \\\\\\(M = 1\\\\\\) gives for \\\\\\(\\|\\\\sin (-?\\d+(?:\\.\\d+)?) \\- P_\\{1\\}\\(0\\.3\\)\\|\\\\\\)\\?",
            "Give a fraction or an exact decimal\\.",
        ],
        lambda n, q: n[0] ** 3 / mp.factorial(3),
    ),
    "s12": asked(
        [
            "The degree\\-3 Taylor polynomial of \\\\\\(f\\\\\\) about \\\\\\(x = (-?\\d+(?:\\.\\d+)?)\\\\\\) is used at \\\\\\(x = (-?\\d+(?:\\.\\d+)?)\\\\\\) and at \\\\\\(x = (-?\\d+(?:\\.\\d+)?)\\\\\\)\\. The same \\\\\\(M\\\\\\) bounds \\\\\\(\\|f\\^\\{\\(4\\)\\}\\|\\\\\\) on \\\\\\(\\[1, 2\\]\\\\\\)\\.",
            "What is the ratio of the Lagrange bound at \\\\\\(2\\\\\\) to that at \\\\\\(1\\.5\\\\\\)\\?",
        ],
        lambda n, q: ((n[2] - n[0]) / (n[1] - n[0])) ** 4,
    ),
    "s13": asked(
        [
            "\\\\\\(P_\\{2\\}\\\\\\) is the degree\\-2 Taylor polynomial of \\\\\\(f\\\\\\) about 0, and \\\\\\(\\|f'''\\(x\\)\\| \\\\le (-?\\d+(?:\\.\\d+)?)\\\\\\) on \\\\\\(\\[0, (\\d+)\\]\\\\\\)\\. The integral \\\\\\(\\\\int_\\{(\\d+)\\}\\^\\{(\\d+)\\} P_\\{2\\}\\(x\\)\\\\,dx\\\\\\) is used for \\\\\\(\\\\int_\\{(\\d+)\\}\\^\\{(\\d+)\\} f\\(x\\)\\\\,dx\\\\\\)\\.",
            "What is the smallest bound for the error that follows\\?",
        ],
        _s13,
    ),
    "s15": asked(
        [
            "The figure shows where the graph of \\\\\\(f'''\\\\\\) lies on \\\\\\(\\[0, 1\\]\\\\\\)\\. The degree\\-2 Taylor polynomial of \\\\\\(f\\\\\\) about 0 has \\\\\\(P_\\{2\\}\\(1\\) = (-?\\d+(?:\\.\\d+)?)\\\\\\)\\.",
            "Axes for f′′′ against x\\. A band over 0 ≤ x ≤ 1, between the heights (-?\\d+(?:\\.\\d+)?) and (6), is shaded\\. The graph of f′′′ lies in this band\\. A shaded band between the heights 2 and 6 over the interval from 0 to 1\\.",
            "What is the least value that \\\\\\(f\\(1\\)\\\\\\) can be\\?",
            "Give a fraction or a decimal to three places\\.",
        ],
        lambda n, q: n[0] + n[1] / 6,
    ),
}
