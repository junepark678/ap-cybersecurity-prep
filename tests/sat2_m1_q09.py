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
    (
        both,
        attended_only,
        borrowed_only,
        neither,
        attended_total,
        borrowed_total,
        not_borrowed,
        not_attended,
        all_members,
    ) = inputs(
        item,
        "both",
        "attended_only",
        "borrowed_only",
        "neither",
        "attended_total",
        "borrowed_total",
        "not_borrowed",
        "not_attended",
        "all",
        task=(
            "What is the probability that the member attended the workshop or borrowed a book? "
            "Give your answer as a fraction."
        ),
        bindings=[
            bound(
                "stem",
                (
                    "A club surveyed members about whether they attended a workshop "
                    "and whether they borrowed a book. One member is selected at random. "
                    "What is the probability that the member attended the workshop or "
                    "borrowed a book? Give your answer as a fraction."
                ),
            ),
            *[
                bound("stem", text, f"1.rows.{r}.{c}")
                for r, row in enumerate(
                    (
                        (
                            "Attended workshop",
                            "<<both>>",
                            "<<attended_only>>",
                            "<<attended_total>>",
                        ),
                        (
                            "Did not attend workshop",
                            "<<borrowed_only>>",
                            "<<neither>>",
                            "<<not_attended>>",
                        ),
                        ("Total", "<<borrowed_total>>", "<<not_borrowed>>", "<<all>>"),
                    )
                )
                for c, text in enumerate(row)
            ],
            *[
                bound("stem", text, f"1.columns.{c}")
                for c, text in enumerate(
                    ("Group", "Borrowed a book", "Did not borrow a book", "Total")
                )
            ],
        ],
    )
    need(
        (
            both,
            attended_only,
            borrowed_only,
            neither,
            attended_total,
            borrowed_total,
            not_borrowed,
            not_attended,
            all_members,
        )
        == (18, 12, 10, 20, 30, 28, 32, 30, 60),
        "two-way table inputs changed",
    )
    need(
        attended_total == both + attended_only and borrowed_total == both + borrowed_only,
        "row or column totals do not match cells",
    )
    need(
        not_attended == borrowed_only + neither and not_borrowed == attended_only + neither,
        "complement totals do not match cells",
    )
    need(
        attended_total + not_attended == all_members == borrowed_total + not_borrowed,
        "population totals disagree",
    )
    union = Fraction(attended_total + borrowed_total - both, all_members)
    complement = Fraction(all_members - neither, all_members)
    need(union == complement == Fraction(2, 3), "union probability is not 2/3")
    need(item["key"] == ["2/3"], "SPR key changed")
    need(
        numeric_key_value("40/60") == numeric_key_value(item["key"][0]) == union,
        "40/60 is not accepted as equivalent to the key",
    )
    errors = {d["error"]: d["value"] for d in item["distractors"]}
    need(
        errors
        == {
            "double-counts-intersection": "29/30",
            "counts-intersection-only": "3/10",
            "counts-neither-instead-of-union": "1/3",
        },
        "distractor calculations changed",
    )
    need(
        Fraction(attended_total + borrowed_total, all_members) == Fraction(29, 30),
        "double-count distractor does not reproduce",
    )
    need(
        Fraction(both, all_members) == Fraction(3, 10)
        and Fraction(neither, all_members) == Fraction(1, 3),
        "cell distractors do not reproduce",
    )
    rationale = " ".join(part.get("text", "") for part in item.get("rationale", []))
    need(
        "30 + 28 − 18 = 40" in rationale and "(60 − 20)/60 = 2/3" in rationale,
        "rationale does not show both calculations",
    )


def check_q10(item: dict) -> None:
    base, per_batch, lower, upper = inputs(
        item,
        "base",
        "per_batch",
        "lower",
        "upper",
        task="Which inequality represents the allowed values of the number of batches b?",
        bindings=[
            bound(
                "stem",
                "A greenhouse tank starts with <<base>> liters, and each batch adds "
                "<<per_batch>> liters. The total must be at least <<lower>> liters and at most "
                "<<upper>> liters. Which inequality represents the allowed values of the number "
                "of batches b?",
            )
        ],
    )
    options = item.get("options", {})
    need(
        options
        == {
            "A": f"{upper} ≤ {base} + {per_batch}b ≤ {lower}",
            "B": f"{lower} ≤ {base} + {per_batch}b ≤ {upper}",
            "C": f"{lower - base} ≤ {base} + {per_batch}b ≤ {upper}",
            "D": f"{lower} ≤ {base}b + {per_batch} ≤ {upper}",
        },
        "double-inequality options changed",
    )
    need((base, per_batch, lower, upper) == (12, 8, 36, 76), "tank limits changed")
    low_batches = Fraction(lower - base, per_batch)
    high_batches = Fraction(upper - base, per_batch)
    need(
        low_batches == 3 and high_batches == 8 and base + per_batch * low_batches == lower
        and base + per_batch * high_batches == upper,
        "solving the two inclusive volume bounds failed",
    )
    # Endpoint and interval checks independently verify the allowed range.
    need(
        base + per_batch * 3 == lower
        and base + per_batch * 8 == upper
        and all(lower <= base + per_batch * b <= upper for b in range(3, 9)),
        "endpoint and interval check failed",
    )
    need(item.get("key") == "B", "key must express both inclusive limits")
    wrong = {d.get("option"): d for d in item.get("distractors", [])}
    need(set(wrong) == {"A", "C", "D"}, "distractor metadata changed")
    need(wrong["A"]["error"] == "reverses-order-of-volume-limits", "A error metadata changed")
    need(
        wrong["C"]["error"] == "subtracts-starting-volume-from-lower-total"
        and wrong["D"]["error"] == "swaps-starting-volume-and-batch-increase",
        "C/D error metadata changed",
    )
    need(
        upper > lower and low_batches <= high_batches,
        "the lower and upper operating limits are not ordered",
    )
    need(
        lower - base == 24
        and upper - base == 64
        and base + per_batch * 2 == 28 < lower
        and lower - base <= base + per_batch * 2 <= upper
        and base + per_batch * 8 == upper > upper - base,
        "numeric distractor calculations do not follow from the stated tank values",
    )
    need(
        not (upper <= base + per_batch * 3 <= lower)
        and lower - base <= base + per_batch * 2 <= upper
        and base * 3 + per_batch == 44 and base * 6 + per_batch == 80
        and [b for b in range(0, 20) if lower <= base * b + per_batch <= upper] == [3, 4, 5]
        and [
            b for b in range(0, 20) if lower <= base + per_batch * b <= upper
        ] == list(range(3, 9)),
        "each wrong double inequality has not been shown to fail on the stated range",
    )
    rationale = " ".join(part.get("text", "") for part in item.get("rationale", []))
    need(
        "incorrectly uses 12 liters as the amount added per batch and 8 liters "
        "as the starting volume" in rationale
        and "when b = 6 it gives 80" in rationale
        and "actual total is 60 and is allowed" in rationale,
        "D rationale does not identify the swapped roles and b=6 counterexample",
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
            "probability of an overlapping union from a two-way table",
            ["add event totals and subtract intersection", "subtract neither from population"],
            [Fraction(2, 3)],
        ),
        "sat-2-m1-q10": (
            "exact",
            "translate inclusive lower and upper limits on a linear tank volume",
            ["solve both volume bounds", "verify both batch endpoints"],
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
            found[name]["accepted_forms"].append("40/60")
    return found


def test_real_items() -> None:
    assert set(records()) == {f"sat-2-m1-q{i:02}" for i in range(9, 13)}


def test_changed_key_is_rejected() -> None:
    item = load("sat-2-m1-q10")
    item["key"] = "A"
    with pytest.raises(CheckFailure):
        check_q10(item)


def test_changed_q10_parameter_is_rejected() -> None:
    item = deepcopy(load("sat-2-m1-q10"))
    item["params"]["upper"] = 80
    with pytest.raises(CheckFailure):
        check_q10(item)


def test_changed_parameter_is_rejected() -> None:
    item = deepcopy(load("sat-2-m1-q09"))
    item["params"]["both"] = 19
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


def test_changed_q09_key_is_rejected() -> None:
    item = deepcopy(load("sat-2-m1-q09"))
    item["key"] = ["1/3"]
    with pytest.raises(CheckFailure):
        check_q09(item)
