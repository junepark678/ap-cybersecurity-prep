"""Recompute the BC-2 rice hopper FRQ records from the bound stimulus and calculator path."""

from __future__ import annotations

import math
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml
from apcy import bc_calc_expr, bc_items
from apcy.yamlio import load_yaml
from bc_machine_bc1 import num, record
from bc_machine_forms import bound, need
from bc_machine_frq import (
    PartConstants,
    decimal_part,
    exact_part,
    filled,
    follow,
    part_of,
    values_of,
)
from bc_machine_lib import (
    agreement_text,
    derivative,
    gauss_kronrod,
    reference_text,
    relative_gap,
    round_half,
    rounded_text,
)

ID = "bc-2-frq-a-q01"
BASE = Path("items/calculus-bc/bc-2")
TIMES = ("t_lo", "tab_t1", "tab_t2", "tab_t3", "t_hi")
RATES = tuple(f"tab_r{i}" for i in range(len(TIMES)))
MODEL = "<<model_a>>+<<model_b>>*x+<<model_c>>*sin(x/<<model_d>>)"
SHARED = [
    bound(
        "stem",
        r"For \(<<t_lo>> \le t \le <<t_hi>>\), let \(R(t)\) be the rate at which rice enters the "
        r"hopper, in kilograms per minute, \(t\) minutes after the belt starts.",
        "0",
    ),
    bound("stem", "Time (minutes)", "1.columns.0"),
    *(bound("stem", rf"\(<<{name}>>\)", f"1.columns.{i}") for i, name in enumerate(TIMES, 1)),
    bound("stem", "Rate (kg per minute)", "1.rows.0.0"),
    *(bound("stem", rf"\(<<{name}>>\)", f"1.rows.0.{i}") for i, name in enumerate(RATES, 1)),
    bound(
        "stem",
        r"The function \(M(t) = <<model_a>> + <<model_b>>t + "
        r"<<model_c>>\sin\left(\frac{t}{<<model_d>>}\right)\) "
        r"models the inflow rate in kilograms per minute over the same interval.",
        "2",
    ),
]
LIMITS = [bound("stem", rf"\(t = <<{name}>>\)") for name in ("t_lo", "t_hi")]
PARTS: PartConstants = {
    "a": (
        r"On each subinterval shown in the table, approximate the inflow rate by the rate at "
        r"the beginning of that subinterval. Use these rates to estimate the amount of rice "
        r"that enters the hopper from \(t = 0\) to \(t = 8\)",
        LIMITS,
    ),
    "b": (
        r"Use the model \(M\) to estimate the amount of rice that enters the hopper from "
        r"\(t = 0\) to \(t = 8\)",
        [*LIMITS, bound("path", MODEL)],
    ),
    "c": (
        r"Interpret the table entry \(R(4) = 18.524\) in the context of the hopper",
        [bound("stem", r"\(R(<<tab_t2>>) = <<tab_r2>>\)")],
    ),
    "d": (
        r"According to the model \(M\), is the rate at which rice enters the hopper increasing "
        r"or decreasing at \(t = 3\)?",
        [bound("stem", r"\(t = <<d_t>>\)"), bound("path", MODEL)],
    ),
}


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    values = values_of(item, SHARED, PARTS, base=BASE)
    times = [values[name] for name in TIMES]
    rates = [values[name] for name in RATES]
    lo, hi = times[0], times[-1]
    offset, linear, amplitude, divisor = (
        float(values[name]) for name in ("model_a", "model_b", "model_c", "model_d")
    )
    need(divisor > 0, "the sine argument has a positive time divisor")

    def model(t: float) -> float:
        return offset + linear * t + amplitude * math.sin(t / divisor)

    for time, rate in zip(times, rates, strict=True):
        expected = rounded_text(model(float(time)))
        need(rate == Fraction(expected), f"the table at {time}: the model rounds to {expected}")

    # (a) Sum exact rectangle areas. Independently read the printed cells in decimal arithmetic
    # and multiply the mean rate at the left endpoints by the duration of the filling period.
    widths = [right - left for left, right in zip(times[:-1], times[1:], strict=True)]
    need(widths[0] > 0 and len(set(widths)) == 1, "equal positive time intervals")
    amount = sum((w * r for w, r in zip(widths, rates[:-1], strict=True)), Fraction(0))
    table = item["stem"][1]
    printed_times = [Decimal(bc_items.plain_option(cell)) for cell in table["columns"][1:]]
    printed_rates = [Decimal(bc_items.plain_option(cell)) for cell in table["rows"][0][1:]]
    mean = sum(printed_rates[:-1]) / len(widths)
    need(
        amount == Fraction(mean * (printed_times[-1] - printed_times[0])),
        "exact interval areas and mean-times-duration disagree",
    )
    part_a = part_of(item, "a")
    expected = num(amount)
    need(part_a["answer"]["value"] == expected, f"a: exact value must be {expected}")
    need(
        part_a["answer"]["text"] == f"Approximately {expected} kilograms."
        and part_a["rubric"][1]["units"] == "kilograms",
        "a: the accumulated amount and its units in the reference",
    )

    # (b) Evaluate an antiderivative and separately integrate the typed calculator expression.
    part_b = part_of(item, "b")
    expression = filled(MODEL, values)
    integral = follow(part_b, "integral", expression)
    need((integral["from"], integral["to"]) == (num(lo), num(hi)), "b: the path limits")

    def antiderivative(t: float) -> float:
        return offset * t + linear * t**2 / 2 - amplitude * divisor * math.cos(t / divisor)

    integrated = antiderivative(float(hi)) - antiderivative(float(lo))
    numerical = gauss_kronrod(bc_calc_expr.compile_expr(integral["expr"]), float(lo), float(hi))
    # The example rounds the upper cosine coefficient before multiplying. The lower limit is zero.
    need(lo == 0, "b: the premature-rounding example evaluates the lower cosine at zero")
    cosine = math.cos(float(hi) / divisor)
    premature = integrated - amplitude * divisor * (round_half(cosine) - cosine)
    b_record = decimal_part(
        part_b, integrated, numerical, ["closed-form-antiderivative", "typed-quadrature"], premature
    )
    need(
        integral["reads"] == f"estimated inflow in kilograms from t = {num(lo)} to t = {num(hi)}, "
        f"{numerical:.7f} to 7 decimal places",
        "b: the calculator readout or its units",
    )
    need(
        part_b["answer"]["text"] == f"Approximately {rounded_text(integrated)} kilograms."
        and part_b["rubric"][2]["units"] == "kilograms",
        "b: the modeled accumulated amount and its units in the reference",
    )

    # (c) The interpretation is editorial. Confirm it describes the actual tabulated pair.
    part_c = part_of(item, "c")
    interpretation = (
        "Four minutes after the belt starts, rice is entering the hopper at approximately "
        f"{num(values['tab_r2'])} kilograms per minute."
    )
    need(values["tab_t2"] == 4, "c: the stated time and the table time agree")
    need(part_c["answer"] == {"text": interpretation}, "c: the editorial rate interpretation")
    need(
        part_c["solution"][0]["text"].replace(r"\(", "").replace(r"\)", "") == interpretation
        and part_c["rubric"][1]["units"] == "kilograms per minute",
        "c: the contextual reference solution and its rate units",
    )

    # (d) Differentiate analytically and by central differences of the typed calculator function.
    part_d = part_of(item, "d")
    slope_step = follow(part_d, "derivative", expression)
    when = values["d_t"]
    need(lo < when < hi and slope_step["at"] == num(when), "d: the path evaluation time")
    slope = linear + amplitude / divisor * math.cos(float(when) / divisor)
    sampled = derivative(bc_calc_expr.compile_expr(slope_step["expr"]), float(when))
    gap = relative_gap(slope, sampled)
    need(gap <= 1e-9, f"d: the derivative methods differ by {gap}")
    need(slope > 0 and sampled > 0, "d: the positive derivative means the modeled rate increases")
    d_record = record(
        "numeric",
        reference_text(slope),
        ["analytic-derivative", "centered-differences"],
        agreement_text(gap),
        active=True,
        claim={"kind": "sign", "sign": "positive"},
    )
    units = "kilograms per minute per minute"
    need(
        slope_step["reads"] == f"change in modeled inflow rate in {units} at t = {num(when)}, "
        f"{sampled:.7f} to 7 decimal places",
        "d: the calculator readout or its units",
    )
    need(
        when == 3
        and part_d["answer"]["value"] == rounded_text(slope)
        and part_d["answer"]["text"]
        == "At three minutes, the modeled inflow rate is increasing "
        f"at about {rounded_text(slope)} {units}."
        and part_d["rubric"][1]["units"] == units,
        "d: the reference conclusion, derivative, and units",
    )

    return {
        f"{ID}/a": exact_part(expected, ["exact-rectangle-sum", "decimal-mean-times-duration"]),
        f"{ID}/b": b_record,
        f"{ID}/c": record("none"),
        f"{ID}/d": d_record,
    }


def records() -> dict[str, dict[str, Any]]:
    return check(load_yaml(BASE / f"{ID}.yaml"))


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
