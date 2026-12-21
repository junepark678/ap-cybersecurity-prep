"""Recompute the BC-2 polar FRQ records from the bound stimulus and calculator path."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import yaml
from apcy import bc_calc_expr, bc_frq
from apcy.yamlio import load_yaml
from bc_machine_bc1 import num, record
from bc_machine_forms import bound, need
from bc_machine_frq import PartConstants, decimal_part, filled, follow, part_of
from bc_machine_lib import (
    agreement_text,
    bisect,
    derivative,
    gauss_kronrod,
    reference_text,
    relative_gap,
    round_half,
    rounded_text,
    truncated_text,
)

ID = "bc-2-frq-a-q02"
BASE = Path("items/calculus-bc/bc-2")
RADIUS = "<<base>>+cos(x)"
CROSSING = f"{RADIUS}-<<circle_radius>>"
SECTOR = f"(1/2)*(({RADIUS})^2-<<circle_radius>>^2)"
RATE = f"{SECTOR}*<<omega>>"
SHARED = [
    bound(
        "stem",
        r"The solid curve is \(r=<<base>>+\cos\theta\) for "
        r"\(<<theta_start>>\leq\theta\leq<<turn_multiple>>\pi\).",
    ),
    bound(
        "stem",
        r"The dashed circle labeled \(<<circle_radius>>\) on the polar axis has equation "
        r"\(r=<<circle_radius>>\).",
    ),
    bound(
        "stem",
        r"For \(<<theta_start>>\leq\theta\leq\pi\), let \(A(\theta)\) be the area inside the "
        r"solid curve and outside the circle swept from the positive polar axis to the ray "
        r"at angle \(\theta\).",
    ),
    bound("stem", r"The ray rotates counterclockwise at \(<<omega>>\) radians per second."),
    bound("figure", RADIUS, "polar.expr"),
    bound("figure", "<<theta_start>>", "polar.theta.0"),
    bound("figure", "<<turn_multiple>>*pi", "polar.theta.1"),
    bound("figure", "r = <<base>> + cos θ", "polar.label"),
]
PARTS: PartConstants = {
    "a": (
        "Find the area in the upper half-plane that is inside the solid curve and outside the "
        "circle",
        [bound("path", CROSSING), bound("path", SECTOR)],
    ),
    "b": (
        r"Find the instantaneous rate of change of \(A\) with respect to time when "
        r"\(\theta=\frac{\pi}{4}\)",
        [bound("stem", r"\(\theta=\frac{\pi}{<<b_denominator>>}\)"), bound("path", RATE)],
    ),
    "c": (
        r"At \(\theta=\frac{\pi}{3}\), is the time rate of change of \(A\) increasing or "
        r"decreasing as \(\theta\) increases?",
        [bound("stem", r"\(\theta=\frac{\pi}{<<c_denominator>>}\)"), bound("path", RATE)],
    ),
    "d": (
        r"As \(\theta\) increases on \(0<\theta<\pi\), does the point on the solid curve move "
        r"closer to the pole or farther away?",
        [bound("stem", r"\(<<theta_start>><\theta<\pi\)")],
    ),
}


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    problems = bc_frq.param_problems(item, BASE)
    need(not problems, "; ".join(f"{p.where}: {p.measured}" for p in problems))
    need(
        item["id"] == ID and [part["part"] for part in item["parts"]] == list(PARTS),
        "unexpected question or parts",
    )
    for scope, expected in [
        (item, SHARED),
        *((part, PARTS[part["part"]][1]) for part in item["parts"]),
    ]:
        bindings = [bound(b["in"], b["text"], b.get("at", "")) for b in scope["bindings"]]
        need(sorted(bindings) == sorted(expected), "bindings differ from the checked inputs")
    for part in item["parts"]:
        letter = part["part"]
        need(part["task"] == PARTS[letter][0], f"{letter}: task differs from the checked question")
    values = bc_frq.all_params(item)
    base, circle, lo, omega = (
        float(values[name]) for name in ("base", "circle_radius", "theta_start", "omega")
    )
    need(lo == 0 and values["turn_multiple"] == 2 and omega > 0, "sweep and plot domains")
    need(0 < base - 1 < circle < base + 1, "positive radii with one upper intersection")

    # Compare the inverse cosine and expanded antiderivative with the typed root and quadrature.
    a = part_of(item, "a")
    root, integral = a["calculator_path"]
    root_hi = math.acos(circle - base)
    need(root["op"] == "root" and root["expr"] == filled(CROSSING, values), "a: root expression")
    need(root["interval"] == [num(values["theta_start"]), "pi"], "a: root bracket")
    numeric_hi = bisect(bc_calc_expr.compile_expr(root["expr"]), lo, math.pi)
    need(abs(numeric_hi - root_hi) <= 1e-12, "a: intersection methods disagree")
    need(
        root["reads"] == f"intersection angle in radians, {numeric_hi:.7f} to 7 decimal places",
        "a: root readout",
    )
    need(
        integral["op"] == "integral" and integral["expr"] == filled(SECTOR, values),
        "a: integral expression",
    )
    need(integral["from"] == num(values["theta_start"]), "a: integral lower bound")
    typed_hi = bc_calc_expr.compile_expr(integral["to"])(0)
    need(abs(typed_hi - numeric_hi) <= 1e-12, "a: integral upper bound must match the intersection")

    def accumulated(theta: float) -> float:
        return (
            (base**2 - circle**2 + 0.5) * theta / 2
            + base * math.sin(theta)
            + math.sin(2 * theta) / 8
        )

    area = accumulated(root_hi) - accumulated(lo)
    integrand = bc_calc_expr.compile_expr(integral["expr"])
    typed_area = gauss_kronrod(integrand, lo, typed_hi)
    need(
        rounded_text(gauss_kronrod(integrand, lo, round_half(numeric_hi))) == rounded_text(area),
        "a: check the premature-rounding rule for rounding the upper angle",
    )
    a_record = decimal_part(
        a, area, typed_area, ["expanded-antiderivative", "typed-root-and-quadrature"], None
    )
    area_units = "square centimeters"
    need(
        integral["reads"] == f"area in {area_units}, {typed_area:.7f} to 7 decimal places",
        "a: area readout",
    )
    check_decimal_answer(a, area, area_units)

    # Compare the typed area rate with a time derivative of the accumulated area.
    rate_expr = filled(RATE, values)
    b = part_of(item, "b")
    evaluation = follow(b, "evaluate", rate_expr)
    b_denominator = values["b_denominator"]
    at_b = math.pi / float(b_denominator)
    need(
        lo < at_b < root_hi and evaluation["at"] == f"pi/{num(b_denominator)}",
        "b: the angle must lie before the intersection and match the calculator input",
    )
    typed_rate = bc_calc_expr.compile_expr(evaluation["expr"])(at_b)
    rate = derivative(lambda t: accumulated(omega * t), at_b / omega)
    need(
        rounded_text(round_half(rate / omega) * omega) == rounded_text(rate),
        "b: check the premature-rounding rule for rounding the area swept per radian",
    )
    b_record = decimal_part(
        b, typed_rate, rate, ["typed-sector-rate", "centered-differences-of-area"], None
    )
    rate_units = "square centimeters per second"
    need(
        evaluation["reads"] == f"area rate in {rate_units}, {typed_rate:.7f} to 7 decimal places",
        "b: rate readout",
    )
    check_decimal_answer(b, rate, rate_units)

    # Differentiate the time rate in angle, analytically and by differences of the typed input.
    c = part_of(item, "c")
    slope_step = follow(c, "derivative", rate_expr)
    c_denominator = values["c_denominator"]
    at_c = math.pi / float(c_denominator)
    need(
        lo < at_c < root_hi and slope_step["at"] == f"pi/{num(c_denominator)}",
        "c: the angle must lie before the intersection and match the calculator input",
    )
    slope = -omega * (base + math.cos(at_c)) * math.sin(at_c)
    typed_slope = derivative(bc_calc_expr.compile_expr(slope_step["expr"]), at_c)
    gap = relative_gap(slope, typed_slope)
    need(slope < 0 and typed_slope < 0 and gap <= 1e-9, "c: negative angle derivative")
    slope_readout = f"{typed_slope:.7f}".replace("-", "−")
    need(
        slope_step["reads"] == "derivative of the area rate with respect to angle, "
        f"{slope_readout} to 7 decimal places",
        "c: derivative readout",
    )
    need(
        c["answer"]
        == {
            "text": "The area rate is decreasing because its derivative with respect to the angle "
            "is negative.",
            "value": rounded_text(slope),
        },
        "c: the reference interprets the negative derivative of the rate",
    )
    c_record = record(
        "numeric",
        reference_text(slope),
        ["analytic-rate-derivative", "centered-differences"],
        agreement_text(gap),
        active=True,
        claim={"kind": "sign", "sign": "negative"},
    )

    # The editorial claim follows from r > 0 and cosine decreasing on the upper half-turn.
    d = part_of(item, "d")
    need(base - 1 > 0 and not d.get("calculator_path"), "d: positive radius and neutral path")
    need(
        d["answer"]
        == {
            "text": "The point moves closer to the pole because its positive radius decreases "
            "throughout the interval."
        },
        "d: the reference interprets decreasing positive radius as decreasing distance",
    )
    return {
        f"{ID}/a": a_record,
        f"{ID}/b": b_record,
        f"{ID}/c": c_record,
        f"{ID}/d": record("none"),
    }


def check_decimal_answer(part: dict[str, Any], value: float, units: str) -> None:
    rounded, truncated = rounded_text(value), truncated_text(value)
    point = part["rubric"][-1]
    need(part["answer"]["text"] == rf"\({rounded}\) {units}", f"{part['part']}: answer text")
    need(point["units"] == units, f"{part['part']}: rubric units")
    need(
        rf"\({rounded}\)" in point["earns"] and rf"\({truncated}\)" in point["earns"],
        f"{part['part']}: rubric wording must accept both values",
    )


def records() -> dict[str, dict[str, Any]]:
    return check(load_yaml(BASE / f"{ID}.yaml"))


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
