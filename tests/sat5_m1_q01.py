"""Independent exact checks for SAT-5 module 1 questions 1–5."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_figures

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "items/sat/sat-5"


def q01(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q01") if item is None else item
    a, b, c = checks.inputs(
        item,
        "a",
        "b",
        "c",
        task="What is the solution?",
        bindings=[
            checks.bound(
                "stem", "Solve the inequality <<a>>x − <<b>> > <<c>>. What is the solution?"
            )
        ],
    )
    boundary = (c + b) / a
    checks.need((a, b, c, boundary) == (4, 3, 3, Fraction(3, 2)), "fractional boundary changed")
    checks.need(
        a * boundary - b == c and a * 2 - b > c and a * 1 - b <= c, "inequality checks fail"
    )
    opts = item["options"]
    checks.keyed(item, [k for k, v in opts.items() if v.replace(" ", "") == "x>3/2"])
    wrong = {
        "reverses-direction": "x<3/2",
        "divides-by-wrong-coefficient": "x>3",
        "includes-excluded-endpoint": "x≥3/2",
    }
    for d in item["distractors"]:
        checks.need(
            opts[d["option"]].replace(" ", "") == wrong[d["error"]].replace(" ", ""),
            f"unreproduced {d['error']}",
        )
    return checks.record(
        "exact", "4x−3>3 gives x>3/2", ["isolate variable", "test around strict boundary"]
    )


def q02(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q02") if item is None else item
    x, other_x = checks.inputs(
        item,
        "xval",
        "other_xval",
        task="difference between the function's values",
        bindings=[
            checks.bound(
                "stem",
                (
                    "According to the graph, what is the difference between the function's values "
                    "at x = <<xval>> and x = <<other_xval>>?"
                ),
            ),
            checks.bound("figure", "x^2+2", "curves.parabola.expr"),
        ],
    )
    spec = checks.load_yaml(BASE / item["figure"]["spec"])
    svg = (BASE / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG disagrees with graph spec")
    checks.need(spec["curves"][0]["expr"] == "x^2+2", "graph expression changed")
    value, other = x * x + 2, other_x * other_x + 2
    difference = value - other
    checks.need(
        (x, other_x, value, other, difference) == (2, 1, 6, 3, 3), "outputs/difference differ"
    )
    points = {(p["x"], p["y"]) for p in spec["points"]}
    checks.need({(x, value), (other_x, other)} <= points, "both outputs are not marked")
    label = next(p["label"] for p in spec["points"] if (p["x"], p["y"]) == (x, value))
    checks.need((label["dx"], label["dy"]) == (-42, -12), "marked point label placement changed")
    checks.need(
        "(1, 3)" in item["figure"]["long_description"]
        and "(2, 6)" in item["figure"]["long_description"],
        "accessible description omits a marked point",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == difference])
    wrong = {
        "uses-window-boundary": Fraction(1),
        "adds-outputs": value + other,
        "subtracts-window-boundary": value - 1,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "structural", "f(2)-f(1)=6-3=3", ["read both marked outputs", "subtract in requested order"]
    )


def q03(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q03") if item is None else item
    rate, mass = checks.inputs(
        item,
        "rate",
        "mass",
        task="What is the cost of 7 kilograms?",
        bindings=[
            checks.bound(
                "stem",
                "A supplier charges <<rate>> dollars per kilogram of a material. "
                "What is the cost of <<mass>> kilograms?",
            ),
            checks.bound("path", "<<rate>>*<<mass>>"),
        ],
    )
    total = rate * mass
    checks.need(total == Fraction(84, 5), "unit price product changed")
    checks.need(sum(rate for _ in range(int(mass))) == total, "repeated-addition total differs")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == total])
    wrong = {
        "rounds-rate-up": Fraction(35, 2),
        "adds-unit-price": total + rate,
        "rounds-rate-to-integer": 21,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need(item["calculator_path"][0]["expr"] == "2.4*7", "calculator path differs")
    return checks.record("exact", "2.4×7=16.8 dollars", ["multiply unit rate", "repeated addition"])


def q04(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q04") if item is None else item
    (quarter_count,) = checks.inputs(
        item,
        "quarter_count",
        task="What is its measure in degrees?",
        bindings=[
            checks.bound(
                "stem",
                "A full turn is <<quarter_count>> right angles. The figure marks angle ABC "
                "as a right angle. What is its measure in degrees?",
            ),
            checks.bound("figure", "Right angle at B", "title"),
        ],
    )
    spec = checks.load_yaml(BASE / item["figure"]["spec"])
    svg = (BASE / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG disagrees with geometry spec")
    a, b, c = spec["points"]
    checks.need(
        spec["angles"][0]["right"] and a["y"] == b["y"] and b["x"] == c["x"],
        "right-angle mark/coordinates disagree",
    )
    measure = Fraction(360, quarter_count)
    checks.need(
        measure == 90 and quarter_count * measure == 360, "right angle arithmetic disagrees"
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == measure])
    wrong = {"counts-six-quarters": 60, "counts-five-quarters": 72, "reports-reflex-angle": 270}
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need(
        "right angle" in item["figure"]["long_description"],
        "accessible description misses the mark",
    )
    return checks.record(
        "structural",
        "marked perpendicular rays form 90°",
        ["right-angle definition", "divide full turn into equal quarters"],
    )


def q05(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q05") if item is None else item
    fee, rate, total = checks.inputs(
        item,
        "fee",
        "rate",
        "total",
        task="How many sessions were attended?",
        bindings=[
            checks.bound(
                "stem",
                "A workshop charges a fixed fee of <<fee>> dollars plus "
                "<<rate>> dollars per session. The total charge was <<total>> dollars. "
                "How many sessions were attended?",
            ),
        ],
    )
    count = (total - fee) / rate
    checks.need(
        count == 14 and fee + rate * count == total, "equation solution/substitution disagrees"
    )
    checks.need(sum([fee] + [rate] * int(count)) == total, "repeated-session sum differs")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == count])
    wrong = {
        "reports-fixed-fee": fee,
        "divides-total-directly": total / rate,
        "stops-after-subtraction": total - fee,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record("exact", "12+4n=68 gives n=14", ["isolate n", "substitute in total"])


def records() -> dict[str, dict[str, Any]]:
    return {f"sat-5-m1-q0{i}": fn() for i, fn in enumerate((q01, q02, q03, q04, q05), 1)}


def test_real_items() -> None:
    assert len(records()) == 5


@pytest.mark.parametrize(
    "fn,item_id", [(fn, f"sat-5-m1-q0{i}") for i, fn in enumerate((q01, q02, q03, q04, q05), 1)]
)
def test_changed_key_is_rejected(fn: Any, item_id: str) -> None:
    item = checks.load(item_id)
    item["key"] = "A" if item["key"] != "A" else "B"
    with pytest.raises(checks.CheckFailure):
        fn(item)


@pytest.mark.parametrize(
    "fn,item_id,param",
    [
        (q01, "sat-5-m1-q01", "a"),
        (q02, "sat-5-m1-q02", "other_xval"),
        (q04, "sat-5-m1-q04", "quarter_count"),
        (q03, "sat-5-m1-q03", "rate"),
        (q05, "sat-5-m1-q05", "fee"),
    ],
)
def test_changed_param_is_rejected(fn: Any, item_id: str, param: str) -> None:
    item = checks.load(item_id)
    item["params"][param] = str(Fraction(str(item["params"][param])) + 1)
    with pytest.raises(checks.CheckFailure):
        fn(item)
