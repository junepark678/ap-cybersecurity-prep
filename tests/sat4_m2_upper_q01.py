"""Independent checks for SAT-4 m2-upper q01–q05."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
from apcy import sat_figures
from apcy.yamlio import load_yaml
from sat_form_checks import CheckFailure, bound, inputs, keyed, load, need, numeric_options, record

ITEMS = Path("items/sat/sat-4")


def q01(i: dict[str, Any]) -> dict[str, Any]:
    outer, c1, n1, outer2, c2, n2 = inputs(
        i,
        "outer",
        "coef1",
        "const1",
        "outer2",
        "coef2",
        "const2",
        task="Which expression",
        bindings=[
            bound(
                "stem",
                r"Which expression is equivalent to "
                r"\(<<outer>>(<<coef1>>x-<<const1>>)+<<outer2>>(<<coef2>>x+<<const2>>)\)?",
            )
        ],
    )
    coef = outer * c1 + outer2 * c2
    const = -outer * n1 + outer2 * n2
    expected_values = (5, 3, 4, 2, 2, 7, 19, -6)
    need((outer, c1, n1, outer2, c2, n2, coef, const) == expected_values, "distribution differs")
    expanded = outer * (c1 * 2 - n1) + outer2 * (c2 * 2 + n2)
    need(expanded == coef * 2 + const, "substitution check differs")
    opts = i["options"]
    expected = {
        "A": r"\(15x-6\)",
        "B": r"\(19x+6\)",
        "C": r"\(18x-6\)",
        "D": r"\(19x-6\)",
    }
    need(opts == expected, "options differ")
    keyed(i, [key for key, value in opts.items() if value == r"\(19x-6\)"])
    wrong = {
        "omits-second-x-term": r"\(15x-6\)",
        "constant-sign-error": r"\(19x+6\)",
        "coefficient-minus-one": r"\(18x-6\)",
    }
    for distractor in i["distractors"]:
        need(opts[distractor["option"]] == wrong[distractor["error"]], "distractor differs")
        notes = {
            "Omitting the 4x term from 2(2x+7) leaves 15x−6.",
            "Taking the absolute value of the combined constant −6 gives 19x+6.",
            "Reducing the x coefficient by 1 while keeping the constants gives 18x−6.",
        }
        need(distractor["note"] in notes, "distractor note differs")
    return record(
        "exact",
        "distribute and combine like terms",
        ["termwise distribution", "evaluate both expressions at x=2"],
    )


def q02(i: dict[str, Any]) -> dict[str, Any]:
    a, b, c, d = inputs(
        i,
        "a",
        "b",
        "c",
        "d",
        task="What is the value of",
        bindings=[
            bound(
                "stem",
                r"The solution to the system \(<<a>>x+<<b>>y=<<c>>\) and "
                r"\(x-y=<<d>>\) is \((x,y)\). What is the value of \(x+y\)?",
            )
        ],
    )
    # From x-y=d, y=x-d; substitute into the first equation.
    x = Fraction(c + b * d, a + b)
    y = x - d
    total = x + y
    need((a, b, c, d, x, y, total) == (2, 1, -7, 1, -2, -3, -5), "system solution differs")
    need(
        a * x + b * y == c and x - y == d and (a + b) * x == c + b * d,
        "system verification differs",
    )
    opts = numeric_options(i)
    need(
        opts == {"A": Fraction(-5), "B": Fraction(-2), "C": Fraction(1), "D": Fraction(5)},
        "options differ",
    )
    keyed(i, [k for k, v in opts.items() if v == total])
    wrong = {
        "reports-x-only": x,
        "reports-x-minus-y": x-y,
        "adds-coordinate-magnitudes": abs(x)+abs(y),
    }
    for z in i["distractors"]:
        need(opts[z["option"]] == wrong[z["error"]], f"{z['error']} differs")
        expected_notes = {
            "reports-x-only": "Reports x=−2 without adding y.",
            "reports-x-minus-y": "Reports x−y=1 instead of adding the coordinates.",
            "adds-coordinate-magnitudes": "Adds |−2|+|−3|=5 instead of the signed coordinates.",
        }
        need(z["note"] == expected_notes[z["error"]], f"{z['error']} note differs")
    return record(
        "exact",
        "linear elimination and substitution",
        ["substitute y=x-d", "eliminate y and verify both equations"],
    )


def q03(i: dict[str, Any]) -> dict[str, Any]:
    r, angle = inputs(
        i,
        "r",
        "angle",
        task="What is the area, in square meters, of that section?",
        bindings=[
            bound(
                "stem",
                "A circular planting bed has radius <<r>> meters. A wedge-shaped section is "
                "marked by a central angle of <<angle>> degrees in the figure. What is the "
                "area, in square meters, of that section?",
            ),
            bound("figure", "Circular planting bed", "title"),
            bound("figure", "<<r>>", "segments.oa.label"),
            bound("figure", "<<angle>>°", "angles.aob.label"),
        ],
    )
    spec = load_yaml(ITEMS / i["figure"]["spec"])
    svg = (ITEMS / i["figure"]["svg"]).read_text()
    need(sat_figures.check_svg(spec, svg) == [], "figure SVG differs from source")
    pts = {p["id"]: (Fraction(p["x"]), Fraction(p["y"])) for p in spec["points"]}
    oa2 = sum((pts["A"][j] - pts["O"][j]) ** 2 for j in (0, 1))
    need(oa2 == r * r and spec["circles"][0]["radius"] == r, "figure radius differs")
    area = Fraction(angle, 360) * r * r
    need((r, angle, area) == (12, 120, 48), "sector coefficient differs")
    opts = i["options"]
    need(opts == {"A": "12π", "B": "24π", "C": "36π", "D": "48π"}, "options differ")
    keyed(i, [k for k, v in opts.items() if v == f"{area}π"])
    wrong = {
        "uses-radius-in-area": r,
        "halves-sector-fraction": area / 2,
        "uses-quarter-circle": r * r / 4,
    }
    for z in i["distractors"]:
        need(Fraction(opts[z["option"]][:-1]) == wrong[z["error"]], f"{z['error']} differs")
    return record(
        "exact",
        "sector fraction times circle area from figure radius",
        ["angle/360 times πr²", "120° is one third of 144π"],
    )


def q04(i: dict[str, Any]) -> dict[str, Any]:
    rate, minutes, elapsed = inputs(
        i,
        "rate",
        "minutes",
        "elapsed",
        task="how many liters does it dispense in 15 minutes?",
        bindings=[
            bound(
                "stem",
                "A dispenser fills a container at a constant rate of <<rate>> liters every "
                "<<minutes>> minutes. At this rate, how many liters does it dispense in "
                "<<elapsed>> minutes?",
            )
        ],
    )
    ans = Fraction(rate * elapsed, minutes)
    per_min = Fraction(rate, minutes)
    need(
        (rate, minutes, elapsed, ans) == (42, 6, 15, 105) and per_min * minutes == rate,
        "rate calculation differs",
    )
    opts = numeric_options(i)
    need(
        opts == {"A": Fraction(84), "B": Fraction(98), "C": Fraction(105), "D": Fraction(112)},
        "options differ",
    )
    keyed(i, [k for k, v in opts.items() if v == ans])
    for z in i["distractors"]:
        elapsed_wrong = {
            "uses-twelve-minute-interval": 12,
            "uses-fourteen-minute-interval": 14,
            "uses-sixteen-minute-interval": 16,
        }[z["error"]]
        need(opts[z["option"]] == per_min * elapsed_wrong, f"{z['error']} differs")
    need(
        i["calculator_path"][0]["expr"] == "42/6*15"
        and Fraction(i["calculator_path"][0]["reads"]) == ans,
        "calculator path differs",
    )
    return record(
        "exact",
        "constant rate scaling",
        ["liters per minute times duration", "scale measured interval by 15/6"],
    )


def q05(i: dict[str, Any]) -> dict[str, Any]:
    h, k, p, target = inputs(
        i,
        "h",
        "k",
        "power",
        "target",
        task=r"What is the smaller \(x\)-coordinate of a point on the graph where \(g(x)=1\)?",
        bindings=[
            bound(
                "stem",
                r"What is the smaller \(x\)-coordinate of a point on the graph where "
                r"\(g(x)=<<target>>\)?",
            ),
            bound("figure", "(x-<<h>>)^<<power>>-<<k>>", "curves.g.expr"),
            bound("figure", "y = g(x)", "curves.g.label"),
        ],
    )
    spec = load_yaml(ITEMS / i["figure"]["spec"])
    svg = (ITEMS / i["figure"]["svg"]).read_text()
    need(sat_figures.check_svg(spec, svg) == [], "graph SVG differs from source")
    curve = spec["curves"][0]
    need(
        curve["expr"] == f"(x-{int(h)})^{int(p)}-{int(k)}" and curve["domain"] == [-4, 5],
        "graph equation/domain differs",
    )
    need(
        spec["points"] == [{"curve": "g", "x": -3, "y": 1}, {"curve": "g", "x": 5, "y": 1}],
        "marked graph readings differ",
    )
    dx2 = target + k
    need(dx2 == 16 and p == 2 and h == 1, "intersection values differ")
    # Solve the displayed quadratic and independently substitute both roots.
    left = h - 4
    right = h + 4
    need(
        (left, right) == (-3, 5)
        and (left - h) ** 2 - k == target
        and (right - h) ** 2 - k == target,
        "graph intersections differ",
    )
    opts = numeric_options(i)
    need(
        opts == {"A": Fraction(-3), "B": Fraction(0), "C": Fraction(4), "D": Fraction(5)},
        "options differ",
    )
    keyed(i, [z for z, v in opts.items() if v == left])
    wrong = {
        "reports-axis-origin": Fraction(0),
        "reports-horizontal-distance": Fraction(4),
        "selects-right-intersection": right,
    }
    for z in i["distractors"]:
        need(opts[z["option"]] == wrong[z["error"]], f"{z['error']} differs")
    return record(
        "exact",
        "read both marked graph intersections and compare signed coordinates",
        ["compare -3 and 5", "substitute both coordinates in the displayed function"],
    )


CHECKS = {f"sat-4-m2-upper-q{n:02}": fn for n, fn in enumerate((q01, q02, q03, q04, q05), 1)}


def records() -> dict[str, dict[str, Any]]:
    return {name: fn(load(name)) for name, fn in CHECKS.items()}


def test_real_items_pass() -> None:
    assert set(records()) == set(CHECKS)


@pytest.mark.parametrize("item_id", sorted(CHECKS))
def test_changed_key_fails(item_id: str) -> None:
    item = load(item_id)
    item["key"] = "A" if item["key"] != "A" else "B"
    with pytest.raises(CheckFailure):
        CHECKS[item_id](item)


@pytest.mark.parametrize("item_id", sorted(CHECKS))
def test_changed_param_fails(item_id: str) -> None:
    item = load(item_id)
    item["params"][next(iter(item["params"]))] += 1
    with pytest.raises(CheckFailure):
        CHECKS[item_id](item)
