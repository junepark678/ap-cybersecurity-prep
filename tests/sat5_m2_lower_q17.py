"""Independent mathematical checks for SAT-5 module 2 lower questions 17–22."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from typing import Any

import pytest
import sat_form_checks as checks


def _base(n: int) -> dict[str, Any]:
    return checks.load(f"sat-5-m2-lower-q{n}")


def q17(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = _base(17) if item is None else item
    a, b, c, d, e = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "e",
        task="How many integers satisfy the system",
        bindings=[
            checks.bound(
                "stem",
                (
                    r"How many integers satisfy the system "
                    r"\(<<a>>x+<<b>><<<c>>\) and \(x-<<d>>\geq-<<e>>\)?"
                ),
            )
        ],
    )
    checks.need(item["slot"]["calculator_use"] == "none", "calculator policy changed")
    upper = (c - b) / a
    lower = d - e
    first_integer = -((-lower.numerator) // lower.denominator)
    last_integer = -((-upper.numerator) // upper.denominator) - 1
    ans = last_integer - first_integer + 1
    checks.need(
        upper == 4 and lower == -8 and (first_integer, last_integer, ans) == (-8, 3, 12),
        "inequality bounds disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == ans])
    wrong = {
        "excludes-lower-endpoint": ans - 1,
        "includes-strict-upper-bound": ans + 1,
        "counts-nonnegative-only": max(last_integer, 0) + 1,
    }
    for distractor in item["distractors"]:
        checks.need(
            opts[distractor["option"]] == wrong[distractor["error"]], "unreproduced distractor"
        )
    return checks.record(
        "exact",
        "-8≤x<4; integers -8 through 3 give 12",
        ["solve both bounds", "count inclusive integer endpoints"],
        [Fraction(ans)],
    )


def q18(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = _base(18) if item is None else item
    a, b, c, d, e = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "e",
        task=r"What is the value of \(n\)?",
        bindings=[
            checks.bound(
                "stem",
                r"For \(x\ne0\), the expression \(\frac{(x^<<a>>)^<<b>>\cdot x^{-<<c>>}}{(x^<<d>>)^<<e>>}\) is equivalent to \(x^n\). What is the value of \(n\)?",  # noqa: E501
            )
        ],
    )
    numerator = a * b - c
    denominator = d * e
    ans = numerator - denominator
    checks.need(numerator == 7 and denominator == 6 and ans == 1, "exponent laws disagree")
    key = checks.entry_checks(item, [ans])
    wrong = {
        "omits-denominator-exponent": numerator,
        "uses-denominator-exponent": denominator,
        "adds-denominator-exponent": a * b - c + d * e,
    }
    for distractor in item["distractors"]:
        checks.need(
            Fraction(distractor["value"]) == wrong[distractor["error"]], "unreproduced distractor"
        )
    return checks.record(
        "exact", "(3×4−5)−(2×3)=1", ["combine exponent laws", "count net factors of x"], key
    )


def q19(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = _base(19) if item is None else item
    v2, f2, v5, f5, v9, f9, v14, f14 = checks.inputs(
        item,
        "v2",
        "f2",
        "v5",
        "f5",
        "v9",
        "f9",
        "v14",
        "f14",
        task="What was the median number of seedlings that emerged per tray?",
        bindings=[
            checks.bound("stem", "Seedlings emerged", "1.columns.0"),
            checks.bound("stem", "Number of trays", "1.columns.1"),
            checks.bound("stem", "<<v2>>", "1.rows.0.0"),
            checks.bound("stem", "<<f2>>", "1.rows.0.1"),
            checks.bound("stem", "<<v5>>", "1.rows.1.0"),
            checks.bound("stem", "<<f5>>", "1.rows.1.1"),
            checks.bound("stem", "<<v9>>", "1.rows.2.0"),
            checks.bound("stem", "<<f9>>", "1.rows.2.1"),
            checks.bound("stem", "<<v14>>", "1.rows.3.0"),
            checks.bound("stem", "<<f14>>", "1.rows.3.1"),
        ],
    )
    total = f2 + f5 + f9 + f14
    mid1, mid2 = (total + 1) // 2, (total + 2) // 2
    vals = [v2] * int(f2) + [v5] * int(f5) + [v9] * int(f9) + [v14] * int(f14)
    ans = Fraction(vals[int(mid1 - 1)] + vals[int(mid2 - 1)], 2)
    weighted = (v2 * f2 + v5 * f5 + v9 * f9 + v14 * f14) / total
    checks.need(
        total == 10 and (mid1, mid2) == (5, 6) and ans == 7 and weighted == Fraction(69, 10),
        "frequency calculations disagree",
    )
    key = checks.entry_checks(item, [ans])
    wrong = {
        "uses-lower-middle": v5,
        "uses-upper-middle": v9,
        "reports-mean-instead-of-median": weighted,
    }
    for distractor in item["distractors"]:
        checks.need(
            Fraction(distractor["value"]) == wrong[distractor["error"]], "unreproduced distractor"
        )
    return checks.record(
        "exact",
        "ordered positions 5,6 are 5,9; median=7",
        ["locate middle positions", "average central observations"],
        key,
    )


def q20(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = _base(20) if item is None else item
    chord, distance = checks.inputs(
        item,
        "chord",
        "distance",
        task="What is the area of the circle?",
        bindings=[
            checks.bound(
                "stem",
                (
                    "A chord of a circle has length <<chord>>. The perpendicular distance "
                    "from the circle’s center to the chord is <<distance>>. "
                    "What is the area of the circle?"
                ),
            )
        ],
    )
    half = chord / 2
    radius_sq = half**2 + distance**2
    checks.need(
        half == 5 and radius_sq == 106 and radius_sq == 106, "radius calculations disagree"
    )
    opts = {
        k: Fraction(checks.bc_items.plain_option(v).replace(r"\pi", "").strip())
        for k, v in item["options"].items()
    }
    checks.keyed(item, [k for k, v in opts.items() if v == radius_sq])
    wrong = {
        "uses-half-chord-as-radius": half**2,
        "uses-full-chord-as-radius": chord**2,
        "adds-right-triangle-legs": (half + distance) ** 2,
    }
    for distractor in item["distractors"]:
        checks.need(
            opts[distractor["option"]] == wrong[distractor["error"]], "unreproduced distractor"
        )
    return checks.record(
        "exact",
        "r²=5²+9²=106; area=106π",
        ["Pythagorean theorem", "verify chord from radius"],
        [radius_sq],
    )


def q21(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = _base(21) if item is None else item
    a, b, c, d, e, f, g = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "e",
        "f",
        "g",
        task="Solve the equation",
        bindings=[
            checks.bound(
                "stem",
                (
                    r"Solve the equation \(<<a>>(<<b>>x-<<c>>)-<<d>>="
                    r"<<e>>(x+<<f>>)+<<g>>\). What is the value of \(x\)?"
                ),
            )
        ],
    )
    lhs_m, lhs_c = a * b, -a * c - d
    rhs_m, rhs_c = e, e * f + g
    ans = (rhs_c - lhs_c) / (lhs_m - rhs_m)
    check_lhs, check_rhs = a * (b * ans - c) - d, e * (ans + f) + g
    checks.need(ans == 5 and check_lhs == check_rhs == 32, "equation solutions disagree")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == ans])
    wrong = {
        "drops-right-constant": Fraction(13, 4),
        "reverses-left-constant-sign": Fraction(17, 4),
        "partial-distribution-left": Fraction(7, 2),
    }
    for distractor in item["distractors"]:
        checks.need(
            opts[distractor["option"]] == wrong[distractor["error"]], "unreproduced distractor"
        )
    return checks.record(
        "exact",
        "10x−18=2x+22; x=5",
        ["expand and isolate x", "substitute into original equation"],
        [ans],
    )


def q22(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = _base(22) if item is None else item
    power, x1, f1, x2, f2, target = checks.inputs(
        item,
        "power",
        "xone",
        "fone",
        "xtwo",
        "ftwo",
        "target",
        task="f(4)",
        bindings=[
            checks.bound(
                "stem",
                (
                    r"A quadratic function \(f\) has the form \(f(x)=x^{<<power>>}+px+q\), "
                    r"where \(p\) and \(q\) are constants. If \(f(<<xone>>)=<<fone>>\) "
                    r"and \(f(<<xtwo>>)=<<ftwo>>\), what is \(f(<<target>>)\)?"
                ),
            )
        ],
    )
    checks.need(power == 2, "quadratic degree changed")
    p = ((f2 - x2**2) - (f1 - x1**2)) / (x2 - x1)
    q = f1 - x1**2 - p * x1
    ans = target**2 + p * target + q
    checks.need(
        (p, q, ans) == (2, 5, 29)
        and (target**2 + p * target + q) == f2 + (target - x2) * (target + x2 + p),
        "quadratic evaluations disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == ans])
    wrong = {
        "constant-from-output": 30,
        "doubles-constant-at-evaluation": 34,
        "ignores-square-output-change": 41,
    }
    for distractor in item["distractors"]:
        checks.need(
            opts[distractor["option"]] == wrong[distractor["error"]], "unreproduced distractor"
        )
    return checks.record(
        "exact", "p=2,q=5; f(4)=29", ["solve coefficient equations", "evaluate from f(3)"], [ans]
    )


def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-5-m2-lower-q{n}": fn()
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
        (q17, 17, "a"),
        (q18, 18, "a"),
        (q19, 19, "f5"),
        (q20, 20, "chord"),
        (q21, 21, "a"),
        (q22, 22, "fone"),
    ],
)
def test_changed_param_rejected(fn: Any, n: int, param: str) -> None:
    item = deepcopy(_base(n))
    item["params"][param] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
