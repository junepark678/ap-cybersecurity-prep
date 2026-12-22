"""Independent exact checks for SAT-5 module 1 questions 11–16."""

from __future__ import annotations

from fractions import Fraction
from math import isqrt
from typing import Any

import pytest
import sat_form_checks as checks


def q11(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q11") if item is None else item
    a, b, c, d = checks.inputs(
        item,
        "a", "b", "c", "d",
        task="Which expression is equivalent to (2x + 7)² − 3(x + 1)² for all values of x?",
        bindings=[
            checks.bound(
                "stem",
                "Which expression is equivalent to (<<a>>x + <<b>>)² − "
                "<<c>>(x + <<d>>)² for all values of x?",
            )
        ],
    )
    value = (a * a - c)  # coefficient of x²
    linear = 2 * a * b - 2 * c * d
    constant = b * b - c * d * d
    checks.need((value, linear, constant) == (1, 22, 46), "polynomial expansion disagrees")
    # Direct substitution and expansion structure are both bound to the parameters.
    checks.need((a, b, c, d) == (2, 7, 3, 1), "polynomial parameters changed")
    opts = {k: v.replace(" ", "") for k, v in item["options"].items()}
    checks.keyed(item, [k for k, v in opts.items() if v == "x²+22x+46"])
    wrong = {
        "changes-subtraction-to-addition": "7x²+34x+52",
        "omits-scale-factor": "3x²+26x+48",
        "drops-cross-terms": "x²+46",
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "(2x+7)²−3(x+1)²=x²+22x+46",
        ["expand and distribute the factor 3", "combine like terms"],
    )


def q12(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q12") if item is None else item
    hyp, leg = checks.inputs(
        item,
        "hyp",
        "leg",
        task="what is the value of the tangent of the angle?",
        bindings=[
            checks.bound(
                "stem",
                "A right triangle has a hypotenuse of <<hyp>> units and one leg of "
                "<<leg>> units. For the acute angle opposite the <<leg>>-unit leg, "
                "what is the value of the tangent of the angle? Enter an exact fraction "
                "in the form numerator/denominator.",
            )
        ],
    )
    square = hyp * hyp - leg * leg
    adjacent = Fraction(isqrt(square.numerator))
    checks.need(
        hyp * hyp - leg * leg == adjacent * adjacent and adjacent > 0,
        "Pythagorean side calculation changed",
    )
    value = leg / adjacent
    checks.need(
        value == Fraction(28, 45) and leg * leg + adjacent * adjacent == hyp * hyp,
        "tangent and side check disagree",
    )
    checks.entry_checks(item, [value])
    wrong = {
        "uses-hypotenuse-as-adjacent": leg / hyp,
        "reverses-tangent-ratio": adjacent / leg,
        "uses-adjacent-over-hypotenuse": adjacent / hyp,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "53²−28²=45²; tan θ=28/45",
        ["Pythagorean theorem then tangent ratio", "28-45-53 identity and ratio"],
        [value],
    )


def q13(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q13") if item is None else item
    a, b, c, d, e = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "e",
        task="What is the value of \\(x\\)?",
        bindings=[
            checks.bound(
                "stem",
                "Solve the system \\(<<a>>x+<<b>>y=<<c>>\\) and "
                "\\(x-<<d>>y=<<e>>\\). What is the value of \\(x\\)?",
            )
        ],
    )
    x = (c + e) / (a + 1)
    checks.need(
        x == -5 and a * x + b * 11 == c and x - d * 11 == e, "elimination/substitution fails"
    )
    checks.need(
        (c - b * 11) / a == x and (e + d * 11) == x, "solving each equation gives different x"
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == x])
    wrong = {
        "copies-right-side": c,
        "subtracts-right-sides": (c - e) / (a + 1),
        "reports-eliminated-variable": Fraction(11),
    }
    for d0 in item["distractors"]:
        checks.need(opts[d0["option"]] == wrong[d0["error"]], f"unreproduced {d0['error']}")
    return checks.record(
        "exact", "Adding equations gives 4x=−20", ["eliminate y", "solve each equation via y=11"]
    )


def q14(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q14") if item is None else item
    rc, ri, rt, nc, ni, nt, ct, it, at = checks.inputs(
        item,
        "reg_complete",
        "reg_incomplete",
        "reg_total",
        "nonreg_complete",
        "nonreg_incomplete",
        "nonreg_total",
        "complete_total",
        "incomplete_total",
        "all_total",
        task="What is the probability that a participant who registered for the "
        "workshop completed it? Give your answer as a fraction.",
        bindings=[
            checks.bound("stem", v, loc)
            for loc, v in [
                ("2.columns.0", "Registration"),
                ("2.columns.1", "Completed"),
                ("2.columns.2", "Did not complete"),
                ("2.columns.3", "Total"),
                ("2.rows.0.0", "Registered"),
                ("2.rows.0.1", "<<reg_complete>>"),
                ("2.rows.0.2", "<<reg_incomplete>>"),
                ("2.rows.0.3", "<<reg_total>>"),
                ("2.rows.1.0", "Not registered"),
                ("2.rows.1.1", "<<nonreg_complete>>"),
                ("2.rows.1.2", "<<nonreg_incomplete>>"),
                ("2.rows.1.3", "<<nonreg_total>>"),
                ("2.rows.2.0", "Total"),
                ("2.rows.2.1", "<<complete_total>>"),
                ("2.rows.2.2", "<<incomplete_total>>"),
                ("2.rows.2.3", "<<all_total>>"),
            ]
        ],
    )
    checks.need(
        rc + ri == rt
        and nc + ni == nt
        and rc + nc == ct
        and ri + ni == it
        and rt + nt == at
        and ct + it == at,
        "table totals disagree",
    )
    p = Fraction(rc, rt)
    checks.need(
        p == Fraction(19, 40) and 1 - Fraction(ri, rt) == p,
        "conditional probability methods disagree",
    )
    opts = {k: Fraction(v) for k, v in item["options"].items()}
    checks.keyed(item, [k for k, v in opts.items() if v == p])
    wrong = {
        "uses-whole-group-denominator": Fraction(rc, at),
        "conditions-on-not-registered": Fraction(nc, nt),
        "counts-registered-noncompletion": Fraction(ri, rt),
    }
    for d0 in item["distractors"]:
        checks.need(opts[d0["option"]] == wrong[d0["error"]], f"unreproduced {d0['error']}")
    table = item["stem"][2]
    checks.need(
        "19" in table["alt"]
        and "21" in table["alt"]
        and "40" in table["alt"]
        and "90" in table["alt"]
        and all(str(value) in table["alt"] for value in (16, 34, 50, 35, 55)),
        "table accessible description omits key cells",
    )
    return checks.record(
        "structural",
        "Registered: 19 completions among 40",
        ["conditional row ratio", "one minus row noncompletion"],
    )


def q15(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q15") if item is None else item
    a, p, b, c, n = checks.inputs(
        item,
        "a",
        "power",
        "b",
        "c",
        "input",
        task="What is the product",
        bindings=[
            checks.bound(
                "stem",
                "The function \\(g\\) is defined by "
                "\\(g(x)=<<a>>x^<<power>>-<<b>>x+<<c>>\\). "
                "What is the product of \\(g(<<input>>)\\) and the minimum "
                "value of \\(g\\)?",
            )
        ],
    )
    vertex = b / (2 * a)
    minimum = c - b * b / (4 * a)
    output = a * n * n - b * n + c
    product = minimum * output
    checks.need(
        vertex == 3 and minimum == 4 and output == 16 and product == 64,
        "quadratic calculation disagrees",
    )
    checks.need(
        a * (n - vertex) ** 2 + minimum == output
        and a * vertex * vertex - b * vertex + c == minimum,
        "vertex form and direct evaluation disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == product])
    wrong = {
        "minimum-only": minimum,
        "specified-output-only": output,
        "adjacent-input-output": minimum * (a * (n - 1) ** 2 - b * (n - 1) + c),
    }
    for d0 in item["distractors"]:
        checks.need(opts[d0["option"]] == wrong[d0["error"]], f"unreproduced {d0['error']}")
    return checks.record(
        "exact",
        "g(x)=3(x−3)²+4; 16·4=64",
        ["complete square and evaluate", "vertex formula and substitution"],
    )


def q16(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q16") if item is None else item
    oa, ia, ob, ib, target = checks.inputs(
        item,
        "out_a",
        "in_a",
        "out_b",
        "in_b",
        "target",
        task="What input should be used?",
        bindings=[
            checks.bound(
                "stem",
                "A linear calibration rule (f) gives output (<<out_a>>) when input "
                "is (<<in_a>>), and output (<<out_b>>) when input is (<<in_b>>). "
                "A later process requires an output of (<<target>>). "
                "What input should be used?",
            )
        ],
    )
    slope = (ob - oa) / (ib - ia)
    intercept = oa - slope * ia
    x = (target - intercept) / slope
    checks.need(
        slope == 7 and intercept == -11 and x == 9 and slope * x + intercept == target,
        "calibration solution disagrees",
    )
    checks.need(
        (target - oa) / slope + ia == x and (ob - oa) / (ib - ia) == slope,
        "relative-change calculation disagrees",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == x])
    wrong = {
        "uses-second-output-as-offset": (target - ob) / slope,
        "adds-terms-for-intercept": (target - (oa + slope * ia)) / slope,
        "reports-input-change": (target - oa) / slope,
    }
    for d0 in item["distractors"]:
        checks.need(opts[d0["option"]] == wrong[d0["error"]], f"unreproduced {d0['error']}")
    return checks.record(
        "exact",
        "Slope 7 and intercept −11 give input 9",
        ["derive affine rule and invert", "scale output change from first point"],
    )


def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-5-m1-q{i}": fn()
        for i, fn in zip(range(11, 17), (q11, q12, q13, q14, q15, q16), strict=True)
    }


def test_real_items() -> None:
    assert len(records()) == 6


@pytest.mark.parametrize(
    "fn,item_id",
    [
        (q11, f"sat-5-m1-q{i}")
        for i, fn in zip(range(11, 17), (q11, q12, q13, q14, q15, q16), strict=True)
    ],
)
def test_changed_key_is_rejected(fn: Any, item_id: str) -> None:
    item = checks.load(item_id)
    item["key"] = "A" if item["key"] != "A" else "B"
    with pytest.raises(checks.CheckFailure):
        fn(item)


@pytest.mark.parametrize(
    "fn,item_id,param",
    [
        (q11, "sat-5-m1-q11", "a"),
        (q12, "sat-5-m1-q12", "leg"),
        (q13, "sat-5-m1-q13", "e"),
        (q14, "sat-5-m1-q14", "reg_total"),
        (q15, "sat-5-m1-q15", "c"),
        (q16, "sat-5-m1-q16", "target"),
    ],
)
def test_changed_param_is_rejected(fn: Any, item_id: str, param: str) -> None:
    item = checks.load(item_id)
    item["params"][param] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
