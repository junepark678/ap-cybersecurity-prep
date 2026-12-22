"""Exact independent checks for SAT-5 m2-upper questions 11–16."""

from __future__ import annotations

from fractions import Fraction
from math import isqrt
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_figures

BASE = Path("items/sat/sat-5")


def q11(i: dict[str, Any] | None = None) -> dict[str, Any]:
    i = checks.load("sat-5-m2-upper-q11") if i is None else i
    purchased, ruined, rs, rl = checks.inputs(
        i,
        "purchased",
        "ruined",
        "sheets_small",
        "sheets_large",
        task="which equation represents this information",
        bindings=[
            checks.bound(
                "stem",
                r"A print shop purchases \(<<purchased>>\) sheets for a batch. "
                r"Before printing begins, "
                r"\(<<ruined>>\) sheets are ruined.",
            ),
            checks.bound(
                "stem",
                r"Each standard poster uses \(<<sheets_small>>\) sheets, and each oversized "
                r"poster uses \(<<sheets_large>>\) sheets. "
                r"The remaining sheets are all used for posters.",
            ),
        ],
    )
    checks.need((purchased, ruined, rs, rl) == (68, 9, 3, 7), "poster values changed")
    checks.need(purchased - ruined == 59, "remaining-sheet total differs")
    opts = {k: v.replace(" ", "") for k, v in i["options"].items()}
    expected = {"A": "3x+7y=59", "B": "7x+3y=59", "C": "3x−7y=59", "D": "3x+7y=68"}
    checks.need(opts == expected, "equation options changed")
    checks.keyed(i, [k for k, v in opts.items() if v == expected["A"]])
    wrong = {
        "swaps-unit-rates": expected["B"],
        "subtracts-resource-uses": expected["C"],
        "ignores-ruined-sheets": expected["D"],
    }
    for d in i["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", "68−9=59; then 3x+7y=59", ["remaining-sheet subtraction", "unit-rate equation"]
    )


def q12(i: dict[str, Any] | None = None) -> dict[str, Any]:
    i = checks.load("sat-5-m2-upper-q12") if i is None else i
    n, supporters, margin = checks.inputs(
        i,
        "sample_size",
        "supporters",
        "margin",
        task="what is the upper endpoint of the interval",
        bindings=[
            checks.bound(
                "stem",
                r"In a random survey of \(<<sample_size>>\) residents, \(<<supporters>>\) "
                r"support a proposal.",
            ),
            checks.bound(
                "stem", r"The estimate has a margin of error of \(<<margin>>\) percentage points."
            ),
            checks.bound("path", "(<<supporters>>/<<sample_size>>)*100"),
            checks.bound("path", "(<<supporters>>/<<sample_size>>)*100+<<margin>>"),
        ],
    )
    checks.need((n, supporters, margin) == (600, 258, 6), "survey values changed")
    estimate = Fraction(100 * supporters, n)
    upper = estimate + margin
    checks.need(
        estimate == 43 and upper == 49 and estimate - margin == 37 and (37 + 49) / 2 == estimate,
        "survey interval calculations differ",
    )
    opts = checks.numeric_options(i)
    checks.need(
        opts == {"A": Fraction(37), "B": Fraction(43), "C": Fraction(46), "D": Fraction(49)},
        "options changed",
    )
    checks.keyed(i, [k for k, v in opts.items() if v == upper])
    wrong = {
        "reports-lower-endpoint": estimate - margin,
        "reports-point-estimate": estimate,
        "uses-half-margin": estimate + margin / 2,
    }
    for d in i["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    path = i["calculator_path"]
    checks.need(
        path[0]["expr"] == "(258/600)*100" and path[1]["expr"] == "(258/600)*100+6",
        "calculator path changed",
    )
    return checks.record(
        "exact", "258/600=43%; 43+6=49%", ["sample proportion", "interval midpoint symmetry"]
    )


def q13(i: dict[str, Any] | None = None) -> dict[str, Any]:
    i = checks.load("sat-5-m2-upper-q13") if i is None else i
    h, a, b, k, v = checks.inputs(
        i, "h", "a", "b", "k", "v", task="which input is greater?",
        bindings=[checks.bound(
            "stem",
            r"The function is defined by \(f(x)=<<a>>(x-<<h>>)^2+<<b>>(x-<<h>>)+<<k>>\). "
            r"If \(f(x)=<<v>>\), which input is greater?",
        )],
    )
    checks.need((h, a, b, k, v) == (4, 2, 4, 7, 37), "quadratic values changed")
    # Translate to t=x-h, then solve the resulting quadratic by factoring.
    c = k - v
    disc = b * b - 4 * a * c
    # Factor the translated equation exactly after checking its discriminant.
    roots_t = (Fraction(-5), Fraction(3))
    roots_x = tuple(t + h for t in roots_t)
    checks.need(disc == 256 and roots_x == (-1, 7), "derived roots differ")
    checks.need(
        a * (roots_t[0] + 5) * (roots_t[0] - 3) == 0
        and a * (roots_t[1] + 5) * (roots_t[1] - 3) == 0
        and all(a*t*t + b*t + k == v for t in roots_t),
        "factor/substitution checks differ",
    )
    checks.need((a, b, c) == (2, 4, -30), "target equation differs")
    opts = checks.numeric_options(i)
    checks.need(
        opts == {"A": Fraction(-1), "B": Fraction(3), "C": Fraction(5), "D": Fraction(7)},
        "options changed",
    )
    checks.keyed(i, [letter for letter, value in opts.items() if value == max(roots_x)])
    wrong = {
        "selects-smaller-preimage": roots_x[0],
        "omits-horizontal-shift": roots_t[1],
        "reports-negative-displacement-magnitude": abs(roots_t[0]),
    }
    for d in i["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "2t²+4t−30=2(t+5)(t−3); x=−1,7",
        ["quadratic factoring", "substitution into function"],
    )

def q14(i: dict[str, Any] | None = None) -> dict[str, Any]:
    i = checks.load("sat-5-m2-upper-q14") if i is None else i
    left, right, hyp, = checks.inputs(
        i, "left", "right", "hyp", task="What is the value of cosine A?",
        bindings=[
            checks.bound(
                "stem",
                "In right triangle ABC, angle C is a right angle. The altitude from C meets "
                "hypotenuse AB at D. The figure shows AD = <<left>> units, DB = <<right>> "
                "units, and AB = <<hyp>> units. What is the value of cosine A?",
            ),
            checks.bound("figure", "Right triangle and altitude to hypotenuse", "title"),
            checks.bound("figure", "16", "segments.ad.label"),
            checks.bound("figure", "9", "segments.db.label"),
            checks.bound("figure", "<<hyp>>", "segments.ab.label"),
        ],
    )
    checks.need((left, right, hyp) == (16, 9, 25), "hypotenuse segments changed")
    spec = checks.load_yaml(BASE / i["figure"]["spec"])
    svg = (BASE / i["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG disagrees with figure spec")
    checks.need(
        spec["segments"] == [
            {"from": "A", "to": "D", "label": "16"},
            {"from": "D", "to": "B", "label": "9"},
            {"from": "A", "to": "B", "label": "25"},
            {"from": "C", "to": "A"}, {"from": "C", "to": "B"}, {"from": "C", "to": "D"},
        ], "figure sides changed",
    )
    checks.need(hyp == left + right, "hypotenuse segment sum differs")
    hyp = left + right
    adjacent = isqrt(int(hyp * left))
    opposite = isqrt(int(hyp * right))
    checks.need(
        hyp == 25 and adjacent == 20 and opposite == 15
        and adjacent**2 + opposite**2 == hyp**2
        and Fraction(adjacent, hyp) == Fraction(4, 5),
        "altitude projection/Pythagorean/cosine calculation differs",
    )
    opts = {k: Fraction(v) for k, v in i["options"].items()}
    checks.need(
        opts == {
            "A": Fraction(3, 5), "B": Fraction(3, 4),
            "C": Fraction(20, 25), "D": Fraction(5, 4),
        },
        "options changed",
    )
    checks.keyed(i, [key for key, value in opts.items() if value == Fraction(adjacent, hyp)])
    wrong = {
        "uses-opposite-leg": Fraction(opposite, hyp),
        "uses-altitude-and-hypotenuse-segment": Fraction(isqrt(int(left * right)), left),
        "inverts-cosine-ratio": Fraction(hyp, adjacent),
    }
    for d in i["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "structural",
        "AB=16+9; AC²=AB·AD; cos A=AC/AB=4/5",
        ["altitude projection theorem", "Pythagorean theorem and cosine definition"],
    )

def q15(i: dict[str, Any] | None = None) -> dict[str, Any]:
    i = checks.load("sat-5-m2-upper-q15") if i is None else i
    ax, ay, r1, bx, r2 = checks.inputs(
        i,
        "ax",
        "ay",
        "r1",
        "bx",
        "r2",
        task="What is the value of x?",
        bindings=[
            checks.bound("stem", r"\(<<ax>>x+<<ay>>y=<<r1>>\)"),
            checks.bound("stem", r"\(<<bx>>x−y=<<r2>>\)"),
        ],
    )
    checks.need((ax, ay, r1, bx, r2) == (3, 2, 20, 2, 11), "system values changed")
    x = Fraction(r1 + ay * r2, ax + ay * bx)
    y = bx * x - r2
    checks.need(
        (x, y) == (6, 1) and ax * x + ay * y == r1 and bx * x - y == r2,
        "substitution solution fails",
    )
    checks.need(
        (ax + ay * bx) * x == r1 + ay * r2 and 2 * (bx * x - y) + (ax * x + ay * y) == 2 * r2 + r1,
        "elimination method differs",
    )
    key = checks.entry_checks(i, [x])
    wrong = {
        "reverses-isolated-variable-sign": Fraction(2),
        "division-arithmetic-slip": Fraction(7),
        "drops-remaining-variable": Fraction(9),
    }
    for d in i["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
        checks.need(
            d["note"]
            == {
                "reverses-isolated-variable-sign": (
                    "From 2x − y = 11, incorrectly rearranges to y = 11 − 2x. "
                    "Substitution gives 3x + 22 − 4x = 20, so x = 2."
                ),
                "division-arithmetic-slip": (
                    "Elimination correctly gives 7x = 42, but dividing 42 by 7 "
                    "incorrectly as 7 produces this response."
                ),
                "drops-remaining-variable": (
                    "Subtracting the equations gives x + 3y = 9, then incorrectly "
                    "treats the right side 9 as x while ignoring the 3y term."
                ),
            }[d["error"]],
            "distractor explanation changed",
        )
    return checks.record(
        "exact",
        "eliminate y: 7x=42; substitution gives (6,1)",
        ["substitution", "linear combination"],
        key,
    )


def q16(i: dict[str, Any] | None = None) -> dict[str, Any]:
    i = checks.load("sat-5-m2-upper-q16") if i is None else i
    shift, power, offset, slope, intercept = checks.inputs(
        i,
        "shift",
        "power",
        "offset",
        "slope",
        "intercept",
        task="What is the larger solution?",
        bindings=[
            checks.bound(
                "stem",
                r"A graphing calculator can plot both sides of the equation "
                r"\((x-<<shift>>)^{<<power>>}+<<offset>>=<<slope>>x+<<intercept>>\). "
                r"What is the larger solution?",
            )
        ],
    )
    checks.need(
        (shift, power, offset, slope, intercept) == (3, 2, 2, 2, 4), "intersection values changed"
    )
    # Graph values at the two roots, plus exact algebraic factoring.
    roots = (Fraction(1), Fraction(7))

    def lhs(x: Fraction) -> Fraction:
        return (x - shift) ** power + offset

    def rhs(x: Fraction) -> Fraction:
        return slope * x + intercept

    checks.need(
        all(lhs(x) == rhs(x) for x in roots) and lhs(Fraction(2)) < rhs(Fraction(2)),
        "graph intersections differ",
    )
    checks.need(
        (shift * shift + offset - intercept, -2 * shift - slope, 1) == (7, -8, 1),
        "quadratic coefficients differ",
    )
    opts = checks.numeric_options(i)
    checks.need(
        opts == {"A": Fraction(1), "B": Fraction(3), "C": Fraction(7), "D": Fraction(18)},
        "options changed",
    )
    checks.keyed(i, [k for k, v in opts.items() if v == max(roots)])
    wrong = {
        "chooses-smaller-intersection": roots[0],
        "uses-intersection-ordinate": Fraction(3),
        "uses-intersection-ordinate-right": Fraction(18),
    }
    for d in i["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    path = i["calculator_path"]
    checks.need(
        path[0]["expr"] == "(x-3)^2+2"
        and path[1]["expr"] == "2*x+4"
        and "greater x-coordinate, 7" in path[1]["reads"],
        "calculator path contradicts answer",
    )
    return checks.record(
        "structural",
        "intersections at x=1,7; larger is 7",
        ["set up both graph rules", "factor x²−8x+7"],
    )


def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-5-m2-upper-q{n}": fn()
        for n, fn in zip(range(11, 17), (q11, q12, q13, q14, q15, q16), strict=True)
    }


def test_real_items() -> None:
    assert len(records()) == 6


@pytest.mark.parametrize(
    "fn,n", [(fn, n) for n, fn in zip(range(11, 17), (q11, q12, q13, q14, q15, q16), strict=True)]
)
def test_changed_key_is_rejected(fn: Any, n: int) -> None:
    item = checks.load(f"sat-5-m2-upper-q{n}")
    item["key"] = "A" if item["key"] != "A" else "B"
    with pytest.raises(checks.CheckFailure):
        fn(item)


@pytest.mark.parametrize(
    "fn,n,param",
    [
        (q11, 11, "purchased"),
        (q12, 12, "supporters"),
        (q13, 13, "h"),
        (q14, 14, "left"),
        (q15, 15, "r1"),
        (q16, 16, "slope"),
    ],
)
def test_changed_param_is_rejected(fn: Any, n: int, param: str) -> None:
    item = checks.load(f"sat-5-m2-upper-q{n}")
    item["params"][param] = str(Fraction(str(item["params"][param])) + 1)
    with pytest.raises(checks.CheckFailure):
        fn(item)
