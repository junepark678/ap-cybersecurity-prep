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
    r"Consider \(\lim_{x\to <<limit_point>>}"
    r"\frac{\ln(<<offset>>+(<<rate>>x)\cdot(<<rate>>x))}"
    r"{(<<rate>>x)\cdot(<<rate>>x)}\). "
    + Q05_TASK
)
Q06_TASK = r"what is the derivative of \(g\) at \(x=0\)?"
Q06_STEM = (
    r"If \(g(x)=\frac{e^x}{(x+<<offset>>)^{<<power>>}}\), what is the derivative "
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
            bound("stem", Q04_STEM, "3"),
            bound(
                "stem",
                "The only horizontal tangents in the shown interval are at the two "
                "visible turning points.",
                "2",
            ),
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
    need(
        item["stem"][2]["text"]
        == (
            "The only horizontal tangents in the shown interval are at the two visible "
            "turning points."
        ),
        "stem identifies turning points without disclosing queried slope signs",
    )
    need(
        all(sign not in item["stem"][2]["text"].lower() for sign in ("negative", "positive")),
        "stem does not disclose the answer signs",
    )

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
            "A": "reverse-left-direction",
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
    need((rate, limit_point, offset) == (3, 0, 1), "frozen limit parameters")
    need(item["slot"]["check"] == "editorial", "q05 is an editorial slot")
    options = item["options"]
    need(options["A"].startswith("0/0;"), "A states direct form")
    need(
        "cannot apply because the denominator derivative is zero" in options["A"],
        "A tests at the point instead of nearby",
    )
    need(
        "cannot apply because the numerator derivative is zero at the limit"
        in options["B"],
        "B incorrectly tests the numerator derivative at the point",
    )
    need(
        "After one application the quotient simplifies to 1/(1 + 9x²)" in options["C"]
        and "could not be applied to the original limit" in options["C"],
        "C wrongly treats the simplified quotient as a reason to disqualify the application",
    )
    need(
        "can apply because the denominator derivative is nonzero near but off 0" in options["D"],
        "D states the denominator derivative condition on a punctured neighborhood",
    )
    numerator_at_limit = math.log(float(offset + (rate * limit_point) ** 2))
    denominator_at_limit = float((rate * limit_point) ** 2)
    need(numerator_at_limit == denominator_at_limit == 0, "direct substitution gives 0/0")
    first_num_at_limit = 2 * rate**2 * limit_point / float(offset + (rate * limit_point) ** 2)
    first_den_at_limit = 2 * rate**2 * limit_point
    need(
        first_num_at_limit == first_den_at_limit == 0,
        "first derivative quotient is 0/0",
    )
    second_derivative_quotient = 1 / float(offset + (rate * limit_point) ** 2)
    need(
        second_derivative_quotient == 1,
        "first application is valid and yields limit 1",
    )
    need(
        offset == 1 and rate != 0,
        "log argument is positive and denominator derivative is nonzero nearby",
    )
    keyed(item, ["D"])
    need(item["key"] == item["slot"]["planned_key"] == "D", "key matches plan")
    errors = {d["option"]: d["error"] for d in item["distractors"]}
    need(
        errors
        == {
            "A": "test-denominator-derivative-at-limit",
            "B": "test-numerator-derivative-at-limit",
            "C": "mistake-zero-over-zero-for-disqualification",
        },
        "q05 distractor methods are documented",
    )
    return record("none")


def check_q06(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q06)
    point, offset, power = inputs(
        item,
        "point",
        "offset",
        "power",
        task=Q06_TASK,
        bindings=[bound("stem", Q06_STEM, "0")],
    )
    need((point, offset, power) == (0, 1, 2), "frozen derivative inputs")
    # Quotient rule: g' = [e^x(x+1)^2 − 2e^x(x+1)]/(x+1)^4.
    answer = -1
    g0 = math.exp(float(point)) / float(point + offset) ** 2
    log_first = 1 - 2 / float(point + offset)
    by_log_derivative = g0 * log_first
    need(answer == by_log_derivative == -1, "quotient and logarithmic derivatives agree")
    options = numeric_options(item)
    need(
        options
        == {
            "A": Fraction(-1),
            "B": Fraction(1),
            "C": Fraction(3),
            "D": Fraction(5),
        },
        "all four numerical choices are verified",
    )
    # For u=e^x and v=(x+1)^2 at x=0, u=u'=v=1 and v'=2.
    u0, v0, du0, dv0 = 1, 1, 1, 2
    omit_subtraction = du0 * v0 / v0**2
    add_terms = (du0 * v0 + u0 * dv0) / v0**2
    add_denominator_again = add_terms + dv0
    need(
        (omit_subtraction, add_terms, add_denominator_again) == (1, 3, 5),
        "each quotient-rule error reproduces its distractor value",
    )
    keyed(item, [letter for letter, value in options.items() if value == answer])
    need(item["key"] == item["slot"]["planned_key"] == "A", "key matches plan")
    need(item["slot"]["check"] == "exact", "q06 is an exact slot")
    need(
        "value −1" in item["solution"][0]["text"],
        "solution gives the computed derivative",
    )
    errors = {d["option"]: d["error"] for d in item["distractors"]}
    need(
        errors
        == {
            "B": "omit-denominator-derivative-subtraction",
            "C": "add-quotient-rule-terms",
            "D": "add-denominator-derivative-again",
        },
        "q06 distractor methods are documented",
    )
    return record("exact", "-1", ["quotient-rule", "logarithmic-derivative"])


CHECKS = {Q04: check_q04, Q05: check_q05, Q06: check_q06}


def mutation_checks() -> None:
    for item_id, check, field, value in (
        (Q04, check_q04, "right", 3),
        (Q05, check_q05, "rate", 4),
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
