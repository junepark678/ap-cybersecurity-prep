"""Independent checks for SAT-5 module 2 lower questions 1–5."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_figures

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "items/sat/sat-5"


def q01(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-lower-q01") if item is None else item
    h, k, p = checks.inputs(
        item,
        "h",
        "k",
        "p",
        task="minimum value of",
        bindings=[
            checks.bound("figure", "(x-<<h>>)^<<p>>-<<k>>", "curves.f.expr"),
            checks.bound("figure", "y = f(x)", "curves.f.label"),
        ],
    )
    spec = checks.load_yaml(BASE / item["figure"]["spec"])
    svg = (BASE / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG disagrees with graph spec")
    curve = spec["curves"][0]
    checks.need(curve["expr"] == f"(x-{h})^{p}-{k}", "graph expression differs")
    vertex_y = -k
    checks.need(curve["domain"][0] <= h <= curve["domain"][1], "vertex is outside graph domain")
    checks.need(
        spec["points"][0]["x"] == h and spec["points"][0]["y"] == vertex_y, "marked vertex differs"
    )
    checks.need(
        vertex_y == (h - h) ** p - k and vertex_y <= (h - 1) ** p - k,
        "vertex evaluation/minimum disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, value in opts.items() if value == vertex_y])
    wrong = {
        "confuses-axis-tick": -6,
        "reports-vertex-input": h,
        "confuses-zero-with-minimum": (1 - h) ** p - k,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"vertex ({h},{vertex_y}); minimum is {vertex_y}",
        ["vertex of quadratic", "evaluate formula at h"],
    )


def q02(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-lower-q02") if item is None else item
    a, b, c = checks.inputs(
        item,
        "a",
        "b",
        "c",
        task="greatest integer x",
        bindings=[
            checks.bound(
                "stem",
                "For the inequality <<a>>x + <<b>> ≤ <<c>>, "
                "what is the greatest integer x that satisfies it?",
            )
        ],
    )
    bound = (c - b) / a
    answer = Fraction(bound.numerator // bound.denominator)
    checks.need(
        a > 0 and answer == 8 and a * answer + b <= c and a * (answer + 1) + b > c,
        "integer boundary check failed",
    )
    checks.need((c - b) / a == bound and a * bound + b == c, "isolation and substitution disagree")
    opts = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, value in opts.items() if value == answer])
    wrong = {
        "divides-by-constant": Fraction(6),
        "strict-endpoint": Fraction(7),
        "adds-constant": Fraction(10),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record("exact", "3x+4≤28 gives x≤8", ["isolate x", "test adjacent integers"])


def q03(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-lower-q03") if item is None else item
    long, short, height = checks.inputs(
        item,
        "longbase",
        "shortbase",
        "height",
        task="What is the area of the trapezoid in square centimeters?",
        bindings=[
            checks.bound("path", "((<<longbase>>+<<shortbase>>)/2)*<<height>>"),
            checks.bound(
                "figure", "Trapezoid dimensions", "title"
            ),
            checks.bound("figure", "<<longbase>>", "segments.ab.label"),
            checks.bound("figure", "<<shortbase>>", "segments.dc.label"),
            checks.bound("figure", "<<height>>", "segments.de.label"),
        ],
    )
    spec = checks.load_yaml(BASE / item["figure"]["spec"])
    svg = (BASE / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG disagrees with geometry spec")
    checks.need(
        spec["segments"][0]["label"] == str(long)
        and spec["segments"][1]["label"] == str(short)
        and spec["segments"][2]["label"] == str(height),
        "diagram labels differ",
    )
    checks.need(
        spec["angles"][0]["right"] and spec["points"][3]["y"] - spec["points"][4]["y"] == height,
        "marked height is not perpendicular/height",
    )
    stem = (
        "The closed outline ABCD is a trapezoid with AB parallel to DC. Point E lies on AB "
        "directly below D, and the right-angle mark shows that DE is the height. All lengths "
        "shown are in centimeters. What is the area of the trapezoid in square centimeters?"
    )
    checks.need(stem in checks.sat_items.stem_text(item), "stem omits defining geometry or units")
    area = (long + short) * height / 2
    checks.need(
        area == 48 and (long + short) * height / 2 == long * height / 2 + short * height / 2,
        "area methods disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, value in opts.items() if value == area])
    wrong = {
        "adds-lengths": Fraction(22),
        "multiplies-sum-by-base": Fraction(64),
        "long-base-rectangle": Fraction(72),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", "((12+4)/2)×6=48 cm²", ["trapezoid area formula", "two triangle areas"]
    )


def q04(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-lower-q04") if item is None else item
    t1, g1, t2, g2, t3, g3, t4, g4, time = checks.inputs(
        item,
        "t1",
        "g1",
        "t2",
        "g2",
        "t3",
        "g3",
        "t4",
        "g4",
        "time",
        task="how many grams are produced after 6 minutes?",
        bindings=[
            checks.bound("stem", "Heating time (min)", "1.columns.0"),
            checks.bound("stem", "Compound produced (g)", "1.columns.1"),
            checks.bound("stem", "<<t1>>", "1.rows.0.0"),
            checks.bound("stem", "<<g1>>", "1.rows.0.1"),
            checks.bound("stem", "<<t2>>", "1.rows.1.0"),
            checks.bound("stem", "<<g2>>", "1.rows.1.1"),
            checks.bound("stem", "<<t3>>", "1.rows.2.0"),
            checks.bound("stem", "<<g3>>", "1.rows.2.1"),
            checks.bound("stem", "<<t4>>", "1.rows.3.0"),
            checks.bound("stem", "<<g4>>", "1.rows.3.1"),
            checks.bound(
                "stem",
                "A least-squares line is fit to the data. According to this model, "
                "how many grams are produced after <<time>> minutes?",
                "2",
            ),
        ],
    )
    xs, ys = [t1, t2, t3, t4], [g1, g2, g3, g4]
    xbar, ybar = sum(xs) / 4, sum(ys) / 4
    slope = sum((x - xbar) * (y - ybar) for x, y in zip(xs, ys, strict=True)) / sum(
        (x - xbar) ** 2 for x in xs
    )
    intercept = ybar - slope * xbar
    prediction = slope * time + intercept
    checks.need(
        (slope, intercept, prediction) == (Fraction(5, 2), Fraction(19, 2), Fraction(49, 2)),
        "least-squares calculation changed",
    )
    checks.need(
        sum((y - (slope * x + intercept)) for x, y in zip(xs, ys, strict=True)) == 0
        and prediction == Fraction(5 * time + 19, 2),
        "residual/prediction methods disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, value in opts.items() if value == prediction])
    wrong = {
        "fits-middle-pair-only": Fraction(21),
        "uses-previous-input": Fraction(22),
        "reports-last-observation": Fraction(23),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need(
        len(item["calculator_path"]) == 2
        and item["calculator_path"][0]["op"] == "evaluate"
        and item["calculator_path"][0]["expr"] == "2.5*x+9.5"
        and "Enter x₁ = [1, 2, 4, 5]" in item["calculator_path"][0]["reads"]
        and "x₁ = [1, 2, 4, 5]" in item["calculator_path"][0]["reads"]
        and "y₁ = [12, 15, 18, 23]" in item["calculator_path"][0]["reads"]
        and item["calculator_path"][1]["expr"] == "6*2.5+9.5"
        and "After fitting" in item["calculator_path"][1]["reads"],
        "calculator path must enter paired data, fit before plotting, and evaluate the prediction",
    )
    return checks.record(
        "exact",
        "least-squares line y=2.5x+9.5; y(6)=24.5",
        ["covariance over variance", "evaluate fitted line"],
    )


def q05(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-lower-q05") if item is None else item
    (square,) = checks.inputs(
        item,
        "square",
        task="What is the value of x?",
        bindings=[
            checks.bound(
                "stem",
                "A square sign has an area of <<square>> square inches. "
                "Its side length is three inches longer than x inches, where x is positive. "
                "What is the value of x?",
                "0",
            )
        ],
    )
    root = int(square ** Fraction(1, 2))
    while root * root < square:
        root += 1
    checks.need(
        root * root == square and root == 11 and root > 3,
        "square side or positive-value condition is wrong",
    )
    checks.need(
        (root - 1) ** 2 < square < (root + 1) ** 2, "adjacent squares do not bound radicand"
    )
    checks.need((root - 11) * (root + 11) == square - 121, "difference of squares check failed")
    opts = checks.numeric_options(item)
    answer = root - 3
    checks.need(answer == 8 and answer + 3 == root, "shifted side length was not isolated")
    checks.keyed(item, [letter for letter, value in opts.items() if value == answer])
    wrong = {
        "adds-offset-to-side-length": Fraction(14),
        "treats-area-as-perimeter": Fraction(109, 4),
        "reports-side-length": Fraction(root),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "(x+3)²=121 and x>0 gives x=8",
        ["positive square root for side", "subtract the offset"],
    )


def records() -> dict[str, dict[str, Any]]:
    return {f"sat-5-m2-lower-q0{i}": fn() for i, fn in enumerate((q01, q02, q03, q04, q05), 1)}


def test_real_items() -> None:
    assert len(records()) == 5


@pytest.mark.parametrize(
    "fn,item_id",
    [(fn, f"sat-5-m2-lower-q0{i}") for i, fn in enumerate((q01, q02, q03, q04, q05), 1)],
)
def test_changed_key_is_rejected(fn: Any, item_id: str) -> None:
    item = checks.load(item_id)
    item["key"] = "A" if item["key"] != "A" else "B"
    with pytest.raises(checks.CheckFailure):
        fn(item)


@pytest.mark.parametrize(
    "fn,item_id,param",
    [
        (q01, "sat-5-m2-lower-q01", "h"),
        (q02, "sat-5-m2-lower-q02", "a"),
        (q03, "sat-5-m2-lower-q03", "height"),
        (q04, "sat-5-m2-lower-q04", "time"),
        (q05, "sat-5-m2-lower-q05", "square"),
    ],
)
def test_changed_param_is_rejected(fn: Any, item_id: str, param: str) -> None:
    item = checks.load(item_id)
    item["params"][param] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
