"""Independent arithmetic checks for BC-5 FRQ B03, a parametric curve."""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any

import pytest
import yaml
from bc_machine_bc1 import record
from bc_machine_forms import CheckFailure, _form_items, bound, load, need
from bc_machine_frq import PartConstants, part_of, values_of
from bc_machine_lib import agreement_text, gauss_kronrod, relative_gap

ID = "bc-5-frq-b-q03"
SHARED = [
    bound(
        "stem",
        r"A curve is given parametrically by \(x=t^<<x_power>>+<<x_offset>>\) and "
        r"\(y=t^<<y_power>>-<<y_linear>>t\), where "
        r"\(<<t_lower>>\leq t\leq <<t_upper>>\). Give exact answers and show your work.",
    ),
    bound("stem", "Give exact answers and show your work."),
]
PARTS: PartConstants = {
    "a": (
        r"Find \(dy/dx\) at the point corresponding to \(t=1\).",
        [bound("stem", r"At what parameter value does the curve have slope \(dy/dx=<<a_slope_num>>/<<a_slope_den>>\)? Prove that this is the only valid parameter value on the given interval.")],
    ),
    "b": (
        r"Find \(d^2y/dx^2\) at the point corresponding to \(t=1\).",
        [bound("stem", r"Find \(d^2y/dx^2\) at the point where \(x=<<b_x_num>>/<<b_x_den>>\).")],
    ),
    "c": (
        "Use integration by parts to evaluate the signed integral "
        r"\(\int y\,dx\) along the curve as t runs from 0 to 1. "
        "Show the integral in terms of t and give its exact value.",
        [
            bound(
                "stem",
                "Use integration by parts to evaluate the signed integral "
                r"\(\int y\,dx\) along the curve as t runs from <<c_lower>> to <<c_upper>>. "
                "Show the integral in terms of t and give its exact value.",
            )
        ],
    ),
    "d": (
        "Write, but do not evaluate, an integral with respect to x for the length of the curve over \(3/2\le x\le2\). Use \(t=\sqrt{x-1}\) to justify the new limits and the integrand, and explain why the integrand gives length.",
        [
            bound(
                "stem",
                "Write, but do not evaluate, an integral with respect to x for the length of the curve over \((<<d_x_lower_num>>/<<d_x_lower_den>>)\le x\le(<<d_x_upper>>)\). Use \(t=\sqrt{x-<<d_offset>>}\) to justify the new limits and the integrand, and explain why the integrand gives length.",
            )
        ],
    ),
}


def _prompt(item: dict[str, Any], values: dict[str, Fraction]) -> None:
    need(
        values
        == {
            "x_power": Fraction(2),
            "x_offset": Fraction(1),
            "y_power": Fraction(3),
            "y_linear": Fraction(2),
            "t_lower": Fraction(0),
            "t_upper": Fraction(1),
            "a_slope_num": Fraction(-5),
            "a_slope_den": Fraction(4),
            "b_x_num": Fraction(13),
            "b_x_den": Fraction(9),
            "c_lower": Fraction(0),
            "c_upper": Fraction(1),
            "d_x_lower_num": Fraction(3),
            "d_x_lower_den": Fraction(2),
            "d_x_upper": Fraction(2),
            "d_offset": Fraction(1),
        },
        "the visible parametrization and requested parameter bounds changed",
    )
    need(
        item["stem"][0]["text"]
        == r"A curve is given parametrically by \(x=t^2+1\) and \(y=t^3-2t\), "
        r"where \(0\leq t\leq 1\). Give exact answers and show your work.",
        "the rendered curve must match its bound parametrization",
    )


def _check_a(part: dict[str, Any], v: dict[str, Fraction]) -> dict[str, Any]:
    # Solve the target-slope equation exactly, then independently check both roots.
    target = v["a_slope_num"] / v["a_slope_den"]
    roots = (Fraction(1, 2), Fraction(-4, 3))
    slope = lambda t: (3 * t**2 - 2) / (2 * t)
    need(target == Fraction(-5, 4) and all(slope(t) == target for t in roots), "a: quadratic roots must satisfy the target slope")
    need(sum(roots) == Fraction(-5, 6) and roots[0] * roots[1] == Fraction(-2, 3), "a: independent quadratic root check")
    need(Fraction(0) <= roots[0] <= Fraction(1) and not Fraction(0) <= roots[1] <= Fraction(1), "a: exactly one root lies in the parameter interval")
    need(part["answer"] == {"text": r"\(t=1/2\).", "value": "1/2"}, "a: reference parameter")
    need("6t^2+5t-4=0" in part["solution"][0]["text"] and "-4/3" in part["solution"][0]["text"], "a: solution must establish uniqueness")
    need("only" in part["rubric"][1]["earns"] and part["rubric"][1]["examples"]["not_earning"]["response"].find("only one") >= 0, "a: rubric must distinguish verifying from proving uniqueness")
    return record("exact", str(roots[0]), ["parametric-derivative-target-equation", "quadratic-domain-root-check"])


def _check_b(part: dict[str, Any], v: dict[str, Fraction]) -> None:
    x, t = v["b_x_num"] / v["b_x_den"], Fraction(2, 3)
    need(x == Fraction(13, 9) and t**2 + 1 == x and t > 0, "b: x must map to the unique interval parameter 2/3")
    first = (3*t**2 - 2)/(2*t)
    second = (Fraction(3, 2) + 1/t**2)/(2*t)
    determinant = (2*t*6*t - (3*t**2-2)*2)/(2*t)**3
    need(first == Fraction(-1, 4) and second == determinant == Fraction(9, 4), "b: independent second derivative formulas disagree")
    need(part["answer"] == {"text": r"\(9/4\).", "value": "9/4"}, "b: reference second derivative")
    text = part["solution"][0]["text"]
    need("t=2/3" in text and "(3/2+9/4)/(4/3)=9/4" in text, "b: solution must carry x through the parametric derivative")
    need("follow-through" in part["rubric"][1]["earns"] and part["rubric"][1]["depends"] == {"rule": "follows", "point": "b1"}, "b: second point must account for carried work")
    need(part["rubric"][1]["examples"]["earning"]["response"] == r"\((3/2+9/4)/(4/3)=9/4\)." and "45/16" in part["rubric"][1]["examples"]["not_earning"]["response"], "b: scored examples must check exact arithmetic")


def _check_c(part: dict[str, Any], v: dict[str, Fraction]) -> dict[str, Any]:
    lo, hi = v["c_lower"], v["c_upper"]
    need(lo == 0 and hi == 1, "c: the frozen integration interval changed")
    # Substitute dx=x'(t)dt and integrate the resulting polynomial exactly.
    exact = Fraction(2, 5) - Fraction(4, 3)
    # Independent integration-by-parts endpoint expression [xy]-int x dy.
    ibp = -2 - (Fraction(3, 5) + 1 - Fraction(2, 3) - 2)  # [xy] - integral x dy
    numeric = gauss_kronrod(lambda t: (t**3 - 2 * t) * 2 * t, float(lo), float(hi))
    gap = relative_gap(float(exact), numeric)
    need(
        exact == ibp == Fraction(-14, 15) and gap < 1e-12,
        "c: direct polynomial integration, integration by parts and quadrature must agree",
    )
    need(
        part["answer"] == {"text": r"\(\int_0^1 (t^3-2t)(2t)\,dt=-14/15\).", "value": "-14/15"},
        "c: reference signed integral",
    )
    text = part["solution"][0]["text"]
    need(
        "dx=2t\\,dt" in text and "(2t^4-4t^2)" in text and "xy|_0^1" in text and "-14/15" in text,
        "c: solution must show parameter substitution, parts and endpoint value",
    )
    need(
        part["rubric"][0]["examples"]["earning"]["response"] == r"\(\int_0^1(t^3-2t)(2t)\,dt\)."
        and part["rubric"][0]["examples"]["not_earning"]["response"] == r"\(\int_0^1(t^3-2t)\,dt\)."
        and part["rubric"][1]["examples"]["earning"]["response"]
        == r"\([2t^5/5-4t^3/3]_0^1=-14/15\)."
        and part["rubric"][1]["examples"]["not_earning"]["response"]
        == r"\([2t^5/5-2t^3]_0^1=-8/5\).",
        "c: rubric examples must catch the missing differential and sign error",
    )
    need(
        part["rubric"][2]["examples"]["earning"]["response"]
        == (
            r"\(\int_0^1 2t^4\,dt=[2t^5]_0^1-\int_0^1 8t^4\,dt=2/5\), and "
            r"\(\int_0^1-4t^2\,dt=-4/3\)."
        )
        and part["rubric"][2]["examples"]["not_earning"]["response"]
        == r"\(\int y\,dx=xy|_0^1+\int x\,dy\).",
        "c: examples must accept valid polynomial integration by parts and reject a wrong sign",
    )
    c2, c3 = part["rubric"][1:]
    need(
        c2["depends"] == {"rule": "follows", "point": "c1"}
        and "incorrect but coherent parameter integral" in c2["earns"]
        and "correctly integrating and evaluating" in c2["earns"]
        and "any valid application of integration by parts" in c3["earns"]
        and "need not be written specifically" in c3["earns"],
        "c: evaluation must carry forward a setup error and accept valid alternative parts choices",
    )
    return record(
        "structural",
        str(exact),
        ["polynomial-antiderivative", "integration-by-parts-boundary-evaluation"],
        agreement_text(gap),
    )


def _check_d(part: dict[str, Any], v: dict[str, Fraction]) -> None:
    lo, hi = v["d_x_lower_num"] / v["d_x_lower_den"], v["d_x_upper"]
    need(lo == Fraction(3, 2) and hi == 2, "d: x interval changed")
    tlo2, thi2 = lo - 1, hi - 1
    need(tlo2 == Fraction(1, 2) and thi2 == 1 and math.sqrt(float(tlo2)) < math.sqrt(float(thi2)), "d: t=sqrt(x-1) must yield increasing endpoint parameters")
    # dy/dx=(3t^2-2)/(2t); substitute t=sqrt(x-1) independently.
    def slope_x(x: Fraction) -> Fraction:
        t2 = x - 1
        return (3*t2-2)**2 / (4*t2)
    need(slope_x(Fraction(3, 2)) == Fraction(1, 8) and slope_x(Fraction(2)) == Fraction(1, 4), "d: substituted slope-square endpoint checks")
    answer = part["answer"]["text"]
    need(r"\int_{3/2}^{2}" in answer and r"3(x-1)-2" in answer and r"2\sqrt{x-1}" in answer, "d: answer must give x-based length integral")
    text = part["solution"][0]["text"]
    need("1/\sqrt2" in text and "increases" in text and "ds=\\sqrt{1+(dy/dx)^2}" in text, "d: solution must derive limits, monotonicity and x-integrand")
    need("t=1/sqrt2" in part["rubric"][1]["examples"]["earning"]["response"] and "Not earned" in part["rubric"][1]["examples"]["not_earning"]["verdict"], "d: paired examples must score limit and integrand justification")


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    need(item["id"] == ID, "unexpected item ID")
    values = values_of(item, SHARED, PARTS, base=_form_items(ID))
    _prompt(item, values)
    a = _check_a(part_of(item, "a"), values)
    _check_b(part_of(item, "b"), values)
    c = _check_c(part_of(item, "c"), values)
    _check_d(part_of(item, "d"), values)
    return {
        f"{ID}/a": a,
        f"{ID}/b": record(
            "exact",
            "9/4",
            ["parametric-second-derivative-chain-rule", "determinant-second-derivative-formula"],
        ),
        f"{ID}/c": c,
        f"{ID}/d": record(
            "structural",
            "arc-length-x-integral",
            ["x-parameter-limit-conversion", "ds-dx-arc-length-factor"],
        ),
    }


def records() -> dict[str, dict[str, Any]]:
    return check(load(ID))


def test_current_item_recomputes() -> None:
    found = records()
    assert list(found) == [f"{ID}/{letter}" for letter in "abcd"]


def test_changed_parameters_and_reference_answers_fail() -> None:
    item = load(ID)
    item["params"]["y_linear"] = 3
    with pytest.raises(CheckFailure, match="binding"):
        check(item)

    item = load(ID)
    part_of(item, "b")["answer"]["value"] = "3/4"
    with pytest.raises(CheckFailure, match="b: reference"):
        check(item)

    item = load(ID)
    item["parts"][3]["params"]["d_x_lower_num"] = Fraction(4)
    with pytest.raises(CheckFailure, match="d: x interval"):
        check(item)


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
