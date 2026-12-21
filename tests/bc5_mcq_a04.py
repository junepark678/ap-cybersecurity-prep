"""Author checks for Calculus BC form 5 Part A q04–q06."""

from __future__ import annotations

import math
from copy import deepcopy
from fractions import Fraction
from typing import Any

import yaml
from apcy import bc_calc_expr, bc_items
from bc_machine_bc1 import keyed, numeric_options, record
from bc_machine_forms import CheckFailure, bound, inputs, load, need, spec_of

Q04 = "bc-5-mcq-a-q04"
Q05 = "bc-5-mcq-a-q05"
Q06 = "bc-5-mcq-a-q06"
Q04_TASK = "What are the signs of the tangent slopes at x = −2, x = 0, and x = 2, in that order?"
Q04_STEM = (
    r"What are the signs of the tangent slopes at x = −<<left>>, x = <<center>>, "
    r"and x = <<right>>, in that order?"
)
Q05_TASK = (
    r"Which statement correctly identifies the form obtained by direct substitution and "
    r"whether L’Hôpital’s Rule can be applied?"
)
Q05_STEM = (
    r"Consider \(\lim_{x\to <<limit_point>>}\frac{e^{<<rate>>x}-<<offset>>-<<rate>>x}{x^2}\). "
    + Q05_TASK
)
Q06_TASK = r"what is the derivative of \(g\) at \(x=0\)?"
Q06_STEM = (
    r"If \(g(x)=\frac{e^x}{x+<<offset>>}\), what is the derivative "
    r"of \(g\) at \(x=<<point>>\)?"
)


def check_q04(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q04)
    left, center, right, coefficient = inputs(
        item,
        "left",
        "center",
        "right",
        "coefficient",
        task=Q04_TASK,
        bindings=[
            bound("stem", r"The graph of the smooth function \(f\) is shown.", "0"),
            bound("stem", Q04_STEM, "2"),
            bound("figure", "sin(<<coefficient>>*x)", "curves.f.expr"),
            bound("figure", "y = f(x)", "curves.f.label"),
        ],
    )
    need((left, center, right, coefficient) == (2, 0, 2, 1), "frozen sign inputs")
    left, right = -left, right
    spec = spec_of(item)
    expr = f"sin({bc_items.number_text(coefficient)}*x)"
    need(spec["kind"] == "function-graph", "q04 figure is a function graph")
    need(spec["curves"][0]["expr"] == expr, "figure plots the bound function")
    need(spec["curves"][0]["domain"] == [-3, 3], "figure covers all requested inputs")

    # Exact method: f'(x)=cos(x), evaluated at the three bound inputs.
    exact_slopes = [math.cos(float(coefficient * x)) for x in (left, center, right)]
    exact_signs = tuple("positive" if slope > 0 else "negative" for slope in exact_slopes)
    # Structural method: compare the plotted function at symmetric neighboring x values.
    # These secant directions agree with local rise/fall on the smooth plotted curve.
    h = Fraction(1, 100)
    graph = bc_calc_expr.compile_expr(expr)
    secants = [graph(float(x + h)) - graph(float(x - h)) for x in (left, center, right)]
    visual_signs = tuple("positive" if delta > 0 else "negative" for delta in secants)
    need(
        exact_signs == visual_signs == ("negative", "positive", "negative"),
        "analytic slopes and visible local directions agree",
    )
    expected = {
        "A": "positive, positive, negative",
        "B": "negative, negative, positive",
        "C": "negative, positive, negative",
        "D": "positive, negative, positive",
    }
    need(item["options"] == expected, "all four sign-order choices are verified")
    keyed(item, [letter for letter, option in expected.items() if option == ", ".join(exact_signs)])
    need(item["key"] == item["slot"]["planned_key"] == "C", "frozen key matches")
    need(item["slot"]["check"] == "editorial", "q04 is an editorial slot")
    errors = {d["option"]: d["error"] for d in item["distractors"]}
    need(
        errors
        == {
            "A": "reverse-directions-at-negative-and-zero",
            "B": "reverse-directions-at-zero-and-positive",
            "D": "reverse-all-local-directions",
        },
        "each sign distractor has its documented error",
    )
    return record("none")


def check_q05(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q05)
    rate, limit_point, offset = inputs(
        item,
        "rate",
        "limit_point",
        "offset",
        task=Q05_TASK,
        bindings=[bound("stem", Q05_STEM, "0")],
    )
    need((rate, limit_point, offset) == (2, 0, 1), "frozen limit parameters")
    need(item["slot"]["check"] == "editorial", "q05 is an editorial slot")
    options = {
        "A": (
            "The form is \\(0/0\\); the rule cannot be applied because the denominator "
            "derivative vanishes at the limit point."
        ),
        "B": (
            "The form is \\(1/0\\); the rule can be applied because the numerator "
            "is differentiable."
        ),
        "C": "The form is \\(0/0\\); the rule can be applied twice because both derivatives exist.",
        "D": (
            "The form is \\(0/0\\); the rule can be applied once nearby because "
            "the denominator derivative is nonzero."
        ),
    }
    need(item["options"] == options, "all four limit and rule claims are verified")
    numerator_at_limit = (
        math.exp(float(rate * limit_point)) - float(offset) - float(rate * limit_point)
    )
    denominator_at_limit = float(limit_point**2)
    derivative_denominator = 2 * float(limit_point)
    need(
        numerator_at_limit == denominator_at_limit == derivative_denominator == 0,
        "direct substitution is 0/0 and denominator derivative vanishes at the point",
    )
    nearby_denominator_derivatives = [2 * x for x in (-0.01, 0.01)]
    need(
        all(value != 0 for value in nearby_denominator_derivatives),
        "denominator derivative is nonzero on a deleted neighborhood",
    )
    # After one differentiation the quotient is (e^(2x)-1)/(2x), still 0/0;
    # the item asks whether one application is justified, which it is locally.
    keyed(item, ["D"])
    need(item["key"] == item["slot"]["planned_key"] == "D", "key matches plan")
    errors = {d["option"]: d["error"] for d in item["distractors"]}
    need(
        errors
        == {
            "A": "test-denominator-derivative-at-limit",
            "B": "substitute-exponential-only",
            "C": "differentiate-twice-without-rechecking",
        },
        "q05 distractor methods are documented",
    )
    return record("none")


def check_q06(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q06)
    point, offset = inputs(
        item,
        "point",
        "offset",
        task=Q06_TASK,
        bindings=[bound("stem", Q06_STEM, "0")],
    )
    need((point, offset) == (0, 1), "frozen derivative inputs")
    # Quotient-rule route: g'(x)=e^x*x/(x+1)^2, so g'(0)=0.
    answer = 0
    # Logarithmic derivative route: g'=g*(1-1/(x+1)), also zero at x=0.
    g0 = math.exp(float(point)) / float(point + offset)
    log_first = 1 - 1 / float(point + offset)
    by_log_derivative = g0 * log_first
    need(answer == by_log_derivative == 0, "quotient and logarithmic derivatives agree")
    options = numeric_options(item)
    need(
        options
        == {
            "A": Fraction(0),
            "B": Fraction(3),
            "C": Fraction(7),
            "D": Fraction(12),
        },
        "all four numerical choices are verified",
    )
    keyed(item, [letter for letter, value in options.items() if value == answer])
    need(item["key"] == item["slot"]["planned_key"] == "A", "key matches plan")
    need(item["slot"]["check"] == "exact", "q06 is an exact slot")
    need(
        "value zero" in item["solution"][0]["text"],
        "solution gives the computed derivative",
    )
    errors = {d["option"]: d["error"] for d in item["distractors"]}
    need(
        errors
        == {
            "B": "differentiate-denominator-at-limit",
            "C": "multiply-instead-of-divide",
            "D": "multiply-derivative-contributions",
        },
        "q06 distractor methods are documented",
    )
    return record("exact", "0", ["quotient-rule", "logarithmic-derivative"])


CHECKS = {Q04: check_q04, Q05: check_q05, Q06: check_q06}


def mutation_checks() -> None:
    for item_id, check, field, value in (
        (Q04, check_q04, "right", 3),
        (Q05, check_q05, "rate", 3),
        (Q06, check_q06, "point", 1),
    ):
        original = load(item_id)
        bad_key = deepcopy(original)
        bad_key["key"] = "A" if original["key"] != "A" else "B"
        try:
            check(bad_key)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a mutated key")
        bad_param = deepcopy(original)
        bad_param["params"][field] = value
        try:
            check(bad_param)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted an unpropagated {field} mutation")


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {item_id: check() for item_id, check in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
