"""Author checks for SAT-2 module 1 questions 09–12."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from pathlib import Path

import pytest
from apcy import sat_figures
from sat_form_checks import (
    CheckFailure,
    bound,
    inputs,
    keyed,
    load,
    load_yaml,
    need,
    numeric_options,
    record,
)


def check_q09(item: dict) -> None:
    w1, w2, w3, w4 = inputs(
        item,
        "w1",
        "w2",
        "w3",
        "w4",
        task=(
            "What is the probability that it was sold in week 2 or week 4? "
            "Give your answer as a fraction."
        ),
        bindings=[
            bound(
                "stem",
                (
                    "A tray is selected at random from all trays sold in the four weeks shown. "
                    "What is the probability that it was sold in week 2 or week 4? "
                    "Give your answer as a fraction."
                ),
            ),
            bound("figure", "Seedling trays sold by week", "title"),
            bound("figure", "Week", "x_label"),
            bound("figure", "Trays sold", "y_label"),
            bound("figure", "<<w1no>>, <<w2no>>, <<w3no>>, <<w4no>>", "categories"),
            bound("figure", "Trays", "series.trays.label"),
            bound("figure", "<<w1>>, <<w2>>, <<w3>>, <<w4>>", "series.trays.values"),
        ],
    )
    total = w1 + w2 + w3 + w4
    favorable = w2 + w4
    probability = Fraction(favorable, total)
    # Count favorable trays directly, then use the complementary weeks as a check.
    need(probability == Fraction(19, 32), "week-2-or-week-4 probability is not 19/32")
    need(
        Fraction(w2 + w4, total) == 1 - Fraction(w1 + w3, total),
        "complement probability check failed",
    )
    need(favorable == 57 and total == 96, "display counts no longer produce 57 of 96")
    need(item["key"] == [str(probability)], "SPR key changed")
    rationale = " ".join(part.get("text", "") for part in item.get("rationale", []))
    need(
        "25 + 32 = 57" in rationale and "18 + 25 + 21 + 32 = 96" in rationale,
        "rationale does not calculate from all displayed counts",
    )


def check_q10(item: dict) -> None:
    fee, rate, total = inputs(
        item,
        "fee",
        "rate",
        "total",
        task="which inequality gives the possible number h of labor hours?",
        bindings=[
            bound(
                "stem",
                (
                    "A repair shop charges a fixed inspection fee of <<fee>> dollars plus <<rate>> "
                    "dollars for each hour of labor. If a customer has a budget of <<total>> "
                    "dollars before tax, which inequality gives the possible number "
                    "h of labor hours?"
                ),
            )
        ],
    )
    options = item.get("options", {})
    need(
        options
        == {
            "A": f"{fee} + {rate}h = {total}",
            "B": f"{fee} + {rate}h ≤ {total}",
            "C": f"{fee} + {rate}h ≥ {total}",
            "D": f"{rate}h ≤ {total}",
        },
        "inequality options changed",
    )
    maximum_hours = Fraction(total - fee, rate)
    need(maximum_hours == 5, "budget bound is not 5 hours")
    need(fee + rate * maximum_hours == total, "boundary does not spend the full budget")
    # Any smaller nonnegative labor time stays within budget; a larger one exceeds it.
    need(
        fee + rate * 4 <= total and fee + rate * 6 > total,
        "budget inequality does not bound hours at 5",
    )
    need(item.get("key") == "B", "key must express the budget upper bound")
    wrong = {d.get("option"): d for d in item.get("distractors", [])}
    need(set(wrong) == {"A", "C", "D"}, "distractor metadata changed")
    rationale = " ".join(part.get("text", "") for part in item.get("rationale", []))
    need(
        "h ≤ 5" in rationale
        and "108 ÷ 16 = 6.75" in rationale
        and "(108 + 28) ÷ 16 = 8.5" in rationale,
        "rationale calculations do not match the options",
    )
    need(wrong["A"]["error"] == "equality-instead-of-bound", "A error metadata changed")
    need(
        wrong["C"]["error"] == "omits-fixed-fee"
        and wrong["D"]["error"] == "adds-fixed-fee-to-budget",
        "C/D error metadata changed",
    )


def check_q11(item: dict) -> None:
    h, k = inputs(
        item,
        "h",
        "k",
        task="What is the minimum value of the function?",
        bindings=[
            bound("figure", "(x-<<h>>)*(x-<<h>>)-<<k>>", "curves.parabola.expr"),
            bound("stem", "The graph shows a function. What is the minimum value of the function?"),
        ],
    )
    base = Path(__file__).resolve().parents[1] / "items/sat/sat-2"
    spec = load_yaml(base / item["figure"]["spec"])
    svg = (base / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "student SVG disagrees with figure spec")
    need(
        h == 4 and k == 5
        and spec == {
            "schema_version": 1, "id": "sat-2-m1-q11", "kind": "function-graph",
            "title": "Parabola", "window": {"x": [0, 8], "y": [-6, 12]},
            "grid": {"step": 1}, "scale": 36,
            "curves": [{"id": "parabola", "expr": "(x-4)*(x-4)-5", "domain": [0, 8]}],
            "points": [],
        },
        "parabola source or figure bindings changed",
    )
    need(
        item["stem"][0]["text"]
        == "The graph shows a function. What is the minimum value of the function?",
        "stem gives away equation",
    )
    need(item["figure"]["alt"] == sat_figures.describe_alt(spec), "figure alt text")
    need(
        item["figure"]["long_description"] == sat_figures.describe_long(spec),
        "figure long description",
    )
    vertex_value = -k
    need((h-h)**2-k == -5 and (0-h)**2-k == 11, "vertex or intercept calculation failed")
    opts = numeric_options(item)
    need(
        opts == {"A": Fraction(-5), "B": Fraction(4), "C": Fraction(5), "D": Fraction(11)},
        "options changed",
    )
    keyed(item, [letter for letter, value in opts.items() if value == vertex_value])
    rationale = [row["text"] for row in item["rationale"]]
    need(
        rationale[0].startswith("Choice A is correct."),
        "correct rationale must start with Choice A is correct",
    )
    need(
        all(
            rationale[i].startswith(f"Choice {letter} is incorrect.")
            for i, letter in enumerate("BCD", 1)
        ),
        "incorrect rationales are mislabeled",
    )


def check_q12(item: dict) -> None:
    width, ring_area_coefficient, pi_num, pi_den = inputs(
        item,
        "width",
        "ring_area_coefficient",
        "pi_num",
        "pi_den",
        task="Using π = 22/7, what is the fountain's circumference, in meters?",
        bindings=[
            bound(
                "stem",
                "A circular path of width <<width>> meters surrounds a circular fountain. "
                "The path's area is <<ring_area_coefficient>>π square meters. "
                "Using π = 22/7, what is the fountain's circumference, in meters?",
            ),
            bound("stem", "Using π = <<pi_num>>/<<pi_den>>"),
        ],
    )
    # Difference of the outer and inner disk areas gives the inner radius.
    radius_squared_difference = ring_area_coefficient / width - width
    need(radius_squared_difference == 14, "expanded annulus equation changed")
    radius = Fraction(int(radius_squared_difference), 2)
    circumference = Fraction(2 * pi_num, pi_den) * radius
    need(
        item["stem"][0]["text"]
        == "A circular path of width 2 meters surrounds a circular fountain. "
        "The path's area is 32π square meters. Using π = 22/7, "
        "what is the fountain's circumference, in meters?",
        "literal ring dimensions or value of pi in the stem changed",
    )
    need(
        width == 2 and ring_area_coefficient == 32 and pi_num == 22 and pi_den == 7
        and radius == 7 and circumference == 44,
        "ring inference or circle circumference is not 44",
    )
    # Factoring the difference of squares gives the same radius without expansion.
    need(
        Fraction(ring_area_coefficient, 1) == width * (2 * radius + width)
        and 2 * radius == 14
        and Fraction(pi_num, pi_den) * (2 * radius) == circumference,
        "factored annulus and diameter method failed",
    )
    need(
        Fraction(pi_num, pi_den) * radius == 22
        and Fraction(2 * pi_num, pi_den) * (radius + width) == Fraction(396, 7)
        and Fraction(pi_num, pi_den) * radius**2 == 154,
        "distractors do not reproduce",
    )
    need(item["key"] == ["44"], "SPR key changed")
    distractors = {row["value"]: row for row in item["distractors"]}
    need(
        set(distractors) == {"22", "396/7", "154"}
        and distractors["22"]["error"] == "uses-radius-as-diameter"
        and distractors["396/7"]["error"] == "uses-outer-radius-for-fountain"
        and distractors["154"]["error"] == "uses-area-formula-for-circumference",
        "wrong entries do not match their stated errors",
    )


def records() -> dict[str, dict]:
    checks = {
        "sat-2-m1-q09": check_q09,
        "sat-2-m1-q10": check_q10,
        "sat-2-m1-q11": check_q11,
        "sat-2-m1-q12": check_q12,
    }
    descriptions = {
        "sat-2-m1-q09": (
            "exact",
            "probability from favorable weekly counts over all displayed trays",
            ["favorable-count over total-count", "complement of the other weeks"],
            [Fraction(19, 32)],
        ),
        "sat-2-m1-q10": (
            "exact",
            "budget inequality bounds labor hours from a fixed and hourly charge",
            ["isolate the budget boundary", "test values below and above the boundary"],
            None,
        ),
        "sat-2-m1-q11": (
            "exact",
            "read the minimum of the bound nonlinear graph",
            ["locate vertex", "evaluate vertex y-coordinate"],
            None,
        ),
        "sat-2-m1-q12": (
            "exact",
            "infer inner radius from annulus area and width, then find circumference",
            ["expanded area difference", "factored annulus area and diameter"],
            [Fraction(44)],
        ),
    }
    found = {}
    for name, check in checks.items():
        check(load(name))
        kind, ref, methods, key = descriptions[name]
        found[name] = record(kind, ref, methods, key)
    return found


def test_real_items() -> None:
    assert set(records()) == {f"sat-2-m1-q{i:02}" for i in range(9, 13)}


def test_changed_key_is_rejected() -> None:
    item = load("sat-2-m1-q10")
    item["key"] = "A"
    with pytest.raises(CheckFailure):
        check_q10(item)


def test_changed_parameter_is_rejected() -> None:
    item = deepcopy(load("sat-2-m1-q09"))
    item["params"]["w1"] = 19
    with pytest.raises(CheckFailure):
        check_q09(item)


def test_changed_q11_figure_binding_is_rejected() -> None:
    item = deepcopy(load("sat-2-m1-q11"))
    item["bindings"][0]["text"] = "Different graph"
    with pytest.raises(CheckFailure):
        check_q11(item)


def test_changed_q12_ring_width_is_rejected() -> None:
    item = deepcopy(load("sat-2-m1-q12"))
    item["params"]["width"] = 3
    with pytest.raises(CheckFailure):
        check_q12(item)
