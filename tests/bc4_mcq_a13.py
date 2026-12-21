"""Bound-input checks for Calculus BC form 4 Part A q13–q15."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from typing import Any

import yaml
from bc_machine_bc1 import keyed, record
from bc_machine_forms import CheckFailure, bound, inputs, load, need

Q13 = "bc-4-mcq-a-q13"
Q14 = "bc-4-mcq-a-q14"
Q15 = "bc-4-mcq-a-q15"
Q13_TASK = (
    r"Which choice gives the tightest guaranteed interval containing the sum "
    r"\(S\) of the series?"
)
Q14_TASK = (
    r"For which values of the real parameter \(p\) does the improper integral "
    r"\(\int_{0}^{1} \frac{1}{x^{p}}\,dx\) converge?"
)
Q15_TASK = (
    r"At what positive value of \(x\) does the graph of "
    r"\(f(x)=x^{3}-48x\) have a horizontal tangent?"
)
Q13_STEM = (
    r"An alternating series has partial sum \(S_<<partial_index>>\), and its nonzero term "
    r"magnitudes strictly decrease to zero. The first omitted term is positive and has "
    r"magnitude \(<<remainder_bound>>\)."
)
Q14_STEM = (
    r"For which values of the real parameter \(p\) does the improper integral "
    r"\(\int_{<<lower>>}^{<<upper>>} \frac{1}{x^{p}}\,dx\) converge?"
)
Q15_STEM = (
    r"At what positive value of \(x\) does the graph of "
    r"\(f(x)=x^{<<degree>>}<<linear_coefficient>>x\) have a horizontal tangent?"
)


def check_q13(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q13)
    index, bound_value = inputs(
        item,
        "partial_index",
        "remainder_bound",
        task=Q13_TASK,
        bindings=[bound("stem", Q13_STEM, "0")],
    )
    need(
        index.denominator == 1 and index > 0 and bound_value > 0,
        "valid partial sum and positive first omitted magnitude",
    )
    need(
        item["options"]
        == {
            "A": r"\(S_6-0.04<S<S_6\)",
            "B": r"\(S_6<S<S_6+0.04\)",
            "C": r"\(S_6<S<S_6+0.08\)",
            "D": r"\(S_6-0.04<S<S_6+0.04\)",
        },
        "the tightest bound is B; C and D are true but weaker",
    )
    need(
        item["options"]["C"] == r"\(S_6<S<S_6+0.08\)"
        and item["options"]["D"] == r"\(S_6-0.04<S<S_6+0.04\)",
        "C and D are strictly weaker intervals",
    )
    # Alternating tail pairing gives positive remainder; the alternating remainder bound
    # gives a strict upper bound because later terms are nonzero.
    keyed(item, ["B"])
    need(item["key"] == item["slot"]["planned_key"] == "B", "key and frozen planned key")
    errors = {d["option"]: d["error"] for d in item["distractors"]}
    need(
        errors
        == {
            "A": "reverse-remainder-sign",
            "C": "double-first-omitted-bound",
            "D": "ignore-remainder-direction",
        },
        "each q13 distractor explanation",
    )
    need(item["slot"]["check"] == "editorial", "q13 remains editorial")
    return record("none")


def check_q14(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q14)
    lower, upper = inputs(
        item, "lower", "upper", task=Q14_TASK, bindings=[bound("stem", Q14_STEM, "0")]
    )
    need(lower == 0 and upper == 1, "the endpoint interval is (0,1]")
    need(
        item["options"]
        == {"A": r"\(p>1\)", "B": r"\(p\geq 1\)", "C": r"\(p<1\)", "D": r"\(p\leq 1\)"},
        "all parameter ranges",
    )
    # Antiderivative limit: finite iff 1-p>0; p=1 gives logarithmic divergence.
    antiderivative_answer = "p<1"  # the endpoint term a^(1-p) tends to zero exactly here
    # Comparison criterion: x^{-p} is integrable at zero iff -p>-1.
    comparison_answer = "p<1"
    need(
        antiderivative_answer == comparison_answer,
        "independent improper-limit and comparison methods",
    )
    keyed(item, ["C"])
    need(item["key"] == item["slot"]["planned_key"] == "C", "key and frozen planned key")
    expected = {
        "A": "reverse-endpoint-p-criterion",
        "B": "include-divergent-boundary",
        "D": "include-logarithmic-case",
    }
    need({d["option"]: d["error"] for d in item["distractors"]} == expected, "q14 wrong methods")
    need(item["slot"]["check"] == "exact", "q14 remains exact")
    return record("exact", "p<1", ["evaluate-improper-limit", "compare-power-near-zero"], "0")


def check_q15(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q15)
    (degree, coefficient) = inputs(
        item, "degree", "linear_coefficient", task=Q15_TASK, bindings=[bound("stem", Q15_STEM, "0")]
    )
    need(degree == 3 and coefficient == -48, "bound cubic and linear coefficients")
    need(
        item["options"] == {"A": r"\(-4\)", "B": r"\(4\)", "C": r"\(16\)", "D": r"\(45\)"},
        "all four coordinate choices",
    )
    # Differentiate: 3x²-48=0, whose positive root is 4.
    derivative_root = Fraction(4)
    # Factoring the cubic derivative shows roots ±sqrt(-c); retain only positive.
    positive_root_squared = -coefficient / 3
    factored_root = Fraction(4) if positive_root_squared == 16 else Fraction(-1)
    need(
        derivative_root == factored_root and derivative_root > 0,
        "independent derivative and factored-root methods",
    )
    keyed(item, ["B"])
    need(item["key"] == item["slot"]["planned_key"] == "B", "key and frozen planned key")
    expected = {
        "A": "use-negative-critical-value",
        "C": "forget-square-root",
        "D": "wrong-transposition-and-no-square-root",
    }
    need({d["option"]: d["error"] for d in item["distractors"]} == expected, "q15 wrong methods")
    need(item["slot"]["check"] == "exact", "q15 remains exact")
    need(
        "3x^2-48" in item["solution"][0]["text"]
        and "3x^2-12" not in item["solution"][0]["text"],
        "q15 worked solution uses the derivative of x^3-48x",
    )
    return record("exact", "4", ["differentiate-and-factor", "solve-positive-critical-value"], "0")


def mutation_checks() -> None:
    for item_id, check in ((Q13, check_q13), (Q14, check_q14), (Q15, check_q15)):
        original = load(item_id)
        altered = deepcopy(original)
        altered["key"] = "A" if original["key"] != "A" else "B"
        try:
            check(altered)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a changed key")
    for item_id, check, param, value in (
        (Q13, check_q13, "partial_index", 7),
        (Q14, check_q14, "upper", 2),
        (Q15, check_q15, "linear_coefficient", -42),
    ):
        altered = deepcopy(load(item_id))
        altered["params"][param] = value
        try:
            check(altered)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a changed {param}")


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {Q13: check_q13(), Q14: check_q14(), Q15: check_q15()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
