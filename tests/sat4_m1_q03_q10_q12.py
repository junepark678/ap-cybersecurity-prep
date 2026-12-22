"""Independent checks for assigned SAT-4 module 1 items 3, 10, and 12."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from math import comb
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_figures

ROOT = Path(__file__).resolve().parents[1]


def q03(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q03") if item is None else item
    pp, pt, cp, ct = checks.inputs(
        item,
        "practice_pass",
        "practice_total",
        "comparison_pass",
        "comparison_total",
        task="Which conclusion about the program is best supported by the study?",
        bindings=[
            checks.bound(
                "stem",
                "In a randomized study, <<practice_pass>> of <<practice_total>> participants "
                "assigned to a practice program passed a skills check. In a comparison group, "
                "<<comparison_pass>> of <<comparison_total>> passed. Which conclusion about "
                "the program is best supported by the study?",
            )
        ],
    )
    pr, cr = Fraction(pp, pt), Fraction(cp, ct)
    checks.need(
        (pr, cr, 100 * (pr - cr)) == (Fraction(7, 8), Fraction(3, 5), Fraction(55, 2)),
        "observed rates or difference differ",
    )
    # Conditional randomization tail, summing hypergeometric allocations.
    total_passes, n_practice, n_all = pp + cp, pt, pt + ct
    tail = Fraction(
        sum(
            comb(int(total_passes), k) * comb(int(n_all - total_passes), int(n_practice - k))
            for k in range(int(pp), int(min(n_practice, total_passes)) + 1)
        ),
        comb(int(n_all), int(n_practice)),
    )
    checks.need(
        Fraction(23, 10000) < tail < Fraction(25, 10000),
        "chance-tail calculation differs from about 0.24%",
    )
    checks.need("randomized study" in item["stem"][0]["text"], "random assignment missing")
    checks.keyed(item, ["B"])
    checks.need("not causation" in item["options"]["C"], "C no longer asserts association only")
    checks.need("all populations" in item["options"]["D"], "D no longer overgeneralizes")
    return checks.record(
        "exact",
        f"rates {pr} and {cr}; difference 27.5 points; conditional tail {float(tail):.5%}",
        ["compare group rates", "conditional hypergeometric randomization tail"],
    )


def q10(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q10") if item is None else item
    (rate, initial) = checks.inputs(
        item,
        "rate",
        "initial",
        task="What output does the line predict when the setting is zero?",
        bindings=[checks.bound("figure", "<<rate>>*x+<<initial>>", "curves.output.expr")],
    )
    checks.need((rate, initial) == (3, 1), "line parameters changed")
    base = ROOT / "items/sat/sat-4"
    spec = checks.load_yaml(base / item["figure"]["spec"])
    svg = (base / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG differs from figure spec")
    checks.need(spec["curves"][0]["expr"] == f"{rate}*x+{initial}", "plotted function differs")
    checks.need(
        spec["points"]
        == [
            {
                "curve": "output",
                "x": x,
                "y": rate * x + initial,
                "mark": "filled",
                "label": {"text": f"({x}, {rate * x + initial})", "dx": dx, "dy": dy},
            }
            for x, dx, dy in ((1, 8, -8), (4, -48, 14))
        ],
        "plotted source points differ from line",
    )
    y0 = 4 - rate
    checks.need(
        y0 == initial == 1 and (13 - 4) / (4 - 1) == rate, "two-point line inference disagrees"
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == y0])
    checks.need(opts["D"] == 13, "endpoint output differs")
    checks.need("plotted output 13" in item["distractors"][-1]["note"], "D error note differs")
    return checks.record(
        "exact",
        "(13−4)/(4−1)=3; 4−3=1",
        ["infer slope then back-extrapolate", "solve intercept from either labeled point"],
        [y0],
    )


def q12(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q12") if item is None else item
    a, b = checks.inputs(
        item,
        "radicand_shift",
        "line_shift",
        task="What is the x-coordinate of their intersection?",
        bindings=[
            checks.bound(
                "stem",
                "A graphing calculator displays \\(y=\\sqrt{x+<<radicand_shift>>}\\) "
                "and \\(y=x-<<line_shift>>\\). What is the x-coordinate of their intersection?",
            )
        ],
    )
    checks.need((a, b) == (2, 4), "radical or line parameter changed")
    # Equality and squared equation yield candidates 2,7; domain/sign check rejects 2.
    roots = [Fraction(2), Fraction(7)]
    checks.need(all(r * r - 9 * r + 14 == 0 for r in roots), "factored candidates fail")
    checks.need(
        Fraction(7) >= b and (7 - b) ** 2 == 7 + a and 7 - b == 3, "valid candidate fails originals"
    )
    checks.need(Fraction(2) < b and (2 - b) != 2, "extraneous candidate not rejected")
    checks.keyed(item, ["C"])
    opts = checks.numeric_options(item)
    wrong = {
        "uses-extraneous-squared-root": Fraction(2),
        "reports-ordinate": Fraction(3),
        "uses-discriminant-instead-of-square-root": Fraction(17),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    expected = ["sqrt(x+2)", "x-4", "sqrt(x+2)-(x-4)"]
    checks.need(
        [p["expr"] for p in item["calculator_path"]] == expected,
        "calculator plots differ from source equations",
    )
    return checks.record(
        "exact",
        "square to candidates 2,7; verify domain and original equality gives 7",
        ["factor equality after squaring", "graph both original functions and verify crossing"],
        [Fraction(7)],
    )


def records() -> dict[str, dict[str, Any]]:
    return {"sat-4-m1-q03": q03(), "sat-4-m1-q10": q10(), "sat-4-m1-q12": q12()}


def test_real_items():
    assert set(records()) == {"sat-4-m1-q03", "sat-4-m1-q10", "sat-4-m1-q12"}


@pytest.mark.parametrize("fn", [q03, q10, q12])
def test_key_mutation_rejected(fn):
    item = deepcopy(
        checks.load({q03: "sat-4-m1-q03", q10: "sat-4-m1-q10", q12: "sat-4-m1-q12"}[fn])
    )
    item["key"] = "A" if item["key"] != "A" else "B"
    with pytest.raises(checks.CheckFailure):
        fn(item)


@pytest.mark.parametrize("fn,name", [(q03, "practice_pass"), (q10, "rate"), (q12, "line_shift")])
def test_parameter_mutation_rejected(fn, name):
    item = deepcopy(
        checks.load({q03: "sat-4-m1-q03", q10: "sat-4-m1-q10", q12: "sat-4-m1-q12"}[fn])
    )
    item["params"][name] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
