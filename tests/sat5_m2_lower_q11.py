"""Independent exact checks for SAT-5 m2-lower questions 11–16."""

from __future__ import annotations

import re
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_figures
from apcy.yamlio import load_yaml

BASE = Path(__file__).resolve().parents[1] / "items/sat/sat-5"


def q11(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-lower-q11") if item is None else item
    standard, express, earnings = checks.inputs(
        item,
        "standard_rate",
        "express_rate",
        "earnings",
        task="How many ordered pairs (x,y) are possible?",
        bindings=[
            checks.bound(
                "stem",
                "Courier makes x standard and y express deliveries, at least one each, "
                "no other types. Rates are <<standard_rate>> dollars and <<express_rate>> dollars. "
                "Earns <<earnings>> dollars, with no other charges; "
                r"\(<<standard_rate>>x+<<express_rate>>y=<<earnings>>\). "
                "How many ordered pairs (x,y) are possible?",
            )
        ],
    )
    checks.need((standard, express, earnings) == (4, 7, 84), "delivery values differ")
    bound_y = (earnings - 1) // express
    positive = [(x, y) for y in range(1, bound_y + 1)
                if (earnings - express * y) % standard == 0
                and (x := (earnings - express * y) // standard) > 0]
    allow_y_zero = [
        (x, y) for y in range(0, bound_y + 1)
        if (earnings - express * y) % standard == 0
        and (x := (earnings - express * y) // standard) > 0
    ]
    include_endpoints = [
        (x, y) for y in range(0, earnings // express + 1)
        if (earnings - express * y) % standard == 0
        and (x := (earnings - express * y) // standard) >= 0
    ]
    skip_integrality = (earnings - 1) // express
    checks.need(positive == [(14, 4), (7, 8)], "valid pairs differ")
    models = {
        "A": len(allow_y_zero),
        "B": len(include_endpoints),
        "C": skip_integrality,
        "D": len(positive),
    }
    checks.need(models == {"A": 3, "B": 4, "C": 11, "D": 2}, "error models differ")
    labels = {"A": "three pairs", "B": "four pairs", "C": "eleven pairs", "D": "two pairs"}
    for letter, answer in models.items():
        checks.need(item["options"][letter] == labels[letter], f"{letter} differs from model")
    checks.keyed(item, [k for k, answer in models.items() if answer == len(positive)])
    return checks.record(
        "structural",
        "7y divisible by 4; y=4,8 give (14,4),(7,8)",
        [
            "use divisibility to bound positive integer y",
            "enumerate valid pairs and three error counts",
        ],
    )


def q12(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-lower-q12") if item is None else item
    n, yes, moe = checks.inputs(
        item,
        "n",
        "yes",
        "moe",
        task="What is the lower endpoint of the resulting interval, in percent?",
        bindings=[
            checks.bound(
                "stem",
                "A random sample of <<n>> registered participants in a community survey included <<yes>> who supported "  # noqa: E501
                "a proposed change. The sample proportion is used as an estimate, with a margin of error of <<moe>> "  # noqa: E501
                "percentage points. What is the lower endpoint of the resulting interval, in percent?",  # noqa: E501
            ),
            checks.bound("path", "<<yes>>/<<n>>"),
            checks.bound("path", "<<yes>>/<<n>>*100"),
            checks.bound("path", "<<yes>>/<<n>>*100-<<moe>>"),
        ],
    )
    checks.need(
        [s["expr"] for s in item["calculator_path"]]
        == [f"{yes}/{n}", f"{yes}/{n}*100", f"{yes}/{n}*100-{moe}"],
        "calculator path differs",
    )
    p = Fraction(yes, n) * 100
    answer = p - moe
    checks.need(
        answer == Fraction(39)
        and Fraction(yes, n) == Fraction(23, 50)
        and (p - moe) / 100 == Fraction(39, 100),
        "proportion calculations disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "subtracts-margin-twice": p - 2 * moe,
        "uses-margin-of-9": p - 9,
        "subtracts-one-extra-point": p - (moe + 1),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "92/200=46%; subtract 7 percentage points",
        ["count divided by sample", "proportion interval arithmetic"],
    )


def q13(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-lower-q13") if item is None else item
    power, s, p = checks.inputs(
        item,
        "power",
        "sum",
        "product",
        task="which value is the greater zero?",
        bindings=[
            checks.bound(
                "stem",
                r"For the function "
                r"\(f(x)=x^<<power>>-<<sum>>x+<<product>>\), which value is the greater zero?",
            )
        ],
    )
    checks.need(power == 2 and s * s - 4 * p == 49, "function coefficients or discriminant differ")
    roots = (Fraction(5), Fraction(12))
    checks.need(
        (roots[0] + roots[1], roots[0] * roots[1]) == (s, p)
        and all(r * r - s * r + p == 0 for r in roots)
        and Fraction(s + 7, 2) == roots[1],
        "factoring and quadratic formula disagree on the function zeros",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == roots[1]])
    wrong = {
        "selects-smaller-root": roots[0],
        "uses-vertex-x-coordinate": Fraction(s, 2),
        "reports-discriminant-as-zero": Fraction(s * s - 4 * p),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "function zeros are 5 and 12",
        ["factor from sum and product", "quadratic formula and substitution"],
    )


def q14(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-lower-q14") if item is None else item
    v, h = checks.inputs(
        item,
        "vertical",
        "horizontal",
        task="What is the reciprocal of the cosine of angle A?",
        bindings=[
            checks.bound(
                "stem",
                "In right triangle ABC, angle C is a right angle. The figure shows legs of "
                "<<vertical>> and <<horizontal>> units. "
                "What is the reciprocal of the cosine of angle A?",
            ),
            checks.bound("figure", "Right triangle ABC", "title"),
            checks.bound("figure", "56", "segments.ca.label"),
            checks.bound("figure", "33", "segments.cb.label"),
        ],
    )
    spec = load_yaml(BASE / item["figure"]["spec"])
    svg = (BASE / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG differs from figure source")
    width = re.search(r'<svg[^>]*width="(\d+)"', svg)
    checks.need(
        width is not None and int(width.group(1)) <= 450,
        "figure exceeds question-column width",
    )
    checks.need(
        spec["segments"]
        == [
            {"from": "C", "to": "A", "label": "56"},
            {"from": "C", "to": "B", "label": "33"},
            {"from": "A", "to": "B"},
        ]
        and spec["angles"][0]["right"]
        and spec["to_scale"] is False
        and spec["points"][1]["x"] == 14
        and spec["points"][2]["y"] == "8.25",
        "figure side labels or right angle differ",
    )
    hyp = 65
    ans = Fraction(hyp, h)
    checks.need(
        v * v + h * h == hyp * hyp and (v, h, hyp) == (33, 56, 65)
        and ans == Fraction(65, 56) and Fraction(h, hyp) * ans == 1,
        "triangle and reciprocal cosine disagree",
    )
    opts = {
        k: Fraction(int(x.split("{")[1].split("}")[0]), int(x.split("{")[2].split("}")[0]))
        for k, x in item["options"].items()
    }
    checks.keyed(item, [k for k, val in opts.items() if val == ans])
    wrong = {
        "uses-opposite-over-adjacent": Fraction(v, h),
        "adds-legs-for-hypotenuse": Fraction(v + h, h),
        "gives-cosine-not-reciprocal": Fraction(h, hyp),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "structural",
        "CA=56, CB=33; AB=65 by the Pythagorean theorem; reciprocal cosine=65/56",
        ["find the unlabelled hypotenuse", "take reciprocal of adjacent/hypotenuse"],
    )

def q15(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-lower-q15") if item is None else item
    a, b, c, d = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        task=r"What is the value of \(x+y\)?",
        bindings=[
            checks.bound(
                "stem",
                r"Solve the system \(<<a>>x+<<b>>y=<<c>>\) and \(x-y=<<d>>\). What is the value of \(x+y\)?",  # noqa: E501
            )
        ],
    )
    x = Fraction(c + b * d, a + b)
    y = x - d
    ans = x + y
    checks.need(
        (x, y, ans) == (3, 2, 5)
        and a * x + b * y == c
        and x - y == d
        and Fraction(c - a * x, b) == y,
        "system solutions disagree",
    )
    anslist = checks.entry_checks(item, [ans])
    wrong = {"reports-difference": d, "reports-x-only": x, "reports-right-side": c}
    for dis in item["distractors"]:
        checks.need(Fraction(dis["value"]) == wrong[dis["error"]], f"unreproduced {dis['error']}")
    return checks.record(
        "exact",
        "substitute y=x−1; elimination gives x=3,y=2",
        ["substitution", "linear elimination"],
        anslist,
    )


def q16(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-lower-q16") if item is None else item
    a, b, d = checks.inputs(
        item,
        "a",
        "b",
        "d",
        task=r"What is the sum of the solutions of \(\lvert 2x-1\rvert=\lvert x+4\rvert\)?",
        bindings=[
            checks.bound(
                "stem",
                r"What is the sum of the solutions of \(\lvert <<a>>x-<<b>>\rvert=\lvert x+<<d>>\rvert\)?",  # noqa: E501
            )
        ],
    )
    checks.need(
        (a, b, d) == (2, 1, 4)
        and item["calculator_path"]
        == [
            {
                "op": "plot",
                "expr": f"abs({a}*x-{b})-abs(x+{d})",
                "reads": "The zeros are −1 and 5; their sum is 4.",
            }
        ],
        "parameters or graphing path differ",
    )
    c = 1
    # Squaring yields ((a-c)x-(b+d))*((a+c)x+(d-b)) = 0.
    roots = (Fraction(b + d, a - c), Fraction(b - d, a + c))
    answer = sum(roots)
    product = roots[0] * roots[1]
    squared = (a * a - c * c, -2 * a * b - 2 * c * d, b * b - d * d)
    checks.need(
        roots == (5, -1)
        and answer == 4
        and product == -5
        and squared == (3, -12, -15)
        and all(abs(a * r - b) == abs(c * r + d) for r in roots)
        and all(squared[0] * r * r + squared[1] * r + squared[2] == 0 for r in roots),
        "squared equation and absolute-value roots disagree",
    )
    opts = checks.numeric_options(item)
    expected = {"A": product, "B": answer, "C": max(roots), "D": sum(abs(r) for r in roots)}
    checks.need(opts == expected, "choices differ from parameter-derived results")
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "multiplies-solutions": product,
        "omits-negative-solution": max(roots),
        "adds-solution-magnitudes": sum(abs(r) for r in roots),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "structural",
        "squaring gives roots −1 and 5, whose sum is 4",
        ["square and factor", "verify roots and plot"],
    )


FUNCTIONS = [q11, q12, q13, q14, q15, q16]


def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-5-m2-lower-q{i:02d}": fn() for i, fn in zip(range(11, 17), FUNCTIONS, strict=True)
    }


@pytest.mark.parametrize("fn", FUNCTIONS)
def test_real_item(fn: Any) -> None:
    fn()


@pytest.mark.parametrize("fn", FUNCTIONS)
def test_changed_key_rejected(fn: Any) -> None:
    i = FUNCTIONS.index(fn) + 11
    item = checks.load(f"sat-5-m2-lower-q{i:02d}")
    if isinstance(item["key"], list):
        item["key"][0] = "999"
    else:
        item["key"] = "A" if item["key"] != "A" else "B"
    with pytest.raises(checks.CheckFailure):
        fn(item)


@pytest.mark.parametrize("fn", FUNCTIONS)
def test_changed_param_rejected(fn: Any) -> None:
    i = FUNCTIONS.index(fn) + 11
    item = checks.load(f"sat-5-m2-lower-q{i:02d}")
    name = next(iter(item["params"]))
    item["params"][name] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
