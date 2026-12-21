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
TASK13 = "Give the alternating-series error bound to the nearest thousandth."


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
    arg, count, omitted = inputs(
        item,
        "argument",
        "term_count",
        "omitted_index",
        task=TASK13,
        bindings=[
            bound(
                "stem",
                (
                    r"For \(\arctan(<<argument>>)\), use the first \(<<term_count>>\) terms "
                    r"of its alternating power series. The first omitted term is "
                    r"\(-x^<<omitted_index>>/<<omitted_index>>\); its magnitude is "
                    r"\(x^<<omitted_index>>/<<omitted_index>>\). Give the alternating-series "
                    "error bound to the nearest thousandth."
                ),
                "0",
            ),
            bound("path", "<<argument>>^<<omitted_index>>/<<omitted_index>>"),
        ],
    )
    need(
        (arg, count, omitted) == (Fraction(9, 10), 3, 7),
        "frozen alternating-series inputs",
    )
    x, n = float(arg), int(omitted)
    value = x**n / n
    # Independent verification by bounding the alternating tail and direct partial-sum remainder.
    partial = sum((-1) ** j * x ** (2 * j + 1) / (2 * j + 1) for j in range(int(count)))
    actual_error = abs(math.atan(x) - partial)
    need(
        actual_error <= value and value - actual_error < x ** (n + 2) / (n + 2),
        "alternating remainder is bounded by first omitted term",
    )
    need(
        rounded_text(value) == "0.068" and abs(value - 0.0685) > 0.0001,
        "stable thousandth rounding",
    )
    opts = item["options"]
    need(
        opts["A"] == r"\(0.068\)"
        and opts["B"] == r"\(0.118\)"
        and opts["C"] == r"\(0.159\)"
        and opts["D"] == r"\(0.478\)",
        "every numeric distractor",
    )
    need(item["key"] == item["slot"]["planned_key"] == "A", "frozen key")
    need(
        "first omitted term is \\(-x^7/7\\)" in item["stem"][0]["text"]
        and "alternating-series error bound" in item["stem"][0]["text"],
        "stem states the signed omitted term and requests its error bound",
    )
    need(
        [d["error"] for d in item["distractors"]]
        == ["use-last-included-term", "divide-next-power-by-term-count", "omit-denominator"],
        "distractor diagnoses",
    )
    return checked_numeric(
        item,
        value,
        x**n * (1 / n),
        ["first-omitted-term-bound", "direct-omitted-term-evaluation"],
        "A",
        {
            "B": ("use-last-included-term", x**5 / 5),
            "C": ("divide-next-power-by-term-count", x**7 / 3),
            "D": ("omit-denominator", x**7),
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
