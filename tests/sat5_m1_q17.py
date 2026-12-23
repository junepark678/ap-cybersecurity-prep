"""Independent mathematical checks for SAT-5 module 1 questions 17–22."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_figures

ROOT = Path(__file__).resolve().parents[1]


def q17(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q17") if item is None else item
    af, aq, bf, br = checks.inputs(
        item,
        "a_fixed",
        "a_quadratic",
        "b_fixed",
        "b_rate",
        task="what is either plan’s cost?",
        bindings=[
            checks.bound(
                "stem",
                r"Plan A costs \(<<a_fixed>>+<<a_quadratic>>x^2\) dollars and Plan B costs \(<<b_fixed>>+<<b_rate>>x\) dollars for x sessions. Only positive whole-number session counts are allowed. At the smaller count when costs are equal, what is either plan’s cost?",  # noqa: E501
            )
        ],
    )
    checks.need(item["slot"]["calculator_use"] == "graph", "calculator policy changed")
    checks.need((af, aq, bf, br) == (50, 2, 30, 14), "frozen plan parameters changed")
    checks.need(
        item["calculator_path"]
        == [
            {
                "op": "plot",
                "expr": "50+2*x^2",
                "reads": (
                    "This curve and the line 30+14*x cross at x = 2 and x = 5; "
                    "the smaller positive whole-number input is x = 2."
                ),
            },  # noqa: E501
            {
                "op": "plot",
                "expr": "30+14*x",
                "reads": "At the selected intersection x = 2, both plans cost 58 dollars.",
            },  # noqa: E501
        ],
        "graph evidence does not identify the selected crossing and cost",
    )
    # Factor the equality after moving all terms to one side; independently verify both model values.  # noqa: E501
    disc = (br / aq) ** 2 - 4 * (af - bf) / aq
    roots = ((br / aq - disc**0.5) / 2, (br / aq + disc**0.5) / 2)
    checks.need(roots == (2, 5), "intersection roots disagree")
    lo, hi = roots
    target = af + aq * lo**2
    checks.need((target, bf + br * lo) == (58, 58), "selected shared cost disagrees")
    key = checks.entry_checks(item, [target])
    wrong = {
        "treats-squared-input-as-linear": af + aq * lo,
        "selects-larger-intersection": bf + br * hi,
        "drops-linear-plan-fee": br * lo,
    }  # noqa: E501
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "intersections x=2,5; smaller gives shared cost 58",
        ["solve quadratic equality", "evaluate both costs"],
        key,
    )  # noqa: E501


def q18(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q18") if item is None else item
    x1, y1, x2, y2, total = checks.inputs(
        item,
        "x_one",
        "y_one",
        "x_two",
        "y_two",
        "coordinate_sum",
        task="What is the point’s x-coordinate?",
        bindings=[
            checks.bound(
                "stem",
                r"In the \(xy\)-plane, a line passes through \((<<x_one>>,<<y_one>>)\) and "
                r"\((<<x_two>>,<<y_two>>)\). A point \((x,y)\) on the line has "
                r"\(x+y=<<coordinate_sum>>\). What is the point’s x-coordinate?",
            )
        ],  # noqa: E501
    )
    m = Fraction(y2 - y1, x2 - x1)
    intercept = y1 - m * x1
    x = Fraction(total - intercept, 1 + m)
    y = m * x + intercept
    # Starting at the first point, use the slope to track how the coordinate sum changes.
    step = Fraction(total - (x1 + y1), 1 + m)
    x_from_step = x1 + step
    checks.need(
        (m, intercept, x, y, step, x_from_step) == (Fraction(-2), 3, -6, 15, -5, -6),
        "line and coordinate-sum solution disagree",
    )  # noqa: E501
    key = checks.entry_checks(item, [x])
    wrong = {
        "treats-calibration-y-as-intercept": Fraction(total - (y1), 1 + m),
        "reverses-slope-sign": Fraction(total - (y1 + m * x1), 1 - m),
        "sets-y-equal-coordinate-sum": Fraction(total - intercept, m),
    }  # noqa: E501
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"line y={m}x+{intercept}; constrained point=({x},{y})",
        [
            "infer slope and intercept then solve sum",
            "track coordinate-sum change from a known point",
        ],
        key,
    )  # noqa: E501


def q19(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q19") if item is None else item
    w, h, tw, sw, sh, sample_area, sample_ml, coated = checks.inputs(
        item,
        "w",
        "h",
        "tw",
        "sw",
        "sh",
        "area",
        "ml",
        "coated",
        task="How far does the top cutout extend down into the panel, in centimeters?",
        bindings=[
            checks.bound(
                "stem",
                "A rectangular panel is <<w>> cm wide and <<h>> cm high. Two separate rectangular "
                "cutouts extend inward from its edges.",
            ),
            checks.bound("stem", "The top cutout is <<tw>> cm wide."),
            checks.bound("stem", "The right cutout is <<sw>> cm wide and <<sh>> cm high."),
            checks.bound(
                "stem",
                "Coating is applied at a constant rate of <<ml>> mL per <<area>> cm². "
                "After both cutouts are removed, coating one entire face of the panel "
                "takes <<coated>> mL.",
            ),
            checks.bound("figure", "Panel with two cutouts", "title"),
            checks.bound("figure", "<<w>>", "segments.ab.label"),
            checks.bound("figure", "<<sw>>", "segments.cd.label"),
            checks.bound("figure", "<<tw>>", "segments.ij.label"),
        ],
    )
    base = ROOT / "items/sat/sat-5"
    spec = checks.load_yaml(base / item["figure"]["spec"])
    svg = (base / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG differs from figure specification")
    checks.need(spec.get("to_scale") is False, "diagram must be marked not to scale")
    panel_area = w * h
    side_area = sw * sh
    rate = Fraction(sample_ml, sample_area)
    remaining_area = Fraction(coated, 1) / rate
    top_area = panel_area - remaining_area - side_area
    depth = top_area / tw
    checks.need(
        (panel_area, side_area, rate, remaining_area, top_area, depth)
        == (252, 12, 5, 210, 30, 5),
        "inverse area and coating calculation disagrees",
    )
    opts = {
        k: Fraction(checks.bc_items.plain_option(v).replace(",", ""))
        for k, v in item["options"].items()
    }
    checks.keyed(item, [k for k, v in opts.items() if v == depth])
    wrong = {
        "omits-side-opening": (panel_area - remaining_area) / tw,
        "uses-wrong-width": top_area / sw,
        "returns-bottom-clearance": h - depth,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need(
        set(wrong.values()) == {Fraction(7), Fraction(15, 2), Fraction(9)},
        "distractors are not unique",
    )
    stem_text = item["stem"][0]["text"]
    checks.need(
        all(
            value in stem_text
            for value in (
                "rectangular panel",
                "separate rectangular cutouts",
                "7 cm²",
                "35 mL",
                "1050 mL",
            )
        ),
        "stem omits geometry or rate evidence",
    )
    checks.need(
        "ends 9 cm above" not in stem_text and "bottom clearance" not in stem_text,
        "stem gives away a depth-related distance",
    )
    checks.need(
        len(spec["title"]) == 22 and spec["title"] in svg,
        "SVG title is not the short specified title",
    )
    return checks.record(
        "exact",
        f"remaining area={remaining_area} cm2; top opening area={top_area} cm2; depth={depth} cm",
        [
            "infer remaining area from coating volume and rate",
            "panel area minus coated area and side cutout area",
            "divide the top opening area by its width",
        ],
    )


def q20(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q20") if item is None else item
    n, t, c, sample_n, sample_new_n, sample_t, sample_c, sample_usual_n = checks.inputs(
        item,
        "n",
        "success_t",
        "success_c",
        "sample_n",
        "sample_new_n",
        "sample_t",
        "sample_c",
        "sample_usual_n",
        task="Which conclusion about the two studies is best supported?",
        bindings=[
            checks.bound(
                "stem",
                "A community center randomly assigns <<n>> adult volunteers, all of whom "
                "agreed to take part, to one of two equal-sized groups. One group "
                "receives a new scheduling reminder; the other receives the usual reminder.",
            ),
            checks.bound(
                "stem",
                "After a month, <<success_t>> of the volunteers assigned the new reminder "
                "and <<success_c>> of those assigned the usual reminder completed all "
                "scheduled shifts.",
            ),
            checks.bound(
                "stem",
                "A separate random sample included <<sample_n>> adults scheduled for shifts: "
                "<<sample_t>> of the <<sample_new_n>> adults using the new reminder completed all "
                "shifts, and <<sample_c>> of the <<sample_usual_n>> adults using the "
                "usual reminder "
                "did so. Researchers assigned no reminders.",
            ),
        ],
    )
    size = n / 2
    pt = Fraction(t, size)
    pc = Fraction(c, size)
    sample_new = Fraction(sample_t, sample_new_n)
    sample_usual = Fraction(sample_c, sample_usual_n)
    checks.need(
        (n, size, t, c, pt, pc, pt - pc)
        == (120, 60, 39, 30, Fraction(13, 20), Fraction(1, 2), Fraction(3, 20))
        and (sample_n, sample_new_n, sample_t, sample_usual_n, sample_c, sample_new, sample_usual)
        == (300, 200, 110, 100, 50, Fraction(11, 20), Fraction(1, 2)),
        "study proportions disagree",
    )
    checks.keyed(item, ["B"])
    expected_errors = {
        "volunteer-causal-effect-generalized",
        "observational-association-treated-as-causal",
        "assignment-treated-as-certainty",
    }
    checks.need(
        {d["error"] for d in item["distractors"]} == expected_errors,
        "distractor errors changed",
    )
    opts = list(item["options"].values())
    checks.need(
        set(item["options"]) == {"A", "B", "C", "D"}
        and all("65%" in text and "50%" in text and "55%" in text for text in opts)
        and all("uncertainty" in text or "uncertain" in text for text in opts)
        and all("adults scheduled for shifts" in text for text in opts)
        and "allows estimating a causal effect for these volunteers" in item["options"]["B"]
        and "uncertainty remains because of chance" in item["options"]["B"]
        and "permits estimating an association" in item["options"]["B"]
        and "but not a causal effect" in item["options"]["B"]
        and "estimate also applies to all adults scheduled" in item["options"]["A"]
        and "supports a causal conclusion" in item["options"]["C"]
        and "removes uncertainty" in item["options"]["D"],
        "parallel choices or stated design errors do not match",
    )
    for d in item["distractors"]:
        checks.need(
            "correctly" in d["note"].lower(),
            f"distractor note omits preserved reasoning: {d['error']}",
        )
    return checks.record(
        "structural",
        "Trial (65% vs 50%) estimates an effect. Sample (55% vs 50%) estimates association.",
        [
            "compare group proportions",
            "match causal estimation to assignment",
            "match association estimation to random sampling",
        ],
    )

def q21(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q21") if item is None else item
    s, p, power = checks.inputs(
        item,
        "total",
        "product",
        "power",
        task="What is the value of",
        bindings=[
            checks.bound(
                "stem",
                r"For real numbers \(p\) and \(q\), \(p+q=<<total>>\) and \(pq=<<product>>\). What is the value of \((p-q)^{<<power>>}\)?",  # noqa: E501
            )
        ],
    )
    checks.need(power == 2, "requested power changed")
    ans = s * s - 4 * p
    via_roots = (9 - 5) ** 2
    checks.need(ans == via_roots == 16, "symmetric identity and roots disagree")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == ans])
    wrong = {
        "reports-unsquared-difference": 4,
        "reports-product": p,
        "stops-at-sum-squares": s * s - 2 * p,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"(p−q)^2={s * s}−4({p})={ans}",
        ["difference-square identity", "recover roots from sum and product"],
    )


def q22(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q22") if item is None else item
    a, b, c, d, f = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "f",
        task="What is the value",
        bindings=[
            checks.bound(
                "stem",
                r"The ordered pair \((x,y)\) is the solution to the system of equations \(<<a>>(x+y)+<<b>>(x−y)=<<c>>\) and \(<<d>>(x+y)−(x−y)=<<f>>\). What is the value of \(xy\)?",  # noqa: E501
            )
        ],
    )
    u = (c + b * f) / (a + b * d)
    v = (d * c - a * f) / (a + b * d)
    x = (u + v) / 2
    y = (u - v) / 2
    ans = x * y
    checks.need(
        (u, v, x, y, ans) == (11, 3, 7, 4, 28),
        "sum/difference solution or product differs",
    )
    checks.need(a * u + b * v == c and d * u - v == f, "transformed system check fails")
    checks.need(
        (a * (x + y) + b * (x - y), d * (x + y) - (x - y)) == (c, f),
        "original system check fails",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == ans])
    wrong = {
        "uses-difference-coordinate": u - v,
        "multiplies-difference-by-y": v * y,
        "multiplies-by-difference": x * v,
    }
    for dstr in item["distractors"]:
        checks.need(opts[dstr["option"]] == wrong[dstr["error"]], f"unreproduced {dstr['error']}")
    return checks.record(
        "exact",
        f"u={u}, v={v}; solution=({x},{y}); xy={ans}",
        ["solve in sum and difference variables", "recover coordinates and multiply"],
    )


def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-5-m1-q{n}": fn()
        for n, fn in [(17, q17), (18, q18), (19, q19), (20, q20), (21, q21), (22, q22)]
    }


def test_changed_key_is_rejected() -> None:
    item = checks.load("sat-5-m1-q17")
    item["key"] = ["103"]
    with pytest.raises(checks.CheckFailure):
        q17(item)


def test_changed_param_is_rejected() -> None:
    item = deepcopy(checks.load("sat-5-m1-q17"))
    item["params"]["a_fixed"] = 19
    with pytest.raises(checks.CheckFailure):
        q17(item)


def test_q18_changed_key_is_rejected() -> None:
    item = checks.load("sat-5-m1-q18")
    item["key"] = ["-5"]
    with pytest.raises(checks.CheckFailure):
        q18(item)


def test_q18_changed_param_is_rejected() -> None:
    item = deepcopy(checks.load("sat-5-m1-q18"))
    item["params"]["coordinate_sum"] = 10
    with pytest.raises(checks.CheckFailure):
        q18(item)


def test_changed_q19_parameter_is_rejected() -> None:
    item = deepcopy(checks.load("sat-5-m1-q19"))
    item["params"]["coated"] = 1045
    with pytest.raises(checks.CheckFailure):
        q19(item)


def test_changed_q21_key_is_rejected() -> None:
    item = deepcopy(checks.load("sat-5-m1-q21"))
    item["key"] = "C"
    with pytest.raises(checks.CheckFailure):
        q21(item)
