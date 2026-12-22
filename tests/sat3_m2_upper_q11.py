"""Exact and structural checks for SAT-3 m2-upper q11–q16."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from apcy import sat_figures
from apcy.yamlio import load_yaml
from sat_form_checks import CheckFailure, bound, inputs, keyed, load, need, numeric_options, record

ITEMS = Path("items/sat/sat-3")


def check_q11(item: dict[str, Any]) -> dict[str, Any]:
    price, inc, dec = inputs(
        item,
        "price",
        "increase",
        "decrease",
        task="What is the final price, in dollars?",
        bindings=[
            bound(
                "stem",
                "A device costs <<price>> dollars. Its price is increased by "
                "<<increase>> percent and then "
                "decreased by <<decrease>> percent. What is the final price, in dollars?",
            ),
            bound("path", "<<price>>*(1+<<increase>>/100)*(1-<<decrease>>/100)"),
        ],
    )
    after = price * (1 + inc / 100)
    answer = after * (1 - dec / 100)
    need(
        answer == price + price * inc / 100 - after * dec / 100 == 80, "successive changes disagree"
    )
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "applies-decrease-only": price * (1 - dec / 100),
        "adds-percentage-rates": price * (1 + (inc - dec) / 100),
        "stops-after-increase": after,
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == wrong[d["error"]], f"{d['error']} does not reproduce")
    return record(
        "exact",
        "successive multipliers and dollar-change calculation",
        ["multiply-rates", "calculate-each-dollar-change"],
    )


def check_q12(item: dict[str, Any]) -> dict[str, Any]:
    initial, elapsed, observed, target = inputs(
        item,
        "initial",
        "elapsed",
        "observed",
        "target",
        task="After how many minutes",
        bindings=[
            bound(
                "stem",
                "A water tank contains <<initial>> liters. After <<elapsed>> minutes of draining "
                "at a constant rate, it contains <<observed>> liters. After how many minutes "
                "from the start will it contain <<target>> liters?",
            )
        ],
    )
    rate = (initial - observed) / elapsed
    answer = elapsed + (observed - target) / rate
    need(
        rate == 4 and answer == 12
        and initial - rate * answer == target
        and (observed - target) / rate + elapsed == answer,
        "inferred drain rate or elapsed-time equation fails",
    )
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "treats-observed-amount-as-rate": (initial - target) / observed,
        "measures-only-after-observation": (observed - target) / rate,
        "double-counts-observed-time": initial / rate + elapsed,
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == wrong[d["error"]], f"{d['error']} does not reproduce")
    return record(
        "exact",
        "infer constant rate from timed readings, then add remaining interval to elapsed time",
        ["rate-from-two-readings", "solve-remaining-amount-and-check"],
    )


def check_q13(item: dict[str, Any]) -> dict[str, Any]:
    a, b, c, d, e, g, coefficient = inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "e",
        "g",
        "coefficient",
        task="Which expression is equivalent",
        bindings=[
            bound(
                "stem",
                r"The expression \((<<a>>x - <<b>>) + p(x + <<c>>) + "
                r"q(<<d>>x - <<e>>)\) is equivalent to \(<<coefficient>>x + 1\) for every "
                r"value of \(x\). Which expression is equivalent to "
                r"\(p(x - <<c>>) + q(<<g>>x + <<e>>)\) for every value of \(x\)?",
            )
        ],
    )
    # The first identity supplies independent coefficient and constant equations:
    # p + d*q = coefficient-a*b, c*p-e*q = 1+b.
    det = -e - c * d
    p = (-(coefficient - a * b) * e - d * (1 + b)) / det
    q = ((1 + b) - c * (coefficient - a * b)) / det
    answer_coefficient = p + g * q
    constant = -c * p + e * q
    wrong_two_q_coefficient = p + 2 * q
    doubled_p_coefficient = 2 * p + g * q
    omitted_q_multiplier = p + q
    opts = item["options"]
    need(
        det != 0 and p == 2 and q == 2 and answer_coefficient == 8 and constant == -2
        and wrong_two_q_coefficient == 6 and doubled_p_coefficient == 10
        and omitted_q_multiplier == 4
        and opts == {
            "A": "6x - 2",
            "B": "10x - 2",
            "C": "8x - 2",
            "D": "4x - 2",
        },
        "two-parameter inference or related equivalent-expression choices are incorrect",
    )
    need(
        a * b + p + d * q == coefficient
        and -b + c * p - e * q == 1
        and answer_coefficient * 0 + constant == -2
        and p * (-c) + q * e == constant,
        "matched coefficient or constant equation disagrees",
    )
    keyed(item, [k for k, v in opts.items() if v == f"{answer_coefficient}x - 2"])

    def expression(value: float) -> str:
        sign = "+" if value >= 0 else "-"
        return f"{coefficient}x {sign} {abs(value):g}"

    wrong = {
        "uses-two-for-q-x-coefficient": f"{wrong_two_q_coefficient}x - 2",
        "doubles-p-x-contribution": f"{doubled_p_coefficient}x - 2",
        "omits-q-x-multiplier": f"{omitted_q_multiplier}x - 2",
    }
    for z in item["distractors"]:
        need(opts[z["option"]] == wrong[z["error"]], f"{z['error']} does not reproduce")
    return record(
        "exact",
        "match coefficients and constants to infer two parameters, "
        "then substitute in a related expression",
        ["solve-two-parameter-coefficient-system", "substitute-parameters-and-collect"],
    )


def check_q14(item: dict[str, Any]) -> dict[str, Any]:
    base, height, surface = inputs(
        item,
        "base",
        "height",
        "surface_area",
        task="What is its volume, in cubic units?",
        bindings=[
            bound(
                "stem",
                "The figure shows a triangular base of a right prism. The total surface area "
                "of the prism is "
                "<<surface_area>> square units. What is its volume, in cubic units?",
            ),
            bound(
                "path",
                "(1/2)*<<base>>*<<height>>*((<<surface_area>>-<<base>>*<<height>>)/(<<base>>+<<height>>+10))",
            ),
            bound("figure", "Right-triangular cross section", "title"),
            bound("figure", "<<base>>", "segments.ab.label"),
            bound("figure", "<<height>>", "segments.ac.label"),
        ],
    )
    spec = load_yaml(ITEMS / item["figure"]["spec"])
    svg = (ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "triangle SVG disagrees with spec")
    need(
        spec["segments"][0]["label"] == str(base)
        and spec["segments"][1]["label"] == str(height)
        and spec["angles"][0]["right"],
        "figure dimensions or right angle disagree",
    )
    hyp = (base**2 + height**2) ** 0.5
    cross_area = base * height / 2
    length = (surface - 2 * cross_area) / (base + height + hyp)
    answer = cross_area * length
    need(
        hyp == 10
        and length == 10
        and 2 * cross_area + length * (base + height + hyp) == surface
        and answer == 240,
        "surface-area length derivation or volume fails",
    )
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "omits-triangular-ends": cross_area * (surface / (base + height + hyp)),
        "treats-surface-area-as-length": cross_area * surface,
        "counts-one-triangle": cross_area * ((surface - cross_area) / (base + height + hyp)),
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == wrong[d["error"]], f"{d['error']} does not reproduce")
    return record(
        "structural",
        "right-triangle hypotenuse, surface-area equation and prism volume",
        ["pythagorean-theorem", "solve-surface-area-for-length", "cross-section-area-times-length"],
    )


def check_q15(item: dict[str, Any]) -> dict[str, Any]:
    x, change, m, b, scale, calibration, calibration_x, reference_x = inputs(
        item,
        "input",
        "output_change",
        "slope",
        "intercept",
        "horizontal_scale",
        "calibration_delta",
        "calibration_input",
        "reference_input",
        task="at what input is g(x) 34 greater than f(−4)?",
        bindings=[
            bound(
                "stem",
                "The function f is defined for all real numbers, and the graph shows only part of its line. "
                "Let g(x) = f(<<horizontal_scale>>x) + k. If "
                "g(<<calibration_input>>) is <<calibration_delta>> greater than "
                "f(<<reference_input>>), at what input is g(x) "
                "<<output_change>> greater than f(−<<input>>)?",
            ),
            bound("figure", "<<slope>>*x+<<intercept>>", "curves.f.expr"),
            bound("figure", "y = f(x)", "curves.f.label"),
        ],
    )
    spec = load_yaml(ITEMS / item["figure"]["spec"])
    svg = (ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(
        sat_figures.check_svg(spec, svg) == [] and spec["curves"][0]["expr"] == f"{m}*x+{b}",
        "graph source differs from bound rule",
    )
    y0, y1 = m * (-x) + b, b
    rate = (y1 - y0) / x
    target_y = y0 + change
    k = (m * reference_x + b + calibration) - (m * scale * calibration_x + b)
    answer = (target_y - b - k) / (m * scale)
    need(
        (y0, y1, rate, m * scale + b, k, target_y, answer)
        == (-15, 1, 4, 9, 4, 19, 1.75)
        and m * scale * calibration_x + b + k == m * reference_x + b + calibration
        and m * scale * answer + b + k == target_y,
        "graph slope, calibration shift, and transformed target disagree",
    )
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "omits-vertical-shift": (target_y - b) / (m * scale),
        "overestimates-calibration-by-halving-delta": (target_y - b - (k + 2)) / (m * scale),
        "doubles-calibration": (target_y - b - 2 * k) / (m * scale),
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == wrong[d["error"]], f"{d['error']} does not reproduce")
    return record(
        "structural",
        "infer graph rule, calibrate vertical shift, and solve under horizontal scaling",
        ["read-two-graph-values", "calibrate-function-relation", "solve-transformed-equation"],
    )


def check_q16(item: dict[str, Any]) -> dict[str, Any]:
    h, c, x1, x2, y1, y2, power = inputs(
        item,
        "h",
        "c",
        "x1",
        "x2",
        "y1",
        "y2",
        "pow",
        task=r"If \(f(4)=56\) and \(f(6)=88\), what is the minimum value of \(f(x)\)?",
        bindings=[
            bound(
                "stem",
                r"A function is defined by \(f(x)=(x-<<h>>)^{<<pow>>}+k(x-<<h>>)+<<c>>\), "
                r"where \(k\) is a constant. If \(f(<<x1>>)=<<y1>>\) and "
                r"\(f(<<x2>>)=<<y2>>\), what is the minimum value of \(f(x)\)?",
            )
        ],
    )
    need(power == 2, "minimum requires the quadratic rule")
    need(
        x1 != x2 and x1 != h and x2 != h,
        "function readings must be distinct and away from shift origin",
    )
    delta_square = (x2 - h) ** 2 - (x1 - h) ** 2
    delta_linear = (x2 - h) - (x1 - h)
    need(delta_linear != 0, "distinct inputs must give a nonzero linear-term difference")
    k = (y2 - y1 - delta_square) / delta_linear
    vertex_x = h - k / 2
    need(x1 != vertex_x and x2 != vertex_x, "function readings must not be at the minimum")
    answer = c - k * k / 4
    need(
        (k, delta_square, delta_linear, answer) == (12, 8, 2, 7)
        and y2 - y1 == delta_square + k * delta_linear
        and answer == (vertex_x - h) ** 2 + k * (vertex_x - h) + c,
        "difference-derived coefficient and vertex minimum disagree",
    )
    opts = numeric_options(item)
    keyed(item, [letter for letter, value in opts.items() if value == answer])
    wrong = {
        "overstates-square-correction": c - k * k / 2,
        "reports-shift-origin-value": c,
        "adds-square-correction": c + k * k / 4,
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == wrong[d["error"]], f"{d['error']} does not reproduce")
    return record(
        "exact",
        "infer the shifted linear coefficient from two function readings, then complete the square",
        ["difference-of-function-values", "solve-for-coefficient", "minimum-by-completing-square"],
    )


CHECKS = {
    f"sat-3-m2-upper-q{n:02d}": fn
    for n, fn in [
        (11, check_q11),
        (12, check_q12),
        (13, check_q13),
        (14, check_q14),
        (15, check_q15),
        (16, check_q16),
    ]
}


def records() -> dict[str, dict[str, Any]]:
    return {item_id: fn(load(item_id)) for item_id, fn in CHECKS.items()}


def test_real_items_pass() -> None:
    assert set(records()) == set(CHECKS)


def test_changed_key_fails() -> None:
    item = load("sat-3-m2-upper-q11")
    item["key"] = "A"
    with pytest.raises(CheckFailure):
        check_q11(item)


def test_changed_param_fails() -> None:
    item = load("sat-3-m2-upper-q11")
    item["params"]["price"] = 200
    with pytest.raises(CheckFailure):
        check_q11(item)


@pytest.mark.parametrize(
    ("item_id", "checker", "field", "value"),
    [
        ("sat-3-m2-upper-q12", check_q12, "target", 17),
        ("sat-3-m2-upper-q13", check_q13, "e", 7),
    ],
)
def test_changed_assigned_params_fail(item_id, checker, field, value) -> None:
    item = load(item_id)
    item["params"][field] = value
    with pytest.raises(CheckFailure):
        checker(item)


def test_q13_changed_key_fails() -> None:
    item = load("sat-3-m2-upper-q13")
    item["key"] = "A"
    with pytest.raises(CheckFailure):
        check_q13(item)


def test_q14_changed_key_fails() -> None:
    item = load("sat-3-m2-upper-q14")
    item["key"] = "D"
    with pytest.raises(CheckFailure):
        check_q14(item)


def test_q15_changed_param_fails() -> None:
    item = load("sat-3-m2-upper-q15")
    item["params"]["slope"] = 5
    with pytest.raises(CheckFailure):
        check_q15(item)


def test_q16_changed_key_fails() -> None:
    item = load("sat-3-m2-upper-q16")
    item["key"] = "D"
    with pytest.raises(CheckFailure):
        check_q16(item)


@pytest.mark.parametrize(("field", "value"), [("x1", 5), ("y2", 89)])
def test_q16_changed_reading_fails(field, value) -> None:
    item = load("sat-3-m2-upper-q16")
    item["params"][field] = value
    with pytest.raises(CheckFailure):
        check_q16(item)


def test_q13_missing_coefficient_in_all_options_fails() -> None:
    item = load("sat-3-m2-upper-q13")
    item["options"] = {
        letter: option.replace("8x", "x") for letter, option in item["options"].items()
    }
    with pytest.raises(CheckFailure):
        check_q13(item)
