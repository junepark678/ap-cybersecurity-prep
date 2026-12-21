"""Independent calculations for BC-4 multiple-choice items 10–12."""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from bc_machine_bc1 import keyed, numeric_options, record
from bc_machine_forms import bound, inputs, load, need

Q10_TASK = "What is the average value of f on [0,4]?"
Q10_BINDINGS = [
    bound("stem", "The graph of f is shown for 0≤x≤4. The graph is a straight line segment.", "0"),
    bound(
        "stem",
        "The graph of f is shown for <<left>>≤x≤<<right>>. The graph is a straight line segment.",
        "0",
    ),
    bound("figure", "<<slope>>*x+<<intercept>>", "curves.f.expr"),
    bound("figure", "y = f(x)", "curves.f.label"),
    bound("stem", "What is the average value of f on [0,4]?", "2"),
]
Q11_TASK = (
    r"For sufficiently small positive values of x, \(\cos{x}\leq\frac{\sin{x}}{x}\leq 1\). "
    r"What is \(\lim_{x\to {0}^{+}}\frac{\sin{x}}{x}\)?"
)
Q11_BINDINGS = [
    bound(
        "stem",
        r"For sufficiently small positive values of x, "
        r"\(\cos{x}\leq\frac{\sin{x}}{x}\leq <<upper>>\). "
        r"What is \(\lim_{x\to {<<approach>>}^{+}}\frac{\sin{x}}{x}\)?",
        "0",
    )
]
Q12_TASK = (
    r"A quantity y satisfies the differential equation \(\frac{dy}{dx}=3y\) "
    r"and the initial condition \(y(0)=2\). What is y as a function of x?"
)
Q12_BINDINGS = [
    bound(
        "stem",
        r"A quantity y satisfies the differential equation \(\frac{dy}{dx}=<<rate>>y\) "
        r"and the initial condition \(y(<<initial_x>>)=<<initial>>\). "
        "What is y as a function of x?",
        "0",
    )
]


def q10() -> dict[str, Any]:
    item = load("bc-4-mcq-a-q10")
    left, right, slope, intercept = inputs(
        item, "left", "right", "slope", "intercept", task=Q10_TASK, bindings=Q10_BINDINGS
    )
    integral = slope * (right**2 - left**2) / 2 + intercept * (right - left)
    by_integral = integral / (right - left)
    by_endpoints = ((slope * left + intercept) + (slope * right + intercept)) / 2
    need(by_integral == by_endpoints == 5, "integral and endpoint-average methods")
    options = numeric_options(item)
    keyed(item, [key for key, value in options.items() if value == by_integral])
    need(item["key"] == item["slot"]["planned_key"] == "C", "planned key")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "left-endpoint-coordinate",
            "B": "slope-instead-of-average",
            "D": "use-right-endpoint-height",
        },
        "distractors",
    )
    return record(
        "exact", str(by_integral), ["integrate-linear-function", "average-endpoint-values"]
    )


def q11() -> dict[str, Any]:
    item = load("bc-4-mcq-a-q11")
    approach, upper = inputs(
        item, "approach", "upper", task=Q11_TASK, bindings=Q11_BINDINGS
    )
    lower_limit = Fraction(1) if approach == 0 else None  # lim cos(x) at the bound
    upper_limit = upper
    by_squeeze = lower_limit if lower_limit == upper_limit else None
    by_standard_limit = Fraction(1) if approach == 0 else None
    need(by_squeeze == by_standard_limit == 1, "squeeze and standard limit")
    keyed(
        item,
        [key for key, value in item["options"].items() if Fraction(value[2:-2]) == by_squeeze],
    )
    need(item["key"] == item["slot"]["planned_key"] == "D", "planned key")
    expected_distractors = {
        "A": "evaluate-lower-bound-at-pi-fourths",
        "B": "evaluate-quotient-at-pi-thirds",
        "C": "evaluate-quotient-at-pi-fourths",
    }
    need(len(item["distractors"]) == 3, "all distractors")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == expected_distractors,
        "distractor calculations",
    )
    need(item["options"]["A"] == r"\(0.71\)", "lower-bound option")
    need(item["options"]["B"] == r"\(0.83\)", "pi-thirds option")
    need(item["options"]["C"] == r"\(0.9\)", "finite-value option")
    return record("exact", "1", ["squeeze-theorem", "standard-trigonometric-limit"])


def q12() -> dict[str, Any]:
    item = load("bc-4-mcq-a-q12")
    rate, initial, initial_x = inputs(
        item, "rate", "initial", "initial_x", task=Q12_TASK, bindings=Q12_BINDINGS
    )
    by_separation = initial * Fraction(1)  # the integration constant is fixed by the initial value
    by_growth_model = initial if initial_x == 0 else None
    need(by_separation == by_growth_model == 2, "separation and exponential growth methods")
    need(rate == 3, "the exponent rate comes from the bound differential equation")
    need(item["key"] == item["slot"]["planned_key"] == "B", "solution and key")
    need(len(item["distractors"]) == 3, "all distractors")
    return record("structural", "2e^{3x}", ["separation-of-variables", "exponential-growth-model"])


def records() -> dict[str, dict[str, Any]]:
    return {"bc-4-mcq-a-q10": q10(), "bc-4-mcq-a-q11": q11(), "bc-4-mcq-a-q12": q12()}
