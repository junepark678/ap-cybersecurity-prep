"""Exact and structural checks for SAT-3 m2-lower q01 and q03."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
from apcy import sat_figures
from apcy.yamlio import load_yaml
from sat_form_checks import (
    CheckFailure,
    bound,
    inputs,
    keyed,
    load,
    need,
    numeric_options,
    record,
)

ITEMS = Path("items/sat/sat-3")

Q01_TASK = "What is the smaller x-coordinate of the intersections?"
Q01_BINDINGS = [
    bound(
        "stem",
        r"The graphs of \(y=x^<<power>>\) and \(y=<<m>>x<<c>>\) intersect at two points. "
        "What is the smaller x-coordinate of the intersections?",
    )
]

Q02_TASK = r"Which ordered pair \((x,y)\) is a solution to \(3x + 2y = 17\)?"
Q02_BINDINGS = [
    bound("stem", r"Which ordered pair \((x,y)\) is a solution to \(<<a>>x + <<b>>y = <<c>>\)?")
]
Q03_TASK = r"What is \(\sin A\) to the nearest hundredth?"
Q03_BINDINGS = [
    bound("figure", "Right triangle", "title"),
    bound("figure", "<<hyp>>", "segments.ab.label"),
    bound("figure", "<<opp>>", "segments.bc.label"),
    bound("figure", "<<adj>>", "segments.ac.label"),
]
Q04_TASK = "what is the upper endpoint of the interval for the population proportion, in percent?"
Q04_BINDINGS = [
    bound(
        "stem",
        "A survey estimates that <<estimate>> percent of a population supports a proposal. The margin of error is <<margin>> percentage points. According to the estimate and margin of error, what is the upper endpoint of the interval for the population proportion, in percent?",  # noqa: E501
    ),
    bound("path", "<<estimate>>+<<margin>>"),
]
Q05_TASK = "Which expression is equivalent to the given expression?"
Q05_BINDINGS = [
    bound(
        "stem",
        r"A quantity is represented by \(<<a>>(<<b>>x+<<c>>)-<<d>>(x-<<e>>)\). Which expression is equivalent to the given expression?",  # noqa: E501
    )
]


def check_q01(item: dict[str, Any]) -> dict[str, Any]:
    m, c, power = inputs(item, "m", "c", "power", task=Q01_TASK, bindings=Q01_BINDINGS)
    # Check that both plotted crossings match the supplied equations.
    need(power == 2, "the first graph must be quadratic")
    discriminant = m * m + 4 * c
    need(discriminant > 0, "the graphs must have two intersections")
    root = int(discriminant**0.5)
    need(root * root == discriminant, "the intersection roots must be integral")
    roots = sorted(((m - root) / 2, (m + root) / 2))
    need(all(x * x == m * x + c for x in roots), "intersection substitution fails")
    need(roots == [1, 5], "graph crossings are not the intended direct readings")
    options = numeric_options(item)
    keyed(item, [letter for letter, value in options.items() if value == roots[0]])
    wrong = {
        "chooses-larger-intersection": roots[1],
        "reports-y-coordinate": roots[1] ** 2,
        "adds-slope-and-root": m + roots[0],
    }
    for d in item["distractors"]:
        need(options[d["option"]] == wrong[d["error"]], f"{d['error']} does not produce its option")
    path = item["calculator_path"]
    need(
        len(path) == 2
        and path[0]["expr"] == "x^2"
        and path[1]["expr"] == f"{m}*x{c}",
        "calculator plots disagree with source equations",
    )
    return record(
        "structural",
        "direct graph reading of the smaller intersection",
        ["read-crossing-input", "confirm-calculator-plots"],
    )


def check_q02(item: dict[str, Any]) -> dict[str, Any]:
    a, b, c = inputs(item, "a", "b", "c", task=Q02_TASK, bindings=Q02_BINDINGS)
    options = item["options"]
    valid = []
    for letter, text in options.items():
        pair = tuple(Fraction(v.strip()) for v in text.strip("() ").split(","))
        if a * pair[0] + b * pair[1] == c:
            valid.append(letter)
    keyed(item, valid)
    # Solve for y independently and then check the selected pair.
    correct = options[item["key"]].strip("() ").split(",")
    x, y = (Fraction(v.strip()) for v in correct)
    need(y == (c - a * x) / b, "key fails solving equation for y")
    wrong_values = {
        "substitutes-incorrect-x": 14,
        "adds-one-to-y": 19,
        "substitutes-incorrect-pair": 16,
    }
    for d in item["distractors"]:
        text = options[d["option"]].strip("() ").split(",")
        need(
            a * Fraction(text[0]) + b * Fraction(text[1]) == wrong_values[d["error"]],
            f"{d['error']} does not reproduce",
        )
    return record("exact", "substitution and solving for y", ["test-each-pair", "solve-for-y"])


def check_q03(item: dict[str, Any]) -> dict[str, Any]:
    hyp, opp, adj = inputs(item, "hyp", "opp", "adj", task=Q03_TASK, bindings=Q03_BINDINGS)
    spec = load_yaml(ITEMS / item["figure"]["spec"])
    svg = (ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "triangle SVG disagrees with its spec")
    need(
        spec["segments"][0]["label"] == str(hyp)
        and spec["segments"][1]["label"] == str(opp)
        and spec["segments"][2]["label"] == str(adj),
        "figure labels disagree with params",
    )
    need(hyp * hyp == opp * opp + adj * adj, "side lengths do not form a right triangle")
    answer = Fraction(int(float(opp / hyp) * 100 + 0.5), 100)
    options = numeric_options(item)
    keyed(item, [letter for letter, value in options.items() if value == answer])
    errors = {
        "subtracts-adjacent-from-hypotenuse": (hyp - adj) / hyp,
        "opposite-over-adjacent": opp / adj,
        "adjacent-over-hypotenuse": adj / hyp,
    }
    for d in item["distractors"]:
        need(
            options[d["option"]] == Fraction(int(float(errors[d["error"]]) * 100 + 0.5), 100),
            f"{d['error']} does not reproduce",
        )
    return record(
        "structural",
        "figure labels, Pythagorean theorem, and sine ratio",
        ["opposite-over-hypotenuse", "right-triangle-side-coordinates"],
    )


def check_q04(item: dict[str, Any]) -> dict[str, Any]:
    estimate, margin = inputs(item, "estimate", "margin", task=Q04_TASK, bindings=Q04_BINDINGS)
    upper = estimate + margin
    endpoints = (estimate - margin, estimate + margin)
    need(
        endpoints[1] == upper and endpoints[0] < estimate < endpoints[1],
        "interval endpoints are inconsistent",
    )
    options = numeric_options(item)
    keyed(item, [letter for letter, value in options.items() if value == upper])
    mistakes = {
        "uses-lower-endpoint": estimate - margin,
        "omits-margin": estimate,
        "uses-half-margin": estimate + margin / 2,
    }
    for d in item["distractors"]:
        need(options[d["option"]] == mistakes[d["error"]], f"{d['error']} does not reproduce")
    return record(
        "exact",
        "estimate plus or minus margin and interval endpoints",
        ["upper-endpoint", "symmetric-interval"],
    )


def check_q05(item: dict[str, Any]) -> dict[str, Any]:
    a, b, c, d, e = inputs(item, "a", "b", "c", "d", "e", task=Q05_TASK, bindings=Q05_BINDINGS)
    coefficient, constant = a * b - d, a * c + d * e
    need(coefficient == 4 and constant == 23, "expanded expression coefficients disagree")
    options = item["options"]
    keyed(
        item, [letter for letter, text in options.items() if text == f"{coefficient}x+{constant}"]
    )
    errors = {
        "uses-outer-factor-as-coefficient": (a, constant),
        "omits-negative-x-term": (a * b, constant),
        "adds-x-coefficients": (a * b + d, constant),
    }
    for distractor in item["distractors"]:
        coeff, const = errors[distractor["error"]]
        need(
            options[distractor["option"]] == f"{coeff}x+{const}",
            f"{distractor['error']} does not reproduce",
        )
    return record(
        "exact",
        "distribution then coefficient and constant grouping",
        ["expand-terms", "group-like-terms"],
    )


CHECKS = {
    "sat-3-m2-lower-q01": check_q01,
    "sat-3-m2-lower-q02": check_q02,
    "sat-3-m2-lower-q03": check_q03,
    "sat-3-m2-lower-q04": check_q04,
    "sat-3-m2-lower-q05": check_q05,
}


def records() -> dict[str, dict[str, Any]]:
    return {item_id: check(load(item_id)) for item_id, check in CHECKS.items()}


def test_real_items_pass() -> None:
    assert set(records()) == {f"sat-3-m2-lower-q{q:02}" for q in range(1, 6)}


def test_changed_key_fails() -> None:
    item = load("sat-3-m2-lower-q01")
    item["key"] = "B"
    with pytest.raises(CheckFailure):
        check_q01(item)


def test_changed_param_fails() -> None:
    item = load("sat-3-m2-lower-q01")
    item["params"]["m"] = 12
    with pytest.raises(CheckFailure):
        check_q01(item)


def test_changed_q03_param_fails() -> None:
    item = load("sat-3-m2-lower-q03")
    item["params"]["opp"] = 8
    with pytest.raises(CheckFailure):
        check_q03(item)
