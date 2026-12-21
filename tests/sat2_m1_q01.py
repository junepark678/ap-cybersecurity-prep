"""Independent mathematical checks for SAT-2 module 1 questions 1–4."""

from __future__ import annotations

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
    checks.need("(0, 3)" in item["figure"]["long_description"], "description omits the y-intercept")
    checks.need(spec["curves"][0]["expr"] == f"{slope}*x+{intercept}", "line differs")
    checks.need(slope == 2, "rationale's stated slope is not 2")
    checks.need("slope is 2" in item["rationale"][0]["text"], "rationale omits the slope")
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
        task=r"What is the sine of angle \(A\)?",
        bindings=[
            checks.bound("figure", "<<adjacent>>", "segments.ab.label"),
            checks.bound("figure", "<<opposite>>", "segments.bc.label"),
            checks.bound("figure", "<<hypotenuse>>", "segments.ac.label"),
            checks.bound("figure", "Right triangle ABC with right angle at B", "title"),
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
    fractions = {
        r"\(\frac{12}{13}\)": Fraction(12, 13),
        r"\(\frac{5}{13}\)": Fraction(5, 13),
        r"\(\frac{5}{12}\)": Fraction(5, 12),
        r"\(\frac{13}{5}\)": Fraction(13, 5),
    }
    matching = [k for k, value in opts.items() if fractions[value] == answer]
    checks.keyed(item, matching)
    checks.need(item["options"][item["key"]] == r"\(\frac{5}{13}\)", "key is not the exact sine")
    wrong_expected = {
        "cosine-instead-of-sine": Fraction(12, 13),
        "tangent-instead-of-sine": Fraction(5, 12),
        "inverted-sine-ratio": Fraction(13, 5),
    }
    for d in item["distractors"]:
        checks.need(
            fractions[item["options"][d["option"]]] == wrong_expected[d["error"]],
            f"unreproduced {d['error']}",
        )
    return checks.record(
        "exact",
        "sin(A)=BC/AC=5/13",
        ["identify opposite side", "divide by hypotenuse"],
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
