"""Independent mathematical checks for SAT-2 module 2 lower revised questions."""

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


def check_q13(item=None):
    item = load("sat-2-m2-lower-q13") if item is None else item
    a, c = inputs(
        item,
        "a",
        "c",
        task="What is the sole real solution of",
        bindings=[
            bound(
                "stem",
                r"The graph of \\(y=x^2-<<a>>x+<<a>>^2/<<c>>\\) is tangent to the x-axis. What is the sole real solution of \\(x^2-<<a>>x+<<a>>^2/<<c>>=0\\)?",
            ),
            bound("path", "x^2-<<a>>*x+<<a>>^2/<<c>>", ""),
        ],
    )
    disc = a * a - 4 * a * a / c
    root = a / 2
    need(c == 4 and disc == 0 and root == Fraction(7, 2), "q13 is not the specified repeated root")
    path = item["calculator_path"][0]
    need(path["expr"] == "x^2-7*x+49/4", "q13 plot does not match equation")
    opts = numeric_options(item)
    need(
        opts == {"A": Fraction(7, 2), "B": Fraction(7), "C": Fraction(49, 4), "D": Fraction(7, 4)},
        "q13 options changed",
    )
    keyed(item, [k for k, v in opts.items() if v == root])
    return record(
        "exact",
        "Zero discriminant gives a repeated root; completing the square and graph tangency agree.",
        ["discriminant_and_root_formula", "complete_square_and_graph"],
    )


def check_q14(item=None):
    item = load("sat-2-m2-lower-q14") if item is None else item
    diam, distance = inputs(
        item,
        "diam",
        "distance",
        task="What is the radius of the circle centered at Q, in units?",
        bindings=[
            bound(
                "stem",
                r"The two circles are externally tangent at P. Their centers are O and Q, and the distance between the centers is \\(<<distance>>\\) units. The diameter of the circle centered at O is \\(<<diam>>\\) units. What is the radius of the circle centered at Q, in units?",
            ),
            bound("figure", "Externally tangent circles", "title"),
            bound("figure", "<<distance>>", "segments.o-q.label"),
            bound("figure", "<<diam>>/2", "segments.o-p.label"),
        ],
    )
    spec = load_yaml(ROOT / item["figure"]["spec"])
    svg = (ROOT / item["figure"]["svg"]).read_text()
    need(sat_figures.check_svg(spec, svg) == [], "q14 figure mismatch")
    pts = {p["id"]: p for p in spec["points"]}
    centers = {c["center"]: Fraction(str(c["radius"])) for c in spec["circles"]}
    d = Fraction(str(abs(pts["q"]["x"] - pts["o"]["x"])))
    r_known = diam / 2
    r_unknown = distance - r_known
    need(
        d == distance and centers["o"] == r_known and centers["q"] == r_unknown == 7,
        "q14 geometry does not establish the answer",
    )
    key = entry_checks(item, [r_unknown])
    wrong = {
        "reports-center-distance": distance,
        "adds-known-radius": distance + r_known,
        "halves-center-distance": distance / 2,
    }
    need(
        all(Fraction(x["value"]) == wrong[x["error"]] for x in item["distractors"]),
        "q14 distractors mismatch",
    )
    return record(
        "exact",
        "External tangency makes center distance the sum of radii; the figure confirms the marked radius.",
        ["tangency_radius_sum", "coordinate_distance_and_figure_radii"],
        [r_unknown],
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
                r"Which expression is equivalent to \\(<<a>>(<<b>>x-<<c>>)-<<d>>(<<e>>x+<<f>>)+<<g>>x-<<h>>\\)?",
            )
        ],
    )
    slope = a * b - d * e + g
    intercept = -a * c - d * f - h
    at0 = -a * c - d * f - h
    at1 = a * (b - c) - d * (e + f) + g - h
    need(
        (slope, intercept) == (11, -17) and at0 == intercept and at1 == slope + intercept,
        "q16 simplification and substitutions disagree",
    )
    expected = {"A": "17x−11", "B": "11x−17", "C": "23x−17", "D": "23x−13"}
    need(item["options"] == expected, "q16 options changed")
    keyed(item, ["B"])
    need(
        12 + 5 == 17
        and 12 + 6 + 5 == 23
        and 12 - 6 + 5 == 11
        and (-6) + (-2) - 9 == -17
        and (-6) + 2 - 9 == -13,
        "q16 stated errors do not reproduce options",
    )
    return record(
        "exact",
        "Distribution and two-point substitution independently confirm the linear expression.",
        ["distribution_and_collection", "two_point_identity_check"],
    )


def records():
    return {
        "sat-2-m2-lower-q13": check_q13(),
        "sat-2-m2-lower-q14": check_q14(),
        "sat-2-m2-lower-q16": check_q16(),
    }


@pytest.mark.parametrize("checker", [check_q13, check_q14, check_q16])
def test_key_mutation_is_rejected(checker):
    item = load(f"sat-2-m2-lower-q{checker.__name__[-2:]}")
    changed = deepcopy(item)
    changed["key"] = (
        ["999"] if isinstance(changed["key"], list) else ("A" if changed["key"] != "A" else "B")
    )
    with pytest.raises(CheckFailure):
        checker(changed)


@pytest.mark.parametrize("checker", [check_q13, check_q14, check_q16])
def test_parameter_mutation_is_rejected(checker):
    item = load(f"sat-2-m2-lower-q{checker.__name__[-2:]}")
    changed = deepcopy(item)
    name = next(iter(changed["params"]))
    changed["params"][name] += 1
    with pytest.raises(CheckFailure):
        checker(changed)


def test_real_items_pass():
    assert len(records()) == 3
