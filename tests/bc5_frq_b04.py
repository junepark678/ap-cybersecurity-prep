"""Author-side checks for the BC-5 integrated geometric series FRQ."""

from __future__ import annotations

from collections.abc import Callable
from copy import deepcopy
from fractions import Fraction
from typing import Any

import pytest
from bc_machine_bc1 import record
from bc_machine_forms import CheckFailure, _form_items, bound, load, need
from bc_machine_frq import PartConstants, part_of, point_ids, values_of

ID = "bc-5-frq-b-q04"
SHARED = [
    bound(
        "stem",
        r"Let \(f(t)=\frac{<<numerator>>}{<<offset>>+t^{<<power>>}}\) for \(t\ge <<lower>>\).",
    )
]
PARTS: PartConstants = {
    "a": (
        r"write \(\int_{0}^{x} f(t)\,dt\) as a power series.",
        [
            bound(
                "stem",
                r"For \(<<lower>>\le x< <<radius>>\), "
                r"write \(\int_{<<lower>>}^{x} f(t)\,dt\) as a power series.",
            ),
            bound(
                "stem",
                "Give a formula for its terms and list the first <<displayed_terms>> "
                "nonzero terms.",
            ),
        ],
    ),
    "b": (
        "Approximate the integral at that endpoint by summing the first 4 nonzero terms.",
        [
            bound(
                "stem",
                r"The power series for \(\int_{<<lower>>}^{x} f(t)\,dt\) "
                r"also represents the integral at \(x=<<endpoint>>\).",
            ),
            bound(
                "stem",
                "Approximate the integral at that endpoint by summing the first "
                "<<retained_terms>> nonzero terms.",
            ),
            bound(
                "stem",
                "Give and justify an upper bound for the absolute error that is no greater than "
                "the magnitude of the first omitted term.",
            ),
        ],
    ),
    "c": (
        "does this series converge absolutely, converge conditionally, or diverge?",
        [
            bound(
                "stem",
                r"Consider the power series "
                r"\(\sum_{n=<<start>>}^{\infty}\frac{(-x)^n}{<<stride>>n+<<shift>>}\).",
            ),
            bound(
                "stem",
                r"At \(x=<<test_point>>\), does this series converge absolutely, "
                "converge conditionally, or diverge?",
            ),
        ],
    ),
}


def exact_polynomial_integral(
    function: Callable[[Fraction], Fraction], lo: Fraction, hi: Fraction, degree: int
) -> Fraction:
    """Integrate by exact trapezoids with Richardson elimination of the even error powers."""
    previous: list[Fraction] = []
    for level in range(degree // 2 + 1):
        panels = 2**level
        width = (hi - lo) / panels
        endpoints = (function(lo) + function(hi)) / 2
        row = [width * (endpoints + sum(function(lo + i * width) for i in range(1, panels)))]
        for order in range(1, level + 1):
            factor = 4**order
            row.append((factor * row[-1] - previous[order - 1]) / (factor - 1))
        previous = row
    return previous[-1]


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    need(item["id"] == ID, "item ID")
    values = values_of(item, SHARED, PARTS, base=_form_items(ID))
    numerator, offset, lo, radius = (
        values[name] for name in ("numerator", "offset", "lower", "radius")
    )
    power, shown, retained = (
        int(values[name]) for name in ("power", "displayed_terms", "retained_terms")
    )
    need(
        power == values["power"]
        and power > 1
        and shown == values["displayed_terms"] == 4
        and retained == values["retained_terms"] == 4,
        "the polynomial power and term counts",
    )
    need(numerator == offset == radius**power == 1 and lo == 0, "convergence to the bound radius")
    a, b, c = (part_of(item, letter) for letter in PARTS)
    need(
        [p["slot"]["check"] for p in (a, b, c)] == ["structural", "exact", "editorial"],
        "check kinds",
    )
    for part in (a, b, c):
        letter = part["part"]
        need(point_ids(part) == [f"{letter}{n}" for n in range(1, 4)], f"{letter}: scoring IDs")

    # Route 1: expand the geometric series from its ratio and integrate each monomial.
    def term(n: int) -> tuple[int, Fraction]:
        degree = power * n + 1
        return degree, (numerator / offset) * (-1 / offset) ** n / degree

    degree_limit = power * (shown + 2) + 1
    integrated = dict(term(n) for n in range(shown + 3))
    # Route 2: match coefficients of (offset + x^power) F'(x) = numerator.
    matched = [Fraction(0)]
    for degree in range(1, degree_limit + 1):
        earlier = (degree - power) * matched[degree - power] if degree > power else 0
        rhs = numerator if degree == 1 else 0
        matched.append((rhs - earlier) / (offset * degree))
    need(
        matched == [integrated.get(degree, 0) for degree in range(degree_limit + 1)],
        "a: geometric integration agrees with reciprocal coefficient matching",
    )
    exponent = f"{power}n+1"
    general = rf"\sum_{{n=0}}^{{\infty}}\frac{{(-1)^n x^{{{exponent}}}}}{{{exponent}}}"
    expanded = "x"
    for n in range(1, shown):
        degree, coefficient = term(n)
        sign = "+" if coefficient > 0 else "-"
        power_tex = str(degree) if degree < 10 else f"{{{degree}}}"
        expanded += rf"{sign}\frac{{x^{power_tex}}}{{{abs(coefficient.denominator)}}}"
    series = general + "=" + expanded + r"+\cdots"
    need(a["answer"] == {"text": rf"\({series}\)."}, "a: general term and expansion")
    need(a["solution"][1]["tex"] == rf"\int_{{{lo}}}^{{x}} f(t)\,dt={series}", "a: worked series")

    # Route 1: evaluate the integrated series term by term at its upper endpoint.
    endpoint = values["endpoint"]
    need(endpoint == radius, "b: the endpoint is the positive radius of convergence")
    retained_values = [
        coefficient * endpoint**degree for degree, coefficient in map(term, range(retained))
    ]
    estimate = sum(retained_values, Fraction(0))
    next_degree, next_coefficient = term(retained)
    upper = abs(next_coefficient * endpoint**next_degree)

    # Route 2: integrate the finite geometric quotient directly as a polynomial.
    # Its numerator follows from the finite geometric identity, independent of the term formula.
    def retained_integrand(t: Fraction) -> Fraction:
        return numerator * (1 - (-(t**power) / offset) ** retained) / (offset + t**power)

    finite_estimate = exact_polynomial_integral(
        retained_integrand, lo, endpoint, power * (retained - 1)
    )
    need(
        estimate == finite_estimate,
        "b: exact endpoint sum agrees with the integrated finite quotient",
    )
    # The remainder is positive here and is bounded pointwise using the endpoint denominators.
    need(retained % 2 == 0, "b: the omitted remainder has positive sign")
    remainder_degree = power * retained
    remainder_numerator_integral = (
        numerator / offset**retained * endpoint ** (remainder_degree + 1) / (remainder_degree + 1)
    )
    error_lo = remainder_numerator_integral / (offset + endpoint**power)
    need(upper == remainder_numerator_integral / offset, "b: two derivations of the error bound")
    need(
        0 < error_lo <= upper and Fraction(1, 40) < error_lo,
        "b: the rejected bound is below the error",
    )
    wrong_sum = estimate - 2 * retained_values[-1]
    need(Fraction(b["answer"]["value"]) == estimate, "b: exact approximation answer")
    answer_tex = rf"\frac{{{estimate.numerator}}}{{{estimate.denominator}}}"
    bound_tex = rf"\frac{{{upper.numerator}}}{{{upper.denominator}}}"
    need(
        answer_tex in b["answer"]["text"]
        and bound_tex in b["answer"]["text"]
        and b["solution"][0]["tex"].endswith(answer_tex)
        and bound_tex in b["solution"][1]["text"]
        and bound_tex in b["solution"][2]["text"],
        "b: worked partial sum and both error bounds",
    )
    b1, b2, b3 = b["rubric"]
    need(
        f"1/({power}n+1)" in b1["examples"]["earning"]["response"]
        and str(upper) in b2["examples"]["earning"]["response"]
        and str(error_lo) in b2["examples"]["not_earning"]["verdict"]
        and str(estimate) in b3["examples"]["earning"]["response"]
        and f"{wrong_sum * estimate.denominator}/{estimate.denominator}"
        in b3["examples"]["not_earning"]["response"],
        "b: rubric example calculations",
    )

    start, stride, shift, location = (
        values[name] for name in ("start", "stride", "shift", "test_point")
    )
    # These conditions give alternating terms decreasing to zero at the stated endpoint.
    # Since stride*n+shift <= stride*(n+1), the magnitudes dominate a scaled harmonic series.
    need(start == 0 and location == 1 and 0 < shift <= stride, "c: alternating and harmonic tests")
    # For the pairing proof, each pair is positive and bounded above by 1/(4*stride*k^2).
    for k in range(1, 9):
        n = 2 * k
        pair = 1 / (stride * n + shift) - 1 / (stride * (n + 1) + shift)
        need(0 < pair < 1 / (4 * stride * k**2), "c: paired-term comparison")
    need(
        c["answer"] == {"text": rf"The series converges conditionally at \(x={location}\)."},
        "c: conditional convergence",
    )
    c1, c2, c3 = c["rubric"]
    need(
        "1-1/4+1/7-1/10" in c1["examples"]["earning"]["response"]
        and f"1/({stride}n+{shift})" in c2["examples"]["earning"]["response"]
        and rf"1/({stride}n+{shift})\ge1/({stride}(n+1))" in c3["examples"]["earning"]["response"],
        "c: endpoint substitution and comparison examples",
    )
    return {
        f"{ID}/a": record(
            "structural",
            f"{general}; {expanded}",
            ["integrate-geometric-terms", "match-coefficients"],
        ),
        f"{ID}/b": record(
            "exact",
            str(estimate),
            ["integrated-term-sum", "exact-quadrature-of-finite-quotient"],
            "0",
        ),
        f"{ID}/c": record("none"),
    }


def mutation_checks() -> None:
    original = load(ID)
    for letter, field, replacement, message in (
        ("a", "text", r"\(x-x^3/3+x^5/5+\cdots\).", "a: general term"),
        ("b", "value", "112/140", "b: exact approximation"),
        ("c", "text", "The series converges absolutely.", "c: conditional convergence"),
    ):
        changed = deepcopy(original)
        part_of(changed, letter)["answer"][field] = replacement
        with pytest.raises(CheckFailure, match=message):
            check(changed)
    changed = deepcopy(original)
    part_of(changed, "b")["params"]["endpoint"] = 2
    with pytest.raises(CheckFailure, match="is not written"):
        check(changed)
    changed = deepcopy(original)
    part_of(changed, "b")["rubric"][2]["examples"]["earning"]["response"] = "The sum is 112/140."
    with pytest.raises(CheckFailure, match="b: rubric example calculations"):
        check(changed)
    # Change the printed integrand along with its input, keeping its answer stale.
    changed = deepcopy(original)
    changed["params"]["power"] = 4
    changed["stem"][0]["text"] = changed["stem"][0]["text"].replace("t^{3}", "t^{4}")
    with pytest.raises(CheckFailure, match="a: general term and expansion"):
        check(changed)


def records() -> dict[str, dict[str, Any]]:
    rows = check(load(ID))
    mutation_checks()
    return rows


def test_records_and_mutations() -> None:
    assert len(records()) == 3
