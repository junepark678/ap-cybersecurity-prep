"""Machine checks of the six free-response questions of bc-1, each part recomputed twice.

`python tests/bc_machine_frq.py` prints the `machine` record of every part, which is what the
ledger holds (`reviews/calculus-bc/bc-1/checks.yaml`, one row for each part); the test in
`tests/test_bc_machine_frq.py` compares the two. The conventions are those of
`tests/bc_machine_bc1.py` (the multiple-choice checks): every number comes from the record's
`params` after the validator's own check of the stem and the figure against the params, every
part's `task` and `bindings` are constants of the check (so an edit made consistently in the
record fails here), and two methods that share no code decide the answer.

* `bc-1-frq-b-q01` (`exact`): f' is the piecewise linear graph of the figure. Method 1 reads the
  vertices from the figure spec and adds exact trapezoid areas (`Fraction`); method 2 reads the
  vertices back from the drawn SVG and sums midpoints on a fine exact mesh. The figure itself is
  checked once more here, from the SVG alone: every mark lies on the drawn polyline within half
  a grid unit (the rule of `bc_figures`, recomputed) and on a grid intersection, and the long
  description lists the vertices and the shape of each segment and names none of the zeros the
  exact methods find (`describe: vertices`: the parts ask the student to read them).
* `bc-1-frq-a-q02` (`numeric`): the velocity components are rebuilt from the params. The slope,
  the rate of change of the speed, the distance and the height are each found by closed form or
  adaptive quadrature and by an independent method (a difference quotient of the positions, a
  polyline of the positions, the closed-form antiderivative). The calculator path strings are
  rebuilt from the params and followed to the key, and the rounding of a three-decimal answer is
  checked as in the multiple-choice items (rounded, truncated, margin, premature rounding).
* `bc-1-frq-a-q01` (`numeric`): a grain silo with a loading rate and a shipping rate. The net
  change, the sign of the net rate, the time of the greatest amount (a root) and that amount, and
  an average rate of change are each found by closed form and by quadrature of the typed path.
* `bc-1-frq-b-q02` (an implicit curve: `structural`, `exact`, `exact`, `editorial`): the slope and
  the second derivative by the quotient rule and by a second implicit differentiation; the
  estimate and the horizontal tangent from exact fractions and the branch of the curve.
* `bc-1-frq-b-q03` (Euler and a logistic equation: `exact`, `editorial`, `structural`,
  `editorial`): two Euler steps in exact fractions and a fine Runge-Kutta run; the closed form
  against the differential equation and the initial value, by substitution at many points.
* `bc-1-frq-b-q04` (a series: `structural`, `exact`, `exact`): the coefficients of the series of
  f from the geometric series and by summing against the integral; the interval from the ratio of
  coefficients and the end-point series; the error bound from the first omitted term and a long
  partial sum.

A part of kind `none` (an editorial statement) has no machine value and no methods; the script runs
a sanity check on the statement instead.
"""

from __future__ import annotations

import math
import re
import sys
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from typing import Any

import bc_machine_lib as lib
import yaml
from apcy import bc_calc_expr, bc_frq
from bc_machine_bc1 import (
    ITEMS,
    CheckFailure,
    bound,
    load,
    need,
    num,
    numeric_record,
    record,
    spec_of,
)
from bc_machine_lib import (
    agreement_text,
    bisect,
    derivative,
    gauss_kronrod,
    reference_text,
    relative_gap,
    round_half,
    rounded_text,
    truncated_text,
)

Binding = tuple[str, str, str]
PartConstants = dict[str, tuple[str, list[Binding]]]


def values_of(
    item: dict[str, Any],
    shared: list[Binding],
    parts: PartConstants,
    items_root: Path | None = None,
) -> dict[str, Fraction]:
    """Every param of the question, after the validator's own check and the constants of this
    check: the shared bindings, and each part's task phrase and bindings."""
    problems = bc_frq.param_problems(item, items_root or ITEMS)
    need(not problems, "; ".join(f"{p.where}: {p.measured}" for p in problems))
    have = sorted((b["in"], b.get("at", ""), b["text"]) for b in item["bindings"])
    need(have == sorted(shared), f"the shared bindings differ from the ones read here: {have}")
    need([p["part"] for p in item["parts"]] == list(parts), "the parts differ from this check's")
    for part in item["parts"]:
        task, bindings = parts[part["part"]]
        at = f"{item['id']}/{part['part']}"
        need(part["task"] == task, f"{at}: the task is {part['task']!r}, not {task!r}")
        got = sorted((b["in"], b.get("at", ""), b["text"]) for b in part.get("bindings", []))
        need(got == sorted(bindings), f"{at}: the bindings differ from the ones read here: {got}")
    return bc_frq.all_params(item)


def part_of(item: dict[str, Any], letter: str) -> dict[str, Any]:
    return next(p for p in item["parts"] if p["part"] == letter)


def point_ids(part: dict[str, Any]) -> list[str]:
    return [c["id"] for c in part["rubric"]]


def rubric_matches_answer(part: dict[str, Any], reference: str, kind: str) -> None:
    """The part's answer record is what the machine recomputed: the number the rubric accepts is
    the one the answer states, and a three-decimal rubric names the value the check rounds to."""
    answer = part["answer"]
    if "value" in answer:
        need(answer["value"] == reference, f"the answer value {answer['value']} is not {reference}")
    need(kind in ("exact", "numeric"), kind)


# -- bc-1-frq-b-q01: the graph of f' and its accumulation -------------------------------------

Q01_SHARED = [
    bound(
        "stem",
        r"The function \(f\) is differentiable on the closed interval \([<<lo>>, <<hi>>]\) and "
        r"\(f(<<at_zero>>) = <<f_zero>>\).",
    ),
    bound(
        "stem",
        r"The graph of \(f'\), the derivative of \(f\), consists of line segments and is shown.",
    ),
    *(
        bound("figure", f"<<v{i + 1}{axis}>>", f"curves.fprime.data.{i}.{j}")
        for i in range(6)
        for j, axis in enumerate("xy")
    ),
    bound("figure", "y = f′(x)", "curves.fprime.label"),
]
Q01_PARTS: PartConstants = {
    "a": (
        r"Find \(g(-3)\) and \(g(4)\)",
        [
            bound("stem", r"Let \(g(x) = \int_<<g_from>>^x f'(t)\,dt\)."),
            bound("stem", r"Find \(g(<<g_in_a>>)\) and \(g(<<g_in_b>>)\)"),
        ],
    ),
    "b": (
        r"Find the \(x\)-coordinate of the point at which \(f\) has a relative minimum on the open "
        r"interval \((-4, 6)\)",
        [
            bound(
                "stem",
                r"Find the \(x\)-coordinate of the point at which \(f\) has a relative minimum on "
                r"the open interval \((<<lo>>, <<hi>>)\)",
            )
        ],
    ),
    "c": (r"On what open interval is the graph of \(f\) concave down", []),
    "d": (
        r"Find the absolute minimum value of \(f\) on the closed interval \([-4, 6]\)",
        [
            bound(
                "stem",
                r"Find the absolute minimum value of \(f\) on the closed interval "
                r"\([<<lo>>, <<hi>>]\)",
            )
        ],
    ),
}

Point = tuple[Fraction, Fraction]


def piece_value(points: list[Point], x: Fraction) -> Fraction:
    """The value at x of the polyline through `points` (exact; outside it is an error)."""
    need(points[0][0] <= x <= points[-1][0], f"{x} is outside the graph")
    for (x0, y0), (x1, y1) in zip(points, points[1:], strict=False):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    raise CheckFailure(f"no piece at {x}")


def trapezoids(points: list[Point], a: Fraction, b: Fraction) -> Fraction:
    """The integral of the polyline from a to b: exact trapezoid areas between the vertices and the
    ends (method 1)."""
    if a > b:
        return -trapezoids(points, b, a)
    knots = sorted({a, b, *(x for x, _ in points if a < x < b)})
    total = Fraction(0)
    for left, right in zip(knots, knots[1:], strict=False):
        total += (piece_value(points, left) + piece_value(points, right)) * (right - left) / 2
    return total


def midpoint_sum(
    sample: Callable[[Fraction], Fraction], a: Fraction, b: Fraction, cells: int
) -> Fraction:
    """The integral by the midpoint rule on `cells` equal cells (method 2). Exact for a polyline
    whose vertices fall on cell ends, so the two methods must agree to the last digit."""
    if a == b:
        return Fraction(0)
    if a > b:
        return -midpoint_sum(sample, b, a, cells)
    width = (b - a) / cells
    return (
        sum((sample(a + (i + Fraction(1, 2)) * width) for i in range(cells)), Fraction(0)) * width
    )


SVG_NUMBER = r"(-?\d+(?:\.\d+)?)"


def drawn_polyline(
    svg: str,
) -> tuple[list[Point], dict[str, Fraction], list[tuple[Fraction, Fraction]]]:
    """The curve, the frame and the marks of a figure read from the SVG text alone: the polyline's
    vertices as (x, y) in coordinates, the frame's `left`, `top`, `scale`, `step`, and the marks'
    centres in coordinates."""
    frame_match = re.search(r'<g id="frame"([^>]*)>', svg)
    need(frame_match is not None, "the SVG has no frame")
    frame = {
        k: Fraction(v)
        for k, v in re.findall(r'data-(\w+)="' + SVG_NUMBER + '"', frame_match.group(1))  # type: ignore[union-attr]
    }
    for name in ("left", "top", "scale", "step", "ymax", "xmin"):
        need(name in frame, f"the frame has no {name}")
    curves = re.findall(r'<polyline class="curve"[^>]* points="([^"]+)"', svg)
    need(len(curves) == 1, f"{len(curves)} curves drawn")

    def coordinates(px: Fraction, py: Fraction) -> Point:
        return (
            frame["xmin"] + (px - frame["left"]) / frame["scale"],
            frame["ymax"] - (py - frame["top"]) / frame["scale"],
        )

    points = [
        coordinates(Fraction(a), Fraction(b))
        for a, b in (pair.split(",") for pair in curves[0].split())
    ]
    marks = [
        coordinates(Fraction(cx), Fraction(cy))
        for cx, cy in re.findall(
            r'<circle class="mark"[^>]* cx="' + SVG_NUMBER + '" cy="' + SVG_NUMBER + '"', svg
        )
    ]
    return points, frame, marks


def check_q01_figure(item: dict[str, Any], vertices: list[Point]) -> None:
    """The figure, from the SVG alone: the polyline is the spec's data, every mark is on it (within
    half a grid unit, and here exactly) and on a grid intersection, and it is drawn in the
    window."""
    svg = (ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8")
    drawn, frame, marks = drawn_polyline(svg)
    need(drawn == vertices, f"the drawn curve {drawn} is not the vertices {vertices}")
    half = frame["step"] / 2
    spec = spec_of(item)
    need(len(marks) == len(spec["points"]) == len(vertices), "one mark at each vertex")
    for x, y in marks:
        need(
            abs(piece_value(drawn, x) - y) <= half,
            f"the mark at ({x}, {y}) is more than half a grid unit from the curve",
        )
        need(
            x % frame["step"] == 0 and y % frame["step"] == 0,
            f"the mark at ({x}, {y}) is not on a grid intersection",
        )
    need(sorted(marks) == sorted(vertices), "the marks are the vertices")
    window = spec["window"]
    for x, y in drawn:
        need(window["x"][0] <= x <= window["x"][1], f"{x} is outside the window")
        need(window["y"][0] <= y <= window["y"][1], f"{y} is outside the window")
    for mark in spec["points"]:
        need(mark["mark"] == "filled", f"mark {mark} is not filled")
    # The long description lists the vertices and the shape of each segment and nothing the parts
    # ask for: no crossing of the axis, no sign change and none of the zeros found below.
    wording = item["figure"]["long_description"].replace("−", "-")
    for x, y in vertices:
        need(
            f"({num(x)}, {num(y)})" in wording, f"the long description omits the vertex ({x}, {y})"
        )
    for word in ("cross", "touch", "x-axis", "sign", "minimum", "maximum", "concave"):
        need(word not in wording, f"the long description says {word!r}")
    for x in zeros_of(vertices):
        need(f"x = {num(x)}" not in wording, f"the long description states the zero x = {x}")


def zeros_of(points: list[Point]) -> list[Fraction]:
    """The x-values where the polyline crosses the axis between its vertices or at one."""
    found: list[Fraction] = []
    for (x0, y0), (x1, y1) in zip(points, points[1:], strict=False):
        if y0 == 0:
            found.append(x0)
        elif y0 * y1 < 0:
            found.append(x0 - y0 * (x1 - x0) / (y1 - y0))
    if points[-1][1] == 0:
        found.append(points[-1][0])
    return sorted(set(found))


def fraction_text(value: Fraction) -> str:
    return (
        str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"
    )


def exact_part(reference: str, methods: list[str]) -> dict[str, Any]:
    return record("exact", reference, methods, "0")


def check_q01() -> dict[str, dict[str, Any]]:
    item = load("bc-1-frq-b-q01")
    v = values_of(item, Q01_SHARED, Q01_PARTS)
    lo, hi, f0 = v["lo"], v["hi"], v["f_zero"]
    vertices: list[Point] = [(v[f"v{i}x"], v[f"v{i}y"]) for i in range(1, 7)]
    need(vertices[0][0] == lo and vertices[-1][0] == hi, "the graph spans the interval of the stem")
    need(v["at_zero"] == 0 and v["g_from"] == v["at_zero"], "g starts where f is given")
    check_q01_figure(item, vertices)

    # Method 2's data come from the drawn SVG, not from the spec.
    drawn, _, _ = drawn_polyline((ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8"))

    def accumulate(points: list[Point], x: Fraction) -> Fraction:
        """The integral of f' from 0 to x by method 1 (exact trapezoids over the spec's data)."""
        return trapezoids(points, v["g_from"], x)

    def accumulate_mesh(x: Fraction) -> Fraction:
        """The same integral by method 2 (midpoints of the drawn curve, cells of width 1/100)."""
        return midpoint_sum(lambda t: piece_value(drawn, t), v["g_from"], x, int(abs(x) * 100))

    # (a) g(-3) and g(4).
    first, second = v["g_in_a"], v["g_in_b"]
    got = (accumulate(vertices, first), accumulate(vertices, second))
    mesh = (accumulate_mesh(first), accumulate_mesh(second))
    need(got == mesh, f"the two methods disagree: {got} and {mesh}")
    part_a = part_of(item, "a")
    need(
        part_a["answer"]["values"] == {"a1": fraction_text(got[0]), "a2": fraction_text(got[1])},
        f"the answer values are not {got}",
    )
    # The errors the rubric names: limits not reversed (2), the triangle below the axis left out
    # (3), the triangle above the axis left out (-5) and every area counted as positive (6).
    t = trapezoids
    need(-got[0] == 2, "g(-3) with the limits not reversed")
    need(t(vertices, Fraction(-3), Fraction(-1)) == 3, "the triangle below the axis left out")
    need(t(vertices, Fraction(0), Fraction(3)) == -5, "the triangle above the axis left out")
    unsigned = sum(
        (abs(t(vertices, Fraction(a), Fraction(b))) for a, b in ((0, 2), (2, 3), (3, 4))),
        Fraction(0),
    )
    need(unsigned == 6, f"every area counted as positive: {unsigned}")
    a_record = exact_part(
        f"g(-3) = {fraction_text(got[0])}; g(4) = {fraction_text(got[1])}",
        ["signed-area-trapezoids", "drawn-curve-midpoint-sum"],
    )

    # The function f: f(x) = f(0) + the integral of f' from 0 to x.
    def f_exact(x: Fraction) -> Fraction:
        return f0 + accumulate(vertices, x)

    def f_mesh(x: Fraction) -> Fraction:
        return f0 + accumulate_mesh(x)

    zeros = zeros_of(vertices)
    need(zeros == [Fraction(-1), Fraction(3)], f"the zeros of f' are {zeros}")

    # (b) the relative minimum on the open interval: the sign of f' changes from - to +.
    def sign_changes(
        sample: Callable[[Fraction], Fraction], cells: Fraction
    ) -> dict[str, list[Fraction]]:
        out: dict[str, list[Fraction]] = {"min": [], "max": []}
        x = lo + cells
        while x < hi:
            before, after = sample(x - cells / 2), sample(x + cells / 2)
            if before < 0 < after:
                out["min"].append(x)
            if before > 0 > after:
                out["max"].append(x)
            x += cells
        return out

    exact_changes = {
        "min": [
            z
            for z in zeros
            if piece_value(vertices, z - Fraction(1, 4))
            < 0
            < piece_value(vertices, z + Fraction(1, 4))
        ],
        "max": [
            z
            for z in zeros
            if piece_value(vertices, z - Fraction(1, 4))
            > 0
            > piece_value(vertices, z + Fraction(1, 4))
        ],
    }
    scanned = sign_changes(lambda t: piece_value(drawn, t), Fraction(1, 2))
    need(
        exact_changes == {"min": [Fraction(3)], "max": [Fraction(-1)]},
        f"sign changes {exact_changes}",
    )
    # Method 2: f sampled on the mesh has its least interior value at the relative minimum.
    mesh_points = [lo + Fraction(i, 4) for i in range(1, int((hi - lo) * 4))]
    local_min = [
        x
        for x in mesh_points
        if f_mesh(x) < f_mesh(x - Fraction(1, 4)) and f_mesh(x) < f_mesh(x + Fraction(1, 4))
    ]
    need(local_min == [Fraction(3)], f"the mesh finds relative minima {local_min}")
    need(scanned["min"] == [Fraction(3)], "the drawn curve's sign change")
    need(
        piece_value(vertices, Fraction(3) + Fraction(1, 1000))
        - piece_value(vertices, Fraction(3) - Fraction(1, 1000))
        > 0,
        "f'' is positive at the relative minimum",
    )
    part_b = part_of(item, "b")
    rubric_matches_answer(part_b, fraction_text(exact_changes["min"][0]), "exact")
    b_record = exact_part(
        fraction_text(exact_changes["min"][0]), ["sign-change-of-f-prime", "mesh-scan-of-f"]
    )

    # (c) the interval where f is concave down: f' strictly decreasing.
    def slope_intervals(points: list[Point]) -> list[tuple[Fraction, Fraction]]:
        return [(x0, x1) for (x0, y0), (x1, y1) in zip(points, points[1:], strict=False) if y1 < y0]

    down = slope_intervals(vertices)
    need(down == [(Fraction(-2), Fraction(0))], f"f' decreases on {down}")
    scan_down = [
        (a, a + Fraction(1, 4))
        for a in (lo + Fraction(i, 4) for i in range(int((hi - lo) * 4)))
        if piece_value(drawn, a + Fraction(1, 4)) < piece_value(drawn, a)
    ]
    need(
        scan_down[0][0] == down[0][0]
        and scan_down[-1][1] == down[0][1]
        and len(scan_down) == int((down[0][1] - down[0][0]) * 4),
        f"the mesh finds f' decreasing on {scan_down[0][0]} to {scan_down[-1][1]}",
    )
    part_c = part_of(item, "c")
    need(
        [Fraction(e) for e in part_c["answer"]["interval"]] == list(down[0]),
        "the answer's interval",
    )
    c_record = exact_part(
        f"({fraction_text(down[0][0])}, {fraction_text(down[0][1])})",
        ["slope-of-each-segment", "mesh-scan-of-f-prime"],
    )

    # (d) the absolute minimum on the closed interval, by the candidates test and by a fine scan.
    candidates = sorted({lo, hi, *zeros})
    table = {x: f_exact(x) for x in candidates}
    least = min(table.values())
    where = [x for x, y in table.items() if y == least]
    need(where == [Fraction(3)] and least == -2, f"the candidates test gives {table}")
    wanted = {Fraction(-4): -1, Fraction(-1): 4, Fraction(3): -2, Fraction(6): 3}
    need(table == wanted, f"the candidate values are {table}")
    scan = [f_mesh(lo + Fraction(i, 4)) for i in range(int((hi - lo) * 4) + 1)]
    need(min(scan) == least and scan.index(min(scan)) == int((where[0] - lo) * 4), "the fine scan")
    part_d = part_of(item, "d")
    tex = " ".join(b.get("tex", "") for b in part_d["solution"])
    for x, y in table.items():
        need(
            re.search(rf"f\({num(x)}\) = [^,]*= {y}(?!\d)", tex) is not None,
            f"the worked solution does not state f({num(x)}) = {y}",
        )
    rubric_matches_answer(part_d, fraction_text(least), "exact")
    d_record = exact_part(fraction_text(least), ["candidates-test-exact-values", "fine-scan-of-f"])
    return {"a": a_record, "b": b_record, "c": c_record, "d": d_record}


# -- bc-1-frq-a-q02: the robot ----------------------------------------------------------------

Q02_SHARED = [
    bound(
        "stem",
        r"For time \(t\) in minutes, \(<<t_lo>> \le t \le <<t_hi>>\), the position "
        r"\((x(t), y(t))\) of the robot is measured in meters, with \(x\) along the face and "
        r"\(y\) the height above the ground.",
    ),
    bound(
        "stem", r"At time \(t = <<t_lo>>\) the robot is at the point \((<<x_start>>, <<y_start>>)\)"
    ),
    bound(
        "stem",
        r"its velocity, in meters per minute, is given by "
        r"\(x'(t) = <<x_a>> + <<x_b>>\cos\left(\frac{t}{<<x_c>>}\right)\) and "
        r"\(y'(t) = <<y_a>> + <<y_b>>\sin\left(\frac{t}{<<y_c>>}\right)\)",
    ),
]
X_PRIME = "<<x_a>>+<<x_b>>*cos(x/<<x_c>>)"
Y_PRIME = "<<y_a>>+<<y_b>>*sin(x/<<y_c>>)"
SPEED = f"sqrt(({X_PRIME})^2+({Y_PRIME})^2)"
Q02_PARTS: PartConstants = {
    "a": (
        r"Find \(\frac{dy}{dx}\) at time \(t = 4\)",
        [bound("stem", r"\(t = <<a_t>>\)"), bound("path", f"({Y_PRIME})/({X_PRIME})")],
    ),
    "b": (
        r"Is the speed of the robot increasing or decreasing at time \(t = 2\)",
        [bound("stem", r"\(t = <<b_t>>\)"), bound("path", SPEED)],
    ),
    "c": (
        r"Find the distance the robot travels from time \(t = 0\) to time \(t = 5\)",
        [
            bound("stem", r"\(t = <<t_lo>>\)"),
            bound("stem", r"\(t = <<c_hi>>\)"),
            bound("path", SPEED),
        ],
    ),
    "d": (
        r"Find the \(y\)-coordinate of the robot at time \(t = 6\)",
        [
            bound("stem", r"A guard rail runs along the horizontal line \(y = <<rail_y>>\)"),
            bound("stem", r"\(t = <<d_t>>\)"),
            bound("path", Y_PRIME),
        ],
    ),
}


def filled(template: str, v: dict[str, Fraction]) -> str:
    """A path template with its params written, as the record writes it."""
    return re.sub(r"<<([a-z_0-9]+)>>", lambda m: num(v[m.group(1)]), template)


def follow(part: dict[str, Any], op: str, expr: str) -> dict[str, Any]:
    """The part's only calculator step: its operation and its expression as rebuilt from the
    params (the typed string a student enters)."""
    need(len(part["calculator_path"]) == 1, f"{part['part']}: one calculator step")
    step = part["calculator_path"][0]
    need(step["op"] == op, f"{part['part']}: the step is {step['op']}, not {op}")
    need(step["expr"] == expr, f"{part['part']}: the path types {step['expr']}, not {expr}")
    return step


def decimal_part(
    part: dict[str, Any], value: float, second: float, methods: list[str], premature: float | None
) -> dict[str, Any]:
    """The machine record of a decimal-3 part, with the rubric's accepted value and premature
    rounding held to what the mathematics gives (the rubric accepts the rounded value and, when it
    differs, the truncated value: BC-A4)."""
    out = numeric_record(value, second, methods)
    rounded, truncated = rounded_text(value), truncated_text(value)
    carriers = [c for c in part["rubric"] if "rounding" in c]
    need(len(carriers) == 1, "one point carries the decimal value")
    point = carriers[0]
    need(part["answer"]["value"] == rounded, f"the answer value is not {rounded}")
    wanted = [rounded] if rounded == truncated else [rounded, truncated]
    need(point["rounding"]["accepted"] == wanted, f"the accepted values are not {wanted}")
    if premature is None:
        need(point["rounding"]["premature"] is None, "the rubric names a premature value")
    else:
        text = f"{premature:.3f}"
        need(point["rounding"]["premature"] == text, f"premature is {text}")
        need(text not in wanted, "premature rounding does not change the answer")
    return out


def check_q02() -> dict[str, dict[str, Any]]:
    item = load("bc-1-frq-a-q02")
    v = values_of(item, Q02_SHARED, Q02_PARTS)
    xa, xb, xc = float(v["x_a"]), float(v["x_b"]), float(v["x_c"])
    ya, yb, yc = float(v["y_a"]), float(v["y_b"]), float(v["y_c"])
    x0, y0 = float(v["x_start"]), float(v["y_start"])
    need(v["t_lo"] == 0, "the motion starts at t = 0")

    def xp(t: float) -> float:
        return xa + xb * math.cos(t / xc)

    def yp(t: float) -> float:
        return ya + yb * math.sin(t / yc)

    def xpp(t: float) -> float:
        return -xb / xc * math.sin(t / xc)

    def ypp(t: float) -> float:
        return yb / yc * math.cos(t / yc)

    def speed(t: float) -> float:
        return math.hypot(xp(t), yp(t))

    # The positions, found by antidifferentiating the velocity by hand; the second methods
    # use only these.
    def px(t: float) -> float:
        return x0 + xa * t + xb * xc * math.sin(t / xc)

    def py(t: float) -> float:
        return y0 + ya * t + yb * yc * (1 - math.cos(t / yc))

    need(abs(derivative(px, 1.3) - xp(1.3)) < 1e-9, "the position in x is an antiderivative")
    need(abs(derivative(py, 1.3) - yp(1.3)) < 1e-9, "the position in y is an antiderivative")

    # (a) dy/dx at t = 4: the quotient of the rates; second, the quotient of the difference
    # quotients of the positions.
    ta = float(v["a_t"])
    part_a = part_of(item, "a")
    step = follow(part_a, "evaluate", filled(f"({Y_PRIME})/({X_PRIME})", v))
    need(step["at"] == num(v["a_t"]), "the path evaluates at the stem's time")
    slope = yp(ta) / xp(ta)
    slope2 = derivative(py, ta) / derivative(px, ta)
    typed = bc_calc_expr.compile_expr(step["expr"])(ta)
    need(abs(typed - slope) < 1e-12, f"the calculator path gives {typed}, not {slope}")
    early = round_half(yp(ta)) / round_half(xp(ta))
    a_record = decimal_part(
        part_a, slope, slope2, ["quotient-of-rates", "quotient-of-position-differences"], early
    )
    a_record["calc_path"] = "pending"
    need(abs(round_half(early) - 5.207) < 1e-12, "premature rounding gives 5.207")
    need(round_half(xp(ta)) == 0.752, "x'(4) rounds to 0.752")
    need(rounded_text(yp(ta) / round_half(xp(ta))) == "5.207", "rounding x'(4) alone gives 5.207")
    need(rounded_text(round_half(yp(ta)) / xp(ta)) == "5.210", "rounding y'(4) alone leaves 5.210")
    need(rounded_text(1 / slope) == "0.192", "the reciprocal named in the rubric")

    # (b) the speed at t = 2: its rate of change, by closed form and by a difference quotient of
    # the speed function the calculator path types.
    tb = float(v["b_t"])
    part_b = part_of(item, "b")
    step = follow(part_b, "derivative", filled(SPEED, v))
    need(step["at"] == num(v["b_t"]), "the path differentiates at the stem's time")
    rate = (xp(tb) * xpp(tb) + yp(tb) * ypp(tb)) / speed(tb)
    typed_speed = bc_calc_expr.compile_expr(step["expr"])
    rate2 = derivative(typed_speed, tb)
    gap = relative_gap(rate, rate2)
    need(gap <= 1e-9, f"the methods differ by {gap}")
    need(rate < 0, "the speed is decreasing")
    need(rounded_text(rate) == part_b["answer"]["value"], "the answer value of part b")
    need("Decreasing" in part_b["answer"]["text"], "the answer states the direction")
    need(
        abs(xp(tb) * xpp(tb) + yp(tb) * ypp(tb) - (-2.327)) < 1e-3
        and abs(speed(tb) - 4.611) < 1e-3,
        "the values of the second method named in the solution",
    )
    b_record = record(
        "numeric",
        reference_text(rate),
        ["derivative-of-speed", "speed-difference-quotient"],
        agreement_text(gap),
        active=True,
    )

    # (c) the distance from t = 0 to t = 5: quadrature of the speed, and the length of the polyline
    # through the positions (Richardson on two meshes).
    tc = float(v["c_hi"])
    part_c = part_of(item, "c")
    step = follow(part_c, "integral", filled(SPEED, v))
    need((step["from"], step["to"]) == (num(v["t_lo"]), num(v["c_hi"])), "the path's limits")
    length = gauss_kronrod(speed, 0.0, tc)

    def polyline(n: int) -> float:
        total, prev = 0.0, (px(0.0), py(0.0))
        for i in range(1, n + 1):
            t = tc * i / n
            here = (px(t), py(t))
            total += math.hypot(here[0] - prev[0], here[1] - prev[1])
            prev = here
        return total

    n = 100_000
    length2 = (4 * polyline(2 * n) - polyline(n)) / 3
    typed_length = gauss_kronrod(
        bc_calc_expr.compile_expr(step["expr"]), float(step["from"]), float(step["to"])
    )
    need(abs(typed_length - length) < 1e-10, "the calculator path's integral")
    c_record = decimal_part(
        part_c, length, length2, ["speed-quadrature", "polyline-of-positions"], None
    )
    c_record["calc_path"] = "pending"
    need(
        "meters" in part_c["answer"]["text"]
        and next(c for c in part_c["rubric"] if c["id"] == "c2")["units"] == "meters",
        "units",
    )

    # (d) the height at t = 6: y(0) plus the integral of y', and the closed form; then the rail.
    td = float(v["d_t"])
    part_d = part_of(item, "d")
    step = follow(part_d, "integral", filled(Y_PRIME, v))
    need((step["from"], step["to"]) == (num(v["t_lo"]), num(v["d_t"])), "the path's limits")
    change = gauss_kronrod(
        bc_calc_expr.compile_expr(step["expr"]), float(step["from"]), float(step["to"])
    )
    height = y0 + gauss_kronrod(yp, 0.0, td)
    height2 = py(td)
    need(abs(y0 + change - height) < 1e-10, "the calculator path's integral")
    rail = float(v["rail_y"])
    need(height > rail and "above" in part_d["answer"]["text"], "the robot is above the rail")
    need(
        rounded_text(round_half(change) + y0) == rounded_text(height),
        "premature rounding of the integral",
    )
    need(rounded_text(change) == "18.745", "the change in height named in the rubric")
    d_record = decimal_part(
        part_d, height, height2, ["initial-plus-quadrature", "closed-form-antiderivative"], None
    )
    d_record["calc_path"] = "pending"
    return {"a": a_record, "b": b_record, "c": c_record, "d": d_record}


# -- bc-1-frq-a-q01: the grain silo ---------------------------------------------------------------

A01_SHARED = [
    bound(
        "stem",
        r"For time \(t\) in hours, \(<<t_lo>> \le t \le <<t_hi>>\), grain is loaded into the "
        r"silo at the rate \(L(t) = <<l_a>> + <<l_b>>\sin\left(\frac{t}{<<l_c>>}\right)\) tons "
        r"per hour and shipped out at the rate \(S(t) = <<s_a>> + <<s_b>>t\) tons per hour",
    ),
    bound("stem", r"At time \(t = <<t_lo>>\), the silo holds <<a_init>> tons of grain"),
]
NET = "<<l_a>>+<<l_b>>*sin(x/<<l_c>>)-(<<s_a>>+<<s_b>>*x)"
QUOTIENT = "(<<l_a>>+<<l_b>>*sin(x/<<l_c>>)-(<<l_a>>+<<l_b>>*sin(<<t_lo>>/<<l_c>>)))/(x-<<t_lo>>)"
A01_PARTS: PartConstants = {
    "a": (
        r"Find the net change in the amount of grain in the silo from time \(t = 0\) to time "
        r"\(t = 6\)",
        [
            bound("stem", r"\(t = <<t_lo>>\)"),
            bound("stem", r"\(t = <<a_hi>>\)"),
            bound("path", NET),
        ],
    ),
    "b": (
        r"Is the amount of grain in the silo increasing or decreasing at time \(t = 7.7\)",
        [bound("stem", r"\(t = <<b_t>>\)"), bound("path", NET)],
    ),
    "c": (
        r"Find the greatest amount of grain in the silo during the time interval "
        r"\(0 \le t \le 10\)",
        [bound("stem", r"\(<<t_lo>> \le t \le <<t_hi>>\)"), bound("path", NET)],
    ),
    "d": (
        r"Find the average rate of change of the loading rate \(L\) over the time interval "
        r"\(0 \le t \le 6\)",
        [bound("stem", r"\(<<t_lo>> \le t \le <<d_hi>>\)"), bound("path", QUOTIENT)],
    ),
}


def check_a_q01() -> dict[str, dict[str, Any]]:
    item = load("bc-1-frq-a-q01")
    v = values_of(item, A01_SHARED, A01_PARTS)
    la, lb, lc = float(v["l_a"]), float(v["l_b"]), float(v["l_c"])
    sa, sb = float(v["s_a"]), float(v["s_b"])
    start, lo, hi = float(v["a_init"]), float(v["t_lo"]), float(v["t_hi"])
    need(lo == 0, "the amounts are measured from t = 0")

    def loading(t: float) -> float:
        return la + lb * math.sin(t / lc)

    def shipping(t: float) -> float:
        return sa + sb * t

    def net(t: float) -> float:
        return loading(t) - shipping(t)

    # The change in the amount, found by antidifferentiating the net rate by hand; the second
    # methods use only this function or only the typed expression.
    def change(t: float) -> float:
        return (la - sa) * t + lb * lc * (1 - math.cos(t / lc)) - sb * t * t / 2

    need(
        abs(derivative(change, 1.3) - net(1.3)) < 1e-9, "the change is an antiderivative of the net"
    )
    typed_net = bc_calc_expr.compile_expr(filled(NET, v))

    # (a) the net change from t = 0 to t = 6: the closed form, then quadrature of the typed path.
    part_a = part_of(item, "a")
    step = follow(part_a, "integral", filled(NET, v))
    need((step["from"], step["to"]) == (num(v["t_lo"]), num(v["a_hi"])), "the path's limits")
    ta = float(v["a_hi"])
    first = change(ta)
    second = gauss_kronrod(typed_net, float(step["from"]), float(step["to"]))
    a_record = decimal_part(
        part_a, first, second, ["closed-form-antiderivative", "quadrature-of-the-typed-path"], None
    )
    need(rounded_text(gauss_kronrod(loading, 0.0, ta)) == "220.472", "the loaded amount alone")
    need(abs(gauss_kronrod(shipping, 0.0, ta) - 114) < 1e-9, "the shipped amount")
    need(
        abs(gauss_kronrod(loading, 0.0, ta) - gauss_kronrod(shipping, 0.0, ta) - first) < 1e-9,
        "the difference of the two integrals is the net change",
    )
    need(
        part_a["answer"]["text"] == f"{rounded_text(first)} tons",
        f"the answer text is not {rounded_text(first)} tons: {part_a['answer']['text']!r}",
    )
    need(
        next(c for c in part_a["rubric"] if c["id"] == "a2")["units"] == "tons",
        "the units point names tons",
    )

    # (b) increasing or decreasing at t = 7.7: the sign of the net rate, and of the derivative of
    # the closed-form change. The two rates are close (the loading rate is 33.788 and the shipping
    # rate 33.1), so a bound such as sin(t/3) > 1/2 does not settle the sign without the values.
    tb = float(v["b_t"])
    part_b = part_of(item, "b")
    step = follow(part_b, "evaluate", filled(NET, v))
    need(step["at"] == num(v["b_t"]), "the path evaluates at the stem's time")
    rate = net(tb)
    rate2 = derivative(change, tb)
    gap = relative_gap(rate, rate2)
    need(gap <= 1e-9, f"the methods differ by {gap}")
    need(abs(typed_net(tb) - rate) < 1e-12, "the path's value")
    need(rate > 0, "the amount is increasing")
    need(
        part_b["answer"]["text"]
        == f"Increasing: the rate of change of the amount of grain at t = {num(v['b_t'])} is "
        f"{rounded_text(rate)} tons per hour, which is positive",
        f"the answer text of part b: {part_b['answer']['text']!r}",
    )
    need(rounded_text(rate) == part_b["answer"]["value"], "the answer value of part b")
    need(
        rounded_text(loading(tb)) == "33.788" and abs(shipping(tb) - 33.1) < 1e-9,
        "the two rates named in the rubric",
    )
    need(
        math.sin(tb / lc) > 0.5 and la + lb * 0.5 < shipping(tb) < loading(tb),
        "the bound sin > 1/2 gives only L > 33, which is below S = 33.1",
    )
    need(rounded_text(derivative(net, tb)) == "-8.035", "the derivative named in the rubric")
    b_record = record(
        "numeric",
        reference_text(rate),
        ["net-rate-at-the-time", "derivative-of-the-closed-form-change"],
        agreement_text(gap),
        active=True,
    )

    # (c) the greatest amount: the zero of the net rate, its sign change, and the amount there.
    part_c = part_of(item, "c")
    need(len(part_c["calculator_path"]) == 2, "two calculator steps")
    root_step, integral_step = part_c["calculator_path"]
    need(root_step["op"] == "root" and integral_step["op"] == "integral", "root then integral")
    for one in (root_step, integral_step):
        need(one["expr"] == filled(NET, v), f"c: the path types {one['expr']}")
    need(root_step["interval"] == [num(v["t_lo"]), num(v["t_hi"])], "the root interval")
    need(integral_step["from"] == num(v["t_lo"]), "the integral starts at t = 0")
    root = bisect(net, lo, hi)
    # The second route finds the root on its own: the secant rule on the typed expression.
    older, newer = lo, hi
    for _ in range(100):
        if typed_net(newer) == typed_net(older):
            break
        older, newer = (
            newer,
            newer - typed_net(newer) * (newer - older) / (typed_net(newer) - typed_net(older)),
        )
    root2 = newer
    need(abs(root - root2) < 1e-9, f"the two roots differ: {root} and {root2}")
    need(abs(root - float(integral_step["to"])) < 1e-7, "the typed upper limit is the root")
    need(rounded_text(root) == "7.785", "the root named in the rubric")
    samples = [lo + (hi - lo) * i / 2000 for i in range(2001)]
    need(
        all(net(t) > 0 for t in samples if t < root - 1e-6)
        and all(net(t) < 0 for t in samples if t > root + 1e-6),
        "the net rate is positive before the root and negative after it",
    )
    best = start + change(root)
    best2 = start + gauss_kronrod(typed_net, float(integral_step["from"]), root2)
    end_amount = start + change(hi)
    need(best > start and best > end_amount, "the candidates test: the root is the greatest")
    need(rounded_text(end_amount) == "247.010", "the amount at the end named in the solution")
    need(rounded_text(best - start) == "118.213", "the net change to the root named in the rubric")
    need(
        part_c["answer"]["text"] == f"{rounded_text(best)} tons, at time t = {rounded_text(root)}",
        f"the answer text of part c: {part_c['answer']['text']!r}",
    )
    c_record = decimal_part(
        part_c,
        best,
        best2,
        ["root-and-closed-form-antiderivative", "secant-root-and-quadrature"],
        None,
    )
    need(
        rounded_text(start + change(round_half(root))) == rounded_text(best),
        "rounding the root first does not change the amount",
    )
    need(
        rounded_text(typed_net(lo)) == "14.000" and rounded_text(net(hi)) == "-19.430",
        "the values named in the worked solution",
    )

    # (d) the average rate of change of L over [0, 6]: the quotient, and the mean of L'.
    part_d = part_of(item, "d")
    step = follow(part_d, "evaluate", filled(QUOTIENT, v))
    td = float(v["d_hi"])
    need(step["at"] == num(v["d_hi"]), "the path evaluates at the upper time")
    quotient = (loading(td) - loading(lo)) / (td - lo)

    def loading_slope(t: float) -> float:
        return lb / lc * math.cos(t / lc)

    mean = gauss_kronrod(loading_slope, lo, td) / (td - lo)
    need(abs(bc_calc_expr.compile_expr(step["expr"])(td) - quotient) < 1e-12, "the path's value")
    d_record = decimal_part(
        part_d, quotient, mean, ["difference-quotient", "mean-of-the-slope"], None
    )
    need(rounded_text(loading(td) - loading(lo)) == "16.367", "the difference named in the rubric")
    need(rounded_text(loading(td)) == "40.367", "L(6) named in the worked solution")
    need(
        part_d["answer"]["text"] == f"{rounded_text(quotient)} tons per hour per hour"
        and next(c for c in part_d["rubric"] if c["id"] == "d2")["units"]
        == "tons per hour per hour",
        f"the answer text and the unit of part d: {part_d['answer']['text']!r}",
    )
    return {"a": a_record, "b": b_record, "c": c_record, "d": d_record}


# -- bc-1-frq-b-q02: the curve x^2 - 2xy + 3y^2 = 72 ---------------------------------------------

B02_SHARED = [
    bound("stem", r"\(x^2 - <<c_xy>>xy + <<c_yy>>y^2 = <<k_curve>>\)"),
    bound("stem", r"The point \((<<px>>, <<py>>)\) lies on the curve"),
]
B02_PARTS: PartConstants = {
    "a": (r"Find \(\frac{dy}{dx}\)", []),
    "b": (
        r"Use the tangent line to approximate the \(y\)-coordinate of the point on the curve near "
        r"\((10, 2)\) with \(x\)-coordinate \(9.9\)",
        [
            bound(
                "stem",
                r"Write an equation for the line tangent to the curve at the point "
                r"\((<<px>>, <<py>>)\)",
            ),
            bound(
                "stem",
                r"point on the curve near \((<<px>>, <<py>>)\) with \(x\)-coordinate \(<<b_x>>\)",
            ),
        ],
    ),
    "c": (
        r"Find the \(x\)-coordinate of the point in the first quadrant at which the line tangent "
        r"to the curve is horizontal",
        [],
    ),
    "d": (
        r"Is the curve concave up or concave down at the point \((10, 2)\)",
        [
            bound(
                "stem", r"Is the curve concave up or concave down at the point \((<<px>>, <<py>>)\)"
            )
        ],
    ),
}


def answer_sides(part: dict[str, Any]) -> list[str]:
    """The sides of the equation(s) in the part's answer text, between the formula marks; an
    equals sign is a relation only with a space on each side (the `n=0` of a sum is not)."""
    return [side.strip() for side in re.split(r"\s=\s", lib.tex_inner(part["answer"]["text"]))]


def check_b_q02() -> dict[str, dict[str, Any]]:
    item = load("bc-1-frq-b-q02")
    v = values_of(item, B02_SHARED, B02_PARTS)
    # The curve A x^2 + B x y + C y^2 = K; the stem writes the middle term with a minus sign.
    ca, cb, cc = Fraction(1), -v["c_xy"], v["c_yy"]
    k = v["k_curve"]
    px, py = v["px"], v["py"]
    need(ca * px**2 + cb * px * py + cc * py**2 == k, "the point is on the curve")

    def f_x(x: Fraction, y: Fraction) -> Fraction:
        return 2 * ca * x + cb * y

    def f_y(x: Fraction, y: Fraction) -> Fraction:
        return cb * x + 2 * cc * y

    def branch(x: float, sign: int) -> float:
        """y(x) on one branch of the curve, from the quadratic formula (method 2's curve)."""
        disc = (float(cb) * x) ** 2 - 4 * float(cc) * (float(ca) * x * x - float(k))
        return (-float(cb) * x + sign * math.sqrt(disc)) / (2 * float(cc))

    sign = (
        1
        if branch(float(px), 1) == float(py) or abs(branch(float(px), 1) - float(py)) < 1e-9
        else -1
    )
    need(abs(branch(float(px), sign) - float(py)) < 1e-9, "the branch through the point")

    # (a) dy/dx, an expression in x and y: the student's own text as a function, compared on the
    # curve with -F_x/F_y and with the difference quotient of the explicit branch.
    part_a = part_of(item, "a")
    left, right = lib.tex_equation(part_a["answer"]["text"])
    need(left == r"\frac{dy}{dx}", f"the answer starts with dy/dx, not {left!r}")
    try:
        answer = lib.tex_function(right, ("x", "y"))
    except lib.TexError as error:
        raise CheckFailure(f"the answer of part a: {error}") from error
    xs = lib.sample_points(-9.0, 9.0, 21, avoid=(0.0,))
    pairs = [(x, branch(x, s)) for x in xs for s in (1, -1)]
    need(all(abs(float(f_y(Fraction(x), Fraction(y)))) > 0.05 for x, y in pairs), "F_y is not 0")

    def implicit(x: float, y: float) -> float:
        return -(2 * float(ca) * x + float(cb) * y) / (float(cb) * x + 2 * float(cc) * y)

    first = all(lib.close(answer(x, y), implicit(x, y), 1e-9) for x, y in pairs)
    second = all(
        lib.close(answer(x, branch(x, s)), derivative(lambda t, s=s: branch(t, s), x, 1e-2), 1e-6)
        for x in xs
        for s in (1, -1)
    )
    need(first and second, f"the answer is not dy/dx on the curve: {first}, {second}")
    # The other forms the rubric accepts, and the inverted quotient it names.
    equal_form = lib.tex_function(r"\frac{2y - 2x}{6y - 2x}", ("x", "y"))
    need(all(lib.close(equal_form(x, y), answer(x, y), 1e-9) for x, y in pairs), "equal form")
    inverted = lib.tex_function(r"\frac{3y - x}{y - x}", ("x", "y"))
    need(not all(lib.close(inverted(x, y), answer(x, y), 1e-6) for x, y in pairs), "inverted")
    a_record = record(
        "structural",
        part_a["answer"]["text"],
        ["substitution-against-the-implicit-quotient", "substitution-against-the-explicit-branch"],
        "0",
    )

    # (b) the tangent line at the point and its value at x = 9.9, exact; then from the branch.
    part_b = part_of(item, "b")
    slope = -f_x(px, py) / f_y(px, py)
    need(slope == 2, "the slope named in the rubric")
    target = py + slope * (v["b_x"] - px)
    slope2 = derivative(lambda t: branch(t, sign), float(px), 1e-2)
    need(abs(slope2 - float(slope)) < 1e-9, "the slope of the branch")
    target2 = float(py) + slope2 * (float(v["b_x"]) - float(px))
    need(abs(target2 - float(target)) < 1e-8, "the tangent line's value from the branch")
    need(
        part_b["answer"]["value"] == fraction_text(target) and target == Fraction(9, 5),
        f"the answer value is not {target}",
    )
    need(
        part_b["answer"]["text"]
        == rf"\(y - {py} = {slope}(x - {px})\), so \(y \approx \frac{{{target.numerator}}}"
        rf"{{{target.denominator}}}\) at \(x = {num(v['b_x'])}\)",
        f"the answer text of part b: {part_b['answer']['text']!r}",
    )
    actual = branch(float(v["b_x"]), sign)
    need(
        f"{actual:.2f}" == "1.81" and actual > float(target),
        "the curve at 9.9, named in the rubric",
    )
    need(py + (1 / slope) * (v["b_x"] - px) == Fraction(39, 20), "the reciprocal slope's value")
    need(
        py + slope * (px - v["b_x"]) == Fraction(11, 5), "the value with the increment's sign wrong"
    )
    b_record = exact_part(
        fraction_text(target), ["tangent-line-exact", "tangent-line-of-the-branch"]
    )

    # (c) the horizontal tangent in the first quadrant: the numerator of dy/dx is 0.
    part_c = part_of(item, "c")
    # Method 1: F_x = 0 gives y = -2A x / B; substitute into the curve: (A + B m + C m^2) x^2 = K.
    ratio = -2 * ca / cb
    quad = ca + cb * ratio + cc * ratio * ratio
    x_square = k / quad
    root_x = Fraction(math.isqrt(x_square.numerator), math.isqrt(x_square.denominator))
    need(
        root_x * root_x == x_square and root_x > 0,
        "the first quadrant value is a whole square root",
    )
    y_at = ratio * root_x
    need(
        y_at > 0 and ca * root_x**2 + cb * root_x * y_at + cc * y_at**2 == k,
        "a first quadrant point",
    )
    need(f_y(root_x, y_at) == 24 and 3 * y_at - root_x == 12, "the denominator named in the rubric")
    need(ratio == 1, "the numerator condition is y = x")
    # Method 2: the horizontal tangent is where y is greatest on the upper branch; golden-section
    # search over x in the first quadrant.
    low, high = 0.0, math.sqrt(float(k) * 4 * float(cc) / (4 * float(ca * cc) - float(cb) ** 2))
    gold = (math.sqrt(5) - 1) / 2
    for _ in range(200):
        a_, b_ = high - gold * (high - low), low + gold * (high - low)
        if branch(a_, 1) < branch(b_, 1):
            low = a_
        else:
            high = b_
    best = (low + high) / 2
    need(abs(best - float(root_x)) < 1e-5, f"the greatest height is at x = {best}")
    need(abs(answer(best, branch(best, 1))) < 1e-4, "the answer's dy/dx is 0 there")
    other = answer(float(root_x), branch(float(root_x), -1))
    need(
        abs(other) > 0.1 and lib.close(other, 2 / 3, 1e-9), "the other point with x = 6 is not flat"
    )
    need(part_c["answer"]["value"] == fraction_text(root_x), f"the answer value is not {root_x}")
    need(
        part_c["answer"]["text"]
        == f"x = {fraction_text(root_x)}, at the point ({root_x}, {y_at}), where dy/dx = 0",
        f"the answer text of part c: {part_c['answer']['text']!r}",
    )
    c_record = exact_part(
        fraction_text(root_x), ["numerator-zero-exact", "greatest-height-of-the-branch"]
    )

    # (d) concavity at the point (editorial): d2y/dx2 by the quotient rule, and from the second
    # implicit equation; the sign is positive.
    part_d = part_of(item, "d")
    m = slope
    num_q = (m - 1) * (3 * py - px) - (py - px) * (3 * m - 1)
    second_exact = num_q / (3 * py - px) ** 2
    # Differentiating (6y - 2x) y' = 2y - 2x again: (6y' - 2) y' + (6y - 2x) y'' = 2y' - 2.
    second_other = (2 * m - 2 - (6 * m - 2) * m) / (6 * py - 2 * px)
    need(second_exact == second_other == Fraction(9, 4), f"second derivative {second_exact}")
    second_branch = derivative(
        lambda t: derivative(lambda u: branch(u, sign), t, 1e-2), float(px), 5e-2
    )
    need(abs(second_branch - 9 / 4) < 1e-3, f"the branch's second derivative is {second_branch}")
    need(
        part_d["answer"]["text"]
        == f"Concave up: d²y/dx² = {fraction_text(second_exact)} at ({px}, {py}), "
        "which is positive",
        f"the answer text of part d: {part_d['answer']['text']!r}",
    )
    need(num_q == 36 and (3 * py - px) ** 2 == 16, "the numbers of the worked solution")
    return {"a": a_record, "b": b_record, "c": c_record, "d": record("none")}


# -- bc-1-frq-b-q03: dy/dx = y (4 - y) / 2 with f(0) = 3 ------------------------------------------

B03_SHARED = [
    bound(
        "stem",
        r"Let \(y = f(x)\) be the particular solution to the differential equation "
        r"\(\frac{dy}{dx} = \frac{y(<<cap>> - y)}{<<de_den>>}\) with initial condition "
        r"\(f(<<x_init>>) = <<y_init>>\)",
    ),
]
B03_PARTS: PartConstants = {
    "a": (
        r"Use Euler's method, starting at \(x = 0\) with two steps of equal size, to approximate "
        r"\(f(1)\)",
        [bound("stem", r"\(x = <<x_init>>\)"), bound("stem", r"\(f(<<a_end>>)\)")],
    ),
    "b": (
        r"Is the approximation less than \(f(1)\) or greater than \(f(1)\)",
        [
            bound(
                "stem",
                r"Euler's method, starting at \(x = <<x_init>>\) with two steps of equal size, is "
                r"used to approximate \(f(<<b_end>>)\)",
            ),
            bound(
                "stem",
                r"Is the approximation less than \(f(<<b_end>>)\) or greater than \(f(<<b_end>>)\)",
            ),
        ],
    ),
    "c": (r"Find \(y = f(x)\), the particular solution to the differential equation", []),
    "d": (r"Find \(\lim_{x \to \infty} f(x)\)", []),
}


def rk4(slope: Callable[[float, float], float], x0: float, y0: float, x1: float, n: int) -> float:
    """y(x1) for y' = slope(x, y), y(x0) = y0, by the classical Runge-Kutta rule with n steps."""
    h = (x1 - x0) / n
    x, y = x0, y0
    for _ in range(n):
        k1 = slope(x, y)
        k2 = slope(x + h / 2, y + h * k1 / 2)
        k3 = slope(x + h / 2, y + h * k2 / 2)
        k4 = slope(x + h, y + h * k3)
        y += h * (k1 + 2 * k2 + 2 * k3 + k4) / 6
        x += h
    return y


def check_b_q03() -> dict[str, dict[str, Any]]:
    item = load("bc-1-frq-b-q03")
    v = values_of(item, B03_SHARED, B03_PARTS)
    cap, den = v["cap"], v["de_den"]
    x0, y0 = v["x_init"], v["y_init"]
    need(0 < y0 < cap and cap / 2 < y0, "the solution starts between the middle value and the cap")

    def slope(x: float, y: float) -> float:
        return float(y) * (float(cap) - y) / float(den)

    # (a) Euler with two steps of size 1/2: a step table (method 1, exact), and the one-step map
    # as a quadratic polynomial composed with itself (method 2, exact).
    part_a = part_of(item, "a")
    end = v["a_end"]
    h = (end - x0) / 2
    rows = [(x0, y0)]
    for _ in range(2):
        x, y = rows[-1]
        rows.append((x + h, y + h * y * (cap - y) / den))
    first = rows[-1][1]
    # Method 2 follows the gap to the cap instead of the value: one step turns the gap g = cap - y
    # into g (1 - h y / den) (algebra on y + h y (cap - y) / den), so two steps need no table.
    half = Fraction(1, 2) * (end - x0)
    gap_to_cap = cap - y0
    for _ in range(2):
        gap_to_cap *= 1 - half * (cap - gap_to_cap) / den
    second = cap - gap_to_cap
    need(first == second == Fraction(255, 64), f"Euler gives {first} and {second}")
    need(rows[1][1] == Fraction(15, 4), "the first step named in the rubric")
    need(
        rows[1][1] * (cap - rows[1][1]) / den == Fraction(15, 32),
        "the slope at the second point",
    )
    need(y0 * (cap - y0) / den == Fraction(3, 2), "the slope at the starting point")
    need(
        rows[1][0] == Fraction(1, 2) and y0 + y0 * (cap - y0) / den == Fraction(9, 2),
        "the first step without the step size gives 9/2",
    )
    need(part_a["answer"]["value"] == fraction_text(first), f"the answer value is not {first}")
    need(
        part_a["answer"]["text"]
        == rf"\(f({end}) \approx \frac{{{first.numerator}}}{{{first.denominator}}}\) "
        f"({float(first)})",
        f"the answer text of part a: {part_a['answer']['text']!r}",
    )
    a_record = exact_part(fraction_text(first), ["euler-step-table", "euler-gap-recurrence"])

    # The solution f, rebuilt from its differential equation and the condition.
    exact = rk4(slope, 0.0, float(y0), 1.0, 2000)
    closed = 12 / (3 + math.exp(-2.0))
    need(abs(exact - closed) < 1e-9, "the solution at x = 1")
    need(float(first) > closed and rounded_text(closed) == "3.827", "Euler overestimates f(1)")

    # (b) editorial: the second derivative from the differential equation is (2 - y) y'.
    part_b = part_of(item, "b")
    for x in (0.0, 0.3, 0.6, 1.0):
        y = rk4(slope, 0.0, float(y0), x, 400) if x else float(y0)
        d2 = derivative(
            lambda t: slope(t, rk4(slope, 0.0, float(y0), t, 400) if t else 3.0), x, 1e-2
        )
        formula = (float(cap) / 2 - y) * slope(x, y)
        need(abs(d2 - formula) < 1e-6 and d2 < 0 and y > 2, f"d2y/dx2 at x = {x}: {d2}, {formula}")

    # The two-step argument: the first Euler value is above f(1/2), the step map T is increasing on
    # [3, 4], and the tangent line at the graph point at 1/2 is above the graph, so
    # f(1) < T(f(1/2)) < T(15/4) = 255/64.
    def step_value(y: float) -> float:
        return y + float(h) * slope(0.0, y)

    f_half = rk4(slope, 0.0, float(y0), float(h), 400)
    need(float(y0) <= f_half < float(rows[1][1]), "f(1/2) lies between 3 and the first Euler value")
    need(
        all(step_value(y + 1e-3) > step_value(y) for y in (3.0, 3.3, 3.6, 3.9)),
        "the step map increases on [3, 4]",
    )
    f_one = rk4(slope, 0.0, float(y0), float(end), 800)
    need(
        f_one < step_value(f_half) < step_value(float(rows[1][1])) == float(first),
        "f(1) < T(f(1/2)) < T(15/4) = Euler's value",
    )
    need(math.exp(2) < 85 and float(first) > 12 * math.exp(2) / (1 + 3 * math.exp(2)), "e^2 < 85")
    need(
        part_b["answer"]["text"].startswith("Greater than f(1): f is concave down (")
        and "strictly increasing on [3, 4]" in part_b["answer"]["text"],
        f"the statement of part b: {part_b['answer']['text']!r}",
    )

    # (c) structural: the answer's own text is the solution by two routes that share no function:
    # method 1 substitutes it into the differential equation as written (derivative against the
    # right side) and the condition; method 2 puts it into the separated integral, which must equal
    # x. A Runge-Kutta run from the condition is a third check.
    part_c = part_of(item, "c")
    left, right = lib.tex_equation(part_c["answer"]["text"])
    need(left == "y", f"the answer is not y = ..., it starts {left!r}")
    try:
        answer = lib.tex_function(right, ("x",))
    except lib.TexError as error:
        raise CheckFailure(f"the answer of part c: {error}") from error
    xs = [-1.0, -0.4, 0.0, 0.25, 0.7, 1.3, 2.0]
    need(abs(answer(0.0) - float(y0)) < 1e-12, "the answer meets the initial condition")
    by_equation = all(
        lib.close(
            derivative(answer, x, 1e-2),
            answer(x) * (float(cap) - answer(x)) / float(den),
            1e-8,
        )
        for x in xs
    )
    by_separation = all(
        abs(
            float(den) * gauss_kronrod(lambda y: 1 / (y * (float(cap) - y)), float(y0), answer(x))
            - x
        )
        < 1e-9
        for x in xs
    )
    need(
        by_equation and by_separation,
        f"the answer is not the solution: {by_equation}, {by_separation}",
    )
    need(
        all(
            lib.close(answer(x), rk4(slope, 0.0, float(y0), x, 4000), 1e-8) for x in xs if x != 0.0
        ),
        "the answer against a Runge-Kutta run from the condition",
    )
    other_form = lib.tex_function(r"\frac{12}{3 + e^{-2x}}", ("x",))
    need(
        all(lib.close(other_form(x), answer(x), 1e-9) for x in xs),
        "the equal form the rubric names",
    )
    logistic = lib.tex_function(r"\frac{4}{1 + \frac{1}{3}e^{-2x}}", ("x",))
    need(all(lib.close(logistic(x), answer(x), 1e-9) for x in xs), "the logistic form")
    # The decomposition the rubric names.
    for y in (0.7, 1.9, 3.3):
        need(
            lib.close(
                1 / (y * (float(cap) - y)), (1 / float(cap)) * (1 / y + 1 / (float(cap) - y)), 1e-12
            ),
            "partial fractions",
        )
    c_record = record(
        "structural",
        part_c["answer"]["text"],
        ["substitution-into-the-differential-equation", "separated-integral-from-the-condition"],
        "0",
    )

    # (d) editorial: f increases toward the cap; the answer text says the limit is the cap.
    part_d = part_of(item, "d")
    late = rk4(slope, 0.0, float(y0), 8.0, 4000)
    need(abs(late - float(cap)) < 1e-4 and abs(answer(8.0) - float(cap)) < 1e-4, "the limit is 4")
    need(
        part_d["answer"]["text"].startswith(f"The limit is {int(cap)}: f increases from {int(y0)}"),
        f"the statement of part d: {part_d['answer']['text']!r}",
    )
    return {"a": a_record, "b": record("none"), "c": c_record, "d": record("none")}


# -- bc-1-frq-b-q04: the series of f with f'(x) = 1 / (1 + 9x^2) -----------------------------------

B04_SHARED = [
    bound(
        "stem",
        r"Let \(f\) be the function with \(f(<<f_init>>) = <<f_init>>\) and "
        r"\(f'(x) = \frac{<<one>>}{<<one>> + <<q_coef>>x^<<q_pow>>}\) for all real numbers \(x\)",
    ),
]
B04_PARTS: PartConstants = {
    "a": (
        r"Find the first four nonzero terms and the general term of the Maclaurin series for \(f\)",
        [],
    ),
    "b": (r"Find the interval of convergence of the Maclaurin series for \(f\)", []),
    "c": (
        r"Find the alternating series error bound for this approximation",
        [
            bound(
                "stem",
                r"The Maclaurin series for \(f\) evaluated at "
                r"\(x = \frac{<<one>>}{<<c_den>>}\) is an alternating series",
            ),
            bound(
                "stem",
                r"The sum of the first <<c_terms>> nonzero terms of this series is used to "
                r"approximate \(f\left(\frac{<<one>>}{<<c_den>>}\right)\)",
            ),
        ],
    ),
}


def check_b_q04() -> dict[str, dict[str, Any]]:
    item = load("bc-1-frq-b-q04")
    v = values_of(item, B04_SHARED, B04_PARTS)
    q = v["q_coef"]
    need(v["f_init"] == 0 and v["one"] == 1 and v["q_pow"] == 2, "f' = 1 / (1 + q x^2), f(0) = 0")

    def coefficient(n: int) -> Fraction:
        """The coefficient of x^(2n+1): the integral of the geometric series (-q x^2)^n."""
        return (-q) ** n / (2 * n + 1)

    def f_value(x: float) -> float:
        """f(x), the integral of f' from 0 (quadrature; no series)."""
        return gauss_kronrod(lambda t: 1 / (1 + float(q) * t * t), 0.0, x)

    # (a) structural: the four terms and the general term of the answer text.
    part_a = part_of(item, "a")
    sides = answer_sides(part_a)
    need(
        len(sides) == 3 and sides[0] == "f(x)",
        f"the answer has the form f(x) = terms = sum: {sides}",
    )
    need(sides[1].endswith(r"+ \cdots"), f"the four terms end with an ellipsis: {sides[1]!r}")
    terms_text = sides[1].removesuffix(r"+ \cdots").strip()
    need(r"\cdots" not in terms_text, "one ellipsis")
    try:
        four_terms = lib.tex_function(terms_text, ("x",))
        start, general = lib.tex_series(sides[2])
    except lib.TexError as error:
        raise CheckFailure(f"the answer of part a: {error}") from error
    need(start == 0, "the sum starts at n = 0")
    xs = lib.sample_points(-0.3, 0.3, 9)
    by_coefficients = all(
        lib.close(general(float(n), x), float(coefficient(n)) * x ** (2 * n + 1), 1e-9)
        for n in range(0, 9)
        for x in xs
    ) and all(
        lib.close(
            four_terms(x), sum(float(coefficient(n)) * x ** (2 * n + 1) for n in range(4)), 1e-9
        )
        for x in xs
    )
    by_sums = all(
        lib.close(lib.series_sum(lambda n, x: general(float(n), x), x, 0, 90), f_value(x), 1e-9)
        for x in xs
    ) and all(abs(four_terms(x) - sum(general(float(n), x) for n in range(4))) < 1e-12 for x in xs)
    need(by_coefficients and by_sums, f"the series is not that of f: {by_coefficients}, {by_sums}")
    need(
        [coefficient(n) for n in range(4)]
        == [Fraction(1), Fraction(-3), Fraction(81, 5), Fraction(-729, 7)],
        "the four terms named in the rubric",
    )
    a_record = record(
        "structural",
        "f(x) = x - 3x^3 + (81/5)x^5 - (729/7)x^7 + ...; term (-9)^n x^(2n+1) / (2n+1)",
        ["coefficients-from-the-geometric-series", "series-sums-against-the-integral"],
        "0",
    )

    # (b) the interval of convergence. Method 1: the ratio of coefficients (exact) gives the radius,
    # and the end point terms are R / (2n + 1). Method 2 finds the radius on its own, by bisecting
    # on whether the terms of the series grow or shrink, rounds it to a fraction, and sums the
    # series at both end points and just inside and outside.
    part_b = part_of(item, "b")
    ratios = [abs(coefficient(n + 1) / coefficient(n)) for n in range(1, 40)]
    need(
        abs(float(ratios[-1]) - float(q)) < 0.3 and float(ratios[-1]) < float(q), "ratio tends to 9"
    )
    radius = Fraction(math.isqrt(q.numerator), math.isqrt(q.denominator))
    need(radius * radius == q, "the radius squared is 1/q")
    radius = 1 / radius
    # end point terms: b_n = q^n R^(2n+1) / (2n+1) = R / (2n+1), decreasing with limit 0
    ends = [q**n * radius ** (2 * n + 1) / (2 * n + 1) for n in range(60)]
    need(all(a > b > 0 for a, b in zip(ends, ends[1:], strict=False)), "end point terms decrease")
    need(all(e == radius / (2 * n + 1) for n, e in enumerate(ends)), "end point terms are R/(2n+1)")

    def term_of(n: int, x: float) -> float:
        """The nth term (-q x^2)^n x / (2n + 1), built without the huge coefficient."""
        return (-float(q) * x * x) ** n * x / (2 * n + 1)

    def partial(x: float, n_terms: int) -> float:
        return sum(term_of(n, x) for n in range(n_terms))

    # The radius from the terms alone: the nth term is smaller than the (n-1)th when x is inside.
    low, high = 0.05, 0.6
    for _ in range(60):
        middle = (low + high) / 2
        if abs(term_of(401, middle)) < abs(term_of(400, middle)):
            low = middle
        else:
            high = middle
    found_radius = Fraction((low + high) / 2).limit_denominator(40)
    need(
        abs((low + high) / 2 - float(radius)) < 2e-3, f"the numerical radius is {(low + high) / 2}"
    )
    need(found_radius == radius, f"the radius found from the terms is {found_radius}")
    r = float(found_radius)
    target = math.atan(float(q) ** 0.5 * r) / float(q) ** 0.5
    need(
        abs(partial(r, 4000) - target) < 1e-4 and abs(partial(-r, 4000) + target) < 1e-4,
        "end points",
    )
    need(abs(partial(r, 4001) - partial(r, 4000)) < 1e-3, "end point partial sums settle")
    inside, outside = 0.95 * r, 1.05 * r
    need(
        abs(partial(inside, 400) - math.atan(float(q) ** 0.5 * inside) / float(q) ** 0.5) < 1e-9,
        "inside the radius the sums converge",
    )
    need(abs(term_of(150, outside)) > 1e3, "outside the radius the terms grow")
    need(
        [Fraction(e) for e in part_b["answer"]["interval"]] == [-radius, radius],
        "the answer's interval",
    )
    # Both end points are in the interval: the text has square brackets and no parentheses, and
    # the end points are the ones the check found.
    need(
        part_b["answer"]["text"]
        == r"The interval of convergence is \(\left[-\frac{"
        + f"{radius.numerator}}}{{{radius.denominator}}}, \\frac{{{radius.numerator}}}"
        + f"{{{radius.denominator}}}\\right]\\)",
        f"the answer text of part b: {part_b['answer']['text']!r}",
    )
    b_record = exact_part(
        f"[{fraction_text(-radius)}, {fraction_text(radius)}]",
        ["ratio-of-coefficients-and-end-point-terms", "radius-from-the-terms-and-end-point-sums"],
    )

    # (c) the error bound at x = 1/6 with three terms: the first omitted term.
    part_c = part_of(item, "c")
    x = Fraction(v["one"], v["c_den"])
    terms = int(v["c_terms"])
    magnitudes = [abs(coefficient(n)) * x ** (2 * n + 1) for n in range(12)]
    need(
        all(a > b > 0 for a, b in zip(magnitudes, magnitudes[1:], strict=False)),
        "magnitudes decrease",
    )
    need(
        all(
            magnitudes[n + 1] / magnitudes[n] == Fraction(2 * n + 1, 4 * (2 * n + 3))
            for n in range(11)
        ),
        "the ratio named in the worked solution",
    )
    bound_exact = magnitudes[terms]
    need(Fraction(729, 7) * Fraction(1, 6) ** 7 == bound_exact == Fraction(1, 2688), "the bound")
    need([magnitudes[1], magnitudes[2]] == [Fraction(1, 72), Fraction(1, 480)], "the wrong terms")
    actual = abs(
        f_value(float(x))
        - sum(float(coefficient(n)) * float(x) ** (2 * n + 1) for n in range(terms))
    )
    need(
        0 < actual < float(bound_exact) and actual > float(magnitudes[terms + 1]), "error in range"
    )
    need(abs(math.atan(3 * float(x)) / 3 - f_value(float(x))) < 1e-12, "f(1/6)")
    need(
        part_c["answer"]["value"] == fraction_text(bound_exact),
        f"the answer value is not {bound_exact}",
    )
    # Method 2 never forms a coefficient of f: f(x) = arctan(3x)/3 and the arctangent series has
    # the term u^(2n+1) / (2n + 1) at u = 3x, so the term of f is u^(2n+1) / (3 (2n + 1)).
    sqrt_q = Fraction(math.isqrt(q.numerator))
    need(sqrt_q * sqrt_q == q, "q is a square")
    u = sqrt_q * x
    bound_arctan = u ** (2 * terms + 1) / (sqrt_q * (2 * terms + 1))
    need(bound_arctan == bound_exact, f"the arctangent series gives {bound_arctan}")
    need(
        part_c["answer"]["text"]
        == r"The error is at most \(\frac{"
        + f"{bound_exact.numerator}}}{{{bound_exact.denominator}}}"
        + r"\), the magnitude of the first omitted term",
        f"the answer text of part c: {part_c['answer']['text']!r}",
    )
    c_record = exact_part(
        fraction_text(bound_exact), ["first-omitted-term-exact", "arctangent-series-term"]
    )
    return {"a": a_record, "b": b_record, "c": c_record}


CHECKS = {
    "bc-1-frq-a-q01": check_a_q01,
    "bc-1-frq-a-q02": check_q02,
    "bc-1-frq-b-q01": check_q01,
    "bc-1-frq-b-q02": check_b_q02,
    "bc-1-frq-b-q03": check_b_q03,
    "bc-1-frq-b-q04": check_b_q04,
}


def records() -> dict[str, dict[str, dict[str, Any]]]:
    """Run every check; the result is the `machine` record of each part of each question."""
    return {question: check() for question, check in CHECKS.items()}


def main() -> int:
    try:
        found = records()
    except CheckFailure as error:
        print(f"machine check failed: {error}", file=sys.stderr)
        return 1
    print(yaml.safe_dump(found, sort_keys=False, width=100), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
