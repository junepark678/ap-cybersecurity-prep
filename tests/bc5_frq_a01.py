"""Recompute BC-5 FRQ A01 from its rate table and temperature model."""

from __future__ import annotations

from copy import deepcopy
from decimal import Decimal
from fractions import Fraction
from math import ceil, cos, floor, pi, sin
from pathlib import Path
from typing import Any

import pytest
from apcy import bc_calc_expr, bc_frq
from apcy.yamlio import load_yaml
from bc_machine_bc1 import num, numeric_record, record
from bc_machine_forms import CheckFailure, _form_items, bound, load, need
from bc_machine_frq import part_of, values_of
from bc_machine_lib import (
    bisect,
    derivative,
    gauss_kronrod,
    newton,
    romberg,
    rounded_text,
    rounds_stably,
    truncated_text,
)

ID = "bc-5-frq-a-q01"
BASE = _form_items(ID)
TIME_NAMES = ("start", "time_b", "time_c", "time_d", "end")
RATE_NAMES = ("rate_a", "rate_b", "rate_c", "rate_d", "rate_e")
MODEL = "<<amplitude>>*sin(<<frequency>>*x)-<<offset>>-<<drift>>*x"
SHARED = [
    bound(
        "stem",
        r"At \(t = <<start>>\), the temperature is \(<<initial>>\) degrees Celsius.",
        "0",
    ),
    bound("stem", "Time (minutes)", "1.columns.0"),
    *(bound("stem", rf"\(<<{name}>>\)", f"1.columns.{i}") for i, name in enumerate(TIME_NAMES, 1)),
    bound("stem", "Rate (degrees Celsius per minute)", "1.rows.0.0"),
    *(bound("stem", rf"\(<<{name}>>\)", f"1.rows.0.{i}") for i, name in enumerate(RATE_NAMES, 1)),
    bound(
        "stem",
        r"The trial runs over \(<<start>> \le t \le <<end>>\). The function "
        r"\(r(t) = <<amplitude>>\sin(<<frequency>>t) - <<offset>> - <<drift>>t\) models \(T'(t)\), "
        "the rate of change of the kiln temperature in degrees Celsius per minute.",
        "2",
    ),
]
PARTS = {
    "a": (
        "By how much does the left-endpoint estimate exceed the right-endpoint estimate of the net "
        "change in kiln temperature over the entire trial?",
        [],
    ),
    "b": (
        r"Use the model to find the kiln temperature at \(t = 10\).",
        [
            bound("stem", r"Use the model to find the kiln temperature at \(t = <<at_temp>>\)."),
            bound("path", MODEL),
        ],
    ),
    "c": (
        "Find the global maximum and global minimum kiln temperatures on the full trial interval.",
        [bound("path", MODEL)],
    ),
    "d": (
        r"Find the instantaneous rate of change of \(r\) at \(t = 7\) minus the average rate of "
        r"change of \(r\) over \([3,10]\).",
        [
            bound(
                "stem",
                r"Find the instantaneous rate of change of \(r\) at \(t = <<at_slope>>\) minus "
                r"the average rate of change of \(r\) over \([<<secant_start>>,<<secant_end>>]\).",
            ),
            bound("path", MODEL),
        ],
    ),
}


def check_table(part: dict[str, Any], values: dict[str, Fraction]) -> dict[str, Any]:
    times = [values[name] for name in TIME_NAMES]
    rates = [values[name] for name in RATE_NAMES]
    need(all(right > left for left, right in zip(times, times[1:])), "table times must increase")
    segments = list(zip(times[:-1], times[1:], rates[:-1], rates[1:], strict=True))
    trapezoids = sum((right - left) * (a + b) / 2 for left, right, a, b in segments)
    # Integrate each interpolating line m*t + k using its exact antiderivative.
    integrated = Fraction(0)
    for left, right, a, b in segments:
        m = (b - a) / (right - left)
        k = a - m * left
        integrated += m * (right**2 - left**2) / 2 + k * (right - left)
    need(trapezoids == integrated, "the exact linear-rate calculations disagree")

    left_sum = sum((right - left) * a for left, right, a, _ in segments)
    right_sum = sum((right - left) * b for left, right, _, b in segments)
    reference = num(left_sum - right_sum)
    need(
        part["answer"]
        == {
            "value": reference,
            "text": (
                "The left-endpoint estimate exceeds the right-endpoint estimate by "
                rf"\({reference}\) degrees Celsius."
            ),
        },
        "a: incorrect exact difference of endpoint estimates",
    )
    procedure, answer = part["rubric"]
    left_sum = sum((right - left) * a for left, right, a, _ in segments)
    grouped = sum((right - left) * (a - b) for left, right, a, b in segments)
    grouped_response = r"\(2(-1.8-2.5)+3(2.5-4.1)+4(4.1-(-4.1))+5(-4.1-(-10.9))=53.4\)"
    need(
        left_sum != right_sum
        and right_sum != integrated
        and grouped == left_sum - right_sum
        and num(grouped) == reference
        and (
            (
                f"={num(left_sum)}" in procedure["examples"]["earning"]["response"]
                and f"={num(right_sum)}" in procedure["examples"]["earning"]["response"]
                and f"={reference}" in procedure["examples"]["earning"]["response"]
            )
            or grouped_response in procedure["examples"]["earning"]["response"]
        )
        and "incorrect grouped difference" in procedure["not_earned"]
        and "=54.4" in procedure["examples"]["not_earning"]["response"]
        and num(right_sum) in answer["examples"]["earning"]["response"]
        and "53.4" in answer["examples"]["earning"]["response"]
        and "-53.4" in answer["examples"]["not_earning"]["response"],
        "a: rubric examples must distinguish both endpoint sums and subtraction order",
    )
    return record("exact", reference, ["left-and-right-endpoint-sums", "exact-difference"], "0")


def check_decimal(
    part: dict[str, Any], result: dict[str, Any], units: str, premature: str | None
) -> None:
    rounded, truncated = result["rounded"], result["truncated"]
    point = part["rubric"][1]
    response = point["examples"]["earning"]["response"]
    need(
        part["answer"]["value"] == rounded
        and f"{rounded}\\) {units}" in part["answer"]["text"]
        and point["units"] == units
        and f"{rounded}\\) {units}" in response,
        f"{part['part']}: incorrect answer, scoring example or units",
    )
    need(
        point["rounding"]
        == {
            "accepted": list(dict.fromkeys([rounded, truncated])),
            "premature": premature,
        },
        f"{part['part']}: incorrect accepted precision or premature result",
    )


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    need(item["id"] == ID, "wrong item id")
    plan = next(
        s for s in load_yaml(Path("blueprints/calculus-bc/bc-5.yaml"))["frq"] if s["id"] == ID
    )
    problems = bc_frq.check_frq(item, plan, BASE)
    need(not problems, "; ".join(f"{p.where}: {p.measured}" for p in problems))
    values = values_of(item, SHARED, PARTS, base=BASE)
    a, b, c, d = (part_of(item, letter) for letter in "abcd")
    result_a = check_table(a, values)

    lo, hi, initial, amp, freq, offset, drift = (
        float(values[key])
        for key in ("start", "end", "initial", "amplitude", "frequency", "offset", "drift")
    )

    def rate(t: float) -> float:
        return amp * sin(freq * t) - offset - drift * t

    def slope(t: float) -> float:
        return amp * freq * cos(freq * t) - drift

    def primitive(t: float) -> float:
        return -amp * cos(freq * t) / freq - offset * t - drift * t**2 / 2

    expr = f"{num(values['amplitude'])}*sin({num(values['frequency'])}*x)"
    expr += f"-{num(values['offset'])}-{num(values['drift'])}*x"
    for part in (b, c, d):
        need(
            all(step["expr"] == expr for step in part["calculator_path"]),
            f"{part['part']}: typed calculator model differs from the bound rate",
        )
    typed = bc_calc_expr.compile_expr(expr)

    def temperature(t: float) -> float:
        return initial + primitive(t) - primitive(lo)

    # Part (b): use the parsed integral operation and an analytic antiderivative.
    (b_step,) = b["calculator_path"]
    at_temp = values["at_temp"]
    need(
        lo < at_temp < hi
        and (b_step["from"], b_step["to"]) == (num(values["start"]), num(at_temp)),
        "b: incorrect calculator integral bounds",
    )
    net = gauss_kronrod(typed, float(b_step["from"]), float(b_step["to"]))
    result_b = numeric_record(
        temperature(float(at_temp)), initial + net, ["antiderivative", "gauss-kronrod"]
    )
    need(
        rounded_text(initial + float(rounded_text(net))) == result_b["rounded"],
        "b: intermediate rounding changes the final result",
    )
    check_decimal(b, result_b, "degrees Celsius", premature=None)
    need(
        f"{net:.9f}" in b_step["reads"]
        and result_b["rounded"] in b_step["reads"]
        and f"{rounded_text(net)}\\)" in b["rubric"][1]["examples"]["not_earning"]["response"],
        "b: stale integral readout or wrong net-change example",
    )

    # Part (c): prove completeness using strict concavity on the first positive half-wave.
    # In the remaining negative half-wave, both the sine term and the linear terms are nonpositive.
    quarter, half_wave = pi / (2 * freq), pi / freq
    need(
        min(amp, freq, offset, drift) > 0
        and lo == 0
        and lo < quarter < half_wave < hi < 2 * half_wave
        and rate(lo) < 0 < rate(quarter)
        and rate(half_wave) < 0,
        "c: the graph no longer has the two stated interior crossings",
    )
    root_step, integral_step = c["calculator_path"]
    first = bisect(typed, lo, quarter)
    second = bisect(typed, quarter, half_wave)
    first_newton = newton(rate, slope, lo)
    second_newton = newton(rate, slope, half_wave)
    need(
        lo < first < quarter < second < half_wave
        and abs(first - first_newton) < 1e-10
        and abs(second - second_newton) < 1e-10
        and all(rounds_stably(t) for t in (first, second)),
        "c: independently computed critical times disagree or round unstably",
    )
    need(
        root_step["interval"] == [str(floor(second)), str(ceil(second))]
        and integral_step["from"] == num(values["start"])
        and abs(float(integral_step["to"]) - second) < 1e-9
        and all(
            f"{t:.10f} on [{floor(t)}, {ceil(t)}]" in root_step["reads"] for t in (first, second)
        ),
        "c: calculator intervals, root readouts or unrounded integration bound differ",
    )
    path_root = bisect(typed, *map(float, root_step["interval"]))
    need(abs(second - path_root) < 1e-10, "c: the calculator bracket gives a different zero")
    candidates = [lo, first_newton, second_newton, hi]
    changes = [romberg(typed, lo, t) for t in (first, float(integral_step["to"]), hi)]
    analytic = [temperature(t) for t in candidates]
    numeric = [initial, *(initial + change for change in changes)]
    need(
        all(abs(x - y) < 1e-9 for x, y in zip(analytic, numeric, strict=True))
        and all(rounds_stably(t) for t in analytic[1:])
        and analytic[1] < initial < analytic[2]
        and analytic[3] < analytic[1],
        "c: the full candidate comparison differs or rounds unstably",
    )
    need(
        all(f"{x:.9f}".replace("-", "−") in integral_step["reads"] for x in changes)
        and rounded_text(temperature(float(rounded_text(second)))) == rounded_text(analytic[2]),
        "c: stale integral readout or the rounded time changes the reported temperature",
    )
    # The ledger records the maximum. Verify both temperatures and both times
    # against the independently evaluated complete set of candidates.
    methods = ["newton-and-antiderivative", "bisection-and-romberg"]
    result_c = numeric_record(max(analytic), max(numeric), methods)
    minimum = numeric_record(min(analytic), min(numeric), methods)
    result_c["claim"] = {
        "kind": "threshold",
        "direction": "above",
        "value": str(sorted(analytic)[-2]),
    }
    maximum_pair = (result_c["rounded"], rounded_text(candidates[analytic.index(max(analytic))]))
    minimum_pair = (minimum["rounded"], rounded_text(candidates[analytic.index(min(analytic))]))
    c2, c3 = c["rubric"][1:]
    expected = (*maximum_pair, *minimum_pair)
    need(
        c["answer"]["value"] == maximum_pair[0]
        and all(
            all(value in field for value in expected)
            and field.index(maximum_pair[0]) < field.index(minimum_pair[0])
            for field in (c["answer"]["text"], c3["earns"])
        ),
        "c: wrong global temperatures, times or scoring criteria",
    )
    need(
        "zeros" in c2["earns"] and "endpoints" in c2["earns"] and "monotonic" in str(c2["methods"]),
        "c: require a complete set of candidates, including equivalent arguments",
    )
    prompt = " ".join(block.get("text", "") for block in c["stem"])
    need(
        "Prove that your list includes every interior critical time" in prompt
        and "Show your temperature setup" in prompt
        and "Show the setup" in c3["earns"]
        and r"T(t)=720+\int_0^t r(s)\,ds" in c3["earns"]
        and "sign-based monotonicity" in c3["earns"]
        and "other comparisons" in c3["earns"],
        "c: prompt and scoring criterion must require completeness and temperature setup",
    )
    need(
        minimum["truncated"] in c3["earns"]
        and "beyond three" in c3["earns"]
        and "first three" in c3["earns"]
        and "unrounded reference" in c3["earns"]
        and "times." in c3["earns"],
        "c: require the unrounded decimal prefix for longer answers",
    )
    example = c3["examples"]["earning"]["response"]
    need(
        all(rounded_text(t) in example for t in analytic)
        and all(f"{t:.3f}" in example for t in (first, second)),
        "c: scoring example must compare the four candidate temperatures at the correct times",
    )
    need(
        "monotonicity" in example
        and not example.lstrip().startswith(r"\(r<0\);")
        and r"r(0)<0<r(4)" in example
        and "after" not in example
        and r"T(t)=720+\int_0^t r(s)\,ds" in example
        and r"738.466\) °C" in example
        and r"7.435\) min" in example
        and r"690.348\) °C" in example
        and r"14.000\) min" in example,
        "c: earning example must show setup, comparisons, extrema and units",
    )

    # Part (d): compare analytic slopes against a numerical derivative and its average integral.
    (d_step,) = d["calculator_path"]
    left, right, at_slope = (float(values[k]) for k in ("secant_start", "secant_end", "at_slope"))
    need(
        lo <= left < at_slope < right <= hi and d_step["at"] == num(values["at_slope"]),
        "d: incorrect secant interval or calculator differentiation point",
    )
    secant = (rate(right) - rate(left)) / (right - left)
    tangent = slope(at_slope)
    secant_num = gauss_kronrod(lambda x: derivative(typed, x), left, right, tol=1e-10) / (
        right - left
    )
    tangent_num = derivative(typed, float(d_step["at"]))
    result_d = numeric_record(
        tangent - secant,
        tangent_num - secant_num,
        ["analytic-tangent-and-secant", "richardson-and-average-derivative"],
    )
    early_tangent, early_secant = (Decimal(rounded_text(x)) for x in (tangent, secant))
    premature = str(early_tangent - early_secant)
    for early in (float(early_tangent) - secant, tangent - float(early_secant)):
        need(rounded_text(early) == premature, "d: the premature rounding result has changed")
    check_decimal(d, result_d, "degrees Celsius per minute squared", premature)
    need(
        result_d["truncated"] == truncated_text(tangent_num - secant_num)
        and all(f"{x:.9f}".replace("-", "−") in d_step["reads"] for x in (tangent, secant))
        and f"{early_tangent}-({early_secant})={premature}"
        in d["rubric"][1]["examples"]["not_earning"]["response"],
        "d: stale slope readout or premature-rounding example",
    )
    return {
        f"{ID}/a": result_a,
        f"{ID}/b": result_b,
        f"{ID}/c": result_c,
        f"{ID}/d": result_d,
    }


def records() -> dict[str, dict[str, Any]]:
    return check(load(ID))


def test_records_cover_all_frozen_parts() -> None:
    result = records()
    assert set(result) == {f"{ID}/{letter}" for letter in PARTS}
    assert result[f"{ID}/a"]["kind"] == "exact"
    assert result[f"{ID}/a"]["calc_path"] == "n/a"
    for letter in "bcd":
        machine = result[f"{ID}/{letter}"]
        assert machine["kind"] == "numeric"
        assert machine["margin_ok"] is True
        assert machine["calc_path"] == "pending"


def test_rejects_changes_to_each_parameter() -> None:
    item = load(ID)
    for scope in [item, *item["parts"]]:
        for name, value in scope.get("params", {}).items():
            mutant = deepcopy(item)
            changed = mutant if scope is item else part_of(mutant, scope["part"])
            changed["params"][name] = num(Fraction(value) + 1)
            with pytest.raises(CheckFailure):
                check(mutant)


@pytest.mark.parametrize("letter", ["a", "b", "c", "d"])
def test_rejects_each_wrong_key(letter: str) -> None:
    item = load(ID)
    part = part_of(item, letter)
    old_value = part["answer"]["value"]
    wrong_value = str(Decimal(old_value) + 1)
    part["answer"]["value"] = wrong_value
    part["answer"]["text"] = part["answer"]["text"].replace(old_value, wrong_value)
    if part["slot"]["answer_form"] == "decimal-3":
        point = part["rubric"][1]
        point["rounding"]["accepted"] = [wrong_value]
        example = point["examples"]["earning"]
        example["response"] = example["response"].replace(old_value, wrong_value)
    with pytest.raises(CheckFailure, match=rf"{letter}: (incorrect|wrong)"):
        check(item)


def test_longer_decimals_use_the_reference_prefix() -> None:
    item = load(ID)
    point = part_of(item, "c")["rubric"][2]
    point["earns"] = point["earns"].replace(
        "first three", "rounded values"
    )
    with pytest.raises(CheckFailure, match="unrounded decimal prefix"):
        check(item)


def test_rejects_unqualified_opening_rate_sign() -> None:
    item = load(ID)
    example = part_of(item, "c")["rubric"][2]["examples"]["earning"]
    example["response"] = r"\(r<0\); " + example["response"]
    with pytest.raises(CheckFailure, match="earning example must show setup"):
        check(item)


def test_rejects_incorrect_minimum_even_with_correct_maximum() -> None:
    item = load(ID)
    answer = part_of(item, "c")["answer"]
    answer["text"] = answer["text"].replace("690.348", "719.303")
    with pytest.raises(CheckFailure, match="wrong global temperatures"):
        check(item)


def test_rejects_coordinated_change_to_starting_temperature() -> None:
    item = load(ID)
    item["params"]["initial"] = 721
    item["stem"][0]["text"] = item["stem"][0]["text"].replace("720", "721")
    with pytest.raises(CheckFailure, match="b: incorrect answer"):
        check(item)


@pytest.mark.parametrize(
    "letter,step,field,new_value",
    [
        ("b", 0, "to", "9"),
        ("c", 0, "interval", ["0", "14"]),
        ("c", 1, "to", "7.435"),
        ("d", 0, "at", "6"),
    ],
)
def test_rejects_wrong_calculator_inputs(
    letter: str, step: int, field: str, new_value: str | list[str]
) -> None:
    item = load(ID)
    part_of(item, letter)["calculator_path"][step][field] = new_value
    with pytest.raises(CheckFailure, match=rf"{letter}:"):
        check(item)
