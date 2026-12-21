"""Independent checks for the assigned SAT-2 lower-module items."""
from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from pathlib import Path

import pytest
from apcy import sat_figures
from sat_form_checks import CheckFailure, bound, entry_checks, inputs, keyed, load, load_yaml, need, numeric_options, record

ROOT = Path(__file__).resolve().parents[1]


def check_q13(item=None):
    item = load("sat-2-m2-lower-q13") if item is None else item
    a, b, c = inputs(item, "a", "b", "c", task="What is the sole real solution of", bindings=[
        bound("stem", r"The graph of \(y=x^<<power>>-<<a>>x+<<b>>/<<c>>\) is tangent to the x-axis. What is the sole real solution of \(x^<<power>>-<<a>>x+<<b>>/<<c>>=<<zero>>\)?"),
        bound("path", "x^2-7*x+12.25", ""),
    ])
    disc = a*a - 4*b/c
    root = a/2
    need(disc == 0 and root == Fraction(7, 2), "q13 does not have the stated repeated root")
    need(item["calculator_path"] == [{"op": "plot", "expr": "x^2-7*x+12.25", "reads": "The graph touches the x-axis at x = 3.5, consistent with the repeated root."}], "q13 plot path mismatch")
    opts = numeric_options(item)
    need(opts == {"A": Fraction(7,2), "B": Fraction(7), "C": Fraction(49,4), "D": Fraction(7,4)}, "q13 numeric choices/order mismatch")
    keyed(item, [k for k, v in opts.items() if v == root])
    return record("exact", "Zero discriminant and completing the square identify the repeated root; the plot confirms tangency.", ["discriminant_and_root_formula", "complete_square_and_graph"])


def check_q14(item=None):
    item = load("sat-2-m2-lower-q14") if item is None else item
    diam, distance, radius = inputs(item, "diam", "distance", "radius", task="What is the radius of the circle centered at Q, in units?", bindings=[
        bound("stem", r"The two circles are externally tangent at P. Their centers are O and Q, and the distance between the centers is \(<<distance>>\) units. The diameter of the circle centered at O is \(<<diam>>\) units."),
        bound("stem", "What is the radius of the circle centered at Q, in units?"),
        bound("figure", "Externally tangent circles", "title"), bound("figure", "<<distance>>", "segments.oq.label"), bound("figure", "<<radius>>", "segments.op.label"),
    ])
    spec = load_yaml(ROOT / item["figure"]["spec"])
    svg = (ROOT / item["figure"]["svg"]).read_text()
    need(sat_figures.check_svg(spec, svg) == [], "q14 figure mismatch")
    need(any(p.get("id") == "o" and p.get("label") == "O" for p in spec["points"]), "q14 figure does not mark center O")
    points = {p["id"]: p for p in spec["points"]}
    radii = {c["center"]: Fraction(str(c["radius"])) for c in spec["circles"]}
    center_dist = abs(Fraction(str(points["q"]["x"])) - Fraction(str(points["o"]["x"])))
    known, answer = diam/2, distance-diam/2
    need(known == radius, "q14 radius parameter mismatch")
    need(center_dist == distance and radii == {"o": known, "q": answer} and answer == 7, "q14 tangency dimensions disagree")
    need("center O" in item["figure"]["long_description"], "q14 description omits center O")
    key = entry_checks(item, [answer])
    wrong = {"reports-center-distance": distance, "adds-known-radius": distance+known, "halves-center-distance": distance/2}
    need(all(Fraction(d["value"]) == wrong[d["error"]] for d in item["distractors"]), "q14 distractors mismatch")
    return record("exact", "External tangency makes the center distance the sum of radii; the marked diameter supplies the known radius.", ["tangency_radius_sum", "coordinate_distance_and_figure_radii"], key)


def check_q16(item=None):
    item = load("sat-2-m2-lower-q16") if item is None else item
    a,b,c,d,e,f,g,h = inputs(item,"a","b","c","d","e","f","g","h",task="Which expression is equivalent to",bindings=[
        bound("stem",r"Which expression is equivalent to \(<<a>>(<<b>>x-<<c>>)-<<d>>(<<e>>x+<<f>>)+<<g>>x-<<h>>\)?")])
    slope = a*b-d*e+g
    intercept = -a*c-d*f-h
    at1 = a*(b-c)-d*(e+f)+g-h
    need((slope,intercept,at1)==(8,-25,-17) and at1==slope+intercept, "q16 expansion/substitution mismatch")
    expected={"A":"4x − 25","B":"8x − 25","C":"8x − 1","D":"−25"}
    need(item["options"]==expected,"q16 options mismatch")
    keyed(item,["B"])
    # Each named error is evaluated from the source coefficients.
    need(a*b-d*e-h == 4 and a*b-d*e+f-h == 8 and -a*c+d*f-h == -1 and a*b-d*e-g == 0, "q16 distractor arithmetic mismatch")
    return record("exact", "Distributing and collecting coefficients agrees with direct evaluation at x=1.", ["distribution_and_collection", "coefficient_and_constant_evaluation"])


def records():
    return {"sat-2-m2-lower-q13":check_q13(),"sat-2-m2-lower-q14":check_q14(),"sat-2-m2-lower-q16":check_q16()}


@pytest.mark.parametrize("checker",[check_q13,check_q14,check_q16])
def test_key_mutation_is_rejected(checker):
    item=load(f"sat-2-m2-lower-q{checker.__name__[-2:]}")
    changed=deepcopy(item); changed["key"]=["999"] if isinstance(changed["key"],list) else ("A" if changed["key"]!="A" else "B")
    with pytest.raises(CheckFailure): checker(changed)

@pytest.mark.parametrize("checker",[check_q13,check_q14,check_q16])
def test_parameter_mutation_is_rejected(checker):
    item=load(f"sat-2-m2-lower-q{checker.__name__[-2:]}")
    changed=deepcopy(item); name=next(iter(changed["params"])); changed["params"][name]+=1
    with pytest.raises(CheckFailure): checker(changed)


def test_real_items_pass():
    assert len(records())==3
