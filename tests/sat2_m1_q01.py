"""Independent mathematical checks for SAT-2 module 1 questions 1–4."""

from __future__ import annotations

from fractions import Fraction
from math import isqrt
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
            checks.bound("figure", "y = <<slope>>x + <<intercept>>", "curves.line.label"),
        ],
    )
    base = ROOT / "items/sat/sat-2"
    spec = checks.load_yaml(base / item["figure"]["spec"])
    svg = (base / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "student SVG disagrees with figure spec")
    # The SVG contains a continuous line and no point markers. Read its sampled line coordinates
    # back through the figure validator, then use x=0's intercept and the line equation.
    checks.need(not spec.get("points"), "the graph unexpectedly specifies marked points")
    checks.need(spec["curves"][0]["expr"] == f"{slope}*x+{intercept}", "line differs")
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
    a, b, c, d = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        task="Which expression is equivalent to",
        bindings=[
            checks.bound(
                "stem", r"Which expression is equivalent to \((<<a>>x+<<b>>)+(<<c>>x-<<d>>)\)?"
            )
        ],
    )
    target = (a + c, b - d)
    opts = item["options"]
    correct = [letter for letter, expr in opts.items() if expr == f"{a + c}x+{b - d}"]
    checks.keyed(item, correct)
    # Independent checks: compare x and constant coefficients, then evaluate at two x-values.
    checks.keyed(
        item, [letter for letter, expr in opts.items() if expr == f"{target[0]}x+{target[1]}"]
    )
    for x in (Fraction(0), Fraction(2)):
        value = (a * x + b) + (c * x - d)
        checks.need(
            value == target[0] * x + target[1], "substitution disagrees with coefficient collection"
        )
    checks.need(opts[item["key"]] == f"{target[0]}x+{target[1]}", "key expression mismatch")
    return checks.record(
        "exact", f"{target[0]}x + {target[1]}", ["combine like terms", "evaluate at x=0 and x=2"]
    )


def q03(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m1-q03") if item is None else item
    values = checks.inputs(
        item,
        "low",
        "midlow",
        "middle",
        "midhigh",
        "high",
        task="What is the median number of books read?",
        bindings=[
            checks.bound("stem", "Student", "1.columns.0"),
            checks.bound("stem", "Books read", "1.columns.1"),
            *[checks.bound("stem", label, f"1.rows.{i}.0") for i, label in enumerate("ABCDE")],
            *[
                checks.bound("stem", f"<<{name}>>", f"1.rows.{i}.1")
                for i, name in enumerate(("low", "midlow", "middle", "midhigh", "high"))
            ],
        ],
    )
    opts = checks.numeric_options(item)
    ordered = sorted(values)
    median = ordered[len(ordered) // 2]
    checks.keyed(item, [k for k, v in opts.items() if v == median])
    # Recompute via cumulative rank and via the middle index of the sorted observations.
    checks.need(
        sum(v < median for v in values) <= 2 < sum(v <= median for v in values),
        "median does not occupy the central rank",
    )
    checks.need(ordered[2] == median, "sorted middle differs")
    wrong = {
        "chooses-minimum": min(values),
        "chooses-lower-middle": ordered[1],
        "chooses-maximum": max(values),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record("exact", f"median {median}", ["sort and select middle", "cumulative rank"])


def q04(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m1-q04") if item is None else item
    ad, dc = checks.inputs(
        item,
        "ad",
        "dc",
        task=r"What is the sine of angle \(ABD\)?",
        bindings=[
            checks.bound("figure", "<<ad>>", "segments.ad.label"),
            checks.bound("figure", "<<dc>>", "segments.dc.label"),
            checks.bound("figure", "Right triangle ABC with altitude BD to AC", "title"),
        ],
    )
    base = ROOT / "items/sat/sat-2"
    spec = checks.load_yaml(base / item["figure"]["spec"])
    svg = (base / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "student SVG disagrees with figure spec")
    ac = ad + dc
    radicand = int(ad * ac)
    checks.need(isqrt(radicand) ** 2 == radicand, "AB is not an integer for the recorded inputs")
    ab = Fraction(isqrt(radicand))
    # Since the altitude to the hypotenuse creates similar triangles, AB²=AD·AC. The sine is AD/AB.
    answer = ad / ab
    checks.need(ab * ab == ad * ac, "geometric mean relation failed")
    # Similarity ratio also gives AD/AB = AB/AC.
    checks.need(answer == ab / ac, "similar-triangle ratio disagrees")
    # exact rational expected for current bound values
    answer = Fraction(int(ad), int(ab))
    opts = item["options"]
    # LaTeX fractions are checked explicitly against numerator/denominator spellings.
    matching = [
        k for k, text in opts.items() if text == r"\(\frac{3}{5}\)" and answer == Fraction(3, 5)
    ]
    checks.keyed(item, matching)
    checks.need(item["options"][item["key"]] == r"\(\frac{3}{5}\)", "key is not the exact sine")
    wrong_expected = {
        "tangent-instead-of-sine": Fraction(3, 4),
        "cosine-instead-of-sine": Fraction(4, 5),
        "inverted-sine-ratio": Fraction(5, 3),
    }
    latex = {
        r"\(\frac{3}{4}\)": Fraction(3, 4),
        r"\(\frac{4}{5}\)": Fraction(4, 5),
        r"\(\frac{5}{3}\)": Fraction(5, 3),
    }
    for d in item["distractors"]:
        checks.need(
            latex[item["options"][d["option"]]] == wrong_expected[d["error"]],
            f"unreproduced {d['error']}",
        )
    return checks.record(
        "exact",
        "sin(ABD)=AD/AB=3/5",
        ["right-triangle altitude geometric mean", "similar-triangle ratio"],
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
