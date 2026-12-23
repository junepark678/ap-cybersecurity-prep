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
    k, left, right, known, target = checks.inputs(
        i,
        "k",
        "left",
        "right",
        "known",
        "target",
        task="what is the greater value of x",
        bindings=[
            checks.bound(
                "stem",
                r"For constants a and h, \(f(x)=a(x-h)^2+<<k>>\). If \(f(<<left>>)=<<known>>\) "
                r"and \(f(<<right>>)=<<known>>\), what is the greater value of x for which "
                r"\(f(x)=<<target>>\)?",
            )
        ],
    )
    checks.need((k, left, right, known, target) == (7, 2, 14, 79, 169), "quadratic values changed")
    checks.need(
        set(i["params"]) == {"k", "left", "right", "known", "target"}, "parameter set changed"
    )
    checks.need(
        "h" not in i["params"] and "a" not in i["params"], "derived values exposed as parameters"
    )
    h = Fraction(left + right, 2)
    a = Fraction(known - k, (left - h) ** 2)
    checks.need((h, a) == (8, 2), "derived axis or scale differs")
    roots = (h - 9, h + 9)
    checks.need(roots == (Fraction(-1), Fraction(17)), "target roots differ")
    checks.need(all(a * (x - h) ** 2 + k == target for x in roots), "root substitution fails")
    checks.need(
        a * (left - h) ** 2 + k == known and a * (right - h) ** 2 + k == known, "given values fail"
    )
    opts = checks.numeric_options(i)
    checks.need(
        opts == {"A": Fraction(-1), "B": Fraction(9), "C": Fraction(14), "D": Fraction(17)},
        "options changed",
    )
    checks.keyed(i, [letter for letter, value in opts.items() if value == max(roots)])
    wrong = {
        "selects-smaller-preimage": roots[0],
        "omits-horizontal-shift": Fraction(9),
        "reuses-known-input": Fraction(14),
    }
    for d in i["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "axis x=8; a=2; target roots −1 and 17",
        ["symmetry from equal function values", "quadratic inversion"],
    )


def q14(i: dict[str, Any] | None = None) -> dict[str, Any]:
    i = checks.load("sat-5-m2-upper-q14") if i is None else i
    left, right = checks.inputs(
        i,
        "left",
        "right",
        task="What is the value of cosine A?",
        bindings=[
            checks.bound(
                "stem",
                "In right triangle ABC, angle C is a right angle. The altitude CD meets "
                "hypotenuse AB at D. The figure shows AD = <<left>> units and DB = <<right>> "
                "units. What is the value of cosine A?",
            ),
            checks.bound("figure", "Right triangle altitude", "title"),
            checks.bound("figure", "4", "segments.ad.label"),
            checks.bound("figure", "9", "segments.db.label"),
        ],
    )
    checks.need((left, right) == (4, 9), "hypotenuse segments changed")
    spec = checks.load_yaml(BASE / i["figure"]["spec"])
    svg = (BASE / i["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG disagrees with figure spec")
    checks.need(
        spec["segments"]
        == [
            {"from": "A", "to": "D", "label": "4"},
            {"from": "D", "to": "B", "label": "9"},
            {"from": "C", "to": "A"},
            {"from": "C", "to": "B"},
            {"from": "C", "to": "D"},
        ],
        "figure segments changed",
    )
    hyp = left + right
    adjacent_sq, opposite_sq, altitude_sq = hyp * left, hyp * right, left * right
    checks.need(
        (hyp, adjacent_sq, opposite_sq, altitude_sq) == (13, 52, 117, 36),
        "projection calculations differ",
    )
    opts = i["options"]
    checks.need(
        opts == {"A": "3√13/13", "B": "4/13", "C": "2√13/13", "D": "6/13"}, "options changed"
    )
    checks.keyed(i, ["C"])
    wrong = {
        "uses-opposite-leg": "3√13/13",
        "uses-projection-as-leg": "4/13",
        "uses-altitude-as-adjacent-leg": "6/13",
    }
    for d in i["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "structural",
        "AB=13; AC²=52; cos A=2√13/13",
        ["altitude projection theorem", "cosine definition"],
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
    # Addition determines a; subtraction derives the coordinate difference.
    checks.need(ay == bx and total != 0, "symmetric coefficients or nonzero sum changed")
    a = Fraction(r1 + r2, total) - ay
    checks.need(a != ay, "coordinate difference coefficient is zero")
    difference = Fraction(r1 - r2, a - ay)
    x, y = Fraction(total + difference, 2), Fraction(total - difference, 2)
    product = x * y
    checks.need(a == 3 and (x, y) == (7, 1), "sum/difference solution differs")
    checks.need(
        a * x + ay * y == r1 and bx * x + a * y == r2 and product == 7, "substitution/product fails"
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
        checks.entry_checks(i, [product]),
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
        i["task"]
        == (
            r"If \(k\) is replaced by \(k-25\), what is the greater solution "
            r"of the resulting equation?"
        ),
        "task changed",
    )
    # Tangency fixes k=16; shifting by 25 makes the difference equal 9.
    vertex = shift + slope / 2

    def difference(x: Fraction) -> Fraction:
        return (x - shift) ** power - slope * x - intercept

    k = -difference(vertex)
    level = subtract - k
    roots = (vertex - 5, vertex + 5)
    checks.need(
        (vertex, k, level) == (8, 16, 9) and all(difference(x) == level for x in roots),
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
        "uses-midpoint-of-roots": vertex,
        "reports-tangent-ordinate": slope * vertex + intercept,
    }
    for d in i["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    path = i["calculator_path"]
    checks.need(
        path[0]["expr"] == "(x-7)^2-2*x-1" and path[1]["expr"] == "9",
        "difference graph/level changed",
    )
    checks.need(f"({vertex}, {-k})" in path[0]["reads"], "tangent readout differs")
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
        (q13, 13, "target"),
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
