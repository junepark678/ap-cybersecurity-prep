"""Exact independent checks for SAT-5 m2-upper questions 11–16."""

from __future__ import annotations

from fractions import Fraction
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
    checks.need((h, a, b, k, v) == (8, 2, 4, 7, 77), "quadratic values changed")
    # Translate to t=x-h, then solve the resulting quadratic by factoring.
    c = k - v
    disc = b * b - 4 * a * c
    # Factor the translated equation exactly after checking its discriminant.
    roots_t = (Fraction(-7), Fraction(5))
    roots_x = tuple(t + h for t in roots_t)
    checks.need(disc == 576 and roots_x == (1, 13), "derived roots differ")
    checks.need(
        a * (roots_t[0] + 7) * (roots_t[0] - 5) == 0
        and a * (roots_t[1] + 7) * (roots_t[1] - 5) == 0
        and all(a*t*t + b*t + k == v for t in roots_t),
        "factor/substitution checks differ",
    )
    checks.need((a, b, c) == (2, 4, -70), "target equation differs")
    opts = checks.numeric_options(i)
    checks.need(
        opts == {"A": Fraction(1), "B": Fraction(5), "C": Fraction(7), "D": Fraction(13)},
        "options changed",
    )
    checks.keyed(i, [letter for letter, value in opts.items() if value == max(roots_x)])
    wrong = {
        "selects-smaller-preimage": roots_x[0],
        "omits-horizontal-shift": roots_t[1],
        "reports-vertex-input": h - Fraction(b, 2 * a),
    }
    for d in i["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "2t²+4t−70=2(t+7)(t−5); x=1,13",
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
            checks.bound("figure", "4", "segments.ad.label"),
            checks.bound("figure", "9", "segments.db.label"),
            checks.bound("figure", "<<hyp>>", "segments.ef.label"),
        ],
    )
    checks.need((left, right, hyp) == (4, 9, 13), "hypotenuse segments changed")
    spec = checks.load_yaml(BASE / i["figure"]["spec"])
    svg = (BASE / i["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG disagrees with figure spec")
    checks.need(
        spec["segments"] == [
            {"from": "A", "to": "D", "label": "4"},
            {"from": "D", "to": "B", "label": "9"},
            {"from": "C", "to": "A"}, {"from": "C", "to": "B"},
            {"from": "C", "to": "D"}, {"from": "E", "to": "F", "label": "13"},
        ], "figure sides and separate full-length dimension changed",
    )
    checks.need(hyp == left + right, "hypotenuse segment sum differs")
    adjacent_sq, opposite_sq, altitude_sq = hyp * left, hyp * right, left * right
    checks.need(
        hyp == 13 and adjacent_sq == 52 and opposite_sq == 117 and altitude_sq == 36
        and adjacent_sq + opposite_sq == hyp**2,
        "altitude projection/Pythagorean calculation differs",
    )
    opts = i["options"]
    checks.need(opts == {
        "A": "3√13/13", "B": "3/2", "C": "2√13/13", "D": "√13/2",
    }, "options changed")
    checks.keyed(i, ["C"])
    wrong = {
        "uses-opposite-leg": "3√13/13",
        "uses-altitude-and-hypotenuse-segment": "3/2",
        "inverts-cosine-ratio": "√13/2",
    }
    for d in i["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "structural",
        "AB=4+9=13; AC²=AB·AD=52; cos A=2√13/13",
        ["altitude projection theorem", "Pythagorean theorem and cosine definition"],
    )

def q15(i: dict[str, Any] | None = None) -> dict[str, Any]:
    i = checks.load("sat-5-m2-upper-q15") if i is None else i
    total, r1, ay, bx, r2 = checks.inputs(
        i,
        "sum",
        "rhs1",
        "ay",
        "bx",
        "rhs2",
        task=r"What is the value of \(xy\)?",
        bindings=[
            checks.bound(
                "stem",
                r"The system below has a constant \(a\), and its solution satisfies "
                r"\(x+y=<<sum>>\).",
            ),
            checks.bound("stem", r"\(ax+<<ay>>y=<<rhs1>>\)"),
            checks.bound("stem", r"\(<<bx>>x+ay=<<rhs2>>\)"),
        ],
    )
    checks.need((total, r1, ay, bx, r2) == (8, 23, 2, 2, 17), "system values changed")
    # Addition determines a; subtraction then determines the coordinate difference.
    a = Fraction(r1 + r2, total) - ay
    x, y = Fraction(total + 6, 2), Fraction(total - 6, 2)
    checks.need(a == 3 and (x, y) == (7, 1), "sum/difference solution differs")
    checks.need(
        a * x + ay * y == r1 and bx * x + a * y == r2 and x * y == 7, "substitution/product fails"
    )
    checks.need((a + bx) * x + (ay + a) * y == r1 + r2, "equation addition differs")
    checks.need((a - bx) * x + (ay - a) * y == r1 - r2, "equation subtraction differs")
    wrong = {
        "reports-given-sum": Fraction(8),
        "reports-difference": Fraction(6),
        "multiplies-sum-and-difference": Fraction(48),
    }
    checks.need(len(i["distractors"]) == 3, "three modeled errors changed")
    for distractor in i["distractors"]:
        checks.need(
            Fraction(distractor["value"]) == wrong[distractor["error"]],
            f"unreproduced {distractor['error']}",
        )
    return checks.record(
        "exact",
        "add: 5(x+y)=40; subtract: x−y=6; xy=7",
        ["equation sum and difference", "substitution"],
        checks.entry_checks(i, [Fraction(7)]),
    )


def q16(i: dict[str, Any] | None = None) -> dict[str, Any]:
    i = checks.load("sat-5-m2-upper-q16") if i is None else i
    shift, power, slope, intercept, subtract = (
        Fraction(i["params"][k]) for k in ("shift", "power", "slope", "intercept", "subtract")
    )
    checks.need(
        (shift, power, slope, intercept, subtract) == (7, 2, 2, 1, 25), "equation values changed"
    )
    checks.need(
        i["task"] == r"What is the larger solution when 25 is subtracted from \(k\)?",
        "task changed",
    )
    # Tangency fixes k=16; shifting by 25 makes the difference equal 9.
    roots = (Fraction(3), Fraction(13))
    def difference(x: Fraction) -> Fraction:
        return (x - shift) ** power - slope * x - intercept

    checks.need(
        difference(Fraction(8)) == -16 and all(difference(x) == 9 for x in roots),
        "tangent/level intersections differ",
    )
    opts = checks.numeric_options(i)
    checks.need(
        opts == {"A": Fraction(3), "B": Fraction(8), "C": Fraction(13), "D": Fraction(17)},
        "options changed",
    )
    checks.keyed(i, [letter for letter, value in opts.items() if value == max(roots)])
    wrong = {
        "chooses-smaller-intersection": roots[0],
        "uses-midpoint-of-roots": Fraction(8),
        "reports-tangent-ordinate": Fraction(17),
    }
    for d in i["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    path = i["calculator_path"]
    checks.need(
        path[0]["expr"] == "(x-7)^2-2*x-1" and path[1]["expr"] == "9",
        "difference graph/level changed",
    )
    checks.need("x=3 and x=13" in path[1]["reads"], "graph readout differs")
    return checks.record(
        "structural",
        "difference equals 9 at x=3,13; larger is 13",
        ["tangent condition", "difference-level lookup"],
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
        (q15, 15, "rhs1"),
        (q16, 16, "slope"),
    ],
)
def test_changed_param_is_rejected(fn: Any, n: int, param: str) -> None:
    item = checks.load(f"sat-5-m2-upper-q{n}")
    item["params"][param] = str(Fraction(str(item["params"][param])) + 1)
    with pytest.raises(checks.CheckFailure):
        fn(item)
