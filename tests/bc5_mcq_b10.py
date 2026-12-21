"""Independent checks for Calculus BC form 5 Part B q10–q11."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from typing import Any

import yaml
from bc_machine_bc1 import keyed, record
from bc_machine_forms import CheckFailure, bound, inputs, load, need, spec_of

Q10 = "bc-5-mcq-b-q10"
Q11 = "bc-5-mcq-b-q11"
TASK10 = r"What does the graph indicate about the amount of water at \(t=1\)?"
TASK11 = (
    "Use a left Riemann sum with the four subintervals of width 1 minute from "
    "t=0 to t=4 to estimate the total amount delivered, in liters."
)


def check_q10(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q10)
    time, coefficient, peak, height = inputs(
        item,
        "time",
        "quadratic",
        "peak",
        "height",
        task=TASK10,
        bindings=[
            bound(
                "stem",
                (
                    "The graph shows \\(V(t)=5-(t-2)^2\\), the amount of water in liters "
                    "in a reservoir \\(t\\) hours after a pump is switched on. The horizontal "
                    "axis is time \\(t\\) in hours, and the vertical axis is amount "
                    "\\(V(t)\\) in liters. What does the graph indicate "
                    "about the amount of water at \\(t=<<time>>\\)?"
                ),
                "1",
            ),
            bound("figure", "-<<quadratic>>*(x-<<peak>>)^2+<<height>>", "curves.v.expr"),
            bound("figure", "V(t)", "curves.v.label"),
        ],
    )
    need((time, coefficient, peak, height) == (1, 1, 2, 5), "frozen graph parameters")
    need(item["slot"]["check"] == "editorial", "q10 uses its planned editorial check")
    spec = spec_of(item)
    expr = f"-{coefficient}*(x-{peak})^2+{height}"
    need(spec["curves"][0]["expr"] == expr, "figure equation matches bound parameters")
    need(spec["curves"][0]["domain"] == [0, 4], "graph covers the stated reservoir interval")

    # Algebraic route: value, first derivative, and second derivative at the time.
    x = time
    value = -coefficient * (x - peak) ** 2 + height
    slope = -2 * coefficient * (x - peak)
    concavity = -2 * coefficient
    # Graph route: compare neighboring heights and their secant slopes.
    h = Fraction(1, 2)

    def f(z: Fraction) -> Fraction:
        return -coefficient * (z - peak) ** 2 + height

    left_rise = f(x) - f(x - h)
    right_rise = f(x + h) - f(x)
    need(
        value > 0 and slope > 0 and concavity < 0,
        "at the target the amount is positive, rising, and concave down",
    )
    need(left_rise > right_rise > 0, "nearby graph secants rise with decreasing positive slopes")
    need(
        item["options"]
        == {
            "A": r"At \(t=1\), \(V(t)\) is positive and decreasing at an increasing rate.",
            "B": r"At \(t=1\), \(V(t)\) is increasing, but its rate of increase is decreasing.",
            "C": r"At \(t=1\), \(V(t)\) is negative and increasing.",
            "D": r"At \(t=1\), \(V(t)\) is positive and constant near that time.",
        },
        "all graph interpretation choices",
    )
    keyed(item, ["B"])
    need(item["key"] == item["slot"]["planned_key"] == "B", "key matches frozen plan")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "reverse-concavity-effect",
            "C": "below-axis-and-rising",
            "D": "confuse-positive-with-constant",
        },
        "each distractor names its mathematical error",
    )
    return record("none")


def check_q11(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q11)
    start, t1, t2, t3, end, width, r0, r1, r2, r3, r4 = inputs(
        item,
        "start",
        "t1",
        "t2",
        "t3",
        "end",
        "width",
        "r0",
        "r1",
        "r2",
        "r3",
        "r4",
        task=TASK11,
        bindings=[
            bound(
                "stem",
                (
                    "A greenhouse drip line delivers water at rates shown below, where t is "
                    "minutes after the valve opens. Use a left Riemann sum with the four "
                    "subintervals of width <<width>> minute from t=<<start>> to t=<<end>> to "
                    "estimate the total amount delivered, in liters."
                ),
                "0",
            ),
            bound(
                "stem",
                (
                    "Table values: at times <<start>>, <<t1>>, <<t2>>, <<t3>>, and <<end>> "
                    "minutes, rates are <<r0>>, <<r1>>, <<r2>>, <<r3>>, and <<r4>> liters "
                    "per minute, respectively."
                ),
                "1",
            ),
        ],
    )
    need(
        (start, t1, t2, t3, end, width, r0, r1, r2, r3, r4) == (0, 1, 2, 3, 4, 1, 2, 3, 4, 5, 6),
        "frozen left-sum inputs",
    )
    need(
        (t1 - start, t2 - t1, t3 - t2, end - t3) == (width,) * 4,
        "four adjacent intervals have the stated width",
    )
    # Rectangle sum and grouped pairing are independent arithmetic routes.
    left_sum = width * (r0 + r1 + r2 + r3)
    grouped_sum = width * ((r0 + r3) + (r1 + r2))
    need(left_sum == grouped_sum == 14, "two left-endpoint calculations agree")
    need(
        item["options"] == {"A": r"\(12\)", "B": r"\(14\)", "C": r"\(16\)", "D": r"\(18\)"},
        "all numerical choices match the named errors and required order",
    )
    keyed(item, [k for k, v in item["options"].items() if v == r"\(14\)"])
    need(item["key"] == item["slot"]["planned_key"] == "B", "key matches frozen plan")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "omit-first-interval",
            "C": "trapezoidal-average",
            "D": "use-right-endpoints",
        },
        "each distractor names its endpoint or interval error",
    )
    need(
        width * (r1 + r2 + r3) == 12
        and width * ((r0 + r4) / 2 + r1 + r2 + r3) == 16
        and width * (r1 + r2 + r3 + r4) == 18,
        "omitted-interval, trapezoidal, and right-endpoint distractors",
    )
    need(
        item["solution"][0]["text"].find("(2+3+4+5)(1)=14") >= 0,
        "solution shows the left-sum calculation",
    )
    return record("exact", "14", ["left-endpoint-rectangle-sum", "grouped-left-endpoint-sum"])


def mutation_checks() -> None:
    for item_id, check, param, bad in (
        (Q10, check_q10, "time", 3),
        (Q11, check_q11, "r0", 6),
    ):
        original = load(item_id)
        changed = deepcopy(original)
        changed["params"][param] = bad
        try:
            check(changed)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted changed parameter {param}")
        changed = deepcopy(original)
        changed["key"] = "A" if original["key"] != "A" else "B"
        try:
            check(changed)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted changed key")


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {Q10: check_q10(), Q11: check_q11()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
