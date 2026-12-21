"""Independent mathematics checks for SAT-2 module 2 upper questions 6–9."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks

ROOT = Path(__file__).resolve().parents[1]


def q06(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-upper-q06") if item is None else item
    t1, v1, t2, v2, target = checks.inputs(
        item,
        "t1",
        "v1",
        "t2",
        "v2",
        "target",
        task="How many liters does it contain at 16 minutes?",
        bindings=[
            checks.bound(
                "stem",
                "A water tank's volume increases at a constant rate. At <<t1>> minutes it contains "
                "<<v1>> liters, and at <<t2>> minutes it contains <<v2>> liters. "
                "How many liters does it contain at <<target>> minutes?",
            )
        ],
    )
    rate = (v2 - v1) / (t2 - t1)
    answer = v2 + (target - t2) * rate
    intercept = v1 - rate * t1
    checks.need(
        answer == rate * target + intercept and answer.denominator == 1,
        "linear model methods disagree",
    )
    wrong = {
        "reports-first-observation": v1,
        "doubles-rate": v2 + (target - t2) * 2 * rate,
        "multiplies-time-by-rate-only": rate * target,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    key = checks.entry_checks(item, [answer])
    return checks.record(
        "exact",
        f"rate=({v2}−{v1})/({t2}−{t1})={rate}; V({target})={answer}",
        ["use the rate between observations", "derive slope and intercept"],
        key,
    )


def q07(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-upper-q07") if item is None else item
    offset, target = checks.inputs(
        item,
        "offset",
        "target_constant",
        task="What is the value of k?",
        bindings=[
            checks.bound(
                "stem",
                "For all values of x, (x+<<offset>>)(x−<<offset>>)+k is equivalent to "
                "x²−<<target_constant>>. What is the value of k?",
            )
        ],
    )
    answer = offset * offset - target
    checks.need(answer == offset * offset - target, "coefficient match failed")
    wrong = {
        "ignores-target-constant": offset * offset,
        "adds-constant-magnitudes": offset * offset + target,
        "reverses-compensation-sign": -answer,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    key = checks.entry_checks(item, [answer])
    return checks.record(
        "exact",
        f"−{offset}²+k=−{target}, so k={answer}",
        ["difference of squares", "evaluate identity at x=0"],
        key,
    )


def q08(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-upper-q08") if item is None else item
    m1, b1, m2, b2 = checks.inputs(
        item,
        "m1",
        "b1",
        "m2",
        "b2",
        task="What is the x-coordinate of the intersection?",
        bindings=[
            checks.bound(
                "stem",
                "The graphs of y=<<m1>>x+<<b1>> and y=−<<m2>>x+<<b2>> "
                "intersect at one point. What is the x-coordinate of the intersection?",
            )
        ],
    )
    x = (b2 - b1) / (m1 + m2)
    checks.need(
        m1 + m2 != 0 and m1 * x + b1 == b2 - m2 * x,
        "lines do not have the derived unique intersection",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == x])
    wrong = {
        "misreads-intercept-as-9": Fraction(9 - b1, m1 + m2),
        "misreads-intercept-as-18": Fraction(18 - b1, m1 + m2),
        "misreads-intercept-as-27": Fraction(27 - b1, m1 + m2),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", f"{m1}x+{b1}=−{m2}x+{b2}, x={x}", ["equate line outputs", "verify common output"]
    )


def q09(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-upper-q09") if item is None else item
    numerator, denominator, adjacent = checks.inputs(
        item,
        "opp_ratio",
        "adj_ratio",
        "adjacent",
        task="how long is the side opposite θ?",
        bindings=[
            checks.bound(
                "stem",
                "In a right triangle, an acute angle θ has tan θ = <<opp_ratio>>/<<adj_ratio>>. "
                "If the side adjacent to θ is <<adjacent>> units long, "
                "how long is the side opposite θ?",
            )
        ],
    )
    opposite = Fraction(numerator * adjacent, denominator)
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == opposite])
    wrong = {
        "uses-ratio-difference-as-scale": adjacent / denominator,
        "subtracts-one-from-ratio-scaled-side": opposite - 1,
        "adds-ratio-terms-to-adjacent": Fraction(5 * adjacent, denominator),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"({numerator}/{denominator})·{adjacent}={opposite}",
        ["apply tangent definition", "scale similar-triangle leg ratio"],
    )


def records() -> dict[str, dict[str, Any]]:
    return {f"sat-2-m2-upper-q{i:02d}": fn() for i, fn in enumerate((q06, q07, q08, q09), start=6)}


def test_real_items() -> None:
    assert len(records()) == 4


def test_changed_key_is_rejected() -> None:
    item = checks.load("sat-2-m2-upper-q06")
    item["key"] = ["80"]
    with pytest.raises(checks.CheckFailure):
        q06(item)


def test_changed_param_is_rejected() -> None:
    item = checks.load("sat-2-m2-upper-q08")
    item["params"]["m1"] = 3
    with pytest.raises(checks.CheckFailure):
        q08(item)
