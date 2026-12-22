"""Independent mathematical checks for SAT-4 module 2 upper questions 17–22."""

from __future__ import annotations

from fractions import Fraction
from math import isqrt, sqrt
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks

ROOT = Path(__file__).resolve().parents[1]


def q17(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q17") if item is None else item
    a, b, c, d, e, f, g = checks.inputs(
        item,
        "coef_left",
        "mult_left",
        "shift_left",
        "subtract_left",
        "coef_right",
        "shift_right",
        "subtract_right",
        task="For what values of x is the following inequality true?",
        bindings=[
            checks.bound(
                "stem",
                (
                    "For what values of x is the following inequality true? "
                    r"\(<<coef_left>>(<<mult_left>>x−<<shift_left>>)−<<subtract_left>>"
                    r"\leq <<coef_right>>(x+<<shift_right>>)−<<subtract_right>>\)?"
                ),
            )
        ],
    )
    lhs_x, lhs_const = a * b, -a * c - d
    rhs_x, rhs_const = e, e * f - g
    boundary = (rhs_const - lhs_const) / (lhs_x - rhs_x)
    checks.need(boundary == 8 and lhs_x - rhs_x > 0, "inequality boundary or direction changed")
    checks.need(
        3 * (2 * 8 - 5) - 4 <= 2 * (8 + 7) - 1 and not (3 * (2 * 9 - 5) - 4 <= 2 * (9 + 7) - 1),
        "boundary substitution failed",
    )
    options = item["options"]
    checks.keyed(item, [k for k, v in options.items() if v == "x ≤ 8"])
    wrong = {
        "reverses-direction-without-negative-division": "x ≥ 8",
        "constant-arithmetic-error": "x ≤ 7",
        "fails-to-divide-coefficient": "x ≤ 16",
    }
    for dis in item["distractors"]:
        checks.need(options[dis["option"]] == wrong[dis["error"]], f"unreproduced {dis['error']}")
    return checks.record(
        "exact", "4x≤32, hence x≤8", ["expand and isolate", "test boundary and adjacent values"]
    )


def q18(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q18") if item is None else item
    a, b, m, n = checks.inputs(
        item,
        "quad_linear",
        "quad_const",
        "line_slope",
        "line_intercept",
        task="First form an equation whose solutions are the x-coordinates of the intersections.",
        bindings=[
            checks.bound(
                "stem",
                (
                    r"The graphs of \(y=x^2-<<quad_linear>>x+<<quad_const>>\) and "
                    r"\(y=<<line_slope>>x-<<line_intercept>>\) intersect. First form "
                    "an equation whose solutions are the x-coordinates of the intersections. "
                    "Then use a graphing calculator to identify the greater x-coordinate "
                    "and find its y-coordinate."
                ),
            )
        ],
    )
    checks.need(item["slot"]["calculator_use"] == "graph", "calculator policy changed")
    checks.need(
        item["calculator_path"]
        == [
            {"op": "plot", "expr": "x^2-8*x+10", "reads": "The quadratic function."},
            {"op": "plot", "expr": "2*x-6", "reads": "The line."},
            {
                "op": "plot",
                "expr": "x^2-8*x+10-(2*x-6)",
                "reads": (
                    "Set the functions equal: x^2-10*x+16=0. The zeros are x=2 and x=8; "
                    "at x=8, y=2(8)-6=10."
                ),
            },
        ],
        "graph evidence mismatch",
    )
    disc = (a + m) ** 2 - 4 * (b + n)
    root_disc = isqrt(int(disc))
    roots = ((a + m - root_disc) // 2, (a + m + root_disc) // 2)
    checks.need(
        root_disc * root_disc == disc
        and a == 8
        and b == 10
        and m == 2
        and n == 6
        and roots == (2, 8),
        "intersection inputs changed",
    )
    y_line = m * roots[1] - n
    y_quad = roots[1] ** 2 - a * roots[1] + b
    checks.need(y_line == y_quad == 10, "intersection y calculations disagree")
    checks.need(item["key"] == ["10"], "SPR key changed")
    checks.need(
        all(checks.lib.parse(d["value"]) != 10 for d in item["distractors"]),
        "distractor collides with key",
    )
    wrong = {
        "reports-x-coordinate": Fraction(8),
        "uses-smaller-intersection": Fraction(-2),
        "misreads-line-intercept": Fraction(14),
    }
    for dis in item["distractors"]:
        checks.need(Fraction(dis["value"]) == wrong[dis["error"]], f"unreproduced {dis['error']}")
    return checks.record(
        "exact",
        "equating functions gives x²−10x+16=0 with roots 2,8; both give y=10 at x=8",
        ["factor intersection equation", "evaluate both plotted functions"],
        [Fraction(10)],
    )


def q19(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q19") if item is None else item
    ac, an, bc, bn, cc, cn = checks.inputs(
        item,
        "ac",
        "an",
        "bc",
        "bn",
        "cc",
        "cn",
        task="what is the probability that the participant attended Workshop A?",
        bindings=[
            checks.bound("stem", "Workshop", "1.columns.0"),
            checks.bound("stem", "Completed", "1.columns.1"),
            checks.bound("stem", "Did not complete", "1.columns.2"),
            checks.bound("stem", "A", "1.rows.0.0"),
            checks.bound("stem", "<<ac>>", "1.rows.0.1"),
            checks.bound("stem", "<<an>>", "1.rows.0.2"),
            checks.bound("stem", "B", "1.rows.1.0"),
            checks.bound("stem", "<<bc>>", "1.rows.1.1"),
            checks.bound("stem", "<<bn>>", "1.rows.1.2"),
            checks.bound("stem", "C", "1.rows.2.0"),
            checks.bound("stem", "<<cc>>", "1.rows.2.1"),
            checks.bound("stem", "<<cn>>", "1.rows.2.2"),
        ],
    )
    answer = Fraction(ac, ac + bc)
    ratio_share = Fraction(1, 1 + Fraction(bc, ac))
    checks.need(answer == ratio_share == Fraction(7, 20), "conditional share methods disagree")
    options = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in options.items() if v == answer])
    wrong = {
        "includes-workshop-c": Fraction(ac, ac + bc + cc),
        "uses-a-row-rate": Fraction(round(1000 * ac / (ac + an)), 1000),
        "reverses-conditional-counts": Fraction(round(1000 * an / (an + bn)), 1000),
    }
    for dis in item["distractors"]:
        checks.need(options[dis["option"]] == wrong[dis["error"]], f"unreproduced {dis['error']}")
    return checks.record(
        "exact",
        "14/(14+26)=7/20",
        ["restrict completed counts to A/B", "convert the A:B ratio to a share"],
        [answer],
    )


def q20(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q20") if item is None else item
    leg, projection = checks.inputs(
        item,
        "leg",
        "projection",
        task="what is the sine of angle A to the nearest thousandth?",
        bindings=[
            checks.bound(
                "stem",
                "In right triangle ABC, angle B is a right angle. Point D lies on hypotenuse AC, "
                "and BD is perpendicular to AC. If AB is <<leg>> units and AD is <<projection>> "
                "units, what is the sine of angle A to the nearest thousandth?",
            )
        ],
    )
    other_squared = leg * leg - projection * projection
    other = isqrt(int(other_squared))
    value = Fraction(other, leg)
    checks.need(
        other * other == other_squared and (other, leg, projection) == (21, 29, 20),
        "small right-triangle lengths changed",
    )
    hyp = Fraction(leg * leg, projection)
    large_other = Fraction(leg * other, projection)
    checks.need(
        hyp == Fraction(841, 20)
        and large_other == Fraction(609, 20)
        and Fraction(large_other, hyp) == value,
        "similar-triangle method disagrees",
    )
    options = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in options.items() if v == Fraction(724, 1000)])
    wrong = {
        "uses-adjacent-over-hypotenuse": Fraction(round(1000 * float(leg / hyp)), 1000),
        "assumes-isosceles-triangle": Fraction(707, 1000),
        "premature-cosine-rounding": Fraction(round(1000 * sqrt(1 - Fraction(7, 10) ** 2)), 1000),
    }
    for dis in item["distractors"]:
        checks.need(options[dis["option"]] == wrong[dis["error"]], f"unreproduced {dis['error']}")
    return checks.record(
        "exact",
        "29²−20²=21², so BD=21 and sin A=BD/AB=21/29≈0.724",
        [
            "Pythagorean theorem in triangle ADB then sine ratio",
            "similar right triangles then corresponding side ratios",
        ],
        [value],
    )


def q21(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q21") if item is None else item
    names = (
        "coefficient_numerator",
        "first_constant",
        "first_denominator",
        "known_x",
        "first_shift",
        "first_denominator_two",
        "first_rhs_numerator",
        "first_rhs_denominator",
        "second_constant",
        "second_denominator",
        "second_shift",
        "second_denominator_two",
        "second_rhs_numerator",
        "second_rhs_denominator",
    )
    values = checks.inputs(
        item,
        *names,
        task="what positive value of",
        bindings=[
            checks.bound(
                "stem",
                (
                    "A number \\(a\\) makes \\(\\frac{<<coefficient_numerator>>a-"
                    "<<first_constant>>}{<<first_denominator>>}-\\frac{<<known_x>>+"
                    "<<first_shift>>}{<<first_denominator_two>>}=\\frac{<<first_rhs_numerator>>}"
                    "{<<first_rhs_denominator>>}\\) true. Using that value of \\(a\\), "
                    "what positive value of \\(x\\) satisfies \\(\\frac{ax-<<second_constant>>}"
                    "{<<second_denominator>>}-\\frac{x+<<second_shift>>}"
                    "{<<second_denominator_two>>}=\\frac{<<second_rhs_numerator>>}"
                    "{<<second_rhs_denominator>>}\\)?"
                ),
            )
        ],
    )
    (coef, c1, d1, known_x, shift1, d2, rhs1, rhsd1, c2, d3, shift2, d4, rhs2, rhsd2) = values
    # Recompute from the first fractional equation without relying on the keyed value.
    first_sub = Fraction(rhs1, rhsd1) + Fraction(known_x + shift1, d2)
    recovered = (d1 * first_sub + c1) / known_x
    value = (Fraction(rhs2, rhsd2) + Fraction(c2, d3) + Fraction(shift2, d4)) / (
        Fraction(recovered, d3) - Fraction(1, d4)
    )
    checks.need(
        recovered == 2 and value == Fraction(11, 4) and value > 0,
        "coefficient recovery or constrained solution failed",
    )
    checks.need(
        Fraction(coef * recovered - c1, d1) - Fraction(known_x + shift1, d2)
        == Fraction(rhs1, rhsd1),
        "first equation substitution failed",
    )
    checks.need(
        Fraction(recovered * value - c2, d3) - Fraction(value + shift2, d4)
        == Fraction(rhs2, rhsd2),
        "second equation substitution failed",
    )
    options = {k: Fraction(v) for k, v in item["options"].items()}
    checks.keyed(item, [k for k, v in options.items() if v == value])
    wrong = {
        "fails-to-determine-coefficient": Fraction(11),
        "constant-combination": Fraction(9, 4),
        "incomplete-distribution": Fraction(5, 4),
    }
    for dis in item["distractors"]:
        checks.need(options[dis["option"]] == wrong[dis["error"]], f"unreproduced {dis['error']}")
    return checks.record(
        "exact",
        "first equation gives a=2; second gives 4x=11",
        ["recover the coefficient", "substitute and solve the positive-value equation"],
    )


def q22(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q22") if item is None else item
    a, b, added, zero = checks.inputs(
        item,
        "binomial_coefficient",
        "constant",
        "added_constant",
        "zero_linear_coefficient",
        task="Which expression is equivalent to",
        bindings=[
            checks.bound(
                "stem",
                (
                    "In the polynomial \\(P(x)=(<<binomial_coefficient>>x-<<constant>>)^2+"
                    "cx+<<added_constant>>\\), the coefficient of \\(x\\) is "
                    "<<zero_linear_coefficient>>. Which expression is equivalent to "
                    "\\(P(x)-(<<binomial_coefficient>>x+<<constant>>)"
                    "(<<binomial_coefficient>>x-<<constant>>)\\)?"
                ),
            )
        ],
    )
    c = 2 * a * b
    p_const = b * b + added
    result = p_const + b * b
    checks.need(
        c == 12 and p_const == 14 and zero == 0 and result == 23,
        "cancellation or simplification failed",
    )
    checks.need(
        b * b + c * 0 + added == p_const and (2 * a + b) * (2 * a - b) == 4 * a * a - b * b,
        "polynomial evaluations disagree",
    )
    options = {k: Fraction(v) for k, v in item["options"].items()}
    checks.keyed(item, [k for k, v in options.items() if v == result])
    wrong = {
        "product-sign-error": Fraction(5),
        "reverses-subtraction-order": Fraction(-23),
        "omits-added-constant": Fraction(18),
    }
    for dis in item["distractors"]:
        checks.need(options[dis["option"]] == wrong[dis["error"]], f"unreproduced {dis['error']}")
    return checks.record(
        "exact",
        "c=12; (4x²+14)−(4x²−9)=23",
        ["cancel the linear coefficient", "subtract and simplify the related product"],
    )


def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-4-m2-upper-q{n}": fn()
        for n, fn in ((17, q17), (18, q18), (19, q19), (20, q20), (21, q21), (22, q22))
    }


def test_real_items_pass() -> None:
    assert len(records()) == 6


@pytest.mark.parametrize("fn", [q17, q18, q19, q20, q21, q22])
def test_changed_key_fails(fn: Any) -> None:
    item = checks.load(f"sat-4-m2-upper-q{fn.__name__[1:]}")
    item["key"] = "Z" if isinstance(item["key"], str) else ["999"]
    with pytest.raises(checks.CheckFailure):
        fn(item)


@pytest.mark.parametrize(
    ("fn", "param"),
    [
        (q17, "coef_left"),
        (q18, "quad_linear"),
        (q19, "ac"),
        (q20, "leg"),
        (q21, "coefficient_numerator"),
        (q22, "binomial_coefficient"),
    ],
)
def test_changed_param_fails(fn: Any, param: str) -> None:
    item = checks.load(f"sat-4-m2-upper-q{fn.__name__[1:]}")
    item["params"][param] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
