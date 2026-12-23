"""Independent exact checks for SAT-5 module 1 questions 11–16."""

from __future__ import annotations

from fractions import Fraction
from math import isqrt
from typing import Any

import pytest
import sat_form_checks as checks
from apcy.versioned import numeric_entry_matches


def q11(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q11") if item is None else item
    a, b, c, d = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        task="Which expression is equivalent to (2x + 7)² − 3(x + 1)² for all values of x?",
        bindings=[
            checks.bound(
                "stem",
                "Which expression is equivalent to (<<a>>x + <<b>>)² − "
                "<<c>>(x + <<d>>)² for all values of x?",
            )
        ],
    )
    value = a * a - c  # coefficient of x²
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
    opp, adj = checks.inputs(
        item,
        "opp",
        "adj",
        task="What is the sine of the angle?",
        bindings=[
            checks.bound(
                "stem",
                "In a right triangle, the tangent of an acute angle is <<opp>>/<<adj>>. "
                "What is the sine of the angle?",
            )
        ],
    )
    hyp = isqrt(int(opp * opp + adj * adj))
    value = Fraction(opp, hyp)
    checks.need(hyp == 65 and value == Fraction(16, 65), "tangent triangle and sine disagree")
    checks.entry_checks(item, [value])
    checks.need(numeric_entry_matches(".2462", item["key"]), "rounded decimal should be accepted")
    checks.need(numeric_entry_matches("0.246", item["key"]), "truncated decimal should be accepted")
    wrong = {
        "uses-adjacent-as-hypotenuse": Fraction(16, 63),
        "uses-adjacent-as-opposite": Fraction(63, 65),
        "reverses-sine-ratio": Fraction(65, 16),
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "tan θ=16/63 gives legs 16,63 and hypotenuse 65; sin θ=16/65",
        ["Pythagorean theorem then sine ratio", "16-63-65 identity and ratio"],
        [value],
    )


def q13(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q13") if item is None else item
    a, b, c, d = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        task=r"What is the value of \(x-2y\)?",
        bindings=[
            checks.bound(
                "stem",
                (
                    r"Solve the system \(y=<<a>>x+<<b>>\) and "
                    r"\(<<c>>x+y=<<d>>\). What is the value of \(x-2y\)?"
                ),
            )
        ],
    )
    x = Fraction(d - b, a + c)
    y = a * x + b
    target = x - 2 * y
    checks.need((x, y, target) == (4, 9, -14), "system or requested expression changed")
    checks.need(c * x + y == d, "substitution into second equation fails")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == target])
    wrong = {
        "copies-equation-constant": d,
        "reports-x-only": x,
        "reverses-expression-order": 2 * y - x,
    }
    for d0 in item["distractors"]:
        checks.need(opts[d0["option"]] == wrong[d0["error"]], f"unreproduced {d0['error']}")
    return checks.record(
        "exact",
        "y=2x+1, 3x+y=21 gives (4,9), target −14",
        ["substitution", "evaluate requested expression"],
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
    a, p, base, minimum, power = checks.inputs(
        item,
        "a",
        "p",
        "base",
        "minimum",
        "power",
        task=r"If the minimum value of \(g\) is 9, what is the value of \(c\)?",
        bindings=[
            checks.bound(
                "stem",
                (
                    r"The function \(g\) is defined by "
                    r"\(g(x)=<<a>>(x−<<p>>)^<<power>>+(<<base>>)+c\). "
                    r"If the minimum value of \(g\) is <<minimum>>, "
                    r"what is the value of \(c\)?"
                ),
            )
        ],
    )
    shift = minimum - base
    checks.need(
        a > 0 and power == 2 and shift == 13 and a * 0**power + base + shift == minimum,
        "constant shift changed",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == shift])
    wrong = {
        "uses-constant-magnitude": abs(base),
        "reverses-adjustment": base - minimum,
        "adds-target-and-shift": minimum + shift,
    }
    for d0 in item["distractors"]:
        checks.need(opts[d0["option"]] == wrong[d0["error"]], f"unreproduced {d0['error']}")
    return checks.record(
        "exact",
        "Minimum 0 of the square gives −4+c=9, so c=13",
        ["use vertex form minimum", "solve the constant equation"],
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
                r"A linear calibration rule \(f\) gives output \(<<out_a>>\) when input "
                r"is \(<<in_a>>\), and output \(<<out_b>>\) when input is \(<<in_b>>\). "
                r"A later process requires an output of \(<<target>>\). "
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
        (q13, "sat-5-m1-q13", "d"),
        (q14, "sat-5-m1-q14", "reg_total"),
        (q15, "sat-5-m1-q15", "minimum"),
        (q16, "sat-5-m1-q16", "target"),
    ],
)
def test_changed_param_is_rejected(fn: Any, item_id: str, param: str) -> None:
    item = checks.load(item_id)
    item["params"][param] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
