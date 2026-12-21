"""Independent machine checks for Calculus BC form 3, Section I Part B, q11–q13."""

from __future__ import annotations

import math
from typing import Any

from apcy import bc_items
from apcy.bc_calc_expr import compile_expr
from bc_machine_bc1 import keyed, record
from bc_machine_forms import bound, inputs, load, need
from bc_machine_lib import gauss_kronrod, margin_distance, rounded_text


def check_q11(item: dict[str, Any]) -> dict[str, Any]:
    step, start, endpoint, coefficient = inputs(
        item,
        "step",
        "initial_value",
        "endpoint",
        "coefficient",
        task="What is the approximation?",
        bindings=[
            bound(
                "stem",
                "Use Euler's method with step size \\(<<step>>\\), starting from "
                "\\(y(<<initial_time>>)=<<initial_value>>\\), to approximate "
                "\\(y(<<endpoint>>)\\) for the differential equation "
                "\\(\\frac{dy}{dt}=y-<<coefficient>>t\\). What is the approximation?",
            ),
            bound(
                "path",
                "1+0.2*(1-<<coefficient>>*0)+0.2*(1.2-<<coefficient>>*0.2)+"
                "0.2*(1.356-<<coefficient>>*0.4)",
            ),
        ],
    )
    h, y0, end, c = map(float, (step, start, endpoint, coefficient))
    need(float(item["params"]["initial_time"]) == 0, "Euler initial time must be zero")
    need(c == 2.1 and h == 0.2 and y0 == 1 and end == 0.6, "Euler inputs differ")
    count = int(round(end / h))
    need(count == 3 and abs(count * h - end) < 1e-12, "Euler path must take three full steps")
    values = [y0]
    t = 0.0
    for _ in range(count):
        values.append(values[-1] + h * (values[-1] - c * t))
        t += h
    # Method 2: expand the recurrence into weighted slope contributions independently.
    expanded = (
        y0
        + sum(h * (1 + h) ** (count - 1 - j) * (-c * j * h) for j in range(count))
        + y0 * ((1 + h) ** count - 1)
    )
    answer = values[-1]
    need(abs(expanded - answer) < 1e-12, "recursive and expanded Euler calculations disagree")
    expected_values = [1.0, 1.2, 1.356, 1.4592]
    need(
        all(abs(actual - expected) < 1e-12 for actual, expected in zip(values, expected_values)),
        "Euler table has unexpected estimates",
    )
    distance = margin_distance(answer)
    need(
        abs(distance - 0.2) < 1e-12 and distance >= 0.05,
        "three-decimal stability margin is insufficient",
    )
    path = item["calculator_path"]
    need(len(path) == 1 and path[0]["op"] == "evaluate", "calculator path operation")
    typed = compile_expr(path[0]["expr"])(0)
    need(rounded_text(typed) == rounded_text(answer), "calculator path gives another result")
    need(
        path[0]["reads"] == f"Three Euler updates, giving {typed:.3f}.",
        "calculator readout differs",
    )
    errors = {
        "stop-after-one-step": values[1],
        "freeze-the-slope": y0 + count * h * y0,
        "ignore-time-term": y0 * (1 + h) ** count,
    }
    for d in item["distractors"]:
        need(
            rounded_text(errors[d["error"]]) == bc_items.plain_option(item["options"][d["option"]]),
            f"distractor {d['option']} does not match {d['error']}",
        )
    keyed(
        item,
        [k for k, v in item["options"].items() if bc_items.plain_option(v) == rounded_text(answer)],
    )
    return record(
        "numeric",
        "1.45920000000",
        ["recursive-euler-table", "expanded-recurrence"],
        "0",
        rounded=rounded_text(answer),
        truncated=rounded_text(answer),
        margin_ok=True,
        active=True,
    )


def check_q12(item: dict[str, Any]) -> dict[str, Any]:
    left, right, shift = inputs(
        item,
        "left",
        "right",
        "shift",
        task="What is \\(c\\), to the nearest thousandth?",
        bindings=[
            bound(
                "stem",
                r"For \(f(x)=\ln(x+<<shift>>)\) on the interval \([<<left>>,<<right>>]\), "
                r"the Mean Value Theorem guarantees a value \(c\) in \((<<left>>,<<right>>)\) "
                r"such that \(f'(c)=\frac{f(<<right>>)-f(<<left>>)}{<<right>>-<<left>>}\).",
            ),
            bound("path", "ln(x+<<shift>>)"),
            bound("path", "1/(x+<<shift>>)-ln(2)"),
        ],
    )
    need(left == 0 and right == 1 and shift == 1, "MVT endpoints and logarithm shift")
    slope = math.log(float(right + shift) / float(left + shift)) / float(right - left)
    answer = 1 / slope - float(shift)
    steps = item["calculator_path"]
    need(
        len(steps) == 2 and steps[0]["op"] == "derivative" and steps[1]["op"] == "root",
        "calculator path must differentiate then solve",
    )
    need(
        (steps[0]["expr"], steps[0]["at"]) == ("ln(x+1)", "1"), "derivative input or probe differs"
    )
    derivative_at_probe = 1 / (float(steps[0]["at"]) + float(shift))
    numeric_slope = (math.log(2 + 1e-6) - math.log(2 - 1e-6)) / 2e-6
    need(abs(derivative_at_probe - 0.5) < 1e-12, "derivative at 1 is not 0.5")
    need(abs(numeric_slope - derivative_at_probe) < 1e-8, "numerical slope check disagrees")
    need(
        (steps[1]["expr"], steps[1]["interval"]) == ("1/(x+1)-ln(2)", ["0", "1"]),
        "root input or bracket differs",
    )
    root = compile_expr(steps[1]["expr"])
    lo, hi = map(float, steps[1]["interval"])
    need(lo < hi and root(lo) * root(hi) < 0, "root interval does not bracket a root")
    for _ in range(100):
        mid = (lo + hi) / 2
        if root(lo) * root(mid) <= 0:
            hi = mid
        else:
            lo = mid
    typed = (lo + hi) / 2
    need(abs(typed - answer) < 1e-10, "typed root and inverse solution disagree")
    need(
        steps[0]["reads"] == "At x=1, f'(1)=0.5.",
        "derivative readout differs",
    )
    need(
        steps[1]["reads"] == f"The MVT point c, approximately {typed:.6f}.",
        "root readout differs",
    )
    need(rounded_text(typed) == rounded_text(answer), "typed calculator root differs")
    errors = {
        "use-one-tenth": 0.1,
        "use-quarter-interval": 0.25,
        "round-root-down": math.floor(answer * 10) / 10,
    }
    for d in item["distractors"]:
        need(
            rounded_text(errors[d["error"]]) == bc_items.plain_option(item["options"][d["option"]]),
            f"distractor {d['option']} is unsupported",
        )
    keyed(
        item,
        [k for k, v in item["options"].items() if bc_items.plain_option(v) == rounded_text(answer)],
    )
    return record(
        "numeric",
        f"{answer:.12g}",
        ["invert-the-derivative-equation", "bisect-the-bracketed-root"],
        "0",
        rounded="0.443",
        truncated="0.442",
        margin_ok=True,
        active=True,
    )


def check_q13(item: dict[str, Any]) -> dict[str, Any]:
    (base,) = inputs(
        item,
        "base",
        task="Which integral gives their common area over one full turn?",
        bindings=[
            bound("stem", r"\[r=<<base>>+\sin\theta\]"),
            bound("stem", r"\[r=<<base>>-\sin\theta\]"),
            bound("stem", "Which integral gives their common area over one full turn?"),
        ],
    )
    need(base > 1, "both radial curves must remain positive")
    b = float(base)

    # Integrate half the square of the smaller radius, split where sin changes sign.
    def f(t: float) -> float:
        return 0.5 * (b - abs(math.sin(t))) ** 2

    by_quadrature = gauss_kronrod(f, 0, 2 * math.pi)
    by_symmetry = 2 * gauss_kronrod(lambda t: 0.5 * (b - math.sin(t)) ** 2, 0, math.pi)
    need(abs(by_quadrature - by_symmetry) < 1e-10, "polar area methods disagree")
    options = item["options"]
    base_text = str(base.numerator) if base.denominator == 1 else str(float(base))
    expected = rf"\frac{{1}}{{2}}\int_{{0}}^{{2\pi}}({base_text}-|\sin\theta|)^2\,d\theta"
    matching = [k for k, v in options.items() if bc_items.plain_option(v) == expected]
    keyed(item, matching)
    wrong = {
        "add-boundary-areas": 0.5
        * gauss_kronrod(lambda t: (b + math.sin(t)) ** 2 + (b - math.sin(t)) ** 2, 0, 2 * math.pi),
        "square-radial-gap": 0.5 * gauss_kronrod(lambda t: (2 * math.sin(t)) ** 2, 0, 2 * math.pi),
        "use-larger-radius": 0.5
        * gauss_kronrod(lambda t: (b + abs(math.sin(t))) ** 2, 0, 2 * math.pi),
    }
    signatures = {
        "add-boundary-areas": (
            rf"\frac{{1}}{{2}}\int_{{0}}^{{2\pi}}"
            rf"(({base_text}+\sin\theta)^2+({base_text}-\sin\theta)^2)\,d\theta"
        ),
        "square-radial-gap": (
            rf"\frac{{1}}{{2}}\int_{{0}}^{{2\pi}}"
            rf"(({base_text}+\sin\theta)-({base_text}-\sin\theta))^2\,d\theta"
        ),
        "use-larger-radius": (
            rf"\frac{{1}}{{2}}\int_{{0}}^{{2\pi}}"
            rf"({base_text}+|\sin\theta|)^2\,d\theta"
        ),
    }
    for d in item["distractors"]:
        need(d["error"] in wrong, f"unrecognized distractor {d}")
        need(
            bc_items.plain_option(options[d["option"]]) == signatures[d["error"]],
            f"option {d['option']} does not express {d['error']}",
        )
    analytic = math.pi * (b * b + 0.5) - 4 * b
    need(abs(by_quadrature - analytic) < 1e-10, "quadrature and analytic polar areas disagree")
    areas = [by_quadrature, *wrong.values()]
    need(
        all(abs(x - y) > 1e-9 for i, x in enumerate(areas) for y in areas[i + 1 :]),
        "polar area choices must have distinct values",
    )
    return record(
        "structural",
        item["key"],
        ["minimum-radius-polar-area", "symmetry-split-quadrature"],
        "0",
    )


CHECKS = {
    f"bc-3-mcq-b-q{n:02}": fn for n, fn in ((11, check_q11), (12, check_q12), (13, check_q13))
}


def records() -> dict[str, dict[str, Any]]:
    return {item_id: check(load(item_id)) for item_id, check in CHECKS.items()}
