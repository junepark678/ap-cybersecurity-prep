"""Independent mathematical checks for SAT-3 module 1 questions 17–22."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Any

import sat_form_checks as checks
from apcy import sat_figures

ROOT = Path(__file__).resolve().parents[1]


def q17(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-3-m1-q17") if item is None else item
    h, k, near, nearval, mirror, mirrorval, far = checks.inputs(
        item,
        "h",
        "k",
        "near",
        "nearval",
        "mirror",
        "mirrorval",
        "far",
        task="What is \\(g(-1)\\)?",
        bindings=[
            checks.bound(
                "stem",
                r"A function is defined by \(g(x)=a(x-h)^2+k\), where \(g(<<h>>)=<<k>>\), "
                r"\(g(<<near>>)=<<nearval>>\), and \(g(<<mirror>>)=<<mirrorval>>\). "
                r"What is \(g(<<far>>)\)?",
            )
        ],
    )
    checks.need((mirror + near) / 2 == h, "equal outputs do not establish the stated axis")
    checks.need(mirrorval == nearval and mirrorval != k, "symmetry data do not force a unique axis")
    # Equal values at distinct inputs force h to their midpoint for a nonconstant quadratic.
    axis = (mirror + near) / 2
    vertex_value = k
    a = (nearval - vertex_value) / (near - axis) ** 2
    first = a * (far - axis) ** 2 + vertex_value
    second = vertex_value + (nearval - vertex_value) * (far - axis) ** 2 / (near - axis) ** 2
    key = checks.entry_checks(item, [first])
    checks.need(
        first == second and a == 3 and axis == h and first == 23,
        "uniqueness or evaluation check failed",
    )
    wrong = {
        "wrong-distance": k + a,
        "omits-vertical-shift": a * (far - h) ** 2,
        "reverses-terms": k - a * (far - h) ** 2,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"a={a}, g({far})={first}",
        ["recover scale then evaluate", "scale the squared offset ratio"],
        key,
    )


def q18(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-3-m1-q18") if item is None else item
    a1, b1, c1, a2, c2, p, q = checks.inputs(
        item,
        "a1",
        "b1",
        "c1",
        "a2",
        "c2",
        "p",
        "q",
        task="What is \\(4x+3y\\)?",
        bindings=[
            checks.bound(
                "stem",
                r"The system \(<<a1>>x+<<b1>>y=<<c1>>\) and \(<<a2>>x-y=<<c2>>\) has solution \((x,y)\). What is \(<<p>>x+<<q>>y\)?",  # noqa: E501,
            )
        ],
    )
    b2 = Fraction(-1)
    det = a1 * b2 - a2 * b1
    x = (c1 * b2 - c2 * b1) / det
    y = (a1 * c2 - a2 * c1) / det
    x2 = (c1 - b1 * y) / a1
    value = p * x + q * y
    checks.need(
        x2 == x and a1 * x + b1 * y == c1 and a2 * x + b2 * y == c2,
        "substitution and elimination disagree",
    )
    checks.need(
        item["key"] == [str(value)] and value == 22, "SPR key differs from solved combination"
    )
    for d in item["distractors"]:
        expect = {
            "uses-minus-y": p * x - y,
            "coefficient-slip": p * x + 2 * y,
            "adds-y-term-twice": p * x + 2 * q * y,
        }[d["error"]]
        checks.need(Fraction(d["value"]) == expect, f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"solution ({x},{y}), combination {value}",
        ["determinants", "elimination and substitution"],
        [value],
    )


def q19(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-3-m1-q19") if item is None else item
    hyp, leg = checks.inputs(
        item,
        "hyp",
        "leg",
        task="Find \\(\\tan A\\).",
        bindings=[
            checks.bound("figure", "Right triangle ABC", "title"),
            checks.bound("figure", "<<hyp>>", "segments.ab.label"),
            checks.bound("figure", "<<leg>>", "segments.ac.label"),
        ],
    )
    spec = checks.load_yaml(ROOT / "items/sat/sat-3" / item["figure"]["spec"])
    svg = (ROOT / "items/sat/sat-3" / item["figure"]["svg"]).read_text()
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG differs from spec")
    a, b, c = [next(p for p in spec["points"] if p["id"] == n) for n in "ABC"]
    checks.need(
        (b["x"] - a["x"]) ** 2 + (b["y"] - a["y"]) ** 2 == hyp**2
        and (c["x"] - a["x"]) ** 2 + (c["y"] - a["y"]) ** 2 == leg**2,
        "graphic coordinates disagree with labelled sides",
    )
    missing = (hyp**2 - leg**2).numerator
    import math

    opp = Fraction(math.isqrt(missing))
    v1 = opp / leg
    v2 = abs(Fraction(b["y"] - c["y"], c["x"] - a["x"]))
    checks.need(v1 == v2 and opp**2 == missing, "Pythagorean and coordinate methods disagree")
    opts = {"A": Fraction(7, 24), "B": Fraction(24, 25), "C": Fraction(18, 7), "D": Fraction(24, 7)}
    checks.keyed(item, [letter for letter, v in opts.items() if v == v1])
    wrong = {
        "reverse-opposite-adjacent": leg / opp,
        "sine-for-tangent": opp / hyp,
        "subtract-lengths-for-square": (hyp - leg) / leg,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "structural",
        f"missing leg {opp}; tan A={v1}",
        ["Pythagorean theorem and ratio", "figure coordinate differences"],
    )


def q20(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-3-m1-q20") if item is None else item
    vals = checks.inputs(
        item,
        "hours",
        "x1",
        "x2",
        "x3",
        "x4",
        "x5",
        "y1",
        "y2",
        "y3",
        "y4",
        "y5",
        task="Which statement correctly describes the change in the fitted line?",
        bindings=[
            checks.bound(
                "stem",
                "A technician records output at different operating times. The scatterplot shows the observed pairs, including the observation at <<hours>> hours. A least-squares line is fitted to all observations and then refitted after that observation is removed.",  # noqa: E501
            ),
            checks.bound("figure", "Output by operating time", "title"),
            checks.bound("figure", "Time (hours)", "x_label"),
            checks.bound("figure", "Output (units)", "y_label"),
            checks.bound("figure", "<<x1>>, <<x2>>, <<x3>>, <<x4>>, <<x5>>", "points.x"),
            checks.bound("figure", "<<y1>>, <<y2>>, <<y3>>, <<y4>>, <<y5>>", "points.y"),
        ],
    )
    hours = vals[0]
    xs = list(vals[1:6])
    ys = list(vals[6:11])
    spec = checks.load_yaml(ROOT / "items/sat/sat-3" / item["figure"]["spec"])
    svg = (ROOT / "items/sat/sat-3" / item["figure"]["svg"]).read_text()
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG differs from spec")
    pts = list(zip(xs, ys))
    checks.need(
        [(Fraction(p["x"]), Fraction(p["y"])) for p in spec["points"]] == pts,
        "plot data differ from bound data",
    )

    def fit(data: list[tuple[Fraction, Fraction]]) -> tuple[Fraction, Fraction]:
        n = len(data)
        sx = sum(x for x, y in data)
        sy = sum(y for x, y in data)
        sxx = sum(x * x for x, y in data)
        sxy = sum(x * y for x, y in data)
        m = (n * sxy - sx * sy) / (n * sxx - sx * sx)
        return m, (sy - m * sx) / n

    m, b = fit(pts)
    kept = [p for p in pts if p[0] != hours]
    m2, b2 = fit(kept)
    # Centered covariance is an independent calculation of the full-data slope.
    mc = sum(
        (x - sum(z for z, _ in pts) / len(pts)) * (y - sum(z for _, z in pts) / len(pts))
        for x, y in pts
    ) / sum((x - sum(z for z, _ in pts) / len(pts)) ** 2 for x, y in pts)
    checks.need(
        mc == m and (m, b, m2, b2) == (Fraction(4), Fraction(-4), Fraction(2), Fraction(0)),
        "independent regression calculations disagree",
    )
    change = "The slope decreases from 4 to 2, and the intercept increases from −4 to 0."
    checks.need(
        item["options"][item["key"]] == change, "key text does not state the recomputed change"
    )
    checks.keyed(
        item,
        [
            letter
            for letter, t in item["options"].items()
            if (letter == "A" and m > m2 and b < b2)
            or (letter == "B" and m > m2 and b2 < b)
            or (letter == "C" and m2 > m)
            or (letter == "D" and m > m2 and b == b2)
        ],
    )
    for d in item["distractors"]:
        checks.need(d["option"] in item["options"], f"unknown distractor {d}")
    return checks.record(
        "structural",
        f"all: y={m}x+{b}; without endpoint: y={m2}x+{b2}",
        ["normal equations", "centered covariance and means"],
    )


def q21(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-3-m1-q21") if item is None else item
    linear, constant, slope = checks.inputs(
        item,
        "quadratic_linear",
        "quadratic_constant",
        "line_slope",
        task=(
            "For which x-interval is the quadratic graph below the line? "
            "Use the signs to show whether the actual crossings are included; "
            "give boundaries to the nearest tenth."
        ),
        bindings=[
            checks.bound(
                "stem",
                r"The graphs of \(y=x^{2}−<<quadratic_linear>>x+<<quadratic_constant>>\) and "
                r"\(y=<<line_slope>>x\) intersect at two points. "
                r"For which x-interval is the quadratic "
                r"graph below the line? Use the signs to show whether the actual crossings "
                r"are included; give boundaries to the nearest tenth.",
            )
        ],
    )
    A = Fraction(1)
    B = -(linear + slope)
    C = constant
    discriminant = B * B - 4 * A * C
    checks.need(discriminant > 0 and discriminant.denominator == 1, "two real crossings required")
    from decimal import Decimal, localcontext

    with localcontext() as ctx:
        ctx.prec = 40
        root_disc = Decimal(discriminant.numerator).sqrt()
        low = (Decimal(-B.numerator) - root_disc) / 2
        high = (Decimal(-B.numerator) + root_disc) / 2
        rounded_low = (low * 10 + Decimal("0.5")).to_integral_value(rounding="ROUND_FLOOR") / 10
        rounded_high = (high * 10 + Decimal("0.5")).to_integral_value(rounding="ROUND_FLOOR") / 10
    checks.need(
        (A, B, C, discriminant) == (1, -11, 2, 113)
        and (rounded_low, rounded_high) == (Decimal("0.2"), Decimal("10.8")),
        "crossings or nearest-tenth boundaries differ",
    )
    opts = item["options"]
    expected = {
        "A": "x ≤ 0.2 or x ≥ 10.8",
        "B": "0.2 < x < 10.8",
        "C": "0.3 < x < 7.7",
        "D": "0.2 ≤ x ≤ 10.8",
    }
    checks.need(opts == expected, "interval choices changed")
    checks.keyed(item, [letter for letter, value in opts.items() if value == expected["B"]])
    with localcontext() as ctx:
        ctx.prec = 40
        omitted_disc = Decimal(8**2 - 4 * 2).sqrt()
        omitted_low = (Decimal(8) - omitted_disc) / 2
        omitted_high = (Decimal(8) + omitted_disc) / 2
        omitted_rounded = tuple(
            (root * 10 + Decimal("0.5")).to_integral_value(rounding="ROUND_FLOOR") / 10
            for root in (omitted_low, omitted_high)
        )
    checks.need(
        omitted_rounded == (Decimal("0.3"), Decimal("7.7")),
        "omitting the line does not produce the listed distractor boundaries",
    )
    wrong = {
        "selects-exterior-rays": "x ≤ 0.2 or x ≥ 10.8",
        "omits-line-expression": f"{omitted_rounded[0]} < x < {omitted_rounded[1]}",
        "includes-intersection-endpoints": f"{rounded_low} ≤ x ≤ {rounded_high}",
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need(
        [step["expr"] for step in item["calculator_path"]] == ["x^2-8*x+2", "3*x"],
        "calculator plots differ from the stem equations",
    )
    with localcontext() as ctx:
        ctx.prec = 40
        checks.need(
            abs((high - Decimal(11) / 2) ** 2 - Decimal(113) / 4) < Decimal("1e-36")
            and abs((low - Decimal(11) / 2) ** 2 - Decimal(113) / 4) < Decimal("1e-36")
            and high + low == Decimal(11)
            and (low < Decimal(5) < high)
            and Decimal(5) ** 2 - Decimal(11) * Decimal(5) + 2 < 0,
            "quadratic roots and between-roots sign check disagree",
        )
        checks.need(
            low < Decimal("0.2") < Decimal("10.8") < high
            and Decimal("0.2") ** 2 - 11 * Decimal("0.2") + 2 < 0
            and Decimal("10.8") ** 2 - 11 * Decimal("10.8") + 2 < 0
            and abs(low ** 2 - 11 * low + 2) < Decimal("1e-36")
            and abs(high ** 2 - 11 * high + 2) < Decimal("1e-36"),
            "rounded labels must lie inside the below-line interval and approximate its crossings",
        )
    rationale = " ".join(block["text"] for block in item["rationale"])
    checks.need(
        all(
            token in rationale
            for token in ("0.1849", "10.8151", "strict", "actual crossings", "equal")
        )
        and "Choice A" in rationale and "Choice D" in rationale,
        "worked solutions must distinguish the strict interval from included equality points",
    )
    return checks.record(
        "exact",
        f"Below the line between crossings at approximately {rounded_low} and {rounded_high}.",
        ["equate graphs and solve quadratic", "complete square and test sign between roots"],
    )

def q22(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-3-m1-q22") if item is None else item
    comp_slope, comp_intercept, target = checks.inputs(
        item,
        "composition_slope",
        "composition_intercept",
        "target",
        task="What is \\(f(2)\\)?",
        bindings=[
            checks.bound(
                "stem",
                r"A decreasing linear function \(f\) satisfies "
                r"\(f(f(x))=<<composition_slope>>x+<<composition_intercept>>\) "
                r"for all real \(x\). What is \(f(<<target>>)\)?",
            )
        ],
    )
    checks.need(comp_slope > 0, "composition slope must be positive")
    import math

    root = math.isqrt(comp_slope.numerator)
    checks.need(
        comp_slope.denominator == 1 and root**2 == comp_slope,
        "composition slope is not a square",
    )
    slope = Fraction(-root)
    intercept = comp_intercept / (slope + 1)
    value = slope * target + intercept
    # Expand f(f(x)) at the requested input as an independent direct check.
    direct_composition = slope * value + intercept
    expected_composition = comp_slope * target + comp_intercept
    checks.need(
        slope**2 == comp_slope
        and intercept * (slope + 1) == comp_intercept
        and direct_composition == expected_composition,
        "coefficient comparison and direct composition disagree",
    )
    checks.need(value == -10, "function evaluation differs from intended answer")
    opts = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, v in opts.items() if v == value])
    wrong = {
        "multiplies-intercept-by-input": intercept * target,
        "reports-slope": slope,
        "ignores-decreasing-condition": root * target + comp_intercept / (root + 1),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"line slope {slope}, intercept {intercept}, f({target})={value}",
        ["coefficient comparison in f(f(x))", "direct substitution into the composition"],
    )


def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-3-m1-q{n:02d}": fn()
        for n, fn in zip(range(17, 23), (q17, q18, q19, q20, q21, q22), strict=True)
    }


def test_real_items_check() -> None:
    assert set(records()) == {f"sat-3-m1-q{n:02d}" for n in range(17, 23)}


def test_changed_q17_key_fails() -> None:
    item = checks.load("sat-3-m1-q17")
    item["key"] = ["24"]
    import pytest

    with pytest.raises(checks.CheckFailure):
        q17(item)


def test_changed_q17_param_fails() -> None:
    item = checks.load("sat-3-m1-q17")
    item["params"]["far"] = -2
    import pytest

    with pytest.raises(checks.CheckFailure):
        q17(item)


def test_changed_q22_key_fails() -> None:
    item = checks.load("sat-3-m1-q22")
    item["key"] = "B"
    import pytest

    with pytest.raises(checks.CheckFailure):
        q22(item)


def test_changed_q22_composition_fails() -> None:
    item = checks.load("sat-3-m1-q22")
    item["params"]["composition_intercept"] = 10
    import pytest

    with pytest.raises(checks.CheckFailure):
        q22(item)


def test_changed_q18_param_fails() -> None:
    item = checks.load("sat-3-m1-q18")
    item["params"]["c1"] = 17
    import pytest

    with pytest.raises(checks.CheckFailure):
        q18(item)


def test_changed_q19_figure_label_fails() -> None:
    item = checks.load("sat-3-m1-q19")
    item["params"]["leg"] = 8
    import pytest

    with pytest.raises(checks.CheckFailure):
        q19(item)


def test_changed_q21_key_fails() -> None:
    item = checks.load("sat-3-m1-q21")
    item["key"] = "A"
    import pytest

    with pytest.raises(checks.CheckFailure):
        q21(item)


def test_q21_with_ambient_decimal_precision_60() -> None:
    from decimal import getcontext, localcontext

    with localcontext() as ctx:
        ctx.prec = 60
        assert getcontext().prec == 60
        q21()


def test_q21_with_normal_decimal_precision_28() -> None:
    from decimal import getcontext, localcontext

    with localcontext() as ctx:
        ctx.prec = 28
        assert getcontext().prec == 28
        q21()


def test_changed_q21_param_fails() -> None:
    item = checks.load("sat-3-m1-q21")
    item["params"]["line_slope"] = 4
    import pytest

    with pytest.raises(checks.CheckFailure):
        q21(item)
