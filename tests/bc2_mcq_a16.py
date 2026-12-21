"""Author-side machine records for Calculus BC form 2, Section I Part A, q16–q19."""

from __future__ import annotations

import math
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from typing import Any

import bc_machine_bc1 as pilot
import yaml
from apcy import bc_items
from apcy.yamlio import load_yaml
from bc_machine_bc1 import CheckFailure, bound, keyed, need, record, written
from bc_machine_bc1_e import exact
from bc_machine_bc1_s import option_functions, safe
from bc_machine_lib import (
    Answer,
    TexError,
    agreement_text,
    all_different,
    gauss_kronrod,
    matching,
    relative_gap,
    same_function,
    sample_points,
    tex_inner,
    tex_integral,
)

ITEMS = Path("items/calculus-bc/bc-2")


def read(number: int, *names: str) -> tuple[dict[str, Any], list[Fraction]]:
    # The pilot validator resolves figures through its module-level item directory.
    previous = pilot.ITEMS
    try:
        pilot.ITEMS = ITEMS
        item = pilot.load(f"bc-2-mcq-a-q{number:02}")
        task_template, bindings = STEM[number]
        task = bc_items.render_binding(task_template, bc_items.param_values(item))
        return item, pilot.inputs(item, *names, task=task, bindings=bindings)
    finally:
        pilot.ITEMS = previous


def check_q16() -> dict[str, Any]:
    item, (lo, hi, first, flat_start, flat_end, second, speed, zero) = read(
        16,
        "lo",
        "hi",
        "first_zero",
        "plateau_start",
        "plateau_end",
        "second_zero",
        "speed",
        "zero_velocity",
    )
    need(lo < first < flat_start < flat_end < second < hi, "velocity vertices must be ordered")
    need(speed > 0 and zero == 0, "the graph must cross the velocity axis")
    outer = speed * ((first - lo) + (hi - second)) / 2
    inner = speed * ((second - first) + (flat_end - flat_start)) / 2
    answer = outer + inner

    # Independently integrate the absolute value of each segment in the figure spec.
    spec = load_yaml(ITEMS / item["figure"]["spec"])
    (curve,) = spec["curves"]
    vertices = [tuple(map(written, point)) for point in curve["data"]]
    segments = list(zip(vertices, vertices[1:]))
    estimated_areas = []
    for (x0, y0), (x1, y1) in segments:
        a, b = float(x0), float(x1)
        height, slope = float(y0), float((y1 - y0) / (x1 - x0))
        estimated_areas.append(gauss_kronrod(lambda t: abs(height + slope * (t - a)), a, b))

    return exact(
        item,
        answer,
        math.fsum(estimated_areas),
        ("triangles-and-trapezoid", "gauss-kronrod-on-graph-segments"),
        {
            "use-vertical-change": sum(abs(y1 - y0) for (_, y0), (_, y1) in segments),
            "rectangularize-negative-lobe": outer + (second - first) * speed,
            "assume-constant-maximum-speed": (hi - lo) * speed,
        },
    )


def check_q17() -> dict[str, Any]:
    item, (at, slope, intercept, power) = read(
        17, "breakpoint", "right_slope", "right_intercept", "power"
    )
    need(at != 0 and power == 2, "the quadratic and line must meet away from zero")
    # Eliminate b from a*c^2+b*c = right_value and 2*a*c+b = slope.
    right_value = slope * at - intercept
    answer = (at * slope - right_value) / ((power - 1) * at ** int(power))
    linear = slope - power * answer * at ** (int(power) - 1)

    # The quadratic minus the line has a double root at the breakpoint.
    # Its constant term is the intercept magnitude, hence a*c^2 = intercept.
    factored_answer = intercept / at**2
    return exact(
        item,
        answer,
        float(factored_answer),
        ("match-values-and-slopes", "factor-the-double-root"),
        {
            "reverse-subtraction-on-one-side": -answer,
            "omit-linear-term-in-derivative": slope / (power * at ** (int(power) - 1)),
            "report-other-coefficient": linear,
        },
    )


def check_q18() -> dict[str, Any]:
    item, (start, power, index_start, width) = read(
        18, "start", "power", "index_start", "width_numerator"
    )
    need(index_start == 1 and width > 0 and power == 2, "right-endpoint sum of squares")
    end = start + width
    points = sample_points(float(start), float(end))
    options = {}
    for letter, text in item["options"].items():
        try:
            low, high, integrand = tex_integral(text, "x")
        except (TexError, ArithmeticError) as error:
            raise CheckFailure(f"option {letter}: {error}") from error
        options[letter] = (low, high, safe(integrand))

    def matches_setup(
        option: tuple[float, float, Answer], low: Fraction | int, high: Fraction, integrand: Answer
    ) -> bool:
        left, right, function = option
        return (left, right) == (float(low), float(high)) and same_function(
            function, integrand, points
        )

    def square(x: float) -> float:
        return x ** int(power)

    correct = [
        letter for letter, option in options.items() if matches_setup(option, start, end, square)
    ]
    keyed(item, correct)
    errors = {
        "ignore-interval-origin": (0, width, square),
        "assume-unit-interval-length": (start, start + 1, square),
        "drop-square": (start, end, lambda x: x),
    }
    for distractor in item["distractors"]:
        error = distractor["error"]
        need(matches_setup(options[distractor["option"]], *errors[error]), f"option for {error}")

    # Expand the sum. The means of i/n and (i/n)^2 tend to 1/2 and 1/3.
    sum_limit = width * (start**2 + start * width + width**2 / 3)
    values = {letter: gauss_kronrod(f, low, high) for letter, (low, high, f) in options.items()}
    gaps = {letter: relative_gap(float(sum_limit), value) for letter, value in values.items()}
    keyed(item, [letter for letter, gap in gaps.items() if gap < 1e-8])
    for (first, a), (second, b) in combinations(values.items(), 2):
        need(
            relative_gap(a, b) >= 1e-8,
            f"options {first} and {second} have the same integral",
        )
    (key,) = correct
    return record(
        "structural",
        tex_inner(item["options"][key]),
        ["right-endpoint-partition", "finite-sum-limit-and-quadrature"],
        agreement_text(gaps[key]),
    )


def check_q19() -> dict[str, Any]:
    item, (xp, offset, high, scale, low, lower) = read(
        19, "x_power", "x_offset", "high_power", "low_coefficient", "low_power", "lower_parameter"
    )
    need(lower == 0 and high > low > xp > 1 and scale > 0, "regular positive parameter branch")
    points = sample_points(0.3, 3)
    x_power, high_power, low_power, coefficient = map(float, (xp, high, low, scale))

    def dx(t: float) -> float:
        return x_power * t ** (x_power - 1)

    def dy(t: float) -> float:
        return high_power * t ** (high_power - 1) + coefficient * low_power * t ** (low_power - 1)

    def ddy(t: float) -> float:
        return high_power * (high_power - 1) * t ** (high_power - 2) + (
            coefficient * low_power * (low_power - 1) * t ** (low_power - 2)
        )

    def slope_derivative(t: float) -> float:
        ddx = x_power * (x_power - 1) * t ** (x_power - 2)
        return (ddy(t) * dx(t) - dy(t) * ddx) / dx(t) ** 2

    def answer(t: float) -> float:
        return slope_derivative(t) / dx(t)

    # Eliminate t on the positive branch. A term c*t^p becomes c*(x-offset)^(p/xp).
    def explicit_second(t: float) -> float:
        x = t**x_power + float(offset)
        powers = (high / xp, low / xp)
        return math.fsum(
            float(weight * p * (p - 1)) * (x - float(offset)) ** float(p - 2)
            for weight, p in zip((Fraction(1), scale), powers, strict=True)
        )

    options = option_functions(item, ("t",))
    need(all_different(options, points), "all four expressions must differ")
    correct = matching(options, answer, points)
    keyed(item, correct)
    keyed(item, matching(options, explicit_second, points))
    errors = {
        "omit-final-chain-rule-division": slope_derivative,
        "divide-slope-without-differentiating": lambda t: dy(t) / dx(t) ** 2,
        "treat-horizontal-velocity-as-constant": lambda t: ddy(t) / dx(t) ** 2,
    }
    for distractor in item["distractors"]:
        error = distractor["error"]
        need(
            same_function(options[distractor["option"]], errors[error], points),
            f"option for {error}",
        )

    gap = max(relative_gap(answer(t), explicit_second(t)) for t in points)
    need(gap < 1e-8, f"the parametric and explicit derivatives disagree: {gap}")
    (key,) = correct
    return record(
        "structural",
        tex_inner(item["options"][key]),
        ["parametric-quotient-and-chain-rule", "eliminate-parameter-and-differentiate"],
        agreement_text(gap),
    )


CHECKS = {
    f"bc-2-mcq-a-q{number:02}": check
    for number, check in enumerate((check_q16, check_q17, check_q18, check_q19), 16)
}


def records() -> dict[str, dict[str, Any]]:
    return {item: check() for item, check in CHECKS.items()}


Q16_TASK = "What total distance does the particle travel?"
Q17_TASK = r"what is the value of \(a\)?"
Q18_TASK = "Which definite integral is represented by the following limit?"
Q19_TASK = r"What is the second derivative of \(y\) with respect to \(x\), in terms of \(t\)?"

STEM = {
    16: (
        Q16_TASK,
        [
            bound(
                "stem",
                r"The graph shows the velocity \(v(t)\) of a particle for "
                r"\(<<lo>>\le t\le <<hi>>\), with time \(t\) on the horizontal axis.",
                "0",
            ),
            bound("stem", Q16_TASK, "0"),
            bound("figure", "<<lo>>", "curves.velocity.data.0.0"),
            bound("figure", "<<speed>>", "curves.velocity.data.0.1"),
            bound("figure", "<<first_zero>>", "curves.velocity.data.1.0"),
            bound("figure", "<<zero_velocity>>", "curves.velocity.data.1.1"),
            bound("figure", "<<plateau_start>>", "curves.velocity.data.2.0"),
            bound("figure", "-<<speed>>", "curves.velocity.data.2.1"),
            bound("figure", "<<plateau_end>>", "curves.velocity.data.3.0"),
            bound("figure", "-<<speed>>", "curves.velocity.data.3.1"),
            bound("figure", "<<second_zero>>", "curves.velocity.data.4.0"),
            bound("figure", "<<zero_velocity>>", "curves.velocity.data.4.1"),
            bound("figure", "<<hi>>", "curves.velocity.data.5.0"),
            bound("figure", "<<speed>>", "curves.velocity.data.5.1"),
            bound("figure", "v(t)", "curves.velocity.label"),
        ],
    ),
    17: (
        Q17_TASK,
        [
            bound(
                "stem",
                r"A function \(f\) is defined by the following rules, where \(a\) and "
                r"\(b\) are constants.",
                "0",
            ),
            bound(
                "stem",
                r"\[f(x)=ax^{<<power>>}+bx \text{ for } x\le <<breakpoint>>,\qquad "
                r"f(x)=<<right_slope>>x-<<right_intercept>> \text{ for } x><<breakpoint>>\]",
                "1",
            ),
            bound("stem", r"If \(f\) is differentiable at \(x=<<breakpoint>>\), " + Q17_TASK, "2"),
        ],
    ),
    18: (
        Q18_TASK,
        [
            bound("stem", Q18_TASK, "0"),
            bound(
                "stem",
                r"\[\lim_{n\to\infty}\sum_{i=<<index_start>>}^{n}"
                r"\left(<<start>>+\frac{<<width_numerator>>i}{n}\right)^{<<power>>}"
                r"\frac{<<width_numerator>>}{n}\]",
                "1",
            ),
        ],
    ),
    19: (
        Q19_TASK,
        [
            bound("stem", "A curve is given by the parametric equations below.", "0"),
            bound("stem", Q19_TASK, "0"),
            bound(
                "stem",
                r"\[x=t^{<<x_power>>}+<<x_offset>>,\qquad "
                r"y=t^{<<high_power>>}+<<low_coefficient>>t^{<<low_power>>},"
                r"\qquad t><<lower_parameter>>\]",
                "1",
            ),
        ],
    ),
}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False, width=100), end="")
