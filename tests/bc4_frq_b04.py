"""Exact checks for the logarithm's Taylor polynomial and remainder bound."""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any

import pytest
import yaml
from bc_machine_bc1 import num, record
from bc_machine_forms import CheckFailure, _form_items, bound, load, need
from bc_machine_frq import PartConstants, part_of, values_of

ID = "bc-4-frq-b-q04"
SHARED = [
    bound(
        "stem",
        r"Let \(f(x)=\ln(<<offset>>+x)\) for \(x>-<<offset>>\). Let \(P_<<degree>>\) be the "
        r"degree-<<degree>> Taylor polynomial for \(f\) centered at \(x=<<center>>\).",
    )
]
TASK_A = r"Find a formula for \(f^{(n)}(x)\) for integers \(n\ge 1\)"
TASK_B = r"Find the interval of convergence of the Taylor series for \(f\) with the stated center"
TASK_C = r"Find an exact upper bound on \(\left|f(0.5)-P_3(0.5)\right|\)"
PARTS: PartConstants = {
    "a": (
        TASK_A,
        [
            bound(
                "stem",
                r"Find a formula for \(f^{(n)}(x)\) for integers \(n\ge <<start>>\). Explain how "
                r"you obtain the formula. Then find \(P_<<degree>>(x)\) and show how you obtain "
                "its coefficients.",
            ),
        ],
    ),
    "b": (TASK_B, [bound("stem", TASK_B + ". Justify the radius and test each endpoint.")]),
    "c": (
        TASK_C,
        [
            bound(
                "stem",
                r"Find an exact upper bound on \(\left|f(<<test_point>>)-P_<<degree>>"
                r"(<<test_point>>)\right|\) by using the maximum magnitude of the fourth "
                r"derivative on the interval from the center to \(<<test_point>>\). Justify the "
                "derivative bound and show how it gives your error bound.",
            ),
        ],
    ),
}


def _derivative(order: int, shifted_x: Fraction) -> Fraction:
    return (-1) ** (order - 1) * math.factorial(order - 1) / shifted_x**order


def _integrated_coefficients(shifted_x: Fraction, degree: int) -> list[Fraction]:
    """Expand the reciprocal by formal multiplication, then integrate its coefficients.

    In (s+h)(b0+b1*h+...) = 1, s*b0 = 1 and s*bk + b(k-1) = 0.
    Integrating from 0 to h yields the nonconstant coefficients of log(s+h).
    """
    coefficient = 1 / shifted_x
    integrated = []
    for order in range(1, degree + 1):
        integrated.append(coefficient / order)
        coefficient = -coefficient / shifted_x
    return integrated


def _tex(value: Fraction) -> str:
    if value.denominator == 1:
        return str(value)
    sign = "-" if value < 0 else ""
    return rf"{sign}\frac{{{abs(value.numerator)}}}{{{value.denominator}}}"


def _polynomial(coefficients: list[Fraction], shifted_center: Fraction) -> str:
    first = rf"\ln({shifted_center})" if shifted_center != 1 else ""
    terms = [first]
    for order, coefficient in enumerate(coefficients, 1):
        power = "x" if order == 1 else f"x^{order}"
        factor = abs(coefficient)
        if factor == 1:
            term = power
        elif factor.numerator == 1:
            term = rf"\frac{{{power}}}{{{factor.denominator}}}"
        else:
            term = _tex(factor) + power
        sign = "-" if coefficient < 0 else ("+" if any(terms) else "")
        terms.append(sign + term)
    return "".join(terms)


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    need(item["id"] == ID, "item ID")
    v = values_of(item, SHARED, PARTS, base=_form_items(ID))
    offset, center, target = v["offset"], v["center"], v["test_point"]
    degree, start = int(v["degree"]), int(v["start"])
    need(v["degree"] == 3 and v["start"] == 1, "the bound derivative orders")
    shifted_center = offset + center
    distance = target - center
    need(
        offset > 0 and center == 0 and 0 < distance < shifted_center, "center and evaluation point"
    )

    # Direct differentiation agrees with formal expansion about the center
    # and about other rational points in the domain, for successive orders.
    for shifted_x in (shifted_center, shifted_center / 2, shifted_center + distance):
        integrated = _integrated_coefficients(shifted_x, 12)
        need(
            [coefficient * math.factorial(n) for n, coefficient in enumerate(integrated, 1)]
            == [_derivative(n, shifted_x) for n in range(1, 13)],
            "a: derivative formula agrees with integrated reciprocal coefficients",
        )

    a, b, c = (part_of(item, letter) for letter in "abc")
    coefficients = [
        _derivative(n, shifted_center) / math.factorial(n) for n in range(start, degree + 1)
    ]
    need(
        coefficients == _integrated_coefficients(shifted_center, degree),
        "a: polynomial coefficients",
    )
    general = rf"f^{{(n)}}(x)=\frac{{(-1)^{{n-1}}(n-1)!}}{{({offset}+x)^n}}"
    polynomial = f"P_{degree}(x)={_polynomial(coefficients, shifted_center)}"
    need(
        a["answer"] == {"text": rf"\({general}\) for \(n\ge {start}\), and \({polynomial}\)."},
        "a: derivative and Taylor polynomial answer",
    )
    need(
        a["solution"][1]["tex"] == rf"{general},\qquad n\ge {start}"
        and a["solution"][-1]["tex"].split("=")[-1] == polynomial.split("=")[-1],
        "a: worked derivative and Taylor polynomial",
    )
    a2 = a["rubric"][1]
    need(
        "general derivative formula evaluated at the center" in a2["earns"]
        and "orders 1, 2, and 3" in a2["earns"]
        and "need not be listed" in a2["earns"],
        "a: a2 accepts general formula evaluated at center",
    )
    coefficient_evidence = a2["examples"]["earning"]["response"]
    need(
        r"f^{(n)}(0)/n!" in coefficient_evidence
        and r"(-1)^{n-1}/n" in coefficient_evidence
        and r"1,-1/2,1/3" in coefficient_evidence
        and "Taylor coefficient formula" in coefficient_evidence
        and "without listing the values separately" in a2["examples"]["earning"]["verdict"],
        "a: a2 example requires formula evidence rather than a polynomial alone",
    )

    # The open radius for 1/(n*s^n) is s by the ratio test. Substitution at
    # either endpoint gives exact harmonic magnitudes, with only the right alternating.
    left, right = center - shifted_center, center + shifted_center
    series = _integrated_coefficients(shifted_center, 12)
    for point, alternating in ((left, False), (right, True)):
        terms = [coefficient * (point - center) ** n for n, coefficient in enumerate(series, 1)]
        need(
            terms == [Fraction((-1) ** (n - 1) if alternating else -1, n) for n in range(1, 13)],
            "b: endpoint series for the logarithm",
        )
    interval = rf"\(({left},{right}]\)"
    need(
        b["answer"] == {"text": f"The interval of convergence is {interval}."},
        "b: editorial interval",
    )
    work = b["solution"][-1]["text"]
    need(
        rf"x={left}" in work
        and rf"x={right}" in work
        and "decrease to zero" in work
        and "harmonic series" in work
        and interval in work,
        "b: endpoint justifications",
    )
    b2 = b["rubric"][1]
    carried_endpoint = shifted_center / 2
    need(
        b2["depends"] == {"rule": "follows", "point": "b1"}
        and rf"\([-{carried_endpoint},{carried_endpoint}]\)"
        in b2["examples"]["earning"]["response"],
        "b2: carried endpoint justification and interval",
    )

    # Lagrange: the denominator (offset+x)^(degree+1) is positive and
    # increasing, so the maximum magnitude lies at the center.
    order = degree + 1
    maximum = abs(_derivative(order, shifted_center))
    lagrange = maximum * distance**order / math.factorial(order)
    # Independently integrate the finite geometric identity for 1/(s+u).
    # Its remainder after integration has magnitude ∫[0,h] u^degree/(s^degree*(s+u)) du.
    # The reciprocal is bounded by 1/s for u>=0. Integrating the resulting monomial gives:
    geometric = (distance / shifted_center) ** order / order
    need(lagrange == geometric, "c: Lagrange and integrated geometric bounds agree")
    need(
        c["answer"]
        == {
            "text": rf"The absolute error is at most \({_tex(lagrange)}\).",
            "value": str(lagrange),
        },
        "c: exact remainder answer",
    )
    need(
        c["solution"][-1]["tex"] == rf"\left|f({num(target)})-P_{degree}({num(target)})\right|"
        rf"\le\frac{{{maximum}\,({num(distance)})^{order}}}{{{order}!}}={_tex(lagrange)}",
        "c: worked remainder inequality",
    )
    _, c2, c3 = c["rubric"]
    carried_maximum = 2 * maximum
    carried_bound = carried_maximum * distance**order / math.factorial(order)
    need(
        c2["depends"] == {"rule": "follows", "point": "c1"}
        and c3["depends"] == {"rule": "follows", "point": "c2"}
        and rf"\({carried_maximum}({num(distance)})^{order}/{order}!\)"
        in c2["examples"]["earning"]["response"]
        and rf"\le {carried_maximum}({num(distance)})^{order}/{order}!={carried_bound}"
        in c3["examples"]["earning"]["response"],
        "c: independent reasoning and evaluation of the carried remainder bound",
    )

    return {
        f"{ID}/a": record(
            "structural",
            f"{general}; {polynomial}",
            ["repeated-differentiation", "integrate-formal-reciprocal-series"],
        ),
        f"{ID}/b": record("none"),
        f"{ID}/c": record(
            "exact",
            str(lagrange),
            ["lagrange-derivative-maximum", "integrated-geometric-remainder"],
            "0",
        ),
    }


def records() -> dict[str, dict[str, Any]]:
    return check(load(ID))


def test_records_follow_the_frozen_check_kinds() -> None:
    rows = records()
    assert {key: row["kind"] for key, row in rows.items()} == {
        f"{ID}/a": "structural",
        f"{ID}/b": "none",
        f"{ID}/c": "exact",
    }
    assert rows[f"{ID}/b"]["result"] == "n/a"
    assert rows[f"{ID}/c"]["reference"] == "1/64"


@pytest.mark.parametrize(
    ("letter", "path_keys", "replacement", "message"),
    [
        ("a", ("answer", "text"), r"\(P_3(x)=x-x^2/2+x^3/6\)", "polynomial answer"),
        (
            "b",
            ("answer", "text"),
            r"The interval of convergence is \([-1,1)\).",
            "editorial interval",
        ),
        ("b", ("rubric", 1, "depends", "rule"), "requires", "carried endpoint"),
        ("c", ("answer", "value"), "0.09375", "exact remainder"),
        ("c", ("solution", 1, "tex"), r"|R_3(0.5)|=1/64", "remainder inequality"),
        (
            "c",
            ("rubric", 2, "examples", "earning", "response"),
            r"\(12(0.5)^4/4!=1/64\)",
            "carried remainder",
        ),
    ],
)
def test_rejects_wrong_answers_and_carried_scoring(letter, path_keys, replacement, message) -> None:
    item = load(ID)
    target = part_of(item, letter)
    for key in path_keys[:-1]:
        target = target[key]
    target[path_keys[-1]] = replacement
    with pytest.raises(CheckFailure, match=message):
        check(item)


def test_rejects_coordinated_logarithm_change_with_old_key() -> None:
    item = load(ID)
    item["params"]["offset"] = 2
    item["stem"][0]["text"] = (
        item["stem"][0]["text"].replace("(1+x)", "(2+x)").replace(">-1", ">-2")
    )
    with pytest.raises(CheckFailure, match="derivative and Taylor polynomial answer"):
        check(item)


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
