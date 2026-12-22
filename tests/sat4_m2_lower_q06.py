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
                (
                    "A rectangular panel has a length of <<length>> cm "
                    "and a width of <<width>> cm. "
                    "What is its area, in square centimeters?"
                ),
            ),
            checks.bound("path", "<<length>>*<<width>>"),
        ],
    )
    area = length * width
    checks.need(
        area == 11 and sum(length for _ in range(int(width))) == area, "area methods differ"
    )
    opts = checks.numeric_options(item)
    checks.need(list(opts.values()) == sorted(opts.values()), "numeric options are not increasing")
    checks.keyed(item, [k for k, v in opts.items() if v == area])
    wrong = {
        "treats-side-as-zero-width": Fraction(0),
        "adds-side-lengths": length + width,
        "perimeter-extra-boundary-unit": 2 * (length + width) + 1,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need("1(10)+1(1)=10+1=11" in item["rationale"][0]["text"], "width split is not shown")
    checks.need(
        item["calculator_path"][0]["expr"] == f"{length}*{width}", "calculator path differs"
    )
    return checks.record(
        "exact",
        f"{length}×{width}={area}",
        ["multiply side lengths", "sum unit-square rows"],
        [area],
    )


def q10(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q10") if item is None else item
    power, slope, intercept, shift = checks.inputs(
        item,
        "power",
        "slope",
        "intercept",
        "shift",
        task="What is the positive x-coordinate of an intersection?",
        bindings=[
            checks.bound(
                "stem",
                (
                    r"The graphs of \(y=(x-<<shift>>)^{<<power>>}\) and "
                    r"\(y=<<slope>>x+<<intercept>>\) intersect at two points. "
                    "What is the positive x-coordinate of an intersection?"
                ),
            ),
            checks.bound("path", "(x-<<shift>>)^<<power>>"),
            checks.bound("path", "<<slope>>*x+<<intercept>>"),
        ],
    )
    # Solve the equal-y equation and verify both candidate intersections in each function.
    # For these inputs (x-2)^2=x+28 -> x²-5x-24=(x-8)(x+3).
    disc = (2 * shift + slope) ** 2 - 4 * (shift**2 - intercept)
    root = int(disc ** Fraction(1, 2))
    roots = ((2 * shift + slope + root) / 2, (2 * shift + slope - root) / 2)
    checks.need(disc == 121 and roots == (8, -3), "intersection roots differ")
    checks.need(
        (roots[0] - shift) ** power == slope * roots[0] + intercept,
        "positive intersection fails substitution",
    )
    checks.need(
        (roots[1] - shift) ** power == slope * roots[1] + intercept,
        "negative intersection fails substitution",
    )
    opts = checks.numeric_options(item)
    checks.need(list(opts.values()) == sorted(opts.values()), "numeric options are not increasing")
    checks.keyed(item, [k for k, v in opts.items() if v == roots[0]])
    wrong = {
        "selects-negative-intersection": roots[1],
        "drops-intercept-selects-smaller-positive-root": Fraction(1),
        "graph-reading-error": roots[0] - 2,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need(
        [p["expr"] for p in item["calculator_path"]] == ["(x-2)^2", "1*x+28"], "graph paths differ"
    )
    return checks.record(
        "exact",
        f"intersection x-values {roots}",
        ["solve factored equal-y equation", "substitute both roots in both functions"],
        [roots[0]],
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
