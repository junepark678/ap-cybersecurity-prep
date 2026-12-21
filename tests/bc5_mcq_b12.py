"""Independent mathematical checks for BC-5 MCQ B12–B13."""

from __future__ import annotations

import math
from copy import deepcopy
from fractions import Fraction
from typing import Any

from bc4_mcq_b10 import checked_numeric
from bc_machine_forms import CheckFailure, bound, inputs, load, need
from bc_machine_lib import rounded_text

Q12 = "bc-5-mcq-b-q12"
Q13 = "bc-5-mcq-b-q13"
TASK12 = r"What amount does the model predict at \(t=3\) days, to the nearest thousandth?"
TASK13 = (
    "From the signed separate alternating remainder bounds, find the sharpest listed "
    "absolute error bound to the nearest thousandth."
)


def check_q12(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q12)
    initial, rate, elapsed, start = inputs(
        item,
        "initial_count",
        "growth_rate",
        "elapsed_days",
        "start_time",
        task=TASK12,
        bindings=[
            bound(
                "stem",
                (
                    r"At a nutrient-recirculation plant, the dissolved nutrient amount "
                    r"\(M\), in kilograms, "
                    r"satisfies \(dM/dt=<<growth_rate>>M\). At \(t=<<start_time>>\), "
                    r"\(M=<<initial_count>>\). What amount does the model predict at "
                    r"\(t=<<elapsed_days>>\) days, to the nearest thousandth?"
                ),
                "0",
            ),
            bound("path", "<<initial_count>>*exp(<<growth_rate>>*<<elapsed_days>>)"),
        ],
    )
    need(
        (initial, rate, elapsed, start) == (240, Fraction(9, 50), 3, 0),
        "frozen continuous-amount inputs",
    )
    value = float(initial) * math.exp(float(rate * elapsed))
    # Independent route from the integrated log equation.
    log_amount = math.log(float(initial)) + float(rate * elapsed)
    second = math.exp(log_amount)
    need(
        abs(value - second) < 1e-10 and rounded_text(value) == "411.842",
        "separable solution and log-space evaluation",
    )
    need(abs(value - 411.841646924) < 1e-8, "stable rounding margin")
    return checked_numeric(
        item,
        value,
        second,
        ["separate-and-evaluate", "integrated-log-equation"],
        "C",
        {
            "A": ("report-initial-value", float(initial)),
            "B": ("linearize-exponential-growth", float(initial) * (1 + float(rate * elapsed))),
            "D": ("wrong-exponent-evaluation", float(initial) * math.exp(0.62)),
        },
    )


def _error_endpoints(x: Fraction, n: int) -> tuple[Fraction, Fraction]:
    """Enclose log(1+x) between successive partial sums, relative to the nth."""
    term = x
    total = Fraction()
    for k in range(1, n + 1):
        total += term
        term *= -x * k / (k + 1)
    lower, upper = sorted((total, total + term))
    return lower - total, upper - total


def test_alternating_error_endpoints() -> None:
    assert _error_endpoints(Fraction(1, 2), 2) == (0, Fraction(1, 24))
    assert _error_endpoints(Fraction(1, 2), 3) == (Fraction(-1, 64), 0)


def check_q13(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q13)
    base, x1, n1, x2, n2 = inputs(
        item,
        "base",
        "first_argument",
        "first_terms",
        "second_argument",
        "second_terms",
        task=TASK13,
        bindings=[
            bound(
                "stem",
                (
                    r"Approximate \(\ln(<<base>>+<<first_argument>>)-"
                    r"\ln(<<base>>+<<second_argument>>)\) with <<first_terms>> "
                    r"and <<second_terms>> nonzero Maclaurin terms, respectively. From the signed "
                    r"separate alternating remainder bounds, find the sharpest listed "
                    r"absolute error bound to the nearest thousandth."
                ),
                "0",
            ),
            bound("path", "0.55^4/4"),
        ],
    )
    need(
        (base, x1, n1, x2, n2) == (1, Fraction(51, 100), 5, Fraction(55, 100), 3),
        "frozen logarithmic inputs",
    )
    a, b = float(x1), float(x2)
    n1, n2 = int(n1), int(n2)
    r1_bound, r2_bound = a ** (n1 + 1) / (n1 + 1), b ** (n2 + 1) / (n2 + 1)
    bound_value = max(r1_bound, r2_bound)
    # Independent exact calculation using all four corners of the two intervals.
    corners = {
        u - v for u in _error_endpoints(x1, n1) for v in _error_endpoints(x2, n2)
    }
    need(
        math.isclose(float(min(corners)), -r1_bound, rel_tol=1e-14)
        and math.isclose(float(max(corners)), r2_bound, rel_tol=1e-14),
        "signed interval endpoints disagree",
    )
    p1 = sum((-1) ** (j + 1) * a**j / j for j in range(1, n1 + 1))
    p2 = sum((-1) ** (j + 1) * b**j / j for j in range(1, n2 + 1))
    signed_error = (math.log1p(a) - p1) - (math.log1p(b) - p2)
    # The two separate remainders are negative. Their difference lies in
    # [-r1_bound, r2_bound], whose largest absolute endpoint is max(r1,r2).
    need(-r1_bound <= signed_error <= r2_bound, "signed separate alternating remainder bounds")
    need(
        abs(signed_error) <= bound_value and rounded_text(bound_value) == "0.023",
        "sharp bound and rounding",
    )
    need(
        abs((math.log1p(a) - math.log1p(b)) - (p1 - p2) - signed_error) < 1e-15,
        "actual-log error sanity check",
    )
    need(abs(bound_value - 0.0228765625) < 1e-15, "exact decimal bound arithmetic")
    opts = item["options"]
    need(
        opts == {"A": r"\(0.023\)", "B": r"\(0.035\)", "C": r"\(0.055\)", "D": r"\(0.092\)"},
        "every numeric distractor",
    )
    need(item["key"] == item["slot"]["planned_key"] == "A", "frozen key")
    need(
        item["slot"]["family"] == "logarithmic"
        and item["slot"]["calculator"] == {"class": "active", "ops": ["evaluate"]},
        "frozen family and calculator evaluate slot",
    )
    need(
        [d["error"] for d in item["distractors"]]
        == [
            "omit-denominator-last-included-term",
            "use-last-included-second-term-index",
            "omit-denominator",
        ],
        "distractor diagnoses",
    )
    need(
        abs((r1_bound + r2_bound) - 0.025809277133500008) < 1e-15
        and rounded_text(r1_bound + r2_bound) == "0.026",
        "sum-of-bounds calculation sanity check",
    )
    need(rounded_text(a**n1) == "0.035", "first-series omitted-denominator distractor")
    need(
        rounded_text(b**3 / 3) == "0.055" and rounded_text(b**4) == "0.092",
        "last-included and omitted-denominator distractors",
    )
    return checked_numeric(
        item,
        bound_value,
        float(max(map(abs, corners))),
        ["signed-logarithmic-remainder-difference", "exact-partial-sum-interval-corners"],
        "A",
        {
            "B": ("omit-denominator-last-included-term", a**n1),
            "C": ("use-last-included-second-term-index", b**3 / 3),
            "D": ("omit-denominator", b**4),
        },
    )


def mutation_checks() -> None:
    for iid, fn, param, bad in [
        (Q12, check_q12, "growth_rate", 0.2),
        (Q13, check_q13, "second_argument", 0.8),
    ]:
        original = load(iid)
        changed = deepcopy(original)
        changed["params"][param] = bad
        try:
            fn(changed)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{iid} accepted changed parameter {param}")
        changed = deepcopy(original)
        changed["key"] = "B" if original["key"] != "B" else "A"
        try:
            fn(changed)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{iid} accepted changed key")


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {Q12: check_q12(), Q13: check_q13()}
