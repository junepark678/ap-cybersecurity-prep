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
    lm, lc, ls, la, calibration, gap, rm, rc, rk, ra = inputs(
        item,
        "leftmult",
        "leftcoef",
        "leftsub",
        "leftadd",
        "calibration_order",
        "requested_gap",
        "rightmult",
        "rightcoef",
        "rightconst",
        "rightadd",
        task="Find \\(x\\) when A exceeds B by 24 dollars.",
        bindings=[
            bound(
                "stem",
                "A charges \\(<<leftmult>>(<<leftcoef>>x-<<leftsub>>)+<<leftadd>>+Fx\\), "
                "with per-unit surcharge \\(F\\); "
                "B charges \\(<<rightmult>>(<<rightcoef>>x+<<rightconst>>)+<<rightadd>>\\). "
                "Prices match at <<calibration_order>> units. "
                "Find \\(x\\) when A exceeds B by <<requested_gap>> dollars.",
            )
        ],
    )
    slope_l, const_l = lm * lc, -lm * ls + la
    slope_r, const_r = rm * rc, rm * rk + ra
    surcharge = (slope_r * calibration + const_r - slope_l * calibration - const_l) / calibration
    calibrated_slope_l = slope_l + surcharge
    x = calibration + gap / (calibrated_slope_l - slope_r)
    need(
        (surcharge, calibrated_slope_l, x) == (3, 9, 16),
        "q15 surcharge inference or price-gap solution is wrong",
    )
    left = lm * (lc * x - ls) + la + surcharge * x
    right = rm * (rc * x + rk) + ra
    need(
        (left, right, left - right) == (Fraction(271, 2), Fraction(223, 2), gap),
        "q15 individual quotes or their requested difference are wrong",
    )
    need(
        ((slope_l + surcharge) * calibration + const_l) == (slope_r * calibration + const_r),
        "q15 inferred surcharge does not satisfy the calibration condition",
    )
    need(
        calibration == 10 and gap == 24 and surcharge == 3,
        "q15 calibration inputs or inferred surcharge changed",
    )
    need(
        (calibration, calibration - gap / (calibrated_slope_l - slope_r), gap) == (10, 4, 24),
        "q15 reversed-gap distractor is wrong",
    )
    distractor = next(d for d in item["distractors"] if d["value"] == "6")
    omitted_fixed_difference = slope_l + surcharge - slope_r
    need(
        omitted_fixed_difference == 4
        and const_l - const_r == -40
        and (gap / omitted_fixed_difference) == 6
        and "omits the $40 fixed-price difference" in distractor["note"]
        and "4x=24" in distractor["note"],
        "q15 value-6 distractor does not recompute its omitted-constant error",
    )
    key = entry_checks(item, [x])
    return record(
        "exact",
        "Infer the per-unit surcharge from calibration, then solve and check the price gap.",
        ["linear-model equality", "substitution into both models"],
        key,
    )


def check_q16(item=None):
    item = load("sat-2-m2-upper-q16") if item is None else item
    a, b, c, d, f, g, power, known_input, known_value = inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "f",
        "g",
        "power",
        "known_input",
        "known_value",
        task=r"For every value of \(x\), it is equivalent to which expression?",
        bindings=[
            bound(
                "stem",
                "In \\((<<a>>x-<<b>>)(x^{<<power>>}+<<c>>x+<<d>>)"
                "-kx(x^{<<power>>}+<<f>>x-<<g>>)\\), \\(k\\) is constant. "
                "The expression equals \\(<<known_value>>\\) when \\(x=<<known_input>>\\). "
                "For every value of \\(x\\), it is equivalent to which expression?",
            )
        ],
    )
    # Coefficients are stored in descending powers: x^3, x^2, x, constant.
    first = (a, a * c - b, a * d - b * c, -b * d)
    need((power, known_input, known_value) == (2, 1, -14), "q16 condition changed")
    at_input = (a * known_input - b) * (known_input**power + c * known_input + d)
    second_value = known_input * (known_input**power + f * known_input - g)
    multiplier = (at_input - known_value) / second_value
    second = (multiplier, multiplier * f, -multiplier * g, 0)
    difference = tuple(left - right for left, right in zip(first, second))
    need(first == (2, 5, -2, -15), "q16 first product expansion is wrong")
    need(multiplier == 2, "q16 constrained multiplier is wrong")
    need(second == (2, 4, -2, 0), "q16 second product expansion is wrong")
    need(difference == (0, 1, 0, -15), "q16 coefficient subtraction is wrong")

    def expr(x):
        return (a * x - b) * (x**power + c * x + d) - multiplier * x * (x**power + f * x - g)

    need(expr(0) == -15 and expr(1) == -14, "q16 direct substitution disagrees with expansion")
    opts = {k: v.replace(" ", "") for k, v in item["options"].items()}
    expected = {"A": "3x²−2x−15", "B": "x²−15", "C": "−4x³+5x²−15", "D": "2x³−x²−15"}
    need(opts == expected, "q16 options changed")
    keyed(item, [k for k, v in expected.items() if v == "x²−15"])
    wrong_expansions = {
        "A": (0, 3, -2, -15),
        "C": (-4, 5, 0, -15),
        "D": (2, -1, 0, -15),
    }
    need(
        all(
            sum(
                coefficient * known_input**power
                for power, coefficient in enumerate(reversed(coeffs))
            )
            == known_value
            for coeffs in wrong_expansions.values()
        )
        and wrong_expansions["A"] == (0, 3, -2, -15)
        and wrong_expansions["C"] == (-4, 5, 0, -15)
        and wrong_expansions["D"] == (2, -1, 0, -15),
        "q16 distractors do not match the constrained value or their shifted-exponent errors",
    )
    return record(
        "exact",
        "Infer k from the constrained value, then expand and verify by substitution.",
        ["polynomial coefficient collection", "direct substitution at two inputs"],
    )


def check_q17(item=None):
    item = load("sat-2-m2-upper-q17") if item is None else item
    x1, weight, weighted_sum, x2, difference, xq = inputs(
        item,
        "xone",
        "weight",
        "weighted_sum",
        "xtwo",
        "ytwo",
        "xquery",
        task=r"What is the value of \(f(4)\)?",
        bindings=[
            bound(
                "stem",
                r"A linear function \(f\) has "
                r"\(f(<<xone>>)+<<weight>>f(<<xtwo>>)=<<weighted_sum>>\) and "
                r"\(f(<<xtwo>>)-f(<<xone>>)=<<ytwo>>\). What is the value of \(f(<<xquery>>)\)?",
            )
        ],
    )
    need(
        (x1, weight, weighted_sum, x2, difference, xq) == (-1, 2, 54, 2, 15, 4),
        "q17 data changed",
    )
    # First infer both anchor outputs from the two output relations.
    y1 = (weighted_sum - weight * difference) / (1 + weight)
    y2 = y1 + difference
    slope = difference / (x2 - x1)
    answer_from_anchor = y1 + slope * (xq - x1)
    intercept = y1 - slope * x1
    answer_from_line = slope * xq + intercept
    need(
        (y1, y2, slope, answer_from_anchor, answer_from_line) == (8, 23, 5, 33, 33),
        "q17 anchor inference or evaluation is wrong",
    )
    need(
        y1 + weight * y2 == weighted_sum,
        "q17 inferred anchors do not satisfy the weighted relation",
    )
    need(y2 - y1 == difference, "q17 inferred anchors do not satisfy the output difference")
    opts = numeric_options(item)
    keyed(item, [k for k, value in opts.items() if value == answer_from_anchor])
    need(
        opts == {"A": Fraction(33), "B": Fraction(38), "C": Fraction(48), "D": Fraction(83)},
        "q17 options changed",
    )
    need(
        y1 + slope * (xq - x1 + 1) == opts["B"]
        and y1 + slope * (xq - x1 + (x2 - x1)) == opts["C"]
        and y1 + difference * (xq - x1) == opts["D"],
        "q17 distractors do not reproduce their stated endpoint, double-interval, and slope errors",
    )
    return record(
        "exact",
        f"inferred f({x1})={y1} and f({x2})={y2}; slope={slope}; f({xq})={answer_from_anchor}",
        [
            "solve the output system and extend the inferred rate",
            "recover the line's slope and intercept, then evaluate",
        ],
    )


def check_q18(item=None):
    item = load("sat-2-m2-upper-q18") if item is None else item
    shift, power, known_input, difference, other_input, x = inputs(
        item,
        "shift",
        "power",
        "knowninput",
        "knownoutput",
        "otherinput",
        "input",
        task=r"what is the value of \(g(3)\)?",
        bindings=[
            bound(
                "stem",
                r"A function is defined by \(g(x)=(x+<<shift>>)^{<<power>>}-k(x+<<shift>>)\). "
                r"If \(g(<<knowninput>>)-g(<<otherinput>>)=<<knownoutput>>\), "
                r"what is the value of \(g(<<input>>)\)?",
            )
        ],
    )
    uk, uo, ut = known_input + shift, other_input + shift, x + shift
    coefficient = (uk**power - uo**power - difference) / (uk - uo)
    direct = ut**power - coefficient * ut
    expanded = x**power + (2 * shift - coefficient) * x + shift**2 - coefficient * shift
    need(
        (coefficient, direct, expanded) == (1, 20, 20),
        "q18 inferred coefficient or target evaluation is wrong",
    )
    need(
        (uk**power - coefficient * uk) - (uo**power - coefficient * uo) == difference,
        "q18 output relation is not satisfied",
    )
    key = entry_checks(item, [direct])
    need(
        [Fraction(d["value"]) for d in item["distractors"]] == [25, 22, 18],
        "q18 wrong entries changed",
    )
    need(
        ut**power == 25
        and ut**power - coefficient * x == 22
        and ut**power - coefficient * ut - shift == 18,
        "q18 distractors do not follow their stated errors",
    )
    return record(
        "exact",
        "Infer k from the two shifted outputs, then evaluate directly and after expansion.",
        ["difference of function outputs", "expanded polynomial evaluation"],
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
