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
    x, a = checks.inputs(
        item,
        "xval",
        "a",
        task="what is the value",
        bindings=[
            checks.bound(
                "stem", r"For x = <<xval>>, what is the value of \((x+<<a>>)^{2}-(x-<<a>>)^{2}\)?"
            )
        ],
    )
    expanded = (x + a) ** 2 - (x - a) ** 2
    identity = (2 * a) * (2 * x)
    checks.need(expanded == identity == 32, "expansion and difference-of-squares disagree")
    key = checks.entry_checks(item, [identity])
    wrong = {
        "omits-one-cross-term": 2 * a * x,
        "adds-squared-values": (x + a) ** 2 + (x - a) ** 2,
        "squares-constant-difference": (2 * a) ** 2,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"difference is {identity}",
        ["expand both squares", "factor as a difference of squares"],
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
    left, right, axis = checks.inputs(
        item,
        "x_left",
        "x_right",
        "axis",
        task="What is the value of f(2) − f(5)?",
        bindings=[
            checks.bound(
                "stem",
                "The graph shows the function f. What is the value of f(<<x_left>>) − "
                "f(<<x_right>>)?",
            ),
            checks.bound("figure", "(x-<<axis>>)*(x-<<axis>>)+2", "curves.f.expr"),
            checks.bound("figure", "f", "curves.f.label"),
        ],
    )
    spec = checks.load_yaml(BASE / item["figure"]["spec"])
    svg = (BASE / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG differs from figure spec")
    checks.need(spec["curves"][0]["expr"] == f"(x-{axis})*(x-{axis})+2", "graph expression changed")
    fl, fr = (left - axis) ** 2 + 2, (right - axis) ** 2 + 2
    difference = fl - fr
    checks.need((fl, fr, difference) == (3, 6, -3), "graph evaluations or difference disagree")
    opts = item["options"]
    checks.keyed(item, [k for k, v in opts.items() if Fraction(v.replace("−", "-")) == difference])
    wrong = {
        "reverses-output-order": fr - fl,
        "adds-one-to-difference": 7,
        "reports-y-intercept": axis**2 + 2,
    }
    for d in item["distractors"]:
        checks.need(
            Fraction(opts[d["option"]].replace("−", "-")) == wrong[d["error"]],
            f"unreproduced {d['error']}",
        )
    return checks.record(
        "exact",
        f"f({left})={fl}, f({right})={fr}, difference={difference}",
        ["read plotted coordinates", "evaluate quadratic rule and subtract"],
    )


def q09(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-3-m1-q09") if item is None else item
    (weeks,) = checks.inputs(
        item,
        "weeks",
        task="Which conclusion is best supported by this study?",
        bindings=[
            checks.bound(
                "stem",
                "A district invited families to try a new reading app. Families chose whether to "
                "use it. After <<weeks>> weeks, students in families that used the app had higher"
                " average reading scores than students in families that did not. Which conclusion"
                " is best supported by this study?",
            )
        ],
    )
    checks.need(
        weeks == 5 and "Families chose" in item["stem"][0]["text"], "self-selection is missing"
    )
    checks.need(item["key"] == "D", "self-selected observational data supports association only")
    checks.need(
        "association" in item["options"]["D"] and "caused" in item["options"]["D"],
        "key does not state causal limit",
    )
    expected = {
        "association-proves-causation": "A",
        "design-limit-means-no-effect": "B",
        "group-average-universalizes": "C",
    }
    for d in item["distractors"]:
        checks.need(d["option"] == expected[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "structural",
        "self-selection permits association, not causal attribution",
        ["identify observational design", "consider confounding and assignment"],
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


@pytest.mark.parametrize(
    "fn,item_id,param",
    [
        (q06, "sat-3-m1-q06", "xval"),
        (q07, "sat-3-m1-q07", "coef"),
        (q08, "sat-3-m1-q08", "axis"),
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
