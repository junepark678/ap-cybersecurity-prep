"""Independent checks for SAT-4 module 2 lower questions 11–16."""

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
    item = checks.load("sat-4-m2-lower-q11") if item is None else item
    target, rate, start = checks.inputs(
        item,
        "target",
        "rate",
        "start",
        task="at what time will the hopper contain 50 kilograms?",
        bindings=[
            checks.bound(
                "stem",
                "If the linear relationship shown by the graph is extended, at what time will "
                "the hopper contain <<target>> kilograms?",
            ),
            checks.bound("figure", "<<rate>>*x+<<start>>", "curves.line.expr"),
        ],
    )
    spec = load_yaml(BASE / item["figure"]["spec"])
    svg = (BASE / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "graph SVG differs from source")
    points = {(p["x"], p["y"]) for p in spec["points"]}
    checks.need(
        points == {(2, 11), (6, 23)}
        and spec["curves"][0]["expr"] == f"{rate}*x+{start}"
        and spec["window"]["x"] == [0, 8]
        and spec["window"]["y"] == [0, 30]
        and spec["grid"]["step"] == 2
        and spec["scale"] == 14
        and spec["title"] == "Hopper mass",
        "plotted data differ",
    )
    description = item["figure"]["long_description"]
    checks.need(
        description == sat_figures.describe_long(spec)
        and "(0, 5)" in description
        and "(8, 29)" in description
        and "(2, 11)" in description
        and "(6, 23)" in description,
        "text alternative does not match the plotted range and labeled observations",
    )
    slope = Fraction(23 - 11, 6 - 2)
    intercept = Fraction(11) - slope * 2
    answer = Fraction(target - intercept, slope)
    checks.need(
        slope == rate and intercept == start and answer == 15
        and start + rate * answer == target,
        "graph calculations disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "reports-elapsed-time-from-marked-point": Fraction(target - 11, rate),
        "uses-x-coordinate-as-intercept": Fraction(target - 2, rate),
        "omits-intercept": Fraction(target, rate),
    }
    for d in item["distractors"]:
        value = wrong[d["error"]]
        checks.need(
            opts[d["option"]] == (
                Fraction(167, 10)
                if d["error"] == "omits-intercept"
                else value
            ),
            f"unreproduced {d['error']}",
        )
    return checks.record(
        "exact",
        "points give y=3x+5; solving 50=3x+5 yields x=15",
        ["two-point slope and intercept", "solve the linear equation for the input"],
    )

def q12(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q12") if item is None else item
    price, discount, tax = checks.inputs(
        item,
        "price",
        "discount",
        "tax",
        task="What is the final price, in dollars?",
        bindings=[
            checks.bound(
                "stem",
                "A workshop lists a tool set for <<price>> dollars. During a promotion, "
                "the price is "
                "reduced by <<discount>>% and then an <<tax>>% sales tax is applied to the reduced "
                "price. What is the final price, in dollars?",
            ),
            checks.bound("path", "<<price>>*(1-<<discount>>/100)*(1+<<tax>>/100)"),
        ],
    )
    checks.need(
        item["calculator_path"][0]["expr"] == f"{price}*(1-{discount}/100)*(1+{tax}/100)",
        "calculator path differs",
    )
    discounted = price * (1 - discount / 100)
    answer = discounted * (1 + tax / 100)
    checks.need(
        (discounted, answer) == (68, Fraction(1836, 25))
        and answer == price * Fraction(100 - discount, 100) * Fraction(100 + tax, 100),
        "successive percentage calculations differ",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "subtract-both-percentages": price * (1 - (discount + tax) / 100),
        "omits-tax": discounted,
        "uses-six-percent-tax": discounted * Fraction(106, 100),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "80×0.85=68; 68×1.08=73.44",
        ["apply discount then tax", "multiply exact percentage factors"],
    )


def q13(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q13") if item is None else item
    quadratic, linear, remainder, divisor = checks.inputs(
        item,
        "numerator_quadratic",
        "numerator_linear",
        "remainder",
        "divisor_addend",
        task="which expression is equivalent to",
        bindings=[
            checks.bound(
                "stem",
                r"For \(x\ne -<<divisor_addend>>\), which expression is equivalent to "
                r"\((x^3+<<numerator_quadratic>>x^2<<numerator_linear>>x+<<remainder>>)/(x+<<divisor_addend>>)\)?",
            )
        ],
    )
    checks.need((quadratic, linear, remainder, divisor) == (2, -3, 5, 3), "division inputs differ")
    # Synthetic division by x+divisor, derived from the numerator coefficients.
    coefficients = (1, quadratic, linear, remainder)
    quotient = [coefficients[0]]
    for coefficient in coefficients[1:-1]:
        quotient.append(coefficient - divisor * quotient[-1])
    division_remainder = coefficients[-1] - divisor * quotient[-1]
    checks.need(
        tuple(quotient) == (1, -1, 0) and division_remainder == remainder,
        "synthetic division coefficients differ",
    )
    opts = {
        k: v.replace(" ", "").replace("<<remainder>>", str(remainder))
        for k, v in item["options"].items()
    }
    # Parse the printed quotient and constant fraction numerator, then multiply
    # each option by x+divisor as cubic-through-constant coefficient tuples.
    import re

    products = {}
    for letter, option in opts.items():
        contents = option.removeprefix(r"\(").removesuffix(r"\)")
        match = re.fullmatch(r"x\^2([+-])x([+-]\d+)/\(x\+(\d+)\)", contents)
        checks.need(match is not None, f"unrecognized option {letter}")
        sign, fraction_text, denominator_addend = match.groups()
        denominator = f"x+{denominator_addend}"
        checks.need(denominator == f"x+{divisor}", f"option {letter} denominator differs")
        quotient_linear = -1 if sign == "-" else 1
        fraction_numerator = int(fraction_text)
        products[letter] = (
            1,
            divisor + quotient_linear,
            divisor * quotient_linear,
            fraction_numerator,
        )
    checks.need(opts == {
        "A": r"\(x^2-x+2/(x+3)\)",
        "B": r"\(x^2+x+5/(x+3)\)",
        "C": r"\(x^2-x+5/(x+3)\)",
        "D": r"\(x^2-x-5/(x+3)\)",
    }, "option text differs")
    checks.keyed(
        item,
        [k for k, value in products.items() if value == (1, quadratic, linear, remainder)],
    )
    return checks.record(
        "exact",
        "(x^3+2x^2−3x+5)=(x+3)(x^2−x)+5; coefficient tuples: "
        "A (1,2,−3,2), B (1,4,3,5), C (1,2,−3,5), D (1,2,−3,−5)",
        [
            "polynomial division with remainder",
            "multiply each choice by the denominator and compare coefficients",
        ],
    )

def q14(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q14") if item is None else item
    ext, remote = checks.inputs(
        item,
        "ext",
        "remote",
        task="What is the measure, in degrees, of angle \\(QPR\\)?",
        bindings=[
            checks.bound(
                "stem",
                "In the figure, segment \\(QS\\) extends side \\(PQ\\) of triangle \\(PQR\\). "
                "The exterior angle at \\(Q\\) measures <<ext>> degrees, and angle "
                "\\(PRQ\\) measures <<remote>> degrees.",
            ),
            checks.bound("figure", "Triangle with an extended side", "title"),
            checks.bound("figure", "125°", "angles.rqs.label"),
            checks.bound("figure", "40°", "angles.qrp.label"),
        ],
    )
    spec = load_yaml(BASE / item["figure"]["spec"])
    svg = (BASE / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "triangle SVG differs from source")
    checks.need(
        spec["points"]
        == [
            {"id": "P", "x": 0, "y": 0, "label": "P"},
            {"id": "Q", "x": 7, "y": 0, "label": "Q"},
            {"id": "R", "x": 3, "y": 5, "label": "R"},
            {"id": "S", "x": 11, "y": 0, "label": "S"},
        ]
        and spec["segments"][-1] == {"from": "Q", "to": "S"},
        "diagram geometry differs",
    )
    answer = ext - remote
    via_triangle_sum = 180 - (180 - ext) - remote
    checks.need(answer == via_triangle_sum == 85, "exterior angle methods disagree")
    key = checks.entry_checks(item, [answer])
    wrong = {
        "reports-exterior-angle": ext,
        "reports-adjacent-interior-angle": 180 - ext,
        "treats-exterior-as-interior": 180 - ext - remote,
    }
    for dis in item["distractors"]:
        checks.need(Fraction(dis["value"]) == wrong[dis["error"]], f"unreproduced {dis['error']}")
    return checks.record(
        "exact",
        "125−40=85, confirmed by triangle angle sum",
        ["exterior angle theorem", "linear pair and triangle sum"],
        key,
    )


def q15(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q15") if item is None else item
    a, b, total, p_y, dx = checks.inputs(
        item, "a", "b", "total", "p_y", "dx",
        task="What is the y-coordinate of \\(Q\\)?",
        bindings=[checks.bound(
            "stem",
            r"Points \(P\) and \(Q\) lie on the line \(<<a>>x+<<b>>y=<<total>>\). "
            r"The y-coordinate of \(P\) is <<p_y>>, and the x-coordinate of \(Q\) is "
            r"<<dx>> greater than the x-coordinate of \(P\). What is the y-coordinate of \(Q\)?",
        )],
    )
    p_x = Fraction(total - b * p_y, a)
    q_x = p_x + dx
    y = Fraction(total - a * q_x, b)
    alternate = p_y - Fraction(a * dx, b)
    checks.need(p_x == -3 and q_x == 4 and y == alternate == 7 and a*q_x+b*y == total,
                "coordinate solution differs")
    key = checks.entry_checks(item, [y])
    wrong = {
        "reports-q-x-instead-of-y": q_x,
        "adds-y-change": p_y + Fraction(a * dx, b),
        "reports-p-y": p_y,
    }
    for dis in item["distractors"]:
        checks.need(Fraction(dis["value"]) == wrong[dis["error"]], f"unreproduced {dis['error']}")
    return checks.record(
        "exact",
        "P=(-3,11), Q has x=4, then the line gives y=7",
        ["solve for P x then apply horizontal difference", "use line slope to update y"],
        key,
    )


def q16(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q16") if item is None else item
    a, h, k, x1, x2 = checks.inputs(
        item,
        "a",
        "h",
        "k",
        "x1",
        "x2",
        task=r"What is the value of \(f(5)-f(0)\)?",
        bindings=[
            checks.bound(
                "stem",
                r"A nonlinear function is defined by \(f(x)=<<a>>(x-<<h>>)^{2}+<<k>>\). "
                r"What is the value of \(f(<<x1>>)-f(<<x2>>)\)?",
            )
        ],
    )
    f1 = a * (x1 - h) ** 2 + k
    f2 = a * (x2 - h) ** 2 + k
    answer = f1 - f2
    expanded1 = a * x1**2 - 2 * a * h * x1 + a * h**2 + k
    expanded2 = a * x2**2 - 2 * a * h * x2 + a * h**2 + k
    checks.need(
        (f1, f2, answer) == (31, 16, 15) and expanded1 - expanded2 == answer,
        "quadratic output difference differs",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, val in opts.items() if val == answer])
    wrong = {
        "uses-distance-linearly": a * abs(x1 - h) - a * abs(x2 - h),
        "omits-square-at-zero": f1 - (a * abs(x2 - h) + k),
        "subtracts-vertex-output": f1 - k,
    }
    for dis in item["distractors"]:
        checks.need(opts[dis["option"]] == wrong[dis["error"]], f"unreproduced {dis['error']}")
    return checks.record(
        "exact",
        "f(5)=31 and f(0)=16; their difference is 15",
        ["evaluate vertex form twice", "expand and substitute both inputs"],
    )


FUNCTIONS = [q11, q12, q13, q14, q15, q16]


def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-4-m2-lower-q{i:02d}": fn() for i, fn in zip(range(11, 17), FUNCTIONS, strict=True)
    }


@pytest.mark.parametrize("fn", FUNCTIONS)
def test_real_item(fn: Any) -> None:
    fn()


@pytest.mark.parametrize("fn", FUNCTIONS)
def test_changed_key_rejected(fn: Any) -> None:
    index = FUNCTIONS.index(fn) + 11
    item = checks.load(f"sat-4-m2-lower-q{index:02d}")
    if item["slot"]["format"] == "spr":
        item["key"][0] = "999"
    else:
        item["key"] = "A" if item["key"] != "A" else "B"
    with pytest.raises(checks.CheckFailure):
        fn(item)


@pytest.mark.parametrize("fn", FUNCTIONS)
def test_changed_param_rejected(fn: Any) -> None:
    index = FUNCTIONS.index(fn) + 11
    item = checks.load(f"sat-4-m2-lower-q{index:02d}")
    name = next(iter(item["params"]))
    item["params"][name] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
