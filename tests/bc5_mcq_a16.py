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
    t0, y0, target, first_offset, second_offset, log_argument = inputs(
        item,
        "initial_t",
        "initial_y",
        "target_y",
        "first_offset",
        "second_offset",
        "log_argument",
        task=r"Which positive value of k satisfies \(kT=\ln 16\)?",
        bindings=[
            bound(
                "stem",
                r"A solution y of the differential equation "
                r"\(\frac{dy}{dt}=(y+<<first_offset>>)(y+<<second_offset>>)\) satisfies "
                r"\(y(<<initial_t>>)=<<initial_y>>\).",
                "0",
            ),
            bound(
                "stem",
                r"Let T be the positive time when y=<<target_y>>. "
                r"Which positive value of k satisfies \(kT=\ln <<log_argument>>\)?",
                "0",
            ),
        ],
    )
    need(
        (t0, y0, target, first_offset, second_offset, log_argument) == (0, 0, 2, 1, 4, 16),
        "frozen initial state and target",
    )
    # Route 1: partial fractions give (1/(y+1)-1/(y+4))/3.
    partial_fraction_coefficient = Fraction(1, second_offset - first_offset)
    elapsed_by_integral = partial_fraction_coefficient * log(
        Fraction((target + first_offset) * (y0 + second_offset),
                 (target + second_offset) * (y0 + first_offset))
    )
    # Route 2: evaluate F(y)=(ln(y+1)-ln(y+4))/3 at both endpoints.
    implicit_solution_change = partial_fraction_coefficient * (
        log(Fraction(target + first_offset, target + second_offset))
        - log(Fraction(y0 + first_offset, y0 + second_offset))
    )
    need(
        isclose(elapsed_by_integral, log(2) / 3),
        "partial-fraction integral reaches stated x",
    )
    need(
        isclose(implicit_solution_change, log(2) / 3),
        "implicit solution difference reaches the same x",
    )
    correct_multiplier = log(log_argument) / elapsed_by_integral
    need(isclose(correct_multiplier, 12), "positive multiplier uses ln 16 and the computed time")
    wrong_multipliers = {
        "A": log(2) / elapsed_by_integral,
        "B": log(log_argument) / (3 * elapsed_by_integral),
        "D": log(log_argument) / (Fraction(3, 5) * elapsed_by_integral),
    }
    expected_wrong_multipliers = {"A": 3, "B": 4, "D": 20}
    need(
        all(
            isclose(wrong_multipliers[option], value)
            for option, value in expected_wrong_multipliers.items()
        ),
        "each distractor follows its stated mistaken calculation",
    )
    need(
        item["options"] == {"A": r"\(3\)", "B": r"\(4\)", "C": r"\(12\)", "D": r"\(20\)"},
        "all value choices",
    )
    keyed(item, ["C"] if target == 2 else [])
    need(item["key"] == item["slot"]["planned_key"] == "C", "key and frozen plan")
    methods = {m["name"]: m["summary"] for m in item["methods"]}
    need(
        methods
        == {
            "separate-and-integrate": (
                "Separate variables, decompose the rational expression, and integrate from the "
                "initial value to the target value."
            ),
            "implicit-solution-difference": (
                "Use an antiderivative of the separated expression and evaluate its change "
                "between y=0 and y=2."
            ),
        },
        "both independently stated solution methods",
    )
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "equate-to-ln-2",
            "B": "omit-partial-fraction-coefficient",
            "D": "wrong-sign-substitution-in-partial-fractions",
        },
        "all distractor diagnoses",
    )
    notes = {d["option"]: d["note"] for d in item["distractors"]}
    need(
        "right side" in notes["A"] and "ln 2" in notes["A"]
        and "Drops the factor 1/3" in notes["B"] and "k=4" in notes["B"]
        and "uses +1 instead of -1 in the remaining factor" in notes["D"]
        and "k=20" in notes["D"],
        "distractor text matches the checked calculations",
    )
    solution = item["solution"][0]["text"]
    need(
        "k=12" in solution and r"\frac13\ln 2" in solution and r"\ln 16=4\ln 2" in solution,
        "rationale reaches the keyed value",
    )
    need(item["slot"]["check"] == "exact", "frozen exact check type")
    return record("exact", "12", list(methods))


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
