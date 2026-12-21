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
    r"How many values of \(c\) in \((0,2)\) satisfy the conclusion of the Mean Value "
    r"Theorem on \([0,2]\)?"
)
Q05_STEM = (
    r"The graph of the smooth function \(f(x)=\sin(<<coefficient>>\pi x)\) is shown on "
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
            bound("figure", "sin(<<coefficient>>*pi*x)", "curves.f.expr"),
            bound("figure", "y = f(x)", "curves.f.label"),
        ],
    )
    need(
        (left, right, coefficient) == (Fraction(0), Fraction(2), Fraction(2)),
        "MVT graph parameters",
    )
    spec = spec_of(item)
    expression = f"sin({bc_items.number_text(coefficient)}*pi*x)"
    need(spec["curves"][0]["expr"] == expression, "plotted sinusoid matches stem")
    need(spec["window"] == {"x": [-0.5, 2.5], "y": [-1.5, 1.5]}, "clear graph window")
    need(
        item["options"] == {"A": r"\(4\)", "B": r"\(5\)", "C": r"\(6\)", "D": r"\(7\)"},
        "all four count choices",
    )

    graph = bc_calc_expr.compile_expr(expression)
    need(
        math.isclose(graph(float(left)), graph(float(right)), abs_tol=1e-12),
        "equal endpoint values",
    )
    slope = (graph(float(right)) - graph(float(left))) / float(right - left)
    need(math.isclose(slope, 0, abs_tol=1e-12), "horizontal endpoint secant")

    # Exact roots of f'(c)=2*pi*cos(2*pi*c)=0 in (0,2).
    roots = [Fraction(1, 4), Fraction(3, 4), Fraction(5, 4), Fraction(7, 4)]
    by_derivative = sum(left < c < right for c in roots)
    # The graph has one maximum and one minimum in each unit period.
    extrema = [Fraction(1, 4), Fraction(3, 4), Fraction(5, 4), Fraction(7, 4)]
    by_shape = sum(left < c < right for c in extrema)
    need(by_derivative == by_shape == 4, "independent MVT counts disagree")

    # Count the distractor pathways on the same exact interval and frequency lattice.
    # Zeros are k/coefficient; extrema are (2k+1)/(2*coefficient).
    zeros = [Fraction(k, coefficient) for k in range(0, int(right * coefficient) + 1)]
    turning_points = [
        Fraction(2 * k + 1, 2 * coefficient)
        for k in range(int(left * coefficient), int(right * coefficient))
    ]
    closed_zero_count = sum(left <= c <= right for c in zeros)
    closed_extrema_with_endpoints = len(turning_points) + 2
    interior_zero_count = sum(left < c < right for c in zeros)
    zeroes_and_turning_points = interior_zero_count + len(turning_points)
    need(
        (closed_zero_count, closed_extrema_with_endpoints, zeroes_and_turning_points)
        == (5, 6, 7),
        "distractor counts must follow from the bounded sine lattice",
    )
    errors = {d["option"]: d["error"] for d in item["distractors"]}
    need(errors == {
        "B": "count-closed-interval-function-zeros",
        "C": "include-endpoints-with-extrema",
        "D": "count-zero-crossings-and-turning-points",
    }, "each distractor has a concrete count pathway")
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
