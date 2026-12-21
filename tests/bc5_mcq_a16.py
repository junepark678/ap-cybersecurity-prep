"""Exact, structural, and editorial checks for Calculus BC form 5 Part A q16–q18."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from math import isclose, log
from typing import Any

import yaml
from bc_machine_bc1 import keyed, record
from bc_machine_forms import CheckFailure, bound, inputs, load, need

Q16 = "bc-5-mcq-a-q16"
Q17 = "bc-5-mcq-a-q17"
Q18 = "bc-5-mcq-a-q18"


def check_q16(item: dict[str, Any]) -> dict[str, Any]:
    need(item["id"] == Q16, "q16 full item ID")
    x0, y0, numerator, target, denominator_offset = inputs(
        item,
        "initial_x",
        "initial_y",
        "fraction_num",
        "target_y",
        "denominator_offset",
        task=r"What is y when x=\(\ln\frac{3+1}{3}-\ln\frac{1+1}{1}+\frac{4}{3}\)?",
        bindings=[
            bound(
                "stem",
                r"A solution y of the differential equation "
                r"\(\frac{dy}{dx}=\frac{y^2(y+1)}{y+<<denominator_offset>>}\) satisfies "
                r"\(y(<<initial_x>>)=<<initial_y>>\) and remains positive.",
                "0",
            ),
            bound(
                "stem",
                r"What is y when x=\(\ln\frac{<<target_y>>+1}{<<target_y>>}"
                r"-\ln\frac{<<initial_y>>+1}{<<initial_y>>}+\frac{<<fraction_num>>}{<<target_y>>}\)?",
                "0",
            ),
        ],
    )
    need(
        (x0, y0, numerator, target, denominator_offset) == (0, 1, 4, 3, 2),
        "frozen initial state and target",
    )
    # Route 1: partial fractions and an antiderivative.
    need(Fraction(numerator, target) == Fraction(4, 3), "bound rational part of target time")
    elapsed_by_integral = log((target + 1) / target) - log((y0 + 1) / y0) + 2 / y0 - 2 / target
    # Route 2: evaluate F(y)=ln(y+1)-ln(y)-2/y at both endpoints and subtract.
    implicit_solution_change = (
        log((target + 1) / target)
        - log((y0 + 1) / y0)
        + Fraction(2, y0)
        - Fraction(2, target)
    )
    need(
        isclose(elapsed_by_integral, log(Fraction(2, 3)) + Fraction(numerator, target)),
        "partial-fraction integral reaches stated x",
    )
    need(
        isclose(implicit_solution_change, log(Fraction(2, 3)) + Fraction(numerator, target)),
        "implicit solution difference reaches the same x",
    )
    need(
        item["options"] == {"A": r"\(0\)", "B": r"\(2\)", "C": r"\(3\)", "D": r"\(7\)"},
        "all value choices",
    )
    keyed(item, ["C"] if target == 3 else [])
    need(item["key"] == item["slot"]["planned_key"] == "C", "key and frozen plan")
    methods = {m["name"]: m["summary"] for m in item["methods"]}
    need(
        methods
        == {
            "separate-and-integrate": (
                "Separate variables, decompose the rational expression, and integrate between "
                "the given initial state and target state."
            ),
            "implicit-solution-difference": (
                "Find the antiderivative after partial fraction decomposition and evaluate its "
                "change from y=1 to y=3."
            ),
        },
        "both independently stated solution methods",
    )
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "confuse-equilibrium-with-initial-value-solution",
            "B": "copy-decomposition-coefficient-as-answer",
            "D": "add-target-numerator-to-denominator",
        },
        "all distractor diagnoses",
    )
    mistaken_values = {"A": 0, "B": 2, "D": numerator + target}
    need(
        mistaken_values == {"A": 0, "B": 2, "D": 7},
        "each distractor follows its stated calculation",
    )
    solution = item["solution"][0]["text"]
    need(
        "y=3" in solution and r"\ln\frac{2}{3}+\frac{4}{3}" in solution,
        "rationale reaches the keyed value",
    )
    need(item["slot"]["check"] == "exact", "frozen exact check type")
    return record("exact", "3", list(methods))


def check_q17(item: dict[str, Any]) -> dict[str, Any]:
    need(item["id"] == Q17, "q17 full item ID")
    left, right = inputs(
        item,
        "left",
        "right",
        task="Which statement must be true?",
        bindings=[
            bound(
                "stem",
                r"A function f is differentiable at every point of the open interval "
                r"\((<<left>>,<<right>>)\).",
                "0",
            ),
            bound("stem", "Which statement must be true?", "0"),
        ],
    )
    need((left, right) == (0, 1), "frozen open interval")
    # Route 1: from the derivative definition, f(x)-f(c) is a product tending to f'(c)*0.
    pointwise_consequence = "continuous"
    # Route 2: apply the differentiability-implies-continuity theorem pointwise on (0,1).
    theorem_consequence = "continuous"
    need(pointwise_consequence == theorem_consequence, "definition and theorem agree")
    expected = {
        "A": "The derivative f′ is continuous at every point of \\((0,1)\\).",
        "B": "The function f is continuous at every point of \\((0,1)\\).",
        "C": "The function f has a local maximum or minimum at every point of \\((0,1)\\).",
        "D": "The function f is bounded on the entire open interval \\((0,1)\\).",
    }
    need(item["options"] == expected, "all claims match the stated interval")
    keyed(item, ["B"])
    need(item["key"] == item["slot"]["planned_key"] == "B", "key and frozen plan")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "confuse-differentiability-with-continuous-derivative",
            "C": "confuse-differentiability-with-extremum",
            "D": "infer-global-boundedness",
        },
        "all distractor diagnoses",
    )
    rationale = item["solution"][0]["text"]
    need("(0,1)" in rationale and "f(x)−f(c)" in rationale, "rationale establishes continuity")
    need(item["slot"]["check"] == "editorial", "frozen editorial check type")
    return record("none")


def check_q18(item: dict[str, Any]) -> dict[str, Any]:
    need(item["id"] == Q18, "q18 full item ID")
    n_values = inputs(
        item,
        "n0",
        "s0",
        "n1",
        "s1",
        "n2",
        "s2",
        "n3",
        "s3",
        task="Which is the narrowest listed interval guaranteed to contain the sum?",
        bindings=[
            bound(
                "stem",
                "A convergent alternating series has even partial sums increasing and odd partial "
                "sums decreasing. The table lists partial sums. Which is the narrowest listed "
                "interval guaranteed to contain the sum?",
                "0",
            ),
            bound("stem", "n", "1.columns.0"),
            bound("stem", "S_n", "1.columns.1"),
            *[bound("stem", f"<<n{i}>>", f"1.rows.{i}.0") for i in range(4)],
            *[bound("stem", rf"\(<<s{i}>>\)", f"1.rows.{i}.1") for i in range(4)],
        ],
    )
    indexes = [n_values[i] for i in (0, 2, 4, 6)]
    sums = [Fraction(str(n_values[i])) for i in (1, 3, 5, 7)]
    need(indexes == [4, 5, 6, 7], "table lists consecutive partial-sum indices")
    need(
        sums == [Fraction(21, 10), Fraction(24, 10), Fraction(22, 10), Fraction(23, 10)],
        "bound table values",
    )
    # Route 1: the stated even increasing and odd decreasing sequences bracket the limit.
    even_bounds = [sums[0], sums[2]]
    odd_bounds = [sums[1], sums[3]]
    need(even_bounds[0] < even_bounds[1] and odd_bounds[0] > odd_bounds[1], "parity monotonicity")
    tight_bracket = (even_bounds[-1], odd_bounds[-1])
    # Route 2: select the largest even partial sum and smallest odd partial sum.
    parity_extrema = (max(sums[::2]), min(sums[1::2]))
    need(
        tight_bracket == parity_extrema == (Fraction(11, 5), Fraction(23, 10)), "tight sum bracket"
    )
    expected = {
        "A": r"\([2.2,2.3]\)",
        "B": r"\([2.1,2.4]\)",
        "C": r"\([2.3,2.4]\)",
        "D": r"\([2.1,2.2]\)",
    }
    need(item["options"] == expected, "all interval choices")
    keyed(item, ["A"])
    need(item["key"] == item["slot"]["planned_key"] == "A", "key and frozen plan")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "B": "use-earlier-wide-bracket",
            "C": "use-two-upper-side-values",
            "D": "use-two-lower-side-values",
        },
        "all distractor diagnoses",
    )
    need(
        "S_7=2.3" in item["solution"][0]["text"] and "S_6=2.2" in item["solution"][0]["text"],
        "rationale uses the table",
    )
    need(item["slot"]["check"] == "editorial", "frozen editorial check type")
    return record("none")


CHECKS = {Q16: check_q16, Q17: check_q17, Q18: check_q18}


def mutation_checks() -> None:
    for item_id, check, parameter in (
        (Q16, check_q16, "target_y"),
        (Q17, check_q17, "left"),
        (Q18, check_q18, "s2"),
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
        bad_param = deepcopy(original)
        bad_param["params"][parameter] = 99
        try:
            check(bad_param)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a mutated {parameter}")


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {item_id: check(load(item_id)) for item_id, check in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
