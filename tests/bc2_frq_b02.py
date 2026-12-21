"""Two independent checks for every part of BC-2 free-response B02."""

from __future__ import annotations

import math
from typing import Any

from apcy import bc_calc_expr
from bc_machine_bc1 import num, record
from bc_machine_forms import _form_items, bound, load, need, spec_of
from bc_machine_frq import PartConstants, values_of

ID = "bc-2-frq-b-q02"
SHARED = [
    bound(
        "stem",
        "room held at a constant temperature of <<ambient>> degrees Celsius.",
    ),
    bound(
        "stem",
        "The temperature satisfies the differential equation dT/dt = −(T − <<ambient>>)/"
        "<<cooling_time>>" + ",",
    ),
    bound("stem", "and at t = <<start_time>> the probe reads T = <<initial_temp>>."),
    bound("figure", "-(y-<<ambient>>)/<<cooling_time>>", "field.expr"),
]
PARTS: PartConstants = {
    "a": (
        "Is the tank temperature increasing, decreasing, or constant when it is above room "
        "temperature",
        [],
    ),
    "b": (
        "Write the equation of the tangent line to the temperature solution at the initial time. "
        "Show how you found the slope and state its units.",
        [],
    ),
    "c": (
        "Solve the differential equation for T as a function of t, using the initial condition",
        [],
    ),
    "d": (
        "Find the horizontal asymptote of the cumulative temperature drop D(t) as t increases "
        "without bound",
        [],
    ),
}


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    v = values_of(item, SHARED, PARTS, base=_form_items(ID))
    ambient, tau, initial, start = (
        v[n] for n in ("ambient", "cooling_time", "initial_temp", "start_time")
    )
    need(
        tau > 0 and initial > ambient, "positive cooling time and initial temperature above ambient"
    )

    spec = spec_of(item)
    field = spec["field"]
    need(
        field["expr"] == f"-(y-{num(ambient)})/{num(tau)}", "figure uses the differential equation"
    )
    xs, ys = field["lattice"]["x"], field["lattice"]["y"]
    need(
        xs == [0, 10] and ys == [18, 22],
        "figure covers an interval and temperatures around equilibrium",
    )
    field_slope = bc_calc_expr.compile_expr(field["expr"], variables=("x", "y"))
    for temp in range(18, 23):
        expected = -(temp - float(ambient)) / float(tau)
        for time in range(11):
            actual = field_slope(time, temp)
            need(abs(actual - expected) < 1e-12, f"field slope at (t={time}, T={temp})")

    initial_slope = -(initial - ambient) / tau
    a = item["parts"][0]
    need(
        a["answer"]["text"]
        == "Above room temperature the temperature decreases; the equilibrium at room "
        "temperature is stable.",
        "a: field interpretation",
    )
    need(
        initial > ys[-1] and initial_slope < 0,
        "a: the equation gives cooling even at the initial temperature outside the field",
    )
    need(
        field_slope(float(start), float(ambient - 1)) > 0
        and field_slope(float(start), float(ambient)) == 0
        and field_slope(float(start), float(ambient + 1)) < 0,
        "a: nearby field slopes point toward the equilibrium from both sides",
    )

    b = item["parts"][1]
    point_slope = f"T − {num(initial)} = {num(initial_slope)}(t − {num(start)})"
    intercept_form = f"T = {num(initial_slope)}t + {num(initial - initial_slope * start)}"
    need(
        initial_slope == -6 and start == 0 and initial == 80 and ambient == 20 and tau == 10,
        "b: expected tangent-line key",
    )
    need(b["answer"]["text"] == "T = 80 − 6t", "b: tangent line answer")
    need(
        point_slope == "T − 80 = -6(t − 0)" and intercept_form == "T = -6t + 80",
        "b: independent tangent forms agree with answer",
    )

    c = item["parts"][2]
    coefficient = initial - ambient
    expression = float(ambient) + float(coefficient) * math.exp(-float(start) / float(tau))
    need(expression == float(initial), "c: exponential solution satisfies the initial condition")
    for t in (float(start), float(start + 1), float(start + 4)):
        value = float(ambient) + float(coefficient) * math.exp(-(t - float(start)) / float(tau))
        derivative = -(value - float(ambient)) / float(tau)
        analytic = -float(coefficient) / float(tau) * math.exp(-(t - float(start)) / float(tau))
        need(
            abs(derivative - analytic) < 1e-12,
            f"c: solution satisfies differential equation at t={t}",
        )
    need(c["answer"]["text"] == "\\(T(t) = 20 + 60e^{-t/10}\\)", "c: explicit solution key")
    need(
        len(c["methods"]) == 2
        and c["rubric"][0]["kind"] == "setup"
        and c["rubric"][-1]["kind"] == "justification",
        "c: methods and rubric cover solution",
    )
    need(
        "coefficient 60" in c["rubric"][2]["earns"] and "20 + 60e" in c["rubric"][3]["earns"],
        "c: rubric values match the solved model",
    )

    d = item["parts"][3]
    need(math.exp(-1000 / float(tau)) < 1e-12, "d: exponential term tends to zero")
    drop_limit = float(initial) - float(ambient)
    need(drop_limit == 60, "d: cumulative cooling has the expected 60-degree limit")
    need(
        "D(t)=60(1-e^{-t/10})" in d["answer"]["text"]
        and "\\lim_{t\\to\\infty}D(t)" in d["answer"]["text"]
        and "=60" in d["answer"]["text"]
        and "degrees Celsius" in d["answer"]["text"],
        "d: cumulative temperature-drop limit and units",
    )
    need(
        len(d["rubric"]) == 1
        and "solution" in d["rubric"][0]["earns"]
        and "60 degrees Celsius" in d["rubric"][0]["earns"]
        and "total temperature drop" in d["rubric"][0]["earns"]
        and "independently" in d["rubric"][0]["earns"]
        and "incorrect model earns no credit" in d["rubric"][0]["not_earned"]
        and "20-degree room temperature" in d["rubric"][0]["not_earned"]
        and "total temperature drop" in d["rubric"][0]["examples"]["earning"]["verdict"]
        and "equilibrium temperature" in d["rubric"][0]["examples"]["not_earning"]["verdict"],
        "d: one-point rubric and examples target cumulative cooling",
    )
    return {
        f"{ID}/a": record("none"),
        f"{ID}/b": record(
            "structural",
            "T = 80 − 6t",
            ["initial-rate-substitution", "point-slope-linearization"],
            "0",
        ),
        f"{ID}/c": record(
            "structural",
            "T(t) = 20 + 60e^(−t/10)",
            ["separate-and-integrate", "shifted-exponential-recognition"],
            "0",
        ),
        f"{ID}/d": record("none"),
    }


def records() -> dict[str, dict[str, Any]]:
    return check(load(ID))


if __name__ == "__main__":
    import yaml

    print(yaml.safe_dump(records(), sort_keys=False), end="")
