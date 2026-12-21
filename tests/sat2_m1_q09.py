"""Author checks for SAT-2 module 1 questions 09–12."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from pathlib import Path

import pytest
from apcy import sat_figures
from apcy.versioned import numeric_key_value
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
    need(probability == Fraction(19, 32), "week-2-or-week-4 probability is not 19/32")
    need(Fraction(w2 + w4, total) == 1 - Fraction(w1 + w3, total), "complement calculation failed")
    need(favorable == 57 and total == 96, "figure values do not produce 57 of 96")
    need(item["key"] == ["19/32"], "SPR key changed")
    # The SAT numeric parser accepts this equivalent fraction.
    need(
        numeric_key_value("57/96") == numeric_key_value(item["key"][0]) == probability,
        "57/96 is not accepted as equivalent to the key",
    )
    rationale = " ".join(part.get("text", "") for part in item.get("rationale", []))
    need(
        "25 + 32 = 57" in rationale and "18 + 25 + 21 + 32 = 96" in rationale,
        "rationale does not calculate from the display",
    )
    errors = {d["error"]: d["value"] for d in item["distractors"]}
    need(
        errors
        == {
            "counts-weeks-instead-of-trays": "1/2",
            "uses-week-4-only": "1/3",
            "takes-complement": "13/32",
        },
        "probability distractor calculations changed",
    )
    need(
        Fraction(2, 4) == Fraction(1, 2)
        and Fraction(w4, total) == Fraction(1, 3)
        and Fraction(w1 + w3, total) == Fraction(13, 32),
        "wrong-answer calculations do not match source values",
    )


def check_q10(item: dict) -> None:
    fee, rate, total, minimum = inputs(
        item,
        "fee",
        "rate",
        "total",
        "minimum",
        task="Which pair of inequalities gives the possible number n of posters?",
        bindings=[
            bound(
                "stem",
                (
                    "A print shop charges a setup fee of <<fee>> dollars plus <<rate>> dollars "
                    "for each poster. An order must include at least <<minimum>> posters, "
                    "and the customer has a budget of <<total>> dollars. Which pair of "
                    "inequalities gives the possible number n of posters?"
                ),
            )
        ],
    )
    options = item.get("options", {})
    need(
        options
        == {
            "A": f"{fee} + {rate}n = {total}",
            "B": f"n ≥ {minimum} and {fee} + {rate}n ≤ {total}",
            "C": f"n ≥ {minimum} and {fee} + {rate}n ≥ {total}",
            "D": f"{fee} + {rate}n ≤ {total}",
        },
        "inequality options changed",
    )
    maximum = Fraction(total - fee, rate)
    need((fee, rate, total, minimum, maximum) == (7, 9, 52, 2, 5), "budget boundary changed")
    need(
        fee + rate * maximum == total and minimum <= maximum,
        "bounds do not produce feasible quantities",
    )
    feasible = [n for n in range(0, int(total) + 1) if n >= minimum and fee + rate * n <= total]
    need(feasible == [2, 3, 4, 5], "combined constraints do not allow exactly 2 through 5 posters")
    need(item.get("key") == "B", "key must express both constraints")
    wrong = {d.get("option"): d for d in item.get("distractors", [])}
    need(set(wrong) == {"A", "C", "D"}, "distractor metadata changed")
    need(wrong["A"]["error"] == "equality-instead-of-bound", "A error metadata changed")
    need(
        wrong["C"]["error"] == "reverses-budget-bound"
        and wrong["D"]["error"] == "omits-minimum-order",
        "C/D error metadata changed",
    )
    need(
        fee + rate * 2 == 25 < total and fee + rate * 6 == 61 > total,
        "budget-bound examples do not reproduce",
    )
    need(
        not (fee + rate * 0 >= total) and fee + rate * 0 <= total,
        "reversed-bound or omitted-minimum error not demonstrated",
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
        h == 4
        and k == 5
        and spec
        == {
            "schema_version": 1,
            "id": "sat-2-m1-q11",
            "kind": "function-graph",
            "title": "Parabola",
            "window": {"x": [0, 8], "y": [-6, 12]},
            "grid": {"step": 1},
            "scale": 36,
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
    need(
        (h - h) ** 2 - k == -5 and (0 - h) ** 2 - k == 11, "vertex or intercept calculation failed"
    )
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
        item["stem"][0]["text"] == "A circular fountain has radius 7 meters. Using π = 22/7, "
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
            "probability from favorable weekly counts over all displayed trays",
            ["favorable-count over total-count", "complement of the other weeks"],
            [Fraction(19, 32)],
        ),
        "sat-2-m1-q10": (
            "exact",
            "combined minimum-order and maximum-budget constraints on poster count",
            ["isolate the cost upper bound", "intersect the lower and upper quantity bounds"],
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
        if name == "sat-2-m1-q09":
            found[name]["accepted_forms"].append("57/96")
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
