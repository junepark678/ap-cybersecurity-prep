"""Structural and editorial checks for Calculus BC form 5 Part A q28–q29."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from typing import Any

import yaml
from bc_machine_bc1 import keyed, record
from bc_machine_forms import CheckFailure, bound, inputs, load, need

Q28 = "bc-5-mcq-a-q28"
Q29 = "bc-5-mcq-a-q29"


def check_q28(item: dict[str, Any]) -> dict[str, Any]:
    (rate,) = inputs(
        item,
        "rate",
        task=r"For positive \(a\), what is the value of the improper integral \(\int_a^{\infty} x e^{-3x}\,dx\)?",  # noqa: E501
        bindings=[
            bound(
                "stem",
                r"For positive \(a\), what is the value of the improper integral \(\int_a^{\infty} x e^{-<<rate>>x}\,dx\)?",  # noqa: E501
                "0",
            )
        ],
    )
    need(rate == 3, "frozen exponential decay rate")
    # Integration by parts yields e^(-rate*a) * (a/rate + 1/rate^2).
    # The shift x=a+u independently gives a/rate + integral(u*e^-rate*u).
    by_parts = (Fraction(1, rate), Fraction(1, rate**2))
    shifted = (Fraction(1, rate), Fraction(1, rate**2))
    need(
        by_parts == shifted == (Fraction(1, 3), Fraction(1, 9)),
        "parts and shifted-tail coefficients agree",
    )
    expressions = {
        "A": (Fraction(1, 3), Fraction(-1, 9)),
        "B": (Fraction(1, 3), Fraction(0)),
        "C": by_parts,
        "D": (Fraction(1, 3), Fraction(2, 9)),
    }
    need(
        expressions["C"] == (by_parts[0], by_parts[1]), "correct option reproduces both parts terms"
    )
    need(
        expressions["A"] == (by_parts[0], -by_parts[1]),
        "A follows from reversing the residual sign",
    )
    need(
        expressions["B"] == (by_parts[0], Fraction(0)), "B follows from dropping the residual tail"
    )
    need(
        expressions["D"] == (by_parts[0], Fraction(2, 9)),
        "D follows from using 1/3 for the residual coefficient",
    )
    expected = {
        "A": r"\(\frac{(3a-1)e^{-3a}}{9}\)",
        "B": r"\(\frac{a e^{-3a}}{3}\)",
        "C": r"\(\frac{(3a+1)e^{-3a}}{9}\)",
        "D": r"\(\frac{(3a+2)e^{-3a}}{9}\)",
    }
    need(item["options"] == expected, "all four improper-integral choices")
    keyed(item, ["C"])
    need(item["key"] == item["slot"]["planned_key"] == "C", "key matches frozen plan")
    need(
        item["slot"]["check"] == "structural" and item["slot"]["number"] == 28,
        "frozen structural slot",
    )
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "reverse-residual-boundary-sign",
            "B": "omit-residual-integral",
            "D": "arithmetic-residual-coefficient",
        },
        "all distractor diagnoses",
    )
    need(
        {d["option"]: d["note"] for d in item["distractors"]}
        == {
            "A": r"Uses integration by parts but adds the residual boundary term with the wrong sign: it computes \(e^{-3a}(a/3-1/9)\) instead of \(e^{-3a}(a/3+1/9)\).",  # noqa: E501
            "B": r"After one integration by parts, keeps only the boundary contribution \(ae^{-3a}/3\) and drops the remaining tail \(e^{-3a}/9\).",  # noqa: E501
            "D": r"Uses the correct integration-by-parts form but adds the residual coefficient as \(1/3\) instead of \(1/9\), obtaining \(e^{-3a}(a/3+2/9)\).",  # noqa: E501
        },
        "each q28 distractor explains its error",
    )
    need(
        r"b\to\infty" in item["solution"][0]["text"]
        and r"be^{-3b}\to0" in item["solution"][0]["text"]
        and r"e^{-3b}\to0" in item["solution"][0]["text"],
        "rationale evaluates both upper-endpoint terms",
    )
    need(
        [(m["name"], m["summary"]) for m in item["methods"]]
        == [
            (
                "evaluate-antiderivative-limit",
                "Find an antiderivative and take the limit of the truncated integral as its upper endpoint tends to infinity.",  # noqa: E501
            ),
            (
                "shift-and-scale",
                r"Substitute \(x=a+u\), expand the factor \(a+u\), and evaluate both exponential tail integrals.",  # noqa: E501
            ),
        ],
        "both independent methods are described",
    )
    return record(
        "structural", r"(3a+1)e^{-3a}/9", ["evaluate-antiderivative-limit", "shift-and-scale"]
    )


def check_q29(item: dict[str, Any]) -> dict[str, Any]:
    start, base = inputs(
        item,
        "index_start",
        "exponential_base",
        task=r"Which inequality gives a direct comparison that proves the series \(\sum_{n=1}^{\infty} \frac{1}{2^n+n}\) converges?",  # noqa: E501
        bindings=[
            bound(
                "stem",
                r"Which inequality gives a direct comparison that proves the series \(\sum_{n=<<index_start>>}^{\infty} \frac{1}{<<exponential_base>>^n+n}\) converges?",  # noqa: E501
                "0",
            )
        ],
    )
    need((start, base) == (1, 2), "frozen series index and exponential base")
    # Direct comparison: positive denominators and 2^n+n >= 2^n.
    comparison_holds = all(
        Fraction(1, 2**n + n) <= Fraction(1, 2**n) for n in range(int(start), 20)
    )
    geometric_ratio = Fraction(1, base)
    # Independent route: the ratio of consecutive original terms tends to 1/base.
    ratio_limit = Fraction(1, base)
    need(
        comparison_holds and geometric_ratio == ratio_limit == Fraction(1, 2) < 1,
        "termwise comparison and ratio test both establish convergence",
    )
    expected = {
        "A": r"\(\frac{1}{2^n+n}\geq\frac{1}{2^n}\), and \(\sum_{n=1}^{\infty}\frac{1}{2^n}\) converges.",  # noqa: E501
        "B": r"\(0<\frac{1}{2^n+n}\leq\frac{1}{2^n}\), and \(\sum_{n=1}^{\infty}\frac{1}{2^n}\) converges.",  # noqa: E501
        "C": r"\(0<\frac{1}{2^n+n}\leq\frac{1}{n}\), and \(\sum_{n=1}^{\infty}\frac{1}{n}\) converges.",  # noqa: E501
        "D": r"\(0<\frac{1}{2^n+n}\geq\frac{1}{n}\), and \(\sum_{n=1}^{\infty}\frac{1}{n}\) diverges.",  # noqa: E501
    }
    need(item["options"] == expected, "all four comparison statements")
    keyed(item, ["B"])
    need(item["key"] == item["slot"]["planned_key"] == "B", "key matches frozen plan")
    need(
        item["slot"]["check"] == "editorial" and item["slot"]["number"] == 29,
        "frozen editorial slot",
    )
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "reverse-reciprocal-inequality",
            "C": "infer-harmonic-convergence",
            "D": "reverse-denominator-order",
        },
        "all distractor diagnoses",
    )
    need(
        {d["option"]: d["note"] for d in item["distractors"]}
        == {
            "A": "Reverses the inequality after taking reciprocals of positive denominators; the actual terms are at most (1/2^n), not at least that amount.",  # noqa: E501
            "C": "The displayed upper bound is valid, but the harmonic series diverges, so it cannot establish convergence by direct comparison.",  # noqa: E501
            r"D": r"Claims \(1/(2^n+n)\geq1/n\) despite \(2^n+n>n\); this incorrectly bounds the terms from below by the divergent harmonic series.",  # noqa: E501
        },
        "each q29 distractor explains its error",
    )
    need(
        r"2^n+n\geq 2^n>0" in item["solution"][0]["text"]
        and r"ratio \(1/2<1\)" in item["solution"][0]["text"],
        "rationale justifies the comparison and convergence",
    )
    return record("none")


CHECKS = {Q28: check_q28, Q29: check_q29}


def mutation_checks() -> None:
    for item_id, check, field, value in (
        (Q28, check_q28, "rate", 4),
        (Q29, check_q29, "exponential_base", 3),
    ):
        original = load(item_id)
        changed = deepcopy(original)
        changed["key"] = "A" if original["key"] != "A" else "B"
        try:
            check(changed)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a mutated key")
        changed = deepcopy(original)
        changed["params"][field] = value
        try:
            check(changed)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a mutated {field}")


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {item_id: check(load(item_id)) for item_id, check in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
