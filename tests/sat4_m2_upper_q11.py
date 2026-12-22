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
    time, slope, intercept, ymin, ymax, ystep = checks.inputs(
        item,
        "time",
        "slope",
        "intercept",
        "ymin",
        "ymax",
        "ystep",
        task="What temperature does the model predict",
        bindings=[
            checks.bound(
                "stem",
                "After a greenhouse heater is switched off, the graph shows the air temperature "
                "model through the second marked point. The same rate applies through "
                "minute <<time>>.",
            ),
            checks.bound(
                "stem",
                "The y-axis is marked from <<ymin>> to <<ymax>> °C in increments of <<ystep>> °C. "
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
        and spec["grid"]["step"] == 5
        and (ymin, ymax, ystep) == (50, 80, 5)
        and spec["title"] == "Straight line"
        and spec["curves"][0]["label"]["text"] == "Model",
        "graph data differ",
    )
    checks.need(
        [(point["x"], point["y"], point["label"]["text"]) for point in spec["points"]]
        == [(2, 71, "(2, 71)"), (8, 53, "(8, 53)")]
        and "2 marked points" in item["figure"]["alt"]
        and "curve Model" in item["figure"]["long_description"]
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
        "subtraction-error-in-slope": y2 + Fraction(-15, 6) * (time - 8),
        "uses-decrease-two": y2 - 2 * (time - 8),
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
    current, increase, decrease = checks.inputs(
        item,
        "current",
        "increase",
        "decrease",
        task="By what percent is next year's projected count higher than last year's count?",
        bindings=[
            checks.bound(
                "stem",
                "A wildlife reserve's visitor count this year is <<current>>, which is "
                "<<increase>>% higher than last year's count. Next year's count is projected "
                "to be <<decrease>>% lower than this year's. By what percent is next year's "
                "projected count higher than last year's count?",
            )
        ],
    )
    prior = current / (1 + increase / 100)
    next_year = current * (1 - decrease / 100)
    gain = next_year - prior
    answer = gain / prior * 100
    checks.need(
        item["slot"]["calculator_use"] == "arithmetic"
        and item["calculator_path"]
        == [
            {
                "op": "evaluate",
                "expr": f"{current}/1.2",
                "reads": "45000",
            },
            {
                "op": "evaluate",
                "expr": f"{current}*0.9",
                "reads": "48600",
            },
            {"op": "evaluate", "expr": "(48600-45000)/45000*100", "reads": "8"},
        ],
        "calculator path differs",
    )
    checks.need(
        (current, increase, decrease, prior, next_year, gain, answer)
        == (54000, 20, 10, 45000, 48600, 3600, 8)
        and current == prior * Fraction(100 + increase, 100)
        and next_year == current * Fraction(100 - decrease, 100),
        "reverse/second-change calculations disagree",
    )
    opts = {k: Fraction(v.strip("%")) for k, v in item["options"].items()}
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "reports-next-year-change-from-current": decrease,
        "reports-first-increase": increase,
        "divides-by-projected-count": Fraction(
            str(round(float(Fraction(gain, next_year) * 100), 1))
        ),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", "54,000/1.20=45,000; 54,000×0.90=48,600; relative gain=8%",
        ["reverse percentage to recover baseline", "apply second change and compare to baseline"],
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
    coefficient_x, x_known, y_known, total, x_new = checks.inputs(
        item,
        "coefficient_x", "x_known", "y_known", "total", "x_new",
        task="What is the value of",
        bindings=[checks.bound(
            "stem",
            r"The equation \(<<coefficient_x>>x+cy=<<total>>\) has the "
            r"solution \((<<x_known>>,<<y_known>>)\). "
            r"What is the value of \(y\) in a solution for which \(x=<<x_new>>\)?",
        )],
    )
    coefficient_y = Fraction(total - coefficient_x*x_known, y_known)
    remaining = total - coefficient_x*x_new
    answer = remaining / coefficient_y
    answer_by_substitution = Fraction(total-coefficient_x*x_new, coefficient_y)
    checks.need(
        (coefficient_y, remaining, answer, answer_by_substitution) == (4, 8, 2, 2),
        "coefficient inference or new-condition solution disagrees",
    )
    key = checks.entry_checks(item, [answer])
    wrong = {
        "divides-remainder-by-two-variable-coefficient-twice": answer / 2,
        "carries-indexed-y-to-new-condition": Fraction(y_known),
        "reports-unscaled-remainder": remaining,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", "2(4)+3c=20 gives c=4; 2(6)+4y=20 then gives y=2",
        [
            "infer hidden coefficient then isolate y",
            "compute remainder and divide by recovered coefficient",
        ],
        key,
    )

def q16(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q16") if item is None else item
    xleft, ypair, xright, xref, yref, query = checks.inputs(
        item, "xleft", "ypair", "xright", "xref", "yaxis", "xquery",
        task="What is",
        bindings=[checks.bound(
            "stem",
            r"A quadratic function satisfies \(f(<<xleft>>)=<<ypair>>\), "
            r"\(f(<<xright>>)=<<ypair>>\), "
            r"and \(f(<<xref>>)=<<yaxis>>\). What is \(f(<<xquery>>)\)?",
        )],
    )
    axis = Fraction(xleft+xright, 2)
    checks.need(axis == 2, "equal outputs do not imply the intended middle axis")
    left_distance = xleft-axis
    reference_distance = xref-axis
    scale = Fraction(ypair-yref, left_distance**2-reference_distance**2)
    vertex_value = yref-scale*reference_distance**2
    distance = query-axis
    answer = vertex_value+scale*distance**2
    quadratic_a = scale
    quadratic_b = -2 * scale * axis
    quadratic_c = scale * axis**2 + vertex_value
    expanded_answer = quadratic_a * query**2 + quadratic_b * query + quadratic_c
    checks.need(
        (axis, reference_distance, scale, vertex_value, answer, expanded_answer)
        == (2, 3, 2, -9, -1, -1),
        "quadratic methods disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, value in opts.items() if value == answer])
    mistaken_axis = xleft + xright
    mistaken_axis_value = (
        ypair
        if abs(query - mistaken_axis) == abs(xright - mistaken_axis)
        else None
    )
    wrong = {
        "mistakes-off-axis-point-for-vertex": (
            yref + Fraction(ypair-yref, (xright-xref)**2)*(query-xref)**2
        ),
        "adds-equal-output-inputs-for-axis": mistaken_axis_value,
        "reports-vertex-value": vertex_value,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "Equal endpoint outputs place the axis at 2; the off-axis value and endpoint give "
        "scale 2 and vertex value −9, so f(0)=−1",
        [
            "infer symmetry axis then jointly solve for scale and vertex value",
            "expand quadratic in standard form then evaluate",
        ],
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
