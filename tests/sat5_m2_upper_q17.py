"""Independent mathematical checks for SAT-5 module 2 upper questions 17–22."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from math import isqrt
from typing import Any

import pytest
import sat_form_checks as checks


def _base(n: int) -> dict[str, Any]:
    return checks.load(f"sat-5-m2-upper-q{n}")


def q17(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = _base(17) if item is None else item
    ln, ld, a, off, den, upper = checks.inputs(
        item,
        "lower_num",
        "lower_den",
        "coef",
        "offset",
        "den",
        "upper",
        task="How many integer values satisfy",
        bindings=[
            checks.bound(
                "stem",
                r"How many integer values satisfy \(-\frac{<<lower_num>>}{<<lower_den>>}<\frac{<<coef>>x-<<offset>>}{<<den>>}\leq <<upper>>\)?",  # noqa: E501
            )
        ],
    )
    checks.need(item["slot"]["calculator_use"] == "none", "calculator policy changed")
    lo, hi = (1 - den * ln / ld) / a, (den * upper + off) / a
    ans = hi.numerator // hi.denominator - (lo.numerator // lo.denominator)
    checks.need((lo, hi, ans) == (Fraction(-23, 6), Fraction(46, 3), 19), "integer bounds disagree")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == ans])
    wrong = {
        "omits-negative-solutions": max(0, hi.numerator // hi.denominator + 1),
        "floors-and-includes-lower-bound": ans + 1,
        "omits-inclusive-count": ans - 1,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], "unreproduced distractor")
    return checks.record(
        "exact",
        "−23/6<x≤46/3; integers −3…15: 19",
        ["isolate x and count", "check endpoint integers"],
        [Fraction(ans)],
    )


def q18(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = _base(18) if item is None else item
    c, d, e, f, g, h = checks.inputs(
        item,
        "c",
        "d",
        "e",
        "f",
        "g",
        "h",
        task="What is the value of 2a+3b?",
        bindings=[
            checks.bound(
                "stem",
                "The identity (x+a)(x−<<c>>)+(bx+<<d>>)(x+<<e>>)="
                "<<f>>x²+<<g>>x−<<h>> holds for every value of x, where a and b are constants. "
                "What is the value of 2a+3b?",
            )
        ],
    )
    # Infer the two unknown constants from the displayed identity.
    inferred_b = f - 1
    inferred_a = (d * e + h) / c
    quad = 1 + inferred_b
    linear = inferred_a - c + inferred_b * e + d
    const = -inferred_a * c + d * e
    ans = 2 * inferred_a + 3 * inferred_b
    checks.need(
        (quad, linear, const, inferred_a, inferred_b, ans) == (4, 13, -7, 5, 3, 19),
        "coefficient identity disagrees",
    )
    checks.need(linear == g, "linear coefficient does not confirm the identity")
    key = checks.entry_checks(item, [ans])
    wrong = {
        "reverses-constant-sign": Fraction(5),
        "omits-b-factor-in-linear-coefficient": Fraction(31),
        "uses-leading-coefficient-as-b": Fraction(22),
    }
    for dstr in item["distractors"]:
        checks.need(Fraction(dstr["value"]) == wrong[dstr["error"]], "unreproduced distractor")
    return checks.record(
        "exact",
        "x² and constant matches give b=3, a=5; then 2a+3b=19",
        ["expand and match coefficients", "solve leading and constant coefficient equations"],
        key,
    )


def q19(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = _base(19) if item is None else item
    vals = checks.inputs(
        item,
        "v1",
        "n1",
        "v2",
        "n2",
        "v3",
        "n3",
        "high",
        "n4",
        "corrected",
        task="Using the corrected data, what is the mean measurement value?",
        bindings=[
            checks.bound(
                "stem",
                "A technician records the number of measurements at each listed value. One measurement listed as <<high>> was later found to be <<corrected>>. The table shows the original counts.",  # noqa: E501
                "0",
            ),
            checks.bound("stem", "Measurement value", "1.columns.0"),
            checks.bound("stem", "Number of measurements", "1.columns.1"),
            *[
                checks.bound("stem", f"<<{name}>>", f"1.rows.{row}.{col}")
                for row, pair in enumerate(
                    (("v1", "n1"), ("v2", "n2"), ("v3", "n3"), ("high", "n4"))
                )
                for col, name in enumerate(pair)
            ],
        ],
    )
    v1, n1, v2, n2, v3, n3, high, n4, corr = vals
    total = n1 + n2 + n3 + n4
    weighted = v1 * n1 + v2 * n2 + v3 * n3 + high * n4
    ans = (weighted - high + corr) / total
    checks.need(
        (total, weighted, ans, (weighted - high + corr) / total)
        == (12, 189, Fraction(61, 4), Fraction(61, 4)),
        "weighted mean disagrees",
    )
    key = checks.entry_checks(item, [ans])
    wrong = {
        "ignores-correction": Fraction(63, 4),
        "unweighted-value-mean": 15,
        "applies-correction-twice": Fraction(59, 4),
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], "unreproduced distractor")
    return checks.record(
        "exact",
        "(189−23+17)/12=15.25",
        ["correct weighted total", "adjust original mean by −6/12"],
        key,
    )


def q20(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = _base(20) if item is None else item
    h, k, x, y = checks.inputs(
        item,
        "h",
        "k",
        "x",
        "y",
        task="What is the equation of the circle?",
        bindings=[
            checks.bound(
                "stem",
                r"A circle has center \((<<h>>,<<k>>)\) and passes through \((<<x>>,<<y>>)\). What is the equation of the circle?",  # noqa: E501
            )
        ],
    )
    r2 = (x - h) ** 2 + (y - k) ** 2
    checks.need((r2, (x - h) ** 2 + (y - k) ** 2) == (61, 61), "squared radius disagrees")
    checks.need(item["options"]["B"] == "(x+2)^2+(y-3)^2=61", "keyed equation changed")
    checks.keyed(
        item, [letter for letter, opt in item["options"].items() if opt == "(x+2)^2+(y-3)^2=61"]
    )
    wrong = {
        "reverses-horizontal-center": "(x-2)^2+(y-3)^2=61",
        "adds-coordinate-differences": "(x+2)^2+(y-3)^2=11",
        "squares-sum": "(x+2)^2+(y-3)^2=121",
    }
    for d in item["distractors"]:
        checks.need(item["options"][d["option"]] == wrong[d["error"]], "unreproduced distractor")
    return checks.record(
        "exact",
        "r²=6²+5²=61; substitution gives 36+25",
        ["distance formula", "substitute point in circle"],
        [r2],
    )


def q21(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = _base(21) if item is None else item
    a, b, d, m, g, old, new = checks.inputs(
        item,
        "a",
        "b",
        "d",
        "m",
        "given",
        "old_c",
        "new_c",
        task="what is the solution to the equation?",
        bindings=[
            checks.bound(
                "stem",
                r"For the equation \(k(<<a>>x−<<b>>)+<<d>>=<<m>>x+c\), where \(k\) is a constant, the solution is \(x=<<given>>\) when \(c=<<old_c>>\). If \(c=<<new_c>>\), what is the solution to the equation?",  # noqa: E501
            )
        ],
    )
    k = Fraction(m * g + old - d, a * g - b)
    ans = (k * b - d + new) / (k * a - m)
    checks.need(
        (k, ans, (k * a * ans - k * b + d), (m * ans + new)) == (5, -2, -42, -42),
        "hidden multiplier or new solution disagrees",
    )
    checks.need(
        (m * g + old - d) / (a * g - b) == k and (m * g + old - d + 1) / (a * g - b) != k,
        "given condition is not needed to identify multiplier",
    )
    opts = {
        label: Fraction(checks.bc_items.plain_option(v)) for label, v in item["options"].items()
    }
    checks.keyed(item, [label for label, v in opts.items() if v == ans])
    wrong = {
        "omits-added-constant": Fraction(-3, 2),
        "reuses-old-solution": 4,
        "reverses-constant-sign": Fraction(28, 3),
    }
    for dstr in item["distractors"]:
        checks.need(opts[dstr["option"]] == wrong[dstr["error"]], "unreproduced distractor")
    return checks.record(
        "exact",
        "known solution gives k=5; changed equation gives x=−2",
        ["infer then isolate", "substitute in both conditions"],
        [ans],
    )


def q22(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = _base(22) if item is None else item
    x1, y1, x3, y3, t = checks.inputs(
        item,
        "x_one",
        "y_one",
        "x_three",
        "y_three",
        "x_target",
        task="what value does the function have",
        bindings=[
            checks.bound(
                "stem",
                r"A function is defined by \(f(x)=a b^x\), where \(a\) and \(b\) are positive constants. If \(f(<<x_one>>)=<<y_one>>\) and \(f(<<x_three>>)=<<y_three>>\), what value does the function have at \(x=<<x_target>>\)?",  # noqa: E501
            )
        ],
    )
    ratio = y3 / y1
    b = Fraction(isqrt(int(ratio)))
    a = y1 / b**x1
    ans = a * b**t
    gm = Fraction(isqrt(int(y1 * y3)))
    checks.need((ratio, b, a, ans, gm) == (25, 5, 4, 20, 20), "exponential evaluations disagree")
    opts = checks.numeric_options(item)
    checks.keyed(item, [label for label, v in opts.items() if v == ans])
    wrong = {
        "reports-growth-factor": 5,
        "arithmetic-midpoint": 52,
        "copies-second-endpoint": 100,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], "unreproduced distractor")
    checks.need((x1, x3, y1, y3) != (x1, x3, y1, y1), "second function value is unnecessary")
    return checks.record(
        "exact",
        "b²=100/4=25, so b=5 and a=4; f(1)=20=√(4·100)",
        ["solve a,b then evaluate", "geometric mean of endpoint values"],
        [ans],
    )


def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-5-m2-upper-q{n}": fn()
        for n, fn in ((17, q17), (18, q18), (19, q19), (20, q20), (21, q21), (22, q22))
    }


def test_real_items() -> None:
    assert len(records()) == 6


@pytest.mark.parametrize("fn,n", [(q17, 17), (q18, 18), (q19, 19), (q20, 20), (q21, 21), (q22, 22)])
def test_changed_key_rejected(fn: Any, n: int) -> None:
    item = deepcopy(_base(n))
    item["key"] = ["0"] if isinstance(item["key"], list) else ("A" if item["key"] != "A" else "B")
    with pytest.raises(checks.CheckFailure):
        fn(item)


@pytest.mark.parametrize(
    "fn,n,param",
    [
        (q17, 17, "coef"),
        (q18, 18, "c"),
        (q19, 19, "n4"),
        (q20, 20, "x"),
        (q21, 21, "new_c"),
        (q22, 22, "y_three"),
    ],
)
def test_changed_param_rejected(fn: Any, n: int, param: str) -> None:
    item = deepcopy(_base(n))
    item["params"][param] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
