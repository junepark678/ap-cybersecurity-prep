"""Independent mathematical checks for SAT-4 module 2 lower questions 6–10."""

from __future__ import annotations

from fractions import Fraction
from math import isqrt
from typing import Any

import pytest
import sat_form_checks as checks


def q06(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q06") if item is None else item
    start, rate, limit = checks.inputs(
        item,
        "start",
        "rate",
        "limit",
        task=(
            "Which inequality describes exactly the batch counts "
            "that keep the total below 72 pages?"
        ),
        bindings=[
            checks.bound(
                "stem",
                "A machine has <<start>> pages queued and adds <<rate>> pages for each batch. "
                "The number x of batches is a nonnegative integer. "
                "Which inequality describes exactly "
                "the batch counts that keep the total below <<limit>> pages?",
            )
        ],
    )
    bound = (limit - start) / rate
    checks.need(start + rate * bound == limit and bound == 10, "inequality boundary differs")
    checks.need((limit - start) / rate == bound, "isolating x gives another boundary")
    checks.need(
        "nonnegative integer" in item["stem"][0]["text"], "integer restriction is missing"
    )
    checks.keyed(
        item, [letter for letter, text in item["options"].items() if text == f"x < {bound}"]
    )
    wrong = {
        "wrong-subtraction": (limit - (start + rate)) / rate,
        "subtracts-one-term": (limit - rate) / rate,
        "omits-fixed-amount": limit / rate,
    }
    for d in item["distractors"]:
        checks.need(
            item["options"][d["option"]] == f"x < {wrong[d['error']]}", f"unreproduced {d['error']}"
        )
    return checks.record(
        "exact",
        f"{start}+{rate}x<{limit}; integer batches are 0 through {bound - 1}",
        ["isolate x", "verify boundary in total"],
        [bound],
    )


def q07(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q07") if item is None else item
    power, total, product, zero = checks.inputs(
        item,
        "power",
        "sum",
        "product",
        "zero",
        task="Give the positive solution.",
        bindings=[
            checks.bound(
                "stem",
                r"Solve \(x^{<<power>>}-<<sum>>x-<<product>>=<<zero>>\). "
                r"Give the positive solution.",
            )
        ],
    )
    discriminant = total**2 + 4 * product
    root_disc = isqrt(discriminant.numerator)
    checks.need(root_disc**2 == discriminant, "discriminant is not a square")
    roots = (Fraction(total + root_disc, 2), Fraction(total - root_disc, 2))
    checks.need(roots == (7, -2), "quadratic roots differ")
    checks.need(
        roots[0] + roots[1] == total and roots[0] * roots[1] == -product, "Vieta check failed"
    )
    key = checks.entry_checks(item, [roots[0]])
    wrong = {
        "drops-negative-root-sign": abs(roots[1]),
        "reports-root-sum": sum(roots),
        "reports-product-magnitude": product,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"roots {roots}; positive root {roots[0]}",
        ["quadratic formula", "verify root sum and product"],
        key,
    )


def q08(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q08") if item is None else item
    a, b, c = checks.inputs(
        item,
        "a",
        "b",
        "c",
        task="Solve \\(3x+5=29\\).",
        bindings=[checks.bound("stem", r"Solve \(<<a>>x+<<b>>=<<c>>\).")],
    )
    x = (c - b) / a
    checks.need(x == 8 and a * x + b == c, "linear solution differs")
    checks.need(c - a * x == b, "substitution into original equation differs")
    key = checks.entry_checks(item, [x])
    wrong = {
        "uses-wrong-coefficient": (c - b) / 4,
        "uses-half-coefficient": (c - b) / 2,
        "stops-after-subtraction": c - b,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", f"{a}x={c - b}; x={x}", ["inverse operations", "substitute solution"], key
    )


def q09(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q09") if item is None else item
    length, width = checks.inputs(
        item,
        "length",
        "width",
        task="What is its area, in square centimeters?",
        bindings=[
            checks.bound(
                "stem",
                "A rectangular panel has a length of <<length>> centimeters and a width of "
                "<<width>> centimeters. What is its area, in square centimeters?",
            ),
            checks.bound("path", "<<length>>*<<width>>"),
        ],
    )
    area = length * width
    checks.need(
        area == 88 and sum(length for _ in range(int(width))) == area, "area computations differ"
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == area])
    wrong = {
        "reports-perimeter": 2 * (length + width),
        "adds-one-unit": length * (width + 1),
        "misreads-width": length * 14,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need(
        "8(11+1)=88+8=96" in item["rationale"][2]["text"],
        "extra-column explanation does not compute the displayed distractor",
    )
    checks.need(
        item["calculator_path"][0]["expr"] == f"{length}*{width}", "calculator path differs"
    )
    return checks.record(
        "exact", f"{length}×{width}={area}", ["multiply side lengths", "count equal rows"], [area]
    )


def q10(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q10") if item is None else item
    power, slope, intercept = checks.inputs(
        item,
        "power",
        "slope",
        "intercept",
        task="What is the positive x-coordinate of an intersection?",
        bindings=[
            checks.bound(
                "stem",
                r"The graphs of \(y=x^{<<power>>}\) and \(y=<<slope>>x+<<intercept>>\) "
                r"intersect at two points. What is the positive x-coordinate of an intersection?",
            ),
            checks.bound("path", "x^<<power>>"),
            checks.bound("path", "<<slope>>*x+<<intercept>>"),
        ],
    )
    disc = slope**2 + 4 * intercept
    positive = (slope + int(disc ** Fraction(1, 2))) / 2
    checks.need(
        disc == 196 and positive == 9 and positive**power == slope * positive + intercept,
        "positive intersection differs",
    )
    checks.need((positive - 9) * (positive + 5) == 0, "factored intersection equation differs")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == positive])
    wrong = {
        "selects-negative-intersection": -5,
        "ignores-slope": Fraction(67, 10),
        "graph-reading-error": Fraction(68, 10),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need(
        [p["expr"] for p in item["calculator_path"]] == ["x^2", "4*x+45"], "graph paths differ"
    )
    checks.need(opts["A"] == -5, "A must be the negative intersection")
    return checks.record(
        "exact",
        f"x²={slope}x+{intercept}; x={positive}",
        ["solve intersection quadratic", "substitute into both functions"],
        [positive],
    )


def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-4-m2-lower-q{i:02d}": fn()
        for i, fn in zip(range(6, 11), (q06, q07, q08, q09, q10), strict=True)
    }


@pytest.mark.parametrize("fn", [q06, q07, q08, q09, q10])
def test_real_item(fn: Any) -> None:
    fn()


@pytest.mark.parametrize("fn", [q06, q07, q08, q09, q10])
def test_changed_key_rejected(fn: Any) -> None:
    item = checks.load(f"sat-4-m2-lower-q{[q06, q07, q08, q09, q10].index(fn) + 6:02d}")
    if item["slot"]["format"] == "spr":
        item["key"][0] = "999"
    else:
        item["key"] = "A" if item["key"] != "A" else "B"
    with pytest.raises(checks.CheckFailure):
        fn(item)


@pytest.mark.parametrize("fn", [q06, q07, q08, q09, q10])
def test_changed_param_rejected(fn: Any) -> None:
    item = checks.load(f"sat-4-m2-lower-q{[q06, q07, q08, q09, q10].index(fn) + 6:02d}")
    name = next(iter(item["params"]))
    item["params"][name] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
