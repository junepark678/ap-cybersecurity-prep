"""Author-side numeric records for Calculus BC form 4, Section I Part B, q07–q09."""

from __future__ import annotations

import math
from copy import deepcopy
from fractions import Fraction
from typing import Any

import yaml
from apcy.bc_items import param_values, render_binding
from bc_machine_bc1 import keyed, num, numeric_record, record
from bc_machine_bc1_n import compiled, guarded, named_options, option_text, path_steps, premature
from bc_machine_forms import CheckFailure, bound, inputs, load, need
from bc_machine_lib import close, gauss_kronrod, round_half, rounded_text, truncated_text


def read(number: int, names: tuple[str, ...], task: str, bindings: list[tuple[str, str, str]]):
    item = load(f"bc-4-mcq-b-q{number:02}")
    render_binding(
        task, param_values(item)
    )  # Verify the task template remains renderable from bound data.
    values = inputs(item, *names, task=item["task"], bindings=bindings)
    need(item["key"] == item["slot"]["planned_key"], "key differs from the frozen slot")
    need(item["slot"]["check"] == "numeric", "frozen check type must remain numeric")
    return item, values


def checked(
    item: dict[str, Any],
    value: float,
    second: float,
    methods: list[str],
    errors: dict[str, float],
    typed: float,
) -> dict[str, Any]:
    result = numeric_record(value, second, methods)
    matches = [letter for letter in "ABCD" if option_text(item, letter) == result["rounded"]]
    keyed(item, matches)
    error_map = {row["error"]: row["option"] for row in item["distractors"]}
    need(
        len(error_map) == 3 and error_map.keys() == errors.keys(),
        "each distractor has one distinct error",
    )
    named_options(item, {letter: errors[error] for error, letter in error_map.items()})
    need(
        rounded_text(typed) == result["rounded"], "calculator readout rounds to a different option"
    )
    return result


Q07_TASK = (
    r"A beacon rotates at <<angular_rate>> radians per second and is <<shore_distance>> meters "
    r"from a straight shore. If its beam makes an angle of <<angle>> radians with "
    r"the shore normal, how fast does the light spot move along the shore, in meters "
    r"per second, to the nearest thousandth?"
)
Q07_BINDINGS = [
    bound("stem", Q07_TASK, "0"),
    bound("path", "<<shore_distance>>*(1/cos(<<angle>>)^2)*<<angular_rate>>"),
]


@guarded
def check_q07() -> dict[str, Any]:
    item, (distance, rate, angle) = read(
        7, ("shore_distance", "angular_rate", "angle"), Q07_TASK, Q07_BINDINGS
    )
    need(distance > 0 and rate > 0 and 0 < angle < Fraction(157, 100), "positive acute-angle setup")
    d, r, theta = map(float, (distance, rate, angle))
    value = d * r / math.cos(theta) ** 2

    # Differentiate x=d tan(theta), then independently differentiate it numerically.
    def expression(x: float) -> float:
        return d * math.tan(x)

    h = 1e-5
    second = (expression(theta + h) - expression(theta - h)) / (2 * h) * r
    (step,) = path_steps(item, ["evaluate"])
    expected = f"{num(distance)}*(1/cos({num(angle)})^2)*{num(rate)}"
    need(step["expr"] == expected, "calculator expression differs from bound related-rate formula")
    typed = compiled(step["expr"])(0)
    need(
        step["reads"] == f"approximately {rounded_text(typed)} meters per second",
        "calculator readout differs",
    )
    premature(round_half(d / math.cos(theta) ** 2) * r, item)
    result = checked(
        item,
        value,
        second,
        ["differentiate-tangent-relation", "central-difference-of-position"],
        {
            "use-tangent-factor": d * math.tan(theta) * r,
            "use-secant-factor": d * r / math.cos(theta),
            "omit-angular-rate": d / math.cos(theta) ** 2,
        },
        typed,
    )
    return result


Q08_TASK = (
    r"For \(<<interval_start>>\le t\le <<interval_end>>\), when is its speed minimum? "
    r"Give time in seconds to the nearest thousandth."
)
Q08_BINDINGS = [
    bound(
        "stem",
        r"A delivery robot's velocity components are \(v_x(t)=t-<<center_time>>\) and "
        r"\(v_y(t)=\sin t\) m/s, where \(t\) is elapsed time in seconds. "
        + Q08_TASK,
        "0",
    ),
    bound("path", "sqrt((x-<<center_time>>)^2+sin(x)^2)"),
]


@guarded
def check_q08() -> dict[str, Any]:
    item, (center, lower, upper) = read(
        8, ("center_time", "interval_start", "interval_end"), Q08_TASK, Q08_BINDINGS
    )
    need(lower < center < upper, "center time must be inside the interval")
    c, lo, hi = map(float, (center, lower, upper))

    def squared_speed(t: float) -> float:
        return (t - c) ** 2 + math.sin(t) ** 2

    def slope(t: float) -> float:
        return 2 * (t - c) + math.sin(2 * t)

    def slope_derivative(t: float) -> float:
        return 2 + 2 * math.cos(2 * t)

    need(
        slope_derivative(lo) >= 0
        and slope_derivative(hi) >= 0
        and slope(lo) < 0 < slope(hi),
        "squared-speed derivative is strictly increasing and crosses zero",
    )

    left_root, right_root = c, hi
    for _ in range(100):
        midpoint = (left_root + right_root) / 2
        if slope(left_root) * slope(midpoint) <= 0:
            right_root = midpoint
        else:
            left_root = midpoint
    critical = (left_root + right_root) / 2
    need(
        squared_speed(critical) < min(squared_speed(lo), squared_speed(hi)),
        "interior point is not global minimum",
    )
    (step,) = path_steps(item, ["extremum"])
    need(
        step["expr"] == f"sqrt((x-{num(center)})^2+sin(x)^2)"
        and step["interval"] == [num(lower), num(upper)],
        "calculator setup differs",
    )
    fn = compiled(step["expr"])
    typed = (lo + hi) / 2
    for _ in range(12):
        typed -= (2 * (typed - c) + math.sin(2 * typed)) / (2 + 2 * math.cos(2 * typed))
    need(
        lo <= typed <= hi and fn(typed) <= fn(lo) and fn(typed) <= fn(hi),
        "independent Newton minimum escaped the calculator interval",
    )
    need(
        step["reads"] == f"minimum near t={rounded_text(typed)} seconds",
        "calculator readout differs",
    )
    premature(round_half(critical), item)
    need(abs(critical - typed) < 1e-8, "independent minimizations disagree")
    keyed(
        item, [letter for letter in "ABCD" if option_text(item, letter) == rounded_text(critical)]
    )
    named_options(
        item,
        {
            "A": float(lower),
            "B": (float(upper) - float(lower)) / 3,
            "C": c,
        },
    )
    return record(
        "numeric",
        f"{critical:.13g}",
        [
            "unique-zero-of-increasing-squared-speed-derivative",
            "newton-minimum-of-speed-derivative",
        ],
        f"{abs(critical - typed):.2g}",
        active=True,
        rounded=rounded_text(critical),
        truncated=truncated_text(critical),
        margin_ok=True,
    )


Q09_TASK = r"Find the expected net change in the first <<days>> days, to the nearest thousandth."
Q09_BINDINGS = [
    bound(
        "stem",
        "At time \\(t\\) days after a promotion begins, a service expects to gain "
        "\\(<<gain_base>>+<<gain_rate>>t\\) and lose "
        "\\(<<loss_base>>+<<loss_quadratic>>t^<<power>>\\) subscriber accounts per day. "
        + Q09_TASK,
    ),
    bound("path", "(<<gain_base>>+<<gain_rate>>*x)-(<<loss_base>>+<<loss_quadratic>>*x^2)"),
]


@guarded
def check_q09() -> dict[str, Any]:
    item, (gain, slope, loss, quadratic, days, power) = read(
        9,
        ("gain_base", "gain_rate", "loss_base", "loss_quadratic", "days", "power"),
        Q09_TASK,
        Q09_BINDINGS,
    )
    need(
        days > 0 and power == 2 and min(gain, slope, loss, quadratic) > 0,
        "positive quadratic rate setup",
    )
    g, m, loss_base, q, t = map(float, (gain, slope, loss, quadratic, days))
    value = (g - loss_base) * t + m * t**2 / 2 - q * t**3 / 3

    def integrand(x: float) -> float:
        return (g + m * x) - (loss_base + q * x**2)

    second = gauss_kronrod(integrand, 0, t)
    (step,) = path_steps(item, ["integral"])
    expr = f"({num(gain)}+{num(slope)}*x)-({num(loss)}+{num(quadratic)}*x^{num(power)})"
    need(
        (step["expr"], step["from"], step["to"]) == (expr, "0", num(days)),
        "calculator integral differs",
    )
    typed = gauss_kronrod(compiled(step["expr"]), 0, t)
    need(
        step["reads"] == "net change 399.583 subscribers"
        and rounded_text(typed) == "399.583",
        "calculator readout differs",
    )
    need(close(value, second) and close(typed, value), "independent integrations disagree")
    keyed(item, [letter for letter in "ABCD" if option_text(item, letter) == "399.583"])
    named_options(
        item,
        {
            "A": loss_base * t,
            "C": g * t + m * t**2 / 2,
            "D": (g + loss_base) * t + m * t**2 / 2 + q * t**3 / 3,
        },
    )
    return record(
        "numeric",
        f"{value:.13g}",
        ["integrate-gain-minus-loss", "integrate-each-rate-and-subtract"],
        f"{abs(value - second):.2g}",
        active=True,
        rounded=rounded_text(value),
        truncated=truncated_text(value),
        margin_ok=True,
    )


CHECKS = {f"bc-4-mcq-b-q{n:02}": fn for n, fn in ((7, check_q07), (8, check_q08), (9, check_q09))}


def records() -> dict[str, dict[str, Any]]:
    result = {item_id: check() for item_id, check in CHECKS.items()}
    mutation_checks()
    return result


def mutation_checks() -> None:
    original_load = load
    for item_id, check in CHECKS.items():
        original = original_load(item_id)
        for field, replacement in (("key", "A" if original["key"] != "A" else "B"),):
            changed = deepcopy(original)
            changed[field] = replacement
            try:
                globals()["load"] = lambda requested, data=changed: (
                    data if requested == item_id else original_load(requested)
                )
                check()
            except CheckFailure:
                pass
            else:
                raise AssertionError(f"{item_id} accepted a mutated {field}")
        field = next(iter(original["params"]))
        changed = deepcopy(original)
        changed["params"][field] = Fraction(str(original["params"][field])) + 1
        try:
            globals()["load"] = lambda requested, data=changed: (
                data if requested == item_id else original_load(requested)
            )
            check()
        except (CheckFailure, ArithmeticError, ValueError, KeyError, TypeError):
            pass
        else:
            raise AssertionError(f"{item_id} accepted a mutated {field}")
        finally:
            globals()["load"] = original_load


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False, width=100), end="")
