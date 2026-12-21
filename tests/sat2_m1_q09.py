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
    radius, pi_num, pi_den = inputs(
        item,
        "radius",
        "pi_num",
        "pi_den",
        task="Using π = 22/7, what is its circumference, in meters?",
        bindings=[
            bound(
                "stem",
                "A circular fountain has radius <<radius>> meters. Using π = 22/7, "
                "what is its circumference, in meters?",
            ),
            bound("stem", "Using π = <<pi_num>>/<<pi_den>>"),
        ],
    )
    circumference = Fraction(2 * pi_num, pi_den) * radius
    need(
        item["stem"][0]["text"]
        == "A circular fountain has radius 7 meters. Using π = 22/7, "
        "what is its circumference, in meters?",
        "literal radius or value of pi in the stem changed",
    )
    need(
        radius == 7 and pi_num == 22 and pi_den == 7 and circumference == 44,
        "circle circumference is not 44",
    )
    need(
        2 * radius == 14 and Fraction(pi_num, pi_den) * (2 * radius) == circumference,
        "diameter method failed",
    )
    need(
        Fraction(pi_num, pi_den) * radius == 22
        and 2 * circumference == 88
        and Fraction(pi_num, pi_den) * radius**2 == 154,
        "distractors do not reproduce",
    )
    need(item["key"] == ["44"], "SPR key changed")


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
            "read the minimum of the bound nonlinear graph",
            ["locate vertex", "evaluate vertex y-coordinate"],
            None,
        ),
        "sat-2-m1-q12": (
            "exact",
            "circumference from radius",
            ["radius formula", "diameter formula"],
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


def test_changed_q12_literal_number_is_rejected() -> None:
    item = deepcopy(load("sat-2-m1-q12"))
    item["stem"][0]["text"] = item["stem"][0]["text"].replace("22/7", "3.14")
    with pytest.raises(CheckFailure):
        check_q12(item)
