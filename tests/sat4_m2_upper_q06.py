"""Independent mathematical checks for SAT-4 module 2 upper questions 6–10."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from math import isqrt
from typing import Any

import pytest
import sat_form_checks as checks


def q06(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q06") if item is None else item
    hours, small, large, count = checks.inputs(
        item,
        "hours",
        "small",
        "large",
        "large_count",
        task=(
            "what is the greatest whole number of small kits it can make "
            "while staying within the available time?"
        ),
        bindings=[
            checks.bound(
                "stem",
                "A workshop has <<hours>> hours available for making small and large kits. "
                "Each small kit takes <<small>> hours, and each large kit takes <<large>> hours.",
            ),
            checks.bound(
                "stem",
                "If the workshop makes <<large_count>> large kits, what is the greatest "
                "whole number of small kits it can make while staying within "
                "the available time?",
            ),
        ],
    )
    remaining = hours - large * count
    maximum = remaining // small
    checks.need(remaining == 13 and maximum == 6, "capacity boundary differs")
    checks.need(
        small * maximum <= remaining < small * (maximum + 1), "integer boundary check failed"
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == maximum])
    wrong = {
        "reports-large-kit-count-as-small": large * count,
        "reports-remaining-hours": remaining,
        "subtracts-count-and-unit-time": hours - count - small,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"{hours}-{large}×{count}={remaining}; max={maximum}",
        ["remaining-time division", "check adjacent whole counts"],
        [maximum],
    )


def q07(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q07") if item is None else item
    power, a, b, c = checks.inputs(
        item,
        "power",
        "a",
        "b",
        "c",
        task="positive real number",
        bindings=[
            checks.bound(
                "stem",
                "A positive real number (x) satisfies (x^{<<power>>} + <<a>>x - <<b>> = <<c>>). "
                "What is the value of (x)?",
            )
        ],
    )
    disc = a * a + 4 * (b + c)
    root = isqrt(disc.numerator)
    checks.need(root * root == disc and (root - a) / 2 == 4, "positive quadratic root differs")
    x = (root - a) / 2
    checks.need((x + 7) * (x - 4) == 0 and x > 0, "factor/root verification failed")
    key = checks.entry_checks(item, [x])
    wrong = {
        "selects-negative-root": -(a + root) / 2,
        "reports-square-of-root": x * x,
        "reports-constant": b,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"roots 4,-7; positive root={x}",
        ["factor and select positive", "quadratic formula"],
        key,
    )


def q08(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q08") if item is None else item
    a, b, c, d, e, f, g = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "e",
        "f",
        "g",
        task="satisfies",
        bindings=[
            checks.bound(
                "stem",
                "What value of (x) satisfies (\x0crac{<<a>>x + <<b>>}{<<c>>} - "
                "\x0crac{x - <<d>>}{<<e>>} = \x0crac{x + <<f>>}{<<g>>})?",
            )
        ],
    )
    x = (4 * f - 3 * b - 2 * d) / (3 * a - 6)
    checks.need(
        x == 8 and (a * x + b) / c - (x - d) / e == (x + f) / g, "cleared equation solution differs"
    )
    checks.need((3 * a - 6) * x == 4 * f - 3 * b - 2 * d, "common-denominator derivation differs")
    key = checks.entry_checks(item, [x])
    wrong = {
        "subtracts-coefficient-from-constant": f - a,
        "divides-by-wrong-coefficient": 6,
        "distributes-negative-incorrectly": Fraction(28, 3),
    }
    for distractor in item["distractors"]:
        checks.need(
            Fraction(distractor["value"]) == wrong[distractor["error"]],
            f"unreproduced {distractor['error']}",
        )
    return checks.record(
        "exact",
        f"cleared equation gives x={x}",
        ["clear denominators", "substitute into fractions"],
        key,
    )


def q09(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q09") if item is None else item
    w, h = checks.inputs(
        item,
        "w",
        "h",
        task="area, in square centimeters",
        bindings=[
            checks.bound(
                "stem",
                "A rectangular panel is (<<w>>) centimeters wide and (<<h>>) centimeters long. "
                "What is its area, in square centimeters?",
            ),
            checks.bound("path", "<<w>>*<<h>>"),
        ],
    )
    area = w * h
    checks.need(area == 102 and sum(w for _ in range(int(h))) == area, "area methods disagree")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == area])
    wrong = {
        "adds-side-lengths": w + h,
        "uses-shortened-width": 12 * h,
        "adds-one-to-width": w * (h + 1),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need(
        item["calculator_path"] == [{"op": "evaluate", "expr": f"{w}*{h}", "reads": str(area)}],
        "calculator path differs",
    )
    return checks.record(
        "exact", f"{w}×{h}={area}", ["multiply side lengths", "sum equal rows"], [area]
    )


def q10(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q10") if item is None else item
    a, b, c = checks.inputs(
        item,
        "a",
        "b",
        "c",
        task="intersect",
        bindings=[
            checks.bound(
                "stem",
                "The graphs of (<<a>>x + y = <<b>>) and (x - y = <<c>>) intersect at ((x,y)). "
                "What is the (x)-coordinate of their intersection?",
            ),
            checks.bound("path", "<<b>>-<<a>>*x"),
            checks.bound("path", "x-<<c>>"),
            checks.bound("path", "(<<b>>+<<c>>)/(<<a>>+1)"),
        ],
    )
    x = (b + c) / (a + 1)
    y = x - c
    checks.need(x == 20 and a * x + y == b and x - y == c, "system solution differs")
    checks.need(b - a * x == x - c, "graph intersection values differ")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == x])
    wrong = {
        "reports-coefficient": a,
        "reports-y-coordinate": y,
        "subtracts-constants": (b - c) / (a + 1),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    expected = [
        {"op": "plot", "expr": f"{b}-{a}*x", "reads": f"line y = {b} − {a}x"},
        {"op": "plot", "expr": f"x-{c}", "reads": f"line y = x − {c}"},
        {"op": "evaluate", "expr": f"({b}+{c})/({a}+1)", "reads": str(x)},
    ]
    checks.need(item["calculator_path"] == expected, "graph calculator path differs")
    return checks.record(
        "exact", f"intersection ({x},{y})", ["eliminate y", "equate graph outputs"], [x]
    )


def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-4-m2-upper-q{i:02d}": fn()
        for i, fn in zip(range(6, 11), (q06, q07, q08, q09, q10), strict=True)
    }


@pytest.mark.parametrize("fn", [q06, q07, q08, q09, q10])
def test_real_item(fn: Any) -> None:
    fn()


@pytest.mark.parametrize("fn", [q06, q07, q08, q09, q10])
def test_changed_key_rejected(fn: Any) -> None:
    item_id = fn.__name__.replace("q", "sat-4-m2-upper-q")
    item = checks.load(item_id)
    if item["slot"]["format"] == "spr":
        item["key"][0] = "999"
    else:
        item["key"] = "A" if item["key"] != "A" else "B"
    with pytest.raises(checks.CheckFailure):
        fn(item)


@pytest.mark.parametrize("fn", [q06, q07, q08, q09, q10])
def test_changed_parameter_rejected(fn: Any) -> None:
    item_id = fn.__name__.replace("q", "sat-4-m2-upper-q")
    item = deepcopy(checks.load(item_id))
    name = next(iter(item["params"]))
    item["params"][name] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
