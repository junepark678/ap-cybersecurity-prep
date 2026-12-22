"""Independent mathematical checks for SAT-5 module 1 questions 6–10."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from math import isqrt
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_figures

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "items/sat/sat-5"


def q06(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q06") if item is None else item
    (level, power) = checks.inputs(
        item,
        "level",
        "power",
        task="At what positive input does the output equal 25?",
        bindings=[
            checks.bound(
                "stem",
                r"A sensor reports \(y=x^<<power>>\) for an input \(x\). "
                "At what positive input does the output equal <<level>>?",
            ),
        ],
    )
    checks.need((level, power) == (25, 2), "quadratic parameters changed")
    checks.need(
        item["slot"]["calculator_use"] == "graph"
        and item["calculator_path"]
        == [
            {
                "op": "plot",
                "expr": "x^2",
                "reads": "The positive intersection with y = 25 is (5, 25).",
            },
            {
                "op": "plot",
                "expr": "25",
                "reads": "The horizontal line y = 25 meets y = x^2 at x = -5 and x = 5; "
                "choose x = 5.",
            },
        ],
        "calculator graph path differs",
    )
    checks.need(level.denominator == 1 and power.denominator == 1, "root inputs are not integers")
    positive = Fraction(isqrt(level.numerator))
    checks.need(positive == 5 and positive**power == level, "positive root differs")
    key = checks.entry_checks(item, [positive])
    wrong = {
        "reports-square-before-root": Fraction(25),
        "chooses-negative-root": Fraction(-5),
        "reports-zero-input": Fraction(0),
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"positive solution x={positive}",
        ["take positive square root", "check square of root"],
        key,
    )


def q07(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q07") if item is None else item
    xval, slope, intercept = checks.inputs(
        item,
        "xval",
        "slope",
        "intercept",
        task=r"For the line shown, what is the value of \(y\) when \(x=4\)?",
        bindings=[
            checks.bound(
                "stem", r"For the line shown, what is the value of \(y\) when \(x=<<xval>>\)?"
            ),
            checks.bound("figure", "<<slope>>*x+<<intercept>>", "curves.line.expr"),
        ],
    )
    spec = checks.load_yaml(BASE / item["figure"]["spec"])
    svg = (BASE / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG differs from figure spec")
    checks.need(spec["curves"][0]["expr"] == f"{slope}*x+{intercept}", "graph expression differs")
    checks.need(
        item["figure"]["long_description"] == sat_figures.describe_long(spec),
        "graph description differs",
    )
    checks.need(
        spec["curves"][0]["domain"] == [0, 6]
        and [slope * x + intercept for x in spec["curves"][0]["domain"]] == [1, 13],
        "plotted source domain or endpoint values differ",
    )
    value = slope * xval + intercept
    checks.need(
        len(spec.get("points", [])) == 1
        and spec["points"][0]["curve"] == "line"
        and spec["points"][0]["x"] == xval
        and spec["points"][0]["y"] == value
        and spec["points"][0]["mark"] == "filled"
        and spec["points"][0]["label"]["text"] == f"({xval}, {value})",
        "requested point is not visibly marked and labeled",
    )
    checks.need(value == 9, "line output differs")
    key = checks.entry_checks(item, [value])
    wrong = {
        "subtracts-intercept": slope * xval - intercept,
        "omits-intercept": slope * xval,
        "uses-next-gridline": slope * (xval + 1) + intercept,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
        if d["error"] == "omits-intercept":
            checks.need(
                "omits the y-intercept" in d["note"], "missing-intercept explanation is unclear"
            )
    return checks.record(
        "exact", f"y({xval})={value}", ["evaluate line equation", "read marked coordinate"], key
    )


def q08(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q08") if item is None else item
    constant, slope, intercept = checks.inputs(
        item,
        "quadratic_constant",
        "line_slope",
        "line_intercept",
        task="the y-coordinate of the left intersection",
        bindings=[
            checks.bound(
                "stem",
                "A graphing calculator displays the graphs of "
                "\\(y=x*x-<<quadratic_constant>>\\) and "
                "\\(y=<<line_slope>>x+<<line_intercept>>\\). "
                "What is the y-coordinate of the left intersection?",
            ),
            checks.bound("path", "x*x-<<quadratic_constant>>"),
            checks.bound("path", "<<line_slope>>*x+<<line_intercept>>"),
        ],
    )
    checks.need(item["slot"]["calculator_use"] == "graph", "calculator policy changed")
    checks.need(
        item["calculator_path"]
        == [
            {
                "op": "plot",
                "expr": "x*x-5",
                "reads": "quadratic graph; intersections are (-2, -1) and (5, 20)",
            },
            {
                "op": "plot",
                "expr": "3*x+5",
                "reads": "line graph; select the left intersection (-2, -1)",
            },
        ],
        "calculator paths differ",
    )
    checks.need((constant, slope, intercept) == (5, 3, 5), "system parameters changed")
    # Equating the curves gives x*x - 3x - 10 = (x + 2)(x - 5).
    left_x, right_x = Fraction(-2), Fraction(5)
    left_curve = left_x**2 - constant
    left_line = slope * left_x + intercept
    right_curve = right_x**2 - constant
    right_line = slope * right_x + intercept
    checks.need(
        left_curve == left_line == -1 and right_curve == right_line == 20, "intersections differ"
    )
    # The smaller of the two roots is the left crossing.
    checks.need((left_x + right_x) / 2 == Fraction(3, 2), "root ordering differs")
    options = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in options.items() if v == left_curve])
    wrong = {
        "reports-line-intercept": Fraction(intercept),
        "adds-quadratic-constant": left_x**2 + constant,
        "uses-right-intersection": right_line,
    }
    for d in item["distractors"]:
        checks.need(options[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"intersections (-2, -1) and (5, 20); left y={left_curve}",
        ["factor equality of curves", "evaluate both plotted functions at each crossing"],
        [left_curve],
    )


def q09(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q09") if item is None else item
    final, discount, tax = checks.inputs(
        item,
        "final",
        "discount",
        "tax",
        task="What was its price before the discount, in dollars?",
        bindings=[
            checks.bound(
                "stem",
                "After a <<discount>>% discount and then <<tax>>% sales tax on the discounted "
                "price, a jacket costs <<final>> dollars. What was its price before the discount, "
                "in dollars?",
            ),
            checks.bound("path", "<<final>>/(1+<<tax>>/100)/(1-<<discount>>/100)"),
        ],
    )
    checks.need(item["slot"]["calculator_use"] == "arithmetic", "calculator policy changed")
    checks.need(
        item["calculator_path"]
        == [
            {
                "op": "evaluate",
                "expr": "126/(1+5/100)/(1-20/100)",
                "reads": "the original price before the discount",
            }
        ],
        "calculator path differs",
    )
    discounted = final / (100 + tax) * 100
    result = discounted / (100 - discount) * 100
    direct = final * 10000 / ((100 + tax) * (100 - discount))
    checks.need(
        discounted == 120 and result == direct == 150, "sequential price differs"
    )
    key = checks.entry_checks(item, [result])
    wrong = {
        "omits-tax-in-reversal": final * 100 / (100 - discount),
        "adds-percentage-changes": final * 100 / (100 - discount + tax),
        "reverses-tax-as-decrease": final * 10000 / ((100 - tax) * (100 - discount)),
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"pre-tax discounted={discounted}; original={result}",
        ["undo tax then discount", "reverse sequential multipliers"],
        key,
    )


def q10(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q10") if item is None else item
    soil, compost, total, count = checks.inputs(
        item,
        "soil",
        "compost",
        "total",
        "count",
        task="what value of y makes the equation true?",
        bindings=[
            checks.bound(
                "stem",
                "A community garden records the combined mass, in kilograms, of x soil "
                "bags and y compost bags with the equation <<soil>>x + <<compost>>y = "
                "<<total>>. If x = <<count>> soil bags are used, what value of y "
                "makes the equation true?",
            )
        ],
    )
    checks.need(item["slot"]["calculator_use"] == "none", "calculator policy changed")
    checks.need("calculator_path" not in item, "unexpected calculator path")
    remainder = total - soil * count
    result = remainder / compost
    checks.need(
        remainder == 34 and result == 17 and soil * count + compost * result == total,
        "substitution solution differs",
    )
    options = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in options.items() if v == result])
    wrong = {
        "reports-x-coefficient": Fraction(soil),
        "reports-given-variable": Fraction(count),
        "subtracts-given-value-again": (remainder - count) / compost,
    }
    for d in item["distractors"]:
        checks.need(options[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"y=({total}-{soil}({count}))/{compost}={result}",
        ["substitute and isolate y", "substitute result back"],
        [result],
    )


def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-5-m1-q{n:02d}": fn() for n, fn in ((6, q06), (7, q07), (8, q08), (9, q09), (10, q10))
    }


def test_real_items() -> None:
    assert len(records()) == 5


@pytest.mark.parametrize(
    "fn,item_id",
    [(q06, f"sat-5-m1-q{n:02d}") for n, fn in ((6, q06), (7, q07), (8, q08), (9, q09), (10, q10))],
)
def test_changed_key_rejected(fn: Any, item_id: str) -> None:
    item = deepcopy(checks.load(item_id))
    item["key"] = ["0"] if isinstance(item["key"], list) else ("A" if item["key"] != "A" else "B")
    with pytest.raises(checks.CheckFailure):
        fn(item)


@pytest.mark.parametrize(
    "fn,item_id,param",
    [
        (q06, "sat-5-m1-q06", "level"),
        (q07, "sat-5-m1-q07", "slope"),
        (q08, "sat-5-m1-q08", "line_slope"),
        (q09, "sat-5-m1-q09", "final"),
        (q10, "sat-5-m1-q10", "total"),
    ],
)
def test_changed_param_rejected(fn: Any, item_id: str, param: str) -> None:
    item = deepcopy(checks.load(item_id))
    item["params"][param] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
