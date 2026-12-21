"""Author-side machine records for Calculus BC form 2, Section I Part B, q10 and q13."""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any

import yaml
from apcy.bc_calc_expr import compile_expr
from bc_machine_bc1 import keyed, record
from bc_machine_bc1_e import exact
from bc_machine_forms import bound, inputs, load, need, spec_of
from bc_machine_lib import derivative, gauss_kronrod, same_function

B10 = "bc-2-mcq-b-q10"
B13 = "bc-2-mcq-b-q13"
Q10_TASK = r"Which graph could be the graph of \(f\)?"
Q13_TASK = (
    "What is the rate of change, in centimeters per minute, of the total length of cord "
    "between the guides at that instant?"
)
DERIVATIVE = "exp(-x)-<<decay>>*exp(-<<decay>>*x)"
Q10_BINDINGS = [
    bound(
        "stem",
        r"A differentiable function \(f\) satisfies \(f(<<at>>)=<<initial>>\) and has derivative "
        r"\(f'(x)=e^{-x}-<<decay>>e^{-<<decay>>x}\).",
        "0",
    ),
    bound("stem", Q10_TASK, "0"),
    bound("figure", DERIVATIVE, "graphs.a"),
    bound("figure", "<<initial>>+exp(-x)-exp(-<<decay>>*x)", "graphs.b"),
    bound("figure", "<<initial>>+exp(-<<decay>>*x)-exp(-x)", "graphs.c"),
    bound("figure", "<<wrong_initial>>+exp(-<<decay>>*x)-exp(-x)", "graphs.d"),
    bound("path", DERIVATIVE),
]
Q13_BINDINGS = [
    bound(
        "stem",
        r"On a test bench, a taut cord runs from a fixed guide at \(A\), through a sliding eye at "
        r"\(P\), to a fixed guide at \(B\).",
        "0",
    ),
    bound(
        "stem",
        r"The eye moves along a straight horizontal slot from \(L\) toward \(R\) at "
        r"<<speed>> centimeters per minute.",
        "0",
    ),
    bound(
        "stem",
        r"Guide \(A\) is directly above \(L\), and guide \(B\) is directly above \(R\), "
        r"so \(AL\) and \(BR\) are perpendicular to the horizontal slot.",
        "0",
    ),
    bound("figure", "A", "segments.cord-left.from"),
    bound("figure", "P", "segments.cord-left.to"),
    bound("figure", "P", "segments.cord-right.from"),
    bound("figure", "B", "segments.cord-right.to"),
    bound("figure", "L", "segments.height-left.from"),
    bound("figure", "A", "segments.height-left.to"),
    bound("figure", "<<left_rise>> cm", "segments.height-left.label"),
    bound("figure", "R", "segments.height-right.from"),
    bound("figure", "B", "segments.height-right.to"),
    bound("figure", "<<right_rise>> cm", "segments.height-right.label"),
    bound("figure", "L", "segments.slot-left.from"),
    bound("figure", "P", "segments.slot-left.to"),
    bound("figure", "<<left_run>> cm", "segments.slot-left.label"),
    bound("figure", "P", "segments.slot-right.from"),
    bound("figure", "R", "segments.slot-right.to"),
    bound("figure", "<<right_run>> cm", "segments.slot-right.label"),
]


def check_q10() -> dict[str, Any]:
    item = load(B10)
    at, initial, decay, wrong_initial = (
        float(value)
        for value in inputs(
            item, "at", "initial", "decay", "wrong_initial", task=Q10_TASK, bindings=Q10_BINDINGS
        )
    )
    need(at == 0 and decay > 1, "the intercept and the positive derivative crossing")
    spec = spec_of(item)
    low, high = map(float, spec["window"]["x"])
    crossing = math.log(decay) / (decay - 1)
    need(
        low < at < crossing < high, "the window must show the intercept and both sides of the turn"
    )
    need(
        item["options"] == {letter: f"Graph {letter}" for letter in "ABCD"},
        "every option must point to its own graph",
    )
    (step,) = item["calculator_path"]
    need(step["op"] == "plot", "the calculator must plot the derivative")
    plotted = compile_expr(step["expr"])

    def slope(x: float) -> float:
        return math.exp(-x) - decay * math.exp(-decay * x)

    points = [low, at, crossing / 2, crossing, (crossing + high) / 2, high]
    need(same_function(plotted, slope, points), "calculator plot must give the stated derivative")
    need(plotted(at) < 0 < plotted(high), "the plotted slope must change from negative to positive")
    curves = {letter: compile_expr(text) for letter, text in spec["graphs"].items()}

    def change(x: float) -> float:
        return gauss_kronrod(slope, at, x)

    keyed(
        item,
        [
            letter
            for letter, curve in curves.items()
            if same_function(curve, lambda x: initial + change(x), points)
        ],
    )
    keyed(
        item,
        [
            letter
            for letter, curve in curves.items()
            if math.isclose(curve(at), initial)
            and same_function(lambda x: derivative(curve, x), slope, points)
        ],
    )
    errors = {
        "copy-the-derivative-graph": slope,
        "reverse-the-derivative-sign": lambda x: initial - change(x),
        "disregard-the-initial-value": lambda x: wrong_initial + change(x),
    }
    for distractor in item["distractors"]:
        error = distractor["error"]
        need(
            error in errors and same_function(curves[distractor["option"]], errors[error], points),
            f"option for {error}",
        )

    # The supporting computation confirms the graph match. The frozen slot is editorial.
    return record("none", active=True)


def check_q13() -> dict[str, Any]:
    item = load(B13)
    speed, left, right, height_left, height_right = inputs(
        item,
        "speed",
        "left_run",
        "right_run",
        "left_rise",
        "right_rise",
        task=Q13_TASK,
        bindings=Q13_BINDINGS,
    )
    need(min(speed, left, right, height_left, height_right) > 0, "positive dimensions and speed")
    vertices = spec_of(item)["vertices"]
    expected = {
        "A": (0, height_left),
        "B": (left + right, height_right),
        "L": (0, 0),
        "P": (left, 0),
        "R": (left + right, 0),
    }
    need(
        {
            name: tuple(Fraction(str(vertex[axis])) for axis in ("x", "y"))
            for name, vertex in vertices.items()
        }
        == expected,
        "diagram geometry must match the labeled perpendicular distances",
    )

    def hypotenuse(run: Fraction, rise: Fraction) -> Fraction:
        square = run**2 + rise**2
        length = Fraction(math.isqrt(square.numerator), math.isqrt(square.denominator))
        need(length**2 == square, "the spans must have exact rational lengths")
        return length

    span_left = hypotenuse(left, height_left)
    span_right = hypotenuse(right, height_right)
    lengthening = speed * left / span_left
    shortening = speed * right / span_right

    # Measure the derivative of the total length directly as the eye moves.
    def total_length(t: float) -> float:
        shift = float(speed) * t
        return math.hypot(float(left) + shift, float(height_left)) + math.hypot(
            float(right) - shift, float(height_right)
        )

    return exact(
        item,
        lengthening - shortening,
        derivative(total_length, 0, h=float(min(left, right) / speed) / 100),
        ("differentiate-hypotenuses", "numeric-total-length-derivative"),
        {
            "ignore-the-shortening-span": lengthening,
            "use-the-left-vertical-leg": speed * height_left / span_left - shortening,
            "add-both-rate-magnitudes": lengthening + shortening,
        },
    )


CHECKS = {B10: check_q10, B13: check_q13}


def records() -> dict[str, dict[str, Any]]:
    return {item: check() for item, check in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False, width=100), end="")
