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
    "What is the smallest listed guaranteed absolute error bound "
    "rounded to the nearest thousandth?"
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


def check_q13(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q13)
    arg, count, scale, constant, base = inputs(
        item,
        "argument",
        "term_count",
        "scale",
        "constant",
        "base",
        task=TASK13,
        bindings=[
            bound(
                "stem",
                r"For \(f(x)=\ln(<<base>>+x)\), use general term "
                r"\((-1)^{k+1}x^k/k\) to approximate "
                r"\(<<scale>>f(<<argument>>)-<<constant>>\) with the first "
                r"\(<<term_count>>\) terms. What is the smallest listed guaranteed "
                r"absolute error bound rounded to the nearest thousandth?",
                "0",
            ),
            bound("path", "<<scale>>*<<argument>>^(<<term_count>>+1)/(<<term_count>>+1)"),
        ],
    )
    need(
        (arg, count, scale, constant, base) == (Fraction(51, 100), 5, 5, 2, 1),
        "frozen logarithmic inputs",
    )
    x, n, c = float(arg), int(count), float(scale)
    omitted_index = n + 1
    value = c * x**omitted_index / omitted_index
    partial = sum((-1) ** (j + 1) * x**j / j for j in range(1, n + 1))
    actual_error = c * abs(math.log1p(x) - partial)
    next_term = c * x ** (omitted_index + 1) / (omitted_index + 1)
    need(
        actual_error <= value and value - actual_error < next_term,
        "alternating logarithmic remainder bound",
    )
    need(
        rounded_text(value) == "0.015" and abs(value - 0.0155) > 0.0001,
        "stable thousandth rounding",
    )
    opts = item["options"]
    need(
        opts["A"] == r"\(0.015\)" and opts["B"] == r"\(0.035\)"
        and opts["C"] == r"\(0.088\)" and opts["D"] == r"\(0.113\)",
        "every numeric distractor",
    )
    need(item["key"] == item["slot"]["planned_key"] == "A", "frozen key")
    stem = item["stem"][0]["text"]
    need(
        "use general term" in stem and "smallest listed guaranteed absolute error bound" in stem,
        "series and task wording",
    )
    need(
        "first omitted term" not in stem and "alternating-series" not in stem,
        "stem leaves theorem step to student",
    )
    need(
        [d["error"] for d in item["distractors"]]
        == ["use-last-included-term-index", "omit-denominator", "wrong-power-and-index"],
        "distractor diagnoses",
    )
    need(
        all(float(opts[k].strip(r"\()")) > value - 0.0005 for k in ("B", "C", "D")),
        "all distractors exceed keyed rounded bound",
    )
    return checked_numeric(
        item,
        value,
        c * (x**omitted_index / omitted_index),
        ["logarithmic-maclaurin-bound", "scaled-first-omitted-term"],
        "A",
        {
            "B": ("use-last-included-term-index", c * x**n / n),
            "C": ("omit-denominator", c * x**omitted_index),
            "D": ("wrong-power-and-index", c * x**4 / 3),
        },
    )

def mutation_checks() -> None:
    for iid, fn, param, bad in [
        (Q12, check_q12, "growth_rate", 0.2),
        (Q13, check_q13, "argument", 0.8),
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
