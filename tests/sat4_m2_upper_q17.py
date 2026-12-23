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
    shift, coef, const, boundary = checks.inputs(
        item, "left_shift", "right_coef", "right_const", "boundary",
        task=("For constants a and b, the solution set of "
              "\\((a-2)x+b < 3x+7\\) is exactly \\(x>4\\). "
              "Which of the following could be the ordered pair \\((a,b)\\)?"),
        bindings=[checks.bound(
            "stem",
            "For constants a and b, the solution set of "
            "\\((a-<<left_shift>>)x+b < <<right_coef>>x+<<right_const>>\\) "
            "is exactly \\(x><<boundary>>\\). Which of the following could be "
            "the ordered pair \\((a,b)\\)?",
        )],
    )
    checks.need((shift, coef, const, boundary) == (2, 3, 7, 4), "bound values changed")
    coeff = 3 - shift - coef
    pair_boundary = Fraction(const - 15, coeff)
    checks.need(coeff < 0 and pair_boundary == boundary, "solution direction or boundary changed")
    checks.need(15 == const - boundary * coeff, "correct pair condition failed")
    options = item["options"]
    checks.keyed(item, [k for k, v in options.items() if v == "(3,15)"])
    evaluated = {}
    for label, (candidate_a, candidate_b) in {
        "A": (3, 15), "B": (6, 3), "C": (5, 7), "D": (3, -1)
    }.items():
        candidate_coeff = candidate_a - shift - coef
        if candidate_coeff == 0:
            evaluated[label] = "all-real" if candidate_b < const else "empty"
        else:
            endpoint = Fraction(const - candidate_b, candidate_coeff)
            evaluated[label] = ("x>" if candidate_coeff < 0 else "x<") + str(endpoint)
    checks.need(
        evaluated == {"A": "x>4", "B": "x<4", "C": "empty", "D": "x>-4"},
        "choice inequality calculations changed",
    )
    wrong = {
        "coefficient-sign-reversed": "(6,3)",
        "zero-coefficient-identical-sides": "(5,7)",
        "offset-sign-error": "(3,−1)",
    }
    for dis in item["distractors"]:
        checks.need(options[dis["option"]] == wrong[dis["error"]], f"unreproduced {dis['error']}")
    return checks.record(
        "exact", "a−5=−2 and (7−15)/(−2)=4, hence x>4",
        ["match coefficient sign", "solve for the boundary"],
    )


def q18(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q18") if item is None else item
    lead, power, a, b, m, n = checks.inputs(
        item,
        "quad_lead",
        "quad_power",
        "quad_linear",
        "quad_const",
        "line_slope",
        "line_intercept",
        task="What is the vertical distance between the graphs at that x-coordinate?",
        bindings=[
            checks.bound(
                "stem",
                (
                    r"The graphs of \(y=<<quad_lead>>x^<<quad_power>>"
                    r"+<<quad_linear>>x<<quad_const>>\) and "
                    r"\(y=<<line_slope>>x+<<line_intercept>>\) intersect twice. "
                    "Find the midpoint of the intersection x-coordinates. "
                    "What is the vertical distance between the graphs at that x-coordinate?"
                ),
            )
        ],
    )
    checks.need(item["slot"]["calculator_use"] == "graph", "calculator policy changed")
    xmid = Fraction(-5, 2)
    q_expr = "4*x^2+17*x-51"
    l_expr = "-3*x+5"
    difference = "4*x^2+17*x-51-(-3*x+5)"
    distance = "abs((-3*(-2.5)+5)-(4*(-2.5)^2+17*(-2.5)-51))"
    checks.need(
        item["calculator_path"] == [
            {"op": "plot", "expr": q_expr, "reads": "The quadratic function."},
            {"op": "plot", "expr": l_expr, "reads": "The line."},
            {"op": "plot", "expr": difference, "reads": (
                "Difference: 4x^2+20x-56=0, with zeros −7 and 2; midpoint input −2.5. "
                "Set x from −9 to 4 and y from −80 to 30 to show both crossings "
                "and midpoint outputs."
            )},
            {"op": "evaluate", "expr": distance, "reads": (
                "At x=−2.5, enter the vertical distance as "
                "|(−3(−2.5)+5)−(4(−2.5)^2+17(−2.5)−51)|=|12.5−(−68.5)|=81."
            )},
        ],
        "graph evidence mismatch",
    )
    # Difference is lead*x² + (a−m)*x + b−n.
    linear, constant = a - m, b - n
    disc = linear * linear - 4 * lead * constant
    root_disc = isqrt(int(disc))
    roots = ((-linear - root_disc) // (2 * lead), (-linear + root_disc) // (2 * lead))
    checks.need(
        root_disc * root_disc == disc
        and (lead, power, a, b, m, n) == (4, 2, 17, -51, -3, 5)
        and roots == (-7, 2),
        "intersection inputs changed",
    )
    midpoint = Fraction(sum(roots), 2)
    y_line = m * midpoint + n
    y_quad = lead * midpoint**2 + a * midpoint + b
    gap = abs(y_line - y_quad)
    checks.need(
        (midpoint, y_line, y_quad, gap) == (xmid, Fraction(25, 2), Fraction(-137, 2), 81),
        "midpoint gap calculation changed",
    )
    checks.need(item["key"] == ["81"], "SPR key changed")
    wrong = {
        "reports-line-value": y_line,
        "absolute-quadratic-value": abs(y_quad),
        "adds-signed-outputs": y_line + y_quad,
    }
    checks.need(
        {d["error"]: checks.lib.parse(d["value"]) for d in item["distractors"]} == wrong,
        "distractor calculations changed",
    )
    return checks.record(
        "exact", "roots −7 and 2; midpoint −2.5; outputs 12.5 and −68.5; gap 81",
        ["solve crossings and evaluate both curves", "enter the absolute output difference"],
        [Fraction(81)],
    )

def q19(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q19") if item is None else item
    ac, an, bc, bn, cc, cn = checks.inputs(
        item, "ac", "an", "bc", "bn", "cc", "cn",
        task=(
            "what is the probability that the participant attended Workshop A "
            "to the nearest thousandth?"
        ),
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
    recorded_a = item["stem"][1]["rows"][0]
    printed_ac, printed_an = (int(value) for value in recorded_a[1:])
    checks.need(
        (printed_ac, printed_an) == (ac, an),
        "printed Workshop A row must match the original recorded params",
    )
    checks.need(
        an % 2 == 0,
        "half of Workshop A's recorded noncompletions must be a whole number",
    )
    moved = an // 2
    corrected_ac, corrected_an = ac + moved, an - moved
    checks.need(
        corrected_ac + corrected_an == printed_ac + printed_an,
        "Workshop A audit correction did not conserve its total",
    )
    answer = Fraction(corrected_ac, corrected_ac + bc)
    ratio_share = Fraction(1, 1 + Fraction(bc, corrected_ac))
    checks.need(answer == ratio_share, "conditional share methods disagree")
    options = checks.numeric_options(item)
    def rounded(value: Fraction) -> Fraction:
        return Fraction(round(1000 * float(value)), 1000)

    checks.keyed(item, [k for k, v in options.items() if v == rounded(answer)])
    wrong = {
        "ignores-audit": rounded(Fraction(printed_ac, printed_ac + bc)),
        "updates-numerator-only": rounded(Fraction(corrected_ac, printed_ac + bc)),
        "uses-a-row-rate": rounded(Fraction(corrected_ac, corrected_ac + corrected_an)),
    }
    for dis in item["distractors"]:
        checks.need(options[dis["option"]] == wrong[dis["error"]], f"unreproduced {dis['error']}")
    return checks.record(
        "exact",
        f"{corrected_ac}/({corrected_ac}+{bc})={answer}≈{float(answer):.3f}",
        ["correct A's completed count from the audit", "restrict completed counts to A/B"],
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
        "premature-cosine-rounding": Fraction(
            round(1000 * sqrt(1 - Fraction(7, 10) ** 2)), 1000
        ),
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
    coef, c1, d1, known_x, shift1, d2, rhs1, rhsd1, c2, d3, shift2, d4, rhs2, rhsd2 = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "e",
        "f",
        "g",
        "h",
        "i",
        "j",
        "k",
        "l",
        "m",
        "n",
        task="what positive value of",
        bindings=[
            checks.bound(
                "stem",
                (
                    "A number \\(a\\) makes \\(\\frac{<<a>>a-<<b>>}{<<c>>}-"
                    "\\frac{<<d>>+<<e>>}{<<f>>}=\\frac{<<g>>}{<<h>>}\\) true. "
                    "Using that value of \\(a\\), "
                    "what positive value of \\(x\\) satisfies \\(\\frac{ax-<<i>>}{<<j>>}-"
                    "\\frac{x+<<k>>}{<<l>>}=\\frac{<<m>>}{<<n>>}\\)?"
                ),
            )
        ],
    )
    first_sub = Fraction(rhs1, rhsd1) + Fraction(known_x + shift1, d2)
    recovered = (d1 * first_sub + c1) / known_x
    value = (Fraction(rhs2, rhsd2) + Fraction(c2, d3) + Fraction(shift2, d4)) / (
        Fraction(recovered, d3) - Fraction(1, d4)
    )
    checks.need(
        coef == 3 and recovered == 2 and value == Fraction(11, 4) and value > 0,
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
    checks.need(
        [k for k, v in options.items() if v == value] == [item["key"]], "equation key mismatch"
    )
    wrong = {
        "omits-right-side": Fraction(7, 4),
        "treats-fraction-as-one": Fraction(19, 4),
        "omits-coefficient": Fraction(11),
    }
    for dis in item["distractors"]:
        checks.need(options[dis["option"]] == wrong[dis["error"]], f"unreproduced {dis['error']}")
    return checks.record(
        "exact",
        "first equation gives a=2; then 4x=11",
        ["recover the coefficient", "substitute and solve"],
    )


def q22(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-upper-q22") if item is None else item
    a, b, p, d = checks.inputs(
        item,
        "a",
        "b",
        "p",
        "d",
        task="The coefficient of x in",
        bindings=[
            checks.bound(
                "stem",
                (
                    "The coefficient of x in "
                    r"\(P(x)=(<<a>>x-<<b>>)^<<p>>+cx+<<d>>\) is zero. "
                    "Which expression is equivalent to "
                    r"\(P(x)-(<<a>>x+c)(<<a>>x-<<b>>)\)?"
                ),
            )
        ],
    )
    checks.need(p == 2, "polynomial exponent changed")
    c = p * a * b
    checks.need(-p * a * b + c == 0 and c == 12, "zero-coefficient condition changed")
    p_const = b * b + d
    product_linear = a * c - b * a
    product_const = -b * c
    coeff = -product_linear
    const = p_const - product_const
    checks.need(
        (p_const, product_linear, product_const, coeff, const) == (14, 18, -36, -18, 50),
        "polynomial subtraction calculation changed",
    )
    options = item["options"]
    checks.keyed(item, [k for k, v in options.items() if v == r"\(-18x+50\)"])
    wrong = {
        "reverses-subtraction-order": r"\(18x-50\)",
        "fails-to-negate-subtrahend-constant": r"\(-18x-22\)",
        "multiplication-error-linear-term": r"\(-6x+50\)",
    }
    for dis in item["distractors"]:
        checks.need(options[dis["option"]] == wrong[dis["error"]], f"unreproduced {dis['error']}")
    return checks.record(
        "exact",
        "−12+c=0 gives c=12; P=4x²+14 and (2x+12)(2x−3)=4x²+18x−36, so the difference is −18x+50",
        ["use the zero-coefficient condition", "expand both expressions and subtract"],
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
        (q17, "left_shift"),
        (q18, "quad_linear"),
        (q19, "ac"),
        (q20, "leg"),
        (q21, "a"),
        (q22, "a"),
    ],
)
def test_changed_param_fails(fn: Any, param: str) -> None:
    item = checks.load(f"sat-4-m2-upper-q{fn.__name__[1:]}")
    item["params"][param] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
