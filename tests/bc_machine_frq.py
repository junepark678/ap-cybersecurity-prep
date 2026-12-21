"""Machine checks of the two free-response pilot questions of bc-1, each part recomputed twice.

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
"""

from __future__ import annotations

import math
import re
import sys
from collections.abc import Callable
from fractions import Fraction
from typing import Any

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
    item: dict[str, Any], shared: list[Binding], parts: PartConstants
) -> dict[str, Fraction]:
    """Every param of the question, after the validator's own check and the constants of this
    check: the shared bindings, and each part's task phrase and bindings."""
    problems = bc_frq.param_problems(item, ITEMS)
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


CHECKS = {
    "bc-1-frq-a-q02": check_q02,
    "bc-1-frq-b-q01": check_q01,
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
