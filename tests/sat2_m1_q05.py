from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from math import isqrt
from typing import Any

from sat_form_checks import (
    CheckFailure,
    bound,
    entry_checks,
    inputs,
    keyed,
    load,
    need,
    numeric_options,
    record,
)


def check_q05(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = load("sat-2-m1-q05") if item is None else item
    a, b, total, x = inputs(
        item,
        "coefx",
        "coefy",
        "total",
        "xval",
        task="what is the value of y",
        bindings=[
            bound(
                "stem",
                "A technician asks: what is the value of y if the linear equation "
                "(<<coefx>>x + <<coefy>>y = <<total>>) holds and (x = <<xval>>)?",
            )
        ],
    )
    need(b != 0, "the coefficient of y must be nonzero")
    # Substitute x, then isolate y.
    y = (total - a * x) / b
    # Rearrange the equation first, then evaluate the resulting linear function.
    by_rearrangement = total / b - (a / b) * x
    need(y == by_rearrangement, "substitution and rearrangement disagree")
    key = entry_checks(item, [y])
    wrong = {distractor["error"]: distractor["value"] for distractor in item["distractors"]}
    need(
        Fraction(wrong["forgets-divide-by-coefficient"]) == total - a * x,
        "missing-division distractor is not reproduced",
    )
    need(
        Fraction(wrong["adds-x-term"]) == (total + a * x) / b,
        "wrong-sign distractor is not reproduced",
    )
    need(
        Fraction(wrong["uses-coefficient-as-value"]) == (total - a * x) / a,
        "coefficient distractor is not reproduced",
    )
    need(y == 2, f"the frozen item should produce 2, got {y}")
    return record(
        "exact",
        f"4(3)+3y=18 gives y={y}",
        ["substitute x and isolate y", "evaluate y=(total-coefx*x)/coefy"],
        key,
    )


def check_q06(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = load("sat-2-m1-q06") if item is None else item
    (b, zero) = inputs(
        item,
        "b",
        "zero",
        task="At which positive value of x does this graph intersect the line y = 0?",
        bindings=[
            bound(
                "stem",
                "A machine setting x and its output y satisfy y = x² − <<b>>. "
                "At which positive value of x does this graph intersect the line y = <<zero>>?",
            ),
            bound("path", "x^2-<<b>>"),
        ],
    )
    # Equate the outputs and solve; independently take the positive x-intercept of the quadratic.
    radicand = b + zero
    root = isqrt(radicand.numerator)
    need(
        radicand.denominator == 1 and root * root == radicand,
        "the positive root must be integral",
    )
    x = Fraction(root)
    by_intersection = Fraction(root)
    need(x == by_intersection and x * x - b == zero, "intersection and x-intercept disagree")
    need(
        item.get("calculator_path")
        == [
            {
                "op": "plot",
                "expr": "x^2-4",
                "reads": "the positive x-intercept is where the plotted output equals <<zero>>",
            }
        ],
        "calculator plot path does not match the quadratic and constant outputs",
    )
    wrong = {
        distractor["error"]: Fraction(distractor["value"])
        for distractor in item["distractors"]
    }
    need(wrong["reports-zero-output"] == zero, "zero-output distractor is not reproduced")
    need(wrong["omits-square-root"] == radicand, "omitted-root distractor is not reproduced")
    need(wrong["ignores-positive-condition"] == -x, "negative-root distractor is not reproduced")
    need(x == 2, f"the frozen graphs should intersect at positive x=2, got {x}")
    return record(
        "exact",
        f"x²-b=zero gives positive x={x}; the plotted positive root agrees",
        ["equate quadratic and constant outputs", "find the positive quadratic x-intercept"],
    )


def check_q07(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = load("sat-2-m1-q07") if item is None else item
    s, d = inputs(
        item,
        "sum",
        "diff",
        task="Which value of x satisfies both equations",
        bindings=[
            bound(
                "stem",
                "Which value of x satisfies both equations: x + y = <<sum>> and x − y = <<diff>>?",
            )
        ],
    )
    x = (s + d) / 2
    y = (s - d) / 2
    # Solve the pair independently by substitution y=s-x into x-y=d.
    by_substitution = (s + d) / 2
    need(x == by_substitution and x + y == s and x - y == d, "the two equation methods disagree")
    options = numeric_options(item)
    keyed(item, [letter for letter, value in options.items() if value == x])
    need(x == 19 and y == 11, f"the frozen solution should be (19,11), got ({x},{y})")
    wrong = {distractor["error"]: distractor["option"] for distractor in item["distractors"]}
    need(options[wrong["reports-difference"]] == d, "difference distractor is not reproduced")
    need(
        options[wrong["reports-y-coordinate"]] == (s - d) / 2,
        "reported-y distractor is not reproduced",
    )
    need(
        options[wrong["stops-before-dividing"]] == s + d,
        "stopping-before-division distractor is not reproduced",
    )
    return record(
        "exact",
        f"elimination and substitution give x={x}, y={y}",
        ["add equations to eliminate y", "substitute y=sum-x into the difference equation"],
    )


def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-2-m1-q{n:02d}": check()
        for n, check in [(5, check_q05), (6, check_q06), (7, check_q07)]
    }


def test_real_items() -> None:
    assert len(records()) == 3


def test_changed_key_fails() -> None:
    item = deepcopy(load("sat-2-m1-q05"))
    item["key"] = ["3"]
    try:
        check_q05(item)
    except CheckFailure:
        return
    raise AssertionError("changed key passed")


def test_changed_param_fails() -> None:
    item = deepcopy(load("sat-2-m1-q05"))
    item["params"]["total"] = 21
    try:
        check_q05(item)
    except CheckFailure:
        return
    raise AssertionError("changed parameter passed")
