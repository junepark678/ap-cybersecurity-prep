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
    a, h, k, level = checks.inputs(
        item,
        "a",
        "h",
        "k",
        "level",
        task="What is the sum of the x-coordinate of the vertex and the two inputs where g(x)=−1?",
        bindings=[
            checks.bound(
                "stem",
                "What is the sum of the x-coordinate of the vertex and the two inputs "
                "where g(x)=<<level>>? The graph marks one such input and the vertex; "
                "use the parabola's symmetry to determine the other input.",
            ),
            checks.bound("figure", "-<<a>>*(x-<<h>>)*(x-<<h>>)+<<k>>", "curves.g.expr"),
            checks.bound("figure", "g", "curves.g.label"),
        ],
    )
    spec = figure(item)
    checks.need((a, h, k, level) == (1, -1, 8, -1), "quadratic parameters changed")
    checks.need(
        item["stem"][0]["text"] == (
            "The graph shows part of the function g, a downward-opening parabola. "
            "The full quadratic function continues beyond the displayed curve."
        ),
        "student stem does not state the full function's quadratic shape and continuation",
    )
    checks.need(spec["curves"][0]["expr"] == "-1*(x--1)*(x--1)+8", "graph expression differs")
    checks.need(spec["curves"][0]["domain"] == [-5, 1], "displayed curve domain differs")
    checks.need(
        [(point["x"], point["y"]) for point in spec["points"]] == [(-4, -1), (-1, 8)],
        "graph marked points differ",
    )
    checks.need(
        item["figure"]["long_description"] == sat_figures.describe_long(spec),
        "generated marked-point description differs",
    )
    # Reflect -4 across x=-1; independently solve the level equation and use the root-sum shortcut.
    reflected = 2 * h - (-4)
    offset_squared = k - level
    checks.need(offset_squared == 9, "level offset calculation changed")
    solved = h + 3
    checks.need(reflected == solved == 2, "symmetry and equation disagree")
    answer = h + (-4) + solved
    checks.need(answer == 3 * h, "symmetric-input sum shortcut differs")
    options = checks.numeric_options(item)
    checks.need(
        options == {"A": Fraction(-5), "B": Fraction(-3), "C": Fraction(1), "D": Fraction(7)},
        "options changed",
    )
    checks.keyed(item, [key for key, value in options.items() if value == answer])
    wrong = {
        "omits-unmarked-level-input": Fraction(-5),
        "omits-known-input": Fraction(1),
        "adds-coordinate-magnitudes": Fraction(7),
    }
    for d in item["distractors"]:
        checks.need(options[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "reflect -4 across x=-1 to get 2; sum -1-4+2=-3",
        ["reflect across vertex axis", "solve the level equation and sum the inputs"],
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
                "A researcher surveys <<students>> students once and finds that students who "
                "report spending more time outdoors also report lower stress. Those students also "
                "report "
                "sleeping more hours, and the researcher neither assigns outdoor time nor "
                "controls sleep. "
                "Which conclusion is best supported?",
            )
        ],
    )
    checks.need(
        students > 0
        and "once" in item["stem"][0]["text"]
        and "sleep" in item["stem"][0]["text"],
        "study description differs",
    )
    checks.need(
        item["options"][item["key"]]
        == "The survey cannot show that outdoor time caused lower stress; sleep may also matter.",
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
        "observational association with uncontrolled sleep cannot establish causation",
        ["identify absence of assignment", "recognize sleep as a competing explanation"],
    )


def q12(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-upper-q12") if item is None else item
    hours, bracelet, necklace, spent, planned, remaining_param, minimum = checks.inputs(
        item,
        "hours",
        "bracelet_hours",
        "necklace_hours",
        "spent_hours",
        "planned_hours",
        "remaining_hours",
        "minimum_necklaces",
        task="Which plan meets both limits?",
        bindings=[
            checks.bound(
                "stem",
                "A booth has <<hours>> hours; <<spent_hours>> are used and "
                "<<planned_hours>> more go to bracelets, leaving <<remaining_hours>>. "
                "Each bracelet takes <<bracelet_hours>> hours and each necklace "
                "<<necklace_hours>> hours. At least <<minimum_necklaces>> "
                "necklaces are required. "
                "Which plan meets both limits?",
            )
        ],
    )
    checks.need(
        (hours, bracelet, necklace, spent, planned, remaining_param, minimum)
        == (30, 2, 3, 6, 8, 16, 4),
        "q12 parameters changed",
    )
    remaining = hours - spent - planned
    checks.need(remaining == remaining_param == 16, "remaining labor calculation differs")
    plans = {
        "A": (4, 1),
        "B": (5, 1),
        "C": (3, 1),
        "D": (4, 3),
    }
    expected = {}
    eligible = []
    for letter, (necklaces, bracelets) in plans.items():
        total = necklaces * necklace + bracelets * bracelet
        plural = "s" if bracelets != 1 else ""
        expected[letter] = (
            f"{necklaces} necklaces and {bracelets} bracelet{plural}: {total} labor hours total"
        )
        if total <= remaining and necklaces >= minimum:
            eligible.append(letter)
    checks.need(eligible == ["A"], "the two constraints do not select only plan A")
    checks.need(item["options"] == expected, "q12 options or plan calculations changed")
    checks.need(
        item["distractors"]
        == [
            {
                "option": "B",
                "error": "exceeds-time-limit",
                "note": "Five necklaces and one bracelet require 5×3+1×2=17 hours, "
                "above the 16-hour limit.",
            },
            {
                "option": "C",
                "error": "below-minimum-order",
                "note": "Three necklaces are one fewer than the required minimum of four, "
                "though the plan uses only 11 hours.",
            },
            {
                "option": "D",
                "error": "exceeds-time-limit-with-minimum-met",
                "note": "Four necklaces and three bracelets require 4×3+3×2=18 hours, "
                "above the 16-hour limit.",
            },
        ],
        "q12 distractors do not state the exact violated constraints",
    )
    checks.need(item["key"] == "A", "q12 key changed")
    return checks.record(
        "exact",
        "A: 4×3+1×2=14≤16 hours and 4≥4 necklaces",
        [
            "compute remaining labor after committed bracelet work",
            "check each plan against time and minimum order",
        ],
    )


def q13(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-upper-q13") if item is None else item
    shift, slope, intercept = checks.inputs(
        item,
        "shift",
        "slope",
        "intercept",
        task="product of the corresponding y-coordinates",
        bindings=[
            checks.bound(
                "stem",
                r"A graphing calculator displays the graphs of "
                r"\(y=(x−<<shift>>)^2\) and \(y=<<slope>>x+<<intercept>>\). "
                r"What is the product of the corresponding y-coordinates "
                r"at their two intersections?",
            )
        ],
    )
    checks.need(item["slot"]["calculator_use"] == "graph", "calculator allowance changed")
    path = item["calculator_path"]
    checks.need(
        [x["expr"] for x in path]
        == [f"(x-{shift})^2", f"{slope}*x+{intercept}", f"(x-{shift})^2-({slope}*x+{intercept})"],
        "calculator path differs",
    )
    a, b, c = 1, -2 * shift - slope, shift**2 - intercept
    disc = b * b - 4 * a * c
    checks.need(disc > 0, "two distinct real intersections required")
    root_sum, root_product = -b / a, c / a
    answer = slope**2 * root_product + slope * intercept * root_sum + intercept**2
    checks.need(answer == 121 and root_sum == 7 and root_product == -1, "Vieta calculation differs")
    checks.need(
        "Zeros x≈−0.1401, 7.1401" in path[2]["reads"]
        and "Exact roots (7±√53)/2" in path[2]["reads"]
        and "applying 3x+5" in path[2]["reads"]
        and "(31±3√53)/2" in path[2]["reads"]
        and "4.5798, 26.4202" in path[2]["reads"]
        and "Product=(31²−9·53)/4=121" in path[2]["reads"],
        "unrounded ordinate evaluation differs",
    )
    options = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in options.items() if v == answer])
    wrong = {
        "reports-x-product": root_product,
        "reports-y-sum": slope * root_sum + 2 * intercept,
        "reports-separation-squared": root_sum**2 - 4 * root_product,
    }
    for d in item["distractors"]:
        checks.need(options[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"y-product = m²(x₁x₂)+mb(x₁+x₂)+b²={answer}",
        ["solve intersection quadratic", "apply Vieta to transformed y-values"],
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
            checks.bound("figure", "Circle chord and center distance", "title"),
            checks.bound("figure", "<<radius>>", "segments.oa.label"),
        ],
    )
    spec = figure(item)
    checks.need(
        [pt.get("label") for pt in spec["points"]] == ["O", "M", "A", "B"],
        "diagram point labels differ",
    )
    checks.need(
        spec["angles"] == [{"at": "m", "from": "a", "to": "o", "right": True}],
        "perpendicular marker differs",
    )
    checks.need(
        "label" not in spec["segments"][0], "chord length must be stated outside the diagram"
    )
    half = chord / 2
    from math import isqrt

    square = radius**2 - half**2
    root = isqrt(int(square))
    answer = Fraction(root)
    checks.need(
        answer == 8 and answer**2 + half**2 == radius**2 and 6**2 + 8**2 == 10**2,
        "Pythagorean checks fail",
    )
    key = checks.entry_checks(item, [answer])
    wrong = {
        "subtracts-half-chord": radius - half,
        "reports-half-chord": half,
        "adds-squares": Fraction(1166, 100),
    }
    for d in item["distractors"]:
        checks.need(checks.lib.parse(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"OM=sqrt({radius}^2−({chord}/2)^2)={answer}",
        ["perpendicular bisects chord then Pythagoras", "verify the 6-8-10 right triangle"],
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
    item["params"]["slope"] = 4
    with pytest.raises(checks.CheckFailure):
        q13(item)


def test_q10_changed_key_fails():
    item = checks.load("sat-2-m2-upper-q10")
    item["key"] = "A"
    with pytest.raises(checks.CheckFailure):
        q10(item)


def test_q10_changed_parameter_fails():
    item = checks.load("sat-2-m2-upper-q10")
    item["params"]["a"] = 2
    with pytest.raises(checks.CheckFailure):
        q10(item)


def test_q14_changed_parameter_fails():
    item = checks.load("sat-2-m2-upper-q14")
    item["params"]["chord"] = 10
    with pytest.raises(checks.CheckFailure):
        q14(item)


@pytest.mark.parametrize(
    ("option", "replacement"),
    [
        ("A", "4 necklaces and 1 bracelet: 15 labor hours total"),
        ("B", "5 necklaces and 1 bracelet: 16 labor hours total"),
        ("C", "3 necklaces and 1 bracelet: 12 labor hours total"),
        ("D", "4 necklaces and 3 bracelets: 16 labor hours total"),
    ],
)
def test_q12_each_plan_total_is_checked(option: str, replacement: str) -> None:
    item = checks.load("sat-2-m2-upper-q12")
    item["options"][option] = replacement
    with pytest.raises(checks.CheckFailure):
        q12(item)


def test_q12_key_is_checked() -> None:
    item = checks.load("sat-2-m2-upper-q12")
    item["key"] = "B"
    with pytest.raises(checks.CheckFailure):
        q12(item)
