"""Independent author check for BC-5 FRQ B02's fading-pigment model."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
from apcy import bc_frq, bc_items
from apcy.yamlio import load_yaml
from bc_machine_bc1 import record
from bc_machine_forms import CheckFailure, _form_items, load, need
from bc_machine_frq import part_of, values_of

ID = "bc-5-frq-b-q02"
BASE = _form_items(ID)
BLUEPRINT = Path("blueprints/calculus-bc/bc-5.yaml")
SHARED = [
    (
        "stem",
        "",
        (
            "Under constant illumination, fading pigment mass \\(A(t)\\) in dyed fabric changes "
            "at a rate proportional to the pigment mass present. Time \\(t\\) is in hours. "
            "Initially "
            "\\(<<initial_amount>>\\) milligrams remain; after \\(<<observed_time>>\\) hours, "
            "\\(<<observed_amount>>\\) milligrams remain."
        ),
    )
]
TASKS = {
    "a": (
        "Write a differential equation for \\(A\\), solve the initial-value problem using the "
        "observations, and verify that your solution satisfies both observations."
    ),
    "b": (
        "Use the exponential model implied by the observations to find the instantaneous rate "
        "of change of the pigment mass at twice the time of the later observation. Show how "
        "you set up the instantaneous rate, and give an exact expression with units."
    ),
    "c": (
        "Using the exponential model determined by the observations, find when the pigment mass "
        "reaches \\(<<target_amount>>\\) milligrams."
    ),
    "d": "State the units of the proportionality constant in this exponential decay model.",
}


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    need(item["id"] == ID, "item ID changed")
    plan = next(slot for slot in load_yaml(BLUEPRINT)["frq"] if slot["id"] == ID)
    problems = bc_frq.check_frq(item, plan, BASE)
    need(not problems, "; ".join(f"{p.where}: {p.measured}" for p in problems))
    shared = SHARED
    parts = {
        "a": (TASKS["a"], []),
        "b": (TASKS["b"], []),
        "c": (
            bc_items.render_binding(TASKS["c"], {"target_amount": Fraction(1536, 25)})
            + " Give an exact answer and explain why it cannot reach this pigment mass "
            + "at any other "
            "nonnegative time.",
            [("stem", "", TASKS["c"])],
        ),
        "d": (TASKS["d"], []),
    }
    values = values_of(item, shared, parts, base=BASE)
    initial, elapsed, observed = (
        values[k] for k in ("initial_amount", "observed_time", "observed_amount")
    )
    need(initial > observed > 0 and elapsed > 0, "observations must describe positive decay")
    target = values.get("target_amount")
    need(target == Fraction(1536, 25), "c: target must be 61.44 mg")
    need(target != observed, "c: target must not repeat the observed amount")
    ratio = observed / initial
    need(ratio == Fraction(4, 5), "the stable observed decay ratio changed")
    target_time = 2 * elapsed
    expected_rate_coefficient = initial * ratio**2 / elapsed
    initial_s, elapsed_s, observed_s = map(str, (initial, elapsed, observed))
    decay = rf"A(t)={initial_s}e^{{-t\ln(5/4)/{elapsed_s}}}"
    model = r"\frac{dA}{dt}=-kA"

    a, b, c, d = (part_of(item, x) for x in "abcd")
    need(
        a["answer"]["text"]
        == (
            rf"The model is \({model}\), with "
            rf"\(k=\frac{{\ln(5/4)}}{{{elapsed_s}}}\), and its solution is \({decay}\)."
        ),
        "a: equation, constant, or solution key changed",
    )
    atext = " ".join(x["text"] for x in a["solution"])
    need(
        all(
            x in atext
            for x in (
                model,
                rf"A(0)={initial_s}",
                rf"{observed_s}={initial_s}e^{{-{elapsed_s}k}}",
                rf"k=\frac{{\ln(5/4)}}{{{elapsed_s}}}",
                rf"{initial_s}e^{{-\ln(5/4)}}={initial_s}\cdot\frac45={observed_s}",
            )
        ),
        "a: solution no longer derives and verifies the model",
    )
    a3 = a["rubric"][2]
    need(
        a3["depends"] == {"rule": "follows", "point": "a2"}
        and "incorrect value from a2" in a3["earns"]
        and "both substitutions are shown" in a3["earns"]
        and "without substituting into both observations" in a3["not_earned"],
        "a3: carried k earns follow-through only when both observations are substituted",
    )
    expected_rate = (
        rf"-\frac{{{expected_rate_coefficient.numerator}\ln(5/4)}}"
        rf"{{{expected_rate_coefficient.denominator}}}"
    )
    need(
        b["answer"]["text"] == rf"\({expected_rate}\) milligrams per hour.",
        "b: exponential-rate key changed or does not match the stem-derived exact value",
    )
    btext = " ".join(x["text"] for x in b["solution"])
    need(
        r"A'(t)=-\frac{\ln(5/4)}{3}120e^{-t\ln(5/4)/3}" in btext
        and rf"t={target_time}" in btext
        and expected_rate in btext,
        "b: exponential derivative calculation changed",
    )
    b1, b2 = b["rubric"]
    need(
        b1["kind"] == "setup"
        and "Sets up the instantaneous rate" in b1["earns"]
        and "twice the time of the later observation" in b1["earns"]
        and "proportional-rate equation" in b1["earns"]
        and b2["kind"] == "answer"
        and expected_rate in b2["earns"]
        and "units" in b2["earns"]
        and "depends" not in b2,
        "b: derivative setup and exact rate criteria must independently match the target",
    )
    need(
        "exponential model implied by the observations" in b["task"]
        and "twice the time of the later observation" in b["task"]
        and "Show how you set up the instantaneous rate" in b["task"]
        and "average rate" not in b["task"],
        "b: prompt must use the fitted exponential model at a new time",
    )
    need(
        c["answer"]
        == {
            "text": r"The pigment mass reaches \(61.44\) milligrams at \(t=9\) hours.",
            "value": "9",
        },
        "c: target time key changed",
    )
    ctext = " ".join(x["text"] for x in c["solution"])
    need(
        rf"61.44={initial_s}e^{{-t\ln(5/4)/{elapsed_s}}}" in ctext
        and "strictly decreasing" in ctext
        and "t=9" in ctext,
        "c: solve and uniqueness justification changed",
    )
    c1, c2 = c["rubric"][:2]
    need(
        "successive decay ratios" in c1["earns"]
        and "citing the given observation" not in c1["earns"]
        and c2["depends"] == {"rule": "follows", "point": "c1"}
        and "solving that equation correctly and consistently" in c2["earns"]
        and "t=9" in c2["examples"]["earning"]["response"],
        "c: independent target, ratio method, and algebra follow-through must earn credit",
    )
    need(
        d["answer"]["text"] == "The units of \\(k\\) are inverse hours, or hours\\(^{-1}\\).",
        "d: dimensional key changed",
    )
    need(
        "equation" not in d["task"] and "-kA" not in d["task"],
        "d: prompt must not display the model equation",
    )
    dtext = " ".join(x["text"] for x in d["solution"])
    need(
        "milligrams per hour" in dtext and "inverse hours" in dtext,
        "d: dimensional explanation changed",
    )

    # The prescribed ratios are computed independently from the fitted exponential and its
    # observation equation; the exact checks have two distinct derivations.
    need(initial * ratio == observed, "direct observed-ratio calculation failed")
    need(
        initial * Fraction(1, 1) / Fraction(initial, observed) == observed,
        "reciprocal-factor calculation failed",
    )
    return {
        f"{ID}/a": record(
            "structural", "A(t)=A₀e⁻ᵏᵗ; k=ln(A₀/A₁)/t₁", ["separable-ivp", "observation-ratio"], "0"
        ),
        f"{ID}/b": record(
            "structural",
            f"A'({target_time})={expected_rate} mg/hour",
            ["exponential-model", "instantaneous-rate"],
            "0",
        ),
        f"{ID}/c": record(
            "exact", "9", ["solve-log-equation", "invert-observation-ratio"], "0"
        ),
        f"{ID}/d": record("none"),
    }


def records() -> dict[str, dict[str, Any]]:
    return check(load(ID))


def test_current_item_recomputes() -> None:
    assert set(records()) == {f"{ID}/{x}" for x in "abcd"}


@pytest.mark.parametrize(
    ("path", "value"),
    [("initial_amount", 121), ("observed_time", 4), ("observed_amount", 95), ("target_amount", 96)],
)
def test_changed_parameters_are_rejected(path: str, value: int) -> None:
    item = load(ID)
    item["params"][path] = value
    with pytest.raises(CheckFailure):
        check(item)


def test_changed_key_is_rejected() -> None:
    item = load(ID)
    part_of(item, "c")["answer"]["value"] = "4"
    with pytest.raises(CheckFailure):
        check(item)


def test_exponential_rate_criteria_are_independent() -> None:
    item = load(ID)
    part_of(item, "b")["rubric"][1]["depends"] = {"rule": "follows", "point": "b1"}
    with pytest.raises(CheckFailure, match="derivative setup and exact rate criteria"):
        check(item)


def test_former_incorrect_rate_coefficient_is_rejected() -> None:
    item = load(ID)
    part_of(item, "b")["answer"]["text"] = r"\(-\frac{16\ln(5/4)}{15}\) milligrams per hour."
    with pytest.raises(CheckFailure, match="stem-derived exact value"):
        check(item)
