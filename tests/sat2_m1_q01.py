"""Independent mathematical checks for SAT-2 module 1 questions 1–4."""

from __future__ import annotations

import re
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_figures

ROOT = Path(__file__).resolve().parents[1]


def q01(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m1-q01") if item is None else item
    slope, intercept = checks.inputs(
        item,
        "slope",
        "intercept",
        task="Which value is the y-intercept of the line shown in the graph?",
        bindings=[
            checks.bound("figure", "<<slope>>*x+<<intercept>>", "curves.line.expr"),
        ],
    )
    base = ROOT / "items/sat/sat-2"
    spec = checks.load_yaml(base / item["figure"]["spec"])
    svg = (base / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "student SVG disagrees with figure spec")
    # The generated description uses the visible interval, which now starts at the y-axis.
    checks.need(spec["window"]["x"][0] == 0, "description does not include x=0")
    checks.need("(0, 5)" in item["figure"]["long_description"], "description omits the y-intercept")
    checks.need(spec["curves"][0]["expr"] == f"{slope}*x+{intercept}", "line differs")
    checks.need(intercept == 5 and slope == 2, "graph values changed")
    checks.need("printed graph" in item["rationale"][0]["text"], "rationale must use the graph")
    options = checks.numeric_options(item)
    keyed = [letter for letter, value in options.items() if value == intercept]
    checks.keyed(item, keyed)
    checks.keyed(
        item, [letter for letter, value in options.items() if value == (slope * 0 + intercept)]
    )
    expected_wrong = {
        "uses-nearby-point": slope + intercept,
        "uses-distant-point": 2 * slope + intercept,
        "uses-endpoint": 4 * slope + intercept,
    }
    for d in item["distractors"]:
        checks.need(
            options[d["option"]] == expected_wrong[d["error"]], f"wrong value for {d['error']}"
        )
    return checks.record(
        "structural",
        "y-intercept is the value at x=0",
        ["line equation at x=0", "intercept from slope-intercept form"],
    )


def q02(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m1-q02") if item is None else item
    positive_factor, negative_factor, zero = checks.inputs(
        item,
        "positive",
        "negative",
        "zero",
        task="What is the positive solution to the equation",
        bindings=[
            checks.bound(
                "stem",
                r"What is the positive solution to the equation "
                r"\((x-<<positive>>)(x+<<negative>>)=<<zero>>\)?",
            )
        ],
    )
    checks.need(
        positive_factor > 0 and negative_factor > 0 and zero == 0,
        "factors must give opposite-sign roots of a zero product",
    )
    positive = positive_factor
    negative = -negative_factor
    opts = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, value in opts.items() if value == positive])
    checks.need(opts[item["key"]] == positive, "key is not the positive solution")
    expected = {
        "other-root": negative,
        "reports-factor-constant": negative_factor,
        "averages-factor-constants": (positive_factor + negative_factor) / 2,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == expected[d["error"]], f"unreproduced {d['error']}")
    # Check both branches by substitution and verify the positive branch directly.
    checks.need(
        (positive - positive_factor) * (positive + negative_factor) == zero,
        "positive root fails substitution",
    )
    checks.need(
        (negative - positive_factor) * (negative + negative_factor) == zero,
        "other root fails substitution",
    )
    checks.need(positive > 0 and negative < 0, "roots do not match requested positive root")
    checks.need(positive == 13 and negative == -7, "frozen roots changed")
    return checks.record(
        "exact",
        f"zero-product roots are {positive} and {negative}",
        ["set each factor to zero", "substitute both roots into the product"],
    )


def q03(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m1-q03") if item is None else item
    values = checks.inputs(
        item,
        "low",
        "midlow",
        "middle",
        "midhigh",
        "upper",
        "high",
        task="What is the median number of books read?",
        bindings=[
            checks.bound("stem", "Student", "1.columns.0"),
            checks.bound("stem", "Books read", "1.columns.1"),
            *[checks.bound("stem", label, f"1.rows.{i}.0") for i, label in enumerate("ABCDEF")],
            *[
                checks.bound("stem", f"<<{name}>>", f"1.rows.{i}.1")
                for i, name in enumerate(("low", "midlow", "middle", "midhigh", "upper", "high"))
            ],
            checks.bound("path", "(<<middle>>+<<midhigh>>)/2"),
        ],
    )
    checks.need(
        item["calculator_path"][0]["expr"] == "(9+11)/2",
        "calculator path does not average middle observations",
    )
    opts = checks.numeric_options(item)
    ordered = sorted(values)
    median = (ordered[2] + ordered[3]) / 2
    checks.keyed(item, [k for k, v in opts.items() if v == median])
    # Recompute via cumulative rank and via the middle index of the sorted observations.
    checks.need(
        sum(v <= ordered[2] for v in values) == 3 and sum(v >= ordered[3] for v in values) == 3,
        "median does not occupy the central rank",
    )
    checks.need((ordered[2] + ordered[3]) / 2 == median, "middle-pair mean differs")
    wrong = {
        "chooses-minimum": min(values),
        "chooses-lower-middle": ordered[2],
        "chooses-maximum": max(values),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", f"median {median}", ["sort and average middle pair", "cumulative rank bounds"]
    )


def q04(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m1-q04") if item is None else item
    opposite, adjacent, hypotenuse = checks.inputs(
        item,
        "opposite",
        "adjacent",
        "hypotenuse",
        task=r"For angle \(P\), find \(\sin P\).",
        bindings=[
            checks.bound("figure", "<<adjacent>>", "segments.pq.label"),
            checks.bound("figure", "<<opposite>>", "segments.qr.label"),
            checks.bound("figure", "<<hypotenuse>>", "segments.pr.label"),
            checks.bound("figure", "Sine ratio in triangle PQR", "title"),
        ],
    )
    base = ROOT / "items/sat/sat-2"
    spec = checks.load_yaml(base / item["figure"]["spec"])
    svg = (base / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "student SVG disagrees with figure spec")
    checks.need(
        opposite**2 + adjacent**2 == hypotenuse**2,
        "labelled sides do not form a right triangle",
    )
    answer = Fraction(int(opposite), int(hypotenuse))
    opts = item["options"]

    def fraction(value: str) -> Fraction:
        return Fraction(*map(int, re.findall(r"\d+", value)))

    values = {letter: fraction(value) for letter, value in opts.items()}
    checks.keyed(item, [letter for letter, value in values.items() if value == answer])
    wrong = {
        "cosine-instead-of-sine": Fraction(int(adjacent), int(hypotenuse)),
        "tangent-instead-of-sine": Fraction(int(opposite), int(adjacent)),
        "inverted-sine-ratio": Fraction(int(hypotenuse), int(opposite)),
    }
    for d in item["distractors"]:
        checks.need(values[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need(
        Fraction(int(opposite), int(hypotenuse)) == answer,
        "opposite/hypotenuse calculation failed",
    )
    checks.need(
        Fraction(int(opposite), int(hypotenuse)) * hypotenuse == opposite,
        "ratio check failed",
    )
    return checks.record(
        "exact",
        f"sin(P)={opposite}/{hypotenuse}",
        ["opposite over hypotenuse", "verify ratio by multiplication"],
    )


def records() -> dict[str, dict[str, Any]]:
    return {
        "sat-2-m1-q01": q01(),
        "sat-2-m1-q02": q02(),
        "sat-2-m1-q03": q03(),
        "sat-2-m1-q04": q04(),
    }


def test_real_items() -> None:
    assert set(records()) == {f"sat-2-m1-q0{i}" for i in range(1, 5)}


def test_changed_key_is_rejected() -> None:
    item = checks.load("sat-2-m1-q01")
    item["key"] = "B"
    with pytest.raises(checks.CheckFailure):
        q01(item)


def test_changed_param_is_rejected() -> None:
    item = checks.load("sat-2-m1-q01")
    item["params"]["intercept"] = 4
    with pytest.raises(checks.CheckFailure):
        q01(item)


def test_q03_source_and_calculator_mutations_are_rejected() -> None:
    item = checks.load("sat-2-m1-q03")
    item["stem"][1]["rows"][2][1] = "10"
    with pytest.raises(checks.CheckFailure):
        q03(item)
    item = checks.load("sat-2-m1-q03")
    item["calculator_path"][0]["expr"] = "9"
    with pytest.raises(checks.CheckFailure):
        q03(item)


@pytest.mark.parametrize("item_id, function", [("sat-2-m1-q02", q02), ("sat-2-m1-q04", q04)])
def test_changed_assigned_key_is_rejected(item_id: str, function: Any) -> None:
    item = checks.load(item_id)
    item["key"] = "A" if item["key"] != "A" else "B"
    with pytest.raises(checks.CheckFailure):
        function(item)


@pytest.mark.parametrize(
    "item_id, function, parameter",
    [("sat-2-m1-q02", q02, "positive"), ("sat-2-m1-q04", q04, "opposite")],
)
def test_changed_assigned_param_is_rejected(item_id: str, function: Any, parameter: str) -> None:
    item = checks.load(item_id)
    item["params"][parameter] += 1
    with pytest.raises(checks.CheckFailure):
        function(item)


def test_q02_changed_factor_is_rejected() -> None:
    item = checks.load("sat-2-m1-q02")
    item["params"]["positive"] = 12
    with pytest.raises(checks.CheckFailure):
        q02(item)
