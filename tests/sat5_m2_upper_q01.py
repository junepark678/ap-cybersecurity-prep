"""Independent checks for SAT-5 module 2 upper questions 1–5."""

from __future__ import annotations

from fractions import Fraction
from math import isqrt
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_figures

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "items/sat/sat-5"


def q01(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-upper-q01") if item is None else item
    h, power, k, xval = checks.inputs(
        item,
        "h",
        "power",
        "k",
        "xval",
        task="What is the y-coordinate of the point on the graph whose x-coordinate is 0?",
        bindings=[
            checks.bound("stem", r"The displayed graph is of \(p(x)=(x+<<h>>)^<<power>>-<<k>>\)."),
            checks.bound(
                "stem",
                "What is the y-coordinate of the point on the graph whose "
                "x-coordinate is <<xval>>?",
            ),
            checks.bound("figure", "(x+<<h>>)^<<power>>-<<k>>", "curves.p.expr"),
            checks.bound("figure", "y = p(x)", "curves.p.label"),
        ],
    )
    spec = checks.load_yaml(BASE / item["figure"]["spec"])
    svg = (BASE / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG disagrees with graph spec")
    checks.need(spec["curves"][0]["expr"] == f"(x+{h})^{power}-{k}", "graph expression differs")
    curve = spec["curves"][0]
    checks.need(
        spec["window"] == {"x": [-5, 2], "y": [-12, 16]}
        and curve["domain"] == [-5, 2]
        and curve["label"]["x"] == "-4"
        and curve["label"]["y"] == "10",
        "graph window or label placement changed",
    )
    checks.need(
        abs(float(curve["label"]["x"])) >= 3
        and abs(float(curve["label"]["y"]) - (-1)) >= 8,
        "curve label collides with the requested intercept",
    )
    value = (xval + h) ** power - k
    checks.need((h, power, k, xval, value) == (3, 2, 10, 0, -1), "quadratic changed")
    opts = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, number in opts.items() if number == value])
    wrong = {
        "uses-neighboring-coordinate": Fraction(6),
        "uses-different-horizontal-coordinate": Fraction(15),
    }
    for distractor in item["distractors"]:
        got = opts[distractor["option"]]
        if distractor["error"] == "reports-y-value-at-x-intercept":
            checks.need(
                got == 0
                and all(abs((r + h) ** 2 - k) < 1e-12 for r in (-3 - 10**0.5, -3 + 10**0.5)),
                "intercept error changed",
            )
        else:
            checks.need(got == wrong[distractor["error"]], "distractor changed")
    checks.need("no marked points" in item["figure"]["alt"], "graph alt text is inaccurate")
    return checks.record("exact", "(0+3)²−10=−1", ["substitute x=0", "evaluate quadratic"])


def q02(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-upper-q02") if item is None else item
    coef, subtract, bound_value = checks.inputs(
        item,
        "coef",
        "subtract",
        "bound",
        task="What is the boundary value",
        bindings=[
            checks.bound(
                "stem",
                "A real number \\(x\\) satisfies \\(<<coef>>x - <<subtract>> > "
                "<<bound>>\\). What is the boundary value of \\(x\\)?",
            )
        ],
    )
    boundary = (bound_value + subtract) / coef
    checks.need(
        boundary == 30 and coef * boundary - subtract == bound_value, "inequality boundary changed"
    )
    checks.need(
        coef * (boundary - 1) - subtract < bound_value < coef * (boundary + 1) - subtract,
        "neighbor check fails",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, value in opts.items() if value == boundary])
    wrong = {
        "stops-after-addition": Fraction(12),
        "ignores-constant": Fraction(28),
        "constant-arithmetic-slip": Fraction(29),
    }
    for distractor in item["distractors"]:
        checks.need(
            opts[distractor["option"]] == wrong[distractor["error"]],
            f"unreproduced {distractor['error']}",
        )
    return checks.record("exact", "6x−12>168 has boundary 30", ["isolate x", "substitute boundary"])


def q03(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-upper-q03") if item is None else item
    area, height = checks.inputs(
        item,
        "area",
        "height",
        task="What is the length of its base, in units?",
        bindings=[
            checks.bound(
                "stem",
                "A right triangular piece has an area of <<area>> square units and a "
                "perpendicular height of <<height>> units, as shown. What is the length "
                "of its base, in units?",
            ),
            checks.bound("path", "2*<<area>>/<<height>>"),
            checks.bound("figure", "Right triangle", "title"),
            checks.bound("figure", "5", "segments.ac.label"),
        ],
    )
    spec = checks.load_yaml(BASE / item["figure"]["spec"])
    svg = (BASE / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG disagrees with geometry spec")
    checks.need(
        [(p["x"], p["y"]) for p in spec["points"]] == [(0, 0), (12, 0), (0, 4)]
        and spec["scale"] == 30
        and spec["segments"][1]["label"] == str(height)
        and spec["angles"] == [{"at": "A", "from": "B", "to": "C", "right": True}]
        and all("label" not in segment for segment in (spec["segments"][0], spec["segments"][2])),
        "triangle dimensions, right angle or missing-base diagram changed",
    )
    base = 2 * area / height
    checks.need(
        (area, height, base) == (30, 5, 12)
        and Fraction(base * height, 2) == area
        and 2 * area / height == base,
        "triangle area methods disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, value in opts.items() if value == base])
    wrong = {
        "halves-area": Fraction(area, 2),
        "subtracts-height-from-area": Fraction(area - height),
        "adds-area-and-height": Fraction(area + height),
    }
    for distractor in item["distractors"]:
        checks.need(
            opts[distractor["option"]] == wrong[distractor["error"]],
            f"unreproduced {distractor['error']}",
        )
    checks.need(
        item["calculator_path"][0]["expr"] == "2*30/5"
        and item["calculator_path"][0]["reads"] == "12",
        "calculator path differs",
    )
    checks.need(
        item["figure"]["alt"]
        == (
            "Diagram: Right triangle. It shows 3 labelled points, 3 segments and "
            "1 marked angle. It is not drawn to scale."
        )
        and "12" not in item["figure"]["long_description"]
        and "30" not in item["figure"]["long_description"]
        and item["figure"]["long_description"]
        == (
            "The labelled points are A, B and C. The segments form the closed outline ABC. "
            "Segment AB has no label. Segment AC is labelled 5. Segment BC has no label. "
            "Angle BAC is marked as a right angle. The figure is not drawn to scale."
        ),
        "accessible figure description reveals the answer or solution data",
    )
    return checks.record(
        "exact",
        "30=(1/2)b(5), so b=12; substitution and doubling-area-then-dividing-by-height agree",
        ["solve 30=(1/2)b(5)", "compute 2(30)/5 and verify (1/2)(12)(5)=30"],
    )


def q04(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-upper-q04") if item is None else item
    x1, y1, x2, y2, x3, y3, x4, y4, xt = checks.inputs(
        item,
        "x1",
        "y1",
        "x2",
        "y2",
        "x3",
        "y3",
        "x4",
        "y4",
        "xt",
        task="what output is predicted when the input setting is 6?",
        bindings=[
            checks.bound(
                "stem",
                "A least-squares line is fit to the data. According to the model, "
                "what output is predicted when the input setting is <<xt>>?",
                "2",
            ),
            checks.bound("stem", "Input setting", "1.columns.0"),
            checks.bound("stem", "Output (units)", "1.columns.1"),
            *[
                checks.bound("stem", f"<<{name}>>", f"1.rows.{row}.{col}")
                for row, (a, b) in enumerate(
                    (("x1", "y1"), ("x2", "y2"), ("x3", "y3"), ("x4", "y4"))
                )
                for col, name in enumerate((a, b))
            ],
        ],
    )
    xs, ys = [x1, x2, x3, x4], [y1, y2, y3, y4]
    xbar, ybar = sum(xs) / 4, sum(ys) / 4
    slope = sum((x - xbar) * (y - ybar) for x, y in zip(xs, ys, strict=True)) / sum(
        (x - xbar) ** 2 for x in xs
    )
    intercept = ybar - slope * xbar
    prediction = slope * xt + intercept
    checks.need(
        (slope, intercept, prediction) == (Fraction(13, 5), Fraction(5, 2), Fraction(181, 10)),
        "least-squares calculation changed",
    )
    checks.need(
        sum(y - (slope * x + intercept) for x, y in zip(xs, ys, strict=True)) == 0
        and prediction == Fraction(13 * xt, 5) + Fraction(5, 2),
        "fit/prediction methods disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, value in opts.items() if value == prediction])
    wrong = {
        "uses-endpoints-only": Fraction(183, 10),
        "fits-last-two-points": Fraction(19),
        "uses-next-input": Fraction(207, 10),
    }
    for distractor in item["distractors"]:
        checks.need(
            opts[distractor["option"]] == wrong[distractor["error"]],
            f"unreproduced {distractor['error']}",
        )
    path = item["calculator_path"]
    raw_pairs = [(x1, y1), (x2, y2), (x3, y3), (x4, y4)]
    checks.need(
        len(path) == 3
        and path[0]["op"] == "evaluate"
        and all(f"({x}, {y})" in path[0]["reads"] for x, y in raw_pairs)
        and "Fit the least-squares line" in path[0]["reads"]
        and path[0]["expr"]
        == (
            "((1-2.5)*(5-9)+(2-2.5)*(8-9)+(3-2.5)*(10-9)+(4-2.5)*(13-9))"
            "/((1-2.5)^2+(2-2.5)^2+(3-2.5)^2+(4-2.5)^2)"
        )
        and path[1]["expr"] == "9-2.6*2.5"
        and path[2]["expr"] == "2.6*6+2.5",
        "calculator path must fit from raw pairs, find intercept, and predict",
    )
    return checks.record(
        "exact",
        "least-squares y=2.6x+2.5; y(6)=18.1",
        ["covariance over variance", "evaluate fitted line"],
    )


def q05(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-upper-q05") if item is None else item
    a, b, c, line_slope = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "line_slope",
        task="At what positive setting do their readings agree?",
        bindings=[
            checks.bound(
                "stem",
                "Two instruments report readings of \\((x+<<a>>)(x−<<b>>)\\) and "
                "\\(<<line_slope>>x+<<c>>\\) for a setting \\(x\\). At what positive setting do "
                "their readings agree?",
            )
        ],
    )
    # (x+a)(x-b) = line_slope*x + c gives x² - total*x - magnitude = 0.
    total = b + line_slope - a
    magnitude = a * b + c
    discriminant = total**2 + 4 * magnitude
    radical = isqrt(int(discriminant))
    checks.need(radical**2 == discriminant, "instrument roots are no longer rational")
    negative, positive = (total - radical) / 2, (total + radical) / 2
    checks.need((negative, positive) == (-9, 15), "instrument roots differ")
    for root in (negative, positive):
        checks.need((root + a) * (root - b) == line_slope * root + c, "readings differ")
    checks.need(line_slope * positive + c == 204, "positive-setting reading differs")
    opts = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, value in opts.items() if value == positive])
    wrong = {
        "reverses-linear-term-sign": (-total + radical) / 2,
        "divides-only-first-term-by-two": total / 2 + radical,
        "reports-constant-magnitude": magnitude,
    }
    for distractor in item["distractors"]:
        checks.need(
            opts[distractor["option"]] == wrong[distractor["error"]],
            f"unreproduced {distractor['error']}",
        )
    return checks.record(
        "exact",
        "(x+2)(x−3)=5x+129; roots −9, 15; common reading 204",
        ["expand and factor", "verify roots in equation"],
    )


def records() -> dict[str, dict[str, Any]]:
    return {f"sat-5-m2-upper-q0{i}": fn() for i, fn in enumerate((q01, q02, q03, q04, q05), 1)}


def test_real_items() -> None:
    assert len(records()) == 5


@pytest.mark.parametrize(
    "fn,item_id",
    [(fn, f"sat-5-m2-upper-q0{i}") for i, fn in enumerate((q01, q02, q03, q04, q05), 1)],
)
def test_changed_key_is_rejected(fn: Any, item_id: str) -> None:
    item = checks.load(item_id)
    item["key"] = "A" if item["key"] != "A" else "B"
    with pytest.raises(checks.CheckFailure):
        fn(item)


@pytest.mark.parametrize(
    "fn,item_id,param",
    [
        (q01, "sat-5-m2-upper-q01", "h"),
        (q02, "sat-5-m2-upper-q02", "coef"),
        (q03, "sat-5-m2-upper-q03", "area"),
        (q03, "sat-5-m2-upper-q03", "height"),
        (q04, "sat-5-m2-upper-q04", "xt"),
        (q05, "sat-5-m2-upper-q05", "a"),
    ],
)
def test_changed_param_is_rejected(fn: Any, item_id: str, param: str) -> None:
    item = checks.load(item_id)
    item["params"][param] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
