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
    power, a, b = checks.inputs(
        item,
        "power",
        "a",
        "b",
        task="positive real number",
        bindings=[
            checks.bound(
                "stem",
                r"A positive real number \(x\) satisfies "
                r"\(x^{<<power>>} = <<a>>x + <<b>>\). "
                r"What is the value of \(x\)?",
            ),
        ],
    )
    disc = a * a + 4 * b
    root = isqrt(disc.numerator)
    checks.need(
        root * root == disc and (a + root) / 2 == 5 and (a - root) / 2 == -3,
        "quadratic roots differ",
    )
    x = (a + root) / 2
    excluded = (a - root) / 2
    checks.need(x * x == a * x + b and excluded * excluded == a * excluded + b and x > 0 > excluded,
                "rearranged model/domain verification failed")
    key = checks.entry_checks(item, [x])
    wrong = {
        "selects-negative-root": excluded,
        "reports-square-of-root": x * x,
        "reports-constant": b,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", f"x²−{a}x−{b}=0 has roots {x},{excluded}; positive root={x}",
        ["rearrange model and solve quadratic", "filter roots by positive domain"], key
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
                r"What value of \(x\) satisfies \(\frac{<<a>>x + <<b>>}{<<c>>} - "
                r"\frac{x - <<d>>}{<<e>>} = \frac{x + <<f>>}{<<g>>}\)?",
            ),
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
    for dstr in item["distractors"]:
        checks.need(
            Fraction(dstr["value"]) == wrong[dstr["error"]], f"unreproduced {dstr['error']}"
        )
    return checks.record(
        "exact",
        f"cleared equation gives x={x}",
        ["clear denominators", "substitute into fractions"],
        key,
    )


def q09(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q09") if item is None else item
    perimeter, width = checks.inputs(
        item,
        "p",
        "w",
        task="area, in square centimeters",
        bindings=[
            checks.bound(
                "stem",
                "A rectangular panel has a perimeter of (<<p>>) centimeters and a width of "
                "(<<w>>) centimeters. What is its area, in square centimeters?",
            ),
            checks.bound("path", "<<p>>/2-<<w>>"),
            checks.bound("path", "<<w>>*(<<p>>/2-<<w>>)"),
        ],
    )
    length = perimeter / 2 - width
    area = width * length
    checks.need(
        length == 15 and area == 105 and 2 * (width + length) == perimeter,
        "perimeter/area calculation differs",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == area])
    wrong = {
        "assumes-square": width * width,
        "halves-half-perimeter": width * (perimeter / 4),
        "adds-one-to-length": width * (length + 1),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need(
        item["calculator_path"]
        == [
            {"op": "evaluate", "expr": f"{perimeter}/2-{width}", "reads": str(length)},
            {"op": "evaluate", "expr": f"{width}*({perimeter}/2-{width})", "reads": str(area)},
        ],
        "calculator path differs",
    )
    return checks.record(
        "exact",
        f"length={length}; area={area}",
        ["derive side from perimeter", "multiply dimensions"],
        [area],
    )


def q10(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q10") if item is None else item
    a, p, m, b, c = checks.inputs(
        item,
        "a",
        "p",
        "m",
        "b",
        "c",
        task="vertical distance between the y-coordinates",
        bindings=[
            checks.bound(
                "stem",
                r"The graphs of \(y = x^{<<a>>} − <<p>>x − <<c>>\) and \(y = <<m>>x + <<b>>\) "
                r"intersect at two points. What is the vertical distance between the "
                r"y-coordinates of the intersection points?",
            ),
            checks.bound("path", "x^2-<<p>>*x-<<c>>"),
            checks.bound("path", "<<m>>*x+<<b>>"),
        ],
    )
    disc = (m + p) ** 2 + 4 * (c + b)
    root = isqrt(disc.numerator)
    x = (m + p + root) / 2
    other = (m + p - root) / 2
    y = x * x - p * x - c
    other_y = other * other - p * other - c
    separation = abs(y - other_y)
    checks.need(
        a == 2 and root * root == disc and x == 7 and other == -2 and y == 22 and y == m * x + b
        and other_y == -5 and m * other + b == other_y and separation == 27,
        "nonlinear intersection differs",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == separation])
    wrong = {
        "subtracts-height-magnitudes": abs(y) - abs(other_y),
        "reports-upper-intersection-height": y,
        "reports-x-coordinate-gap": x - other,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    expected = [
        {"op": "plot", "expr": f"x^2-{p}*x-{c}", "reads": "parabola y = x² − 2x − 13"},
        {"op": "plot", "expr": f"{m}*x+{b}", "reads": "line y = 3x + 1"},
        {
            "op": "plot",
            "expr": f"x^2-{p}*x-{c}-({m}*x+{b})",
            "reads": (
                "zeros at x=−2 and x=7; read the original graphs at each zero "
                "to get intersection heights −5 and 22, then compute |22−(−5)|=27"
            ),
        },
    ]
    checks.need(item["calculator_path"] == expected, "graph calculator path differs")
    return checks.record(
        "exact",
        f"intersections ({other},{other_y}) and ({x},{y}); vertical distance={separation}",
        ["solve equal outputs", "substitute in both graphs"],
        [separation],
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
