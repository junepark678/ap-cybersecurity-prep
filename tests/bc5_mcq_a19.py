"""Exact and editorial checks for Calculus BC form 5 Part A q19–q21."""

from __future__ import annotations

import math
from copy import deepcopy
from fractions import Fraction
from typing import Any

import yaml
from bc_machine_bc1 import keyed, record
from bc_machine_forms import CheckFailure, bound, inputs, load, need

Q19 = "bc-5-mcq-a-q19"
Q20 = "bc-5-mcq-a-q20"
Q21 = "bc-5-mcq-a-q21"


def check_q19(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q19)
    lower, upper, lower_value, upper_value, mx1, my1, mx2, my2 = inputs(
        item,
        "lower",
        "upper",
        "lower_value",
        "upper_value",
        "middle_x1",
        "middle_y1",
        "middle_x2",
        "middle_y2",
        task=r"What is the value of the definite integral \(\int_{0}^{4} f(x)\,dx\)?",
        bindings=[
            bound(
                "stem",
                (
                    r"The table gives values of an antiderivative F of f. What is the value "
                    r"of the definite integral \(\int_{<<lower>>}^{<<upper>>} f(x)\,dx\)?"
                ),
                "0",
            ),
            *[
                bound("stem", text, path)
                for text, path in [
                    ("x", "1.columns.0"),
                    ("F(x)", "1.columns.1"),
                    ("<<lower>>", "1.rows.0.0"),
                    (r"\(<<lower_value>>\)", "1.rows.0.1"),
                    ("<<middle_x1>>", "1.rows.1.0"),
                    (r"\(<<middle_y1>>\)", "1.rows.1.1"),
                    ("<<middle_x2>>", "1.rows.2.0"),
                    (r"\(<<middle_y2>>\)", "1.rows.2.1"),
                    ("<<upper>>", "1.rows.3.0"),
                    (r"\(<<upper_value>>\)", "1.rows.3.1"),
                ]
            ],
        ],
    )
    need(
        (lower, upper, lower_value, upper_value, mx1, my1, mx2, my2) == (0, 4, -2, 6, 1, 1, 2, 3),
        "frozen table values",
    )
    table = item["stem"][1]
    rows = table["rows"]
    need(
        table["columns"] == ["x", "F(x)"]
        and rows == [["0", r"\(-2\)"], ["1", r"\(1\)"], ["2", r"\(3\)"], ["4", r"\(6\)"]],
        "complete table and every entry",
    )
    # FTC endpoint evaluation and accumulated signed changes through the table agree.
    by_ftc = upper_value - lower_value
    by_partition = (1 - lower_value) + (3 - 1) + (upper_value - 3)
    need(by_ftc == by_partition == 8, "FTC and partitioned net change agree")
    expected = {"A": r"\(5\)", "B": r"\(6\)", "C": r"\(8\)", "D": r"\(9\)"}
    wrong_results = {
        "A": upper_value - my1,
        "B": upper_value,
        "D": upper_value + my2,
    }
    need(
        wrong_results == {"A": 5, "B": 6, "D": 9},
        "each distractor follows its stated table arithmetic",
    )
    need(item["options"] == expected, "all four answer choices")
    keyed(item, [k for k, v in expected.items() if Fraction(v[2:-2]) == by_ftc])
    need(item["key"] == item["slot"]["planned_key"] == "C", "key and frozen plan")
    need(
        "F(4)−F(0)=6−(−2)=8" in item["solution"][0]["text"],
        "rationale computes the signed endpoint difference",
    )
    need(
        [(m["name"], m["summary"]) for m in item["methods"]]
        == [
            (
                "ftc-antiderivative-table",
                "Subtract the antiderivative value at the lower limit from its value "
                "at the upper limit.",
            ),
            (
                "endpoint-change",
                "Read the net change in F between the two integration limits from the table.",
            ),
        ],
        "both method explanations",
    )
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "subtract-interior-value",
            "B": "upper-value-only",
            "D": "add-upper-and-interior-values",
        },
        "all distractor errors",
    )
    need(
        {d["option"]: d["note"] for d in item["distractors"]}
        == {
            "A": "Subtracts the interior table value at x=1 "
            "instead of the lower endpoint: F(4)-F(1)=6-1=5.",
            "B": r"Uses only the upper endpoint value, \(F(4)=6\), and omits the lower endpoint.",
            "D": r"Adds the upper endpoint and the interior value at \(x=2\): \(F(4)+F(2)=6+3=9\).",
        },
        "all distractor explanations",
    )
    return record("exact", "8", ["ftc-antiderivative-table", "endpoint-change"])


def check_q20(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q20)
    rate, initial, initial_x = inputs(
        item,
        "rate",
        "initial",
        "initial_x",
        task=(
            r"Which function satisfies the differential equation \(\frac{dy}{dx}=2y\) "
            r"and the initial condition \(y(0)=3\)?"
        ),
        bindings=[
            bound(
                "stem",
                (
                    r"Which function satisfies the differential equation "
                    r"\(\frac{dy}{dx}=<<rate>>y\) and the initial condition "
                    r"\(y(<<initial_x>>)=<<initial>>\)?"
                ),
                "0",
            )
        ],
    )
    need(
        (rate, initial, initial_x) == (2, 3, 0),
        "frozen differential equation and initial condition",
    )
    expected = {
        "A": r"\(y=3e^{2x}\)",
        "B": r"\(y=3e^{x}\)",
        "C": r"\(y=2e^{3x}\)",
        "D": r"\(y=3e^{2x}+1\)",
    }
    need(item["options"] == expected, "all four candidate functions")

    # Direct derivative/initial-value substitution and the general solution agree.
    def candidate(x: float) -> float:
        return initial * math.exp(rate * (x - initial_x))

    derivative_at = rate * candidate(initial_x)
    general_form = (initial, rate)
    need(
        derivative_at == rate * initial and general_form == (3, 2),
        "candidate differentiation and exponential solution form agree",
    )
    keyed(
        item, ["A"] if derivative_at == rate * initial and candidate(initial_x) == initial else []
    )
    need(item["key"] == item["slot"]["planned_key"] == "A", "key and frozen plan")
    need(item["slot"]["check"] == "editorial", "q20 is frozen for editorial review")
    need(
        "6e^{2x}=2y" in item["solution"][0]["text"] and "y(0)=3" in item["solution"][0]["text"],
        "rationale checks both conditions",
    )
    need(
        [(m["name"], m["summary"]) for m in item["methods"]]
        == [
            (
                "substitute-and-differentiate",
                "Differentiate each candidate and check both the differential equation "
                "and the initial value.",
            ),
            (
                "exponential-solution-form",
                "Recognize that solutions to dy/dx=2y have the form Ce^(2x), then use "
                "the initial value to find C.",
            ),
        ],
        "both method explanations",
    )
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "B": "exponent-rate-mismatch",
            "C": "coefficient-exponent-confusion",
            "D": "added-constant",
        },
        "all distractor errors",
    )
    need(
        {d["option"]: d["note"] for d in item["distractors"]}
        == {
            "B": "Satisfies the initial condition but its derivative is y, not 2y.",
            "C": "Its derivative is 3y, and its initial value is 2 rather than 3.",
            "D": "The added constant makes the initial value 4 and the derivative is not "
            "twice the full function.",
        },
        "all distractor explanations",
    )
    return record("editorial")


def check_q21(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q21)
    slope = inputs(
        item,
        "line_slope",
        task=r"What is the area of the region enclosed by the curves \(y=6x\) and \(y=x\cdot x\)?",
        bindings=[
            bound(
                "stem",
                (
                    r"What is the area of the region enclosed by the curves "
                    r"\(y=<<line_slope>>x\) and \(y=x\cdot x\)?"
                ),
                "0",
            )
        ],
    )[0]
    need(slope == 6, "frozen line slope")
    # Solve intersections and integrate; the parabolic segment also has a geometric area.
    right = slope
    by_integral = Fraction(slope * right**2, 2) - Fraction(right**3, 3)
    by_geometry = Fraction(2, 3) * right * (slope * right / 4)
    need(
        (right, by_integral, by_geometry) == (6, 36, 36),
        "intersection integration and parabolic segment area agree",
    )
    expected = {"A": r"\(12\)", "B": r"\(27\)", "C": r"\(35\)", "D": r"\(36\)"}
    need(item["options"] == expected, "all four area choices")
    keyed(item, [k for k, v in expected.items() if Fraction(v[2:-2]) == by_integral])
    need(item["key"] == item["slot"]["planned_key"] == "D", "key and frozen plan")
    need(
        "x=0 and x=6" in item["solution"][0]["text"] and "=36" in item["solution"][0]["text"],
        "rationale identifies intersections and evaluates area",
    )
    need(
        [(m["name"], m["summary"]) for m in item["methods"]]
        == [
            (
                "integrate-upper-minus-lower",
                "Find the intersection points, identify the upper curve, and integrate "
                "its difference from the lower curve.",
            ),
            (
                "geometric-parabola-segment",
                "Use the known area between a secant line and the parabola on the interval "
                "between their intersections.",
            ),
        ],
        "both method explanations",
    )
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "omit-intersection-width",
            "B": "reverse-curves-partially",
            "C": "use-midpoint-rectangle",
        },
        "all distractor errors",
    )
    need(
        {d["option"]: d["note"] for d in item["distractors"]}
        == {
            "A": "Uses an incorrect interval width of 2 while evaluating a similar "
            "upper-minus-lower integral.",
            "B": "Subtracts the lower curve from the upper at one endpoint but uses an "
            "inconsistent antiderivative evaluation.",
            "C": "Approximates the curved region with a rectangle based on midpoint "
            "height instead of integrating the vertical difference.",
        },
        "all distractor explanations",
    )
    return record("exact", "36", ["integrate-upper-minus-lower", "geometric-parabola-segment"])


CHECKS = {Q19: check_q19, Q20: check_q20}


def mutation_checks() -> None:
    for item_id, check, field, value in (
        (Q19, check_q19, "upper_value", 7),
        (Q20, check_q20, "rate", 3),
    ):
        original = load(item_id)
        changed = deepcopy(original)
        changed["key"] = "A" if original["key"] != "A" else "B"
        try:
            check(changed)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a mutated key")
        changed = deepcopy(original)
        changed["params"][field] = value
        try:
            check(changed)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a mutated {field}")


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {item_id: check() for item_id, check in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
