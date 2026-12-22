"""Independent mathematical checks for SAT-3 module 1 questions 1–5."""

from __future__ import annotations

from fractions import Fraction
from math import isqrt
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_figures

ROOT = Path(__file__).resolve().parents[1]


def q01(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-3-m1-q01") if item is None else item
    a, b, total, x = checks.inputs(
        item,
        "coef_x",
        "coef_y",
        "total",
        "xval",
        task="what is the value of y when x is 4?",
        bindings=[
            checks.bound(
                "stem",
                "For <<coef_x>>x + <<coef_y>>y = <<total>>, "
                "what is the value of y when x is <<xval>>?",
            )
        ],
    )
    checks.need(a * x + b * 5 == total, "substituted solution fails equation")
    answer = (total - a * x) / b
    checks.need(answer == 5 and (total - a * x) / b == answer, "independent isolation differs")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "uses-misread-coefficient-sum": (total - a * x) / (a / 2 + b),
        "copies-input-coordinate": x,
        "uses-wrong-coefficient": Fraction(39, 3),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"y=({total}-{a}·{x})/{b}={answer}",
        ["substitution and isolation", "verify by substituting the ordered pair"],
    )


def q02(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-3-m1-q02") if item is None else item
    m, c = checks.inputs(
        item,
        "slope",
        "intercept",
        task="What is the x-coordinate of the rightmost intersection?",
        bindings=[
            checks.bound(
                "stem",
                "The system is y = x² and y = <<slope>>x + <<intercept>>. "
                "What is the x-coordinate of the rightmost intersection?",
            ),
            checks.bound("path", "<<slope>>*x+<<intercept>>"),
        ],
    )
    disc = int(m * m + 4 * c)
    checks.need(isqrt(disc) ** 2 == disc, "intersection discriminant is not a square")
    roots = sorted([Fraction(int(m) - isqrt(disc), 2), Fraction(int(m) + isqrt(disc), 2)])
    # Check the frozen exact roots by factoring and direct substitution.
    checks.need(roots == [Fraction(-1), Fraction(3)], "intersection roots changed")
    for x in roots:
        checks.need(x * x == m * x + c, "intersection does not satisfy both equations")
    checks.need(
        (roots[0] + roots[1]) == m and roots[0] * roots[1] == -c, "root sum/product check failed"
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == max(roots)])
    wrong = {
        "negates-rightmost-root": -max(roots),
        "chooses-left-intersection": min(roots),
        "reports-right-intersection-y": max(roots) ** 2,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"intersections at x={roots}; rightmost is {max(roots)}",
        ["factor x²−mx−c", "verify both coordinates by substitution"],
    )


def q03(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-3-m1-q03") if item is None else item
    cp, cn, np, nn, ct, nt, pt, ft, ot = checks.inputs(
        item,
        "completed_passed",
        "completed_not_passed",
        "not_completed_passed",
        "not_completed_not_passed",
        "completed_total",
        "not_completed_total",
        "passed_total",
        "failed_total",
        "overall_total",
        task="For participants who completed the workshop, what fraction passed the assessment?",
        bindings=[
            checks.bound("stem", v, f"1.{path}")
            for path, v in [
                ("columns.0", "Workshop status"),
                ("columns.1", "Passed"),
                ("columns.2", "Did not pass"),
                ("columns.3", "Total"),
                ("rows.0.0", "Completed"),
                ("rows.0.1", "<<completed_passed>>"),
                ("rows.0.2", "<<completed_not_passed>>"),
                ("rows.0.3", "<<completed_total>>"),
                ("rows.1.0", "Not completed"),
                ("rows.1.1", "<<not_completed_passed>>"),
                ("rows.1.2", "<<not_completed_not_passed>>"),
                ("rows.1.3", "<<not_completed_total>>"),
                ("rows.2.0", "Total"),
                ("rows.2.1", "<<passed_total>>"),
                ("rows.2.2", "<<failed_total>>"),
                ("rows.2.3", "<<overall_total>>"),
            ]
        ],
    )
    checks.need(
        cp + cn == ct
        and np + nn == nt
        and cp + np == pt
        and cn + nn == ft
        and ct + nt == ot
        and pt + ft == ot,
        "table margins disagree",
    )
    ans = Fraction(cp, ct)
    checks.need(ans == Fraction(cp, cp + cn), "row conditional probability differs")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == ans])
    wrong = {
        "conditional-failure-rate": Fraction(cn, ct),
        "averages-complementary-rates": Fraction(1, 2),
        "reverses-conditioning": Fraction("0.53"),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"P(pass|completed)={cp}/{ct}={ans}",
        ["conditional count over row total", "joint probability divided by condition probability"],
    )


def q04(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-3-m1-q04") if item is None else item
    r = checks.inputs(
        item,
        "r",
        task="What is its circumference in terms of pi?",
        bindings=[
            checks.bound(
                "stem",
                r"The figure shows a circle centered at \(O\) with radius \(<<r>>\). "
                "What is its circumference in terms of pi?",
            ),
            checks.bound("figure", "Circle centered at O", "title"),
            checks.bound("figure", "3", "circles.o.label"),
        ],
    )[0]
    base = ROOT / "items/sat/sat-3"
    spec = checks.load_yaml(base / item["figure"]["spec"])
    svg = (base / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG disagrees with figure specification")
    checks.need(
        spec["circles"][0]["radius"] == r and spec["circles"][0]["center"] == "O",
        "diagram radius/center differs",
    )
    opts = {k: v.replace("π", "") for k, v in item["options"].items()}
    ans = 2 * r
    checks.keyed(item, [k for k, v in opts.items() if Fraction(v) == ans])
    wrong = {
        "uses-area-formula": r * r,
        "uses-pi-r-instead-of-2pi-r": r,
        "multiplies-radius-by-diameter": 2 * r * r,
    }
    for d in item["distractors"]:
        checks.need(Fraction(opts[d["option"]]) == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need(
        Fraction(opts[item["key"]]) == r + r and Fraction(opts[item["key"]]) == ans,
        "diameter formula check failed",
    )
    return checks.record(
        "exact", f"C/π=2r={ans}", ["circumference from radius", "circumference from diameter"]
    )


def q05(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-3-m1-q05") if item is None else item
    a1, b1, t1, a2, b2, t2 = checks.inputs(
        item,
        "large_count_1",
        "small_count_1",
        "price_1",
        "large_count_2",
        "small_count_2",
        "price_2",
        task="what is L in dollars?",
        bindings=[
            checks.bound(
                "stem",
                "A store sells large and small supply bundles. <<large_count_1>> large and "
                "<<small_count_1>> small bundles cost <<price_1>> dollars; "
                "<<large_count_2>> large and <<small_count_2>> small bundles cost "
                "<<price_2>> dollars. If L and S are their respective prices, "
                "what is L in dollars?",
            )
        ],
    )
    det = a1 * b2 - a2 * b1
    large = Fraction(t1 * b2 - t2 * b1, det)
    small = Fraction(a1 * t2 - a2 * t1, det)
    checks.need(
        a1 * large + b1 * small == t1 and a2 * large + b2 * small == t2,
        "bundle prices fail equations",
    )
    # Eliminate S after scaling both independent source equations.
    checks.need((a1*b2-a2*b1)*large == t1*b2-t2*b1, "elimination differs from determinant solution")
    key = checks.entry_checks(item, [large])
    checks.need((large, small) == (8, 5), "frozen prices changed")
    wrong = {"reports-small-bundle-price": small, "reports-elimination-coefficient": det,
             "subtracts-equation-constants-wrongly": Fraction(77, det)}
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"L={large}, S={small}",
        ["solve by determinant", "eliminate S after scaling"],
        key,
    )


def records() -> dict[str, dict[str, Any]]:
    return {
        "sat-3-m1-q01": q01(),
        "sat-3-m1-q02": q02(),
        "sat-3-m1-q03": q03(),
        "sat-3-m1-q04": q04(),
        "sat-3-m1-q05": q05(),
    }


def test_real_items() -> None:
    assert set(records()) == {f"sat-3-m1-q0{i}" for i in range(1, 6)}


@pytest.mark.parametrize(
    "function,item_id",
    [
        (q01, "sat-3-m1-q01"),
        (q02, "sat-3-m1-q02"),
        (q03, "sat-3-m1-q03"),
        (q04, "sat-3-m1-q04"),
        (q05, "sat-3-m1-q05"),
    ],
)
def test_changed_key_is_rejected(function: Any, item_id: str) -> None:
    item = checks.load(item_id)
    item["key"] = "A" if item["key"] != "A" else "B"
    with pytest.raises(checks.CheckFailure):
        function(item)


@pytest.mark.parametrize(
    "function,item_id,param",
    [
        (q01, "sat-3-m1-q01", "coef_x"),
        (q02, "sat-3-m1-q02", "slope"),
        (q03, "sat-3-m1-q03", "completed_passed"),
        (q04, "sat-3-m1-q04", "r"),
        (q05, "sat-3-m1-q05", "price_1"),
    ],
)
def test_changed_param_is_rejected(function: Any, item_id: str, param: str) -> None:
    item = checks.load(item_id)
    item["params"][param] += 1
    with pytest.raises(checks.CheckFailure):
        function(item)
