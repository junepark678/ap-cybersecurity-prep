"""Independent mathematical checks for SAT-2 M2 upper questions 10–14."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_figures

ROOT = Path(__file__).resolve().parents[1]


def figure(item: dict[str, Any]) -> dict[str, Any]:
    base = ROOT / "items/sat/sat-2"
    spec = checks.load_yaml(base / item["figure"]["spec"])
    svg = (base / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], f"{item['id']} SVG disagrees with spec")
    return spec


def q10(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-upper-q10") if item is None else item
    h, power, depth = checks.inputs(
        item,
        "h",
        "power",
        "depth",
        task="What is the minimum value of the function?",
        bindings=[
            checks.bound(
                "stem", r"The graph shows the function \(g(x)=(x-<<h>>)^{<<power>>}-<<depth>>\)."
            ),
            checks.bound("figure", "(x-2)^2-5", "curves.g.expr"),
            checks.bound("figure", "g", "curves.g.label"),
        ],
    )
    spec = figure(item)
    checks.need(
        power == 2 and spec["curves"][0]["expr"] == f"(x-{h})^2-{depth}", "graph equation differs"
    )
    checks.need(
        spec["points"]
        == [
            {
                "curve": "g",
                "x": h,
                "y": -depth,
                "mark": "filled",
                "label": {"text": f"({h}, −{depth})"},
            }
        ],
        "marked vertex differs",
    )
    options = checks.numeric_options(item)
    answer = -depth
    checks.keyed(item, [k for k, v in options.items() if v == answer])
    wrong = {
        "misreads-vertex-grid": answer - 3,
        "ignores-vertical-shift": Fraction(0),
        "reports-vertex-x": h,
    }
    for d in item["distractors"]:
        checks.need(options[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need(
        (h - h) ** power - depth == answer
        and min((x - h) ** power - depth for x in range(int(h) - 5, int(h) + 6)) == answer,
        "minimum methods disagree",
    )
    return checks.record(
        "exact",
        f"minimum {answer}",
        ["vertex form", "evaluate the integer-domain values around the vertex"],
    )


def q11(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-upper-q11") if item is None else item
    (students,) = checks.inputs(
        item,
        "students",
        task="Which conclusion is best supported?",
        bindings=[
            checks.bound(
                "stem",
                "A researcher surveys <<students>> students once and finds that those who report "
                "spending more time outdoors also report lower stress. The study does not assign "
                "students to spend time outdoors. Which conclusion is best supported?",
            )
        ],
    )
    checks.need(students > 0 and "once" in item["stem"][0]["text"], "study description differs")
    checks.need(
        item["options"][item["key"]]
        == "The association does not establish a cause-and-effect link.",
        "key overstates observational evidence",
    )
    for d in item["distractors"]:
        checks.need(
            d["option"] in item["options"]
            and d["note"] in [r["text"].split(". ", 1)[-1] for r in item["rationale"][1:]],
            "distractor explanation is not aligned",
        )
    return checks.record(
        "structural",
        "observational survey supports association, not causation",
        ["identify absence of assignment", "consider confounding explanations"],
    )


def q12(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-upper-q12") if item is None else item
    hours, bracelet, necklace = checks.inputs(
        item,
        "hours",
        "bracelet_hours",
        "necklace_hours",
        task="which inequality represents the time limit?",
        bindings=[
            checks.bound(
                "stem",
                "A craft booth has at most <<hours>> hours available. Making each bracelet takes "
                "<<bracelet_hours>> hours, and making each necklace takes <<necklace_hours>> "
                "hours. If b is the number of bracelets and n is the number of necklaces, which "
                "inequality represents the time limit?",
            )
        ],
    )
    b_rate, n_rate, limit = int(bracelet), int(necklace), int(hours)
    correct = f"{b_rate}b + {n_rate}n \\le {limit}"
    checks.need(
        item["options"][item["key"]] == rf"\({correct}\)", "capacity inequality is incorrect"
    )
    wrong = {
        "reverses-capacity-bound": rf"\({b_rate}b + {n_rate}n \ge {limit}\)",
        "swaps-resource-rates": rf"\({n_rate}b + {b_rate}n \le {limit}\)",
        "forces-capacity-equality": rf"\({b_rate}b + {n_rate}n = {limit}\)",
    }
    for d in item["distractors"]:
        checks.need(item["options"][d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need(
        5 * bracelet + 5 * necklace <= hours and 10 * bracelet + 10 * necklace > hours,
        "≤ boundary check failed",
    )
    return checks.record(
        "exact",
        correct,
        ["sum per-item resource use", "test feasible boundary and an over-capacity pair"],
    )


def q13(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-upper-q13") if item is None else item
    shift, slope, intercept = checks.inputs(
        item,
        "shift",
        "slope",
        "intercept",
        task="sum of the distinct real values",
        bindings=[
            checks.bound(
                "stem",
                r"A graphing calculator displays the graphs of "
                r"\(y=(x−<<shift>>)^2\) and \(y=<<slope>>x−<<intercept>>\). "
                r"What is the sum of the distinct real values of "
                r"\(x\) at which the graphs intersect?",
            )
        ],
    )
    checks.need(item["slot"]["calculator_use"] == "graph", "calculator allowance changed")
    path = item["calculator_path"]
    checks.need(
        [step["expr"] for step in path]
        == [f"(x-{shift})^2", f"{slope}*x-{intercept}", f"(x-{shift})^2-({slope}*x-{intercept})"],
        "calculator path no longer plots the bound functions",
    )
    checks.need(
        path[0]["reads"] == f"The parabola with vertex at x={shift}.",
        "calculator vertex reading is inaccurate",
    )
    checks.need(
        path[1]["reads"] == f"The line with slope {slope} and y-intercept negative {intercept}.",
        "calculator line reading is inaccurate",
    )
    # Solve by factoring and by Vieta's root sum; discriminant confirms two distinct real roots.
    a, b = 1, -2 * shift - slope
    c = shift**2 + intercept
    discriminant = b * b - 4 * a * c
    checks.need(discriminant > 0, "intersections are not two distinct real values")
    # Explicit integer square root avoids any floating point in the independent solution.
    from math import isqrt

    checks.need(
        isqrt(int(discriminant)) ** 2 == discriminant, "intersection roots are not rational"
    )
    roots = [Fraction(-b - isqrt(int(discriminant)), 2), Fraction(-b + isqrt(int(discriminant)), 2)]
    answer = -b
    checks.need(
        path[2]["reads"]
        == f"The difference is zero at x={roots[0]} and x={roots[1]}. Their sum is {answer}.",
        "calculator intersections reading is inaccurate",
    )
    checks.need(sum(roots) == answer and roots[0] + roots[1] == 6, "root methods disagree")
    options = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in options.items() if v == answer])
    wrong = {
        "reports-first-intersection": roots[0],
        "misreads-first-intersection": Fraction(27, 10),
        "misreads-second-intersection": Fraction(21, 5),
    }
    for d in item["distractors"]:
        checks.need(options[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"intersection x-values {roots}; sum {answer}",
        ["factor quadratic difference", "Vieta's sum of roots"],
        [answer],
    )


def q14(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-upper-q14") if item is None else item
    radius, chord = checks.inputs(
        item,
        "radius",
        "chord",
        task="what is the length of",
        bindings=[
            checks.bound(
                "stem", r"If \(OA=<<radius>>\) and \(AB=<<chord>>\), what is the length of \(OM\)?"
            ),
            checks.bound("figure", "Circle chord and perpendicular radius", "title"),
            checks.bound("figure", "<<chord>>", "segments.ab.label"),
            checks.bound("figure", "<<radius>>", "segments.oa.label"),
        ],
    )
    spec = figure(item)
    checks.need(
        len(spec["circles"]) == 1
        and len(spec["segments"]) == 3
        and spec["angles"] == [{"at": "m", "from": "o", "to": "a", "right": True}],
        "diagram does not show the stated center, chord and perpendicular",
    )
    half = chord / 2
    from math import isqrt

    square = radius**2 - half**2
    root = isqrt(int(square))
    answer = Fraction(root)
    # Verify with Pythagoras and with the 5-12-13 triple here, using exact integer arithmetic.
    checks.need(
        answer.denominator == 1 and answer**2 + half**2 == radius**2, "Pythagorean distance failed"
    )
    checks.need(
        root**2 == square and square == 144 and answer == 12,
        "difference-of-squares computation failed",
    )
    key = checks.entry_checks(item, [answer])
    wrong = {
        "subtracts-half-chord": radius - half,
        "uses-chord-as-leg": Fraction(23, 2),
        "adds-squares": Fraction(14),
    }
    for d in item["distractors"]:
        checks.need(checks.lib.parse(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"OM=sqrt({radius}^2−({chord}/2)^2)={answer}",
        ["perpendicular bisects chord then Pythagoras", "check 5-12-13 right triangle"],
        key,
    )


def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-2-m2-upper-q{i}": fn()
        for i, fn in ((10, q10), (11, q11), (12, q12), (13, q13), (14, q14))
    }


def test_real_items():
    assert set(records()) == {f"sat-2-m2-upper-q{i}" for i in range(10, 15)}


def test_q13_changed_key_fails():
    item = checks.load("sat-2-m2-upper-q13")
    item["key"] = "A"
    with pytest.raises(checks.CheckFailure):
        q13(item)


def test_q13_changed_parameter_fails():
    item = checks.load("sat-2-m2-upper-q13")
    item["params"]["slope"] = 3
    with pytest.raises(checks.CheckFailure):
        q13(item)
