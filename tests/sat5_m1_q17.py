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
    af, ar, bf, br = checks.inputs(
        item,
        "a_fixed",
        "a_rate",
        "b_fixed",
        "b_rate",
        task="At the session count where the plans cost the same, how many dollars does either plan charge?",  # noqa: E501
        bindings=[
            checks.bound(
                "stem",
                r"Two service plans charge a fixed enrollment fee plus a constant amount per session. Plan A costs \(<<a_fixed>>+<<a_rate>>x\) dollars for \(x\) sessions, and Plan B costs \(<<b_fixed>>+<<b_rate>>x\) dollars. At the session count where the plans cost the same, how many dollars does either plan charge?",  # noqa: E501
            )
        ],
    )
    checks.need(item["slot"]["calculator_use"] == "graph", "calculator policy changed")
    checks.need(
        item["calculator_path"]
        == [
            {"op": "plot", "expr": "18+7*x", "reads": "At x = 12, Plan A costs 102 dollars."},
            {
                "op": "plot",
                "expr": "54+4*x",
                "reads": "At x = 12, Plan B costs 102 dollars, so the intersection is (12, 102).",
            },
        ],
        "graph evidence does not read both coordinates",
    )
    x = (bf - af) / (ar - br)
    cost_a, cost_b = af + ar * x, bf + br * x
    checks.need((x, cost_a, cost_b) == (12, 102, 102), "break-even calculations disagree")
    opts = checks.entry_checks(item, [cost_a])
    wrong = {
        "omits-enrollment-fee": ar * x,
        "mixes-plan-components": af + br * x,
        "adds-session-rates": af + (ar + br) * x,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", "x=12; both costs=102", ["solve equal costs", "substitute into each plan"], opts
    )


def q18(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q18") if item is None else item
    x1, y1, x2, y2, xq = checks.inputs(
        item,
        "x_one",
        "y_one",
        "x_two",
        "y_two",
        "x_query",
        task="Find the point’s y-coordinate",
        bindings=[
            checks.bound(
                "stem",
                r"In the \(xy\)-plane, a line passes through \((<<x_one>>,<<y_one>>)\) and \((<<x_two>>,<<y_two>>)\). Find the point’s y-coordinate when x is <<x_query>>.",  # noqa: E501
            )
        ],
    )
    m = (y2 - y1) / (x2 - x1)
    intercept = y1 - m * x1
    ans = m * xq + intercept
    from_second = y2 + m * (xq - x2)
    checks.need(ans == from_second == -14, "line evaluations disagree")
    key = checks.entry_checks(item, [ans])
    wrong = {
        "reports-calibration-y": y2,
        "uses-coordinate-as-intercept": m * xq + y1,
        "reverses-slope-sign": -m * xq + (y1 + m * x1),
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"slope={m}; y({xq})={ans}",
        ["slope and intercept", "extrapolate from second point"],
        key,
    )


def q19(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q19") if item is None else item
    w, h, cw, lower, stub, rate = checks.inputs(
        item,
        "width",
        "height",
        "cut_width",
        "lower_height",
        "top_stub",
        "rate",
        task="How many milliliters of coating are needed for the entire remaining panel?",
        bindings=[
            checks.bound(
                "stem",
                "A workshop cuts a rectangular notch from one corner of a rectangular panel, as shown. Its total height is 12 centimeters, and the labelled lengths are in centimeters. Each square centimeter of the remaining panel requires <<rate>> milliliters of coating.",  # noqa: E501
            ),
            checks.bound("figure", "<<width>>", "segments.ab.label"),
            checks.bound("figure", "<<top_stub>>", "segments.ce.label"),
            checks.bound("figure", "<<lower_height>>", "segments.ga.label"),
            checks.bound("figure", "<<cut_width>>", "segments.fg.label"),
            checks.bound(
                "figure",
                "L-shaped panel: width 16 cm, total height <<height>> cm, "
                "lower height <<lower_height>> cm",
                "title",
            ),
        ],
    )
    nh = h - lower
    base = ROOT / "items/sat/sat-5"
    spec = checks.load_yaml(base / item["figure"]["spec"])
    svg = (base / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG differs from figure specification")
    pts = {p["id"]: (p["x"], p["y"]) for p in spec["points"]}
    checks.need(
        pts["B"][0] - pts["A"][0] == w
        and pts["C"][1] - pts["A"][1] == h
        and pts["C"][0] - pts["E"][0] == stub
        and pts["G"][1] - pts["A"][1] == lower
        and pts["C"][1] - pts["F"][1] == nh
        and pts["F"][0] - pts["G"][0] == cw,
        "figure geometry and labels disagree",
    )
    area = w * h - cw * nh
    answer = area * rate
    alt_form = (w - cw) * h + cw * (h - nh)
    checks.need(area == alt_form == 142 and answer == 1136, "area/coating calculations disagree")
    opts = {
        k: Fraction(checks.bc_items.plain_option(v).replace(",", ""))
        for k, v in item["options"].items()
    }
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "lower-height-as-notch-height": (w * h - cw * lower) * rate,
        "adds-cutout-to-lower-rectangle": (w * (h - nh) + cw * nh) * rate,
        "coats-full-bounding-rectangle": w * h * rate,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    desc = item["figure"]["alt"] + " " + item["figure"]["long_description"]
    for phrase in ("16 cm", "12 cm", "7 cm", "6 cm", "labelled 10"):
        checks.need(phrase in desc, f"accessible description omits {phrase}")
    return checks.record(
        "exact",
        f"area={area} cm2; coating={answer} ml",
        ["infer notch height then subtract cutout", "sum two remaining rectangles"],
    )


def q20(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m1-q20") if item is None else item
    n, t, c = checks.inputs(
        item,
        "n",
        "success_t",
        "success_c",
        task="Which conclusion is best supported?",
        bindings=[
            checks.bound(
                "stem",
                "A community center randomly assigns <<n>> adult volunteers, all of whom agreed to take part, to one of two equal-sized groups. One group receives a new scheduling reminder; the other receives the usual reminder.",  # noqa: E501
            ),
            checks.bound(
                "stem",
                "After a month, <<success_t>> of the volunteers assigned the new reminder and <<success_c>> of those assigned the usual reminder completed all scheduled shifts.",  # noqa: E501
            ),
        ],
    )
    size = n / 2
    pt = t / size
    pc = c / size
    diff = pt - pc
    checks.need(
        size == 60 and pt == Fraction(13, 20) and pc == Fraction(1, 2) and diff == Fraction(3, 20),
        "study proportions disagree",
    )
    checks.keyed(item, [k for k, v in item["options"].items() if k == "B"])
    wrong = {
        "raw-count-gap-and-overgeneralize": (t - c, "overgeneralizes"),
        "randomization-guarantees-generalization": (diff, "overgeneralizes"),
        "volunteer-status-erases-randomization": (
            "causal comparison rejected",
            "no within-study comparison",
        ),
    }
    for d in item["distractors"]:
        checks.need(d["error"] in wrong, f"unknown distractor {d['error']}")
    checks.need(
        "9 percentage points" in item["options"]["A"]
        and "all adults" in item["options"]["C"]
        and "cannot support a causal comparison" in item["options"]["D"]
        and "chance remains" in item["options"]["B"]
        and "all adults" in item["options"]["B"],
        "distractors do not express their stated errors",
    )
    return checks.record(
        "structural",
        "65%−50%=15 pp; random assignment supports a causal reading; volunteers limit scope",
        ["compare group proportions", "separate assignment from sampling"],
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
                r"For real numbers (p) and (q), \(p+q=<<total>>\) and \(pq=<<product>>\). What is the value of \((p-q)^{<<power>>}\)?",  # noqa: E501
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
    a, b, c, d, e, f = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "e",
        "f",
        task="What is the value",
        bindings=[
            checks.bound(
                "stem",
                "The solution ((x,y)) to the system (<<a>>x+<<b>>y=<<c>>) and (<<d>>x-<<e>>y=<<f>>) is shown by these equations. What is the value of (x+y)?",  # noqa: E501
            )
        ],
    )
    det = -a * e - b * d
    x = (c * e + b * f) / (-det)
    y = (d * c - a * f) / (-det)
    ans = x + y
    y2 = (d * c - a * f) / (d * b + a * e)
    x2 = (c - b * y2) / a
    checks.need(
        (x, y) == (x2, y2) == (12, 17) and ans == 29, "elimination and substitution disagree"
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == ans])
    wrong = {
        "reports-coordinate-difference": abs(x - y),
        "reports-x-coordinate": x,
        "subtraction-arithmetic-error": x + 13,
    }
    for dstr in item["distractors"]:
        checks.need(opts[dstr["option"]] == wrong[dstr["error"]], f"unreproduced {dstr['error']}")
    return checks.record(
        "exact",
        f"solution=({x},{y}); x+y={ans}",
        ["eliminate y then back substitute", "solve by substitution"],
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


def test_changed_q19_parameter_is_rejected() -> None:
    item = deepcopy(checks.load("sat-5-m1-q19"))
    item["params"]["lower_height"] = 8
    with pytest.raises(checks.CheckFailure):
        q19(item)


def test_changed_q21_key_is_rejected() -> None:
    item = deepcopy(checks.load("sat-5-m1-q21"))
    item["key"] = "C"
    with pytest.raises(checks.CheckFailure):
        q21(item)
