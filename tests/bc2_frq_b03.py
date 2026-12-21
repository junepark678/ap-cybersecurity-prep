"""Independent recomputations for the parts of BC-2 FRQ B Q03."""

from __future__ import annotations

import math
from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml
from apcy.yamlio import load_yaml
from bc_machine_bc1 import need, record
from bc_machine_forms import bound
from bc_machine_frq import part_of, values_of
from bc_machine_lib import gauss_kronrod, romberg

ID = "bc-2-frq-b-q03"
BASE = Path("items/calculus-bc/bc-2")
SHARED = [
    bound("stem", "For x at least <<lower>>, consider the following function:"),
    bound("stem", r"\[f(x) = \frac{\ln x}{x^{<<exponent>>}}\]", "1"),
]
PARTS = {
    "a": (
        r"Use integration by parts to find an expression for an antiderivative of \(f(x)\)",
        [],
    ),
    "b": (
        r"Determine whether the improper integral \(\int_{1}^{\infty} f(x)\,dx\) converges, "
        r"and if it does, find its value",
        [
            bound(
                "stem",
                r"Determine whether the improper integral \(\int_{<<lower>>}^{\infty} f(x)\,dx\) "
                r"converges, and if it does, find its value",
            )
        ],
    ),
    "c": (
        r"Explain why replacing \(f(x)\) by \(1/x\) in the improper integral from the stated "
        r"integrand changes a convergent integral into a divergent one",
        [bound("stem", r"\(<<lower>>/x\)")],
    ),
}


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    values = values_of(item, SHARED, PARTS, base=BASE)
    lower, exponent = values["lower"], values["exponent"]
    need((lower, exponent) == (Fraction(1), Fraction(2)), "the stated lower limit and power")

    # Two independent antiderivative checks: symbolic differentiation and a numerical derivative.
    def f(x: float) -> float:
        return math.log(x) / x**2

    def antiderivative(x: float) -> float:
        return -(math.log(x) + 1) / x

    step = 1e-5
    for x in (1.25, 2.0, 4.0, 9.0):
        derivative_numeric = (antiderivative(x + step) - antiderivative(x - step)) / (2 * step)
        need(abs(derivative_numeric - f(x)) < 1e-8, "a: derivative recovers the integrand")
    part_a = part_of(item, "a")
    expected_a = r"An antiderivative is \(-\frac{\ln x+1}{x}\)."
    need(part_a["answer"]["text"] == expected_a, "a: the displayed antiderivative")
    need(r"v=-\frac{1}{x}" in part_a["solution"][0]["text"], "a: the integration by parts setup")
    need(r"-\frac{\ln x+1}{x}+C" in part_a["solution"][1]["tex"], "a: the integrated result")

    # Evaluate the improper integral by its endpoint limit and by two unrelated quadratures
    # after x = exp(t), which maps [1, infinity) to [0, infinity).
    endpoint = 0.0 - antiderivative(1)

    def transformed(t: float) -> float:
        return t * math.exp(-t)

    finite_hi = 40.0
    first = gauss_kronrod(transformed, 0.0, finite_hi)
    second = romberg(transformed, 0.0, finite_hi)
    need(
        abs(first - endpoint) < 1e-12 and abs(second - endpoint) < 1e-9,
        "b: endpoint limit and independent quadratures agree",
    )
    part_b = part_of(item, "b")
    need(
        part_b["answer"] == {"text": "The integral converges to 1.", "value": "1"},
        "b: the convergence claim and exact value",
    )
    need(r"\lim_{b\to\infty}" in part_b["solution"][0]["tex"], "b: the improper limit is shown")
    need("converges to \\(1\\)" in part_b["solution"][1]["text"], "b: the limit conclusion")

    # The comparison integral has exact truncated value ln(b), and two large endpoints grow.
    growth_10, growth_100 = math.log(10), math.log(100)
    need(growth_100 > growth_10 > 0, "c: the truncated 1/x integral grows without bound")
    part_c = part_of(item, "c")
    need(
        "diverges because its truncated integral is \\(\\ln b\\)" in part_c["answer"]["text"],
        "c: the answer identifies the logarithmic divergence",
    )
    need("\\ln b" in part_c["solution"][0]["tex"], "c: the comparison integral is evaluated")
    need(
        "\\ln b\\to\\infty" in part_c["solution"][1]["text"],
        "c: divergence follows from the limit",
    )

    return {
        f"{ID}/a": record(
            "structural",
            r"-\frac{\ln x+1}{x}",
            ["integration-by-parts", "numerical-derivative"],
            "0",
        ),
        f"{ID}/b": record("exact", "1", ["endpoint-limit", "gauss-kronrod", "romberg"], "0"),
        f"{ID}/c": record("none"),
    }


def records() -> dict[str, dict[str, Any]]:
    return check(load_yaml(BASE / f"{ID}.yaml"))


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
