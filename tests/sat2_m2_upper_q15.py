"""Independent mathematical checks for SAT-2 module 2 upper questions 15–18."""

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


def check_q15(item=None):
    item = load("sat-2-m2-upper-q15") if item is None else item
    lm, lc, ls, la, rm, rc, rk, ra = inputs(
        item,
        "leftmult",
        "leftcoef",
        "leftsub",
        "leftadd",
        "rightmult",
        "rightcoef",
        "rightconst",
        "rightadd",
        task="For what value of \\(x\\) are the charges equal?",
        bindings=[
            bound(
                "stem",
                "Two pricing models charge "
                "\\(<<leftmult>>(<<leftcoef>>x-<<leftsub>>)+<<leftadd>>\\) dollars and "
                "\\(<<rightmult>>(<<rightcoef>>x+<<rightconst>>)+<<rightadd>>\\) dollars "
                "for an order of \\(x\\) units. For what value of \\(x\\) are the charges equal?",
            )
        ],
    )
    slope_l, const_l = lm * lc, -lm * ls + la
    slope_r, const_r = rm * rc, rm * rk + ra
    x = (const_r - const_l) / (slope_l - slope_r)
    need(x == 40, "q15 equality solution is wrong")
    left, right = lm * (lc * x - ls) + la, rm * (rc * x + rk) + ra
    need(left == right == Fraction(463, 2), "q15 models do not agree at solution")
    need(
        (rm * rk - const_l) / (slope_l - slope_r) == Fraction(37, 2),
        "q15 omitted-addend distractor is wrong",
    )
    need(
        (const_r - 1 - const_l) / (slope_l - slope_r) == 39, "q15 constant-slip distractor is wrong"
    )
    key = entry_checks(item, [x])
    return record(
        "exact",
        "Distribute both fractional rates, equate slopes and constants, "
        "then substitute x=40 into both models.",
        ["linear-model equality", "substitution into both models"],
        key,
    )


def check_q16(item=None):
    item = load("sat-2-m2-upper-q16") if item is None else item
    a, b, c, d, e, f, g = inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "e",
        "f",
        "g",
        task="is equivalent to which expression?",
        bindings=[
            bound(
                "stem",
                "For every value of \\(x\\), the expression "
                "\\((<<a>>x-<<b>>)(x^2+<<c>>x+<<d>>)"
                "-<<e>>x(x^2+<<f>>x-<<g>>)\\) is equivalent to which expression?",
            )
        ],
    )
    # Expand each product and collect the coefficients independently.
    cubic = a - e
    quadratic = a * c - b - e * f
    linear = a * d - b * c + e * g
    constant = -b * d
    need((cubic, quadratic, linear, constant) == (0, 1, 0, -15), "q16 expansion result is wrong")

    def expr(x):
        return (a * x - b) * (x * x + c * x + d) - e * x * (x * x + f * x - g)

    need(
        expr(0) == -15 and expr(1) == -14 and 0**2 - 15 == -15 and 1**2 - 15 == -14,
        "q16 independent substitutions disagree",
    )
    opts = {k: v.replace(" ", "") for k, v in item["options"].items()}
    expected = {"A": "3x²−2x−15", "B": "x²−15", "C": "5x²−2x−15", "D": "4x³+9x²−4x−15"}
    need(opts == expected, "q16 options changed")
    keyed(item, [k for k, v in expected.items() if v == "x²−15"])
    need(
        (a * c - b - e * f, a * d - b * c, -b * d) == (1, -2, -15)
        and (a * c - b, a * d - b * c, -b * d) == (5, -2, -15),
        "q16 distractors do not reproduce stated errors",
    )
    return record(
        "exact",
        "Expand both products, track the subtraction, and check the result at x=0 and x=1.",
        ["polynomial coefficient collection", "direct substitution at two inputs"],
    )


def check_q17(item=None):
    item = load("sat-2-m2-upper-q17") if item is None else item
    x1, y1, x2, y2, xq = inputs(
        item,
        "xone",
        "yone",
        "xtwo",
        "ytwo",
        "xquery",
        task="What is the value of \\(f(1)\\)?",
        bindings=[
            bound(
                "stem",
                "A linear function \\(f\\) has the values \\(f(<<xone>>)=<<yone>>\\) and "
                "\\(f(<<xtwo>>)=<<ytwo>>\\). What is the value of \\(f(<<xquery>>)\\)?",
            )
        ],
    )
    slope = (y2 - y1) / (x2 - x1)
    intercept = y1 - slope * x1
    answer = slope * xq + intercept
    need((slope, intercept, answer) == (2, -7, -5), "q17 interpolation is wrong")
    need(
        y1 + slope * (xq - x1) == answer and y2 - slope * (x2 - xq) == answer,
        "q17 point-slope routes disagree",
    )
    opts = numeric_options(item)
    keyed(item, [k for k, value in opts.items() if value == answer])
    need(
        opts == {"A": Fraction(-5), "B": Fraction(-3), "C": Fraction(1), "D": Fraction(8)},
        "q17 options changed",
    )
    need(
        y1 + slope * 4 == -3 and y2 == 1 and slope * x2 == 8,
        "q17 distractors do not reproduce stated errors",
    )
    return record(
        "exact",
        "Find slope and intercept from both points, then evaluate at x=1 using either point.",
        ["slope-intercept", "point-slope from both endpoints"],
    )


def check_q18(item=None):
    item = load("sat-2-m2-upper-q18") if item is None else item
    shift, factor, x = inputs(
        item,
        "shift",
        "factor",
        "input",
        task="What is the value of \\(g(4)\\)?",
        bindings=[
            bound(
                "stem",
                "A function is defined by \\(g(x)=(x+<<shift>>)^{2}-"
                "<<factor>>(x+<<shift>>)\\). What is the value of \\(g(<<input>>)\\)?",
            )
        ],
    )
    shifted = x + shift
    direct = shifted * shifted - factor * shifted
    expanded = x * x + (2 * shift - factor) * x + shift * shift - factor * shift
    need(direct == expanded == 18, "q18 evaluation methods disagree")
    key = entry_checks(item, [direct])
    wrong = {
        "omits-linear-term": shifted * shifted,
        "subtracts-unshifted-input": shifted * shifted - factor * x,
        "squares-input-before-shifting": x * x + shift - factor * shifted,
    }
    need(
        all(Fraction(d["value"]) == wrong[d["error"]] for d in item["distractors"]),
        "q18 distractors do not reproduce named errors",
    )
    return record(
        "exact",
        "Substitute the shifted input directly and independently expand the quadratic.",
        ["direct substitution", "polynomial expansion"],
        key,
    )


def records():
    return {
        f"sat-2-m2-upper-q{i:02}": checker()
        for i, checker in ((15, check_q15), (16, check_q16), (17, check_q17), (18, check_q18))
    }


@pytest.mark.parametrize("checker", [check_q15, check_q16, check_q17, check_q18])
def test_changed_key_is_rejected(checker):
    item_id = f"sat-2-m2-upper-q{checker.__name__[-2:]}"
    item = deepcopy(load(item_id))
    item["key"] = ["999"] if isinstance(item["key"], list) else ("B" if item["key"] == "A" else "A")
    with pytest.raises(CheckFailure):
        checker(item)


@pytest.mark.parametrize("checker", [check_q15, check_q16, check_q17, check_q18])
def test_changed_parameter_is_rejected(checker):
    item_id = f"sat-2-m2-upper-q{checker.__name__[-2:]}"
    item = deepcopy(load(item_id))
    first = next(iter(item["params"]))
    value = item["params"][first]
    item["params"][first] = value + 1 if isinstance(value, (int, float)) else f"{value}1"
    with pytest.raises(CheckFailure):
        checker(item)


def test_real_items_pass():
    assert set(records()) == {f"sat-2-m2-upper-q{i:02}" for i in range(15, 19)}
