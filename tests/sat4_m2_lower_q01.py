"""Independent checks for SAT-4 module 2 lower questions 1–5."""

from __future__ import annotations

from fractions import Fraction
from math import gcd
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_figures

ROOT = Path(__file__).resolve().parents[1]


def q01(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q01") if item is None else item
    quadratic, linear, power = checks.inputs(
        item,
        "quadratic_coefficient",
        "linear_coefficient",
        "power",
        task="Which expression is equivalent to",
        bindings=[
            checks.bound(
                "stem",
                r"Which expression is equivalent to "
                r"\(<<quadratic_coefficient>>x^<<power>>+<<linear_coefficient>>x\)?",
            )
        ],
    )
    common = gcd(int(quadratic), int(linear))
    quadratic_inner, linear_inner = quadratic // common, linear // common
    checks.need(power == 2, "the factored expression must start with a quadratic term")
    options = {
        k: v.replace("\\(", "").replace("\\)", "").replace(" ", "")
        for k, v in item["options"].items()
    }
    expanded = {
        "A": (common * quadratic_inner, common * linear),
        "B": (common * quadratic_inner, common * linear_inner),
        "C": (common * linear_inner, common * quadratic_inner),
        "D": (common * (quadratic_inner + linear_inner), 0),
    }
    checks.keyed(
        item,
        [
            letter
            for letter, (x2_coef, x_coef) in expanded.items()
            if (x2_coef, x_coef) == (quadratic, linear)
        ],
    )
    checks.need(
        expanded["B"] == (quadratic, linear),
        "factored key does not expand to the prompt coefficients",
    )
    checks.need(
        (quadratic, linear) == (14, 21), "item coefficients changed from the intended expression"
    )
    expected_options = {
        "A": "7x(2x+21)",
        "B": "7x(2x+3)",
        "C": "7x(2+3x)",
        "D": "7x(2x+3x)",
    }
    checks.need(options == expected_options, "factored choices changed")
    wrong = {
        "leaves-linear-coefficient-unfactored": (14, 147),
        "swaps-inner-coefficients": (21, 14),
        "retains-x-in-constant-term": (35, 0),
    }
    checks.need(
        expanded["A"] == wrong["leaves-linear-coefficient-unfactored"],
        "choice A expansion does not reproduce its stated error",
    )
    checks.need(
        expanded["C"] == (21, 14),
        "choice C expansion does not swap the quadratic and linear coefficients",
    )
    checks.need(
        expanded["D"] == wrong["retains-x-in-constant-term"],
        "choice D expansion does not reproduce its stated error",
    )
    for d in item["distractors"]:
        checks.need(
            d["option"] != item["key"] and expanded[d["option"]] == wrong[d["error"]],
            f"unreproduced {d['error']}",
        )
    return checks.record(
        "exact",
        f"{quadratic}x^{power}+{linear}x={common}x({quadratic_inner}x+{linear_inner}); "
        f"expansion gives coefficients {quadratic} and {linear}",
        ["factor the greatest common monomial", "expand each option and compare coefficients"],
    )


def q02(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q02") if item is None else item
    ax, ay, total, bx, by, difference = checks.inputs(
        item,
        "a_x",
        "a_y",
        "sum",
        "b_x",
        "b_y",
        "difference",
        task="What is the value of x in the solution to the system?",
        bindings=[
            checks.bound(
                "stem",
                r"Two linear equations are \(<<a_x>>x+<<a_y>>y=<<sum>>\), and "
                r"\(<<b_x>>x−<<b_y>>y=<<difference>>\). What is the value of x "
                r"in the solution to the system?",
            )
        ],
    )
    x = Fraction(by * total + ay * difference, ay * bx + ax * by)
    y = Fraction(total - ax * x, ay)
    checks.need(
        ax * x + ay * y == total and bx * x - by * y == difference, "solution fails original system"
    )
    checks.need(
        (total - ay * y) / ax == x and (bx * x - difference) / by == y, "isolation check disagrees"
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == x])
    wrong = {
        "sign-error-after-elimination": -x,
        "wrong-coefficient-after-elimination": Fraction(9, 2),
        "reports-other-variable": y,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"elimination gives x={x}, y={y}",
        ["eliminate y", "solve each equation for y and equate"],
    )


def q03(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q03") if item is None else item
    (diameter,) = checks.inputs(
        item, "diameter", task="What is the length, in meters, of the bed’s circular boundary?",
        bindings=[
            checks.bound(
                "stem",
                "A circular flower bed has center O. In the figure, PQ is a diameter "
                "of the bed with length <<diameter>> meters.",
            ),
            checks.bound("figure", "Circular bed, diameter 22 m", "title"),
        ],
    )
    base = ROOT / "items/sat/sat-4"
    spec = checks.load_yaml(base / item["figure"]["spec"])
    svg = (base / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG disagrees with circle spec")
    checks.need(
        spec["circles"][0]["radius"] * 2 == diameter,
        "diagram diameter differs from prompt",
    )
    circumference = Fraction(22, 7) * diameter
    radius_method = 2 * Fraction(22, 7) * Fraction(diameter, 2)
    checks.need(circumference == radius_method, "diameter and radius methods disagree")
    opts = {
        k: v.replace("\\", "").replace("(", "").replace(")", "").replace("pi", "π")
        for k, v in item["options"].items()
    }
    checks.keyed(item, [k for k, v in opts.items() if v == f"{diameter}π"])
    wrong = {
        "multiplies-pi-by-radius": f"{diameter // 2}π",
        "doubles-given-diameter": f"{2 * diameter}π",
        "uses-area-formula": f"{(diameter // 2) ** 2}π",
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", f"d={diameter}; C=πd={diameter}π",
        ["π times diameter", "2π times radius"],
    )


def q04(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q04") if item is None else item
    (length,) = checks.inputs(
        item,
        "length",
        task="How many meters of wire is that?",
        bindings=[
            checks.bound(
                "stem",
                "A workshop uses <<length>> millimeters of wire. How many meters of wire is that?",
            ),
            checks.bound("path", "<<length>>/1000"),
        ],
    )
    answer = Fraction(length, 1000)
    checks.need(
        answer * 1000 == length and Fraction(length // 10, 100) == answer,
        "metric conversion methods disagree",
    )
    opts = {
        k: Fraction(v.replace(" meters", "").replace(",", "")) for k, v in item["options"].items()
    }
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "one-place-decimal": Fraction(length, 100),
        "two-place-decimal": Fraction(length, 10),
        "no-conversion": Fraction(length),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need(item["calculator_path"][0]["expr"] == f"{length}/1000", "calculator path disagrees")
    return checks.record(
        "exact",
        f"{length} mm / 1000 = {answer} m",
        ["divide millimeters by 1000", "multiply result by 1000"],
    )


def q05(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q05") if item is None else item
    h, k, xq, power = checks.inputs(
        item,
        "h",
        "k",
        "xq",
        "power",
        task="What is the output when x equals −2.5?",
        bindings=[
            checks.bound(
                "stem",
                "The marked point lies on the decreasing part of the downward-opening parabola. "
                "What is the output "
                "when x equals <<xq>>?",
            ),
            checks.bound("figure", "-(x+<<h>>)^<<power>>+<<k>>", "curves.f.expr"),
            checks.bound("figure", "y = f(x)", "curves.f.label"),
        ],
    )
    base = ROOT / "items/sat/sat-4"
    spec = checks.load_yaml(base / item["figure"]["spec"])
    svg = (base / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG disagrees with graph spec")
    curve = spec["curves"][0]
    checks.need(
        curve["expr"] == "-(x+3.5)^2+10"
        and Fraction(spec["points"][0]["x"]) == xq
        and spec["points"][0]["y"] == -(xq + h) ** power + k,
        "graph source point differs from function/prompt",
    )
    value = -(xq + h) ** 2 + k
    checks.need(
        value == -Fraction((xq + h) ** power) + k and value == spec["points"][0]["y"],
        "function and plotted point disagree",
    )
    checks.need(
        (spec["points"][0]["label"]["dx"], spec["points"][0]["label"]["dy"]) == (-35, -42),
        "marked point label placement changed",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, v in opts.items() if v == value])
    wrong = {
        "reports-input": Fraction(xq),
        "reads-vertex-height": Fraction(k),
        "misreads-grid-step": Fraction(value - 1),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"f({xq})=−({xq}+{h})²+{k}={value}",
        ["evaluate formula", "read marked graph coordinate"],
    )


def records() -> dict[str, dict[str, Any]]:
    return {f"sat-4-m2-lower-q0{i}": fn() for i, fn in enumerate((q01, q02, q03, q04, q05), 1)}


def test_real_items() -> None:
    assert len(records()) == 5


@pytest.mark.parametrize(
    "fn,item_id",
    [(fn, f"sat-4-m2-lower-q0{i}") for i, fn in enumerate((q01, q02, q03, q04, q05), 1)],
)
def test_changed_key_is_rejected(fn: Any, item_id: str) -> None:
    item = checks.load(item_id)
    item["key"] = "A" if item["key"] != "A" else "B"
    with pytest.raises(checks.CheckFailure):
        fn(item)


@pytest.mark.parametrize(
    "fn,item_id,param",
    [
        (q01, "sat-4-m2-lower-q01", "power"),
        (q02, "sat-4-m2-lower-q02", "a_x"),
        (q03, "sat-4-m2-lower-q03", "diameter"),
        (q04, "sat-4-m2-lower-q04", "length"),
        (q05, "sat-4-m2-lower-q05", "power"),
    ],
)
def test_changed_param_is_rejected(fn: Any, item_id: str, param: str) -> None:
    item = checks.load(item_id)
    item["params"][param] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
