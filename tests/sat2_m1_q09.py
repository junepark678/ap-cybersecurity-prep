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
    both, attended_only, borrowed_only, neither = inputs(
        item, "both", "attended_only", "borrowed_only", "neither",
        task="What is the probability that the member attended the workshop or borrowed a book? Give your answer as a fraction.",
        bindings=[bound("stem", "What is the probability that the member attended the workshop or borrowed a book? Give your answer as a fraction.")] + [bound("stem", value, f"1.rows.{ri}.{ci}") for ri, row in enumerate([["Attended workshop", "<<both>>", "<<attended_only>>", "<<attended_total>>"], ["Did not attend workshop", "<<borrowed_only>>", "<<neither>>", "<<not_attended>>"], ["Total", "<<borrowed_total>>", "<<not_borrowed>>", "<<all>>"]]) for ci, value in enumerate(row)] + [bound("stem", value, f"1.columns.{ci}") for ci, value in enumerate(["Group", "Borrowed a book", "Did not borrow a book", "Total"])],
    )
    attended = both + attended_only
    borrowed = both + borrowed_only
    total = both + attended_only + borrowed_only + neither
    union = attended + borrowed - both
    need((attended, borrowed, total, union) == (30, 28, 60, 40), "table totals changed")
    need(Fraction(union, total) == Fraction(total - neither, total) == Fraction(2, 3), "union methods disagree")
    need(item["key"] == ["2/3"], "SPR key changed")
    need(numeric_key_value("40/60") == numeric_key_value(item["key"][0]) == Fraction(2, 3), "equivalent fraction not accepted")
    wrong = {d["error"]: d["value"] for d in item["distractors"]}
    need(wrong == {"double-counts-intersection": "29/30", "counts-intersection-only": "3/10", "takes-neither-complement-as-union": "1/3"}, "distractors changed")
    need(Fraction(attended + borrowed, total) == Fraction(29, 30) and Fraction(both, total) == Fraction(3, 10) and Fraction(neither, total) == Fraction(1, 3), "wrong answers do not follow from table")


def check_q10(item: dict) -> None:
    minimum, maximum, low_wrong, high_wrong, sample = inputs(
        item, "minimum", "maximum", "low_wrong", "high_wrong", "sample",
        task="Which pair of inequalities gives the possible total number of seats n reserved?",
        bindings=[bound("stem", "A school is reserving seats in an auditorium for a student event. It must reserve seats for at least 125 attendees, and the auditorium has 190 seats. Which pair of inequalities gives the possible total number of seats n reserved?")],
    )
    need((minimum, maximum, low_wrong, high_wrong, sample) == (125, 190, 100, 240, 150), "bounds changed")
    need(item["options"] == {"A": "n ≤ 125 and n ≥ 190", "B": "n ≥ 100 and n ≤ 125", "C": "n ≥ 125 and n ≤ 190", "D": "n ≥ 190 and n ≤ 240"}, "inequality option pairs changed")
    need(minimum <= sample <= maximum and not (low_wrong <= sample <= minimum) and not (maximum <= sample <= high_wrong), "sample does not distinguish the bounds")
    need(item.get("key") == "C", "key must express both constraints")
    wrong = {d["option"]: d["error"] for d in item["distractors"]}
    need(wrong == {"A": "reverses-bound-directions", "B": "both-bounds-too-low", "D": "both-bounds-too-high"}, "distractor metadata changed")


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
            "overlapping union probability from a two-way table",
            ["add marginals and subtract intersection", "subtract neither from total"],
            [Fraction(2, 3)],
        ),
        "sat-2-m1-q10": (
            "exact",
            "intersect minimum reservation and maximum capacity bounds",
            ["translate minimum quantity", "apply maximum capacity"],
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
        if name == "sat-2-m1-q09":
            found[name]["accepted_forms"].append("40/60")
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
