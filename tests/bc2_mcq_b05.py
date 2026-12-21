"""Recompute every option and validate the BC-2 q05–q09 calculator paths."""

from __future__ import annotations

import math
from fractions import Fraction
from itertools import count
from typing import Any

import pytest
import yaml
from apcy import bc_items
from bc_machine_bc1 import keyed, num, numeric_record, record
from bc_machine_bc1_n import compiled, option_text, path_steps, premature
from bc_machine_forms import CheckFailure, bound, inputs, load, need
from bc_machine_lib import (
    bisect,
    close,
    derivative,
    gauss_kronrod,
    romberg,
    round_half,
    rounded_text,
)
from bc_mutations import mutants

Q05_TASK = "At what time, to the nearest thousandth, does the particle first change direction?"
Q05_STEM = (
    r"A particle moves on a line with position \(s(t)=\sin t+\frac{t}{<<velocity_denominator>>}\) "
    r"for \(<<time_lower>>\le t\le <<time_upper>>\). " + Q05_TASK
)
Q05_POSITION = "sin(x)+x/<<velocity_denominator>>"
Q05_VELOCITY = "cos(x)+1/<<velocity_denominator>>"

Q06_TASK = "What is the length of the path traveled, to the nearest thousandth?"
Q06_STEM = (
    r"A particle has parametric position \(x(t)=<<x_amplitude>>\cos t\), "
    r"\(y(t)=<<y_amplitude>>\sin t\) for \(<<start>>\le t\le \frac{\pi}{<<end_denominator>>}\). "
    + Q06_TASK
)
Q06_SPEED = "sqrt((<<x_amplitude>>*sin(x))^2+(<<y_amplitude>>*cos(x))^2)"

Q07_TASK = r"What is the value of the derivative of \(f(x)/g(x)\) at \(x=<<x_value>>\)?"
Q07_STEM = (
    r"The table gives values of differentiable functions \(f\) and \(g\) and their "
    r"derivatives at \(x=<<x_value>>\). " + Q07_TASK
)

Q08_INITIAL = "A vial initially contains <<initial_amount>> milligrams of medication."
Q08_MODEL = (
    r"The amount remaining after \(t\) hours is modeled by "
    r"\(A(t)=<<initial_amount>>(<<retention>>)^t\)."
)
Q08_TASK = (
    "how many hours after the initial measurement will the amount first fall to "
    "<<threshold>> milligrams?"
)
Q08_PROMPT = f"According to this model, {Q08_TASK} Give your answer to the nearest thousandth."
Q08_TIME = "ln(<<threshold>>/<<initial_amount>>)/ln(<<retention>>)"

Q09_TASK = (
    "what is the smallest positive number of terms for which the alternating series error "
    r"estimate guarantees that the absolute error is less than \(<<error_bound>>\)?"
)
Q09_STEM = (
    r"For the series \(\sum_{n=<<first_index>>}^{\infty}"
    r"\frac{(-1)^{n+1}}{(<<denominator_scale>>n-<<denominator_shift>>)^2}\), " + Q09_TASK
)


def render(item: dict[str, Any], template: str) -> str:
    return bc_items.render_binding(template, bc_items.param_values(item))


def check_options(item: dict[str, Any], answer: str, errors: dict[str, str]) -> None:
    options = {letter: option_text(item, letter) for letter in item["options"]}
    matching = [letter for letter, value in options.items() if value == answer]
    keyed(item, matching)
    distractors = item["distractors"]
    need(
        sorted(d["option"] for d in distractors) == sorted(options.keys() - set(matching))
        and sorted(d["error"] for d in distractors) == sorted(errors),
        "each wrong option needs its own computed error",
    )
    for distractor in distractors:
        letter, error = distractor["option"], distractor["error"]
        need(options[letter] == errors[error], f"option {letter}: {error} gives {errors[error]}")


def check_reading(step: dict[str, Any], value: float, places: int) -> None:
    reading = f"{value:.{places}f}"
    need(reading in step["reads"].split(), f"{step['op']} reading should include {reading}")


def numeric(
    item: dict[str, Any],
    value: float,
    independent: float,
    methods: list[str],
    errors: dict[str, float],
    calculator_value: float,
    premature_value: float,
) -> dict[str, Any]:
    machine = numeric_record(value, independent, methods)
    check_options(item, machine["rounded"], {error: rounded_text(v) for error, v in errors.items()})
    need(close(calculator_value, value), "calculator path differs from the reference")
    need(rounded_text(calculator_value) == machine["rounded"], "calculator path gives another key")
    premature(premature_value, item)
    return machine


def check_q05(item: dict[str, Any]) -> dict[str, Any]:
    denominator, lower, upper = inputs(
        item,
        "velocity_denominator",
        "time_lower",
        "time_upper",
        task=Q05_TASK,
        bindings=[
            bound("stem", Q05_STEM),
            bound("path", Q05_POSITION),
            bound("path", Q05_VELOCITY),
        ],
    )
    lo, hi, drift = float(lower), float(upper), float(1 / denominator)
    first = math.acos(-drift)
    second = 2 * math.pi - first
    need(0 <= lo < first < math.pi < second < hi < 2 * math.pi, "both turns lie in the interval")

    def position(t: float) -> float:
        return math.sin(t) + drift * t

    def numerical_velocity(t: float) -> float:
        return derivative(position, t)

    independent = bisect(numerical_velocity, lo, math.pi)

    probe, root = path_steps(item, ["derivative", "root"])
    need(probe["expr"] == render(item, Q05_POSITION), "typed position differs")
    need(root["expr"] == render(item, Q05_VELOCITY), "typed velocity differs")
    probe_at = compiled(probe["at"])(0)
    left, right = [compiled(endpoint)(0) for endpoint in root["interval"]]
    need(left == lo and first < right <= math.pi and right <= hi, "bracket must isolate first turn")
    need(probe_at == right, "take the derivative at the right end of the bracket")
    sampled = derivative(compiled(probe["expr"]), probe_at)
    check_reading(probe, sampled, 3)
    velocity = compiled(root["expr"])
    need(velocity(left) > 0 > sampled and close(sampled, velocity(right)), "velocity sign change")
    at_zero = bisect(velocity, left, right)
    check_reading(root, at_zero, 6)
    return numeric(
        item,
        first,
        independent,
        ["inverse-cosine", "bisect-numerical-velocity"],
        {
            "used-positive-cosine-value": math.acos(drift),
            "selected-later-direction-change": second,
            "reported-interval-endpoint": hi,
        },
        at_zero,
        math.acos(-round_half(drift)),
    )


def check_q06(item: dict[str, Any]) -> dict[str, Any]:
    a, b, start, divisor = inputs(
        item,
        "x_amplitude",
        "y_amplitude",
        "start",
        "end_denominator",
        task=Q06_TASK,
        bindings=[bound("stem", Q06_STEM), bound("path", Q06_SPEED)],
    )
    lo, hi = float(start), math.pi / float(divisor)
    x_amp, y_amp = float(a), float(b)
    need(0 < a < b and lo == 0 < hi < math.pi / 2, "the path must lie on the first-quadrant arc")

    def speed(t: float) -> float:
        return math.hypot(x_amp * math.sin(t), y_amp * math.cos(t))

    length = gauss_kronrod(speed, lo, hi)
    y_end = y_amp * math.sin(hi)

    # On this arc x(y) = a sqrt(1 - (y/b)^2), with y increasing from zero.
    def graph_speed(y: float) -> float:
        dx_dy = -x_amp * y / (y_amp**2 * math.sqrt(1 - (y / y_amp) ** 2))
        return math.sqrt(1 + dx_dy**2)

    independent = romberg(graph_speed, 0, y_end)
    (step,) = path_steps(item, ["integral"])
    need(step["expr"] == render(item, Q06_SPEED), "typed speed differs")
    need(step["from"] == num(start) and step["to"] == f"pi/{num(divisor)}", "typed bounds differ")
    calc_lo, calc_hi = [compiled(step[field])(0) for field in ("from", "to")]
    typed = gauss_kronrod(compiled(step["expr"]), calc_lo, calc_hi)
    check_reading(step, typed, 6)
    return numeric(
        item,
        length,
        independent,
        ["gauss-kronrod-parametric-speed", "romberg-arc-length-in-y"],
        {
            "used-maximum-speed-constant": y_amp * (hi - lo),
            "added-component-displacements": x_amp * (1 - math.cos(hi)) + y_end,
            "added-maximum-component-speeds": (x_amp + y_amp) * (hi - lo),
        },
        typed,
        gauss_kronrod(speed, lo, round_half(hi)),
    )


def check_q07(item: dict[str, Any]) -> dict[str, Any]:
    _, fv, fp, gv, gp = inputs(
        item,
        "x_value",
        "f_value",
        "f_prime",
        "g_value",
        "g_prime",
        task=render(item, Q07_TASK),
        bindings=[
            bound("stem", Q07_STEM),
            bound("stem", "function", "1.columns.0"),
            bound("stem", "value at <<x_value>>", "1.columns.1"),
            bound("stem", "derivative at <<x_value>>", "1.columns.2"),
            bound("stem", "f", "1.rows.0.0"),
            bound("stem", "<<f_value>>", "1.rows.0.1"),
            bound("stem", "<<f_prime>>", "1.rows.0.2"),
            bound("stem", "g", "1.rows.1.0"),
            bound("stem", "<<g_value>>", "1.rows.1.1"),
            bound("stem", "<<g_prime>>", "1.rows.1.2"),
        ],
    )
    table = item["stem"][1]
    need(table["alt"] == bc_items.table_alt(table), "accessible text differs from the table")
    need(gv != 0, "quotient denominator must be nonzero")
    answer = (fp * gv - fv * gp) / gv**2

    # Use the product rule with 1/g and obtain its derivative from g(1/g) = 1.
    reciprocal = 1 / gv
    reciprocal_prime = -(gp * reciprocal) / gv
    product_form = fp * reciprocal + fv * reciprocal_prime
    need(answer == product_form, "quotient and reciprocal-product derivations disagree")
    check_options(
        item,
        num(answer),
        {
            "subtracted-derivatives-only": num((fp - gp) / gv**2),
            "omitted-f-factor": num(fp * reciprocal + reciprocal_prime),
            "added-numerator-terms": num((fp * gv + fv * gp) / gv**2),
        },
    )
    return record("exact", num(answer), ["quotient-rule", "reciprocal-product-rule"], "0")


def check_q08(item: dict[str, Any]) -> dict[str, Any]:
    initial, retention, threshold = inputs(
        item,
        "initial_amount",
        "retention",
        "threshold",
        task=render(item, Q08_TASK),
        bindings=[
            bound("stem", Q08_INITIAL),
            bound("stem", Q08_MODEL),
            bound("stem", Q08_PROMPT),
            bound("path", Q08_TIME),
        ],
    )
    need(0 < retention < 1 and 0 < threshold < initial, "the decay must cross a positive threshold")
    initial_value, base, target = float(initial), float(retention), float(threshold)
    log_ratio, log_base = math.log(float(threshold / initial)), math.log(base)
    time = log_ratio / log_base

    def difference(t: float) -> float:
        return initial_value * base**t - target

    right = 1.0
    while difference(right) > 0:
        right *= 2
    independent = bisect(difference, 0, right)
    (step,) = path_steps(item, ["evaluate"])
    need(step["expr"] == render(item, Q08_TIME), "typed logarithm ratio differs")
    typed = compiled(step["expr"])(0)
    check_reading(step, typed, 6)
    return numeric(
        item,
        time,
        independent,
        ["logarithmic-solution", "bisect-model-intersection"],
        {
            "reversed-logarithm-ratio": log_base / log_ratio,
            "used-loss-fraction-as-base": log_ratio / math.log(float(1 - retention)),
            "used-linear-decrease": float((initial - threshold) / (initial * (1 - retention))),
        },
        typed,
        round_half(log_ratio) / round_half(log_base),
    )


def check_q09(item: dict[str, Any]) -> dict[str, Any]:
    first, scale, shift, error = inputs(
        item,
        "first_index",
        "denominator_scale",
        "denominator_shift",
        "error_bound",
        task=render(item, Q09_TASK),
        bindings=[bound("stem", Q09_STEM)],
    )
    need(first == 1 and scale > 0 and scale > shift and 0 < error < 1, "decreasing term magnitudes")
    need(scale.denominator == shift.denominator == 1, "denominator must take integer values")

    # Solve scale * (N + 1) - shift > sqrt(1/error) with integer arithmetic.
    largest_insufficient_denominator = math.isqrt(int(1 / error))
    answer = max(1, (largest_insufficient_denominator + int(shift)) // int(scale))

    def magnitude(index: int) -> Fraction:
        return 1 / (scale * index - shift) ** 2

    independent = next(n for n in count(1) if magnitude(n + 1) < error)
    need(answer == independent, "strict inequality and exact term scan disagree")

    first_ratio = magnitude(2) / magnitude(1)
    check_options(
        item,
        str(answer),
        {
            "squared-omitted-magnitude": str(
                next(n for n in count(1) if magnitude(n + 1) ** 2 < error)
            ),
            "assumed-geometric-term-magnitudes": str(
                next(n for n in count(1) if magnitude(1) * first_ratio**n < error)
            ),
            "rounded-term-threshold-down": str(
                math.floor((math.sqrt(1 / error) + shift) / scale - 1)
            ),
        },
    )
    return record("exact", str(answer), ["strict-remainder-inequality", "exact-term-scan"], "0")


CHECKS = {
    f"bc-2-mcq-b-q{number:02}": check
    for number, check in enumerate((check_q05, check_q06, check_q07, check_q08, check_q09), 5)
}


def records() -> dict[str, dict[str, Any]]:
    return {item_id: check(load(item_id)) for item_id, check in CHECKS.items()}


@pytest.mark.parametrize("item_id", CHECKS)
def test_number_role_and_task_mutations(item_id: str) -> None:
    item = load(item_id)
    check = CHECKS[item_id]
    assert check(item)["result"] == "pass"
    for label, changed, _ in mutants(item, None, options=True):
        try:
            check(changed)
        except CheckFailure:
            continue
        pytest.fail(f"{item_id} accepted mutation {label}")


@pytest.mark.parametrize(
    ("number", "step", "field", "value"),
    [
        (5, 0, "at", "1"),
        (5, 0, "reads", "the velocity is 0.216"),
        (5, 1, "interval", ["4", "5"]),
        (6, 0, "to", "pi/3"),
        (8, 0, "expr", "ln(100/240)/ln(0.82)"),
    ],
)
def test_calculator_path_mutations(number: int, step: int, field: str, value: Any) -> None:
    item_id = f"bc-2-mcq-b-q{number:02}"
    changed = load(item_id)
    changed["calculator_path"][step][field] = value
    with pytest.raises(CheckFailure):
        CHECKS[item_id](changed)


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
