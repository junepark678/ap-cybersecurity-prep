"""Independent checks for SAT-4 module 2 upper questions 11–16."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_figures
from apcy.yamlio import load_yaml

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "items/sat/sat-4"


def q11(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q11") if item is None else item
    time, slope, intercept = checks.inputs(
        item,
        "time",
        "slope",
        "intercept",
        task="What temperature does the model predict",
        bindings=[
            checks.bound(
                "stem",
                "After a greenhouse heater is switched off, the graph shows the air temperature "
                "model through the second marked point. The same rate applies through minute 10. "
                "Here, x is minutes after shutoff and y is temperature in °C. What temperature "
                "does the model predict at x = <<time>> minutes?",
            ),
            checks.bound("figure", "<<slope>>*x+<<intercept>>", "curves.f.expr"),
            checks.bound("figure", "Model", "curves.f.label"),
        ],
    )
    spec = load_yaml(BASE / item["figure"]["spec"])
    svg = (BASE / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "graph SVG differs from source")
    checks.need(
        spec["curves"][0]["expr"] == f"{slope}*x+{intercept}"
        and spec["curves"][0]["domain"] == [0, 8]
        and spec["window"] == {"x": [0, 8], "y": [50, 80]}
        and spec["curves"][0]["label"]["text"] == "Model",
        "graph data differ",
    )
    checks.need(
        [(point["x"], point["y"], point["label"]["text"]) for point in spec["points"]]
        == [(2, 71, "(2, 71)"), (8, 53, "(8, 53)")]
        and "2 marked points" in item["figure"]["alt"]
        and "(2, 71)" in item["figure"]["long_description"]
        and "(8, 53)" in item["figure"]["long_description"],
        "marked graph anchors or descriptions differ",
    )
    # The two stated reference coordinates determine the slope and intercept independently.
    x1, y1, x2, y2 = 2, 71, 8, 53
    rate = Fraction(y2 - y1, x2 - x1)
    start = y1 - rate * x1
    answer_from_points = y2 + rate * (time - x2)
    answer_from_model = slope * time + intercept
    checks.need(
        (rate, start, answer_from_points, answer_from_model) == (-3, 77, 47, 47)
        and answer_from_points == answer_from_model,
        "coordinate and function methods disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == answer_from_points])
    wrong = {
        "uses-decrease-two": start - 2 * time,
        "uses-reference-input": y2,
        "misreads-intercept": 80 + rate * time,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "(2,71),(8,53) give rate −3; extrapolate from x=8 to 10 to get 47",
        ["derive slope and intercept from coordinates", "extend the rate from the second point"],
    )


def q12(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q12") if item is None else item
    prior, increase = checks.inputs(
        item,
        "prior",
        "increase",
        task="What is the projected number of visitors this year?",
        bindings=[
            checks.bound(
                "stem",
                "A wildlife reserve recorded <<prior>> visitors last year. This year, the count "
                "is projected to be <<increase>>% higher. What is the projected number of visitors "
                "this year?",
            )
        ],
    )
    checks.need(
        item["slot"]["calculator_use"] == "arithmetic"
        and item["calculator_path"]
        == [
            {
                "op": "evaluate",
                "expr": f"{prior}*{increase}/100",
                "reads": str(prior * increase / 100),
            },
            {
                "op": "evaluate",
                "expr": f"{prior}+{prior * increase / 100}",
                "reads": str(prior + prior * increase / 100),
            },
        ],
        "calculator path differs",
    )
    gain = prior * increase / 100
    answer = prior + gain
    checks.need(
        (gain, answer) == (8424, 55224) and answer == prior * (100 + increase) / 100,
        "percentage methods disagree",
    )
    numeric_item = {**item, "options": {k: v.replace(",", "") for k, v in item["options"].items()}}
    opts = checks.numeric_options(numeric_item)
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "omits-percentage-change": prior,
        "uses-nineteen-percent": prior * Fraction(119, 100),
        "uses-twenty-percent": prior * Fraction(120, 100),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", "46,800×1.18=55,224", ["add 18% of baseline", "multiply by growth factor"]
    )


def q13(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q13") if item is None else item
    a, b, power, c = checks.inputs(
        item,
        "a",
        "b",
        "power",
        "c",
        task="Which expression is equivalent",
        bindings=[
            checks.bound(
                "stem",
                r"Which expression is equivalent to \((<<a>>x+<<b>>)^{<<power>>}-"
                r"(<<a>>x-<<b>>)^{<<power>>}+(x-<<c>>)(x+<<c>>)-x^{<<power>>}\) "
                r"for every value of \(x\)?",
            )
        ],
    )
    checks.need(power == 2, "power is not two")
    linear = 4 * a * b
    constant = -(c**2)
    answer = f"{linear}x{int(constant):+d}"
    opts = {k: v.replace(" ", "").replace("−", "-") for k, v in item["options"].items()}
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    direct = (a * 1 + b) ** 2 - (a * 1 - b) ** 2 + (1 - c) * (1 + c) - 1**power
    checks.need(
        (linear, constant, direct) == (24, -16, 8) and direct == linear + constant,
        "polynomial methods disagree",
    )
    wrong = {
        "reverses-second-difference": "24x+16",
        "halves-first-difference": "12x-16",
        "miscomputes-square-constant": "24x-25",
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "difference of squares gives 24x; remainder is −16",
        ["factor both differences", "expand and collect terms"],
    )


def q14(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q14") if item is None else item
    ext = checks.inputs(
        item,
        "ext_angle",
        task="What is the measure of angle ABC, in degrees?",
        bindings=[
            checks.bound(
                "stem",
                "In the figure, side AC of triangle ABC is extended through A to D. The triangle "
                "is isosceles with AB = AC, and angle DAB measures <<ext_angle>>°. "
                "What is the measure "
                "of angle ABC, in degrees?",
            ),
            checks.bound("figure", "Isosceles", "title"),
            checks.bound("figure", "124°", "angles.dab.label"),
        ],
    )
    ext = ext[0]
    spec = load_yaml(BASE / item["figure"]["spec"])
    svg = (BASE / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "geometry SVG differs from source")
    points = {p["id"]: p for p in spec["points"]}
    ax, ay = float(points["A"]["x"]), float(points["A"]["y"])
    bx, by = float(points["B"]["x"]), float(points["B"]["y"])
    cx, cy = float(points["C"]["x"]), float(points["C"]["y"])
    ab2 = (ax - bx) ** 2 + (ay - by) ** 2
    ac2 = (ax - cx) ** 2 + (ay - cy) ** 2
    checks.need(abs(ab2 - ac2) < 1e-5, "isosceles geometry differs")
    checks.need(Fraction(ext) == 124, "exterior-angle parameter differs")
    apex = 180 - ext
    answer = (180 - apex) / 2
    alternate = ext / 2
    checks.need((apex, answer, alternate) == (56, 62, 62), "angle methods disagree")
    key = checks.entry_checks(item, [answer])
    wrong = {
        "halves-apex-angle": apex / 2,
        "reports-adjacent-angle": apex,
        "reports-exterior-angle": ext,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "180−124=56; equal base angles are (180−56)/2=62",
        ["linear pair then triangle sum", "exterior angle theorem and equal remote angles"],
        key,
    )


def q15(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q15") if item is None else item
    x1, y1, x2, y2, x_query, x_reference = checks.inputs(
        item,
        "x1", "y1", "x2", "y2", "x_query", "x_reference",
        task="What is the signed difference",
        bindings=[checks.bound(
            "stem",
            r"A linear function \(f\) satisfies \(f(<<x1>>)=<<y1>>\) and \(f(<<x2>>)=<<y2>>\). "
            r"What is the signed difference \(f(<<x_query>>)-f(<<x_reference>>)\)?",
        )],
    )
    slope = Fraction(y2-y1, x2-x1)
    answer = slope * (x_query-x_reference)
    intercept = y1-slope*x1
    answer_by_values = (slope*x_query+intercept)-(slope*x_reference+intercept)
    checks.need((slope, answer, answer_by_values) == (-3, -21, -21), "linear methods disagree")
    key = checks.entry_checks(item, [answer])
    wrong = {
        "reports-magnitude-of-signed-difference": -answer,
        "uses-output-difference-as-rate": y2-y1,
        "uses-input-difference-as-output-difference": -(x_query-x_reference),
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", "(4−19)/(7−2)=−3; over 10−3=7, the signed difference is −21",
        ["scale input interval by inferred slope", "derive intercept and subtract function values"],
        key,
    )

def q16(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q16") if item is None else item
    h, k, point_x, point_y, query, power = checks.inputs(
        item, "h", "k", "xpoint", "ypoint", "xquery", "power",
        task="What is",
        bindings=[checks.bound(
            "stem",
            r"A quadratic function has vertex \((-<<h>>,<<k>>)\) and can be written as "
            r"\(f(x)=a(x+<<h>>)^<<power>>+<<k>>\). The point "
            r"\((<<xpoint>>,<<ypoint>>)\) is on its graph. What is \(f(<<xquery>>)\)?",
        )],
    )
    h = -h
    checks.need(
        power == 2 and query-h != h-point_x,
        "query is symmetric with the known point or power changed",
    )
    point_distance = point_x-h
    query_distance = query-h
    a = Fraction(point_y-k, point_distance**2)
    answer = a*query_distance**2+k
    quadratic_coefficient = a
    linear_coefficient = -2*a*h
    constant = a*h**2+k
    expanded_answer = quadratic_coefficient*query**2+linear_coefficient*query+constant
    checks.need((a, answer, expanded_answer) == (2, 52, 52), "quadratic methods disagree")
    opts = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, value in opts.items() if value == answer])
    wrong = {
        "assumes-unit-scale": query_distance**2+k,
        "uses-point-height-as-offset": a*query_distance**2+point_y,
        "divides-rise-by-distance-not-square": (
            Fraction(point_y-k, point_distance)*query_distance**2+k
        ),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", "Point and vertex give a=32/16=2; f(2)=2·25+2=52",
        ["solve vertex form then evaluate", "expand the recovered quadratic and evaluate"],
    )


FUNCTIONS = [q11, q12, q13, q14, q15, q16]


def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-4-m2-upper-q{i:02d}": fn() for i, fn in zip(range(11, 17), FUNCTIONS, strict=True)
    }


@pytest.mark.parametrize("fn", FUNCTIONS)
def test_real_item(fn: Any) -> None:
    fn()


@pytest.mark.parametrize("fn", FUNCTIONS)
def test_changed_key_rejected(fn: Any) -> None:
    index = FUNCTIONS.index(fn) + 11
    item = checks.load(f"sat-4-m2-upper-q{index:02d}")
    if item["slot"]["format"] == "spr":
        item["key"][0] = "999"
    else:
        item["key"] = "A" if item["key"] != "A" else "B"
    with pytest.raises(checks.CheckFailure):
        fn(item)


@pytest.mark.parametrize("fn", FUNCTIONS)
def test_changed_param_rejected(fn: Any) -> None:
    index = FUNCTIONS.index(fn) + 11
    item = checks.load(f"sat-4-m2-upper-q{index:02d}")
    name = next(iter(item["params"]))
    item["params"][name] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
