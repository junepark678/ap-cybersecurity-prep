"""Author-side numeric checks for BC-4 Part B q12–q13."""

from __future__ import annotations

import math
from typing import Any

from apcy.bc_calc_expr import compile_expr
from bc4_mcq_b10 import checked_figure, checked_numeric
from bc_machine_bc1 import num
from bc_machine_bc1_n import path_steps, premature
from bc_machine_forms import bound, inputs, load, need
from bc_machine_lib import bisect, gauss_kronrod, newton, romberg, rounded_text

Q12 = "bc-4-mcq-b-q12"
Q13 = "bc-4-mcq-b-q13"

Q12_TASK = r"What is the value of \(c\), to the nearest thousandth?"
RADICAL = "sqrt(<<shift>>+x^<<radicand_power>>)"
Q12_BINDINGS = [
    bound(
        "stem",
        r"On the interval \([<<left>>,<<right>>]\), the integral of "
        r"\(\sqrt{<<shift>>+x^<<radicand_power>>}-cx^<<coefficient_power>>\) is zero. " + Q12_TASK,
        "0",
    ),
    bound("path", RADICAL),
]

Q13_TASK = "What is the volume of the solid, to the nearest thousandth?"
UPPER = "<<multiplier>>*ln(x+<<shift>>)"
SECTION = f"pi/8*({UPPER}-x)^2"
Q13_BINDINGS = [
    bound(
        "stem",
        r"The shaded region is the base of a solid. It is bounded by the \(y\)-axis and the "
        r"curves \(y=<<multiplier>>\ln(x+<<shift>>)\) and \(y=x\). Each cross section "
        r"perpendicular to the \(x\)-axis is a semicircle whose diameter spans the region. "
        + Q13_TASK,
        "0",
    ),
    bound("figure", UPPER, "curves.log.expr"),
    bound("figure", "y = <<multiplier>> ln(x + <<shift>>)", "curves.log.label"),
    bound("figure", "x", "curves.line.expr"),
    bound("figure", "y = x", "curves.line.label"),
    bound("figure", "<<left>>", "region.from"),
    bound("figure", "intersection", "region.to"),
    bound("path", UPPER),
    bound("path", "x"),
    bound("path", SECTION),
]


def check_q12(item: dict[str, Any] | None = None) -> dict[str, Any]:
    if item is None:
        item = load(Q12)
    left, right, shift, power, coefficient_power = inputs(
        item,
        "left",
        "right",
        "shift",
        "radicand_power",
        "coefficient_power",
        task=Q12_TASK,
        bindings=Q12_BINDINGS,
    )
    a, b = float(left), float(right)
    n, k = int(power), int(coefficient_power)
    need(0 < a < b and power == n > 0 and coefficient_power == 2, "power and bounds")

    def radical(x: float) -> float:
        return math.sqrt(float(shift) + x**n)

    numerator = gauss_kronrod(radical, a, b)
    denominator = float((right ** (k + 1) - left ** (k + 1)) / (k + 1))
    value = numerator / denominator

    # Instead of isolating c, find a zero of the whole signed integral using Romberg.
    def net_integral(c: float) -> float:
        return romberg(lambda x: radical(x) - c * x**k, a, b)

    second = bisect(net_integral, 0, max(radical(a), radical(b)) / a**k, steps=54)
    integral, evaluate = path_steps(item, ["integral", "evaluate"])
    lo, hi = num(left), num(right)
    need(
        (integral["expr"], integral["from"], integral["to"])
        == (f"sqrt({num(shift)}+x^{n})", lo, hi),
        "typed radical integral",
    )
    typed_numerator = gauss_kronrod(
        compile_expr(integral["expr"]), float(integral["from"]), float(integral["to"])
    )
    readout = f"{typed_numerator:.10f}"
    need(
        integral["reads"] == f"The radical integral is approximately {readout}.",
        "integral readout",
    )
    exp = k + 1
    need(
        evaluate["expr"] == f"{readout}/(({hi}^{exp}-{lo}^{exp})/{exp})" and "at" not in evaluate,
        "divide the radical integral by the polynomial integral",
    )
    typed_value = compile_expr(evaluate["expr"])(0)
    need(abs(typed_value - value) < 1e-9, "typed quotient")
    need(
        evaluate["reads"] == f"The quotient is approximately {typed_value:.9f}, "
        f"which rounds to {rounded_text(value)}.",
        "quotient readout",
    )
    premature(float(rounded_text(typed_numerator)) / denominator, item)

    return checked_numeric(
        item,
        value,
        second,
        ["linearity-and-gauss-kronrod", "romberg-signed-integral-zero"],
        "A",
        {
            "B": (
                "average-the-pointwise-coefficient",
                gauss_kronrod(lambda x: radical(x) / x**k, a, b) / (b - a),
            ),
            "C": ("drop-the-square-on-the-coefficient-function", numerator / ((b**2 - a**2) / 2)),
            "D": ("treat-cx-squared-as-constant", numerator / (b - a)),
        },
    )


def check_q13(item: dict[str, Any] | None = None) -> dict[str, Any]:
    if item is None:
        item = load(Q13)
    left, multiplier, shift = inputs(
        item, "left", "multiplier", "shift", task=Q13_TASK, bindings=Q13_BINDINGS
    )
    spec = checked_figure(item, "region")
    use_region = {"from": float(left), "to": "intersection", "upper": "log", "lower": "line"}
    need(spec["region"] == use_region, "the shaded region supplies the diameter and bounds")
    a, m, s = map(float, (left, multiplier, shift))
    need(a == 0 and s > 0 and 0 < m <= s, "diameter is decreasing right of the vertical axis")

    def upper(x: float) -> float:
        return m * math.log(x + s)

    def gap(x: float) -> float:
        return upper(x) - x

    limit = spec["window"]["x"][1]
    need(gap(a) > 0 > gap(limit), "the visible window brackets the unique right intersection")
    for curve in spec["curves"]:
        need(curve["domain"][0] <= a < limit <= curve["domain"][1], "curves cover the region")

    b = bisect(gap, a, limit)
    factor = math.pi / 8
    value = gauss_kronrod(lambda x: factor * gap(x) ** 2, a, b)

    # Find the boundary with Newton and integrate the expanded square via u = x + shift.
    other_end = newton(gap, lambda x: m / (x + s) - 1, limit)
    need(abs(b - other_end) < 1e-9, "independent intersection methods")

    def primitive(x: float) -> float:
        u = x + s
        log_u = math.log(u)
        log_square = m**2 * u * (log_u**2 - 2 * log_u + 2)
        product = u**2 / 2 * (log_u - 0.5) - s * u * (log_u - 1)
        return log_square - 2 * m * product + x**3 / 3

    second = factor * (primitive(other_end) - primitive(a))
    crossing, integral = path_steps(item, ["intersect", "integral"])
    log_expr = f"{num(multiplier)}*ln(x+{num(shift)})"
    need(
        crossing["exprs"] == [log_expr, "x"] and crossing["interval"] == [num(left), f"{limit:g}"],
        "plot both curves over the window bracketing their intersection",
    )
    typed_upper, typed_lower = map(compile_expr, crossing["exprs"])
    typed_end = bisect(lambda x: typed_upper(x) - typed_lower(x), *map(float, crossing["interval"]))
    readout = f"{typed_end:.5f}"
    need(
        crossing["reads"] == f"The right-hand intersection has x approximately {readout}.",
        "intersection readout",
    )
    need(
        (integral["expr"], integral["from"], integral["to"])
        == (f"pi/8*({log_expr}-x)^2", num(left), readout),
        "typed semicircle integral uses the intersection readout",
    )
    typed_section = compile_expr(integral["expr"])
    typed_volume = gauss_kronrod(typed_section, float(integral["from"]), float(integral["to"]))
    need(abs(typed_volume - value) < 1e-9, "typed volume")
    need(
        integral["reads"] == f"The volume is approximately {typed_volume:.9f}, "
        f"which rounds to {rounded_text(value)}.",
        "volume readout",
    )
    premature(gauss_kronrod(typed_section, a, float(rounded_text(typed_end))), item)

    return checked_numeric(
        item,
        value,
        second,
        ["bisection-and-gauss-kronrod", "newton-and-log-antiderivative"],
        "C",
        {
            "A": ("omit-pi-from-the-area", gauss_kronrod(lambda x: gap(x) ** 2 / 8, a, b)),
            "B": (
                "omit-the-square-on-the-diameter",
                gauss_kronrod(lambda x: factor * gap(x), a, b),
            ),
            "D": (
                "subtract-the-squares-of-the-ordinates",
                gauss_kronrod(lambda x: factor * (upper(x) ** 2 - x**2), a, b),
            ),
        },
    )


def records() -> dict[str, dict[str, Any]]:
    return {Q12: check_q12(), Q13: check_q13()}
