"""Bound-input machine checks for Calculus BC form 4 Part A q25–q26."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from typing import Any

import yaml
from bc_machine_bc1 import keyed, numeric_options, record
from bc_machine_forms import CheckFailure, bound, inputs, load, need

Q25 = "bc-4-mcq-a-q25"
Q26 = "bc-4-mcq-a-q26"
Q25_TASK = (
    r"What is the value of \(\frac{d^2y}{dx^2}\) at the parameter value "
    r"\(t=1\) for a parametric curve whose derivatives are given in the table?"
)
Q25_BINDINGS = [
    bound(
        "stem",
        r"What is the value of \(\frac{d^2y}{dx^2}\) at the parameter value "
        r"\(t=<<t_value>>\) for a parametric curve whose derivatives are given in the table?",
        "0",
    ),
    bound("stem", r"\(t\)", "1.columns.0"),
    bound("stem", r"\(<<t_value>>\)", "1.columns.1"),
    bound("stem", r"\(x'(t)\)", "1.rows.0.0"),
    bound("stem", r"\(<<x_prime>>\)", "1.rows.0.1"),
    bound("stem", r"\(y'(t)\)", "1.rows.1.0"),
    bound("stem", r"\(<<y_prime>>\)", "1.rows.1.1"),
    bound("stem", r"\(x''(t)\)", "1.rows.2.0"),
    bound("stem", r"\(<<x_doubleprime>>\)", "1.rows.2.1"),
    bound("stem", r"\(y''(t)\)", "1.rows.3.0"),
    bound("stem", r"\(<<y_doubleprime>>\)", "1.rows.3.1"),
]
Q26_TASK = r"If \(\int_{2}^{7}\ln x\,dx=7\ln 7-2\ln 2+k\), what is \(k\)?"
Q26_BINDINGS = [
    bound(
        "stem",
        r"If \(\int_{<<lower>>}^{<<upper>>}\ln x\,dx="
        r"<<upper>>\ln <<upper>>-<<lower>>\ln <<lower>>+k\), what is \(k\)?",
        "0",
    )
]


def check_q25(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q25)
    t, dx, dy, ddx, ddy = inputs(
        item, "t_value", "x_prime", "y_prime", "x_doubleprime", "y_doubleprime",
        task=Q25_TASK, bindings=Q25_BINDINGS,
    )
    need(t == 1 and dx != 0, "the bound parameter and nonzero horizontal velocity")

    # Differentiate dy/dx = y'/x' with respect to t, then divide by dx/dt.
    quotient_rule = (dx * ddy - dy * ddx) / dx**3
    # Differentiate the quotient first: (y''x' - y'x'')/(x')², then apply dt/dx.
    differentiated_quotient = (ddy * dx - dy * ddx) / (dx * dx) / dx
    answer = quotient_rule
    need(answer == differentiated_quotient, "independent quotient-rule calculations agree")

    options = numeric_options(item)
    keyed(item, [letter for letter, value in options.items() if value == answer])
    need(item["key"] == item["slot"]["planned_key"] == "D", "key matches the frozen plan")
    errors = {
        "A": "reverse-determinant-order",
        "B": "use-second-product-only",
        "C": "use-y-double-prime-as-numerator",
    }
    need(
        {d["option"]: d["error"] for d in item["distractors"]} == errors,
        "all three distractors have their specified errors",
    )
    need(
        {letter: options[letter] for letter in errors}
        == {"A": Fraction(-7, 8), "B": Fraction(-3, 8), "C": Fraction(5, 8)},
        "each q25 distractor has its intended numerical value",
    )
    need(item["slot"]["check"] == "exact", "q25 requires an exact check")
    return record(
        "exact",
        str(answer),
        ["parametric-second-derivative", "differentiate-dy-dx"],
        "0",
    )


def check_q26(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q26)
    lower, upper = inputs(item, "lower", "upper", task=Q26_TASK, bindings=Q26_BINDINGS)
    need(lower == 2 and upper == 7, "the definite integral endpoints are 2 and 7")

    # Integration by parts leaves the constant remainder -(upper - lower).
    by_parts = -(upper - lower)
    # Independently simplify [x ln(x) - x] and cancel the stated logarithmic terms.
    endpoint_evaluation = (upper * 0 - upper) - (lower * 0 - lower)
    need(by_parts == endpoint_evaluation, "independent endpoint calculations agree")

    options = numeric_options(item)
    keyed(item, [letter for letter, value in options.items() if value == by_parts])
    need(item["key"] == item["slot"]["planned_key"] == "A", "key matches the frozen plan")
    errors = {
        "B": "omit-remaining-integral",
        "C": "retain-lower-endpoint-only",
        "D": "add-endpoint-magnitudes",
    }
    need(
        {d["option"]: d["error"] for d in item["distractors"]} == errors,
        "all three distractors have their specified errors",
    )
    need(
        {letter: options[letter] for letter in errors}
        == {"B": Fraction(0), "C": Fraction(2), "D": Fraction(9)},
        "each q26 distractor has its intended numerical value",
    )
    need(item["slot"]["check"] == "exact", "q26 requires an exact check")
    return record("exact", str(by_parts), ["integration-by-parts", "endpoint-evaluation"], "0")


def mutation_checks() -> None:
    for item_id, check in ((Q25, check_q25), (Q26, check_q26)):
        original = load(item_id)
        changed_key = deepcopy(original)
        changed_key["key"] = "A" if original["key"] != "A" else "B"
        try:
            check(changed_key)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a changed key")

    for item_id, check, param in (
        (Q25, check_q25, "y_doubleprime"),
        (Q26, check_q26, "lower"),
    ):
        changed_param = deepcopy(load(item_id))
        changed_param["params"][param] += 1
        try:
            check(changed_param)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a changed {param}")


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {Q25: check_q25(), Q26: check_q26()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
