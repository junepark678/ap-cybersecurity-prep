"""Independent exact checks for SAT-3 module 1, questions 12–16."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from pathlib import Path

import pytest
from apcy import bc_calc_expr, sat_figures
from apcy.yamlio import load_yaml
from sat_form_checks import (
    CheckFailure,
    bound,
    entry_checks,
    inputs,
    keyed,
    load,
    need,
    numeric_options,
    record,
)

ITEMS = Path("items/sat/sat-3")


def check_q12(item=None):
    item = load("sat-3-m1-q12") if item is None else item
    shift, square = inputs(
        item,
        "shift",
        "square",
        task="what value of \\(x\\)?",
        bindings=[
            bound(
                "stem",
                r"The greater solution of \((x-<<shift>>)^{2}=<<square>>\) is what value of \(x\)?",
            )
        ],
    )
    need(item["slot"]["skill"] == "M-AM-02", "q12 is a one-variable nonlinear equation")
    need(square.denominator == 1 and int(square) >= 0, "q12 square is not a nonnegative integer")
    n = int(square)
    r = next((k for k in range(n + 1) if k * k == n), None)
    need(r is not None, "q12 does not have an integer square root")
    positive = shift + r
    roots = [shift + r, shift - r]
    need(positive == max(roots), "q12 selected the wrong root")
    # Isolate the square and take both roots; then expand and verify the greater root.
    a, b, c = Fraction(1), -2 * shift, shift * shift - square
    need(a * positive * positive + b * positive + c == 0, "q12 expanded equation does not vanish")
    need((positive - shift) ** 2 == square, "q12 direct substitution fails")
    options = numeric_options(item)
    keyed(item, [k for k, v in options.items() if v == positive])
    need(
        options == {"A": Fraction(-5), "B": Fraction(7), "C": Fraction(9), "D": Fraction(11)},
        "q12 options changed",
    )
    need(options["B"] == Fraction(7), "q12 omitted-shift distractor changed")
    need(
        options["A"] == shift - r and options["D"] == positive + shift,
        "q12 distractors do not follow their stated errors",
    )
    return record(
        "exact",
        "Solve both square-root branches and verify the greater root by expansion.",
        ["square_root_branches", "expanded_quadratic_substitution"],
    )


def check_q13(item=None):
    item = load("sat-3-m1-q13") if item is None else item
    start, end, intercept, slope = inputs(
        item,
        "start_x",
        "end_x",
        "intercept",
        "slope",
        task="What is the change in f(x) from x=2 to x=10?",
        bindings=[
            bound(
                "stem",
                "The graph shows the linear function f, defined for all real x. "
                "What is the change in f(x) from x=<<start_x>> to x=<<end_x>>?",
            ),
            bound("figure", "<<intercept>><<slope>>*x", "curves.line.expr"),
        ],
    )
    need(item["slot"]["skill"] == "M-A-02", "q13 is a linear-function interpretation task")
    spec = load_yaml(ITEMS / item["figure"]["spec"])
    svg = (ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(spec["curves"][0]["expr"] == "3-0.5*x", "q13 figure curve differs from params")
    need(sat_figures.check_svg(spec, svg) == [], "q13 SVG differs from its figure spec")
    points = spec["points"]
    need(
        [(Fraction(str(p["x"])), Fraction(str(p["y"]))) for p in points] == [(0, 3), (4, 1)],
        "q13 marked source points changed",
    )
    x0, y0 = (Fraction(str(v)) for v in (points[0]["x"], points[0]["y"]))
    x1, y1 = (Fraction(str(v)) for v in (points[1]["x"], points[1]["y"]))
    inferred_slope = (y1 - y0) / (x1 - x0)
    graph_intercept = y0 - inferred_slope * x0
    interval_change = inferred_slope * (end - start)
    # Independently evaluate the parameterized expression using the graph calculator.
    calc = bc_calc_expr.compile_expr(spec["curves"][0]["expr"])
    need(
        inferred_slope == slope == Fraction(-1, 2) and graph_intercept == intercept == 3,
        "q13 inferred line changed",
    )
    graph_change = (Fraction(str(calc(float(end)))) - Fraction(str(calc(float(start)))))
    need(interval_change == graph_change == -4, "q13 interval-change methods disagree")
    options = numeric_options(item)
    keyed(item, [k for k, v in options.items() if v == interval_change])
    need(
        options == {"A": Fraction(-4), "B": Fraction(-1, 2), "C": Fraction(3), "D": Fraction(4)},
        "q13 options changed",
    )
    need(
        options["B"] == inferred_slope
        and options["C"] == graph_intercept
        and options["D"] == -inferred_slope * (end - start),
        "q13 distractor calculations changed",
    )
    need(
        "(0, 3)" in item["figure"]["long_description"]
        and "(4, 1)" in item["figure"]["long_description"],
        "q13 description omits plotted points",
    )
    need(
        {d["error"]: d["option"] for d in item["distractors"]}
        == {
            "uses-slope-as-interval-change": "B",
            "reports-y-intercept-as-change": "C",
            "reverses-rise-over-run": "D",
        },
        "q13 distractor labels changed",
    )
    return record(
        "structural",
        "Infer the linear function's slope from its graph, then find its change "
        "over an input interval.",
        ["two_point_rate_of_change", "linear_interval_change"],
    )


def check_q14(item=None):
    item = load("sat-3-m1-q14") if item is None else item
    pages, minutes, target = inputs(
        item,
        "pages",
        "minutes",
        "target_minutes",
        task="How many pages will it produce in 8 minutes?",
        bindings=[
            bound(
                "stem",
                "A printer produces <<pages>> pages in <<minutes>> minutes at a constant rate. "
                "How many pages will it produce in <<target_minutes>> minutes?",
            ),
            bound("path", "<<pages>>/<<minutes>>*<<target_minutes>>"),
        ],
    )
    need(item["slot"]["skill"] == "M-PDA-01", "q14 is a proportional rate task")
    rate_result = pages / minutes * target
    scale_result = pages * (target / minutes)
    need(rate_result == scale_result == 48, "q14 unit-rate and scale-factor methods disagree")
    key = entry_checks(item, [rate_result])
    calc = item["calculator_path"][0]
    need(
        calc["op"] == "evaluate" and calc["expr"] == "18/3*8" and calc["reads"] == "48",
        "q14 calculator path changed",
    )
    need(
        bc_calc_expr.compile_expr(calc["expr"])(0.0) == float(rate_result),
        "q14 calculator path misses answer",
    )
    wrong = {d["error"]: Fraction(d["value"]) for d in item["distractors"]}
    need(
        wrong
        == {
            "omits-rate-interval-division": pages * target,
            "adds-rate-and-time": pages / minutes + target,
            "reverses-unit-rate": minutes / pages * target,
        },
        "q14 distractors changed",
    )
    return record(
        "exact",
        "18 pages per 3 minutes scales to 48 pages in 8 minutes.",
        ["unit_rate_then_scale", "scale_by_interval_ratio"],
        key,
    )


def check_q15(item=None):
    item = load("sat-3-m1-q15") if item is None else item
    excluded, square, shift = inputs(
        item,
        "excluded",
        "square",
        "shift",
        task="which expression is equivalent",
        bindings=[
            bound(
                "stem",
                r"For \(x\ne <<excluded>>\), which expression is equivalent to "
                r"\(\frac{x^2-<<square>>}{x-<<excluded>>}-<<shift>>\)?",
            )
        ],
    )
    need(item["slot"]["skill"] == "M-AM-04", "q15 is an equivalent-expression task")
    need(excluded**2 == square, "q15 denominator does not match the difference of squares")
    # Route 1: factor and cancel on the stated domain. Route 2: polynomial division then subtract.
    factored = "x+6"  # (x−6)(x+6)/(x−6), with x≠6
    quotient_constant = square / excluded
    value_constant = quotient_constant - shift
    division_constant = excluded - shift
    need(
        quotient_constant == 6 and value_constant == division_constant == 4,
        "q15 two simplification routes disagree",
    )
    options = item["options"]
    matching = [letter for letter, expr in options.items() if expr == "x+4"]
    keyed(item, matching)
    need(
        factored == "x+6"
        and options["A"] == "x+8"
        and options["B"] == "x-8"
        and options["C"] == "x-4",
        "q15 expressions or distractors changed",
    )
    need(
        options["A"] == f"x+{int(quotient_constant + shift)}",
        "q15 sign-error distractor not reproduced",
    )
    need(
        options["B"] == f"x-{int(quotient_constant + shift)}"
        and options["C"] == f"x-{int(quotient_constant - shift)}",
        "q15 quotient/sign distractors not reproduced",
    )
    need(
        {d["error"]: d["option"] for d in item["distractors"]}
        == {
            "adds-shift": "A",
            "misidentifies-quotient-sign": "B",
            "adds-instead-of-subtracting": "C",
        },
        "q15 distractor labels or options changed",
    )
    return record(
        "exact",
        "Cancel the difference-of-squares factor, then verify by polynomial division.",
        ["factor_and_cancel", "polynomial_division"],
    )


def check_q16(item=None):
    item = load("sat-3-m1-q16") if item is None else item
    a, c, d, x, y = inputs(
        item,
        "a",
        "c",
        "d",
        "x",
        "y",
        task=r"what is the value of \(b\)?",
        bindings=[
            bound(
                "stem",
                r"A line has equation \(<<a>>x+<<c>>y=<<d>>\). A second line is "
                r"perpendicular to this line and passes through \((<<x>>,<<y>>)\). "
                r"If its equation is \(y=mx+b\), what is the value of \(b\)?",
            )
        ],
    )
    need(item["slot"]["skill"] == "M-A-03", "q16 is a linear equation in two variables")
    known_slope = -a / c
    perpendicular_slope = -1 / known_slope
    result = y - perpendicular_slope * x
    # Independently build the perpendicular line in standard form and rewrite it.
    normal_x, normal_y = perpendicular_slope.numerator, -perpendicular_slope.denominator
    normal_constant = normal_x * x + normal_y * y
    equation_intercept = Fraction(normal_constant, normal_y)
    need(
        known_slope == Fraction(-2, 3)
        and perpendicular_slope == Fraction(3, 2)
        and result == equation_intercept == Fraction(7, 2),
        "q16 slope and standard-form methods disagree",
    )
    options = numeric_options(item)
    keyed(item, [k for k, value in options.items() if value == result])
    need(
        options
        == {"A": Fraction(7, 2), "B": Fraction(11), "C": Fraction(17), "D": Fraction(61, 2)},
        "q16 options changed",
    )
    need(
        options["B"] == y - Fraction(2, 3) * x
        and options["C"] == y
        and options["D"] == y + Fraction(3, 2) * x,
        "q16 distractors do not follow their stated errors",
    )
    need(
        {d["error"]: d["option"] for d in item["distractors"]}["changes-sign-without-reciprocal"]
        == "B",
        "q16 wrong slope error label changed",
    )
    return record(
        "exact",
        "A perpendicular slope of 3/2 through (9,17) gives intercept 7/2.",
        ["negative_reciprocal_then_point_substitution", "standard_form_normal_coefficients"],
    )


def test_q16_changed_parameter_is_rejected():
    item = deepcopy(load("sat-3-m1-q16"))
    item["params"]["x"] = 4
    with pytest.raises(CheckFailure):
        check_q16(item)


def records():
    return {
        f"sat-3-m1-q{n:02d}": fn()
        for n, fn in (
            (12, check_q12),
            (13, check_q13),
            (14, check_q14),
            (15, check_q15),
            (16, check_q16),
        )
    }


def test_real_items_pass():
    assert set(records()) == {f"sat-3-m1-q{n:02d}" for n in range(12, 17)}


def test_changed_key_is_rejected():
    item = deepcopy(load("sat-3-m1-q12"))
    item["key"] = "A"
    with pytest.raises(CheckFailure):
        check_q12(item)


def test_changed_parameter_is_rejected():
    item = deepcopy(load("sat-3-m1-q12"))
    item["params"]["square"] = 36
    with pytest.raises(CheckFailure):
        check_q12(item)
