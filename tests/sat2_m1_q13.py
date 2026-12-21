"""Independent checks for SAT-2 module 1, questions 13–18."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction

import pytest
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


def check_q13(item=None):
    item = load("sat-2-m1-q13") if item is None else item
    a, b, c = inputs(
        item,
        "a",
        "b",
        "c",
        task="What value of x satisfies the equation?",
        bindings=[
            bound(
                "stem",
                r"A technician uses the equation \(<<a>>(x-<<b>>)=<<c>>\) to relate two readings. "
                "What value of x satisfies the equation?",
            )
        ],
    )
    options = numeric_options(item)
    value1 = c / a + b
    value2 = (c + a * b) / a
    need(value1 == value2 == 10, "the two equation-solving routes disagree")
    keyed(item, [k for k, v in options.items() if v == value1])
    need(
        options["A"] == a and options["B"] == c / a and options["C"] == value1 - 1,
        "q13 distractors do not match stated errors",
    )
    return record(
        "exact",
        "4(x−3)=28; isolate x by division/addition and by expansion.",
        ["inverse_operations", "expand_then_isolate"],
    )


def check_q14(item=None):
    item = load("sat-2-m1-q14") if item is None else item
    p, m = inputs(
        item,
        "p",
        "m",
        task="Which value is the lower endpoint of the estimate's margin-of-error interval?",
        bindings=[
            bound(
                "stem",
                "A survey estimates that a proportion \\(<<p>> percent\\) of residents "
                "support a proposal, "
                "with a margin of error of \\(<<m>>\\) percentage points. Which value is the lower "
                "endpoint of the estimate's margin-of-error interval?",
            ),
            bound("path", "<<p>>-<<m>>"),
        ],
    )
    options = numeric_options(item)
    value = p - m
    need(value == (2 * p - (p + m)) == 54, "q14 lower endpoint recomputation failed")
    keyed(item, [k for k, v in options.items() if v == value])
    need(
        options["A"] == p / 2 and options["B"] == p - 2 * m and options["D"] == p + m,
        "q14 distractors do not match stated errors",
    )
    need(item["calculator_path"][0]["reads"] == str(value), "q14 calculator path is inconsistent")
    return record(
        "exact",
        "58% with ±4 percentage points; subtract margin and use interval endpoint.",
        ["subtract_margin", "interval_endpoint"],
    )


def check_q15(item=None):
    item = load("sat-2-m1-q15") if item is None else item
    b, power = inputs(
        item,
        "b",
        "power",
        task="What is the positive value of x at an x-intercept of the graph?",
        bindings=[
            bound(
                "stem",
                "A machine's operating values are modeled by the equation \\(x^<<power>>=<<b>>\\). "
                "A graphing calculator displays the graph of \\(y=x^<<power>>-<<b>>\\). "
                "What is the "
                "positive value of x at an x-intercept of the graph?",
            ),
            bound("path", "x^<<power>>-<<b>>"),
        ],
    )
    options = numeric_options(item)
    roots = [lib_sqrt(b), -lib_sqrt(b)]
    positive = lib_sqrt(b)
    need(power == 2 and positive == 7 and roots == [7, -7], "q15 algebraic roots are wrong")
    need(
        item["calculator_path"][0]["expr"] == "x^2-49"
        and "x=-7" in item["calculator_path"][0]["reads"]
        and "x=7" in item["calculator_path"][0]["reads"],
        "q15 graph path omits a root",
    )
    keyed(item, [k for k, v in options.items() if v == positive])
    need(
        options["A"] == -positive and options["D"] == b and options["C"] > positive,
        "q15 distractors do not match stated errors",
    )
    return record(
        "exact",
        "Zeros of x²−49; factor and check the positive square root against the plotted intercepts.",
        ["factor_equation", "graph_intercepts"],
    )


def lib_sqrt(value: Fraction) -> Fraction:
    import math

    numerator = math.isqrt(value.numerator)
    denominator = math.isqrt(value.denominator)
    need(
        numerator * numerator == value.numerator and denominator * denominator == value.denominator,
        "expected a rational square root",
    )
    return Fraction(numerator, denominator)


def check_q16(item=None):
    item = load("sat-2-m1-q16") if item is None else item
    x1, y1, x2, y2, target = inputs(
        item,
        "x1",
        "y1",
        "x2",
        "y2",
        "target",
        task="value of",
        bindings=[
            bound(
                "stem",
                "A linear function \\(f\\) satisfies \\(f(<<x1>>)=<<y1>>\\) and "
                "\\(f(<<x2>>)=<<y2>>\\). What is the value of \\(f(<<target>>)\\)?",
            )
        ],
    )
    options = numeric_options(item)
    slope = (y2 - y1) / (x2 - x1)
    value1 = y2 + slope * (target - x2)
    intercept = y1 - slope * x1
    value2 = slope * target + intercept
    need(value1 == value2 == 29, "q16 linear evaluation routes disagree")
    keyed(item, [k for k, v in options.items() if v == value1])
    need(
        options["A"] == y1 + slope
        and options["B"] == y2 + slope
        and options["C"] == y2 + (target - x2),
        "q16 distractors do not match stated errors",
    )
    return record(
        "exact",
        "Use the secant slope between (2,7), (8,19), then evaluate at 13 in point-slope and "
        "slope-intercept forms.",
        ["point_slope", "slope_intercept"],
    )


def check_q17(item=None):
    item = load("sat-2-m1-q17") if item is None else item
    a, b, c, d, e = inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "e",
        task="For all values of",
        bindings=[
            bound(
                "stem",
                "For all values of \\(x\\), \\(<<a>>(<<b>>x+<<c>>)-<<d>>(x-<<e>>)=<<b>>x+k\\). "
                "What is the value of \\(k\\)?",
            )
        ],
    )
    value1 = a * c + d * e
    value2 = (a * b - d) * 0 + a * c + d * e
    need(value1 == value2 == 19, "q17 constant-term routes disagree")
    key = entry_checks(item, [value1])
    need(
        Fraction(11) == a * c - d * e
        and Fraction(15) == a * c
        and Fraction(21) == value1 + (a * b - d),
        "q17 distractors do not match stated errors",
    )
    return record(
        "exact",
        "Distribute and collect the constant; set x=0 in the identity as an independent check.",
        ["expand_collect", "zero_substitution"],
        key,
    )


def check_q18(item=None):
    item = load("sat-2-m1-q18") if item is None else item
    a, b, c, x = inputs(
        item,
        "a",
        "b",
        "c",
        "x",
        task="A pair of values",
        bindings=[
            bound(
                "stem",
                "A pair of values \\((x,y)\\) satisfies \\(<<a>>x+<<b>>y=<<c>>\\). "
                "If \\(x=<<x>>\\), what is the value of \\(y\\)?",
            )
        ],
    )
    value1 = (c - a * x) / b
    value2 = (c / b) - (a / b) * x
    need(value1 == value2 == 5, "q18 coordinate-solving routes disagree")
    key = entry_checks(item, [value1])
    need(
        Fraction(9) == (c - a) / b and Fraction(15) == c - a * x and Fraction(31) == c,
        "q18 distractors do not match stated errors",
    )
    return record(
        "exact",
        "Substitute x=4 and isolate y; check with the solved coordinate formula.",
        ["substitute_isolate", "solve_for_y"],
        key,
    )


def records():
    return {
        "sat-2-m1-q13": check_q13(),
        "sat-2-m1-q14": check_q14(),
        "sat-2-m1-q15": check_q15(),
        "sat-2-m1-q16": check_q16(),
        "sat-2-m1-q17": check_q17(),
        "sat-2-m1-q18": check_q18(),
    }


@pytest.mark.parametrize(
    "checker", [check_q13, check_q14, check_q15, check_q16, check_q17, check_q18]
)
def test_key_mutation_is_rejected(checker):
    item = load(f"sat-2-m1-q{checker.__name__[-2:]}")
    mutated = deepcopy(item)
    if isinstance(mutated["key"], list):
        mutated["key"] = ["999"]
    else:
        mutated["key"] = "A" if mutated["key"] != "A" else "B"
    with pytest.raises(CheckFailure):
        checker(mutated)


@pytest.mark.parametrize(
    "checker", [check_q13, check_q14, check_q15, check_q16, check_q17, check_q18]
)
def test_parameter_mutation_is_rejected(checker):
    item = load(f"sat-2-m1-q{checker.__name__[-2:]}")
    mutated = deepcopy(item)
    first = next(iter(mutated["params"]))
    mutated["params"][first] += 1
    with pytest.raises(CheckFailure):
        checker(mutated)


def test_real_items_pass():
    assert set(records()) == {f"sat-2-m1-q{i:02}" for i in range(13, 19)}
