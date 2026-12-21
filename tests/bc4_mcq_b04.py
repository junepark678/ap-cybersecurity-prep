"""Author-side checks for Calculus BC form 4 Part B q04–q06."""

from __future__ import annotations

import math
from copy import deepcopy
from typing import Any

import yaml
from apcy import bc_items
from bc4_mcq_b01 import check_error_names
from bc_machine_bc1 import keyed, numeric_options, numeric_record, record
from bc_machine_bc1_n import compiled, key_matches, named_options, path_steps, premature
from bc_machine_forms import CheckFailure, bound, inputs, load, need
from bc_machine_lib import bisect, gauss_kronrod, romberg, round_half

Q04, Q05, Q06 = (f"bc-4-mcq-b-q{i:02}" for i in range(4, 7))
number = bc_items.number_text
T04 = "What is its displacement over this interval, to the nearest thousandth?"
T05 = "What is the absolute error of this approximation, to the nearest thousandth?"
T06 = "What is the estimate, in trees per hour?"


def check_q04(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = load(Q04) if item is None else item
    start, end, power = inputs(
        item,
        "time_start",
        "time_end",
        "power",
        task=T04,
        bindings=[
            bound(
                "stem",
                r"A particle moves along a line with velocity \(v(t)=\cos(t^<<power>>)\) "
                r"for \(<<time_start>>\le t\le <<time_end>>\).",
                "0",
            ),
            bound("path", "cos(x^<<power>>)"),
        ],
    )
    a, b = float(start), float(end)
    need(
        power > 0 and 0 <= a < b and a**power < math.pi / 2 < b**power < 3 * math.pi / 2,
        "exactly one reversal from positive to negative velocity",
    )

    def velocity(t: float) -> float:
        return math.cos(t**power)

    value = gauss_kronrod(velocity, a, b)
    # Use an analytic reversal and independently integrate each signed part with Romberg.
    reversal = (math.pi / 2) ** (1 / power)
    positive = romberg(velocity, a, reversal)
    negative = romberg(velocity, reversal, b)
    result = numeric_record(
        value, positive + negative, ["gauss-kronrod-on-whole-interval", "romberg-on-signed-pieces"]
    )
    key_matches(item, value)
    named_options(
        item,
        {
            "A": (b - a) * (velocity(a) + velocity(b)) / 2,
            "B": gauss_kronrod(lambda t: math.cos(t) ** power, a, b),
            "D": positive - negative,
        },
    )
    check_error_names(
        item,
        {
            "A": "use-mean-endpoint-velocity",
            "B": "square-cosine-instead-of-time",
            "D": "total-distance-instead",
        },
    )
    root, integral = path_steps(item, ["root", "integral"])
    need(
        root["expr"] == integral["expr"] == f"cos(x^{number(power)})",
        "calculator uses the bound velocity",
    )
    need(root["interval"] == [number(start), number(end)], "root search uses the motion interval")
    need(
        integral["from"] == number(start) and integral["to"] == number(end),
        "integration uses the motion interval",
    )
    typed = compiled(integral["expr"])
    found = bisect(typed, *map(float, root["interval"]))
    need(abs(found - reversal) < 1e-9, "calculator root and analytic reversal agree")
    need(
        root["reads"] == f"The velocity changes sign at approximately {found:.6f}.", "root readout"
    )
    computed = gauss_kronrod(typed, float(integral["from"]), float(integral["to"]))
    key_matches(item, computed)
    need(
        integral["reads"] == f"The signed displacement is approximately {computed:.6f}.",
        "integral readout",
    )
    split = round_half(found)
    premature(
        round_half(romberg(velocity, a, split)) + round_half(romberg(velocity, split, b)), item
    )
    need(item["key"] == item["slot"]["planned_key"] == "C", "the frozen numeric key")
    need(item["slot"]["check"] == "numeric", "q04 is a numeric check")
    return result


def check_q05(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = load(Q05) if item is None else item
    lo, hi, panels = inputs(
        item,
        "lower",
        "upper",
        "panels",
        task=T05,
        bindings=[
            bound(
                "stem",
                r"The trapezoidal rule with \(<<panels>>\) equal subintervals "
                r"is used to approximate \(\int_<<lower>>^{<<upper>>} e^x\,dx\).",
                "0",
            ),
            bound("path", "exp(x)"),
        ],
    )
    need(lo < hi and panels.denominator == 1 and panels > 1, "at least two equal panels")
    width = (hi - lo) / panels
    nodes = [lo + i * width for i in range(int(panels) + 1)]
    points = [float(x) for x in nodes]
    edges = list(zip(points[:-1], points[1:], strict=True))
    w = float(width)
    heights = [math.exp(x) for x in points]
    trapezoid = w * ((heights[0] + heights[-1]) / 2 + math.fsum(heights[1:-1]))
    exact = math.exp(float(hi)) - math.exp(float(lo))
    error = abs(trapezoid - exact)

    # Integrate each secant's pointwise error. This route does not use a
    # trapezoidal sum or subtract the exponential antiderivative values.
    def gap(left: float, right: float) -> float:
        left_height = math.exp(left)
        slope = left_height * math.expm1(right - left) / (right - left)
        return gauss_kronrod(lambda x: left_height + slope * (x - left) - math.exp(x), left, right)

    integrated_gap = math.fsum(gap(left, right) for left, right in edges)
    result = numeric_record(error, integrated_gap, ["sum-minus-integral", "integrated-secant-gap"])
    key_matches(item, error)
    midpoint_sum = w * math.fsum(math.exp((a + b) / 2) for a, b in edges)
    left_sum = w * math.fsum(heights[:-1])
    one_trapezoid = float(hi - lo) * (heights[0] + heights[-1]) / 2
    named_options(
        item,
        {
            "A": abs(midpoint_sum - exact),
            "C": abs(left_sum - exact),
            "D": abs(one_trapezoid - exact),
        },
    )
    check_error_names(
        item, {"A": "use-midpoint-rule", "C": "use-left-endpoint-rule", "D": "use-one-trapezoid"}
    )
    integral, evaluate = path_steps(item, ["integral", "evaluate"])
    need(
        integral["expr"] == "exp(x)"
        and integral["from"] == number(lo)
        and integral["to"] == number(hi),
        "calculator integrates the specified function and bounds",
    )
    inner_nodes = "+".join(f"exp({number(x)})" for x in nodes[1:-1])
    need(
        evaluate["expr"]
        == f"{number(width)}*((exp({number(lo)})+exp({number(hi)}))/2+{inner_nodes})",
        "calculator uses the actual width, nodes, and endpoint weights",
    )
    typed_integral = romberg(
        compiled(integral["expr"]), float(integral["from"]), float(integral["to"])
    )
    typed_trapezoid = compiled(evaluate["expr"])(0)
    key_matches(item, abs(typed_trapezoid - typed_integral))
    need(
        integral["reads"] == f"The definite integral is approximately {typed_integral:.6f}.",
        "integral readout",
    )
    need(
        evaluate["reads"]
        == f"The four-panel trapezoidal estimate is approximately {typed_trapezoid:.6f}.",
        "trapezoidal estimate readout",
    )
    rounded_heights = [round_half(height) for height in heights]
    rounded_sum = round_half(
        round_half(w)
        * (
            round_half((rounded_heights[0] + rounded_heights[-1]) / 2)
            + math.fsum(rounded_heights[1:-1])
        )
    )
    premature(abs(rounded_sum - round_half(typed_integral)), item)
    need(item["key"] == item["slot"]["planned_key"] == "B", "the frozen numeric key")
    need(item["slot"]["check"] == "numeric", "q05 is a numeric check")
    return result


ESTIMATE = (
    "Use the average rate of change over the recorded interval to estimate how fast the number "
    "of young trees was increasing halfway through that interval."
)


def check_q06(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = load(Q06) if item is None else item
    t0, t1, c0, c1 = inputs(
        item,
        "time_start",
        "time_end",
        "count_start",
        "count_end",
        task=T06,
        bindings=[
            bound("stem", ESTIMATE, "2"),
            bound("stem", "Time (hours)", "1.columns.0"),
            bound("stem", "<<time_start>>", "1.columns.1"),
            bound("stem", "<<time_end>>", "1.columns.2"),
            bound("stem", "Number of young trees", "1.rows.0.0"),
            bound("stem", "<<count_start>>", "1.rows.0.1"),
            bound("stem", "<<count_end>>", "1.rows.0.2"),
        ],
    )
    table = item["stem"][1]
    need(table["alt"] == bc_items.table_alt(table), "table description matches measured values")
    need(0 < t0 < t1 and 0 <= c0 < c1, "chronological measurements of an increasing count")
    rate = (c1 - c0) / (t1 - t0)

    # Solve the normal equation for the best-fit line on the actual observations.
    # With two distinct times its secant and midpoint rate agree exactly.
    times, counts = (t0, t1), (c0, c1)
    mean_time, mean_count = sum(times) / len(times), sum(counts) / len(counts)
    covariance = sum((t - mean_time) * (c - mean_count) for t, c in zip(times, counts, strict=True))
    spread = sum((t - mean_time) ** 2 for t in times)
    need(covariance / spread == rate, "exact secant and fitted line rates agree")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == rate])
    expected = {"A": (c1 - c0) / t1, "C": (c0 / t0 + c1 / t1) / 2, "D": c1 - c0}
    need({k: opts[k] for k in expected} == expected, "the three wrong table calculations")
    check_error_names(
        item,
        {
            "A": "divide-by-total-time",
            "C": "average-count-to-time-ratios",
            "D": "use-total-increase",
        },
    )
    need(item["key"] == item["slot"]["planned_key"] == "B", "the frozen exact key")
    need(item["slot"]["check"] == "exact", "q06 is an exact check")
    return record(
        "exact", str(rate), ["secant-slope-quotient", "centered-least-squares-slope"], "0"
    )


CHECKS = {Q04: check_q04, Q05: check_q05, Q06: check_q06}


def mutation_checks() -> None:
    for item_id, parameter in ((Q04, "time_end"), (Q05, "panels"), (Q06, "count_end")):
        original = load(item_id)
        wrong_key = original["distractors"][0]["option"]
        variants = [
            {**original, "key": wrong_key},
            {**original, "params": {**original["params"], parameter: 9}},
            *[
                {**original, "options": {**original["options"], letter: r"\(99\)"}}
                for letter in original["options"]
            ],
        ]
        changed = deepcopy(original)
        changed["distractors"][0]["error"] = "unrelated-error"
        variants.append(changed)
        if "calculator_path" in original:
            changed = deepcopy(original)
            changed["calculator_path"][-1]["reads"] = "Incorrect calculator readout."
            variants.append(changed)
            changed = deepcopy(original)
            step = changed["calculator_path"][-1]
            if step["op"] == "integral":
                step["to"] = "2"
            else:
                step["expr"] = "exp(2.5)"
            variants.append(changed)
        for changed in variants:
            try:
                CHECKS[item_id](changed)
            except CheckFailure:
                continue
            raise AssertionError(
                f"{item_id} accepted a changed key, choice, input or calculator step"
            )

    # Propagate the input change all the way to the printed value and its table
    # description. It must reach the arithmetic check with valid bindings.
    changed = load(Q06)
    changed["params"]["count_end"] = 239
    table = changed["stem"][1]
    table["rows"][0][2] = "239"
    table["alt"] = bc_items.table_alt(table)
    try:
        check_q06(changed)
    except CheckFailure as error:
        need("the keyed option" in str(error), "the changed table reaches the arithmetic")
    else:
        raise AssertionError(f"{Q06} accepted a stale key after a bound measurement change")


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {item_id: checker() for item_id, checker in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
