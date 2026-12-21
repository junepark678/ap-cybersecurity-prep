"""Bound-input author checks for Calculus BC form 4 Part A q22–q24."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from typing import Any

import yaml
from apcy.bc_items import table_alt
from bc_machine_bc1 import keyed, num, numeric_options, record
from bc_machine_forms import CheckFailure, bound, inputs, load, need

Q22, Q23, Q24 = (f"bc-4-mcq-a-q{number}" for number in (22, 23, 24))
Q22_TASK = r"What is the value of \(\int_{2}^{3} 6x f(x^{2}+1)\,dx\)?"
Q22_ROWS = (
    ("lower_x", "f_at_lower_x"),
    ("upper_x", "f_at_upper_x"),
    ("lower_u", "f_at_lower_u"),
    ("upper_u", "f_at_upper_u"),
)
Q22_BINDINGS = [
    bound(
        "stem",
        r"The table gives selected values of an antiderivative \(F\) "
        r"of the continuous function \(f\).",
        "0",
    ),
    bound("stem", r"\(u\)", "1.columns.0"),
    bound("stem", r"\(F(u)\)", "1.columns.1"),
    *[
        bound("stem", rf"\(<<{name}>>\)", f"1.rows.{row}.{column}")
        for row, names in enumerate(Q22_ROWS)
        for column, name in enumerate(names)
    ],
    bound(
        "stem",
        r"What is the value of \(\int_{<<lower_x>>}^{<<upper_x>>} "
        r"<<scale>>x f(x^{<<power>>}+<<shift>>)\,dx\)?",
        "2",
    ),
]
Q23_SUM = r"\sum_{n=<<first_index>>}^{\infty}"
Q23_TASK = r"Which statement about \(\sum_{n=1}^{\infty}(a_n-b_n)\) is true?"
Q23_BINDINGS = [
    bound(
        "stem",
        rf"The series \({Q23_SUM}(a_n+b_n)\) converges absolutely, "
        rf"and the series \({Q23_SUM}a_n\) converges conditionally.",
        "0",
    ),
    bound("stem", rf"Which statement about \({Q23_SUM}(a_n-b_n)\) is true?", "1"),
]
Q24_TASK = r"How does \(L(x)\) compare with \(f(x)\) for \(x\) in \(I\) with \(x\ne 1\)?"
Q24_BINDINGS = [
    bound(
        "stem",
        r"The derivative of a twice differentiable function \(f\) is positive and strictly "
        r"decreasing on an open interval \(I\) containing \(x=<<center>>\). Let \(L\) be "
        r"the linearization of \(f\) at \(x=<<center>>\).",
        "0",
    ),
    bound("stem", Q24_TASK.replace(r"\ne 1", r"\ne <<center>>"), "1"),
]


def check_q22(item: dict[str, Any] | None = None) -> dict[str, Any]:
    if item is None:
        item = load(Q22)
    (lower_x, lower_f, upper_x, upper_f, lower_u, start_f, upper_u, end_f, scale, power, shift) = (
        inputs(
            item,
            *(name for row in Q22_ROWS for name in row),
            "scale",
            "power",
            "shift",
            task=Q22_TASK,
            bindings=Q22_BINDINGS,
        )
    )
    table = item["stem"][1]
    need(len(table["rows"]) == 4 and table["alt"] == table_alt(table), "four accessible table rows")
    need(power == 2 and 0 < lower_x < upper_x < lower_u < upper_u, "quadratic substitution")

    # Substitute u=x²+shift, then look up the transformed bounds in the table.
    by_argument = {lower_x: lower_f, upper_x: upper_f, lower_u: start_f, upper_u: end_f}
    transformed_bounds = (lower_x**2 + shift, upper_x**2 + shift)
    need(transformed_bounds == (lower_u, upper_u), "both transformed limits are in the table")
    start, end = (by_argument[u] for u in transformed_bounds)
    factor = scale / power
    substitution = factor * (end - start)

    # The chain rule makes the integral depend only on F at the two mapped endpoints.
    # Replace F on this interval by an affine function with the same endpoints.
    # Its derivative is constant, so integrate the remaining factor x in the original variable.
    secant = (end_f - start_f) / (upper_u - lower_u)
    by_affine_model = secant * (scale * upper_x**2 / 2 - scale * lower_x**2 / 2)
    need(substitution == by_affine_model, "substitution and original-variable integration agree")

    options = numeric_options(item)
    keyed(item, [letter for letter, value in options.items() if value == substitution])
    need(item["key"] == item["slot"]["planned_key"] == "A", "frozen q22 key")
    need(item["slot"]["check"] == "exact", "the slot requires an exact record")
    errors = {
        "B": ("omit-substitution-scale", end - start),
        "C": ("keep-original-bounds", factor * (upper_f - lower_f)),
        "D": ("use-only-upper-endpoint", factor * end),
    }
    need(
        len(item["distractors"]) == 3
        and {d["option"]: (d["error"], options[d["option"]]) for d in item["distractors"]}
        == errors,
        f"recompute every distractor: {errors}",
    )
    return record(
        "exact",
        num(substitution),
        ["substitution-and-antiderivative-table", "chain-rule-and-affine-antiderivative-check"],
        "0",
    )


def editorial(
    item: dict[str, Any], matches: list[str], planned_key: str, errors: dict[str, str]
) -> dict[str, Any]:
    keyed(item, matches)
    need(item["key"] == item["slot"]["planned_key"] == planned_key, "frozen planned key")
    need(item["slot"]["check"] == "editorial", "the slot requires editorial review")
    need(
        len(item["distractors"]) == 3
        and {d["option"]: d["error"] for d in item["distractors"]} == errors,
        "each false claim has its intended error",
    )
    return record("none")


def check_q23(item: dict[str, Any] | None = None) -> dict[str, Any]:
    if item is None:
        item = load(Q23)
    (first_index,) = inputs(item, "first_index", task=Q23_TASK, bindings=Q23_BINDINGS)
    need(first_index == 1, "the three series start at the same positive index")
    need(
        item["options"]
        == {
            "A": "It converges absolutely, because absolute convergence is preserved when a sum "
            "of terms is replaced by their difference.",
            "B": "It converges conditionally, because it is the difference of a conditionally "
            "convergent series and an absolutely convergent series.",
            "C": "It diverges, because subtracting the terms can remove the cancellation "
            "that gives conditional convergence.",
            "D": "It converges, but deciding whether it converges absolutely requires knowing the "
            "individual terms.",
        },
        "the four claims are exactly those reviewed",
    )

    # Express the target D=a-b using the convergent series A=a and S=a+b.
    # The coefficient of b fixes the multiplier of S. Linearity gives convergence,
    # ruling out choice C. If D converged absolutely, so would D+S=2A, ruling out choice A.
    sum_form, difference_form = (1, 1), (1, -1)
    sum_multiplier = Fraction(difference_form[1], sum_form[1])
    conditional_multiplier = difference_form[0] - sum_multiplier * sum_form[0]
    need(
        (conditional_multiplier + sum_multiplier, sum_multiplier) == difference_form,
        "D is a linear combination of the two convergent series",
    )
    reverse_form = tuple(d + s for d, s in zip(difference_form, sum_form, strict=True))
    need(reverse_form == (conditional_multiplier, 0), "D+S isolates the conditional series")

    # Direct lower bound: |D|>=|conditional_multiplier|*|A|-|sum_multiplier|*|S|.
    # Its partial sums tend to infinity. This decides the classification without seeing
    # individual terms (D). The permitted example b=-a also refutes A's cancellation claim.
    need(
        conditional_multiplier != 0 and sum_multiplier == -1,
        "the divergent absolute sum has a nonzero multiplier and the correction is summable",
    )
    cancellation = (1, -1)
    need(
        sum(s * b for s, b in zip(sum_form, cancellation, strict=True)) == 0
        and sum(d * b for d, b in zip(difference_form, cancellation, strict=True)) == 2,
        "b=-a gives an absolutely convergent sum and a conditionally convergent difference",
    )
    return editorial(
        item,
        ["B"],
        "B",
        {
            "A": "ignore-cancellation-within-terms",
            "C": "assume-subtraction-destroys-convergence",
            "D": "stop-after-proving-convergence",
        },
    )


def check_q24(item: dict[str, Any] | None = None) -> dict[str, Any]:
    if item is None:
        item = load(Q24)
    (center,) = inputs(item, "center", task=Q24_TASK, bindings=Q24_BINDINGS)
    need(
        item["options"]
        == {
            "A": r"\(L(x)<f(x)\) throughout, because \(f\) is increasing on \(I\).",
            "B": r"\(L(x)=f(x)\) throughout, because the two functions have the same slope "
            "at the point of tangency.",
            "C": r"\(L(x)>f(x)\) throughout, because \(f\) has a strictly decreasing "
            r"derivative on \(I\).",
            "D": r"\(L(x)>f(x)\) to the right and \(L(x)<f(x)\) to the left, because the "
            "displacement changes sign.",
        },
        "the four comparisons and their reasons are exactly those reviewed",
    )

    # The decreasing derivative puts the secant slope above the tangent slope on the left
    # and below it on the right. Multiply the sign of that gap by the displacement's sign.
    signed_directions = (-1, 1)
    secant_minus_tangent = (1, -1)
    tangent_above = tuple(
        gap * direction < 0
        for gap, direction in zip(secant_minus_tangent, signed_directions, strict=True)
    )

    # Independently integrate f'(center)-f'(t). On the left the integrand is negative but
    # the integration limits are reversed. On the right the integrand and orientation are positive.
    integrand_signs = (-1, 1)
    integral_signs = tuple(
        sign * direction for sign, direction in zip(integrand_signs, signed_directions, strict=True)
    )
    need(
        tangent_above == tuple(sign > 0 for sign in integral_signs),
        "both the secant comparison and the integrated slope gap give strict overestimates",
    )

    # Exact counterexample to each wrong comparison: f(x)=2(x-center)-(x-center)²/2
    # is increasing with strictly decreasing derivative for |x-center|<1.
    example_signs = []
    for direction in signed_directions:
        x = center + Fraction(direction, 2)
        displacement = x - center
        line = 2 * displacement
        function = line - displacement**2 / 2
        example_signs.append((line > function) - (line < function))
    need(tuple(example_signs) == integral_signs, "the example refutes each wrong comparison")
    option_signs = {"A": (-1, -1), "B": (0, 0), "C": (1, 1), "D": (-1, 1)}
    return editorial(
        item,
        [letter for letter, signs in option_signs.items() if signs == integral_signs],
        "C",
        {
            "A": "use-increase-instead-of-concavity",
            "B": "confuse-tangent-contact-with-local-equality",
            "D": "track-displacement-without-slope-change",
        },
    )


CHECKS = {Q22: check_q22, Q23: check_q23, Q24: check_q24}


def mutation_checks() -> None:
    for item_id, parameter in ((Q22, "scale"), (Q23, "first_index"), (Q24, "center")):
        check = CHECKS[item_id]
        original = load(item_id)
        for field, name, value in (
            ("params", parameter, original["params"][parameter] + 1),
            *(("options", letter, "Changed claim") for letter in original["options"]),
            ("key", "", next(d["option"] for d in original["distractors"])),
        ):
            changed = deepcopy(original)
            if name:
                changed[field][name] = value
            else:
                changed[field] = value
            try:
                check(changed)
            except CheckFailure:
                pass
            else:
                raise AssertionError(f"{item_id} accepted a mutation to {field} {name}")

    # Propagate the mutation all the way to the table and its description. Valid bindings
    # alone cannot catch the stale answers, so this must reach the recomputation.
    changed = load(Q22)
    changed["params"]["f_at_upper_u"] = 4
    table = changed["stem"][1]
    table["rows"][3][1] = r"\(4\)"
    table["alt"] = table_alt(table)
    try:
        check_q22(changed)
    except CheckFailure as error:
        need("the keyed option" in str(error), "propagated table mutation reaches key computation")
    else:
        raise AssertionError(f"{Q22} accepted a stale key after a table mutation")


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {item_id: check() for item_id, check in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
