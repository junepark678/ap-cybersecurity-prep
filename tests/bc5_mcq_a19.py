"""Exact and editorial checks for Calculus BC form 5 Part A q19–q21."""

from __future__ import annotations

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
    initial, initial_x = inputs(
        item,
        "initial",
        "initial_x",
        task=r"Which function satisfies the differential equation \(\frac{dy}{dx}-y=e^x\) and the initial condition \(y(0)=1\)?",  # noqa: E501
        bindings=[
            bound(
                "stem",
                r"Which function satisfies the differential equation \(\frac{dy}{dx}-y=e^x\) and the initial condition \(y(<<initial_x>>)=<<initial>>\)?",  # noqa: E501
                "0",
            )
        ],
    )
    need((initial, initial_x) == (1, 0), "frozen nonhomogeneous equation and initial condition")
    expected = {
        "A": r"\(y=e^x(x+1)\)",
        "B": r"\(y=e^x\)",
        "C": r"\(y=e^x(x+2)\)",
        "D": r"\(y=xe^x\)",
    }
    need(item["options"] == expected, "all four candidate functions")
    # Product rule: for y=e^x(x+c), y'-y=e^x; the initial value selects c=1.
    verified = {"A": (1, 1), "B": (0, 1), "C": (1, 2), "D": (1, 0)}
    need(verified["A"] == (1, initial), "product-rule residual and initial value identify A")
    need(verified["B"][0] != 1, "B omits the forcing term")
    need(
        verified["C"][1] != initial and verified["D"][1] != initial,
        "C and D fail the initial condition",
    )
    keyed(item, ["A"])
    need(item["key"] == item["slot"]["planned_key"] == "A", "key and frozen plan")
    need(item["slot"]["check"] == "editorial", "q20 remains editorial")
    need(
        "\\frac{dy}{dx}-y=e^x" in item["solution"][0]["text"]
        and "y(0)=1" in item["solution"][0]["text"],
        "rationale checks both conditions",
    )
    need(
        [(m["name"], m["summary"]) for m in item["methods"]]
        == [
            (
                "product-rule-substitution",
                "Differentiate the product, substitute into the differential equation, and check the initial value.",  # noqa: E501
            ),
            (
                "integrating-factor",
                "Multiply by e^{-x}; then the derivative of e^{-x}y is 1. Integrate and use y(0)=1.",  # noqa: E501
            ),
        ],
        "two distinct solution methods",
    )
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {"B": "omit-forcing-term", "C": "initial-value-offset", "D": "omit-homogeneous-term"},
        "distinct distractor errors",
    )
    need(
        {d["option"]: d["note"] for d in item["distractors"]}
        == {
            "B": r"For \(y=e^x\), \(\frac{dy}{dx}-y=0\), not \(e^x\).",
            "C": r"This function satisfies \(\frac{dy}{dx}-y=e^x\), but gives \(y(0)=2\), not 1.",
            "D": r"For \(y=xe^x\), the product rule gives \(\frac{dy}{dx}-y=e^x\), but \(y(0)=0\), not 1.",  # noqa: E501
        },
        "each distractor calculation",
    )
    return record("none")


def check_q21(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q21)
    coefficient, left_endpoint, endpoint_factor = inputs(
        item,
        "upper_coefficient",
        "left_endpoint",
        "right_endpoint_factor",
        task=r"What is the total area between the curves \(y=e^x\) and \(y=4e^{-x}\) from \(x=0\) to \(x=\ln 8\)?",  # noqa: E501
        bindings=[
            bound(
                "stem",
                r"What is the total area between the curves \(y=e^x\) and \(y=<<upper_coefficient>>e^{-x}\) from \(x=<<left_endpoint>>\) to \(x=\ln <<right_endpoint_factor>>\)?",  # noqa: E501
                "0",
            )
        ],
    )
    need(
        (coefficient, left_endpoint, endpoint_factor) == (4, 0, 8),
        "frozen exponential curves and endpoint",
    )
    crossing_squared = Fraction(4)  # e^(2x)=4, hence x=ln(2)
    first_area = Fraction(1)  # [-4e^(-x)-e^x]_0^ln(2) = -4 - (-5)
    second_area = Fraction(9, 2)  # [e^x+4e^(-x)]_ln(2)^ln(8) = 17/2 - 4
    pointwise_gap_at_left = Fraction(coefficient) - Fraction(1)
    need(
        (crossing_squared, first_area, second_area, first_area + second_area)
        == (4, 1, Fraction(9, 2), Fraction(11, 2)),
        "intersection and both exact lobe areas",
    )
    need(
        pointwise_gap_at_left == 3 and pointwise_gap_at_left != first_area,
        "A uses the x=0 gap 4-1 as area instead of integrating",
    )
    expected = {"A": r"\(3\)", "B": r"\(3.5\)", "C": r"\(4.5\)", "D": r"\(5.5\)"}
    need(item["options"] == expected, "all four ordered choices")
    keyed(item, [k for k, v in expected.items() if Fraction(v[2:-2]) == Fraction(11, 2)])
    need(item["key"] == item["slot"]["planned_key"] == "D", "key and frozen plan")
    need(
        "x=\\ln 2" in item["solution"][0]["text"] and "1+4.5=5.5" in item["solution"][0]["text"],
        "rationale splits and sums both areas",
    )
    need(
        [(m["name"], m["summary"]) for m in item["methods"]]
        == [
            (
                "split-integral-at-intersection",
                "Solve for the crossing point, then integrate upper minus lower on each side and add the two exact areas.",  # noqa: E501
            ),
            (
                "antiderivative-endpoint-changes",
                "Use antiderivatives of both exponentials on each interval, taking the absolute difference of their changes across the crossing.",  # noqa: E501
            ),
        ],
        "two distinct area methods",
    )
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {"A": "pointwise-gap-as-area", "B": "subtract-lobes", "C": "omit-first-lobe"},
        "distinct area errors",
    )
    need(
        {d["option"]: d["note"] for d in item["distractors"]}
        == {
            "A": r"Uses the vertical gap at x=0, \(4-1=3\), as the area instead of integrating across the interval.",  # noqa: E501
            "B": r"Subtracts the smaller lobe from the larger, \(4.5-1=3.5\), instead of adding disjoint areas.",  # noqa: E501
            "C": r"Counts only the second interval \([\ln 2,\ln 8]\), whose area is 4.5.",
        },
        "each distractor calculation",
    )
    return record(
        "exact", "5.5", ["split-integral-at-intersection", "antiderivative-endpoint-changes"]
    )


CHECKS = {Q19: check_q19, Q20: check_q20, Q21: check_q21}


def mutation_checks() -> None:
    for item_id, check, field, value in (
        (Q19, check_q19, "upper_value", 7),
        (Q20, check_q20, "initial", 2),
        (Q21, check_q21, "right_endpoint_factor", 9),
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
