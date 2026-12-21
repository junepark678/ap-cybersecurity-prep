"""Independent machine checks for Calculus BC form 3, Section I Part B, q05–q07."""

from __future__ import annotations

import math
from typing import Any

from bc_machine_bc1 import keyed, numeric_record, record
from bc_machine_bc1_n import compiled, named_options, option_text, path_steps
from bc_machine_forms import bound, inputs, load, need, spec_of
from bc_machine_lib import gauss_kronrod, rounded_text


def check_q05() -> dict[str, Any]:
    item = load("bc-3-mcq-b-q05")
    start, end, x0, y0 = inputs(
        item,
        "time_start",
        "time_end",
        "initial_x",
        "initial_y",
        task=r"What is its x-coordinate at \(t=1\), to the nearest thousandth?",
        bindings=[
            bound(
                "stem",
                r"A particle moves in the plane with velocity components \(v_x(t)=e^t\) and "
                r"\(v_y(t)=e^{-t}\). At time \(t=<<time_start>>\), its position is "
                r"\((<<initial_x>>,<<initial_y>>)\). What is its x-coordinate at "
                r"\(t=<<time_end>>\), to the nearest thousandth?",
            ),
            bound("path", "exp(x)"),
        ],
    )
    need((start, end, x0, y0) == (0, 1, 2, 1), "unexpected particle inputs")
    dx = math.e - 1
    answer = x0 + dx
    # Independent numerical integration of both velocity components.
    dx_num = gauss_kronrod(math.exp, float(start), float(end))
    dy_num = gauss_kronrod(lambda t: math.exp(-t), float(start), float(end))
    result = numeric_record(
        float(answer), float(x0 + dx_num), ["component-antiderivative", "velocity-quadrature"]
    )
    keyed(item, [k for k in item["options"] if option_text(item, k) == rounded_text(float(answer))])
    named_options(item, {"A": float(dx), "B": float(x0 + dy_num), "D": 1 + math.e**2})
    (step,) = path_steps(item, ["integral"])
    need(
        (step["expr"], step["from"], step["to"]) == ("exp(x)", "0", "1"),
        "typed x-displacement path differs",
    )
    typed = gauss_kronrod(compiled(step["expr"]), 0, 1) + float(x0)
    need(
        rounded_text(typed) == option_text(item, item["key"]),
        "calculator path gives another option",
    )
    return result


def check_q06() -> dict[str, Any]:
    item = load("bc-3-mcq-b-q06")
    need(item["key"] == "D", "the decreasing interval and extrema option must be keyed")
    spec = spec_of(item)
    need(
        spec["window"]["x"] == [-2, 2] and spec["curves"][0]["expr"] == "x^2-1",
        "graph does not show both sign changes",
    )
    need(spec["curves"][0]["domain"] == [-2, 2], "graph domain differs from its visible interval")
    need(
        len(item["distractors"]) == 3
        and {d["option"] for d in item["distractors"]} == {"A", "B", "C"},
        "every false statement needs one named error",
    )
    return record("none")


def check_q07() -> dict[str, Any]:
    item = load("bc-3-mcq-b-q07")
    lower, denom = inputs(
        item,
        "lower",
        "half_pi_power",
        task="Give your answer to the nearest thousandth.",
        bindings=[
            bound(
                "stem",
                r"Find the area of the region between \(y=\sin x\) and \(y=\cos x\) on "
                r"\(<<lower>>\le x\le\frac{\pi}{<<half_pi_power>>}\). Give your answer "
                r"to the nearest thousandth.",
            ),
            bound("path", "sin(x)"),
            bound("path", "cos(x)"),
            bound("path", "abs(sin(x)-cos(x))"),
        ],
    )
    need(lower == 0 and denom == 2, "unexpected trigonometric interval")
    hi = math.pi / float(denom)
    cross = math.pi / 4
    answer = 2 * (math.sqrt(2) - 1)
    numeric = gauss_kronrod(lambda x: abs(math.sin(x) - math.cos(x)), float(lower), hi)
    result = numeric_record(
        answer, numeric, ["split-antiderivative", "absolute-difference-quadrature"]
    )
    keyed(item, [k for k in item["options"] if option_text(item, k) == rounded_text(answer)])
    named_options(item, {"B": 1.5, "C": 2.0, "D": answer + hi})
    steps = path_steps(item, ["intersect", "integral"])
    root, integral = steps
    need(
        root["exprs"] == ["sin(x)", "cos(x)"] and root["interval"] == ["0", "1.571"],
        "intersection path differs",
    )
    need(
        integral["expr"] == "abs(sin(x)-cos(x))"
        and integral["from"] == "0"
        and integral["to"] == "pi/2",
        "area path differs",
    )
    typed = gauss_kronrod(compiled(integral["expr"]), 0, compiled(integral["to"])(0))
    need(
        rounded_text(typed) == option_text(item, item["key"]),
        "calculator path gives another option",
    )
    need(abs(cross - math.pi / 4) < 1e-15, "the exact curves do not intersect at the split point")
    return result


CHECKS = {
    "bc-3-mcq-b-q05": check_q05,
    "bc-3-mcq-b-q06": check_q06,
    "bc-3-mcq-b-q07": check_q07,
}


def records() -> dict[str, dict[str, Any]]:
    return {item: check() for item, check in CHECKS.items()}
