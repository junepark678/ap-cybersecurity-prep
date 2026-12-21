"""Author-side machine records for Calculus BC form 3, Section I Part B, q08–q10."""

from __future__ import annotations

import math
from decimal import Decimal, localcontext
from fractions import Fraction
from typing import Any

import yaml
from apcy.bc_items import param_values, render_binding
from bc_machine_bc1 import keyed, num, numeric_record
from bc_machine_bc1_n import (
    compiled,
    golden_minimum,
    guarded,
    named_options,
    option_text,
    path_steps,
    premature,
)
from bc_machine_forms import bound, inputs, load, need
from bc_machine_lib import bisect, close, derivative, newton, round_half, rounded_text


def read(number: int, *names: str) -> tuple[dict[str, Any], list[Fraction]]:
    item = load(f"bc-3-mcq-b-q{number:02}")
    template, bindings = STEM[number]
    task = render_binding(template, param_values(item))
    return item, inputs(item, *names, task=task, bindings=[*bindings, bound("stem", template, "1")])


def checked_record(
    item: dict[str, Any],
    value: float,
    second: float,
    methods: list[str],
    errors: dict[str, float],
    typed: float,
) -> dict[str, Any]:
    machine = numeric_record(value, second, methods)
    matching = [letter for letter in "ABCD" if option_text(item, letter) == machine["rounded"]]
    keyed(item, matching)
    names = {entry["option"]: entry["error"] for entry in item["distractors"]}
    need(
        len(item["distractors"]) == 3
        and names.keys() == item["options"].keys() - set(matching)
        and sorted(names.values()) == sorted(errors),
        "each wrong option needs its own computed error",
    )
    named_options(item, {letter: errors[error] for letter, error in names.items()})
    need(rounded_text(typed) == machine["rounded"], "calculator path gives a different option")
    return machine


@guarded
def check_q08() -> dict[str, Any]:
    item, (a, b, c, cube, square, time) = read(
        8, "cubic", "quadratic", "linear", "cubic_power", "square_power", "time"
    )
    need(cube == 3 and square == 2 and time > 0, "a cubic position and a time after release")
    t = float(time)

    def position(x: float) -> float:
        return float(a) * x**3 - float(b) * x**2 + float(c) * x

    velocity = cube * a * time**2 - square * b * time + c
    acceleration = cube * square * a * time - square * b
    need(velocity < 0, "the cart must move in the negative direction at the given time")
    (step,) = path_steps(item, ["derivative"])
    need(
        (step["expr"], step["at"])
        == (f"{num(a)}*x^{num(cube)}-{num(b)}*x^{num(square)}+{num(c)}*x", num(time)),
        "calculator position or derivative time differs from the stem",
    )
    typed = derivative(compiled(step["expr"]), float(step["at"]))
    need(close(typed, float(velocity)), "the calculator derivative gives the wrong signed velocity")
    premature(abs(round_half(typed)), item)
    return checked_record(
        item,
        float(abs(velocity)),
        abs(derivative(position, t)),
        ["power-rule-then-magnitude", "richardson-central-difference-then-magnitude"],
        {
            "report-signed-velocity": float(velocity),
            "evaluate-position": float(a * time**3 - b * time**2 + c * time),
            "take-acceleration-magnitude": float(abs(acceleration)),
        },
        abs(typed),
    )


def ternary_revenue_max(
    fast_scale: Fraction,
    fast_rate: Fraction,
    slow_scale: Fraction,
    slow_rate: Fraction,
    lower: Fraction,
    upper: Fraction,
) -> float:
    # Extra precision separates nearby revenue values when the peak is nearly flat.
    with localcontext() as context:
        context.prec = 40
        a, k, b, j, left, right = [
            Decimal(num(value))
            for value in (fast_scale, fast_rate, slow_scale, slow_rate, lower, upper)
        ]

        def revenue(price: Decimal) -> Decimal:
            return price * (a * (-k * price).exp() + b * (-j * price).exp())

        for _ in range(90):
            third = (right - left) / 3
            first, second = left + third, right - third
            if revenue(first) < revenue(second):
                left = first
            else:
                right = second
        return float((left + right) / 2)


@guarded
def check_q09() -> dict[str, Any]:
    item, (a, k, b, j, lower, upper) = read(
        9, "fast_scale", "fast_rate", "slow_scale", "slow_rate", "lower_price", "upper_price"
    )
    need(a > 0 and b > 0 and 0 < j < k < 2 * j, "the component rates must give one revenue peak")
    fast_peak, slow_peak = float(1 / k), float(1 / j)
    lo, hi = float(lower), float(upper)
    need(0 < lo < fast_peak < slow_peak < hi, "both component peaks must be interior")

    def slope(p: float) -> float:
        return float(a) * math.exp(-float(k) * p) * (1 - float(k) * p) + float(b) * math.exp(
            -float(j) * p
        ) * (1 - float(j) * p)

    # Both terms are positive before fast_peak and negative after slow_peak.
    # Between the two, k*p and j*p are below 2, so each term is strictly decreasing.
    peak = bisect(slope, fast_peak, slow_peak)
    (step,) = path_steps(item, ["extremum"])
    expr = f"x*({num(a)}*exp(-{num(k)}*x)+{num(b)}*exp(-{num(j)}*x))"
    need(
        (step["expr"], step["interval"]) == (expr, [num(lower), num(upper)]),
        "calculator revenue or price interval differs from the stem",
    )
    typed_revenue = compiled(step["expr"])
    typed = golden_minimum(lambda p: -typed_revenue(p), *map(float, step["interval"]))
    need(abs(typed - peak) < 1e-6, "the calculator's maximum price differs from the critical price")
    need(
        round_half(typed_revenue(typed))
        > max(round_half(typed_revenue(lo)), round_half(typed_revenue(hi))),
        "the peak must clear both endpoint revenues even after rounding",
    )
    # Rounding both derivative terms separately perturbs their sum by at most 0.001.
    for error in (-0.001, 0.001):
        premature(bisect(lambda p: slope(p) + error, fast_peak, slow_peak), item)
    return checked_record(
        item,
        peak,
        ternary_revenue_max(a, k, b, j, lower, upper),
        ["bisect-revenue-derivative", "decimal-ternary-search-on-revenue"],
        {
            "maximize-demand": lo,
            "omit-slower-demand-term": fast_peak,
            "omit-faster-demand-term": slow_peak,
        },
        typed,
    )


@guarded
def check_q10() -> dict[str, Any]:
    item, (point, power, a, b, level, zero) = read(
        10, "x_value", "square_power", "exp_coefficient", "linear_coefficient", "level", "zero"
    )
    need(point > 0 and power == 2 and a > 0 and b > 0 and zero == 0, "the positive branch setup")
    p, af, bf, lev = map(float, (point, a, b, level))

    def curve(x: float, y: float) -> float:
        return x * x + af * math.exp(y) + bf * y - lev

    def partial_y(y: float) -> float:
        return af * math.exp(y) + bf

    ordinate = newton(lambda y: curve(p, y), partial_y, 0)
    need(ordinate > 0 and abs(curve(p, ordinate)) < 1e-10, "Newton did not find the positive point")
    value = -2 * p / partial_y(ordinate)

    def upper_branch(x: float) -> float:
        # An independent slope estimate uses nearby points found by bisection.
        bracket_top = math.log(lev / af)
        need(curve(x, 0) < 0 < curve(x, bracket_top), "each nearby ordinate must be positive")
        return bisect(lambda y: curve(x, y), 0, bracket_top)

    root, evaluate = path_steps(item, ["root", "evaluate"])
    need(
        root["expr"] == f"{num(point)}^{num(power)}+{num(a)}*exp(x)+{num(b)}*x-{num(level)}",
        "root expression does not specialize the curve at the given abscissa",
    )
    need(
        evaluate["expr"] == f"-{num(power)}*{num(point)}/({num(a)}*exp(x)+{num(b)})",
        "evaluation expression does not give the implicit derivative",
    )
    bounds = list(map(float, root["interval"]))
    root_fn = compiled(root["expr"])
    need(
        bounds[0] == float(zero) and root_fn(bounds[0]) < 0 < root_fn(bounds[1]),
        "calculator interval must bracket the positive root",
    )
    typed_root = bisect(root_fn, *bounds)
    need(close(typed_root, ordinate), "the calculator found a different ordinate")
    transferred = float(evaluate["at"])
    need(abs(typed_root - transferred) < 5e-9, "too little precision carried from the root step")
    typed_slope = compiled(evaluate["expr"])
    typed = typed_slope(transferred)
    need(close(typed, value), "the calculator evaluation differs from the implicit slope")
    premature(typed_slope(round_half(typed_root)), item)
    return checked_record(
        item,
        value,
        derivative(upper_branch, p),
        ["implicit-differentiation-at-newton-root", "richardson-difference-of-bisected-points"],
        {
            "leave-square-undifferentiated": -(p**2) / partial_y(ordinate),
            "use-abscissa-in-exponent": -2 * p / partial_y(p),
            "lose-negative-sign": -value,
        },
        typed,
    )


CHECKS = {
    "bc-3-mcq-b-q08": check_q08,
    "bc-3-mcq-b-q09": check_q09,
    "bc-3-mcq-b-q10": check_q10,
}


def records() -> dict[str, dict[str, Any]]:
    return {item_id: check() for item_id, check in CHECKS.items()}


STEM = {
    8: (
        r"What is the cart’s speed, in meters per second, "
        r"at \(t=<<time>>\), to the nearest thousandth?",
        [
            bound(
                "stem",
                r"A test cart moves along a straight track. "
                r"Its position \(t\) seconds after release, "
                r"in meters, is \(s(t)=<<cubic>>t^<<cubic_power>>-<<quadratic>>t^<<square_power>>"
                r"+<<linear>>t\).",
                "0",
            ),
            bound(
                "path", "<<cubic>>*x^<<cubic_power>>-<<quadratic>>*x^<<square_power>>+<<linear>>*x"
            ),
        ],
    ),
    9: (
        "What price, in dollars, maximizes its expected daily revenue? "
        "Give your answer to the nearest thousandth.",
        [
            bound(
                "stem",
                r"A workshop sells a custom component at a price of \(p\) dollars per component. "
                r"The number of components it expects to sell per day is modeled by "
                r"\(q(p)=<<fast_scale>>e^{-<<fast_rate>>p}+<<slow_scale>>e^{-<<slow_rate>>p}\).",
                "0",
            ),
            bound(
                "stem",
                r"The workshop can set any price from "
                r"\(<<lower_price>>\) to \(<<upper_price>>\) dollars.",
                "1",
            ),
            bound(
                "path",
                "x*(<<fast_scale>>*exp(-<<fast_rate>>*x)+<<slow_scale>>*exp(-<<slow_rate>>*x))",
            ),
        ],
    ),
    10: (
        "What is the slope of the tangent line at that point, to the nearest thousandth?",
        [
            bound(
                "stem",
                r"The curve \(x^<<square_power>>+<<exp_coefficient>>e^y+<<linear_coefficient>>y="
                r"<<level>>\) has a point with \(x=<<x_value>>\) and \(y><<zero>>\).",
                "0",
            ),
            bound(
                "path",
                "<<x_value>>^<<square_power>>+<<exp_coefficient>>*exp(x)+<<linear_coefficient>>*x"
                "-<<level>>",
            ),
            bound(
                "path",
                "-<<square_power>>*<<x_value>>/(<<exp_coefficient>>*exp(x)+<<linear_coefficient>>)",
            ),
        ],
    ),
}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False, width=100), end="")
