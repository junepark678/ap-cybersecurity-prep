"""Exact coefficient, endpoint estimate and scoring checks for BC-5 FRQ B04."""

from __future__ import annotations

from collections.abc import Callable
from copy import deepcopy
from fractions import Fraction
from math import lcm
from pathlib import Path
from typing import Any

import pytest
from apcy import bc_frq, bc_items
from apcy.yamlio import load_yaml
from bc_machine_bc1 import record
from bc_machine_forms import CheckFailure, _form_items, bound, load, need
from bc_machine_frq import PartConstants, part_of, values_of

ID = "bc-5-frq-b-q04"
SHARED = [
    bound(
        "stem",
        r"Let \(F(x)=\int_{<<lower>>}^{x}\arctan(t)\,dt\) for "
        r"\(<<lower>>\le x\le <<endpoint>>\).",
    )
]
PARTS: PartConstants = {
    "a": (
        r"write the Maclaurin series for \(F(x)\).",
        [
            bound(
                "stem",
                r"For \(<<lower>>\le x< <<radius>>\), write the Maclaurin series for \(F(x)\).",
            ),
            bound(
                "stem",
                r"Give the general term and the first \(<<displayed_terms>>\) nonzero terms. "
                "Justify your expansion.",
            ),
        ],
    ),
    "b": (
        r"Find the exact sum of the first \(3\) nonzero terms of the Maclaurin series for "
        r"\(F\) at \(x=1\).",
        [
            bound(
                "stem",
                r"Find the exact sum of the first \(<<retained_terms>>\) nonzero terms of the "
                r"Maclaurin series for \(F\) at \(x=<<endpoint>>\).",
            ),
            bound(
                "stem",
                r"Does this sum overestimate or underestimate \(F(<<endpoint>>)\)? "
                r"Justify the direction of the error and show that its absolute value is less "
                r"than \(\frac{<<tolerance_numerator>>}{<<tolerance_denominator>>}\).",
            ),
        ],
    ),
    "c": (
        r"Classify the Maclaurin series for \(F\) at \(x=1\) as absolutely convergent, "
        "conditionally convergent, or divergent.",
        [
            bound(
                "stem",
                r"Classify the Maclaurin series for \(F\) at \(x=<<endpoint>>\) as absolutely "
                "convergent, conditionally convergent, or divergent. Justify your classification.",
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


def tex_fraction(value: Fraction) -> str:
    return rf"\frac{{{value.numerator}}}{{{value.denominator}}}"


def signed_sum(terms: list[Fraction], numerators: list[str]) -> str:
    return "".join(
        ("-" if value < 0 else "+" if index else "") + numerator
        for index, (value, numerator) in enumerate(zip(terms, numerators, strict=True))
    )


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    need(item["id"] == ID, "item ID")
    base = _form_items(ID)
    values = values_of(item, SHARED, PARTS, base=base)
    form = load_yaml(Path("blueprints/calculus-bc/bc-5.yaml"))
    plan = next(slot for slot in form["frq"] if slot["id"] == ID)
    problems = bc_frq.check_frq(item, plan, base)
    need(not problems, "\n".join(str(problem) for problem in problems))
    a, b, c = (part_of(item, letter) for letter in PARTS)
    for scope, templates in zip(
        (item, a, b, c), (SHARED, *(PARTS[letter][1] for letter in PARTS)), strict=True
    ):
        expected = " ".join(
            bc_items.render_binding(template, values) for _, _, template in templates
        )
        need(
            bc_items.stem_units(scope) == [("0", expected)], "complete prompt, with no extra clues"
        )

    lo, hi, radius = (values[name] for name in ("lower", "endpoint", "radius"))
    need(lo == 0 and hi == radius == 1, "zero lower limit and positive radius of arctangent")
    shown, retained = (int(values[name]) for name in ("displayed_terms", "retained_terms"))
    need(shown == values["displayed_terms"] and shown == 4, "part a displays four nonzero terms")
    need(retained == values["retained_terms"] and retained == 3, "part b retains three terms")
    tolerance = values["tolerance_numerator"] / values["tolerance_denominator"]

    # Integrate the arctangent monomials. Independently solve the coefficient
    # recurrence from (1+x^2) F''(x)=1, F(0)=F'(0)=0, including the intervening zeros.
    def integrated(n: int) -> Fraction:
        return Fraction((-1) ** n, (2 * n + 1) * (2 * n + 2))

    matched = [Fraction(0), Fraction(0)]
    for k in range(2 * (shown + 2)):
        earlier = k * (k - 1) * matched[k]
        matched.append((int(k == 0) - earlier) / Fraction((k + 1) * (k + 2)))
    need(
        matched[2::2] == [integrated(n) for n in range(shown + 2)] and not any(matched[1::2]),
        "a: integration and differential-equation coefficients agree",
    )
    terms = [integrated(n) for n in range(shown)]
    general = r"\sum_{n=0}^{\infty}\frac{(-1)^n x^{2n+2}}{(2n+1)(2n+2)}"
    monomials = [rf"\frac{{x^{2 * n + 2}}}{{{v.denominator}}}" for n, v in enumerate(terms)]
    expanded = signed_sum(terms, monomials)
    series = rf"F(x)={general}={expanded}+\cdots"
    need(a["answer"] == {"text": rf"\({series}\)."}, "a: general term and four nonzero terms")
    need(
        a["solution"][1]["tex"] == series and rf"\(|t|<{radius}\)" in a["solution"][0]["text"],
        "a: worked expansion and validity inside the radius",
    )

    # The integrated Taylor sum versus direct quadrature of its second derivative.
    # Integrating the finite geometric quotient twice is equivalent to weighting
    # it by (hi-t) in a single integral. The weighted quotient is a polynomial.
    used = [v * hi ** (2 * n + 2) for n, v in enumerate(terms[:retained])]
    estimate = sum(used, Fraction(0))

    def weighted_polynomial(t: Fraction) -> Fraction:
        return (hi - t) * (1 - (-(t**2)) ** retained) / (1 + t**2)

    independent_sum = exact_polynomial_integral(weighted_polynomial, lo, hi, 2 * retained - 1)
    need(estimate == independent_sum, "b: exact sum agrees with weighted polynomial quadrature")

    # The omitted endpoint term and the integrated geometric remainder give the
    # same upper bound. The exact error has weight (hi-t)t^(2r)/(1+t^2),
    # which lies between the weights obtained by replacing 1+t^2 with 2 and 1.
    omitted = integrated(retained) * hi ** (2 * retained + 2)
    need(omitted < 0 and retained % 2 == 1, "b: negative tail and overestimate")
    degree = 2 * retained
    upper = hi ** (degree + 2) / (degree + 1) - hi ** (degree + 2) / (degree + 2)
    lower = upper / (1 + hi**2)
    need(0 < lower <= -omitted == upper < tolerance, "b: positive error below the tolerance")
    endpoint = rf"F({hi})"
    estimate_tex = tex_fraction(estimate)
    bound_tex = rf"\le{tex_fraction(upper)}<{tex_fraction(tolerance)}"
    sum_tex = signed_sum(used, [tex_fraction(abs(v)) for v in used])
    denominator = lcm(*(v.denominator for v in used))
    numerators = signed_sum(used, [str(abs(v) * denominator) for v in used])
    need(
        b["answer"]
        == {
            "text": (
                rf"The sum is \({estimate_tex}\). It overestimates \({endpoint}\), with "
                rf"\(0<{estimate_tex}-{endpoint}{bound_tex}\)."
            ),
            "value": str(estimate),
        },
        "b: exact approximation, error direction and bound",
    )
    pointwise_upper = rf"t^{degree + 1}/{degree + 1}"
    sum_display = (
        rf"S_{retained}={sum_tex}"
        rf"=\frac{{{estimate * denominator}}}{{{denominator}}}={estimate_tex}"
    )
    need(
        b["solution"][0]["tex"] == sum_display
        and rf"=t^{degree}/(1+t^2)" in b["solution"][1]["text"]
        and rf"0<P(t)-\arctan(t)\le {pointwise_upper}" in b["solution"][1]["text"]
        and rf"0<S_{retained}-{endpoint}\le\int_0^{hi} {pointwise_upper}\,dt"
        rf"={tex_fraction(upper)}<{tex_fraction(tolerance)}"
        in b["solution"][2]["text"],
        "b: worked sum and two integrations of the remainder inequality",
    )

    # Coefficientwise domination holds for every n>=0: 4n^2+6n+2
    # exceeds both (n+1)^2 and (n+1)(n+2). The second comparison telescopes,
    # since 1/((n+1)(n+2))=1/(n+1)-1/(n+2), and its partial sums are bounded by 1.
    need(
        all(
            actual >= square and actual >= telescoping
            for actual, square, telescoping in zip((4, 6, 2), (1, 2, 1), (1, 3, 2), strict=True)
        ),
        "c: absolute terms bounded by both a square and a telescoping comparison",
    )
    magnitude = "1/((2n+1)(2n+2))"
    squared = "1/(n+1)^2"
    comparison = rf"0<{magnitude}\le {squared}"
    need(
        c["answer"] == {"text": rf"The series converges absolutely at \(x={hi}\)."},
        "c: absolute convergence",
    )
    need(
        comparison in c["solution"][0]["text"]
        and r"\(p=2\)" in c["solution"][0]["text"]
        and f"converges absolutely at \\(x={hi}\\)" in c["solution"][0]["text"],
        "c: convergent comparison and correct classification",
    )

    check_examples(
        (a, b, c),
        series,
        rf"F(x)={general}={signed_sum(terms[:-1], monomials[:-1])}+\cdots",
        rf"0<S_{retained}-{endpoint}{bound_tex}",
        "-" + pointwise_upper,
        sum_tex,
        rf"\frac{{{numerators}}}{{{denominator}}}={estimate_tex}",
        estimate,
        upper,
        comparison,
    )
    compact_terms = signed_sum(
        terms, [f"x^{2 * n + 2}/{v.denominator}" for n, v in enumerate(terms)]
    )
    return {
        f"{ID}/a": record(
            "structural",
            f"{general}; {compact_terms}",
            ["integrate-arctangent", "match-coefficients"],
        ),
        f"{ID}/b": record(
            "exact", str(estimate), ["endpoint-partial-sum", "weighted-polynomial-quadrature"], "0"
        ),
        f"{ID}/c": record("none"),
    }


def check_examples(
    parts: tuple[dict[str, Any], ...],
    series: str,
    incomplete: str,
    error_inequality: str,
    next_term: str,
    sum_tex: str,
    fraction_work: str,
    estimate: Fraction,
    upper: Fraction,
    comparison: str,
) -> None:
    """Check the math and the decisive evidence in both examples for every point."""
    wrong_sum = Fraction(13, 30)
    need(wrong_sum != estimate, "b3: the incorrect sum must differ from the estimate")
    evidence = {
        "a1": ((r"t-t^3/3+t^5/5-\cdots",), (r"t+t^3/3+t^5/5+\cdots",)),
        "a2": (
            ("inside the convergence interval", r"\int_0^x t^{2n+1}\,dt=x^{2n+2}/(2n+2)"),
            ("inside the convergence interval", r"\int_0^x t^{2n+1}\,dt=x^{2n+2}/(2n+1)"),
        ),
        "a3": ((rf"\({series}\).",), (rf"\({incomplete}\).",)),
        "b1": (
            ("signs alternate", "strictly decrease to zero", "t^{2n+1}/(2n+1)"),
            ("The terms alternate in sign, so the remainder bound applies.",),
        ),
        "b2": (
            ("strictly decrease to zero", next_term, error_inequality, "the sum overestimates"),
            ("underestimates", tex_fraction(upper)),
        ),
        "b3": ((rf"{sum_tex}={fraction_work}",), (rf"{sum_tex}={tex_fraction(wrong_sum)}",)),
        "c1": ((r"(-1)^n/((2n+1)(2n+2))",), (r"\((-1)^n/(2n+1)\)",)),
        "c2": ((comparison,), (comparison.removeprefix("0<").replace(r"\le", r"\ge"),)),
        "c3": (
            (comparison, r"\(p=2\)", "converges absolutely"),
            ("converges conditionally", "decrease to zero"),
        ),
    }
    for part in parts:
        for point in part["rubric"]:
            for label, expected in zip(
                ("earning", "not_earning"), evidence[point["id"]], strict=True
            ):
                response = point["examples"][label]["response"]
                need(
                    all(fragment in response for fragment in expected),
                    f"{point['id']}: {label} rubric example evidence",
                )


def mutation_checks() -> None:
    original = load(ID)
    for letter, field, replacement, message in (
        ("a", "text", r"\(x-x^3/3+x^5/5+\cdots\).", "a: general term"),
        ("b", "value", "13/30", "b: exact approximation"),
        (
            "b",
            "text",
            original["parts"][1]["answer"]["text"].replace("overestimates", "underestimates"),
            "b: exact approximation",
        ),
        ("c", "text", r"The series converges conditionally at \(x=1\).", "c: absolute convergence"),
    ):
        changed = deepcopy(original)
        part_of(changed, letter)["answer"][field] = replacement
        with pytest.raises(CheckFailure, match=message):
            check(changed)

    changed = deepcopy(original)
    changed["params"]["endpoint"] = 2
    with pytest.raises(CheckFailure, match="is not written"):
        check(changed)

    changed = deepcopy(original)
    b = part_of(changed, "b")
    b["params"]["tolerance_denominator"] = 100
    b["stem"][0]["text"] = b["stem"][0]["text"].replace("{50}", "{100}")
    with pytest.raises(CheckFailure, match="positive error below the tolerance"):
        check(changed)

    changed = deepcopy(original)
    part_of(changed, "b")["stem"][0]["text"] += " Use the first omitted term."
    with pytest.raises(CheckFailure, match="no extra clues"):
        check(changed)

    changed = deepcopy(original)
    part_of(changed, "a")["rubric"][1]["kind"] = "justification"
    with pytest.raises(CheckFailure, match="frq rubric"):
        check(changed)

    for part in original["parts"]:
        for index, point in enumerate(part["rubric"]):
            for label, other in (("earning", "not_earning"), ("not_earning", "earning")):
                changed = deepcopy(original)
                examples = part_of(changed, part["part"])["rubric"][index]["examples"]
                examples[label]["response"] = examples[other]["response"] + " This is my work."
                with pytest.raises(CheckFailure, match=rf"{point['id']}: {label} rubric example"):
                    check(changed)


def records() -> dict[str, dict[str, Any]]:
    rows = check(load(ID))
    mutation_checks()
    return rows


def test_records_and_mutations() -> None:
    assert len(records()) == 3
