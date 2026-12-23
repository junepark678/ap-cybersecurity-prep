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
        task="What is the area of the circle minus the area of the square?",
        bindings=[
            checks.bound(
                "stem",
                (
                    "A chord of a circle has length <<chord>>. The perpendicular distance "
                    "from the circle’s center to the chord is <<distance>>. A square has the chord "
                    "as one side. What is the area of the circle minus the area of the square?"
                ),
            )
        ],
    )
    half = chord / 2
    radius_sq = half**2 + distance**2
    square_area = chord**2
    answer = f"{radius_sq}\\pi-{square_area}"
    checks.need(half == 5 and radius_sq == 106 and square_area == 100, "area calculations disagree")
    opts = {k: checks.bc_items.plain_option(v).replace(" ", "") for k, v in item["options"].items()}
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "uses-distance-as-radius": f"{distance**2}\\pi-{square_area}",
        "uses-half-chord-as-square-side": f"{radius_sq}\\pi-{half**2}",
        "uses-full-chord-as-triangle-leg": f"{distance**2 + chord**2}\\pi-{square_area}",
    }
    for distractor in item["distractors"]:
        checks.need(
            opts[distractor["option"]] == wrong[distractor["error"]], "unreproduced distractor"
        )
    return checks.record(
        "exact",
        "r²=5²+9²=106; subtract square area 10²",
        ["bisect chord", "subtract square area"],
        None,
    )


def q21(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = _base(21) if item is None else item
    base_a, rate_a, tax_rate, base_b, rate_b = checks.inputs(
        item,
        "base_a",
        "rate_a",
        "tax_rate",
        "base_b",
        "rate_b",
        task="For how many minutes do the plans cost exactly the same?",
        bindings=[
            checks.bound(
                "stem",
                "Plan A charges a base fee of <<base_a>> dollars and "
                "<<rate_a>> dollars per minute. A <<tax_rate>>% tax is added to the entire "
                "Plan A charge. Plan B charges "
                "<<base_b>> dollars and <<rate_b>> dollars per minute, including tax. For how many "
                "minutes do the plans cost exactly the same?",
            )
        ],
    )
    tax_a = 1 + tax_rate / 100
    taxed_base, taxed_rate = tax_a * base_a, tax_a * rate_a
    ans = (base_b - taxed_base) / (taxed_rate - rate_b)
    no_tax = (base_b - base_a) / (rate_a - rate_b)
    minutes_taxed = (base_b - base_a) / (taxed_rate - rate_b)
    base_taxed = (base_b - taxed_base) / (rate_a - rate_b)
    checks.need(
        (taxed_base, taxed_rate, ans)
        == (Fraction(22), Fraction(11, 100), Fraction(225))
        and (no_tax, minutes_taxed, base_taxed)
        == (Fraction(140), Fraction(175), Fraction(180))
        and tax_a * (base_a + rate_a * ans) == base_b + rate_b * ans,
        "equal-cost calculations disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == ans])
    wrong = {
        "omits-tax": Fraction(140),
        "taxes-minutes-only": Fraction(175),
        "taxes-base-only": Fraction(180),
    }
    for distractor in item["distractors"]:
        checks.need(
            opts[distractor["option"]] == wrong[distractor["error"]], "unreproduced distractor"
        )
    return checks.record(
        "exact",
        "22+0.11m=13+0.15m; m=225",
        ["tax full Plan A charge", "solve equal-cost equation"],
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
        (q21, 21, "base_a"),
        (q22, 22, "fone"),
    ],
)
def test_changed_param_rejected(fn: Any, n: int, param: str) -> None:
    item = deepcopy(_base(n))
    item["params"][param] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
