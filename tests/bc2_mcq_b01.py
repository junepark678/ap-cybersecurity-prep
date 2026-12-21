"""Author-side machine records for Calculus BC form 2, Section I Part B, q01–q04."""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any

import yaml
from apcy.bc_items import param_values, render_binding
from bc_machine_bc1 import keyed, num, numeric_record
from bc_machine_bc1_e import exact
from bc_machine_bc1_n import compiled, guarded, named_options, option_text, path_steps, premature
from bc_machine_forms import bound, inputs, load, need
from bc_machine_lib import bisect, close, derivative, gauss_kronrod, round_half, rounded_text


def read(number: int, *names: str) -> tuple[dict[str, Any], list[Fraction]]:
    item = load(f"bc-2-mcq-b-q{number:02}")
    task_template, bindings = STEM[number]
    task = render_binding(task_template, param_values(item))
    return item, inputs(item, *names, task=task, bindings=bindings)


def numeric(
    item: dict[str, Any],
    value: float,
    second: float,
    methods: list[str],
    errors: dict[str, float],
    typed: float,
    rounded_intermediate: float,
) -> dict[str, Any]:
    machine = numeric_record(value, second, methods)
    matching = [
        letter for letter in item["options"] if option_text(item, letter) == machine["rounded"]
    ]
    keyed(item, matching)
    distractors = {entry["option"]: entry["error"] for entry in item["distractors"]}
    need(
        distractors.keys() == item["options"].keys() - set(matching)
        and sorted(distractors.values()) == sorted(errors),
        "each wrong option needs its own computed error",
    )
    named_options(item, {letter: errors[error] for letter, error in distractors.items()})
    need(close(typed, value), f"calculator path gives {typed}, expected {value}")
    need(rounded_text(typed) == machine["rounded"], "calculator path gives a different option")
    premature(rounded_intermediate, item)
    return machine


def typed_integral(item: dict[str, Any], expr: str, lower: str, upper: str) -> float:
    (step,) = path_steps(item, ["integral"])
    need(
        (step["expr"], step["from"], step["to"]) == (expr, lower, upper),
        "calculator integrand or bounds differ from the setup",
    )
    start, stop = (compiled(step[key])(0) for key in ("from", "to"))
    return gauss_kronrod(compiled(step["expr"]), start, stop)


@guarded
def check_q01() -> dict[str, Any]:
    item, (power, divisor, lower, upper) = read(1, "power", "denominator", "lower", "upper")
    need(power == 2 and divisor > 0 and lower < upper, "the graph must be quadratic on an interval")
    a, b = float(lower), float(upper)
    k = float(power / divisor)
    length = gauss_kronrod(lambda x: math.hypot(1, k * x), a, b)

    # Substitute kx = sinh(u) to integrate sqrt(1 + (kx)^2) exactly.
    def primitive(x: float) -> float:
        return (x * math.hypot(1, k * x) + math.asinh(k * x) / k) / 2

    rise = float((upper**2 - lower**2) / divisor)
    width = b - a
    rounded_k = round_half(k)
    return numeric(
        item,
        length,
        primitive(b) - primitive(a),
        ["arc-length-quadrature", "arc-length-antiderivative"],
        {
            "integrate-the-derivative": rise,
            "measure-the-chord": math.hypot(width, rise),
            "drop-the-square-root": width + k**2 * (b**3 - a**3) / 3,
        },
        typed_integral(item, f"sqrt(1+({num(power)}*x/{num(divisor)})^2)", num(lower), num(upper)),
        gauss_kronrod(lambda x: math.hypot(1, rounded_k * x), a, b),
    )


@guarded
def check_q02() -> dict[str, Any]:
    item, (lower, upper, integral_f, integral_g, a, b) = read(
        2, "lower", "upper", "integral_f", "integral_g", "coefficient_f", "coefficient_g"
    )
    need(lower < upper and a > 0 and b < 0, "the interval and coefficient signs must match")
    answer = a * integral_f + b * integral_g

    # By the FTC, normalize F to zero at the lower end and G to zero at the
    # upper end. Take the endpoint difference of the antiderivative aF + bG.
    left = (Fraction(0), -integral_g)
    right = (integral_f, Fraction(0))
    change = (a * right[0] + b * right[1]) - (a * left[0] + b * left[1])
    need(change == answer, "linearity and the antiderivative change must agree exactly")
    return exact(
        item,
        answer,
        float(change),
        ("integral-linearity", "antiderivative-endpoint-change"),
        {
            "swap-the-coefficients": b * integral_f + a * integral_g,
            "use-the-magnitude-of-the-second-integral": a * integral_f + b * abs(integral_g),
            "omit-the-second-term": a * integral_f,
        },
    )


@guarded
def check_q03() -> dict[str, Any]:
    item, (lower, divisor) = read(3, "lower", "half_pi_denominator")
    a, b = float(lower), math.pi / float(divisor)
    probe = Fraction(1)
    need(0 <= a < probe < b <= math.pi / 2, "the probe must lie inside the first-quadrant arc")
    slope = (math.sin(b) - math.sin(a)) / (b - a)
    answer = math.acos(slope)
    numerical_root = bisect(lambda x: derivative(math.sin, x) - slope, a, b)

    sample, root = path_steps(item, ["derivative", "root"])
    need((sample["expr"], sample["at"]) == ("sin(x)", num(probe)), "derivative probe differs")
    need(
        (root["expr"], root["interval"]) == (f"cos(x)-{num(divisor)}/pi", [num(lower), num(probe)]),
        "typed root equation or bracket differs",
    )
    f = compiled(sample["expr"])
    trial = compiled(sample["at"])(0)
    slope_at_trial = derivative(f, trial)
    initial_slope = math.cos(a)
    need(close(slope_at_trial, math.cos(trial)), "the derivative probe gives the wrong slope")
    need(slope_at_trial < slope < initial_slope, "the trial slope does not bound the target")
    bracket = [compiled(endpoint)(0) for endpoint in root["interval"]]
    return numeric(
        item,
        answer,
        numerical_root,
        ["inverse-cosine", "bisect-numerical-derivative"],
        {
            "equate-function-to-secant-slope": math.asin(slope),
            "use-the-interval-midpoint": (a + b) / 2,
            "equate-slope-drop-to-secant-slope": math.acos(initial_slope - slope),
        },
        bisect(compiled(root["expr"]), *bracket),
        math.acos(round_half(slope)),
    )


@guarded
def check_q04() -> dict[str, Any]:
    item, (initial, lower, frequency, divisor) = read(
        4, "initial_value", "lower", "frequency", "half_pi_denominator"
    )
    a, b = float(lower), math.pi / float(divisor)
    k, start = float(frequency), float(initial)
    need(a < b and k > 0, "the bounds must be ordered and the frequency positive")

    def rate(x: float) -> float:
        return math.cos(k * x) + x

    change = gauss_kronrod(rate, a, b)
    constant = start - (math.sin(k * a) / k + a**2 / 2)
    at_upper = math.sin(k * b) / k + b**2 / 2 + constant
    wrong_cosine_change = (math.cos(k * b) - math.cos(k * a)) / k
    return numeric(
        item,
        start + change,
        at_upper,
        ["integrate-the-rate", "antiderivative-with-initial-value"],
        {
            "omit-the-initial-value": change,
            "retain-cosine-in-the-antiderivative": start + wrong_cosine_change + (b**2 - a**2) / 2,
            "add-the-final-derivative": start + rate(b),
        },
        start
        + typed_integral(item, f"cos({num(frequency)}*x)+x", num(lower), f"pi/{num(divisor)}"),
        start + round_half(change),
    )


CHECKS = {
    f"bc-2-mcq-b-q{number:02}": check
    for number, check in enumerate((check_q01, check_q02, check_q03, check_q04), 1)
}


def records() -> dict[str, dict[str, Any]]:
    return {item: check() for item, check in CHECKS.items()}


Q02_TASK = (
    r"What is the definite integral of \(<<coefficient_f>>f(x)<<coefficient_g>>g(x)\) "
    r"over the same interval?"
)
Q03_TASK = (
    r"At what value of \(x\) is the tangent line to the graph parallel to the secant line through "
    r"the two endpoints of the graph?"
)
Q04_TASK = r"What is \(f(\pi/<<half_pi_denominator>>)\), to the nearest thousandth?"

STEM = {
    1: (
        "What is the length of this portion of the graph, to the nearest thousandth?",
        [
            bound(
                "stem",
                r"Consider the graph of \(y = \frac{x^{<<power>>}}{<<denominator>>}\) for "
                r"\(<<lower>> \le x \le <<upper>>\).",
                "0",
            ),
            bound("path", "sqrt(1+(<<power>>*x/<<denominator>>)^2)"),
        ],
    ),
    2: (
        Q02_TASK,
        [
            bound(
                "stem",
                r"Over the interval from \(<<lower>>\) to \(<<upper>>\), the definite integral of "
                r"\(f(x)\) is \(<<integral_f>>\) and the definite integral of \(g(x)\) is "
                r"\(<<integral_g>>\).",
                "0",
            ),
            bound("stem", Q02_TASK, "0"),
        ],
    ),
    3: (
        Q03_TASK,
        [
            bound(
                "stem",
                r"Consider the graph of \(f(x)=\sin x\) on "
                r"\(<<lower>>\le x\le \frac{\pi}{<<half_pi_denominator>>}\).",
                "0",
            ),
            bound("stem", "Give your answer to the nearest thousandth.", "0"),
            bound("path", "sin(x)"),
            bound("path", "cos(x)-<<half_pi_denominator>>/pi"),
        ],
    ),
    4: (
        Q04_TASK,
        [
            bound(
                "stem",
                r"A differentiable function \(f\) satisfies \(f(<<lower>>)=<<initial_value>>\) and "
                r"\(f'(x)=\cos(<<frequency>>x)+x\).",
                "0",
            ),
            bound("stem", Q04_TASK, "0"),
            bound("path", "cos(<<frequency>>*x)+x"),
        ],
    ),
}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False, width=100), end="")
