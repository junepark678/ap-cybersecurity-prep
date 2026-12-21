"""Exact and editorial checks for Calculus BC form 5 Part A q21."""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from bc_machine_bc1 import keyed, record
from bc_machine_forms import bound, inputs, load, need

Q21 = "bc-5-mcq-a-q21"


def check(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q21)
    (slope,) = inputs(
        item,
        "line_slope",
        task=r"What is the area of the region enclosed by the curves \(y=6x\) and \(y=x\cdot x\)?",
        bindings=[
            bound(
                "stem",
                r"What is the area of the region enclosed by the curves \(y=<<line_slope>>x\) "
                r"and \(y=x\cdot x\)?",
                "0",
            )
        ],
    )
    need(slope == 6, "frozen line slope")
    right = slope
    area = Fraction(slope * right**2, 2) - Fraction(right**3, 3)
    midpoint_gap = Fraction(slope * (right / 2)) - Fraction((right / 2) ** 2)
    wrong_results = {
        "A": area / 3,
        "B": Fraction(right, 2) * midpoint_gap,
        "C": area - 1,
    }
    need(
        (right, area, wrong_results) == (6, 36, {"A": 12, "B": 27, "C": 35}),
        "correct integral and each reproducible distractor calculation",
    )
    expected = {"A": r"\(12\)", "B": r"\(27\)", "C": r"\(35\)", "D": r"\(36\)"}
    need(item["options"] == expected, "all four choices in frozen natural numeric order")
    keyed(item, [option for option, value in expected.items() if Fraction(value[2:-2]) == area])
    need(item["key"] == item["slot"]["planned_key"] == "D", "key and frozen plan")
    need(
        "x=0 and x=6" in item["solution"][0]["text"] and "=36" in item["solution"][0]["text"],
        "rationale computes exact enclosed area",
    )
    distractors = {d["option"]: d for d in item["distractors"]}
    need(
        {option: distractors[option]["error"] for option in ("A", "B", "C")}
        == {
            "A": "divide-integral-by-three",
            "B": "triangular-approximation",
            "C": "arithmetic-evaluation",
        },
        "distractor errors",
    )
    need(
        {option: distractors[option]["note"] for option in ("A", "B", "C")}
        == {
            "A": r"Divides the correct integral value by 3 a second time, giving \(36/3=12\).",
            "B": r"Uses the midpoint gap \(6(3)-3^2=9\) as the height "
            r"across the full width, then takes a triangular area: \((6)(9)/2=27\).",
            "C": r"Evaluates the antiderivative endpoint terms as \(108-73=35\), "
            r"making a one-unit subtraction error in \(108-72\).",
        },
        "each distractor explanation matches its arithmetic",
    )
    return record("exact", "36", ["integrate-upper-minus-lower", "geometric-parabola-segment"])


def records() -> dict[str, dict[str, Any]]:
    return {Q21: check()}
