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
        [bound("stem", r"Find \(dy/dx\) at the point corresponding to \(t=<<a_t>>\).")],
    ),
    "b": (
        r"Find \(d^2y/dx^2\) at the point corresponding to \(t=1\).",
        [bound("stem", r"Find \(d^2y/dx^2\) at the point corresponding to \(t=<<b_t>>\).")],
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
        "Write, but do not evaluate, an integral for the length of the curve "
        "from t=0 to t=1. Explain why the integrand is the speed.",
        [
            bound(
                "stem",
                "Write, but do not evaluate, an integral for the length of the curve from "
                "t=<<d_lower>> to t=<<d_upper>>. Explain why the integrand is the speed.",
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
            "a_t": Fraction(1),
            "b_t": Fraction(1),
            "c_lower": Fraction(0),
            "c_upper": Fraction(1),
            "d_lower": Fraction(0),
            "d_upper": Fraction(1),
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
    t, p, q, m = v["a_t"], v["x_power"], v["y_power"], v["y_linear"]
    dx = p * t ** (int(p) - 1)
    dy = q * t ** (int(q) - 1) - m
    slope = dy / dx
    need(dx != 0 and slope == Fraction(1, 2), "a: dx/dt must be nonzero and the slope exact")
    # Independent quotient check using the derivatives of the parametric coordinates.
    quotient = (3 * t**2 - 2) / (2 * t)
    need(quotient == slope, "a: derivative quotient and substituted derivatives disagree")
    need(part["answer"] == {"text": r"\(1/2\).", "value": "1/2"}, "a: reference slope")
    need(
        "dx/dt=2t" in part["solution"][0]["text"]
        and "dy/dt=3t^2-2" in part["solution"][0]["text"]
        and "At \\(t=1\\), this is \\(1/2\\)" in part["solution"][0]["text"],
        "a: solution must show and evaluate the quotient",
    )
    need(
        part["rubric"][0]["examples"]["earning"]["response"] == r"\((3t^2-2)/(2t)\)."
        and part["rubric"][0]["examples"]["not_earning"]["response"] == r"\((2t)/(3t^2-2)\)."
        and part["rubric"][1]["examples"]["earning"]["response"] == r"\((3-2)/2=1/2\)."
        and part["rubric"][1]["examples"]["not_earning"]["response"] == r"\((3-2)/2=2\).",
        "a: rubric examples must distinguish quotient and arithmetic errors",
    )
    return record(
        "exact",
        str(slope),
        ["parametric-derivative-quotient", "coordinate-derivative-substitution"],
    )


def _check_b(part: dict[str, Any], v: dict[str, Fraction]) -> None:
    t = v["b_t"]
    dx = 2 * t
    first = (3 * t**2 - 2) / dx
    second = (Fraction(3, 2) + 1 / t**2) / dx
    # Differentiate dy/dx=(3/2)t-1/t, then independently use (x'y''-y'x'')/(x')^3.
    determinant = (2 * t * 6 * t - (3 * t**2 - 2) * 2) / (2 * t) ** 3
    need(
        t != 0 and first == Fraction(1, 2) and second == determinant == Fraction(5, 4),
        "b: parametric second derivative methods disagree",
    )
    need(part["answer"] == {"text": r"\(5/4\).", "value": "5/4"}, "b: reference second derivative")
    text = part["solution"][0]["text"]
    need(
        "3t/2-1/t" in text and "(3/2+1/t^2)/(2t)" in text and "5/4" in text,
        "b: solution must differentiate with respect to t and divide by dx/dt",
    )
    need(
        part["rubric"][0]["examples"]["earning"]["response"]
        == r"\(d^2y/dx^2=(d/dt[(3t^2-2)/(2t)])/(2t)\)."
        and part["rubric"][0]["examples"]["not_earning"]["response"]
        == r"\(d^2y/dx^2=d^2y/dt^2=6t\)."
        and part["rubric"][1]["examples"]["earning"]["response"] == r"\((3/2+1)/2=5/4\)."
        and part["rubric"][1]["examples"]["not_earning"]["response"] == r"\((3/2+1)/2=3/4\).",
        "b: rubric examples must reflect the chain rule and correct arithmetic",
    )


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
    lo, hi = v["d_lower"], v["d_upper"]
    need(lo == 0 and hi == 1, "d: the frozen arc-length interval changed")
    # Exact square of speed from the two coordinate derivatives.
    speed_squared = (2 * Fraction(1, 2)) ** 2 + (3 * Fraction(1, 2) ** 2 - 2) ** 2
    # Independent numerical norm from the velocity vector at the midpoint.
    midpoint_speed = math.hypot(1.0, -1.25)
    need(
        speed_squared == Fraction(41, 16) and math.isclose(midpoint_speed**2, float(speed_squared)),
        "d: velocity norm and sum-of-squares speed must agree",
    )
    reference = (
        r"\(L=\int_0^1\sqrt{(2t)^2+(3t^2-2)^2}\,dt\). "
        r"The integrand is the magnitude of the velocity vector \((dx/dt,dy/dt)\)."
    )
    need(
        part["answer"] == {"text": reference},
        "d: reference must give the unevaluated arc-length setup",
    )
    text = part["solution"][0]["text"]
    need(
        "speed is" in text and "2t" in text and "3t^2-2" in text and "parameter interval" in text,
        "d: solution must identify velocity components and integrate their magnitude",
    )
    need(
        part["rubric"][0]["examples"]["earning"]["response"]
        == r"\(\int_0^1\sqrt{(2t)^2+(3t^2-2)^2}\,dt\)."
        and part["rubric"][0]["examples"]["not_earning"]["response"]
        == r"\(\int_0^1(2t+3t^2-2)\,dt\)."
        and part["rubric"][1]["examples"]["earning"]["response"]
        == "The velocity is \\((2t,3t^2-2)\\), and its magnitude is the integrand, "
        "so integrating it gives curve length."
        and part["rubric"][1]["examples"]["not_earning"]["response"]
        == "The integrand is speed because it is under a square root.",
        "d: rubric examples must identify the velocity magnitude, not just the radical",
    )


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
            "5/4",
            ["parametric-second-derivative-chain-rule", "determinant-second-derivative-formula"],
        ),
        f"{ID}/c": c,
        f"{ID}/d": record(
            "structural",
            "arc-length-speed-integral",
            ["velocity-norm", "parametric-arc-length-definition"],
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


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
