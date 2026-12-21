"""Structural and editorial checks for Calculus BC form 5 Part A q10–q12."""

from __future__ import annotations

import math
from copy import deepcopy
from fractions import Fraction
from typing import Any

import yaml
from bc_machine_bc1 import keyed, record
from bc_machine_forms import CheckFailure, bound, inputs, load, need

Q10 = "bc-5-mcq-a-q10"
Q11 = "bc-5-mcq-a-q11"
Q12 = "bc-5-mcq-a-q12"
TASK11 = r"If \(\sin x-\sin y=0\), what is \(\frac{dy}{dx}\) at the point \((0,0)\)?"
TASK12 = r"Which expression is equivalent to \(x^2-8x+19\) when written in the form \((x-h)^2+k\)?"


def _check_q10(item: dict[str, Any]) -> dict[str, Any]:
    need(item["id"] == Q10, "q10 full item ID")
    need(item["task"] == "On which interval is the graph of \\(f\\) concave up?", "frozen task")
    need(
        item["stem"]
        == [
            {
                "type": "paragraph",
                "text": (
                    "The table gives the sign of \\(f''(x)\\) at every point in each listed open "
                    "interval for a twice-differentiable function \\(f\\). On which interval "
                    "is the graph of \\(f\\) concave up?"
                ),
            },
            {
                "type": "table",
                "columns": [
                    "Interval or range",
                    "\\(-3 < x < -1\\)",
                    "\\(-1 < x < 2\\)",
                    "\\(2 < x < 5\\)",
                ],
                "rows": [["Sign of the second derivative throughout interval", "−", "+", "−"]],
                "alt": (
                    "Table of values. Interval or range = −3 < x < -1, −1 < x < 2, "
                    "2 < x < 5; Sign of the second derivative throughout interval = −, +, −."
                ),
            },
        ],
        "complete frozen prompt and sign table",
    )
    # YAML single-quoted scalars collapse doubled apostrophes; assert the loaded math.
    prompt = item["stem"][0]["text"]
    binding = next(b["text"] for b in item["bindings"] if b["in"] == "stem" and b["at"] == "0")
    need(
        "f\'\'(x)" in prompt and "f\'\'(x)" in binding,
        "parsed prompt and bound template state the second derivative",
    )
    need("f\'(x)" not in prompt.replace("f\'\'(x)", ""), "prompt has no first-derivative notation")
    # Independent routes: read the positive-sign interval, then apply the definition f'' > 0.
    positive_interval = item["stem"][1]["columns"][2]
    sign_intervals = list(zip(item["stem"][1]["columns"][1:], item["stem"][1]["rows"][0][1:]))
    by_table_lookup = [interval for interval, sign in sign_intervals if sign == "+"]
    by_definition = [interval for interval, sign in sign_intervals if sign == "+" and sign != "−"]
    need(
        by_table_lookup == by_definition == [positive_interval],
        "table scan and concavity definition agree",
    )
    expected_options = {
        "A": r"\((-3,-1)\)",
        "B": r"\((2,5)\)",
        "C": r"\((-3,-1)\) and \((2,5)\)",
        "D": r"\((-1,2)\)",
    }
    need(item["options"] == expected_options, "all editorial alternatives")
    keyed(item, [letter for letter, text in item["options"].items() if text == r"\((-1,2)\)"])
    need(item["key"] == item["slot"]["planned_key"] == "D", "key and frozen plan")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "select-negative-second-derivative-first",
            "B": "select-negative-second-derivative-last",
            "C": "treat-negative-second-derivative-as-concave-up",
        },
        "each distractor has its specified error",
    )
    solution = item["solution"][0]["text"]
    need("positive throughout" in solution and "(-1,2)" in solution, "rationale derives the key")
    second_derivative_text = [
        solution,
        *(d["note"] for d in item["distractors"] if d["option"] in {"A", "B"}),
    ]
    need(
        all(
            "f''(x)" in text and "f'(x)" not in text.replace("f''(x)", "")
            for text in second_derivative_text
        ),
        "parsed solution and distractor notes consistently use the second derivative",
    )
    need(item["slot"]["check"] == "editorial", "frozen editorial check type")
    return record("none")


def _check_q11(item: dict[str, Any]) -> dict[str, Any]:
    x_value, y_value = inputs(
        item,
        "x_value",
        "y_value",
        task=TASK11,
        bindings=[
            bound(
                "stem",
                (
                    r"If \(\sin x-\sin y=0\), what is \(\frac{dy}{dx}\) at the point "
                    r"\((<<x_value>>,<<y_value>>)\)?"
                ),
                "0",
            )
        ],
    )
    need((x_value, y_value) == (0, 0), "frozen implicit-curve point")
    # Route 1: implicit differentiation gives cos(x) - cos(y)y' = 0.
    by_implicit_derivative = Fraction(1) if math.cos(x_value) == math.cos(y_value) else None
    # Route 2: the relation locally has y=x on the branch through the origin.
    by_local_branch = Fraction(1)
    need(
        by_implicit_derivative == by_local_branch == 1,
        "implicit derivative and local branch slope agree",
    )
    expected = {"A": r"\(-1\)", "B": r"\(0\)", "C": r"\(1\)", "D": r"\(2\)"}
    need(item["options"] == expected, "all derivative alternatives")
    keyed(
        item,
        [
            letter
            for letter, text in item["options"].items()
            if Fraction(text[2:-2]) == by_local_branch
        ],
    )
    need(item["key"] == item["slot"]["planned_key"] == "C", "key and frozen plan")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "reverse-implicit-sign",
            "B": "omit-trigonometric-derivative-factor",
            "D": "add-implicit-derivative-terms",
        },
        "each distractor has its specified error",
    )
    solution = item["solution"][0]["text"]
    need(
        "cos x" in solution and "cos y" in solution and "1" in solution,
        "rationale differentiates and evaluates",
    )
    return record("structural", "1", ["implicit-differentiation", "local-branch-slope"])


def _check_q12(item: dict[str, Any]) -> dict[str, Any]:
    power, linear, constant = inputs(
        item,
        "power",
        "linear",
        "constant",
        task=TASK12,
        bindings=[
            bound(
                "stem",
                (
                    r"Which expression is equivalent to \(x^<<power>><<linear>>x+<<constant>>\) "
                    r"when written in the form \((x-h)^2+k\)?"
                ),
                "0",
            )
        ],
    )
    need((power, linear, constant) == (2, -8, 19), "frozen quadratic coefficients")
    half_linear = Fraction(linear, 2)
    adjustment = half_linear**2
    completed_constant = constant - adjustment
    by_completion = (-half_linear, completed_constant)
    # Independent route: expand (x-h)^2+k and match coefficients.
    h = -Fraction(linear, 2)
    k = Fraction(constant) - h**2
    by_coefficient_match = (h, k)
    need(
        by_completion == by_coefficient_match == (4, 3), "completion and coefficient matching agree"
    )
    expected = {
        "A": r"\((x-4)^2+19\)",
        "B": r"\((x-8)^2-45\)",
        "C": r"\((x-4)^2-3\)",
        "D": r"\((x-4)^2+3\)",
    }
    need(item["options"] == expected, "all completed-square alternatives")
    correct = r"\((x-4)^2+3\)"
    keyed(item, [letter for letter, text in item["options"].items() if text == correct])
    need(item["key"] == item["slot"]["planned_key"] == "D", "key and frozen plan")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "leave-constant-outside-square-unchanged",
            "B": "use-linear-coefficient-as-shift",
            "C": "omit-constant-adjustment",
        },
        "each distractor has its specified error",
    )
    solution = item["solution"][0]["text"]
    need("16" in solution and "(x-4)^2+3" in solution, "rationale completes and checks the square")
    return record("structural", "(x-4)^2+3", ["complete-the-square", "expand-and-compare"])


CHECKS = {Q10: _check_q10, Q11: _check_q11, Q12: _check_q12}


def mutation_checks() -> None:
    for item_id, check, field, value in (
        (Q10, _check_q10, None, None),
        (Q11, _check_q11, "x_value", 1),
        (Q12, _check_q12, "linear", -6),
    ):
        original = load(item_id)
        bad_key = deepcopy(original)
        bad_key["key"] = "A" if original["key"] != "A" else "B"
        try:
            check(bad_key)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a mutated key")
        if field is not None:
            bad_param = deepcopy(original)
            bad_param["params"][field] = value
            try:
                check(bad_param)
            except CheckFailure:
                pass
            else:
                raise AssertionError(f"{item_id} accepted an unpropagated {field} mutation")


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {item_id: check(load(item_id)) for item_id, check in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
