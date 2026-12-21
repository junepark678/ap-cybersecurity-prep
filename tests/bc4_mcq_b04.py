"""Independent checks for Calculus BC form 4 Part B q04–q06."""

from __future__ import annotations

import math
from copy import deepcopy
from fractions import Fraction
from typing import Any

import yaml
from apcy import bc_items
from bc_machine_bc1 import keyed, numeric_options, record
from bc_machine_forms import CheckFailure, bound, inputs, load, need
from bc_machine_lib import gauss_kronrod, rounded_text, rounds_stably

Q04 = "bc-4-mcq-b-q04"
Q05 = "bc-4-mcq-b-q05"
Q06 = "bc-4-mcq-b-q06"
T04 = "What is its displacement over this interval, to the nearest thousandth?"
T05 = "What is the absolute error of this approximation, to the nearest thousandth?"
T06 = "What was the average rate of change in the number of young trees over the recorded interval, in trees per hour?"


def checked_inputs(
    item: dict[str, Any],
    names: tuple[str, ...],
    task: str,
    stem: str,
    path: list[str] | None = None,
) -> list[Fraction]:
    bindings = [bound("stem", stem, "0")]
    bindings.extend(bound("path", expr) for expr in (path or []))
    return inputs(item, *names, task=task, bindings=bindings)


def check_q04(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q04)
    start, end, power = inputs(
        item,
        "time_start",
        "time_end",
        "power",
        task=T04,
        bindings=[
            bound(
                "stem",
                "A particle moves along a line with velocity equal to cosine of t to the power 2 from time <<time_start>> to time <<time_end>>.",
                "0",
            ),
            bound("path", "cos(x^<<power>>)"),
        ],
    )
    need((start, end, power) == (0, Fraction(3, 2), 2), "bound particle motion parameters")
    need(
        item["slot"]["check"] == "numeric" and item["key"] == item["slot"]["planned_key"] == "C",
        "frozen numeric check and key",
    )
    a, b = float(start), float(end)
    f = lambda x: math.cos(x ** int(power))
    value = gauss_kronrod(f, a, b)
    # Fresnel C gives an independent special-function evaluation via adaptive integration after t²=u.
    transformed = gauss_kronrod(
        lambda u: math.cos(u) / (2 * math.sqrt(u)), 1e-12, b**2
    ) + math.sqrt(1e-12)
    path = item["calculator_path"]
    root = math.sqrt(math.pi / 2)
    need(path[0]["expr"] == "cos(x^2)" and path[0]["op"] == "root", "root calculator path")
    need(
        path[0]["reads"] == f"The velocity changes sign at approximately {root:.3f}.",
        "root readout",
    )
    need(
        path[1]["expr"] == "cos(x^2)" and path[1]["from"] == "0" and path[1]["to"] == "1.5",
        "integral calculator path",
    )
    need(
        path[1]["reads"] == f"The signed displacement is approximately {value:.6f}.",
        "integral readout",
    )
    options = numeric_options(item)
    keyed(
        item,
        [
            k
            for k, v in options.items()
            if rounded_text(value) == bc_items.plain_option(item["options"][k])
        ],
    )
    positive = gauss_kronrod(f, 0, root)
    negative_magnitude = gauss_kronrod(lambda x: -f(x), root, b)
    errors = {
        "A": positive,
        "B": positive - 2 * negative_magnitude,
        "D": positive + negative_magnitude,
    }
    for key, calc in errors.items():
        need(
            rounded_text(calc) == bc_items.plain_option(item["options"][key]),
            f"q04 distractor {key} method",
        )
    need(rounds_stably(value), "q04 rounding is stable")
    need(abs(value - transformed) < 2e-8, "direct and transformed integrals disagree")
    return record(
        "numeric",
        f"{value:.9f}",
        ["adaptive-signed-integral", "square-substitution-integral"],
        "stable",
        active=True,
    )


def check_q05(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q05)
    lo, hi, panels = inputs(
        item,
        "lower",
        "upper",
        "panels",
        task=T05,
        bindings=[
            bound(
                "stem",
                "For f(x)=e^x on the interval from <<lower>> to <<upper>>, the trapezoidal rule with <<panels>> equal subintervals approximates the integral of e^x from <<lower>> to <<upper>>. What is the absolute error of this approximation, to the nearest thousandth?",
                "0",
            ),
            bound("path", "(1/<<panels>>)*((1+exp(1))/2+exp(1/4)+exp(1/2)+exp(3/4))"),
            bound("path", "exp(x)"),
        ],
    )
    need((lo, hi, panels) == (0, 1, 4), "bound trapezoid parameters")
    need(
        item["slot"]["check"] == "numeric" and item["key"] == item["slot"]["planned_key"] == "B",
        "frozen numeric check and key",
    )
    exact = math.expm1(1)
    width = float(hi - lo) / int(panels)
    trap = width * (
        (math.exp(float(lo)) + math.exp(float(hi))) / 2
        + sum(math.exp(float(lo) + i * width) for i in range(1, int(panels)))
    )
    error = abs(trap - exact)
    path = item["calculator_path"]
    need(
        path[0]["expr"] == "exp(x)"
        and path[0]["reads"] == f"The exact integral is approximately {exact:.6f}.",
        "exact integral readout",
    )
    need(
        path[1]["expr"] == "(1/4)*((1+exp(1))/2+exp(1/4)+exp(1/2)+exp(3/4))"
        and path[1]["reads"] == f"The four-panel trapezoidal estimate is approximately {trap:.6f}.",
        "trapezoid readout",
    )
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == Fraction(9, 1000)])
    distractors = {"A": -error, "C": 2 * error, "D": abs((1 + math.exp(1)) / 2 - exact)}
    for key, calc in distractors.items():
        need(
            rounded_text(calc) == bc_items.plain_option(item["options"][key]),
            f"q05 distractor {key} method",
        )
    need(rounds_stably(error) and abs(error - 0.008940076) < 1e-9, "absolute error rounding")
    return record(
        "numeric",
        f"{error:.9f}",
        ["composite-trapezoid-and-antiderivative", "calculator-node-sum-and-integral"],
        "stable",
        active=True,
    )


def check_q06(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q06)
    t0, t1, c0, c1 = inputs(
        item,
        "time_start",
        "time_end",
        "count_start",
        "count_end",
        task=T06,
        bindings=[
            bound("stem", "Time (hours)", "1.columns.0"),
            bound("stem", "<<time_start>>", "1.columns.1"),
            bound("stem", "<<time_end>>", "1.columns.2"),
            bound("stem", "Number of young trees", "1.rows.0.0"),
            bound("stem", "<<count_start>>", "1.rows.0.1"),
            bound("stem", "<<count_end>>", "1.rows.0.2"),
        ],
    )
    need((t0, t1, c0, c1) == (2, 5, 140, 230), "bound table values")
    need(
        item["slot"]["check"] == "exact" and item["key"] == item["slot"]["planned_key"] == "B",
        "frozen exact check and key",
    )
    rate = (c1 - c0) / (t1 - t0)
    # Secant slope and constant-rate reconstruction are independent interpretations.
    reconstructed = c0 + rate * (t1 - t0)
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == rate])
    expected = {
        "A": Fraction(c1 - c0, t1),
        "C": Fraction(c0 + c1, 2),
        "D": Fraction((c1 - c0) * (t1 - t0)),
    }
    for k, value in expected.items():
        need(opts[k] == value, f"q06 distractor {k} method")
    need(reconstructed == c1, "constant-rate reconstruction")
    return record("exact", str(rate), ["secant-slope-quotient", "constant-rate-reconstruction"])


CHECKS = {Q04: check_q04, Q05: check_q05, Q06: check_q06}


def mutation_checks() -> None:
    for item_id, check, parameter in (
        (Q04, check_q04, "time_end"),
        (Q05, check_q05, "panels"),
        (Q06, check_q06, "count_end"),
    ):
        original = load(item_id)
        changed = deepcopy(original)
        changed["key"] = "A" if original["key"] != "A" else "B"
        try:
            check(changed)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a changed key")
        changed = deepcopy(original)
        changed["params"][parameter] = Fraction(str(changed["params"][parameter])) + 1
        try:
            check(changed)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a changed parameter")


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {item_id: check() for item_id, check in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
