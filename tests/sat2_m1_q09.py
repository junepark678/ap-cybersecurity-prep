"""Author checks for SAT-2 module 1 questions 09–12."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction

import pytest
from sat_form_checks import CheckFailure, bound, inputs, keyed, load, need, numeric_options, record


def check_q09(item: dict) -> None:
    w1, w2, w3, w4 = inputs(
        item,
        "w1",
        "w2",
        "w3",
        "w4",
        task="Find the mean number of trays sold per week.",
        bindings=[
            bound(
                "stem",
                "The graph shows trays sold in weeks <<w1no>>, <<w2no>>, <<w3no>>, and <<w4no>>. Find the mean number of trays sold per week.",  # noqa: E501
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
    mean = total / 4
    need(mean == Fraction(24), "four-week mean is not 24")
    need((w1 - mean) + (w2 - mean) + (w3 - mean) + (w4 - mean) == 0, "deviation check failed")
    need(sorted([w1, w2, w3, w4])[1:3] == [w3, w2], "median distractor data changed")
    need(total == 96 and (w2 + w3 + w4) / 3 == 26, "total/omission distractors do not reproduce")
    need(item["key"] == ["24"], "SPR key changed")


def check_q10(item: dict) -> None:
    fee, rate, total = inputs(
        item,
        "fee",
        "rate",
        "total",
        task="how many hours of labor were charged?",
        bindings=[
            bound(
                "stem",
                "A repair shop charges a fixed inspection fee of <<fee>> dollars plus <<rate>> dollars for each hour of labor. If a customer paid <<total>> dollars before tax, how many hours of labor were charged?",  # noqa: E501
            )
        ],
    )
    options = numeric_options(item)
    hours = (total - fee) / rate
    need(hours == 5 and fee + rate * hours == total, "linear equation check failed")
    need(
        (total - fee - rate - rate) / rate == 3,
        "subtracts-rate-twice distractor does not reproduce",
    )
    need(
        round(total / rate) == 7 and (total + fee) / rate == 8.5,
        "other distractors do not reproduce",
    )
    need(
        options == {"A": Fraction(3), "B": Fraction(5), "C": Fraction(7), "D": Fraction(9)},
        "options changed",
    )
    keyed(item, [k for k, v in options.items() if v == hours])


def check_q11(item: dict) -> None:
    x, slope, intercept = inputs(
        item,
        "xval",
        "slope",
        "intercept",
        task="At x = 3, what is the value of y on the graphed line?",
        bindings=[
            bound("stem", "At x = <<xval>>, what is the value of y on the graphed line?"),
            bound("figure", "<<slope>>*x+<<intercept>>", "curves.line.expr"),
            bound("figure", "y = 2x + 1", "curves.line.label"),
        ],
    )
    opts = numeric_options(item)
    y = slope * x + intercept
    need(
        y == 7 and (slope * Fraction(7, 2) + intercept) == 8,
        "graph substitution or nearby-x distractor failed",
    )
    need(3 * x == 9 and 2 * x + (intercept + 3) == 10, "algebra error distractors failed")
    need(
        opts == {"A": Fraction(7), "B": Fraction(8), "C": Fraction(9), "D": Fraction(10)},
        "options changed",
    )
    keyed(item, [k for k, v in opts.items() if v == y])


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
            "four-week mean from the bound graph counts",
            ["sum and divide", "zero-sum deviations"],
            [Fraction(24)],
        ),
        "sat-2-m1-q10": (
            "exact",
            "solve and substitute in the repair cost equation",
            ["inverse operations", "substitution"],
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
