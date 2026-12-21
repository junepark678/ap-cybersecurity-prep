"""Author-side exact records for BC-4 Part A q19–q21."""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from bc_machine_bc1 import keyed, num, numeric_options, record, written
from bc_machine_forms import bound, inputs, load, need, spec_of
from bc_machine_lib import tex_inner

Q19, Q20, Q21 = (f"bc-4-mcq-a-q{number}" for number in (19, 20, 21))
Q19_TASK = "On which interval is the particle's speed increasing?"
Q20_TASK = r"At what \(x\)-value does \(f\) have a relative minimum?"
Q21_TASK = r"what is \(a+b\)?"
VELOCITY_PARAMS = ("t_start", "v_start", "t_peak", "v_peak", "t_end", "v_end")
Q19_BINDINGS = [
    bound(
        "stem",
        r"The graph shows the velocity \(v(t)\), in meters per second, of a particle moving along "
        r"a line for \(<<t_start>>\le t\le <<t_end>>\) seconds.",
        "0",
    ),
    bound("stem", Q19_TASK, "2"),
    *[
        bound("figure", f"<<{name}>>", f"curves.velocity.data.{index // 2}.{index % 2}")
        for index, name in enumerate(VELOCITY_PARAMS)
    ],
    bound("figure", "v(t)", "curves.velocity.label"),
]
Q20_BINDINGS = [
    bound(
        "stem",
        r"Let \(f(x)=x-<<log_coefficient>>\ln(<<argument_scale>>x-<<argument_shift>>)\) "
        r"for \(x><<domain_start>>\). " + Q20_TASK,
        "0",
    ),
]
Q21_BINDINGS = [
    bound(
        "stem",
        r"A region is bounded by the polar curve \(r=<<radius_coefficient>>\cos\theta\) and the "
        r"rays \(\theta=-\frac{\pi}{<<theta_magnitude_den>>}\) and "
        r"\(\theta=\frac{\pi}{<<theta_magnitude_den>>}\).",
        "0",
    ),
    bound(
        "stem",
        r"If the area is \(a\pi+b\sqrt{<<radical>>}\) with \(a\) and \(b\) rational, " + Q21_TASK,
        "1",
    ),
]

Answer = Fraction | str


def exact_record(
    item: dict[str, Any],
    first: Answer,
    second: Answer,
    planned_key: str,
    errors: dict[str, tuple[str, Answer]],
    methods: tuple[str, str],
) -> dict[str, Any]:
    need(first == second, f"the two methods disagree: {first}, {second}")
    if isinstance(first, Fraction):
        options = numeric_options(item)
        reference = num(first)
    else:
        options = {
            letter: "".join(tex_inner(text).split()) for letter, text in item["options"].items()
        }
        reference = first
    keyed(item, [letter for letter, option in options.items() if option == first])
    need(item["key"] == item["slot"]["planned_key"] == planned_key, "the frozen slot key")
    need(item["slot"]["check"] == "exact", "the slot requires an exact record")
    mistakes = {d["option"]: (d["error"], options[d["option"]]) for d in item["distractors"]}
    need(
        len(item["distractors"]) == 3 and mistakes == errors, f"recompute each distractor: {errors}"
    )
    return record("exact", reference, list(methods), "0")


def interval(left: Fraction, right: Fraction) -> str:
    return f"({num(left)},{num(right)})"


def check_q19(item: dict[str, Any] | None = None) -> dict[str, Any]:
    if item is None:
        item = load(Q19)
    start, low, peak, high, end, final = inputs(
        item, *VELOCITY_PARAMS, task=Q19_TASK, bindings=Q19_BINDINGS
    )
    need(start < peak < end and low < 0 < final < high, "one crossing and a positive peak")
    spec = spec_of(item)
    need(spec["id"] == Q19 and spec["kind"] == "function-graph", "the velocity plot")
    (curve,) = spec["curves"]
    need(
        spec["describe"] == "vertices"
        and curve["id"] == "velocity"
        and "expr" not in curve
        and [tuple(map(written, point)) for point in curve["data"]]
        == [(start, low), (peak, high), (end, final)],
        "the bound vertices are joined by straight segments",
    )

    # Solve v=0 on the rising line, then compare v and its segment slope.
    rise = (high - low) / (peak - start)
    fall = (final - high) / (end - peak)
    crossing = start - low / rise
    increasing = []
    for left, right, anchor_t, anchor_v, slope in (
        (start, crossing, start, low, rise),
        (crossing, peak, start, low, rise),
        (peak, end, peak, high, fall),
    ):
        mid_velocity = anchor_v + slope * ((left + right) / 2 - anchor_t)
        if mid_velocity * slope > 0:
            increasing.append(interval(left, right))

    # Split the rising segment geometrically: the two triangles at the axis crossing
    # are similar. Reflect the left triangle and compare the resulting vertex heights.
    reflected_crossing = (high * start + abs(low) * peak) / (high + abs(low))
    speed_vertices = [(start, abs(low)), (reflected_crossing, 0), (peak, high), (end, final)]
    reflected = [
        interval(left, right)
        for (left, first_speed), (right, last_speed) in zip(
            speed_vertices, speed_vertices[1:], strict=False
        )
        if last_speed > first_speed
    ]
    need(len(increasing) == len(reflected) == 1, "one rising speed interval by each method")
    return exact_record(
        item,
        increasing[0],
        reflected[0],
        "A",
        {
            "B": ("read-motion-toward-zero-as-speeding-up", interval(start, crossing)),
            "C": ("use-positive-velocity-without-slope", interval(peak, end)),
            "D": ("equate-increasing-velocity-with-increasing-speed", interval(start, peak)),
        },
        ("velocity-acceleration-signs", "reflect-negative-velocity"),
    )


def check_q20(item: dict[str, Any] | None = None) -> dict[str, Any]:
    if item is None:
        item = load(Q20)
    coefficient, scale, shift, domain = inputs(
        item,
        "log_coefficient",
        "argument_scale",
        "argument_shift",
        "domain_start",
        task=Q20_TASK,
        bindings=Q20_BINDINGS,
    )
    need(coefficient > 0 and scale > 0 and scale * domain == shift, "positive log domain")

    # The derivative is (scale*x - shift - coefficient*scale)/(scale*x - shift).
    # Its numerator increases through its only zero on the domain.
    critical = (shift + coefficient * scale) / scale
    need(critical > domain, "the derivative changes from negative to positive in the domain")

    # Set u=scale*x-shift. The transformed function is u/scale-coefficient*ln(u)
    # plus a constant. At u0=coefficient/(1/scale), its change is
    # coefficient*(u/u0-1-ln(u/u0)), positive for u!=u0 by the log tangent bound.
    linear_rate = 1 / scale
    tangent_at = coefficient / linear_rate
    by_log_bound = tangent_at / scale + domain
    return exact_record(
        item,
        critical,
        by_log_bound,
        "D",
        {
            "A": ("omit-the-log-coefficient", (shift + scale) / scale),
            "B": ("drop-the-log-argument-shift", coefficient),
            "C": ("omit-the-inner-derivative", (shift + coefficient) / scale),
        },
        ("derivative-sign-analysis", "logarithm-tangent-bound"),
    )


def check_q21(item: dict[str, Any] | None = None) -> dict[str, Any]:
    if item is None:
        item = load(Q21)
    diameter, angle_denominator, radical = inputs(
        item,
        "radius_coefficient",
        "theta_magnitude_den",
        "radical",
        task=Q21_TASK,
        bindings=Q21_BINDINGS,
    )
    need(diameter > 0 and angle_denominator == radical == 3, "the two sixty-degree rays")

    # After power reduction the area integrand is diameter^2/4*(1+cos(2*theta)).
    # The upper sine value is sqrt(3)/2, and the lower value is its opposite.
    prefactor = diameter**2 / 4
    pi_coefficient = prefactor * 2 / angle_denominator
    upper_radical = prefactor * Fraction(1, 2) / 2
    radical_coefficient = upper_radical - (-upper_radical)

    # The circle's center lies one radius from the pole. Each triangle formed by
    # the center, the pole, and a ray's far intersection is equilateral: the sides
    # from the center are radii and the angle at the pole is 60 degrees.
    radius = diameter / 2
    sector_fraction = 1 - Fraction(2, 6)
    sector_pi = sector_fraction * radius**2
    triangle_radical = radius * (radius / 2) / 2
    triangles_radical = 2 * triangle_radical
    need(
        (pi_coefficient, radical_coefficient) == (sector_pi, triangles_radical),
        "integration and circle geometry agree on both area coefficients",
    )
    return exact_record(
        item,
        pi_coefficient + radical_coefficient,
        sector_pi + triangles_radical,
        "C",
        {
            "A": ("reverse-the-sine-endpoints", pi_coefficient - radical_coefficient),
            "B": ("use-only-upper-sine-value", pi_coefficient + upper_radical),
            "D": ("use-the-full-circle-for-the-sector", radius**2 + triangles_radical),
        },
        ("polar-area-integral", "circle-sector-and-triangles"),
    )


CHECKS = {Q19: check_q19, Q20: check_q20, Q21: check_q21}


def records() -> dict[str, dict[str, Any]]:
    return {item_id: check() for item_id, check in CHECKS.items()}
