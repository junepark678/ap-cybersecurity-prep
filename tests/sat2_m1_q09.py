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
    slope, intercept = inputs(
        item,
        "slope",
        "intercept",
        task="What is the slope of the graphed line?",
        bindings=[bound("figure", "<<slope>>*x+<<intercept>>", "curves.line.expr")],
    )
    base = Path(__file__).resolve().parents[1] / "items/sat/sat-2"
    spec = load_yaml(base / item["figure"]["spec"])
    svg = (base / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "student SVG disagrees with figure spec")
    need(spec["curves"][0]["expr"] == f"{slope}*x+{intercept}", "line differs from bound graph")
    opts = numeric_options(item)
    # Read the rate of change from two consecutive grid intersections on the graph.
    rise = slope * 1
    run = 1
    need(rise / run == 2 and slope == 2, "graph rise/run does not give slope 2")
    need(intercept == 1, "line no longer has the intended grid crossing")
    need(
        opts == {"A": Fraction(2), "B": Fraction(5), "C": Fraction(9), "D": Fraction(16)},
        "options changed",
    )
    keyed(item, [letter for letter, value in opts.items() if value == rise / run])


def check_q12(item: dict) -> None:
    a, b = inputs(
        item,
        "leg1",
        "leg2",
        task="What is its area, in square meters?",
        bindings=[
            bound(
                "stem",
                "A right triangular garden has perpendicular sides of length <<leg1>> meters and <<leg2>> meters. What is its area, in square meters?",  # noqa: E501
            )
        ],
    )
    area = a * b / 2
    need(area == 54, "triangle area is not 54")
    need(a * b == 108 and (Fraction(8) * b / 2) == 48, "rectangle and wrong-side checks failed")
    need(a + b == 21 and item["key"] == ["54"], "sum distractor or key changed")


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
            "evaluate the bound graphed line at x=3",
            ["read graph", "substitute in slope-intercept form"],
            None,
        ),
        "sat-2-m1-q12": (
            "exact",
            "area from the two perpendicular sides",
            ["triangle formula", "half of enclosing rectangle"],
            [Fraction(54)],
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
