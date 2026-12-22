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
                    r"Use a graphing calculator to graph \(y=(x-<<shift>>)^{<<power>>}\) and "
                    r"\(y=<<slope>>x+<<intercept>>\). "
                    "At which positive x-coordinate do the graphs cross?"
                ),
            ),
            checks.bound("path", "(x-<<shift>>)^<<power>>"),
            checks.bound("path", "<<slope>>*x+<<intercept>>"),
        ],
    )
    # Solve the plotted equality, then verify both intersections by substitution.
    # x^2 - 4x - 2.25 = 0, so the roots are -0.5 and 4.5.
    roots = (Fraction(-1, 2), Fraction(9, 2))
    checks.need(
        all((x - shift) ** power == slope * x + intercept for x in roots),
        "intersection substitution differs",
    )
    checks.need(roots[0] < 0 < roots[1], "intersection signs differ")
    opts = checks.numeric_options(item)
    checks.need(list(opts.values()) == sorted(opts.values()), "numeric options are not increasing")
    checks.keyed(item, [k for k, v in opts.items() if v == roots[1]])
    wrong = {
        "selects-negative-intersection": roots[0],
        "selects-nonintersection": Fraction(1),
        "graph-reading-error": Fraction(13, 4),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need(
        [p["expr"] for p in item["calculator_path"]] == ["(x-1)^2", "2*x+3.25"],
        "graph paths differ",
    )
    checks.need("include y=13" in item["calculator_path"][1]["reads"], "view expansion missing")
    checks.need(
        (1 - shift) ** power == 0 and slope + intercept == Fraction(21, 4),
        "vertex distractor differs",
    )
    checks.need(
        (Fraction(13, 4) - shift) ** power == Fraction(81, 16)
        and slope * Fraction(13, 4) + intercept == Fraction(39, 4),
        "y-intercept distractor differs",
    )
    return checks.record(
        "exact",
        f"graph crossing x-values {roots}; positive crossing {roots[1]}",
        ["solve equal plotted expressions", "verify both intersections", "expand view to y=13"],
        [roots[1]],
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
