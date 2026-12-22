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
        task="What water level, in liters",
        bindings=[
            checks.bound(
                "stem",
                "A reserve tank’s water level follows the linear function shown in the graph. "
                "What water level, in liters, does the graph predict after <<time>> hours?",
            ),
            checks.bound("figure", "<<slope>>*x+<<intercept>>", "curves.f.expr"),
            checks.bound("figure", "Level L(t)", "curves.f.label"),
        ],
    )
    spec = load_yaml(BASE / item["figure"]["spec"])
    svg = (BASE / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "graph SVG differs from source")
    checks.need(
        spec["curves"][0]["expr"] == f"{slope}*x+{intercept}"
        and spec["curves"][0]["domain"] == [0, 9],
        "graph data differ",
    )
    y2, y6 = slope * 2 + intercept, slope * 6 + intercept
    rate = Fraction(y6 - y2, 6 - 2)
    start = y2 - rate * 2
    answer = slope * time + intercept
    checks.need(
        (y2, y6, rate, start, answer) == (42, 26, -4, 50, 18) and answer == start + rate * time,
        "graph methods disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "uses-drain-rate-three": start - 3 * time,
        "uses-drain-rate-two": start - 2 * time,
        "uses-drain-rate-one": start - time,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "L(2)=42 and L(6)=26; L(8)=18",
        ["read two graph values for slope", "extend slope from intercept"],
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
    ext, known = checks.inputs(
        item,
        "ext_angle",
        "known_angle",
        task="What is the measure of angle BCA, in degrees?",
        bindings=[
            checks.bound(
                "stem",
                "The figure shows triangle ABC with side AC extended through A to D. The measure "
                "of angle DAB is <<ext_angle>>°, and the measure of angle ABC is <<known_angle>>°. "
                "What is the measure of angle BCA, in degrees?",
            ),
            checks.bound("figure", "Triangle exterior angle", "title"),
            checks.bound("figure", "100°", "angles.dab.label"),
            checks.bound("figure", "35°", "angles.abc.label"),
        ],
    )
    spec = load_yaml(BASE / item["figure"]["spec"])
    svg = (BASE / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "geometry SVG differs from source")
    answer = ext - known
    adjacent = 180 - ext
    other_way = 180 - adjacent - known
    checks.need((answer, adjacent, other_way) == (65, 80, 65), "angle methods disagree")
    key = checks.entry_checks(item, [answer])
    wrong = {
        "subtracts-from-supplement": Fraction(45),
        "reports-adjacent-angle": adjacent,
        "adds-remote-angle": ext + known,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "100−35=65; triangle sum confirms",
        ["exterior angle theorem", "linear pair and triangle sum"],
        key,
    )


def q15(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q15") if item is None else item
    a, b, c, delta_x = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "delta_x",
        task="by how much does y change?",
        bindings=[
            checks.bound(
                "stem",
                r"A pair of values (x,y) satisfies the equation \(<<a>>x+<<b>>y=<<c>>\). "
                r"If x increases by <<delta_x>> while the pair continues to satisfy the equation, "
                "by how much does y change?",
            )
        ],
    )
    answer = Fraction(-a * delta_x, b)
    slope = Fraction(-a, b)
    checks.need(
        (answer, slope * delta_x, a * delta_x + b * answer) == (-6, -6, 0),
        "linear change methods disagree",
    )
    key = checks.entry_checks(item, [answer])
    wrong = {
        "reverses-change-direction": -answer,
        "approximates-equal-coefficients": -delta_x,
        "omits-y-coefficient-division": -a * delta_x,
    }
    for dis in item["distractors"]:
        checks.need(Fraction(dis["value"]) == wrong[dis["error"]], f"unreproduced {dis['error']}")
    return checks.record(
        "exact",
        "6×5+5Δy=0, so Δy=−6",
        ["balance equation changes", "use slope from solved-for-y form"],
        key,
    )


def q16(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q16") if item is None else item
    h, k, point_x, point_y, query, power = checks.inputs(
        item,
        "h",
        "k",
        "xpoint",
        "ypoint",
        "xquery",
        "power",
        task="What is",
        bindings=[
            checks.bound(
                "stem",
                r"A quadratic function has vertex \((<<h>>,<<k>>)\) and can be written as "
                r"\(f(x)=a(x-<<h>>)^<<power>>+<<k>>\). "
                r"A transformation of its graph sends the point "
                r"\((<<xpoint>>,<<ypoint>>)\) on the graph to \((<<xquery>>,<<ypoint>>)\). "
                r"What is \(f(<<xquery>>)\)?",
            )
        ],
    )
    reflected = query - h == h - point_x
    checks.need(power == 2 and point_x != h and reflected, "quadratic/reflection differs")
    a = Fraction(point_y - k, (point_x - h) ** 2)
    distance = query - h
    answer = a * distance**2 + k
    checks.need(
        (a, answer) == (3, 28) and answer == point_y and answer == k + (point_y - k),
        "quadratic methods disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "uses-scale-two": 2 * distance**2 + k,
        "adds-vertex-to-point-heights": Fraction(point_y + k, (point_x - h) ** 2) * distance**2 + k,
        "uses-point-height-as-offset": a * distance**2 + point_y,
    }
    for dis in item["distractors"]:
        checks.need(opts[dis["option"]] == wrong[dis["error"]], f"unreproduced {dis['error']}")
    return checks.record(
        "exact",
        "vertex (2,1), point gives a=3; f(5)=28",
        ["derive scale from vertex and point", "reflect across vertex axis then evaluate"],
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
