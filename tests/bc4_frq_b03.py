"""BC-4 FRQ B03 recomputations for a logistic model and its separated integrand."""

from __future__ import annotations

from fractions import Fraction
from math import log
from typing import Any

import pytest
import yaml
from bc_machine_bc1 import record
from bc_machine_forms import CheckFailure, _form_items, bound, load, need
from bc_machine_frq import PartConstants, part_of, values_of
from bc_machine_lib import agreement_text, gauss_kronrod, relative_gap

ID = "bc-4-frq-b-q03"
CONTEXT = (
    r"A transit agency uses a continuous model for the number \(P(t)\) of passengers who "
    r"have adopted its new commuter card, where \(t\) is the number of weeks since the "
    "agency began tracking adoption."
)
SHARED = [
    bound(
        "stem",
        r"The model satisfies \(\frac{dP}{dt}=\frac{\ln <<growth_base>>}{<<carrying_capacity>>}"
        r"P(<<carrying_capacity>>-P)\) with \(P(<<start_time>>)=<<initial_count>>\).",
    ),
]
A_ASK = "How many weeks after tracking began does the model predict that"
A_TAIL = "passengers have adopted the card? Give the exact time and show your work."
B_TAIL = (
    "Show your work and give a formula for the general antiderivative on each interval "
    "where the integrand is defined."
)
C_TASK = "At what passenger count is the predicted adoption rate greatest?"
D_TASK = (
    "Describe what the model predicts for the number of passengers who have adopted the card "
    "as time increases without bound."
)
PARTS: PartConstants = {
    "a": (
        f"{A_ASK} 600 passengers have adopted the card?",
        [
            bound("stem", f"{A_ASK} <<target_count>> {A_TAIL}"),
        ],
    ),
    "b": (
        r"Find \(\int \frac{800}{P(800-P)}\,dP\).",
        [
            bound(
                "stem",
                r"Find \(\int \frac{<<carrying_capacity>>}{P(<<carrying_capacity>>-P)}\,dP\). "
                + B_TAIL,
            ),
        ],
    ),
    "c": (C_TASK, [bound("stem", C_TASK + " Justify your answer.")]),
    "d": (D_TASK, []),
}


def _check_time(part: dict[str, Any], values: dict[str, Fraction]) -> dict[str, Any]:
    capacity, initial, target, base = (
        values[name]
        for name in ("carrying_capacity", "initial_count", "target_count", "growth_base")
    )
    need(
        0 < initial < target < capacity and base > 1 and values["start_time"] == 0,
        "a: the logistic solution needs an increasing population and an interior target",
    )

    # The odds of adoption grow by the factor base each week under the logistic model.
    odds_multiplier = (capacity - initial) / initial * target / (capacity - target)
    weeks = round(log(odds_multiplier) / log(base))
    need(weeks > 0 and base**weeks == odds_multiplier, "a: verify the exact integer week")

    # Independently integrate dt/dP directly over the positive-rate population interval.
    rate_coefficient = log(base) / float(capacity)
    integrated_time = gauss_kronrod(
        lambda p: 1 / (rate_coefficient * p * (float(capacity) - p)),
        float(initial),
        float(target),
    )
    gap = relative_gap(weeks, integrated_time)
    need(gap < 1e-12, "a: the odds calculation and time integral must agree")

    initial_ratio = (capacity - initial) / initial
    target_ratio = (capacity - target) / target
    exact = f"{weeks} week" if weeks == 1 else f"{weeks} weeks"
    result = f"the model reaches {target} passengers {exact} after tracking began."
    need(
        part["answer"] == {"text": result[0].upper() + result[1:], "value": str(weeks)},
        "a: the reference gives the recomputed elapsed time in weeks",
    )
    initial_work, model, solve = part["solution"]
    need(
        rf"\({initial}={capacity}/(1+A)\), so \(A={initial_ratio}\)" in initial_work["text"]
        and model["tex"]
        == rf"P(t)=\frac{{{capacity}}}{{1+A e^{{-(\ln {base})t}}}}="
        rf"\frac{{{capacity}}}{{1+{initial_ratio}e^{{-(\ln {base})t}}}}"
        and rf"\(P(t)={target}\) gives \({initial_ratio}e^{{-(\ln {base})t}}="
        rf"\frac{{{target_ratio.numerator}}}{{{target_ratio.denominator}}}\)"
        in solve["text"]
        and rf"\(t={weeks}\), and {result}" in solve["text"],
        "a: the solution fits the initial count and solves the right target equation",
    )
    a1, a2 = part["rubric"]
    carried_base = base**2
    need(
        a2["depends"] == {"rule": "follows", "point": "a1"}
        and carried_base == odds_multiplier
        and f"{carried_base}^t={odds_multiplier}" in a2["examples"]["earning"]["response"]
        and rf"(\ln {base})t" in a1["examples"]["earning"]["response"],
        "a: carry the example's rate coefficient only after applying both population counts",
    )
    return record(
        "exact",
        str(weeks),
        ["logistic-odds-exact-power", "reciprocal-rate-quadrature"],
        agreement_text(gap),
    )


def _check_integral(part: dict[str, Any], capacity: Fraction) -> dict[str, Any]:
    need(capacity > 0, "b: the factors must have distinct roots")
    numerator = capacity  # The canonical stem binds this to the normalization of the model.

    # Clear denominators: A(capacity-P)+BP = numerator gives the two coefficients.
    a = numerator / capacity
    b = a
    need(a * capacity == numerator and b - a == 0, "b: the decomposition must be an identity")

    # Independently differentiate the combined logarithm from the substitution
    # u=P/(capacity-P). The quotient rule gives u'=capacity/(capacity-P)^2.
    # Dividing u' by u gives capacity/[P(capacity-P)] on all three intervals,
    # including the two intervals where u is negative and ln|u| is needed.
    for population in (-capacity, capacity / 3, 2 * capacity):
        complement = capacity - population
        ratio = population / complement
        ratio_derivative = (complement + population) / complement**2
        need(
            ratio_derivative / ratio
            == numerator / (population * complement)
            == a / population + b / complement,
            "b: the differentiated log ratio and partial fractions must match the integrand",
        )
    need(a == b == 1, "b: the written antiderivative has unit logarithm coefficients")
    integrand = rf"\frac{{{numerator}}}{{P({capacity}-P)}}"
    reference = rf"\ln|P|-\ln|{capacity}-P|+C"
    need(
        part["answer"]
        == {"text": rf"\({reference}\), with an arbitrary constant on each interval."},
        "b: the reference needs the correct log sign, real domain, and integration constant",
    )
    setup, coefficients, integral, domain = part["solution"]
    need(
        setup["tex"] == rf"{integrand}=\frac{{A}}{{P}}+\frac{{B}}{{{capacity}-P}}"
        and rf"\({numerator}=A({capacity}-P)+BP\)" in coefficients["text"]
        and integral["tex"] == rf"\int{integrand}\,dP={reference}"
        and rf"\(P=0\) and \(P={capacity}\)" in domain["text"],
        "b: the solution needs a valid decomposition and an antiderivative on each interval",
    )
    b1, b2, b3, b4 = part["rubric"]
    need(
        "depends" not in b1
        and "depends" not in b2
        and b3["depends"] == {"rule": "follows", "point": "b2"}
        and b4["depends"] == {"rule": "follows", "point": "b3"},
        "b: grade setup and algebra independently, then allow carry in integration and notation",
    )
    wrong_split = rf"\frac{{1}}{{P}}-\frac{{1}}{{{capacity}-P}}"
    need(
        wrong_split in b2["examples"]["not_earning"]["response"]
        and wrong_split in b3["examples"]["earning"]["response"]
        and rf"\ln|P|+\ln|{capacity}-P|+C" in b3["examples"]["earning"]["response"]
        and rf"\ln|P/({capacity}-P)|+C" in b4["examples"]["earning"]["response"]
        and rf"\ln(P/({capacity}-P))+C" in b4["examples"]["not_earning"]["response"],
        "b: examples distinguish the sign error from valid carry and incomplete real domain",
    )
    return record("structural", reference, ["partial-fractions", "log-ratio-substitution"])


def _check_editorial(item: dict[str, Any], values: dict[str, Fraction]) -> None:
    capacity = values["carrying_capacity"]
    initial = values["initial_count"]
    factor = log(values["growth_base"]) / float(capacity)
    half = capacity / 2

    # The downward quadratic has its vertex at half capacity. Its derivative
    # is positive before that point and negative after, with a positive scale.
    need(
        factor > 0 and 0 < initial < half < capacity,
        "c/d: the solution enters the maximum-rate count",
    )
    c = part_of(item, "c")
    fastest = f"The adoption rate is greatest when {half} passengers have adopted the card."
    need(
        c["answer"] == {"text": fastest}
        and c["solution"][0]["tex"] == f"P({capacity}-P)={half**2}-(P-{half})^2"
        and rf"\(\frac{{\ln {values['growth_base']}}}{{{capacity}}}>0\)" in c["solution"][1]["text"]
        and fastest.lower() in c["solution"][1]["text"].lower()
        and "depends" not in c["rubric"][1],
        "c: show the maximum with positive scaling and give independent interpretation credit",
    )

    # The phase line points toward the upper equilibrium on the given branch.
    # The explicit solution has the same limit as base**(-t) tends to zero.
    d = part_of(item, "d")
    prefactor = (capacity - initial) / initial
    need(
        d["answer"]
        == {"text": f"The number of passengers who have adopted the card approaches {capacity}."}
        and rf"\(0\) and \({capacity}\)" in d["solution"][0]["text"]
        and rf"\(P(t)={capacity}/(1+{prefactor}e^{{-(\ln {values['growth_base']})t}})\)"
        in d["solution"][1]["text"]
        and rf"\(\lim_{{t\to\infty}}P(t)={capacity}\)" in d["solution"][1]["text"],
        "d: the stable equilibrium and explicit solution must give the same long-term count",
    )


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    need(item["id"] == ID, "unexpected item ID")
    values = values_of(item, SHARED, PARTS, base=_form_items(ID))
    need(item["stem"][0]["text"] == CONTEXT, "the model must define its count and time units")
    time = _check_time(part_of(item, "a"), values)
    integral = _check_integral(part_of(item, "b"), values["carrying_capacity"])
    _check_editorial(item, values)
    return {
        f"{ID}/a": time,
        f"{ID}/b": integral,
        f"{ID}/c": record("none"),
        f"{ID}/d": record("none"),
    }


def records() -> dict[str, dict[str, Any]]:
    return check(load(ID))


def test_current_item_recomputes() -> None:
    assert list(records()) == [f"{ID}/{letter}" for letter in PARTS]


@pytest.mark.parametrize(
    ("path", "replacement", "diagnostic"),
    [
        (("params", "growth_base"), 9, "binding"),
        (("parts", 0, "answer", "value"), "1", "a: the reference"),
        (("parts", 0, "rubric", 1, "depends", "rule"), "requires", "a: carry"),
        (("parts", 1, "answer", "text"), r"\(\ln|P|+\ln|800-P|+C\)", "b: the reference"),
        (("parts", 1, "answer", "text"), r"\(\ln(P/(800-P))+C\)", "b: the reference"),
        (("parts", 1, "answer", "text"), r"\(\ln|P|-\ln|800-P|\)", "b: the reference"),
        (("parts", 1, "rubric", 2, "depends", "rule"), "requires", "b: grade"),
        (("parts", 2, "answer", "text"), "The rate is greatest at 800 passengers.", "c: show"),
        (("parts", 3, "answer", "text"), "The count reaches 800 in finite time.", "d: the stable"),
    ],
)
def test_inconsistent_item_fails(path: tuple, replacement: Any, diagnostic: str) -> None:
    item = load(ID)
    changed = item
    for key in path[:-1]:
        changed = changed[key]
    changed[path[-1]] = replacement
    with pytest.raises(CheckFailure, match=diagnostic):
        check(item)


def test_coordinated_change_of_integrand_is_rejected() -> None:
    item = load(ID)
    part = part_of(item, "b")
    part["stem"][0]["text"] = part["stem"][0]["text"].replace("{800}", "{200}", 1)
    part["bindings"][0]["text"] = part["bindings"][0]["text"].replace(
        "{<<carrying_capacity>>}", "{<<initial_count>>}", 1
    )
    part["task"] = part["task"].replace("{800}", "{200}", 1)
    with pytest.raises(CheckFailure, match="the task is"):
        check(item)


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
