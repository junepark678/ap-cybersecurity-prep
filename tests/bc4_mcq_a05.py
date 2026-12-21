"""Author checks for Calculus BC form 4, multiple choice A q05–q06."""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any

import yaml
from apcy import bc_calc_expr, bc_items
from bc_machine_bc1 import keyed, numeric_options, record
from bc_machine_forms import bound, inputs, load, need, spec_of

Q05 = "bc-4-mcq-a-q05"
Q06 = "bc-4-mcq-a-q06"
Q05_TASK = (
    r"How many values of \(c\) in \((-2,2)\) satisfy the conclusion of the Mean Value "
    r"Theorem on \([-2,2]\)?"
)
Q05_STEM = (
    r"The graph of \(f(x)=x^3-<<coefficient>>x\) is shown on the interval "
    r"\([<<left>>,<<right>>]\). How many values of \(c\) in \((<<left>>,<<right>>)\) "
    r"satisfy the conclusion of the Mean Value Theorem on \([<<left>>,<<right>>]\)?"
)
Q06_TASK = "which conclusion follows from the Integral Test?"
Q06_STEM = (
    r"For the series \(\sum_{n=<<start>>}^{\infty} \frac{<<numerator>>}{n\ln n}\), "
    r"which conclusion follows from the Integral Test?"
)


def check_q05() -> dict[str, Any]:
    item = load(Q05)
    left, right, coefficient = inputs(
        item,
        "left",
        "right",
        "coefficient",
        task=Q05_TASK,
        bindings=[
            bound("stem", Q05_STEM, "0"),
            bound("figure", "x^3-<<coefficient>>*x", "curves.f.expr"),
            bound("figure", "y = f(x)", "curves.f.label"),
        ],
    )
    need(
        (left, right, coefficient) == (Fraction(-2), Fraction(2), Fraction(3)),
        "MVT graph parameters",
    )
    spec = spec_of(item)
    expression = f"x^3-{bc_items.number_text(coefficient)}*x"
    need(spec["curves"][0]["expr"] == expression, "the plotted cubic matches the bound graph")
    need(
        item["options"] == {"A": r"\(2\)", "B": r"\(3\)", "C": r"\(8\)", "D": r"\(9\)"},
        "all four count choices",
    )
    graph = bc_calc_expr.compile_expr(expression)
    need(
        math.isclose(graph(float(left)), -2) and math.isclose(graph(float(right)), 2),
        "endpoint values",
    )

    # Method 1: solve f'(c) = the endpoint secant slope exactly.
    slope = (graph(float(right)) - graph(float(left))) / float(right - left)
    # For f=x^3-a*x, f'=3x^2-a; the positive squared root is (slope+a)/3.
    roots_squared = (Fraction(str(slope)) + coefficient) / 3
    by_derivative = 2 if roots_squared > 0 and roots_squared < right**2 else 0

    # Method 2: f' is strictly decreasing on the left half and increasing on the right;
    # compare its values at 0 and the endpoints with the secant slope.
    derivative_at_zero = -coefficient
    derivative_at_edge = 3 * right**2 - coefficient
    by_shape = int(derivative_at_zero < slope < derivative_at_edge) * 2
    need(by_derivative == by_shape == 2, "independent MVT counts disagree")
    errors = {d["option"]: d["error"] for d in item["distractors"]}
    need(
        errors
        == {
            "B": "count-zeros-of-function-instead-of-derivative-equation",
            "C": "report-derivative-slope-difference",
            "D": "report-right-endpoint-derivative",
        },
        "each distractor has a concrete count pathway",
    )
    options = numeric_options(item)
    keyed(item, [letter for letter, value in options.items() if value == Fraction(by_derivative)])
    need(item["key"] == item["slot"]["planned_key"] == "A", "exact key and planned key")
    return record(
        "exact", str(by_derivative), ["solve-secant-slope-equation", "count-derivative-branches"]
    )


def check_q06() -> dict[str, Any]:
    item = load(Q06)
    start, numerator = inputs(
        item, "start", "numerator", task=Q06_TASK, bindings=[bound("stem", Q06_STEM, "0")]
    )
    need(start == 2 and numerator == 1, "integral-test parameters")
    need(item["key"] == item["slot"]["planned_key"] == "A", "editorial key matches plan")
    need(item["slot"]["check"] == "editorial", "A06 is editorial")
    actual = {d["option"]: d["error"] for d in item["distractors"]}
    expected = {
        "B": "mis-evaluate-logarithmic-integral-limit",
        "C": "reverse-reciprocal-monotonicity",
        "D": "treat-vanishing-terms-as-sufficient",
    }
    need(actual == expected, "each distractor rationale is the documented error")
    need(set(item["options"]) == {"A", "B", "C", "D"}, "four answer choices")
    # g(x)=1/(x ln x) is positive, continuous and decreasing for x>=2;
    # its integral is ln(ln b)-ln(ln 2), which diverges.
    need(start > 1 and numerator > 0, "integrand is defined and positive from the start")
    return record("none")


def records() -> dict[str, dict[str, Any]]:
    return {Q05: check_q05(), Q06: check_q06()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
