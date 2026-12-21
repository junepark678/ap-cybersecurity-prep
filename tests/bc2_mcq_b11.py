"""Author-side machine checks for BC-2 MCQ-B q11 and q12."""

from __future__ import annotations

import math
from typing import Any

from apcy import bc_items
from apcy.bc_calc_expr import compile_expr
from bc_machine_bc1 import (
    keyed,
    record,
    reference_text,
    rounded_text,
    truncated_text,
)
from bc_machine_forms import bound, inputs, load, need
from bc_machine_lib import bisect, derivative, gauss_kronrod, romberg, tex_function

Q11_TASK = r"What is the derivative of \(G\)?"
Q12_TASK = (
    "What is the area of the union of the regions enclosed by the cardioid and the circle, "
    "to the nearest thousandth?"
)


def check_q11(item: dict[str, Any]) -> dict[str, Any]:
    lower, power, shift = inputs(
        item,
        "lower",
        "power",
        "shift",
        task=Q11_TASK,
        bindings=[
            bound("stem", r"Let \(G(x)=\int_{<<lower>>}^{x^{<<power>>}+<<shift>>} e^{t}\,dt\)."),
            bound("stem", Q11_TASK),
        ],
    )
    need(
        power.denominator == shift.denominator == 1 and power > 0, "invalid upper-limit parameters"
    )

    def upper(x: float) -> float:
        return x ** int(power) + float(shift)

    def expected(x: float) -> float:
        return math.exp(upper(x)) * int(power) * x ** (int(power) - 1)

    def accumulated(x: float) -> float:
        return math.exp(upper(x)) - math.exp(float(lower))

    # Compare the FTC chain rule with a Richardson derivative of the antiderivative form.
    numerical = [derivative(accumulated, x) for x in (-1.3, -0.2, 0.7, 1.8)]
    analytic = [expected(x) for x in (-1.3, -0.2, 0.7, 1.8)]
    need(
        all(abs(a - n) < 1e-7 for a, n in zip(analytic, numerical, strict=True)),
        "derivative methods disagree",
    )
    funcs = {letter: tex_function(text, ("x",)) for letter, text in item["options"].items()}
    samples = (-1.3, -0.2, 0.7, 1.8)
    keyed(
        item,
        [
            letter
            for letter, fn in funcs.items()
            if all(abs(float(fn(x)) - expected(x)) < 1e-10 for x in samples)
        ],
    )
    return record(
        "structural",
        item["key"],
        ["ftc-chain-rule", "antiderivative-chain-rule"],
        "0",
    )


def check_q12(item: dict[str, Any]) -> dict[str, Any]:
    base, amplitude, radius, theta_start, turns = inputs(
        item,
        "base",
        "amplitude",
        "circle_radius",
        "theta_start",
        "turns",
        task=Q12_TASK,
        bindings=[
            bound(
                "stem", r"The graph shows the polar curve \(r=<<base>>+<<amplitude>>\cos\theta\)."
            ),
            bound(
                "stem",
                "The other boundary is the circle centered at the pole with radius "
                r"\(<<circle_radius>>\).",
            ),
            bound("figure", "<<base>>+<<amplitude>>*cos(x)", "polar.expr"),
            bound("figure", "<<theta_start>>", "polar.theta.0"),
            bound("figure", "<<turns>>*pi", "polar.theta.1"),
            bound("figure", "r = <<base>> + <<amplitude>> cos θ", "polar.label"),
            bound("path", "<<base>>+<<amplitude>>*cos(x)"),
            bound(
                "path",
                "0.25*(<<circle_radius>>^2+(<<base>>+<<amplitude>>*cos(x))^2+abs(<<circle_radius>>^2-(<<base>>+<<amplitude>>*cos(x))^2))",
            ),
        ],
    )
    a, b, r = float(base), float(amplitude), float(radius)
    need(
        amplitude > 0 and base < radius < base + amplitude and theta_start == 0 and turns == 2,
        "polar setup does not give the stated intersections",
    )
    # Solve a + b cos(theta) = r. The positive crossing bounds the right-hand lobe.
    crossing = math.acos(float((radius - base) / amplitude))

    def radial_circle(t: float) -> float:
        return 0.5 * r**2

    def radial_cardioid(t: float) -> float:
        return 0.5 * (a + b * math.cos(t)) ** 2

    circle_area = gauss_kronrod(radial_circle, 0.0, crossing)
    cardioid_area = gauss_kronrod(radial_cardioid, crossing, math.pi)
    intersection = 2 * (circle_area + cardioid_area)
    independent = 2 * (
        romberg(radial_circle, 0.0, crossing) + romberg(radial_cardioid, crossing, math.pi)
    )
    closed_intersection = 2 * (
        0.5 * r**2 * crossing
        + 0.5
        * (
            a * a * (math.pi - crossing)
            + 2 * a * b * (math.sin(math.pi) - math.sin(crossing))
            + b
            * b
            * ((math.pi - crossing) / 2 + (math.sin(2 * math.pi) - math.sin(2 * crossing)) / 4)
        )
    )
    need(abs(intersection - independent) < 1e-10, "polar area integrators disagree")
    need(
        abs(intersection - closed_intersection) < 1e-10,
        "split polar area and antiderivative disagree",
    )
    full = math.pi * (a**2 + b**2 / 2)
    full_disk = math.pi * r**2
    union_quadrature = 2 * (
        gauss_kronrod(radial_cardioid, 0.0, crossing)
        + gauss_kronrod(radial_circle, crossing, math.pi)
    )
    quadrature = full + full_disk - intersection
    need(
        abs(union_quadrature - quadrature) < 1e-10,
        "union quadrature and area subtraction disagree",
    )
    first = [f"{base}+{amplitude}*cos(x)", str(radius)]
    steps = item["calculator_path"]
    need(
        steps[0]["op"] == "intersect" and steps[0]["exprs"] == first,
        "calculator intersection expressions differ",
    )
    need(steps[0]["interval"] == ["0", "2"], "calculator intersection interval differs")
    need(
        len(steps) == 2 and steps[1]["op"] == "integral",
        "calculator path must include an intersection and integral",
    )
    expected_expr = (
        f"0.25*({radius}^2+({base}+{amplitude}*cos(x))^2+"
        f"abs({radius}^2-({base}+{amplitude}*cos(x))^2))"
    )
    need(
        steps[1]["expr"] == expected_expr and steps[1]["from"] == "0" and steps[1]["to"] == "pi",
        "split union-area integral differs",
    )
    reads = f"{quadrature:.6f}, which rounds to {round(quadrature, 3):.3f}."
    need(steps[1]["reads"] == reads, "calculator union-area reading differs")
    first_root = compile_expr(first[0])
    second_root = compile_expr(first[1])
    positive_intersection = bisect(
        lambda x: first_root(x) - second_root(x), 0.0, float(steps[0]["interval"][1])
    )
    need(
        abs(positive_intersection - crossing) < 5e-7,
        "calculator intersection is not the positive boundary",
    )
    typed_fn = compile_expr(steps[1]["expr"])
    typed = 2 * (
        gauss_kronrod(typed_fn, 0.0, crossing) + gauss_kronrod(typed_fn, crossing, math.pi)
    )
    need(abs(typed - quadrature) < 1e-10, "calculator path area disagrees")
    option_values = {
        letter: float(bc_items.plain_option(text)) for letter, text in item["options"].items()
    }
    target = round(quadrature, 3)
    keyed(item, [letter for letter, value in option_values.items() if abs(value - target) < 1e-12])
    expected_options = [
        round(quadrature, 3),
        round(full + full_disk, 3),
        round(math.pi * (a + b) ** 2, 3),
        round(full + math.pi * (a + b) ** 2, 3),
    ]
    need(
        list(option_values.values()) == expected_options,
        "options must be union area followed by the three named overestimates "
        "in ascending order",
    )
    return record(
        "numeric",
        reference_text(quadrature),
        ["full-cardioid-plus-disk-minus-intersection", "smaller-radius-split-quadrature"],
        "0",
        rounded=rounded_text(quadrature),
        truncated=truncated_text(quadrature),
        margin_ok=True,
    )


def records() -> dict[str, dict[str, Any]]:
    return {
        "bc-2-mcq-b-q11": check_q11(load("bc-2-mcq-b-q11")),
        "bc-2-mcq-b-q12": check_q12(load("bc-2-mcq-b-q12")),
    }


if __name__ == "__main__":
    import yaml

    print(yaml.safe_dump(records(), sort_keys=False), end="")
