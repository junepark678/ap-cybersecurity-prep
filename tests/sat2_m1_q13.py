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
        task=(
            "Which value is the lower endpoint, in percent, of the estimate's "
            "margin-of-error interval?"
        ),
        bindings=[
            bound(
                "stem",
                "A survey estimates that <<p>> percent of residents support a proposal, "
                "with a margin of error of <<m>> percentage points. Which value is the "
                "lower endpoint, in percent, of the estimate's margin-of-error interval?",
            ),
            bound("path", "<<p>>-<<m>>"),
        ],
    )
    options = numeric_options(item)
    value = p - m
    need(value == 54 and value == (p + m) - 2 * m, "q14 endpoint paths disagree")
    keyed(item, [k for k, v in options.items() if v == value])
    need(
        options["A"] == p / 2 and options["B"] == p - 2 * m and options["D"] == p + m,
        "q14 distractors do not match stated errors",
    )
    need(
        item["calculator_path"][0]["expr"] == "58-4"
        and item["calculator_path"][0]["reads"] == "54",
        "q14 calculator path is inconsistent",
    )
    return record(
        "exact",
        "58% with a 4 percentage point margin; report the lower endpoint in percent.",
        ["subtract_margin", "interval_endpoint"],
    )


def check_q15(item=None):
    item = load("sat-2-m1-q15") if item is None else item
    power, b, c = inputs(
        item,
        "power",
        "b",
        "c",
        task="What is the positive value of x at an x-intercept of the graph?",
        bindings=[
            bound(
                "stem",
                "A machine's operating values are modeled by the equation "
                "\\(x^<<power>>-<<b>>x=<<c>>\\). A graphing calculator displays "
                "the graph of \\(y=x^<<power>>-<<b>>x-<<c>>\\). What is the "
                "positive value of x at an x-intercept of the graph?",
            ),
            bound("path", "x^<<power>>-<<b>>*x-<<c>>"),
        ],
    )
    options = numeric_options(item)
    need(power == 2 and b == 6 and c == 7, "q15 equation parameters changed")
    # Factor x^2−6x−7=(x−7)(x+1); verify both zeros directly.
    roots = [Fraction(-1), Fraction(7)]
    need(
        all(r * r - b * r - c == 0 for r in roots), "q15 factorization does not produce graph zeros"
    )
    keyed(item, [k for k, v in options.items() if v == 7])
    need(
        options["A"] == -1 and options["C"] == 11 and options["D"] == 7**2,
        "q15 wrong answers are not reproduced",
    )
    need(Fraction(8) + b / 2 == options["C"], "q15 quadratic-formula error does not yield C")
    need(
        item["calculator_path"][0]["expr"] == "x^2-6*x-7"
        and "x=-1" in item["calculator_path"][0]["reads"]
        and "x=7" in item["calculator_path"][0]["reads"],
        "q15 graph does not show both calculated intercepts",
    )
    return record(
        "exact",
        "Factor the quadratic and verify its two roots against the graphed intercepts.",
        ["factor_quadratic", "verify_zeros"],
    )


def check_q16(item=None):
    item = load("sat-2-m1-q16") if item is None else item
    x1, y1, x2, y2, target, scale, shift, offset = inputs(
        item,
        "x1",
        "y1",
        "x2",
        "y2",
        "target",
        "scale",
        "shift",
        "offset",
        task="What is",
        bindings=[
            bound(
                "stem",
                "A linear function \\(f\\) satisfies \\(f(<<x1>>)=<<y1>>\\) and "
                "\\(f(<<x2>>)=<<y2>>\\). A second function is defined by "
                "\\(g(x)=f(<<scale>>x-<<shift>>)+<<offset>>\\). What is "
                "\\(g(<<target>>)\\)?",
            )
        ],
    )
    options = numeric_options(item)
    slope = (y2 - y1) / (x2 - x1)
    intercept = y1 - slope * x1
    inner = scale * target - shift
    value1 = slope * inner + intercept + offset
    value2 = y2 + slope * (inner - x2) + offset
    need((x1, y1, x2, y2) == (1, 4, 6, 19), "q16 line parameters changed")
    need(value1 == value2 == 45, "q16 transformed evaluation routes disagree")
    keyed(item, [k for k, v in options.items() if v == value1])
    need(
        options["A"] == slope * target + intercept + shift
        and options["B"] == slope * inner + intercept
        and options["C"] == slope * inner + intercept + 3,
        "q16 distractors do not follow their stated errors",
    )
    return record(
        "exact",
        "Determine the line, transform the input, and apply the outside shift.",
        ["slope_intercept_then_transform", "point_slope_then_transform"],
    )


def check_q17(item=None):
    item = load("sat-2-m1-q17") if item is None else item
    p, q, r, s = inputs(
        item,
        "p",
        "q",
        "r",
        "s",
        task="What is the value of",
        bindings=[
            bound(
                "stem",
                "For all values of \\(x\\), "
                "\\(m(<<p>>x+<<q>>)-n(x-<<p>>)=kx+<<r>>\\), "
                "and \\(m+n=<<s>>\\). What is the value of \\(k\\)?",
            )
        ],
    )
    # Match constants, solve the resulting 2×2 system, then match x coefficients.
    det = q - p
    m1 = (r - p * s) / det
    n1 = s - m1
    value1 = p * m1 - n1
    # Eliminate n using m+n=s and verify the identity at two distinct x values.
    n2 = (q * s - r) / (q - p)
    m2 = s - n2
    value2 = m2 * (p + q) - n2 * (1 - p)
    # The second route directly checks the full expression's slope after recovering m,n.
    need(
        m1 == m2 and n1 == n2 and value1 == 11 and value2 == 31,
        "q17 coefficient-solving routes disagree",
    )
    need(q * m1 + p * n1 == r, "q17 constant terms do not match the identity")
    key = entry_checks(item, [value1])
    need(
        2 * m1 == 12 and n1 - p * m1 == -11 and r == 20,
        "q17 distractors do not match stated mistakes",
    )
    return record(
        "exact",
        "Match constants to infer both coefficients, then match x coefficients.",
        [
            "solve_coefficient_system_then_match_slope",
            "eliminate_one_coefficient_then_verify_identity",
        ],
        key,
    )


def check_q18(item=None):
    item = load("sat-2-m1-q18") if item is None else item
    a, c, x0, y0 = inputs(
        item,
        "a",
        "c",
        "x0",
        "y0",
        task="What is the x-intercept minus the y-intercept of the line?",
        bindings=[
            bound(
                "stem",
                "A line with equation \\(<<a>>x+by=<<c>>\\) passes through the point "
                "\\((<<x0>>,<<y0>>)\\). What is the x-intercept minus the y-intercept of the line?",
            )
        ],
    )
    b = (c - a * x0) / y0
    value1 = c / a - c / b
    value2 = c * (b - a) / (a * b)
    need(b == 4 and value1 == value2 == Fraction(3, 2), "q18 coefficient/intercept routes disagree")
    key = entry_checks(item, [value1])
    need(
        c / a == 6 and c / b == Fraction(9, 2) and c / a + c / b == Fraction(21, 2),
        "q18 wrong entries are not reproduced",
    )
    return record(
        "exact",
        "Use the point to infer the coefficient, then calculate the two intercepts.",
        ["solve_point_equation_then_subtract_intercepts", "use_intercept_formula_difference"],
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
