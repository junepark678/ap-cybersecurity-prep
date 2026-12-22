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
    time, rate, start = checks.inputs(
        item,
        "time",
        "rate",
        "start",
        task="how many liters of water are in the tank?",
        bindings=[
            checks.bound(
                "stem", "At t = <<time>> minutes, how many liters of water are in the tank?"
            ),
            checks.bound("figure", "<<rate>>*x+<<start>>", "curves.line.expr"),
        ],
    )
    spec = load_yaml(BASE / item["figure"]["spec"])
    svg = (BASE / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "graph SVG differs from source")
    points = {(p["x"], p["y"]) for p in spec["points"]}
    checks.need(
        points == {(2, 11), (5, 23)}
        and spec["curves"][0]["expr"] == f"{rate}*x+{start}"
        and spec["window"]["x"] == [0, 6]
        and spec["title"] == "Volume W (liters) by time t (minutes)",
        "plotted data differ",
    )
    slope = Fraction(23 - 11, 5 - 2)
    intercept = Fraction(11) - slope * 2
    answer = rate * time + start
    checks.need(
        slope == rate
        and intercept == start
        and answer == slope * time + intercept == 35
        and Fraction(23 - 11, 5 - 2) == 4,
        "graph calculations disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "uses-six-minute-coordinate": rate * 6 + start,
        "extends-ten-minutes": rate * 10 + start,
        "uses-first-time-instead-of-elapsed-time": intercept + Fraction(23 - 11, 2) * time,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "graph points give W=4t+3; W(8)=35",
        ["two-point slope and intercept", "read intercept then extend rate"],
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
    a, b, c, d, e = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "e",
        task="Which expression is equivalent to",
        bindings=[
            checks.bound(
                "stem", r"Which expression is equivalent to (<<a>>(<<b>>x−<<c>>)+<<d>>(x+<<e>>))?"
            )
        ],
    )
    coefficient, constant = a * b + d, -a * c + d * e
    opts = {k: v.replace(" ", "").replace("−", "-") for k, v in item["options"].items()}
    answer = f"{coefficient}x+{constant}"
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    checks.need(
        (coefficient, constant) == (11, 2)
        and a * (b * 3 - c) + d * (3 + e) == coefficient * 3 + constant,
        "expansion or substitution differs",
    )
    wrong = {
        "combines-constants-by-subtraction": "11x-18",
        "subtracts-constant-terms": "11x-2",
        "loses-negative-constant": "11x+18",
    }
    for dis in item["distractors"]:
        checks.need(opts[dis["option"]] == wrong[dis["error"]], f"unreproduced {dis['error']}")
    return checks.record(
        "exact",
        "2(3x−4)+5(x+2)=11x+2",
        ["distribute and collect", "compare coefficients and substitute x=3"],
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
        "subtracts-line-constant-incorrectly": Fraction(5),
        "uses-wrong-line-constant": Fraction(8),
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
    a, h, k, x = checks.inputs(
        item,
        "a",
        "h",
        "k",
        "x",
        task="What is the value of",
        bindings=[
            checks.bound(
                "stem",
                r"A nonlinear function is defined by \(f(x)=<<a>>(x-<<h>>)^{2}+<<k>>\). "
                r"What is the value of \(f(<<x>>)\)?",
            )
        ],
    )
    distance = x - h
    answer = a * distance**2 + k
    checks.need(
        answer == a * (distance * distance) + k == 13 and (answer - k) / a == distance**2,
        "function evaluation methods disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, val in opts.items() if val == answer])
    wrong = {
        "omits-quadratic-term": k,
        "uses-distance-linearly": a * abs(distance) + k,
        "moves-coefficient-inside-square": (a * distance) ** 2 + k,
    }
    for dis in item["distractors"]:
        checks.need(opts[dis["option"]] == wrong[dis["error"]], f"unreproduced {dis['error']}")
    return checks.record(
        "exact", "2(1−3)²+5=13", ["substitute into vertex form", "use squared distance from vertex"]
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
