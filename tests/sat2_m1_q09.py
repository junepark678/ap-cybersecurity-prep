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
    h, k, multiplier, shift = inputs(
        item,
        "h",
        "k",
        "multiplier",
        "shift",
        task="what is the minimum value of g?",
        bindings=[
            bound("figure", "(x-<<h>>)*(x-<<h>>)-<<k>>", "curves.parabola.expr"),
            bound(
                "stem",
                (
                    "The graph shows a function f. If g(x)=<<multiplier>>f(x)−<<shift>>, "
                    "what is the minimum value of g?"
                ),
            ),
        ],
    )
    base = Path(__file__).resolve().parents[1] / "items/sat/sat-2"
    spec = load_yaml(base / item["figure"]["spec"])
    svg = (base / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "student SVG disagrees with figure spec")
    need(
        (h, k, multiplier, shift) == (4, 5, 2, 3) and spec["curves"][0]["expr"] == "(x-4)*(x-4)-5",
        "graph changed",
    )
    need(item["figure"]["alt"] == sat_figures.describe_alt(spec), "figure alt text")
    need(
        item["figure"]["long_description"] == sat_figures.describe_long(spec),
        "figure long description",
    )
    minimum_f = -k
    minimum_g = 2 * minimum_f - 3
    need(minimum_g == -13, "transformed minimum calculation failed")
    opts = numeric_options(item)
    need(
        opts == {"A": Fraction(-13), "B": Fraction(-7), "C": Fraction(-5), "D": Fraction(13)},
        "options changed",
    )
    keyed(item, [letter for letter, value in opts.items() if value == minimum_g])
    need(
        (multiplier * minimum_f + shift, minimum_f, abs(minimum_g)) == (-7, -5, 13),
        "wrong-answer calculations changed",
    )
    rationale = [row["text"] for row in item["rationale"]]
    need(rationale[0].startswith("Choice A is correct."), "correct rationale label")
    need(
        all(
            rationale[i].startswith(f"Choice {letter} is incorrect.")
            for i, letter in enumerate("BCD", 1)
        ),
        "incorrect rationale labels",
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
        width == 2
        and ring_area_coefficient == 32
        and pi_num == 22
        and pi_den == 7
        and radius == 7
        and circumference == 44,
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
            "combined minimum-order and maximum-budget constraints on poster count",
            ["isolate the cost upper bound", "intersect the lower and upper quantity bounds"],
            None,
        ),
        "sat-2-m1-q11": (
            "exact",
            "transform the graph minimum by a positive scale and vertical shift",
            [
                "read minimum then transform",
                "positive scaling preserves the location of the minimum",
            ],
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


def test_changed_q12_ring_width_is_rejected() -> None:
    item = deepcopy(load("sat-2-m1-q12"))
    item["params"]["width"] = 3
    with pytest.raises(CheckFailure):
        check_q12(item)


def test_changed_q11_key_is_rejected() -> None:
    item = load("sat-2-m1-q11")
    item["key"] = "B"
    with pytest.raises(CheckFailure):
        check_q11(item)


def test_changed_q11_parameter_is_rejected() -> None:
    item = load("sat-2-m1-q11")
    item["params"]["multiplier"] = 3
    with pytest.raises(CheckFailure):
        check_q11(item)
