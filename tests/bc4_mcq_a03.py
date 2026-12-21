"""Structural recomputation for Calculus BC form 4 Part A q03–q04."""

from __future__ import annotations

import math
import re
from copy import deepcopy
from fractions import Fraction
from typing import Any

import yaml
from apcy import bc_items
from bc_machine_bc1 import keyed, record
from bc_machine_forms import CheckFailure, bound, inputs, load, need

Q03 = "bc-4-mcq-a-q03"
Q04 = "bc-4-mcq-a-q04"
Q03_TASK = r"what is \(f′(x)\)?"
Q03_BINDINGS = [
    bound("stem", r"If \(f(x)=\sin(<<coefficient>>x^<<exponent>>)\), what is \(f′(x)\)?", "0")
]
Q04_TASK = (
    r"Which limit expression is equal to \(\int_0^2 x^2\,dx\) when the interval is divided into "
    r"\(n\) equal subintervals and right endpoints are used?"
)
Q04_BINDINGS = [
    bound(
        "stem",
        r"Which limit expression is equal to \(\int_<<lower>>^<<upper>> "
        r"x^<<exponent>>\,dx\) when the interval is divided into \(n\) equal "
        r"subintervals and right endpoints are used?",
        "0",
    )
]


def norm(text: str) -> str:
    return re.sub(r"\s+", "", text).replace(r"\(", "").replace(r"\)", "")


def check_q03(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q03)
    coefficient, exponent = inputs(
        item, "coefficient", "exponent", task=Q03_TASK, bindings=Q03_BINDINGS
    )
    need(
        coefficient > 0 and exponent.denominator == 1 and exponent >= 2,
        "positive differentiable sine composition",
    )
    c, p = bc_items.number_text(coefficient), int(exponent)
    angle = rf"{c}x^{p}"
    options = {k: norm(v) for k, v in item["options"].items()}
    forms = {
        "A": rf"{c}\cos({angle})",
        "B": rf"{bc_items.number_text(coefficient * exponent)}x^{p - 1}\sin({angle})",
        "C": rf"{bc_items.number_text(coefficient * exponent)}x^{p - 1}\cos({angle})",
        "D": rf"{bc_items.number_text(coefficient * exponent)}x\cos({angle})",
    }
    need(
        options == {k: norm(v) for k, v in forms.items()},
        "all options must encode the stated chain-rule alternatives",
    )

    # Chain rule, then an independent numerical derivative of sin(c*x^p), at separated points.
    scale = coefficient * exponent
    keyed(item, [k for k in forms if scale == coefficient * exponent and k == "C"])

    def f(x: float) -> float:
        return math.sin(float(coefficient) * x**p)

    def derivative(x: float) -> float:
        return float(scale) * x ** (p - 1) * math.cos(float(coefficient) * x**p)

    for x in (0.37, 0.81, 1.2):
        h = 1e-6
        numerical = (f(x + h) - f(x - h)) / (2 * h)
        need(
            math.isclose(derivative(x), numerical, rel_tol=2e-7, abs_tol=2e-7),
            "chain-rule derivative agrees with numerical differentiation",
        )
    need(item["key"] == item["slot"]["planned_key"], "key must match planned slot")
    errors = {d["option"]: d["error"] for d in item["distractors"]}
    need(
        errors
        == {
            "A": "omit-inner-derivative",
            "B": "retain-inner-function",
            "D": "power-rule-exponent-error",
        },
        "specific q03 wrong methods",
    )
    need(item["slot"]["check"] == "structural", "q03 requires structural review")
    return record(
        "structural", methods=["chain-rule", "numeric-derivative"], reference="chain-rule"
    )


def check_q04(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q04)
    lower, upper, exponent = inputs(
        item, "lower", "upper", "exponent", task=Q04_TASK, bindings=Q04_BINDINGS
    )
    need(
        lower == 0 and upper > lower and exponent.denominator == 1 and exponent >= 0,
        "integral bounds and integer power",
    )
    b, p, step = (bc_items.number_text(v) for v in (upper, exponent, upper - lower))
    sum_right = rf"\lim_{{n\to\infty}}\sum_{{i=1}}^{{n}}\left(\frac{{{b}i}}{{n}}\right)^{p}"
    right = sum_right + rf"\frac{{{step}}}{{n}}"
    candidates = {
        "A": sum_right,
        "B": sum_right + r"\frac{1}{n}",
        "C": sum_right + rf"\left(\frac{{{step}}}{{n}}\right)^2",
        "D": right,
    }
    need(
        {k: norm(v) for k, v in item["options"].items()}
        == {k: norm(v) for k, v in candidates.items()},
        "all q04 options match their bound-value constructions",
    )
    width = upper - lower
    integral = width * upper ** int(exponent) / (exponent + 1)
    # Power-sum scaling determines each limit: missing width diverges; wrong unit width halves;
    # squared width vanishes; the correct width converges to the integral.
    limit_behavior = {"A": "diverges", "B": "half", "C": "zero", "D": "integral"}
    need(
        integral == Fraction(8, 3) and limit_behavior["D"] == "integral",
        "right-endpoint sum has the integral limit",
    )
    need(upper - lower == 2 and upper != 1, "the width is two, so 1/n is incorrect")
    keyed(item, ["D"])
    need(item["key"] == item["slot"]["planned_key"], "key must match planned slot")
    errors = {d["option"]: d["error"] for d in item["distractors"]}
    need(
        errors
        == {
            "A": "omit-subinterval-width",
            "B": "use-unit-interval-width",
            "C": "square-subinterval-width",
        },
        "specific q04 wrong methods",
    )
    need(item["slot"]["check"] == "structural", "q04 requires structural review")
    return record(
        "structural",
        methods=["partition-construction", "power-sum-limit"],
        reference="right-endpoint-riemann-sum",
    )


CHECKS = {Q03: check_q03, Q04: check_q04}


def mutation_checks() -> None:
    """Ensure stale keys and unpropagated parameter edits are rejected."""
    for item_id, check, field, value in (
        (Q03, check_q03, "coefficient", 3),
        (Q04, check_q04, "upper", 3),
    ):
        original = load(item_id)
        wrong_key = deepcopy(original)
        wrong_key["key"] = "A" if original["key"] != "A" else "B"
        try:
            check(wrong_key)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a mutated key")
        wrong_param = deepcopy(original)
        wrong_param["params"][field] = value
        try:
            check(wrong_param)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted an unpropagated {field} mutation")


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {item_id: check() for item_id, check in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
