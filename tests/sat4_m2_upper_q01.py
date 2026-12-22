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
                r"\(<<outer>>(<<coef1>>x+<<const1>>)-<<outer2>>(<<coef2>>x-<<const2>>)\)?",
            )
        ],
    )
    xcoef, const = outer * c1 - outer2 * c2, outer * n1 + outer2 * n2
    need(
        (xcoef, const) == (4, 23) and outer * (c1 + n1) - outer2 * (c2 - n2) == xcoef + const,
        "distribution differs",
    )
    need(
        (outer * c1, outer * n1, -outer2 * c2, outer2 * n2) == (10, 15, -6, 8),
        "term contributions differ",
    )
    opts = i["options"]
    need(
        opts == {"A": r"\(4x+15\)", "B": r"\(16x+23\)", "C": r"\(4x+7\)", "D": r"\(4x+23\)"},
        "options differ",
    )
    keyed(i, [k for k, v in opts.items() if v == r"\(4x+23\)"])
    wrong = {
        "omits-second-constant": r"\(4x+15\)",
        "adds-x-coefficients": r"\(16x+23\)",
        "subtracts-distributed-constant": r"\(4x+7\)",
    }
    for d in i["distractors"]:
        need(opts[d["option"]] == wrong[d["error"]], f"{d['error']} differs")
    return record(
        "exact",
        "distribute and combine like terms",
        ["termwise distribution", "evaluate at x=0 and x=1"],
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
    need((a, b, c, d, x, y, total) == (2, 1, 10, -1, 3, 4, 7), "system solution differs")
    need(
        a * x + b * y == c and x - y == d and (a + b) * x == c + b * d,
        "system verification differs",
    )
    opts = numeric_options(i)
    need(
        opts == {"A": Fraction(7), "B": Fraction(8), "C": Fraction(10), "D": Fraction(13)},
        "options differ",
    )
    keyed(i, [k for k, v in opts.items() if v == total])
    wrong = {
        "adds-instead-of-substituting": c - 2,
        "reports-equation-total": c,
        "adds-right-side-and-difference": c + 3,
    }
    for z in i["distractors"]:
        need(opts[z["option"]] == wrong[z["error"]], f"{z['error']} differs")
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
        opts == {"A": Fraction(-3), "B": Fraction(0), "C": Fraction(4), "D": Fraction(9)},
        "options differ",
    )
    keyed(i, [z for z, v in opts.items() if v == left])
    wrong = {
        "reports-axis-origin": Fraction(0),
        "reports-horizontal-distance": Fraction(4),
        "selects-right-intersection": right + 4,
    }
    for z in i["distractors"]:
        need(opts[z["option"]] == wrong[z["error"]], f"{z['error']} differs")
    return record(
        "exact",
        "solve and read the graph intersections",
        ["square root displacement", "substitute x values in displayed function"],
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
