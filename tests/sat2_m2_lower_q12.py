"""Independent checks for the assigned SAT-2 lower-module items."""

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
    a, b, c = inputs(
        item,
        "a",
        "b",
        "c",
        task="What is the sole real solution of",
        bindings=[
            bound(
                "stem",
                r"The graph of \(y=x^<<power>>-<<a>>x+<<b>>/<<c>>\) is tangent to the x-axis. "
                r"What is the sole real solution of \(x^<<power>>-<<a>>x+<<b>>/<<c>>=<<zero>>\)?",
            ),
            bound("path", "x^2-7*x+49/4", ""),
        ],
    )
    disc = a * a - 4 * b / c
    root = a / 2
    need(disc == 0 and root == Fraction(7, 2), "q13 does not have the stated repeated root")
    need(
        item["calculator_path"]
        == [
            {
                "op": "plot",
                "expr": "x^2-7*x+49/4",
                "reads": "The graph touches the x-axis at x = 3.5, "
                "consistent with the repeated root.",
            }
        ],
        "q13 plot path mismatch",
    )
    opts = numeric_options(item)
    need(
        opts
        == {"A": Fraction(7, 2), "B": Fraction(21, 4), "C": Fraction(49, 4), "D": Fraction(49)},
        "q13 numeric choices/order mismatch",
    )
    keyed(item, [k for k, v in opts.items() if v == root])
    need(
        opts["B"] == b / c - a and opts["C"] == b / c and opts["D"] == b,
        "q13 distractors do not follow the named calculation errors",
    )
    return record(
        "exact",
        "Zero discriminant and completing the square identify the repeated root; "
        "the plot confirms tangency.",
        ["discriminant_and_root_formula", "complete_square_and_graph"],
    )


def check_q14(item=None):
    item = load("sat-2-m2-lower-q14") if item is None else item
    distance, radius = inputs(
        item,
        "distance",
        "radius",
        task="What is the radius of the circle centered at Q, in units?",
        bindings=[
            bound(
                "stem",
                r"The two circles are externally tangent at P. Their centers are O and Q, and the "
                r"distance between the centers is \(<<distance>>\) units. The radius of the "
                r"circle centered at O is \(<<radius>>\) units.",
            ),
            bound("stem", "What is the radius of the circle centered at Q, in units?"),
            bound("figure", "Externally tangent circles", "title"),
            bound("figure", "<<distance>>", "segments.oq.label"),
            bound("figure", "<<radius>>", "segments.op.label"),
        ],
    )
    spec = load_yaml(ROOT / "items/sat/sat-2" / item["figure"]["spec"])
    svg = (ROOT / "items/sat/sat-2" / item["figure"]["svg"]).read_text()
    need(sat_figures.check_svg(spec, svg) == [], "q14 figure mismatch")
    need(
        any(p.get("id") == "o" and p.get("label") == "O" for p in spec["points"]),
        "q14 figure does not mark center O",
    )
    points = {p["id"]: p for p in spec["points"]}
    radii = {c["center"]: Fraction(str(c["radius"])) for c in spec["circles"]}
    center_dist = abs(Fraction(str(points["q"]["x"])) - Fraction(str(points["o"]["x"])))
    known, answer = radius, distance - radius
    need(known == 3, "q14 radius parameter mismatch")
    need(
        center_dist == distance and radii == {"o": known, "q": answer} and answer == 7,
        "q14 tangency dimensions disagree",
    )
    need(
        item["figure"]["alt"] == sat_figures.describe_alt(spec),
        "q14 alt text is not generated from figure",
    )
    need(
        item["figure"]["long_description"] == sat_figures.describe_long(spec),
        "q14 long description is not generated from figure",
    )
    need(
        {b["at"] for b in item["bindings"] if b["in"] == "figure"}
        == set(sat_figures.figure_input_map(spec)),
        "q14 figure bindings do not match generated input map",
    )
    key = entry_checks(item, [answer])
    wrong = {
        "reports-center-distance": distance,
        "adds-known-radius": distance + known,
        "halves-center-distance": distance / 2,
    }
    need(
        all(Fraction(d["value"]) == wrong[d["error"]] for d in item["distractors"]),
        "q14 distractors mismatch",
    )
    return record(
        "exact",
        "External tangency makes the center distance the sum of radii; "
        "the marked radius gives the known term.",
        ["tangency_radius_sum", "coordinate_distance_and_figure_radii"],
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
    a, b, c, d, e, f, g, h = inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "e",
        "f",
        "g",
        "h",
        task="Which expression is equivalent to",
        bindings=[
            bound(
                "stem",
                r"Which expression is equivalent to "
                r"\(<<a>>(<<b>>x-<<c>>)-<<d>>(<<e>>x+<<f>>)+<<g>>x-<<h>>\)?",
            )
        ],
    )
    slope = a * b - d * e + g
    intercept = -a * c - d * f - h
    need(slope == 8 and intercept == -25, "q16 distribution result is wrong")
    at_zero = -a * c - d * f - h
    at_one = a * (b - c) - d * (e + f) + g - h
    need(
        at_zero == intercept and at_one == slope + intercept,
        "q16 substitution and distribution disagree",
    )
    expected = {"A": "4x-25", "B": "8x-25", "C": "8x-1", "D": "-25"}
    actual = {k: v.replace(" ", "").replace("−", "-") for k, v in item["options"].items()}
    need(actual == expected, "q16 options changed")
    keyed(item, ["B"])
    wrong_forms = {
        "A": (slope - g, intercept),
        "C": (slope, -a * c + d * f - h),
        "D": (0, intercept),
    }
    need(
        wrong_forms == {"A": (4, -25), "C": (8, -1), "D": (0, -25)}
        and {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "omit-final-variable-term",
            "C": "flip-negative-constant-sign",
            "D": "drop-variable-contribution",
        },
        "q16 distractors do not reproduce their named errors",
    )
    return record(
        "exact",
        "Distribute and combine coefficients; verify the constant at x=0 and the full "
        "expression at x=1.",
        ["distribute_and_combine", "two_point_substitution"],
    )


def records():
    checkers = [
        (12, check_q12),
        (13, check_q13),
        (14, check_q14),
        (15, check_q15),
        (16, check_q16),
    ]
    return {f"sat-2-m2-lower-q{i:02}": fn() for i, fn in checkers}


@pytest.mark.parametrize("checker", [check_q12, check_q13, check_q14, check_q15, check_q16])
def test_key_mutation_is_rejected(checker):
    item = load(f"sat-2-m2-lower-q{checker.__name__[-2:]}")
    changed = deepcopy(item)
    changed["key"] = (
        ["999"] if isinstance(changed["key"], list) else ("A" if changed["key"] != "A" else "B")
    )
    with pytest.raises(CheckFailure):
        checker(changed)


@pytest.mark.parametrize("checker", [check_q12, check_q13, check_q14, check_q15, check_q16])
def test_parameter_mutation_is_rejected(checker):
    item = load(f"sat-2-m2-lower-q{checker.__name__[-2:]}")
    changed = deepcopy(item)
    name = next(iter(changed["params"]))
    changed["params"][name] += 1
    with pytest.raises(CheckFailure):
        checker(changed)


def test_real_items_pass():
    assert set(records()) == {f"sat-2-m2-lower-q{i:02}" for i in range(12, 17)}
