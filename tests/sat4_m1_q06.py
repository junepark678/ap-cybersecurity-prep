"""Independent mathematical checks for SAT-4 module 1 questions 6–10."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from math import isqrt
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_figures

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "items/sat/sat-4"


def _figure(item: dict[str, Any], expr: str, label: str | None = None) -> dict[str, Any]:
    spec = checks.load_yaml(BASE / item["figure"]["spec"])
    svg = (BASE / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG differs from figure spec")
    checks.need(spec["curves"][0]["expr"] == expr, "graph expression differs")
    if label is not None:
        checks.need(spec["curves"][0]["id"] == label, "graph curve label differs")
    checks.need(
        item["figure"]["long_description"] == sat_figures.describe_long(spec),
        "long description differs from graph",
    )
    return spec


def q06(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q06") if item is None else item
    (distance, vertex, minimum) = checks.inputs(
        item,
        "dist",
        "vertex",
        "min",
        task="What depth does the model give at a distance of 4 meters?",
        bindings=[
            checks.bound(
                "stem", "What depth does the model give at a distance of <<dist>> meters?"
            ),
            checks.bound("figure", "(x-<<vertex>>)^2+<<min>>", "curves.d.expr"),
            checks.bound("figure", "d", "curves.d.label"),
        ],
    )
    spec = _figure(item, f"(x-{vertex})^2+{minimum}", "d")
    checks.need(
        spec["points"]
        == [{"x": x, "y": (x - vertex) ** 2 + minimum, "curve": "d"} for x in range(6)],
        "plotted source points differ from the quadratic",
    )
    plotted = next(p["y"] for p in spec["points"] if p["x"] == distance)
    vertex_value = (distance - vertex) ** 2 + minimum
    checks.need(plotted == vertex_value == 5, "graph and vertex form disagree")
    key = checks.entry_checks(item, [plotted])
    wrong = {
        "confuses-input-output": distance,
        "subtracts-vertex-height": (distance - vertex) ** 2 - minimum,
        "uses-distance-from-origin": distance**2 + minimum,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", f"d({distance})={plotted}", ["read plotted point", "evaluate vertex form"], key
    )


def q07(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q07") if item is None else item
    fee, rate, total = checks.inputs(
        item,
        "fee",
        "rate",
        "total",
        task="How many sessions did the participant attend?",
        bindings=[
            checks.bound(
                "stem",
                "A community workshop charges a registration fee of <<fee>> credits plus "
                "<<rate>> credits per session. A participant paid <<total>> credits in all. "
                "How many sessions did the participant attend?",
            )
        ],
    )
    sessions = (total - fee) / rate
    checks.need(
        fee + rate * sessions == total and sessions == 9, "linear equation solution differs"
    )
    checks.need((total - fee) / rate == sessions, "isolating the rate gives another result")
    key = checks.entry_checks(item, [sessions])
    wrong = {
        "subtracts-fee-and-rate": (total - fee - rate) / rate,
        "double-counts-first-session": sessions + 1,
        "reports-fixed-fee": fee,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"{fee}+{rate}n={total}; n={sessions}",
        ["solve linear equation", "substitute session count"],
        key,
    )


def q08(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q08") if item is None else item
    total, product, zero = checks.inputs(
        item,
        "sum",
        "product",
        "zero",
        task="what is the greater solution",
        bindings=[
            checks.bound(
                "stem",
                "For the equation x squared minus <<sum>> x plus <<product>> equals "
                "<<zero>>, what is the greater solution?",
            )
        ],
    )
    discriminant = total**2 - 4 * product
    root_discriminant = isqrt(discriminant.numerator)
    checks.need(root_discriminant**2 == discriminant, "discriminant is not a perfect square")
    roots = ((total - root_discriminant) / 2, (total + root_discriminant) / 2)
    checks.need(discriminant == 25 and roots == (4, 9), "quadratic roots differ")
    checks.need(
        (roots[0] + roots[1] == total and roots[0] * roots[1] == product),
        "root sum and product check failed",
    )
    options = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, value in options.items() if value == roots[1]])
    wrong = {
        "reverses-root-sign": -roots[1],
        "selects-smaller-root": roots[0],
        "miscomputes-discriminant-root": (total + 1) / 2,
    }
    for d in item["distractors"]:
        checks.need(options[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"roots {roots[0]}, {roots[1]}; greater is {roots[1]}",
        ["factor quadratic", "quadratic formula"],
        [roots[1]],
    )


def q09(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q09") if item is None else item
    v4, v6, v8, v10, c4, c6, c8, c10 = checks.inputs(
        item,
        "v4",
        "v6",
        "v8",
        "v10",
        "count4",
        "count6",
        "count8",
        "count10",
        task="What was the mean number of completed tasks per participant?",
        bindings=[
            checks.bound("stem", label, f"1.columns.{i}")
            for i, label in enumerate(("Tasks completed", "Participants"))
        ]
        + [
            checks.bound("stem", f"<<{v}>>", f"1.rows.{i}.0")
            for i, v in enumerate(("v4", "v6", "v8", "v10"))
        ]
        + [
            checks.bound("stem", f"<<{c}>>", f"1.rows.{i}.1")
            for i, c in enumerate(("count4", "count6", "count8", "count10"))
        ]
        + [
            checks.bound(
                "path",
                "(<<v4>>*<<count4>>+<<v6>>*<<count6>>+<<v8>>*<<count8>>+<<v10>>*<<count10>>)/(<<count4>>+<<count6>>+<<count8>>+<<count10>>)",
            )
        ],
    )
    values, counts = (v4, v6, v8, v10), (c4, c6, c8, c10)
    weighted, total = sum(v * c for v, c in zip(values, counts)), sum(counts)
    mean = Fraction(weighted, total)
    checks.need((weighted, total, mean) == (62, 8, Fraction(31, 4)), "weighted mean differs")
    unweighted_mean = Fraction(sum(values), len(values))
    checks.need(
        unweighted_mean == 7 and mean != unweighted_mean,
        "frequencies are not necessary",
    )
    key = checks.entry_checks(item, [mean])
    wrong = {
        "divides-by-category-count": Fraction(weighted, len(values)),
        "ignores-frequency-counts": Fraction(sum(values), len(values)),
        "reports-weighted-sum": weighted,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"weighted sum {weighted}, count {total}, mean {mean}",
        ["weighted sum over frequency", "pair six observations then add remaining tens"],
        key,
    )


def q10(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q10") if item is None else item
    rate_a, intercept_a = checks.inputs(
        item, "rate", "initial", "rate_b", "initial_b", "target",
        task="At a setting of 5, how much greater is the output predicted by Model A than by Model B?",
        bindings=[checks.bound("stem", "A workshop compares two machine settings, x, and their output, y. The graph shows two straight-line models. At a setting of <<target>>, how much greater is the output predicted by Model A than by Model B?"), checks.bound("figure", "<<rate>>*x+<<initial>>", "curves.a.expr"), ],
    )
    spec = _figure(item, f"{rate_a}*x+{intercept_a}", "a")
    curves = {c["id"]: c["expr"] for c in spec["curves"]}
    checks.need(curves == {"a": "3*x+1", "b": "2*x+3"}, "model equations or distinct slopes differ")
    pts = {(p["curve"], p["x"]): p["y"] for p in spec["points"]}
    slope_a = Fraction(pts["a", 4]-pts["a", 1], 3)
    slope_b = Fraction(pts["b", 4]-pts["b", 1], 3)
    out_a = pts["a", 1] + slope_a * 4
    out_b = pts["b", 1] + slope_b * 4
    diff = out_a - out_b
    checks.need((slope_a, slope_b, out_a, out_b, diff) == (3, 2, 16, 13, 3), "two-model comparison differs")
    checks.need(3*5+1- (2*5+3) == diff, "equation evaluation disagrees with marked-point rates")
    options = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, value in options.items() if value == diff])
    wrong = {"subtracts-marked-from-target-output": out_a-pts["b", 4], "uses-other-model-marked-output": pts["b", 4], "omits-second-model-output": out_a}
    for d in item["distractors"]:
        checks.need(options[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record("exact", f"A(5)={out_a}, B(5)={out_b}; difference={diff}", ["derive rates from marked points", "evaluate both line equations"], [diff])

def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-4-m1-q{n:02d}": fn() for n, fn in ((6, q06), (7, q07), (8, q08), (9, q09), (10, q10))
    }


def test_real_items() -> None:
    assert len(records()) == 5


@pytest.mark.parametrize(
    "fn,item_id",
    [
        (q06, "sat-4-m1-q06"),
        (q07, "sat-4-m1-q07"),
        (q08, "sat-4-m1-q08"),
        (q09, "sat-4-m1-q09"),
        (q10, "sat-4-m1-q10"),
    ],
)
def test_changed_key_rejected(fn: Any, item_id: str) -> None:
    item = deepcopy(checks.load(item_id))
    item["key"] = ["0"] if isinstance(item["key"], list) else ("A" if item["key"] != "A" else "B")
    with pytest.raises(checks.CheckFailure):
        fn(item)


@pytest.mark.parametrize(
    "fn,item_id,param",
    [
        (q06, "sat-4-m1-q06", "dist"),
        (q07, "sat-4-m1-q07", "total"),
        (q08, "sat-4-m1-q08", "sum"),
        (q09, "sat-4-m1-q09", "count6"),
        (q10, "sat-4-m1-q10", "rate"),
    ],
)
def test_changed_param_rejected(fn: Any, item_id: str, param: str) -> None:
    item = deepcopy(checks.load(item_id))
    item["params"][param] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
