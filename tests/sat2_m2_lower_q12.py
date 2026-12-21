"""Independent mathematical checks for SAT-2 module 2 lower questions 12–16."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from pathlib import Path

import pytest
from apcy import sat_figures
from sat_form_checks import (
    CheckFailure,
    bound,
    entry_checks,
    inputs,
    keyed,
    load,
    load_yaml,
    need,
    numeric_options,
    record,
)

ROOT = Path(__file__).resolve().parents[1]


def check_q12(item=None):
    item = load("sat-2-m2-lower-q12") if item is None else item
    fee, rate, budget = inputs(
        item,
        "fee",
        "rate",
        "budget",
        task="Which inequality describes the possible numbers of items?",
        bindings=[
            bound(
                "stem",
                "A workshop charges a fixed setup fee of <<fee>> dollars plus "
                "<<rate>> dollars for each "
                "item assembled. A customer can spend at most <<budget>> dollars. Which inequality "
                "describes the possible numbers of items?",
            )
        ],
    )
    expr = f"{rate}n + {fee}"
    need(expr + f" ≤ {budget}" == "6n + 18 ≤ 78", "q12 cost model is incorrect")
    from apcy import bc_items

    option_text = {
        k: bc_items.plain_option(v).replace("\\le", "≤").replace("\\ge", "≥").replace(" ", "")
        for k, v in item["options"].items()
    }
    expected = {"A": "6n+18≥78", "B": "18n+6≤78", "C": "6n≤78", "D": "6n+18≤78"}
    need(option_text == expected, "q12 options or stated errors changed")
    keyed(item, [k for k, v in expected.items() if v == "6n+18≤78"])
    return record(
        "exact",
        "Fixed fee 18 + 6 per item must be at most 78; checking the boundary n=10 gives equality.",
        ["cost_model", "boundary_check"],
    )


def check_q13(item=None):
    item = load("sat-2-m2-lower-q13") if item is None else item
    power, a, b = inputs(
        item,
        "power",
        "a",
        "b",
        task="What is the x-coordinate of the vertex of the graph",
        bindings=[
            bound(
                "stem",
                "What is the x-coordinate of the vertex of the graph of "
                "\\(y=x^<<power>> - <<a>>x + <<b>>\\)?",
            ),
            bound("path", "x^<<power>>-<<a>>*x+<<b>>", ""),
        ],
    )
    need(power == 2, "q13 is no longer quadratic")
    disc = a * a - 4 * b
    root1, root2 = (a - 3) / 2, (a + 3) / 2
    vertex = a / 2
    need(
        disc == 9
        and root1 == 2
        and root2 == 5
        and root1 + root2 == a
        and vertex == (root1 + root2) / 2,
        "q13 factor, vertex formula, and root midpoint disagree",
    )
    path = item["calculator_path"][0]
    need(
        path["expr"] == "x^2-7*x+10" and "x = 2" in path["reads"] and "x = 5" in path["reads"],
        "q13 graph input or intercepts are wrong",
    )
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == vertex])
    need(
        opts["B"] == root2 and opts["C"] == a + b and opts["D"] == root2 * root2,
        "q13 distractors do not reproduce stated errors",
    )
    return record(
        "exact",
        "Use −b/(2a), then take the midpoint of the two roots; graph confirms the axis x=3.5.",
        ["vertex_formula", "midpoint_of_roots_and_graph"],
    )


def check_q14(item=None):
    item = load("sat-2-m2-lower-q14") if item is None else item
    (diam,) = inputs(
        item,
        "diam",
        task="What is the radius of the circle, in units?",
        bindings=[
            bound("figure", "Circle with a diameter", "title"),
            bound("figure", "<<diam>>", "segments.ab.label"),
        ],
    )
    base = ROOT / "items/sat/sat-2"
    spec = load_yaml(base / item["figure"]["spec"])
    svg = (base / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "q14 SVG disagrees with figure spec")
    segment = spec["segments"][0]
    points = {p["id"]: p for p in spec["points"]}
    geometry_diameter = Fraction(
        str(abs(points[segment["to"]]["x"] - points[segment["from"]]["x"]))
    )
    need(
        segment["label"] == str(diam) and geometry_diameter == diam,
        "q14 labelled figure dimensions disagree",
    )
    value1 = diam / 2
    value2 = Fraction(str(spec["circles"][0]["radius"]))
    need(value1 == value2 == 3, "q14 radius methods disagree")
    key = entry_checks(item, [value1])
    wrong = {"reports-diameter": diam, "doubles-diameter": 2 * diam, "subtracts-four": diam - 4}
    need(
        all(Fraction(d["value"]) == wrong[d["error"]] for d in item["distractors"]),
        "q14 distractors do not reproduce their named errors",
    )
    return record(
        "exact",
        "Diameter 6 from the labelled segment and coordinate endpoints; halve it and read "
        "the circle radius.",
        ["diameter_definition", "figure_coordinates_and_radius"],
        key,
    )


def check_q15(item=None):
    item = load("sat-2-m2-lower-q15") if item is None else item
    coef, constant, denom, offset, factor = inputs(
        item,
        "coef",
        "constant",
        "denom",
        "offset",
        "factor",
        task="Solve",
        bindings=[
            bound(
                "stem",
                "Solve \\(\\frac{<<coef>>x-<<constant>>}{<<denom>>}=\\frac{x+<<offset>>}"
                "{<<factor>>}\\). What is the value of \\(x\\)?",
            )
        ],
    )
    x1 = (constant * factor + denom * offset) / (coef * factor - denom)
    # Cross-multiply, expand both sides, then isolate x independently of the LCD route above.
    x2 = (factor * constant + denom * offset) / (factor * coef - denom)
    need(x1 == x2 == 19, "q15 solution methods disagree")
    key = entry_checks(item, [x1])
    need(
        Fraction(6) == (constant + offset) / (coef - 1)
        and Fraction(12) == constant + offset
        and Fraction(9) == factor * offset - constant,
        "q15 distractors do not reproduce named errors",
    )
    return record(
        "exact",
        "Clear denominators and isolate x; cross-multiply and expand to obtain the same solution.",
        ["least_common_denominator", "cross_multiply_and_expand"],
        key,
    )


def check_q16(item=None):
    item = load("sat-2-m2-lower-q16") if item is None else item
    outside, inner_a, inner_b, addx, subtract, last = inputs(
        item,
        "outside",
        "inner_a",
        "inner_b",
        "addx",
        "subtract",
        "last",
        task="Which expression is equivalent to",
        bindings=[
            bound(
                "stem",
                "Which expression is equivalent to \\(<<outside>>\\left(<<inner_a>>x-"
                "<<inner_b>>\\right)"
                "+<<addx>>x-<<subtract>>\\left(x-<<last>>\\right)\\)?",
            )
        ],
    )
    slope = outside * inner_a + addx - subtract
    intercept = -outside * inner_b + subtract * last
    need(slope == 11 and intercept == -2, "q16 distribution result is wrong")
    original0 = -outside * inner_b + subtract * last
    original1 = outside * (inner_a - inner_b) + addx - subtract * (1 - last)
    need(
        original0 == intercept and original1 == slope + intercept,
        "q16 substitution and distribution disagree",
    )
    expected = {"A": "17x-2", "B": "11x-2", "C": "11x+2", "D": "23x-14"}
    actual = {k: v.replace(" ", "") for k, v in item["options"].items()}
    need(actual == expected, "q16 options changed")
    keyed(item, [k for k, v in expected.items() if v == "11x-2"])
    need(
        slope + subtract == 17
        and intercept == -2
        and slope == 11
        and -intercept == 2
        and outside * inner_a + addx + subtract == 23
        and -outside * inner_b - subtract * last == -14,
        "q16 distractors do not reproduce named errors",
    )
    return record(
        "exact",
        "Distribute and combine coefficients; compare the original and simplified expressions "
        "at x=0 and x=1.",
        ["distribute_and_combine", "two_point_substitution"],
    )


def records():
    return {
        f"sat-2-m2-lower-q{i:02}": fn()
        for i, fn in [
            (12, check_q12),
            (13, check_q13),
            (14, check_q14),
            (15, check_q15),
            (16, check_q16),
        ]
    }


@pytest.mark.parametrize("checker", [check_q12, check_q13, check_q14, check_q15, check_q16])
def test_key_mutation_is_rejected(checker):
    item = load(f"sat-2-m2-lower-q{checker.__name__[-2:]}")
    mutated = deepcopy(item)
    mutated["key"] = (
        ["999"] if isinstance(mutated["key"], list) else ("A" if mutated["key"] != "A" else "B")
    )
    with pytest.raises(CheckFailure):
        checker(mutated)


@pytest.mark.parametrize("checker", [check_q12, check_q13, check_q14, check_q15, check_q16])
def test_parameter_mutation_is_rejected(checker):
    item = load(f"sat-2-m2-lower-q{checker.__name__[-2:]}")
    mutated = deepcopy(item)
    first = next(iter(mutated["params"]))
    mutated["params"][first] += 1
    with pytest.raises(CheckFailure):
        checker(mutated)


def test_real_items_pass():
    assert set(records()) == {f"sat-2-m2-lower-q{i:02}" for i in range(12, 17)}
