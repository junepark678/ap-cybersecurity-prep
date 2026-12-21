"""Author-side machine records for Calculus BC form 3, Section I Part A, q01–q08."""

from __future__ import annotations

import math
import xml.etree.ElementTree as ET
from collections.abc import Mapping
from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml
from apcy import bc_items
from bc_machine_bc1 import keyed, num, record
from bc_machine_forms import bound, inputs, load, need, spec_of
from bc_machine_lib import agreement_text, bisect, derivative, relative_gap

ITEMS = Path("items/calculus-bc/bc-3")
SVG = "{http://www.w3.org/2000/svg}"
PREFIX = "bc-3-mcq-a-q"


def read(number: int, *names: str) -> tuple[dict[str, Any], list[Fraction]]:
    item = load(f"{PREFIX}{number:02}")
    task, bindings = STEM[number]
    task = bc_items.render_binding(task, bc_items.param_values(item))
    return item, inputs(item, *names, task=task, bindings=bindings)


def check_choices(
    item: dict[str, Any],
    options: Mapping[str, Fraction | str],
    answer: Fraction | str,
    errors: Mapping[str, Fraction | str],
) -> None:
    keyed(item, [letter for letter, value in options.items() if value == answer])
    need(
        {entry["error"] for entry in item["distractors"]} == errors.keys(),
        "each distractor needs its own expected error",
    )
    for entry in item["distractors"]:
        need(options[entry["option"]] == errors[entry["error"]], f"option for {entry['error']}")


def exact(
    item: dict[str, Any],
    answer: Fraction,
    independent: Fraction | float,
    methods: tuple[str, str],
    errors: dict[str, Fraction],
) -> dict[str, Any]:
    options = bc_items.option_numbers(item)
    need(options is not None, "expected four plain numeric options")
    for letter, value in options.items():
        need(bc_items.plain_option(item["options"][letter]) == num(value), f"{letter} notation")
    check_choices(item, options, answer, errors)
    gap = relative_gap(float(answer), float(independent))
    need(gap < 1e-8, f"the methods disagree: {answer} and {independent}")
    return record("exact", num(answer), list(methods), agreement_text(gap))


def check_q01() -> dict[str, Any]:
    item, (point, f, g, df, dg) = read(
        1, "at", "f_value", "g_value", "f_derivative", "g_derivative"
    )
    answer = df * g + f * dg

    # Reconstruct the two tangent lines. Their product has the same first-order
    # change as the original product at the tabulated input.
    def tangent_product(x: Fraction) -> Fraction:
        return (f + df * (x - point)) * (g + dg * (x - point))

    h = Fraction(1, 100)
    central_slope = (tangent_product(point + h) - tangent_product(point - h)) / (2 * h)
    return exact(
        item,
        answer,
        central_slope,
        ("product-rule", "central-slope-of-tangent-product"),
        {
            "add-derivatives": df + dg,
            "omit-first-product-term": f * dg,
            "pair-each-value-with-own-derivative": f * df + g * dg,
        },
    )


def check_q02() -> dict[str, Any]:
    item, (lo, hi) = read(2, "lower", "upper")
    need(lo < hi, "the Extreme Value Theorem interval must have positive length")
    lower, upper = num(lo), num(hi)
    closed = rf"\([{lower},{upper}]\)"
    half_open = rf"\([{lower},{upper})\)"
    options = {letter: " ".join(text.split()) for letter, text in item["options"].items()}
    check_choices(
        item,
        options,
        rf"The function \(f\) is continuous on {closed}.",
        {
            "allow-endpoint-discontinuity": rf"The function \(f\) is continuous on {half_open}.",
            "confuse-boundedness-with-attainment": rf"The function \(f\) is bounded on {closed}.",
            "substitute-interior-differentiability-and-endpoint-equality": (
                rf"The function \(f\) is differentiable on \(({lower},{upper})\) "
                "and has equal endpoint values."
            ),
        },
    )

    # Reset the identity function at the right endpoint. Its image is [lo, hi).
    def witness(x: Fraction) -> Fraction:
        return lo if x == hi else x

    need(witness(lo) == witness(hi) == lo, "the witness has equal endpoint values")
    x = lo
    for _ in range(12):
        closer = (x + hi) / 2
        need(witness(x) < witness(closer) < hi, "the upper bound is approached from below")
        x = closer
    return record("none")


def check_q03() -> dict[str, Any]:
    item, (slope, intercept, lo, hi) = read(3, "slope", "intercept", "lower", "upper")
    bottom, top = slope * lo + intercept, slope * hi + intercept
    need(hi > lo and slope > 0 and bottom > 0, "positive increasing disk radii")
    answer = (top**3 - bottom**3) / (3 * slope)

    # Subtract the cone below the cut from the cone with the larger base.
    apex = -intercept / slope
    by_cones = (top**2 * (hi - apex) - bottom**2 * (lo - apex)) / 3
    return exact(
        item,
        answer,
        by_cones,
        ("disk-antiderivative", "difference-of-cones"),
        {
            "use-bottom-radius-throughout": (hi - lo) * bottom**2,
            "drop-radius-slope": ((hi + intercept) ** 3 - (lo + intercept) ** 3) / 3,
            "use-midpoint-radius-throughout": (hi - lo) * ((bottom + top) / 2) ** 2,
        },
    )


def check_q04() -> dict[str, Any]:
    item, (first, second) = read(4, "first_mass", "next_mass")
    need(0 < second < first, "daily masses must be positive and decreasing")
    ratio = second / first
    answer = first / (1 - ratio)

    # Add successive daily masses directly as a partial sum.
    term = float(first)
    terms = []
    for _ in range(256):
        terms.append(term)
        term *= float(ratio)
    return exact(
        item,
        answer,
        math.fsum(terms),
        ("infinite-geometric-sum", "daily-mass-partial-sum"),
        {
            "report-first-day-only": first,
            "combine-two-days-as-first-term": (first + second) / (1 - ratio),
            "divide-by-ratio": first / ratio,
        },
    )


X_NAMES = ("lo", "x_second", "x_third", "x_fourth", "x_fifth", "x_sixth", "hi")
Y_NAMES = ("y_first", "y_second", "y_third", "y_fourth", "y_fifth", "y_sixth", "y_seventh")


def check_q05() -> dict[str, Any]:
    item, (count, *coordinates) = read(5, "count", *X_NAMES, *Y_NAMES)
    n = int(count)
    xs, ys = coordinates[: len(X_NAMES)], coordinates[len(X_NAMES) :]
    lo, hi = xs[0], xs[-1]
    need(count == n and n > 0, "the number of subintervals must be a positive integer")
    need(all(a < b for a, b in zip(xs, xs[1:])), "graph vertices must run from left to right")
    spec = spec_of(item)
    need(spec["kind"] == "function-graph" and len(spec["curves"]) == 1, "one function graph")
    need(not spec.get("points"), "the graph uses vertices without separate markers")
    width = (hi - lo) / n
    heights = dict(zip(xs, ys, strict=True))
    edges = [lo + i * width for i in range(n + 1)]
    middles = [(a + b) / 2 for a, b in zip(edges, edges[1:])]
    need(
        all(x in heights for x in [*edges, *middles, (lo + hi) / 2]),
        "the sample positions must be exact graph vertices",
    )
    answer = width * sum(heights[x] for x in middles)

    # Read the drawn heights in pixels and measure the rectangles against the SVG axes.
    svg = ET.fromstring((ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8"))
    frame = svg.find(f"{SVG}g[@id='frame']")
    need(frame is not None, "the SVG needs a coordinate frame")
    scale = Fraction(frame.attrib["data-scale"])
    x_origin = Fraction(frame.attrib["data-left"]) - Fraction(frame.attrib["data-xmin"]) * scale
    y_origin = Fraction(frame.attrib["data-top"]) + Fraction(frame.attrib["data-ymax"]) * scale
    curve = frame.find(f".//{SVG}polyline[@data-curve='f']")
    need(curve is not None, "the SVG needs the polyline for f")
    pixels = dict(tuple(map(Fraction, pair.split(","))) for pair in curve.attrib["points"].split())
    drawn = {(x - x_origin) / scale: (y_origin - y) / scale for x, y in pixels.items()}
    need(drawn == heights, "the drawn graph must preserve every exact vertex")
    pixel_width = (max(pixels) - min(pixels)) / n
    pixel_areas = [
        pixel_width * (y_origin - pixels[min(pixels) + (i + Fraction(1, 2)) * pixel_width])
        for i in range(n)
    ]
    return exact(
        item,
        answer,
        sum(pixel_areas, Fraction(0)) / scale**2,
        ("exact-midpoint-sum", "svg-rectangle-areas"),
        {
            "use-one-midpoint-rectangle": (hi - lo) * heights[(lo + hi) / 2],
            "use-left-endpoints": width * sum(heights[x] for x in edges[:-1]),
            "use-right-endpoints": width * sum(heights[x] for x in edges[1:]),
        },
    )


def check_q06() -> dict[str, Any]:
    item, (lo, hi, x_scale, phase, y_scale) = read(6, "lo", "hi", "x_scale", "phase", "y_scale")
    need(x_scale > 0 and y_scale > 0, "the phase scales must be positive")
    answer = phase + y_scale / 2
    need(answer - y_scale <= lo < answer < hi <= answer + y_scale, "one vertical-velocity zero")
    x_phase = answer / x_scale - Fraction(1, 2)
    need(x_phase.denominator != 1, "horizontal velocity must be nonzero")

    def y(t: float) -> float:
        return math.sin(math.pi * (t - float(phase)) / float(y_scale))

    # Locate the zero of the numerical derivative of the position component.
    numerical_zero = bisect(lambda t: derivative(y, t), float(lo), float(hi))
    errors = {
        "zero-vertical-position": phase,
        "halve-vertical-period": phase + y_scale / 4,
        "zero-horizontal-velocity": x_scale / 2,
    }
    need(
        all(lo < t < hi for t in errors.values()), "distractor times must be in the stated interval"
    )
    return exact(
        item,
        answer,
        numerical_zero,
        ("exact-cosine-zero", "numerical-velocity-root"),
        errors,
    )


INVERSE_ROWS = [
    ("first_x", "first_output", "first_slope"),
    ("middle_x", "middle_output", "middle_slope"),
    ("last_x", "last_output", "last_slope"),
]


def check_q07() -> dict[str, Any]:
    item, (target, *values) = read(7, "target", *(name for row in INVERSE_ROWS for name in row))
    xs, outputs, slopes = values[::3], values[1::3], values[2::3]
    for column in (xs, outputs):
        need(all(a < b for a, b in zip(column, column[1:])), "ordered increasing function table")
    need(all(slope > 0 for slope in slopes), "positive tabulated slopes")
    need(target in outputs and target in xs, "the target occurs in both table columns")
    row = outputs.index(target)
    preimage, slope = xs[row], slopes[row]
    wrong_row = xs.index(target)

    # Numerically invert a local increasing cubic with the value and slope in
    # the relevant row. With u = x - preimage, its output increment is mu + u^3.
    def inverse_offset(increment: float) -> float:
        return bisect(lambda u: float(slope) * u + u**3 - increment, -1, 1)

    numeric = derivative(inverse_offset, 0, h=1e-4)
    return exact(
        item,
        1 / slope,
        numeric,
        ("inverse-derivative-formula", "numerical-local-inverse"),
        {
            "omit-reciprocal": slope,
            "report-inverse-value": preimage,
            "read-target-as-input": 1 / slopes[wrong_row],
        },
    )


def check_q08() -> dict[str, Any]:
    item, (point, scale, divisor, offset, amplitude, value) = read(
        8, "at", "sine_scale", "divisor", "offset", "cosine_scale", "value"
    )
    need(scale != 0 and divisor != 0, "the rescaling must be nonzero")
    left = scale / divisor
    right = offset - amplitude
    need(left == right, "the one-sided limits must agree")

    # Estimate both one-sided limits by extrapolation using the original branches.
    def left_at(h: float) -> float:
        x = float(point) - h
        delta = x - float(point)
        return math.sin(float(scale) * delta) / (float(divisor) * delta)

    def right_at(h: float) -> float:
        x = float(point) + h
        return float(offset) - float(amplitude) * math.cos(x - float(point))

    h = 1e-3
    estimated = [(4 * branch(h / 2) - branch(h)) / 3 for branch in (left_at, right_at)]
    worst = max(estimated, key=lambda result: relative_gap(float(left), result))
    return exact(
        item,
        left,
        worst,
        ("exact-one-sided-limits", "one-sided-numeric-extrapolation"),
        {
            "report-point-value": value,
            "substitute-zero-for-cosine-of-zero": offset,
            "drop-left-denominator-coefficient": scale,
        },
    )


Q01_TASK = r"What is the value of \(h'(<<at>>)\)?"
Q02_TASK = (
    r"Which additional condition guarantees that \(f\) attains both an absolute maximum "
    "and an absolute minimum on this interval?"
)
Q03_TASK = r"What is the value of \(k\)?"
Q04_TASK = (
    "If this process continues indefinitely, what total mass of seeds, in grams, will be set aside?"
)
Q05_TASK = (
    r"What is the midpoint Riemann sum for \(\int_{<<lo>>}^{<<hi>>} f(x)\,dx\) "
    "using <<count>> equal subintervals?"
)
Q06_TASK = "At what time is the particle's velocity vector horizontal and nonzero?"
Q07_TASK = r"What is the value of \(g'(<<target>>)\)?"
Q08_TASK = r"What is the value of \(\lim_{x\to <<at>>} f(x)\)?"

STEM = {
    1: (
        Q01_TASK,
        [
            bound(
                "stem",
                r"The table gives values of differentiable functions \(f\) and \(g\) and their "
                r"derivatives at \(x=<<at>>\).",
                "0",
            ),
            bound("stem", "Quantity", "1.columns.0"),
            bound("stem", r"\(f\)", "1.columns.1"),
            bound("stem", r"\(g\)", "1.columns.2"),
            bound("stem", "Function value", "1.rows.0.0"),
            bound("stem", r"\(<<f_value>>\)", "1.rows.0.1"),
            bound("stem", r"\(<<g_value>>\)", "1.rows.0.2"),
            bound("stem", "Derivative", "1.rows.1.0"),
            bound("stem", r"\(<<f_derivative>>\)", "1.rows.1.1"),
            bound("stem", r"\(<<g_derivative>>\)", "1.rows.1.2"),
            bound("stem", r"Let \(h(x)=f(x)g(x)\).", "2"),
            bound("stem", Q01_TASK, "2"),
        ],
    ),
    2: (
        Q02_TASK,
        [
            bound(
                "stem",
                r"A function \(f\) is defined on the closed interval \([<<lower>>,<<upper>>]\).",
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
                r"The region bounded by \(x=<<slope>>y+<<intercept>>\), the \(y\)-axis, "
                r"\(y=<<lower>>\), and \(y=<<upper>>\) is revolved about the \(y\)-axis.",
                "0",
            ),
            bound("stem", r"The resulting solid has volume \(k\pi\).", "0"),
            bound("stem", Q03_TASK, "0"),
        ],
    ),
    4: (
        Q04_TASK,
        [
            bound(
                "stem",
                "At a seed library, a volunteer sets aside <<first_mass>> grams of seeds on the "
                "first day and <<next_mass>> grams on the next day.",
                "0",
            ),
            bound(
                "stem",
                "Each day after the first, the mass of seeds set aside is the same fraction of the "
                "mass set aside on the previous day.",
                "0",
            ),
            bound("stem", Q04_TASK, "0"),
        ],
    ),
    5: (
        Q05_TASK,
        [
            bound("stem", r"The graph of \(f\) is shown.", "0"),
            bound("stem", Q05_TASK, "2"),
            *(
                bound("figure", f"<<{name}>>", f"curves.f.data.{i}.{axis}")
                for i, pair in enumerate(zip(X_NAMES, Y_NAMES, strict=True))
                for axis, name in enumerate(pair)
            ),
            bound("figure", "y = f(x)", "curves.f.label"),
        ],
    ),
    6: (
        Q06_TASK,
        [
            bound("stem", r"A particle moves in the \(xy\)-plane.", "0"),
            bound("stem", r"For \(<<lo>><t<<<hi>>\), its position vector is given by", "0"),
            bound(
                "stem",
                r"\[r(t)=\left\langle \sin\left(\frac{\pi t}{<<x_scale>>}\right),"
                r"\,\sin\left(\frac{\pi(t-<<phase>>)}{<<y_scale>>}\right)\right\rangle.\]",
                "1",
            ),
            bound("stem", Q06_TASK, "2"),
        ],
    ),
    7: (
        Q07_TASK,
        [
            bound(
                "stem",
                r"The table gives selected values of a differentiable, strictly increasing "
                r"function \(f\) and its derivative.",
                "0",
            ),
            bound("stem", r"\(x\)", "1.columns.0"),
            bound("stem", r"\(f(x)\)", "1.columns.1"),
            bound("stem", r"\(f'(x)\)", "1.columns.2"),
            *(
                bound("stem", rf"\(<<{name}>>\)", f"1.rows.{row}.{col}")
                for row, columns in enumerate(INVERSE_ROWS)
                for col, name in enumerate(columns)
            ),
            bound("stem", r"Let \(g\) be the inverse of \(f\).", "2"),
            bound("stem", Q07_TASK, "2"),
        ],
    ),
    8: (
        Q08_TASK,
        [
            bound(
                "stem",
                r"For \(x<<<at>>\), "
                r"\(f(x)=\frac{\sin(<<sine_scale>>(x-<<at>>))}{<<divisor>>(x-<<at>>)}\).",
                "0",
            ),
            bound(
                "stem",
                r"For \(x><<at>>\), \(f(x)=<<offset>>-<<cosine_scale>>\cos(x-<<at>>)\).",
                "0",
            ),
            bound("stem", r"Also, \(f(<<at>>)=<<value>>\).", "0"),
            bound("stem", Q08_TASK, "0"),
        ],
    ),
}

CHECKS = {
    f"{PREFIX}{number:02}": check
    for number, check in enumerate(
        (check_q01, check_q02, check_q03, check_q04, check_q05, check_q06, check_q07, check_q08), 1
    )
}


def records() -> dict[str, dict[str, Any]]:
    """Recompute the eight author-side records by full item ID."""
    return {item_id: check() for item_id, check in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False, width=100), end="")
