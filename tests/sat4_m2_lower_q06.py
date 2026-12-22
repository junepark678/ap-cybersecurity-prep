"""Independent mathematical checks for SAT-4 module 2 lower questions 6–10."""

from __future__ import annotations

from fractions import Fraction
from math import isqrt
from typing import Any

import pytest
import sat_form_checks as checks


def q06(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q06") if item is None else item
    amount_a, drain_a, amount_b, gain_b = checks.inputs(
        item,
        "amount_a",
        "drain_a",
        "amount_b",
        "gain_b",
        task=(
            "Which inequality represents the amount in Tank A being less than the amount "
            "in Tank B after x minutes?"
        ),
        bindings=[
            checks.bound(
                "stem",
                "Tank A contains <<amount_a>> liters and drains <<drain_a>> liters per minute. "
                "Tank B contains <<amount_b>> liters and gains <<gain_b>> liters per minute. "
                "Which inequality represents the amount in Tank A being less than the amount "
                "in Tank B after x minutes?",
            )
        ],
    )
    def left(x: int) -> int:
        return amount_a - drain_a * x

    def right(x: int) -> int:
        return amount_b + gain_b * x

    correct = f"{amount_a} - {drain_a}x < {amount_b} + {gain_b}x"
    checks.need(left(9) == right(9), "equality boundary differs")
    checks.need(left(8) > right(8) and left(10) < right(10), "comparison direction differs")
    checks.keyed(item, [letter for letter, text in item["options"].items() if text == correct])
    wrong = {
        "reverses-drain-rate": f"{amount_a} + {drain_a}x < {amount_b} + {gain_b}x",
        "includes-equality": f"{amount_a} - {drain_a}x ≤ {amount_b} + {gain_b}x",
        "reverses-inequality": f"{amount_a} - {drain_a}x > {amount_b} + {gain_b}x",
    }
    for d in item["distractors"]:
        checks.need(
            item["options"][d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}"
        )
    return checks.record(
        "exact",
        f"{amount_a}-{drain_a}x<{amount_b}+{gain_b}x",
        [
            "translate decreasing quantity",
            "translate increasing quantity",
            "preserve strict comparison",
        ],
        [9],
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
        area == 33 and sum(length for _ in range(int(width))) == area, "area methods differ"
    )
    opts = checks.numeric_options(item)
    checks.need(list(opts.values()) == sorted(opts.values()), "numeric options are not increasing")
    checks.keyed(item, [k for k, v in opts.items() if v == area])
    wrong = {
        "copies-width": Fraction(width),
        "extra-width-unit": length * (width + 1),
        "increases-both-side-lengths": (length + 1) * (width + 1),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need("3(10)+3(1)=30+3=33" in item["rationale"][0]["text"], "width split is not shown")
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
        task="At which positive x-coordinate do the graphs cross?",
        bindings=[
            checks.bound(
                "stem",
                (
                    r"The graphs of \(y=(x-<<shift>>)^{<<power>>}\) and "
                    r"\(y=<<slope>>x+<<intercept>>\) are shown on a graphing calculator. "
                    "At which positive x-coordinate do the graphs cross?"
                ),
            ),
            checks.bound("path", "(x-<<shift>>)^<<power>>"),
            checks.bound("path", "<<slope>>*x+<<intercept>>"),
        ],
    )
    # Read both crossing inputs from the graph, then check plotted y-values.
    roots = (Fraction(8), Fraction(-3))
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
    checks.need((6 - shift) ** power == 16 and slope * 6 + intercept == 34, "x=6 mismatch differs")
    return checks.record(
        "exact",
        f"graph crossing x-values {roots}; positive crossing {roots[0]}",
        ["read crossing from plotted curves", "check both y-values at readout"],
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
