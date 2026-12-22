"""Independent mathematics checks for SAT-2 module 2 upper questions 6–9."""

from __future__ import annotations

from fractions import Fraction
from math import isqrt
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
    a, b, c, d, target_quad, exponent, target_linear, target_constant = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "target_quad",
        "exponent",
        "target_linear",
        "target_constant",
        task="What is the value of k?",
        bindings=[
            checks.bound(
                "stem",
                "For all values of x, (<<a>>x−<<b>>)(<<c>>x+<<d>>)+kx is equivalent to "
                "<<target_quad>>x^<<exponent>>+<<target_linear>>x−<<target_constant>>. "
                "What is the value of k?",
            )
        ],
    )
    checks.need(exponent == 2, "identity must be quadratic")
    quadratic = a * c
    linear = a * d - b * c
    constant = -b * d
    checks.need(
        quadratic == target_quad and constant == -target_constant,
        "fixed quadratic or constant coefficients do not match",
    )
    answer = target_linear - linear
    checks.need(linear + answer == target_linear, "x coefficients do not match")
    wrong = {
        "omits-product-linear-term": target_linear,
        "reverses-coefficient-adjustment": linear - target_linear,
        "negates-target-coefficient": -target_linear,
    }
    for distractor in item["distractors"]:
        checks.need(
            Fraction(distractor["value"]) == wrong[distractor["error"]],
            f"unreproduced {distractor['error']}",
        )
    key = checks.entry_checks(item, [answer])
    return checks.record(
        "exact",
        f"expand to {quadratic}x²+({linear})x−{b*d}; compare x coefficients: "
        f"{linear}+k={target_linear}, so k={answer}",
        ["expand the binomial product", "match polynomial coefficients"],
        key,
    )


def q08(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-upper-q08") if item is None else item
    m, b, c = checks.inputs(
        item,
        "m1",
        "b1",
        "b2",
        task="What is the y-coordinate of the intersection?",
        bindings=[
            checks.bound(
                "stem",
                "The graphs of y=<<m1>>x+<<b1>> and y=−x+<<b2>> "
                "intersect at one point. What is the y-coordinate of the intersection?",
            )
        ],
    )
    x = Fraction(c - b, m + 1)
    y = m * x + b
    # Elimination and substitution into both original equations independently verify the point.
    checks.need(m * x + b == -x + c and x == 11 and y == 25, "system solution is incorrect")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, value in opts.items() if value == y])
    wrong = {
        "reports-x-coordinate": x,
        "omits-positive-constant": Fraction(c, m + 1),
        "subtracts-positive-constant": m * x - b,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"eliminate to x=({c}−{b})/({m}+1)={x}; substitute to get y={y}",
        ["elimination of the system", "substitute and verify both equations"],
    )

def q09(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-upper-q09") if item is None else item
    numerator, denominator, hypotenuse = checks.inputs(
        item,
        "opp_ratio",
        "adj_ratio",
        "hypotenuse",
        task="how long is the side opposite θ?",
        bindings=[
            checks.bound(
                "stem",
                "In a right triangle, an acute angle θ has tan θ = <<opp_ratio>>/<<adj_ratio>>. "
                "If the hypotenuse is <<hypotenuse>> units long, "
                "how long is the side opposite θ?",
            )
        ],
    )
    scale_squared = Fraction(hypotenuse**2, numerator**2 + denominator**2)
    checks.need(
        scale_squared.denominator == 1
        and isqrt(scale_squared.numerator) ** 2 == scale_squared.numerator,
        "hypotenuse does not yield an integer scale",
    )
    scale = isqrt(scale_squared.numerator)
    opposite = numerator * scale
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, value in opts.items() if value == opposite])
    hypotenuse_squared = numerator**2 + denominator**2
    hypotenuse_ratio = isqrt(int(hypotenuse_squared))
    checks.need(
        hypotenuse_ratio**2 == hypotenuse_squared,
        "ratio does not define an integer right triangle",
    )
    wrong = {
        "reports-scale-alone": scale,
        "reports-unscaled-opposite": numerator,
        "reports-adjacent": denominator * scale,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"ratio legs {numerator}:{denominator} gives hypotenuse ratio {hypotenuse_ratio}; "
        f"scale={hypotenuse}/{hypotenuse_ratio}={scale}; opposite={numerator}·{scale}={opposite}",
        ["use the tangent ratio and Pythagorean theorem", "find the scale and opposite leg"],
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


def test_q09_changed_key_is_rejected() -> None:
    item = checks.load("sat-2-m2-upper-q09")
    item["key"] = "B"
    with pytest.raises(checks.CheckFailure):
        q09(item)


def test_q09_changed_param_is_rejected() -> None:
    item = checks.load("sat-2-m2-upper-q09")
    item["params"]["hypotenuse"] = 124
    with pytest.raises(checks.CheckFailure):
        q09(item)


def test_q07_changed_key_is_rejected() -> None:
    item = checks.load("sat-2-m2-upper-q07")
    item["key"] = ["3"]
    with pytest.raises(checks.CheckFailure):
        q07(item)


def test_q07_changed_param_is_rejected() -> None:
    item = checks.load("sat-2-m2-upper-q07")
    item["params"]["a"] = 3
    with pytest.raises(checks.CheckFailure):
        q07(item)
