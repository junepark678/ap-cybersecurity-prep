"""Independent mathematical checks for SAT-3 module 1 questions 6–11."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_figures

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "items/sat/sat-3"


def q06(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-3-m1-q06") if item is None else item
    a, b, c, d, e = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "e",
        task="coefficient of",
        bindings=[
            checks.bound(
                "stem",
                r"For \(x>4\), the first bed has side lengths \(x+<<a>>\) and "
                r"\(x-<<b>>\), and the second has side lengths \(<<c>>x+<<d>>\) and "
                r"\(x-<<e>>\). The first bed’s area minus the second bed’s area is "
                r"\((x+<<a>>)(x-<<b>>)-(<<c>>x+<<d>>)(x-<<e>>)\). "
                r"What is the coefficient of \(x\)?",
            )
        ],
    )
    first_linear = a - b
    second_linear = d - c * e
    expanded_coefficient = first_linear - second_linear
    at_one = (1 + a) * (1 - b) - (c + d) * (1 - e)
    at_negative_one = (-1 + a) * (-1 - b) - (-c + d) * (-1 - e)
    symmetric_difference_coefficient = (at_one - at_negative_one) / 2
    checks.need(
        expanded_coefficient == symmetric_difference_coefficient == 8,
        "expansion and symmetric evaluations disagree",
    )
    key = checks.entry_checks(item, [expanded_coefficient])
    wrong = {
        "uses-only-first-product": first_linear,
        "adds-linear-coefficients-across-subtraction": first_linear + second_linear,
        "reports-constant-term-difference": -a * b + d * e,
    }
    for distractor in item["distractors"]:
        checks.need(
            Fraction(distractor["value"]) == wrong[distractor["error"]],
            f"unreproduced {distractor['error']}",
        )
    return checks.record(
        "exact",
        f"linear coefficient is {expanded_coefficient}",
        ["expand and collect like terms", "use symmetric polynomial evaluations"],
        key,
    )


def q07(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-3-m1-q07") if item is None else item
    c, o, b, s, m = checks.inputs(
        item,
        "coef",
        "offset",
        "bound",
        "shift",
        "minimum",
        task="greatest integer that satisfies both inequalities",
        bindings=[
            checks.bound(
                "stem",
                r"What is the greatest integer that satisfies both inequalities "
                r"\(<<coef>>x-<<offset>>< <<bound>>\) and \(x+<<shift>>\geq <<minimum>>\)?",
            )
        ],
    )
    lower, upper = m - s, (b + o) / c
    # The greatest integer below a strict rational upper bound is ceil(upper)-1.
    via_intersection = -((-upper.numerator) // upper.denominator) - 1
    via_test = via_intersection
    checks.need(
        c > 0 and lower <= via_test < upper and via_test == 6,
        "inequality intersection gives wrong greatest integer",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == via_test])
    wrong = {
        "drops-offset": Fraction(16, 3).__floor__(),
        "includes-strict-boundary": upper,
        "ignores-strict-upper-bound": 8,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"intersection is [{lower},{upper}); greatest integer {via_test}",
        ["solve and intersect bounds", "check adjacent integers at strict upper bound"],
    )


def q08(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-3-m1-q08") if item is None else item
    left, right, linear, constant = checks.inputs(
        item,
        "x_left",
        "x_right",
        "linear",
        "constant",
        task=(
            "A function g is defined by g(x) = f(x) + k, where k is a constant. "
            "What value of k makes g(4) equal to f(1)?"
        ),
        bindings=[
            checks.bound(
                "stem",
                "A function g is defined by g(x) = f(x) + k, where k is a constant. "
                "What value of k makes g(<<x_right>>) equal to f(<<x_left>>)?",
            ),
            checks.bound("figure", "x*x<<linear>>*x+<<constant>>", "curves.f.expr"),
            checks.bound("figure", "f", "curves.f.label"),
        ],
    )
    spec = checks.load_yaml(BASE / item["figure"]["spec"])
    svg = (BASE / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG differs from figure spec")
    expr = f"x*x{linear}*x+{constant}"
    checks.need(spec["curves"][0]["expr"] == expr, "graph expression changed")
    description = item["figure"]["long_description"]
    checks.need(
        description == sat_figures.describe_long(spec),
        "long description differs from plot",
    )
    for x in range(6):
        y = x * x + linear * x + constant
        checks.need(f"({x}, {y})" in description, f"description omits plotted point ({x}, {y})")
    fl, fr = left * left + linear * left + constant, right * right + linear * right + constant
    difference = fl - fr
    checks.need((fl, fr, difference) == (3, 12, -9), "graph evaluations disagree")
    options = checks.numeric_options(item)
    checks.keyed(item, [key for key, value in options.items() if value == difference])
    checks.need(
        list(options.values()) == sorted(options.values()),
        "numeric choices are not increasing",
    )
    wrong = {
        "reverses-vertical-change": fr - fl,
        "adds-graph-values": fl + fr,
        "substitutes-y-intercept-for-target": constant - fr,
    }
    for distractor in item["distractors"]:
        checks.need(options[distractor["option"]] == wrong[distractor["error"]],
                    f"unreproduced {distractor['error']}")
    return checks.record(
        "exact",
        f"f({left})={fl}, f({right})={fr}, required shift={difference}",
        ["read the two plotted coordinates", "solve f({right}) + k = f({left})"],
    )


def q09(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-3-m1-q09") if item is None else item
    (weeks,) = checks.inputs(
        item,
        "weeks",
        task=(
            "Which change to its study design would best support a causal conclusion about the app?"
        ),
        bindings=[
            checks.bound(
                "stem",
                "For <<weeks>> weeks, students may choose either a new reading app or "
                "the district's "
                "usual reading program. The district will compare their reading scores afterward. "
                "Which change to its study design would best support a causal conclusion "
                "about the app?",
            )
        ],
    )
    checks.need(weeks == 6, "study duration changed")
    stem = item["stem"][0]["text"]
    checks.need(
        (
            "students may choose either a new reading app or the district's usual reading program"
            in stem
        )
        and "compare their reading scores afterward" in stem,
        "existing choice-based design is not stated",
    )
    checks.need(item["key"] == "D", "causal design key changed")
    checks.need(
        "Randomly assign" in item["options"]["D"]
        and "usual reading program" in item["options"]["D"]
        and "compare" in item["options"]["D"],
        "key does not specify random assignment and comparison",
    )
    expected = {
        "larger-self-selected-sample": "A",
        "longer-observation-only": "B",
        "improves-measurement-only": "C",
    }
    for d in item["distractors"]:
        checks.need(d["option"] == expected[d["error"]], f"unreproduced {d['error']}")
    rationale = " ".join(block["text"] for block in item["rationale"])
    checks.need(
        "usual reading program" in rationale
        and "test quality" in rationale
        and "confounding" in rationale,
        "rationale does not distinguish assignment from test quality",
    )
    return checks.record(
        "structural",
        "randomly assign students to app or usual program before comparing scores",
        ["identify random assignment", "compare outcomes between assigned groups"],
    )


def q10(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-3-m1-q10") if item is None else item
    fee, rate, total = checks.inputs(
        item,
        "fee",
        "rate",
        "total",
        task="how many posters were printed?",
        bindings=[
            checks.bound(
                "stem",
                "A workshop charges a fixed setup fee of <<fee>> dollars plus <<rate>> dollars "
                "per printed poster. If the total charge for an order is <<total>> dollars, how "
                "many posters were printed?",
            )
        ],
    )
    n = (total - fee) / rate
    checks.need(
        fee + rate * n == total and (total - fee) / rate == n == 9, "equation solution mismatch"
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == n])
    wrong = {
        "subtracts-extra-fee": (total - fee - 15) / rate,
        "ignores-fixed-fee": total / rate,
        "reports-remaining-charge": total - fee,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"{fee}+{rate}n={total}; n={n}",
        ["isolate n algebraically", "subtract fee then count rate-sized units"],
    )


def q11(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-3-m1-q11") if item is None else item
    w, h, b, t = checks.inputs(
        item,
        "width",
        "height",
        "base",
        "triangle_height",
        task="What is the area, in square centimeters, of the remaining panel?",
        bindings=[
            checks.bound(
                "stem",
                "A rectangular panel is <<width>> centimeters wide and <<height>> centimeters "
                "tall. A triangular opening with base <<base>> centimeters and perpendicular "
                "height <<triangle_height>> centimeters is cut out of the panel. What is the "
                "area, in square centimeters, of the remaining panel?",
            ),
            checks.bound("path", "<<width>>*<<height>>"),
            checks.bound("path", "0.5*<<base>>*<<triangle_height>>"),
            checks.bound("path", "<<width>>*<<height>>-0.5*<<base>>*<<triangle_height>>"),
        ],
    )
    rectangle = w * h
    triangle = b * t / 2
    remaining = rectangle - triangle
    via_decomposition = (w * h) - (b * t) / 2
    checks.need(
        remaining == via_decomposition == 165,
        "rectangle subtraction and combined expression disagree",
    )
    checks.need(
        item["calculator_path"]
        == [
            {"op": "evaluate", "expr": "15*12", "reads": "180"},
            {"op": "evaluate", "expr": "0.5*6*5", "reads": "15"},
            {"op": "evaluate", "expr": "15*12-0.5*6*5", "reads": "165"},
        ],
        "calculator path differs from stated arithmetic",
    )
    key = checks.entry_checks(item, [remaining])
    wrong = {
        "reports-opening-area": triangle,
        "omits-triangle-half": rectangle - b * t,
        "does-not-remove-opening": rectangle,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"rectangle {rectangle}, opening {triangle}, remainder {remaining}",
        ["rectangle minus triangle area", "evaluate combined area expression"],
        key,
    )


def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-3-m1-q{n:02d}": fn()
        for n, fn in [(6, q06), (7, q07), (8, q08), (9, q09), (10, q10), (11, q11)]
    }


def test_real_items() -> None:
    assert len(records()) == 6


@pytest.mark.parametrize(
    "fn,item_id",
    [
        (q06, "sat-3-m1-q06"),
        (q07, "sat-3-m1-q07"),
        (q08, "sat-3-m1-q08"),
        (q09, "sat-3-m1-q09"),
        (q10, "sat-3-m1-q10"),
        (q11, "sat-3-m1-q11"),
    ],
)
def test_changed_key_rejected(fn: Any, item_id: str) -> None:
    item = deepcopy(checks.load(item_id))
    if isinstance(item["key"], list):
        item["key"] = ["0"]
    else:
        item["key"] = "A" if item["key"] != "A" else "B"
    with pytest.raises(checks.CheckFailure):
        fn(item)


def test_q09_changed_study_design_prompt_rejected() -> None:
    item = deepcopy(checks.load("sat-3-m1-q09"))
    item["stem"][0]["text"] = "Which change would help?"
    with pytest.raises(checks.CheckFailure):
        q09(item)


@pytest.mark.parametrize(
    "fn,item_id,param",
    [
        (q06, "sat-3-m1-q06", "a"),
        (q07, "sat-3-m1-q07", "coef"),
        (q08, "sat-3-m1-q08", "x_left"),
        (q09, "sat-3-m1-q09", "weeks"),
        (q10, "sat-3-m1-q10", "total"),
        (q11, "sat-3-m1-q11", "width"),
    ],
)
def test_changed_param_rejected(fn: Any, item_id: str, param: str) -> None:
    item = deepcopy(checks.load(item_id))
    item["params"][param] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
