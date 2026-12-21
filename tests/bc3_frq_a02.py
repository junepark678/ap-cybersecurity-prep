"""Independent recomputations for all four parts of BC-3 FRQ A Q02."""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any

import yaml
from apcy import bc_calc_expr
from bc_machine_bc1 import num, numeric_record, record
from bc_machine_forms import _form_items, bound, load, need
from bc_machine_frq import PartConstants, decimal_part, filled, follow, part_of, values_of
from bc_machine_lib import derivative, gauss_kronrod, rounded_text

ID = "bc-3-frq-a-q02"
SPEED = "sqrt(1+(<<y_power>>*x)^2)"
SHARED = [
    bound(
        "stem",
        r"A particle has position \((x(t),y(t))=(t,t^<<y_power>>)\) for "
        r"\(<<t_start>>\leq t\leq <<t_end>>\). The coordinates are measured in meters "
        r"and \(t\) is measured in seconds. The path is shown.",
    ),
    bound("figure", "t", "parametric.x"),
    bound("figure", "t^<<y_power>>", "parametric.y"),
    bound("figure", "<<t_start>>", "parametric.domain.0"),
    bound("figure", "<<t_end>>", "parametric.domain.1"),
]
PARTS: PartConstants = {
    "a": (
        r"Find the speed at time \(t=1\)",
        [bound("stem", r"\(t=<<a_time>>\)"), bound("path", SPEED)],
    ),
    "b": (
        r"Find the distance traveled from \(t=0\) to \(t=2\)",
        [
            bound("stem", r"\(t=<<t_start>>\)"),
            bound("stem", r"\(t=<<t_end>>\)"),
            bound("path", SPEED),
        ],
    ),
    "c": (
        "Can the particle have zero horizontal velocity at any time "
        "in the interior of the interval?",
        [],
    ),
    "d": (
        r"Is the particle speeding up or slowing down at time \(t=1\)?",
        [bound("stem", r"\(t=<<d_time>>\)"), bound("path", SPEED)],
    ),
}


def _check_readout(
    step: dict[str, Any], typed: float, expected: float, description: str, units: str
) -> None:
    need(
        math.isclose(typed, expected, rel_tol=1e-10),
        f"the calculator gives {typed}, not {expected}",
    )
    digits = math.trunc(expected * 10**7) / 10**7
    need(
        step["reads"] == f"{description} is {digits:.7f}... {units}.",
        f"calculator readout should show the computed {description.lower()} and its units",
    )


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    need(item["id"] == ID, "the item ID differs from this check's")
    v = values_of(item, SHARED, PARTS, base=_form_items(ID))
    power = int(v["y_power"])
    low, high, ta, td = (float(v[name]) for name in ("t_start", "t_end", "a_time", "d_time"))
    need(v["y_power"] == power == 2, "the closed form below is for the parabolic path")
    need(low < ta < high and low < td < high, "the evaluation times must be interior")
    path = filled(SPEED, v)

    def position(t: float) -> tuple[float, float]:
        return t, t**power

    def velocity(t: float) -> tuple[float, float]:
        return 1.0, power * t ** (power - 1)

    def centered_speed(t: float, h: float = 0.001) -> float:
        return math.dist(position(t - h), position(t + h)) / (2 * h)

    a = part_of(item, "a")
    speed = math.hypot(*velocity(ta))
    a_record = decimal_part(
        a, speed, centered_speed(ta), ["velocity-norm", "centered-position-quotient"], None
    )
    a_step = follow(a, "evaluate", path)
    need(a_step["at"] == num(v["a_time"]), "a: calculator evaluation time")
    _check_readout(
        a_step,
        bc_calc_expr.compile_expr(a_step["expr"])(float(a_step["at"])),
        speed,
        f"Speed at time {a_step['at']}",
        "meters per second",
    )
    need(
        a["answer"]["text"] == rf"The speed is \({a_record['rounded']}\) meters per second.",
        "a: answer text must show the computed speed and its units",
    )

    b = part_of(item, "b")

    def antiderivative(t: float) -> float:
        return t * math.hypot(1, 2 * t) / 2 + math.asinh(2 * t) / 4

    distance = antiderivative(high) - antiderivative(low)
    # Chords of the positions on a fine mesh give the arc length independently of the integrand.
    cells = 32_768
    points = [position(low + (high - low) * i / cells) for i in range(cells + 1)]
    chords = math.fsum(math.dist(left, right) for left, right in zip(points, points[1:]))
    b_record = decimal_part(
        b, distance, chords, ["closed-form-arc-length", "sum-of-position-chords"], None
    )
    b_step = follow(b, "integral", path)
    need(
        (b_step["from"], b_step["to"]) == (num(v["t_start"]), num(v["t_end"])),
        "b: calculator integration limits",
    )
    _check_readout(
        b_step,
        gauss_kronrod(
            bc_calc_expr.compile_expr(b_step["expr"]), float(b_step["from"]), float(b_step["to"])
        ),
        distance,
        "Distance traveled",
        "meters",
    )
    need(
        b["answer"]["text"] == rf"The particle travels \({b_record['rounded']}\) meters.",
        "b: answer text must show the computed length and its units",
    )

    c = part_of(item, "c")
    # Differentiate x = t, then use exact difference quotients of x = t across the interval.
    # Their numerator equals the time difference for any pair, so the quotient is constant.
    ticks = [v["t_start"] + i * (v["t_end"] - v["t_start"]) / 8 for i in range(9)]
    secant_rates = {
        (position(right)[0] - position(left)[0]) / (right - left)
        for i, left in enumerate(ticks)
        for right in ticks[i + 1 :]
    }
    horizontal = int(velocity(ta)[0])
    need(
        secant_rates == {Fraction(horizontal)} and horizontal > 0,
        "c: horizontal rate is positive",
    )
    need(
        c["answer"]["text"]
        == rf"No. The horizontal velocity is \({horizontal}\) meter per second "
        "throughout the interior of the interval.",
        "c: the answer must rule out a zero horizontal velocity over the interval",
    )
    need(not c.get("calculator_path"), "c: the editorial part has no calculator step")

    d = part_of(item, "d")
    vx, vy = velocity(td)
    ay = power * (power - 1) * td ** (power - 2)
    rate = vy * ay / math.hypot(vx, vy)
    d_record = numeric_record(
        rate, derivative(centered_speed, td), ["velocity-dot-acceleration", "differentiate-chords"]
    )
    d_record["claim"] = {"kind": "sign", "sign": "positive"}
    need(rate > 0 and d["answer"]["value"] == rounded_text(rate), "d: positive speed derivative")
    need(
        d["answer"]["text"]
        == r"The particle is speeding up. Its speed is increasing at \(\frac{4}{\sqrt{5}}\) "
        "meters per second squared."
        and math.isclose(rate, 4 / math.sqrt(5), rel_tol=1e-12)
        and d["rubric"][1]["units"] == "meters per second squared",
        "d: the conclusion must give the correct exact rate and rate units",
    )
    d_step = follow(d, "derivative", path)
    need(d_step["at"] == num(v["d_time"]), "d: calculator differentiation time")
    _check_readout(
        d_step,
        derivative(bc_calc_expr.compile_expr(d_step["expr"]), float(d_step["at"])),
        rate,
        f"Instantaneous rate of change of speed at time {d_step['at']}",
        "meters per second squared",
    )
    # The calculator operations above are evaluated locally. The record reserves calc_path
    # confirmation for the calculator UI, and the editorial part has no numeric record.
    rows = (a_record, b_record, record("none"), d_record)
    return {f"{ID}/{part}": row for part, row in zip(PARTS, rows, strict=True)}


def records() -> dict[str, dict[str, Any]]:
    return check(load(ID))


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
