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
    initial, rate, target = inputs(
        item,
        "initial",
        "rate",
        "target",
        task="After how many minutes",
        bindings=[
            bound(
                "stem",
                "A water tank contains <<initial>> liters and drains at a constant rate of "
                "<<rate>> liters per minute. After how many minutes "
                "will it contain <<target>> liters?",
            )
        ],
    )
    answer = (initial - target) / rate
    need(initial - rate * answer == target == 20 and answer == 6, "tank amount equation fails")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "uses-double-rate": (initial - target) / (rate + 2),
        "uses-target-as-loss": target / rate,
        "uses-wrong-rate": (initial - (target - 2)) / (rate / 2),
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == wrong[d["error"]], f"{d['error']} does not reproduce")
    return record(
        "exact",
        "solve remaining-amount equation and reverse-check",
        ["isolate-time", "loss-divided-by-rate"],
    )


def check_q13(item: dict[str, Any]) -> dict[str, Any]:
    a, b, c, d, e, f, g, h = inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "e",
        "f",
        "g",
        "h",
        task="Which expression is equivalent",
        bindings=[
            bound(
                "stem",
                r"Which expression is equivalent to \(<<a>>(<<b>>x - <<c>>) - "
                r"<<d>>(<<e>>x + <<f>>) + <<g>>(x - <<h>>)\) for every value of \(x\)?",
            )
        ],
    )
    coefficient = a * b - d * e + g
    constant = -a * c - d * f - g * h
    opts = item["options"]
    need(
        coefficient == 8 and constant == -31 and opts["C"] == "8x - 31",
        "distributed form is incorrect",
    )
    # Verify identity at two inputs after independently collecting terms.
    for x in (0, 2):
        direct = a * (b * x - c) - d * (e * x + f) + g * (x - h)
        need(direct == coefficient * x + constant, "expression identity fails")
    keyed(item, [k for k, v in opts.items() if v == "8x - 31"])
    wrong = {
        "reverses-subtracted-binomial-sign": f"{coefficient}x - 1",
        "coefficient-addition-error": "10x - 31",
        "partial-distribution": "8x - 25",
    }
    for z in item["distractors"]:
        need(opts[z["option"]] == wrong[z["error"]], f"{z['error']} does not reproduce")
    return record(
        "exact",
        "distribution and collection prove an identity for all x",
        ["expand-and-collect", "coefficient-and-constant"],
    )


def check_q14(item: dict[str, Any]) -> dict[str, Any]:
    base, height, length = inputs(
        item,
        "base",
        "height",
        "length",
        task="What is its volume, in cubic units?",
        bindings=[
            bound(
                "stem",
                "The figure shows the right-triangular cross section of a prism. The prism is "
                "<<length>> units long. What is its volume, in cubic units?",
            ),
            bound("path", "(1/2)*<<base>>*<<height>>*<<length>>"),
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
    answer = base * height * length / 2
    need(
        answer == (base * length / 2) * height == 120,
        "triangle-area and half-box volume methods disagree",
    )
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "hypotenuse-as-base": 10 * height * length / 2,
        "surface-area-confusion": 2 * (base * height / 2) + length * (base + height + 10),
        "base-as-length": base * height / 2 * base,
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == wrong[d["error"]], f"{d['error']} does not reproduce")
    return record(
        "structural",
        "figure dimensions and right angle; triangular prism volume",
        ["triangle-area-times-length", "half-rectangular-prism"],
    )


def check_q15(item: dict[str, Any]) -> dict[str, Any]:
    x, m, b = inputs(
        item,
        "input",
        "slope",
        "intercept",
        task="What is the value of f(−3)?",
        bindings=[
            bound(
                "stem",
                "The graph shows y = f(x), where f is a linear function. What is the value "
                "of f(−<<input>>)?",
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
    need(m * (-4) + b == -5 and m * (-2) + b == -1, "graph's explanatory points disagree")
    answer = m * (-x) + b
    need(answer == b - m * x == (-5 + -1) / 2 == -3, "substitution and linear midpoint disagree")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "nearest-plotted-output": m * (-2) + b,
        "reports-intercept": b,
        "positive-input-error": m * x + b,
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == wrong[d["error"]], f"{d['error']} does not reproduce")
    return record(
        "structural",
        "graph rule, endpoints and midpoint at queried input",
        ["substitute-negative-input", "interpolate-between-graph-points"],
    )


def check_q16(item: dict[str, Any]) -> dict[str, Any]:
    h, p, c, power = inputs(
        item,
        "h",
        "p",
        "c",
        "pow",
        task=r"What is the minimum value of \(f(x)\)?",
        bindings=[
            bound(
                "stem",
                r"A function is defined by \(f(x)=(x-<<h>>)^{<<pow>>}+<<p>>(x-<<h>>)+<<c>>\). "
                r"What is the minimum value of \(f(x)\)?",
            )
        ],
    )
    need(power == 2, "minimum requires the quadratic rule")
    answer = c - p * p / 4
    need(
        answer == (c - p * p / 4) == 4 and answer == (-p / 2) ** 2 + p * (-p / 2) + c,
        "vertex and completed-square minima disagree",
    )
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "overstates-square-correction": c - p * p / 2,
        "reports-shift-origin-value": c,
        "completes-square-with-wrong-sign": c + p * p / 4,
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == wrong[d["error"]], f"{d['error']} does not reproduce")
    return record(
        "exact",
        "complete square and evaluate at vertex",
        ["vertex-form", "minimum-by-substitution"],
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
