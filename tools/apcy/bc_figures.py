"""Original figures of Calculus BC items: generate an SVG from a figure spec and check it.

A figure is never drawn by hand and never traced. It is written by `render` from a figure spec (the
function or data, the domain, the window, the grid step and the marked points; schema `bc-figure`),
offline and byte for byte reproducibly, using only the standard library. `check_svg` then reads the
committed SVG back, not the spec, and proves that what is drawn is what the spec says: every marked
point lies within half a minor grid unit of the function value, a slope-field segment has the
field's slope at its lattice point and the same length as every other, a polar point lies on the
curve, and a polyline follows its function. A hand-written or hand-edited SVG goes through the same
check, and `check_files` fails when the committed bytes differ from a fresh render.

The item's `figure` field names the kind its slot asks for. Option graphs share one window and
grid. A diagram draws a network of named vertices and labeled straight segments.

The figure's bytes are part of its item's hash (see `bc_items.item_hash`).
"""

from __future__ import annotations

import math
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from apcy import bc_calc_expr as expr
from apcy.blueprint import schema_violations
from apcy.yamlio import LoadError, load_yaml

KINDS = (
    "function-graph", "derivative-graph", "slope-field", "region", "polar-curve",
    "option-graphs", "diagram", "parametric-path",
)
COMPOSED_KINDS = frozenset({"option-graphs", "diagram"})
CANONICAL_CHECK_KINDS = COMPOSED_KINDS | {"parametric-path"}
GRAPH_LETTERS = "ABCD"
# The inputs each kind takes besides the common ones: an input of another kind is refused (a
# `field` on a graph, a `polar` on a region), so a figure carries only what its kind draws.
COMMON_KEYS = frozenset({"schema_version", "id", "kind", "title", "window", "grid", "label_every"})
COMMON_KEYS |= {"scale", "describe", "x_title"}
KIND_KEYS = {
    "function-graph": frozenset({"curves", "points"}),
    "derivative-graph": frozenset({"curves", "points"}),
    "region": frozenset({"curves", "points", "region", "axis"}),
    "slope-field": frozenset({"field"}),
    "polar-curve": frozenset({"polar", "points"}),
}
SAMPLES = 400
POLAR_SAMPLES = 720
MARGIN = {"left": 46, "right": 20, "top": 30, "bottom": 40}
INK = "#111111"
GRID = "#d0d0d0"
MINUS = "−"
CURVE_TOLERANCE = 0.02  # a drawn polyline vertex differs from the function by less than this
SLOPE_TOLERANCE = 2e-3  # radians between a drawn segment and the field's slope
LENGTH_TOLERANCE = 0.05  # pixels between the lengths of two slope-field segments
SVG_NS = "http://www.w3.org/2000/svg"


class FigureError(ValueError):
    """A spec that cannot be drawn."""


def load_spec(path: Path) -> dict[str, Any]:
    """Read a figure spec and check it; raises `FigureError` listing every defect."""
    try:
        data = load_yaml(path)
    except LoadError as error:
        raise FigureError(str(error)) from error
    found = [str(v) for v in schema_violations(path, "bc-figure", data)]
    if not found:
        try:
            data = normalize(data)
        except OverflowError as error:
            raise FigureError("a numeric field is too large to plot") from error
        found = spec_problems(data)
    if found:
        raise FigureError("\n".join(found))
    return data


def _number(value: Any) -> float:
    """An integer, or a decimal written as a quoted string (the YAML loader has no floats)."""
    return float(value)


def normalize(spec: dict[str, Any]) -> dict[str, Any]:
    """The spec with every numeric field a float. Expressions and names stay text."""
    out = {key: value for key, value in spec.items()}

    def pair(value: Any) -> list[float]:
        return [_number(v) for v in value]

    out["window"] = {axis: pair(spec["window"][axis]) for axis in ("x", "y")}
    if "grid" in spec:
        out["grid"] = {"step": _number(spec["grid"]["step"])}
    if "scale" in spec:
        out["scale"] = _number(spec["scale"])

    def label(value: dict[str, Any]) -> dict[str, Any]:
        return {**value, **{k: _number(value[k]) for k in ("x", "y", "dx", "dy") if k in value}}

    if spec["kind"] == "diagram":
        out["vertices"] = {name: label(vertex) for name, vertex in spec["vertices"].items()}
        out["segments"] = {
            name: {**segment, "label": label(segment["label"])} if "label" in segment else segment
            for name, segment in spec["segments"].items()
        }
        return out

    if "curves" in spec:
        curves = []
        for curve in spec["curves"]:
            item = dict(curve)
            if "domain" in curve:
                item["domain"] = pair(curve["domain"])
            if "data" in curve:
                item["data"] = [pair(p) for p in curve["data"]]
            if "label" in curve:
                item["label"] = label(curve["label"])
            curves.append(item)
        out["curves"] = curves
    if "points" in spec:
        points = []
        for point in spec["points"]:
            item = dict(point)
            for key in ("x", "y", "r"):
                if key in point:
                    item[key] = _number(point[key])
            if "label" in point:
                item["label"] = label(point["label"])
            points.append(item)
        out["points"] = points
    if "field" in spec:
        field = dict(spec["field"])
        field["lattice"] = {axis: pair(spec["field"]["lattice"][axis]) for axis in ("x", "y")}
        if "segment" in field:
            field["segment"] = _number(field["segment"])
        out["field"] = field
    if "region" in spec:
        region = dict(spec["region"])
        region["from"] = _number(region["from"])
        if region["to"] != "intersection":
            region["to"] = _number(region["to"])
        out["region"] = region
    if "polar" in spec and "label" in spec["polar"]:
        out["polar"] = {**spec["polar"], "label": label(spec["polar"]["label"])}
    if "parametric" in spec:
        out["parametric"] = {
            **spec["parametric"], "domain": pair(spec["parametric"]["domain"])
        }
    if "axis" in spec:
        out["axis"] = {
            **spec["axis"],
            **{k: _number(spec["axis"][k]) for k in ("x", "y") if k in spec["axis"]},
        }
    return out


def _text(value: float) -> str:
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def _label(value: float) -> str:
    text = f"{value:g}"
    return text.replace("-", MINUS)


def _parameter_label(t: float) -> str:
    return f"t = {str(t + 0.0).removesuffix('.0').replace('-', MINUS)}"


def _fn(text: str, variables: tuple[str, ...] = ("x",)):
    return expr.compile_expr(text, variables)


def _const(text: str) -> float:
    """A constant such as `2*pi`, evaluated with the calculator syntax (no variable)."""
    return float(expr.evaluate(expr.parse(text), 0.0))


def spec_problems(spec: dict[str, Any]) -> list[str]:
    """Semantic defects of a spec that passed the schema (empty when it can be drawn)."""
    found: list[str] = []
    kind = spec["kind"]
    if kind in COMPOSED_KINDS:
        return _composed_problems(spec)
    if kind == "parametric-path":
        return _parametric_problems(spec)
    window = spec["window"]
    for axis in ("x", "y"):
        low, high = window[axis]
        if not low < high:
            found.append(f"window.{axis}: {low} is not below {high}")
    curves = {c["id"]: c for c in spec.get("curves", [])}
    if len(curves) != len(spec.get("curves", [])):
        found.append("curves: ids must be unique")
    need = {
        "function-graph": "curves",
        "derivative-graph": "curves",
        "region": "curves",
        "slope-field": "field",
        "polar-curve": "polar",
    }[kind]
    if need not in spec:
        found.append(f"a {kind} needs `{need}`")
        return found
    for name, curve in curves.items():
        for problem in expr.problems(curve["expr"]) if "expr" in curve else []:
            found.append(f"curves.{name}.expr: {problem}")
        if ("expr" in curve) == ("data" in curve):
            found.append(f"curves.{name}: give exactly one of `expr` and `data`")
        if "data" in curve and sorted(p[0] for p in curve["data"]) != [p[0] for p in curve["data"]]:
            found.append(f"curves.{name}.data: x values must increase")
    if spec.get("describe") == "vertices" and not (
        kind in ("function-graph", "derivative-graph")
        and all("data" in curve for curve in curves.values())
    ):
        found.append(
            "describe: vertices is for a graph whose curves are all `data` (drawn through points)"
        )
    if spec.get("describe") == "shape" and not (
        kind in ("function-graph", "derivative-graph", "region")
        and all("expr" in curve for curve in curves.values())
    ):
        found.append("describe: shape is for a graph whose curves are all `expr`")
    extra = sorted(set(spec) - COMMON_KEYS - KIND_KEYS[kind])
    if extra:
        found.append(f"a {kind} has no `{'`, `'.join(extra)}`")
    if kind == "slope-field":
        for problem in expr.problems(spec["field"]["expr"], ("x", "y")):
            found.append(f"field.expr: {problem}")
    if kind == "polar-curve":
        for problem in expr.problems(spec["polar"]["expr"]):
            found.append(f"polar.expr: {problem}")
        for end in spec["polar"]["theta"]:
            for problem in expr.problems(end):
                found.append(f"polar.theta: {problem}")
    if kind == "region":
        region = spec.get("region")
        if region is None:
            found.append("a region figure needs `region`")
        else:
            for side in ("upper", "lower"):
                if region[side] not in curves:
                    found.append(f"region.{side}: no curve {region[side]!r}")
    for index, point in enumerate(spec.get("points", [])):
        if kind == "polar-curve":
            if "r" not in point or "theta" not in point:
                found.append(f"points[{index}]: a polar point has `theta` and `r`")
                continue
        elif point.get("curve") not in curves:
            found.append(f"points[{index}]: no curve {point.get('curve')!r}")
            continue
        # A point label is the point's own coordinates, generated and not typed, so it cannot
        # disagree with the geometry (P10 of the third review of #355).
        if "label" in point and point["label"]["text"] != point_label(point):
            found.append(
                f"points[{index}].label.text: {point['label']['text']!r} is not the point's own "
                f"coordinates {point_label(point)!r}"
            )
    if found:
        return found
    found += _range_problems(spec, curves)
    return found


def _option_curve(spec: dict[str, Any], letter: str) -> dict[str, Any]:
    return {"id": letter.lower(), "expr": spec["graphs"][letter], "domain": spec["window"]["x"]}


def _composed_problems(spec: dict[str, Any]) -> list[str]:
    common = {"schema_version", "id", "kind", "title", "window", "scale"}
    expected = common | (
        {"vertices", "segments"} if spec["kind"] == "diagram" else {"grid", "graphs", "label_every"}
    )
    if extra := sorted(set(spec) - expected):
        return [f"a {spec['kind']} has no `{'`, `'.join(extra)}`"]
    window = spec["window"]
    for axis, (low, high) in window.items():
        if not (math.isfinite(low) and math.isfinite(high) and low < high):
            return [f"window.{axis}: give finite, increasing bounds"]
    scale = spec.get("scale", 40)
    if not math.isfinite(scale) or scale <= 0:
        return ["scale: give a positive, finite number"]
    frame = _Frame(spec)
    multiplier = 2 if spec["kind"] == "option-graphs" else 1
    if multiplier * max(frame.total_width, frame.total_height) > 4096:
        return ["window and scale: the resulting SVG sides must be at most 4096 pixels"]
    if spec["kind"] == "diagram":
        return _diagram_problems(spec)
    step = spec["grid"]["step"]
    spans = [high - low for low, high in window.values()]
    if not math.isfinite(step) or step <= 0 or max(spans) / step > 100:
        return ["grid.step: give a positive, finite step with at most 100 intervals per side"]
    found = []
    for letter in GRAPH_LETTERS:
        curve = _option_curve(spec, letter)
        bad_expr = expr.problems(curve["expr"])
        if bad_expr:
            found.extend(f"graphs.{letter}: {problem}" for problem in bad_expr)
            continue
        try:
            found += [
                problem.replace(f"curves.{curve['id']}", f"graphs.{letter}")
                for problem in _range_problems(spec, {curve["id"]: curve})
            ]
        except (ArithmeticError, ValueError) as error:
            found.append(f"graphs.{letter}: cannot evaluate over the window ({error})")
    return found


def _diagram_problems(spec: dict[str, Any]) -> list[str]:
    vertices = spec["vertices"]
    segments = spec["segments"]
    found = []
    seen = set()
    for name, segment in sorted(segments.items()):
        start, end = segment["from"], segment["to"]
        seen.update((start, end))
        if start not in vertices or end not in vertices:
            found.append(f"segments.{name}: both endpoints must name vertices")
        elif all(vertices[start][axis] == vertices[end][axis] for axis in ("x", "y")):
            found.append(f"segments.{name}: the endpoints coincide")
    if set(vertices) - seen:
        found.append("vertices: each vertex must belong to a segment")
    locations = {f"vertices.{name}": vertex for name, vertex in vertices.items()}
    locations.update({
        f"segments.{name}.label": segment["label"]
        for name, segment in segments.items() if "label" in segment
    })
    for name, position in sorted(locations.items()):
        if not all(low <= position[axis] <= high for axis, (low, high) in spec["window"].items()):
            found.append(f"{name}: the position is outside the window")
    return found


def _range_problems(spec: dict[str, Any], curves: dict[str, Any]) -> list[str]:
    """A curve must stay inside the window: nothing is clipped, so the figure shows it all."""
    found: list[str] = []
    ylow, yhigh = spec["window"]["y"]
    xlow, xhigh = spec["window"]["x"]
    slack = 1e-9
    for name, curve in curves.items():
        for x, y in _curve_points(curve):
            if not (xlow - slack <= x <= xhigh + slack and ylow - slack <= y <= yhigh + slack):
                found.append(f"curves.{name}: ({x:.3g}, {y:.3g}) is outside the window")
                break
    if spec["kind"] == "polar-curve":
        for x, y in _polar_points(spec):
            if not (xlow - slack <= x <= xhigh + slack and ylow - slack <= y <= yhigh + slack):
                found.append(f"polar: ({x:.3g}, {y:.3g}) is outside the window")
                break
    return found


def _parametric_points(path: dict[str, Any]) -> list[tuple[float, float]]:
    x = _fn(path["x"], ("t",))
    y = _fn(path["y"], ("t",))
    low, high = path["domain"]
    times = [low + (high - low) * (i / SAMPLES) for i in range(SAMPLES)] + [high]
    return [(x(t), y(t)) for t in times]


def _parametric_problems(spec: dict[str, Any]) -> list[str]:
    path = spec["parametric"]
    low, high = path["domain"]
    if not low < high or not math.isfinite(high - low):
        return ["parametric.domain: expected a finite increasing interval"]
    scale, step = spec.get("scale", 40), spec["grid"]["step"]
    if not all(math.isfinite(value) and value >= 0.01 for value in (scale, step)):
        return ["parametric-path: scale and grid.step must be finite and at least 0.01"]
    for axis, (lower, upper) in spec["window"].items():
        span = upper - lower
        if not 0 < span * scale <= 4000 or span / step > 200:
            return [f"window.{axis}: expected an increasing range within plot and grid limits"]
    found = [
        f"parametric.{axis}: {problem}"
        for axis in ("x", "y")
        for problem in expr.problems(path[axis], ("t",))
    ]
    if found:
        return found
    try:
        points = _parametric_points(path)
    except (ArithmeticError, ValueError):
        return ["parametric: sampled coordinates must be real and finite"]
    for point in points:
        if any(isinstance(value, complex) or not math.isfinite(value) for value in point):
            return ["parametric: sampled coordinates must be real and finite"]
        if any(
            not spec["window"][axis][0] - 1e-9 <= value <= spec["window"][axis][1] + 1e-9
            for axis, value in zip(("x", "y"), point, strict=True)
        ):
            return ["parametric: the sampled path leaves the window"]
    start, tip = points[SAMPLES // 2 - 1 : SAMPLES // 2 + 1]
    if math.dist(start, tip) * scale < 0.01:
        return ["parametric: the midpoint needs a direction for the arrow"]
    return []


def _curve_points(curve: dict[str, Any]) -> list[tuple[float, float]]:
    if "data" in curve:
        return [(float(x), float(y)) for x, y in curve["data"]]
    low, high = curve["domain"]
    f = _fn(curve["expr"])
    return [
        (low + (high - low) * i / SAMPLES, f(low + (high - low) * i / SAMPLES))
        for i in range(SAMPLES + 1)
    ]


def _polar_points(spec: dict[str, Any]) -> list[tuple[float, float]]:
    low, high = (_const(end) for end in spec["polar"]["theta"])
    r = _fn(spec["polar"]["expr"])
    points = []
    for i in range(POLAR_SAMPLES + 1):
        theta = low + (high - low) * i / POLAR_SAMPLES
        radius = r(theta)
        points.append((radius * math.cos(theta), radius * math.sin(theta)))
    return points


def _intersection(a: dict[str, Any], b: dict[str, Any], low: float, high: float) -> float:
    fa, fb = _fn(a["expr"]), _fn(b["expr"])

    def difference(x: float) -> float:
        return fa(x) - fb(x)

    if difference(low) * difference(high) > 0:
        raise FigureError(f"curves {a['id']} and {b['id']} do not cross between {low} and {high}")
    for _ in range(200):
        mid = (low + high) / 2
        if difference(low) * difference(mid) <= 0:
            high = mid
        else:
            low = mid
    return (low + high) / 2


class _Frame:
    """Pixel geometry of a figure: the plot rectangle and the map from the window to pixels."""

    def __init__(self, spec: dict[str, Any]) -> None:
        self.scale = float(spec.get("scale", 40))
        (self.xmin, self.xmax), (self.ymin, self.ymax) = spec["window"]["x"], spec["window"]["y"]
        self.left, self.top = MARGIN["left"], MARGIN["top"]
        self.width = (self.xmax - self.xmin) * self.scale
        self.height = (self.ymax - self.ymin) * self.scale
        self.total_width = self.left + self.width + MARGIN["right"]
        self.total_height = self.top + self.height + MARGIN["bottom"]

    def px(self, x: float) -> float:
        return self.left + (x - self.xmin) * self.scale

    def py(self, y: float) -> float:
        return self.top + (self.ymax - y) * self.scale

    def x_of(self, px: float) -> float:
        return self.xmin + (px - self.left) / self.scale

    def y_of(self, py: float) -> float:
        return self.ymax - (py - self.top) / self.scale


def _steps(low: float, high: float, step: float) -> list[float]:
    first = math.ceil(low / step - 1e-9)
    last = math.floor(high / step + 1e-9)
    return [round(i * step, 10) for i in range(first, last + 1)]


def render(spec: dict[str, Any]) -> str:
    """The SVG text of a figure spec. Raises `FigureError` when the spec cannot be drawn."""
    problems = spec_problems(spec)
    if problems:
        raise FigureError("\n".join(problems))
    frame = _Frame(spec)
    kind = spec["kind"]
    if kind in COMPOSED_KINDS:
        return _render_composed(spec, frame)
    step = float(spec["grid"]["step"])
    out: list[str] = []
    add = out.append
    add(
        f'<svg xmlns="{SVG_NS}" width="{_text(frame.total_width)}" '
        f'height="{_text(frame.total_height)}" viewBox="0 0 {_text(frame.total_width)} '
        f'{_text(frame.total_height)}" role="img" font-family="sans-serif" font-size="12">'
    )
    add(f"<title>{_escape(spec['title'])}</title>")
    add(
        '<defs><clipPath id="plot"><rect x="{}" y="{}" width="{}" height="{}"/></clipPath>'.format(
            _text(frame.left), _text(frame.top), _text(frame.width), _text(frame.height)
        )
        + '<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" '
        'patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#555555" '
        'stroke-width="1.2"/></pattern></defs>'
    )
    add(
        f'<rect width="{_text(frame.total_width)}" '
        f'height="{_text(frame.total_height)}" fill="#ffffff"/>'
    )
    add(
        f'<g id="frame" data-kind="{kind}" data-xmin="{_text(frame.xmin)}" '
        f'data-xmax="{_text(frame.xmax)}" data-ymin="{_text(frame.ymin)}" '
        f'data-ymax="{_text(frame.ymax)}" data-left="{_text(frame.left)}" '
        f'data-top="{_text(frame.top)}" data-scale="{_text(frame.scale)}" '
        f'data-step="{_text(step)}">'
    )
    _grid(add, frame, step, spec, kind)
    add('<g clip-path="url(#plot)">')
    if kind == "region":
        _region(add, frame, spec)
    if kind == "slope-field":
        _slope_field(add, frame, spec)
    if kind == "polar-curve":
        _polar(add, frame, spec)
    for curve in spec.get("curves", []):
        _curve(add, frame, curve)
    if "axis" in spec:
        _axis_line(add, frame, spec["axis"])
    add("</g>")
    if kind == "parametric-path":
        _draw_parametric(add, frame, spec["parametric"])
    for curve in spec.get("curves", []):
        _curve_label(add, frame, curve)
    for point in spec.get("points", []):
        _point(add, frame, spec, point)
    if "axis" in spec:
        _axis_label(add, frame, spec["axis"])
    if kind == "polar-curve":
        _polar_label(add, frame, spec)
    add("</g>")
    add("</svg>")
    return "\n".join(out) + "\n"


def _render_composed(spec: dict[str, Any], frame: _Frame) -> str:
    options = spec["kind"] == "option-graphs"
    columns = 2 if options else 1
    width = _text(columns * frame.total_width)
    height = _text(columns * frame.total_height)
    out = [
        f'<svg xmlns="{SVG_NS}" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        'role="img" font-family="sans-serif" font-size="12">',
        f"<title>{_escape(spec['title'])}</title>",
        f"<desc>{_escape(describe_long(spec))}</desc>",
        f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
    ]
    if options:
        for index, letter in enumerate(GRAPH_LETTERS):
            x = _text((index % 2) * frame.total_width)
            y = _text((index // 2) * frame.total_height)
            center = _text(frame.left + frame.width / 2)
            out.append(f'<g id="graph-{letter}" transform="translate({x} {y})">')
            out.append(
                f'<text x="{center}" y="19" text-anchor="middle" font-weight="bold">{letter}</text>'
            )
            _grid(out.append, frame, spec["grid"]["step"], spec, spec["kind"])
            _curve(out.append, frame, _option_curve(spec, letter), include_expr=False)
            out.append("</g>")
    else:
        _draw_diagram(out.append, frame, spec)
    return "\n".join([*out, "</svg>"]) + "\n"


def _draw_diagram(add: Any, frame: _Frame, spec: dict[str, Any]) -> None:
    vertices = spec["vertices"]
    for name, segment in sorted(spec["segments"].items()):
        start, end = (vertices[segment[key]] for key in ("from", "to"))
        dashed = segment.get("style") == "dashed"
        stroke = 'stroke-width="1.4" stroke-dasharray="5 4"' if dashed else 'stroke-width="2.2"'
        add(
            f'<line id="segment-{name}" x1="{_text(frame.px(start["x"]))}" '
            f'y1="{_text(frame.py(start["y"]))}" x2="{_text(frame.px(end["x"]))}" '
            f'y2="{_text(frame.py(end["y"]))}" stroke="{INK}" {stroke}/>'
        )
    for name, vertex in sorted(vertices.items()):
        x, y = frame.px(vertex["x"]), frame.py(vertex["y"])
        add(f'<circle id="vertex-{name}" cx="{_text(x)}" cy="{_text(y)}" r="3" fill="{INK}"/>')
        offset = 17 if vertex.get("label_side") == "below" else -9
        add(f'<text x="{_text(x)}" y="{_text(y + offset)}" text-anchor="middle">{name}</text>')
    for name, segment in sorted(spec["segments"].items()):
        if "label" in segment:
            label = segment["label"]
            x, y = _text(frame.px(label["x"])), _text(frame.py(label["y"]))
            anchor = label.get("anchor", "middle")
            add(
                f'<text id="label-{name}" x="{x}" y="{y}" text-anchor="{anchor}">'
                f'{_escape(label["text"])}</text>'
            )


def _escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _grid(add: Any, frame: _Frame, step: float, spec: dict[str, Any], kind: str) -> None:
    label_every = int(spec.get("label_every", 1))
    add('<g class="grid" stroke="%s" stroke-width="0.6">' % GRID)
    for index, x in enumerate(_steps(frame.xmin, frame.xmax, step)):
        add(
            f'<line x1="{_text(frame.px(x))}" y1="{_text(frame.top)}" x2="{_text(frame.px(x))}" '
            f'y2="{_text(frame.top + frame.height)}"/>'
        )
    for y in _steps(frame.ymin, frame.ymax, step):
        add(
            f'<line x1="{_text(frame.left)}" y1="{_text(frame.py(y))}" '
            f'x2="{_text(frame.left + frame.width)}" y2="{_text(frame.py(y))}"/>'
        )
    add("</g>")
    add(f'<g class="axes" stroke="{INK}" stroke-width="1.4" fill="none">')
    if frame.ymin <= 0 <= frame.ymax:
        add(
            f'<line x1="{_text(frame.left)}" y1="{_text(frame.py(0))}" '
            f'x2="{_text(frame.left + frame.width)}" y2="{_text(frame.py(0))}"/>'
        )
    if frame.xmin <= 0 <= frame.xmax:
        add(
            f'<line x1="{_text(frame.px(0))}" y1="{_text(frame.top)}" x2="{_text(frame.px(0))}" '
            f'y2="{_text(frame.top + frame.height)}"/>'
        )
    add(
        f'<rect x="{_text(frame.left)}" y="{_text(frame.top)}" width="{_text(frame.width)}" '
        f'height="{_text(frame.height)}" stroke-width="1"/>'
    )
    add("</g>")
    add(f'<g class="ticks" fill="{INK}" text-anchor="middle">')
    if kind != "polar-curve":
        for index, x in enumerate(_steps(frame.xmin, frame.xmax, step)):
            if index % label_every == 0:
                add(
                    f'<text x="{_text(frame.px(x))}" y="{_text(frame.top + frame.height + 16)}">'
                    f"{_label(x)}</text>"
                )
        for index, y in enumerate(_steps(frame.ymin, frame.ymax, step)):
            if index % label_every == 0:
                add(
                    f'<text x="{_text(frame.left - 8)}" y="{_text(frame.py(y) + 4)}" '
                    f'text-anchor="end">{_label(y)}</text>'
                )
        add(
            f'<text x="{_text(frame.left + frame.width / 2)}" '
            f'y="{_text(frame.top + frame.height + 33)}" font-style="italic">'
            f'{_escape(spec.get("x_title", "x"))}</text>'
        )
        add(
            f'<text x="{_text(frame.left - 34)}" y="{_text(frame.top + frame.height / 2)}" '
            f'font-style="italic">y</text>'
        )
    add("</g>")


def _polar(add: Any, frame: _Frame, spec: dict[str, Any]) -> None:
    step = float(spec["grid"]["step"])
    radius_max = math.hypot(
        max(abs(frame.xmin), abs(frame.xmax)), max(abs(frame.ymin), abs(frame.ymax))
    )
    add('<g class="rings" fill="none" stroke="#9a9a9a" stroke-width="0.8" stroke-dasharray="3 3">')
    for ring in _steps(step, radius_max, step):
        add(
            f'<circle cx="{_text(frame.px(0))}" cy="{_text(frame.py(0))}" '
            f'r="{_text(ring * frame.scale)}"/>'
        )
    add("</g>")
    add(f'<g class="polar-axis" stroke="{INK}" stroke-width="1.8">')
    add(
        f'<line x1="{_text(frame.px(0))}" y1="{_text(frame.py(0))}" '
        f'x2="{_text(frame.px(frame.xmax))}" y2="{_text(frame.py(0))}"/>'
    )
    add("</g>")
    # A label sits just right of and below its ring's crossing of the polar axis, so a curve that
    # meets the axis there (a vertical tangent, as at r = 5) and the mark on it never cover it.
    add(f'<g class="radial-labels" fill="{INK}" text-anchor="start">')
    for ring in _steps(step, frame.xmax - 0.5, step):
        add(
            f'<text x="{_text(frame.px(ring) + 7)}" y="{_text(frame.py(0) + 17)}">'
            f"{_label(ring)}</text>"
        )
    add("</g>")
    low, high = (_const(end) for end in spec["polar"]["theta"])
    r = _fn(spec["polar"]["expr"])
    points = []
    for i in range(POLAR_SAMPLES + 1):
        theta = low + (high - low) * i / POLAR_SAMPLES
        radius = r(theta)
        points.append(
            f"{_text(frame.px(radius * math.cos(theta)))},"
            f"{_text(frame.py(radius * math.sin(theta)))}"
        )
    add(
        f'<polyline class="polar" data-expr="{_escape(spec["polar"]["expr"])}" '
        f'data-theta0="{low!r}" data-theta1="{high!r}" fill="none" stroke="{INK}" '
        f'stroke-width="2.2" points="{" ".join(points)}"/>'
    )


def _curve(
    add: Any, frame: _Frame, curve: dict[str, Any], *, include_expr: bool = True
) -> None:
    points = " ".join(f"{_text(frame.px(x))},{_text(frame.py(y))}" for x, y in _curve_points(curve))
    source = f' data-expr="{_escape(curve.get("expr", ""))}"' if include_expr else ""
    dash = ' stroke-dasharray="7 4"' if curve.get("style") == "dashed" else ""
    add(
        f'<polyline class="curve" data-curve="{curve["id"]}"{source} fill="none" stroke="{INK}" '
        f'stroke-width="2.2"{dash} points="{points}"/>'
    )


def _draw_parametric(add: Any, frame: _Frame, path: dict[str, Any]) -> None:
    points = [(frame.px(x), frame.py(y)) for x, y in _parametric_points(path)]
    drawn = " ".join(f"{_text(x)},{_text(y)}" for x, y in points)
    add(
        f'<polyline class="parametric-curve" fill="none" stroke="{INK}" '
        f'stroke-width="2.2" points="{drawn}"/>'
    )
    before, tip = points[SAMPLES // 2 - 1 : SAMPLES // 2 + 1]
    x, y = tip
    length = math.dist(before, tip)
    dx, dy = (x - before[0]) / length, (y - before[1]) / length
    arrow = [
        tip,
        (x - 10 * dx - 4 * dy, y - 10 * dy + 4 * dx),
        (x - 10 * dx + 4 * dy, y - 10 * dy - 4 * dx),
    ]
    drawn_arrow = " ".join(f"{_text(x)},{_text(y)}" for x, y in arrow)
    add(f'<polygon class="parametric-arrow" fill="{INK}" points="{drawn_arrow}"/>')
    for (x, y), t, offset_y in zip(
        (points[0], points[-1]), path["domain"], (15, -9), strict=True
    ):
        add(
            f'<circle class="parametric-endpoint" fill="{INK}" r="3" '
            f'cx="{_text(x)}" cy="{_text(y)}"/>'
        )
        left = x > frame.left + frame.width / 2
        anchor = "end" if left else "start"
        offset_x = -8 if left else 8
        add(
            f'<text class="parametric-label" x="{_text(x + offset_x)}" '
            f'y="{_text(y + offset_y)}" text-anchor="{anchor}" fill="{INK}">'
            f'{_parameter_label(t)}</text>'
        )


def _region(add: Any, frame: _Frame, spec: dict[str, Any]) -> None:
    curves = {c["id"]: c for c in spec["curves"]}
    region = spec["region"]
    upper, lower = curves[region["upper"]], curves[region["lower"]]
    start = float(region["from"])
    end = region["to"]
    if end == "intersection":
        end = _intersection(upper, lower, start, float(frame.xmax))
    fu, fl = _fn(upper["expr"]), _fn(lower["expr"])
    xs = [start + (end - start) * i / 100 for i in range(101)]
    top = [(x, fu(x)) for x in xs]
    bottom = [(x, fl(x)) for x in reversed(xs)]
    points = " ".join(f"{_text(frame.px(x))},{_text(frame.py(y))}" for x, y in top + bottom)
    add(
        f'<polygon class="region" data-from="{start!r}" data-to="{end!r}" fill="url(#hatch)" '
        f'stroke="none" points="{points}"/>'
    )


def _axis_line(add: Any, frame: _Frame, axis: dict[str, Any]) -> None:
    if "y" in axis:
        y = _text(frame.py(float(axis["y"])))
        add(
            f'<line class="revolution-axis" x1="{_text(frame.left)}" y1="{y}" '
            f'x2="{_text(frame.left + frame.width)}" y2="{y}" stroke="{INK}" stroke-width="1.6" '
            f'stroke-dasharray="9 5"/>'
        )
    else:
        x = _text(frame.px(float(axis["x"])))
        add(
            f'<line class="revolution-axis" x1="{x}" y1="{_text(frame.top)}" x2="{x}" '
            f'y2="{_text(frame.top + frame.height)}" stroke="{INK}" stroke-width="1.6" '
            f'stroke-dasharray="9 5"/>'
        )


def _axis_label(add: Any, frame: _Frame, axis: dict[str, Any]) -> None:
    if "y" in axis:
        add(
            f'<text x="{_text(frame.left + frame.width - 6)}" '
            f'y="{_text(frame.py(float(axis["y"])) - 6)}" text-anchor="end" fill="{INK}">'
            f"{_escape(axis['label'])}</text>"
        )
    else:
        add(
            f'<text x="{_text(frame.px(float(axis["x"])) + 6)}" y="{_text(frame.top + 14)}" '
            f'fill="{INK}">{_escape(axis["label"])}</text>'
        )


def _slope_field(add: Any, frame: _Frame, spec: dict[str, Any]) -> None:
    field = spec["field"]
    slope = _fn(field["expr"], ("x", "y"))
    half = float(field.get("segment", 0.6)) * frame.scale / 2
    lattice = field["lattice"]
    add(f'<g class="slope-field" stroke="{INK}" stroke-width="1.6" stroke-linecap="round">')
    for x in _steps(lattice["x"][0], lattice["x"][1], 1.0):
        for y in _steps(lattice["y"][0], lattice["y"][1], 1.0):
            m = slope(x, y)
            angle = math.atan(m)
            dx, dy = half * math.cos(angle), half * math.sin(angle)
            cx, cy = frame.px(x), frame.py(y)
            add(
                f'<line class="seg" data-x="{_text(x)}" data-y="{_text(y)}" '
                f'x1="{cx - dx:.3f}" y1="{cy + dy:.3f}" x2="{cx + dx:.3f}" y2="{cy - dy:.3f}"/>'
            )
    add("</g>")


def _curve_label(add: Any, frame: _Frame, curve: dict[str, Any]) -> None:
    label = curve.get("label")
    if not label:
        return
    anchor = label.get("anchor", "start")
    add(
        f'<text class="curve-label" x="{_text(frame.px(float(label["x"])))}" '
        f'y="{_text(frame.py(float(label["y"])))}" text-anchor="{anchor}" fill="{INK}" '
        f'font-style="italic">{_escape(label["text"])}</text>'
    )


def _polar_label(add: Any, frame: _Frame, spec: dict[str, Any]) -> None:
    label = spec["polar"].get("label")
    if label:
        add(
            f'<text class="curve-label" x="{_text(frame.px(float(label["x"])))}" '
            f'y="{_text(frame.py(float(label["y"])))}" '
            f'text-anchor="{label.get("anchor", "start")}" '
            f'fill="{INK}" font-style="italic">{_escape(label["text"])}</text>'
        )


def _point(add: Any, frame: _Frame, spec: dict[str, Any], point: dict[str, Any]) -> None:
    fill = "#ffffff" if point.get("mark") == "hollow" else INK
    if spec["kind"] == "polar-curve":
        theta = _const(str(point["theta"]))
        x, y = point["r"] * math.cos(theta), point["r"] * math.sin(theta)
        data = f'data-theta="{theta!r}" data-r="{point["r"]!r}"'
    else:
        x, y = float(point["x"]), float(point["y"])
        data = f'data-curve="{point["curve"]}" data-x="{x!r}" data-y="{y!r}"'
    add(
        f'<circle class="mark" {data} cx="{_text(frame.px(x))}" cy="{_text(frame.py(y))}" r="4.5" '
        f'fill="{fill}" stroke="{INK}" stroke-width="1.6"/>'
    )
    label = point.get("label")
    if label:
        add(
            f'<text class="point-label" x="{_text(frame.px(x) + float(label.get("dx", 8)))}" '
            f'y="{_text(frame.py(y) + float(label.get("dy", -8)))}" fill="{INK}">'
            f"{_escape(label['text'])}</text>"
        )


# -- the machine check of a drawn figure -----------------------------------------------------


def _children(root: ET.Element, tag: str, klass: str) -> list[ET.Element]:
    return [e for e in root.iter(f"{{{SVG_NS}}}{tag}") if e.get("class") == klass]


def check_svg(spec: dict[str, Any], svg: str) -> list[str]:
    """Defects of a drawn figure against its spec. Empty when the figure is drawn to its function.

    The rule of the protocol: every marked key point lies within half a minor grid unit of the
    function value. It is judged on the pixels of the SVG itself.
    """
    if spec["kind"] in CANONICAL_CHECK_KINDS:
        # The canonical comparison checks placement, direction, labels and all geometry.
        return [] if svg == render(spec) else ["the SVG differs from a fresh render"]
    try:
        root = ET.fromstring(svg)
    except ET.ParseError as error:
        return [f"the SVG is not well-formed XML: {error}"]
    frames = [e for e in root.iter(f"{{{SVG_NS}}}g") if e.get("id") == "frame"]
    if len(frames) != 1:
        return ["the SVG has no figure frame (group id=frame)"]
    attrs = frames[0].attrib
    try:
        frame = _Frame(
            {
                "window": {
                    "x": [float(attrs["data-xmin"]), float(attrs["data-xmax"])],
                    "y": [float(attrs["data-ymin"]), float(attrs["data-ymax"])],
                },
                "scale": float(attrs["data-scale"]),
            }
        )
        step = float(attrs["data-step"])
    except (KeyError, ValueError):
        return ["the figure frame lacks its window, scale or grid step"]
    found: list[str] = []
    if attrs.get("data-kind") != spec["kind"]:
        found.append(f"the SVG is a {attrs.get('data-kind')} figure, the spec a {spec['kind']}")
    if step != float(spec["grid"]["step"]):
        found.append(f"the SVG grid step {step} differs from the spec's {spec['grid']['step']}")
    half = step / 2
    curves = {c["id"]: c for c in spec.get("curves", [])}
    found += _check_polylines(root, frame, curves)
    if spec["kind"] == "slope-field":
        found += _check_field(root, frame, spec)
    if spec["kind"] == "polar-curve":
        found += _check_polar(root, frame, spec, half)
    found += _check_marks(root, frame, spec, curves, half)
    expected = len(spec.get("points", []))
    drawn = len(_children(root, "circle", "mark"))
    if drawn != expected:
        found.append(f"{drawn} marked point(s) drawn, the spec lists {expected}")
    return found


def _check_polylines(root: ET.Element, frame: _Frame, curves: dict[str, dict]) -> list[str]:
    found = []
    drawn = {e.get("data-curve"): e for e in _children(root, "polyline", "curve")}
    for name in sorted(set(curves) ^ set(drawn)):
        found.append(f"curve {name}: drawn and specified curves differ")
    for name, element in drawn.items():
        curve = curves.get(name)
        if curve is None:
            continue
        points = [tuple(map(float, pair.split(","))) for pair in element.get("points", "").split()]
        want = _curve_points(curve)
        if len(points) != len(want):
            found.append(f"curve {name}: {len(points)} points drawn, {len(want)} expected")
            continue
        worst = max(abs(frame.y_of(py) - y) for (_, py), (_, y) in zip(points, want, strict=True))
        if worst > CURVE_TOLERANCE:
            found.append(f"curve {name}: drawn {worst:.3f} away from its function")
    return found


def _check_marks(
    root: ET.Element, frame: _Frame, spec: dict[str, Any], curves: dict, half: float
) -> list[str]:
    found = []
    for circle in _children(root, "circle", "mark"):
        px, py = float(circle.get("cx")), float(circle.get("cy"))
        if spec["kind"] == "polar-curve":
            continue  # judged with the polar curve
        name = circle.get("data-curve")
        curve = curves.get(name)
        x, y = float(circle.get("data-x")), float(circle.get("data-y"))
        if curve is None:
            found.append(f"mark ({x:g}, {y:g}): no curve {name}")
            continue
        value = _value_at(curve, x)
        if abs(y - value) > half:
            found.append(
                f"mark ({x:g}, {y:g}): {abs(y - value):.3f} from the value {value:.3f} of {name} "
                f"(limit {half:g}, half a minor grid unit)"
            )
        if abs(frame.x_of(px) - x) > half or abs(frame.y_of(py) - y) > half:
            found.append(
                f"mark ({x:g}, {y:g}): drawn at ({frame.x_of(px):.3f}, {frame.y_of(py):.3f})"
            )
        if abs(frame.y_of(py) - value) > half:
            found.append(f"mark ({x:g}, {y:g}): drawn {abs(frame.y_of(py) - value):.3f} off {name}")
    return found


def _value_at(curve: dict[str, Any], x: float) -> float:
    if "expr" in curve:
        return _fn(curve["expr"])(x)
    data = curve["data"]
    for (x0, y0), (x1, y1) in zip(data, data[1:], strict=False):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0) if x1 != x0 else y0
    raise FigureError(f"x = {x} is outside the data")


def _check_field(root: ET.Element, frame: _Frame, spec: dict[str, Any]) -> list[str]:
    field = spec["field"]
    slope = _fn(field["expr"], ("x", "y"))
    lattice = field["lattice"]
    found: list[str] = []
    expected = {
        (x, y)
        for x in _steps(lattice["x"][0], lattice["x"][1], 1.0)
        for y in _steps(lattice["y"][0], lattice["y"][1], 1.0)
    }
    seen: set[tuple[float, float]] = set()
    lengths = []
    for seg in _children(root, "line", "seg"):
        x, y = float(seg.get("data-x")), float(seg.get("data-y"))
        seen.add((x, y))
        x1, y1, x2, y2 = (float(seg.get(k)) for k in ("x1", "y1", "x2", "y2"))
        lengths.append(math.hypot(x2 - x1, y2 - y1))
        mid = ((x1 + x2) / 2, (y1 + y2) / 2)
        if abs(frame.x_of(mid[0]) - x) > 1e-3 or abs(frame.y_of(mid[1]) - y) > 1e-3:
            found.append(f"segment ({x:g}, {y:g}): not centred on its lattice point")
        drawn = math.atan2(-(y2 - y1), x2 - x1)
        if drawn > math.pi / 2:
            drawn -= math.pi
        if drawn < -math.pi / 2:
            drawn += math.pi
        if abs(drawn - math.atan(slope(x, y))) > SLOPE_TOLERANCE:
            found.append(f"segment ({x:g}, {y:g}): drawn slope differs from the field's")
    if seen != expected:
        found.append(f"slope field: {len(seen)} segments drawn for {len(expected)} lattice points")
    if lengths and max(lengths) - min(lengths) > LENGTH_TOLERANCE:
        found.append("slope field: segments do not all have the same length")
    return found


def _check_polar(root: ET.Element, frame: _Frame, spec: dict[str, Any], half: float) -> list[str]:
    found: list[str] = []
    r = _fn(spec["polar"]["expr"])
    for line in _children(root, "polyline", "polar"):
        points = [tuple(map(float, pair.split(","))) for pair in line.get("points", "").split()]
        want = _polar_points(spec)
        if len(points) != len(want):
            found.append(f"polar curve: {len(points)} points drawn, {len(want)} expected")
            continue
        worst = max(
            math.hypot(frame.x_of(px) - x, frame.y_of(py) - y)
            for (px, py), (x, y) in zip(points, want, strict=True)
        )
        if worst > CURVE_TOLERANCE:
            found.append(f"polar curve: drawn {worst:.3f} away from its function")
    for circle in _children(root, "circle", "mark"):
        theta, radius = float(circle.get("data-theta")), float(circle.get("data-r"))
        value = r(theta)
        if abs(radius - value) > half:
            found.append(
                f"mark (theta {theta:.4f}, r {radius:g}): {abs(radius - value):.3f} from the "
                f"curve's r {value:.3f} (limit {half:g}, half a minor grid unit)"
            )
        x, y = frame.x_of(float(circle.get("cx"))), frame.y_of(float(circle.get("cy")))
        if math.hypot(x - radius * math.cos(theta), y - radius * math.sin(theta)) > half:
            found.append(f"mark (theta {theta:.4f}, r {radius:g}): drawn at ({x:.3f}, {y:.3f})")
    return found


def describe_slope_field(spec: dict[str, Any]) -> str:
    """The long description of a slope field, read from the spec: the direction of the segment at
    every lattice point, row by row from the top. An item's description must equal this text, so
    it cannot disagree with the drawing."""
    field = spec["field"]
    slope = _fn(field["expr"], ("x", "y"))
    lattice = field["lattice"]
    xs = _steps(lattice["x"][0], lattice["x"][1], 1.0)
    ys = _steps(lattice["y"][0], lattice["y"][1], 1.0)

    def word(m: float) -> str:
        if abs(m) < 1e-9:
            return "flat"
        direction = "up" if m > 0 else "down"
        if abs(m) >= 4:
            return f"{direction} steeply"
        return f"{direction} gently" if abs(m) < 1 else direction

    rows = [
        f"y = {_label(y)}: " + ", ".join(word(slope(x, y)) for x in xs) + "." for y in reversed(ys)
    ]
    return (
        f"A segment of equal length is drawn at each integer point from x = {_label(xs[0])} to "
        f"{_label(xs[-1])} and y = {_label(ys[0])} to {_label(ys[-1])}. In each row below the "
        f"segments are listed from x = {_label(xs[0])} to x = {_label(xs[-1])}; up means rising "
        "to the right and down means falling to the right. " + " ".join(rows)
    )


def _n(value: float) -> str:
    """A number in a description: two decimals at most, U+2212 for a minus."""
    return _label(round(value, 2) + 0.0)


# A located root or extreme that is exact (x = 1, x = 3.75) comes back within about 1e-8 of its
# value; a value that two decimals really round (2.5035 for 2.5) is off by 1e-4 or more.
EXACT_TO = 1e-6


def _about(value: float) -> str:
    """A number in a description, marked "about" when two decimals round it, so a rounded value
    (an intersection at 2.5035, read "about 2.5") is never presented as exact."""
    text = _n(value)
    return f"about {text}" if abs(round(value, 2) - value) > EXACT_TO else text


def _coords(x: float, y: float) -> str:
    return f"({_about(x)}, {_about(y)})"


def _angle(text: str) -> str:
    return str(text).replace("*pi", "\u03c0").replace("pi", "\u03c0")


def point_label(point: dict[str, Any]) -> str:
    """The only text a point label may carry: the point's own coordinates."""
    if "theta" in point:
        return f"(r = {_n(float(point['r']))}, \u03b8 = {_angle(point['theta'])})"
    return f"({_n(float(point['x']))}, {_n(float(point['y']))})"


def _join(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def _refine(f: Any, low: float, high: float, high_point: bool) -> float:
    """The x of the extreme of f between low and high (golden section)."""
    sign = -1.0 if high_point else 1.0
    ratio = (math.sqrt(5) - 1) / 2
    for _ in range(80):
        a, b = high - ratio * (high - low), low + ratio * (high - low)
        if sign * f(a) < sign * f(b):
            high = b
        else:
            low = a
    return (low + high) / 2


def _bisect(f: Any, low: float, high: float) -> float:
    for _ in range(80):
        mid = (low + high) / 2
        if f(low) * f(mid) <= 0:
            high = mid
        else:
            low = mid
    return (low + high) / 2


def _crossings(f: Any, xs: list[float], ys: list[float]) -> list[tuple[float, bool]]:
    """Where f changes sign between the samples: (x, becomes positive). A sample that is exactly
    zero is skipped, so a crossing through it is found between its nonzero neighbours, and a zero
    with the same sign on both sides is no crossing."""
    found: list[tuple[float, bool]] = []
    last = None
    for i, y in enumerate(ys):
        if abs(y) < 1e-12:
            continue
        if last is not None and (ys[last] > 0) != (y > 0):
            found.append((_bisect(f, xs[last], xs[i]), y > 0))
        last = i
    return found


def _curve_name(curve: dict[str, Any]) -> str:
    label = curve.get("label")
    return f"curve {label['text']}" if label else f"curve {curve['id']}"


def _ends(curve: dict[str, Any]) -> tuple[float, float]:
    """The x-interval a curve covers: its domain, or the first and last x of its data."""
    if "data" in curve:
        return curve["data"][0][0], curve["data"][-1][0]
    return curve["domain"][0], curve["domain"][1]


RELATIVE_ZERO = 1e-12  # a value is zero, a step is level, within this much of the curve's scale


def _axis_events(
    xs: list[float], ys: list[float], root: Any, value: Any
) -> list[tuple[float, str]]:
    """How the samples meet the x-axis, left to right: a zero interval (two or more consecutive
    zero samples, and `value` zero between each two of them) is "lies on the x-axis from x = a to
    x = b" and is never read as a crossing; an isolated zero between values of opposite sign, or a
    sign change between two samples, is a crossing at its root (`root(low, high)`); a single zero
    between values of the same sign is a touch. A value is zero only to rounding precision of the
    curve's own scale (`RELATIVE_ZERO` times its largest value), so `x^5` is not zero near 0."""
    tolerance = RELATIVE_ZERO * max((abs(y) for y in ys), default=0.0)
    zero = [abs(y) <= tolerance for y in ys]
    events: list[tuple[float, str]] = []
    runs: list[tuple[int, int]] = []
    i = 0
    while i < len(ys):
        if zero[i]:
            j = i
            while j + 1 < len(ys) and zero[j + 1]:
                j += 1
            if j > i and all(abs(value((xs[m] + xs[m + 1]) / 2)) <= tolerance for m in range(i, j)):
                runs.append((i, j))
                events.append(
                    (xs[i], f"lies on the x-axis from x = {_about(xs[i])} to x = {_about(xs[j])}")
                )
            i = j + 1
        else:
            i += 1
    last = None
    for k, y in enumerate(ys):
        if zero[k]:
            continue
        if last is not None and not any(a > last and b < k for a, b in runs):
            gap = [m for m in range(last + 1, k)]
            if (ys[last] > 0) != (y > 0):
                way = "from below to above" if y > 0 else "from above to below"
                x = root(last, k)
                events.append((x, f"crosses the x-axis {way} at x = {_about(x)}"))
            elif gap:
                x = xs[gap[0]]
                events.append((x, f"touches the x-axis without crossing it at x = {_about(x)}"))
        last = k
    return sorted(events)


def _describe_curve(
    curve: dict[str, Any], *, axis_events: bool = True, name: str | None = None
) -> list[str]:
    name = name or _curve_name(curve)
    if "data" in curve:
        data = curve["data"]
        points = _join([_coords(x, y) for x, y in data])
        sentences = [f"The {name} is drawn through the points {points}."]

        def segment_root(i: int, k: int) -> float:
            (xa, ya), (xb, yb) = data[i], data[k]
            return xa + (xb - xa) * ya / (ya - yb)

        def at(x: float) -> float:
            for (xa, ya), (xb, yb) in zip(data, data[1:], strict=False):
                if xa <= x <= xb:
                    return ya + (yb - ya) * (x - xa) / (xb - xa)
            return 0.0

        meets = _axis_events([x for x, _ in data], [y for _, y in data], segment_root, at)
        if meets:
            sentences.append(f"The {name} {_join([text for _, text in meets])}.")
        return sentences
    low, high = curve["domain"]
    f = _fn(curve["expr"])
    xs = [low + (high - low) * i / SAMPLES for i in range(SAMPLES + 1)]
    ys = [f(x) for x in xs]
    # The pieces of the curve: runs of steps that rise, fall or stay level. Where a rise meets a
    # fall the extreme is refined; any other change of piece is a corner at a sample.
    runs: list[list[int]] = []
    level = RELATIVE_ZERO * max(abs(y) for y in ys)
    for i in range(1, SAMPLES + 1):
        delta = ys[i] - ys[i - 1]
        way = 0 if abs(delta) <= level else (1 if delta > 0 else -1)
        if runs and runs[-1][0] == way:
            runs[-1][1] = i
        else:
            runs.append([way, i])
    steps = []
    touches = []
    for index, (way, end) in enumerate(runs):
        verb = {1: "rises", -1: "falls", 0: "stays level"}[way]
        following = runs[index + 1][0] if index + 1 < len(runs) else None
        if following is not None and way != 0 and following == -way:
            x = _refine(f, xs[end - 1], xs[end + 1], way > 0)
            point = f"a {'high' if way > 0 else 'low'} point at {_coords(x, f(x))}"
            if abs(f(x)) < 1e-6:
                touches.append(x)
        else:
            point = _coords(xs[end], ys[end])
        steps.append(f"{verb} to {point}")
    sentences = [
        f"Reading from left to right, the {name} starts at {_coords(low, ys[0])}, "
        + _join(steps)
        + "."
    ]
    if not axis_events:
        return sentences
    meets = _axis_events(xs, ys, lambda i, k: _bisect(f, xs[i], xs[k]), f)
    meets = [(x, t) for x, t in meets if not t.startswith("touches")]
    meets += [(x, f"touches the x-axis without crossing it at x = {_about(x)}") for x in touches]
    meets.sort()
    if meets:
        sentences.append(f"The {name} {_join([text for _, text in meets])}.")
    return sentences


def _describe_vertices(curve: dict[str, Any]) -> list[str]:
    """The long description of a curve drawn through points when it must not read the graph for
    the student: its points, then how each segment between neighbours runs (level, rising or
    falling). It says nothing about the x-axis, a sign or an extreme."""
    name = _curve_name(curve)
    data = curve["data"]
    points = _join([_coords(x, y) for x, y in data])
    runs = []
    for (xa, ya), (xb, yb) in zip(data, data[1:], strict=False):
        verb = "stays level" if ya == yb else ("rises" if yb > ya else "falls")
        runs.append(f"{verb} from {_coords(xa, ya)} to {_coords(xb, yb)}")
    return [
        f"The {name} is drawn through the points {points}.",
        f"Between neighbouring points the {name} is a line segment: it {_join(runs)}.",
    ]


def _describe_marks(spec: dict[str, Any]) -> list[str]:
    curves = {c["id"]: c for c in spec.get("curves", [])}
    out = []
    for cid, curve in curves.items():
        marks = sorted(
            (p for p in spec.get("points", []) if p["curve"] == cid),
            key=lambda p: (p["x"], p["y"]),
        )
        if marks:
            listed = [
                _coords(p["x"], p["y"])
                + (" (hollow)" if p.get("mark") == "hollow" else "")
                + (" (labelled)" if "label" in p else "")
                for p in marks
            ]
            out.append(f"The {_curve_name(curve)} has the marked points {_join(listed)}.")
    return out


def describe_alt(spec: dict[str, Any]) -> str:
    """The alt text of a figure, read from its spec (what the figure is, never the answer)."""
    kind, window = spec["kind"], spec["window"]
    if kind == "option-graphs":
        return "Four coordinate graphs labeled A through D, all on the same scale."
    if kind == "diagram":
        return spec["title"] + "."
    if kind == "parametric-path":
        return "A path on coordinate axes with two labeled endpoints and a direction arrow."
    marks = len(spec.get("points", []))
    count = f"{marks} marked point{'s' if marks != 1 else ''}" if marks else "no marked points"
    if kind == "slope-field":
        lattice = spec["field"]["lattice"]
        x0, x1 = lattice["x"]
        y0, y1 = lattice["y"]
        span = (
            f"from {_label(x0)} to {_label(x1)} in both directions"
            if (x0, x1) == (y0, y1)
            else f"from x = {_label(x0)} to {_label(x1)} and y = {_label(y0)} to {_label(y1)}"
        )
        return (
            f"A slope field on a grid from x = {_label(window['x'][0])} to "
            f"{_label(window['x'][1])} and y = {_label(window['y'][0])} to "
            f"{_label(window['y'][1])}, with a short segment of equal length at each integer "
            f"point {span}."
        )
    if kind == "polar-curve":
        polar = spec["polar"]
        name = polar["label"]["text"] if "label" in polar else polar["expr"]
        t0, t1 = (_angle(t) for t in polar["theta"])
        return (
            f"Graph of the polar curve {name} for \u03b8 from {t0} to {t1}, drawn over dashed "
            f"circles about the pole, with {count}."
        )
    curves = spec["curves"]
    names = _join([_curve_name(c).removeprefix("curve ") for c in curves])
    ends = [_ends(c) for c in curves]
    low, high = min(e[0] for e in ends), max(e[1] for e in ends)
    if kind == "region":
        region, axis = spec["region"], spec.get("axis")
        end = (
            "the point where the curves meet"
            if region["to"] == "intersection"
            else (f"x = {_label(region['to'])}")
        )
        line = f", with a dashed {axis['label']}" if axis and "label" in axis else ""
        return (
            f"Graph of {names} with the region between them shaded from x = "
            f"{_label(region['from'])} to {end}{line}, and {count}."
        )
    return (
        f"Graph of {'the curve' if len(curves) == 1 else 'the curves'} {names} on the interval "
        f"from x = {_label(low)} to {_label(high)}, with {count}."
    )


def describe_long(spec: dict[str, Any]) -> str:
    """The long description of a figure, read from its spec; an item's text must equal it, so it
    cannot disagree with the drawing (a slope field lists every segment; a graph lists the
    turning points, the meetings with the x-axis and the marked points; a polar curve lists the
    signs of r and the marked points). A graph whose spec says `describe: vertices` lists only the
    points it is drawn through and the shape of each segment, for a question that asks the student
    to read the graph (free response, #356). With `describe: shape` an expression graph gives
    the turning points and marks and leaves out the axis events."""
    kind = spec["kind"]
    if kind == "option-graphs":
        sentences = []
        for letter in GRAPH_LETTERS:
            curve = _option_curve(spec, letter)
            sentences.append(f"{letter}: " + " ".join(_describe_curve(curve, name="curve")))
            if curve["domain"][0] <= 0 <= curve["domain"][1]:
                y = _fn(curve["expr"])(0)
                sentences.append(f"The y-intercept is {_coords(0, y)}.")
        return " ".join(sentences)
    if kind == "diagram":
        return _describe_diagram(spec)
    if kind == "slope-field":
        return describe_slope_field(spec)
    if kind == "polar-curve":
        return _describe_polar(spec)
    if kind == "parametric-path":
        path = spec["parametric"]
        points = _parametric_points(path)
        start, end = path["domain"]
        between = _join([_coords(*points[i]) for i in range(SAMPLES // 4, SAMPLES, SAMPLES // 4)])
        return (
            f"The path starts at {_coords(*points[0])}, labeled {_parameter_label(start)}, "
            f"and ends at {_coords(*points[-1])}, labeled {_parameter_label(end)}. "
            f"The curve passes through {between} in that order. "
            "The arrow points along the curve from the starting label toward the ending label."
        )
    sentences: list[str] = []
    for curve in spec["curves"]:
        if spec.get("describe") == "vertices":
            sentences += _describe_vertices(curve)
        else:
            sentences += _describe_curve(curve, axis_events=spec.get("describe") != "shape")
    if kind == "region":
        sentences.append(_describe_region(spec))
        axis = spec.get("axis")
        if axis:
            where = f"y = {_about(axis['y'])}" if "y" in axis else f"x = {_about(axis['x'])}"
            shape = "horizontal" if "y" in axis else "vertical"
            sentences.append(
                f"A dashed {shape} line is drawn, labelled {axis['label']}."
                if "label" in axis
                else f"A dashed {shape} line {where} is drawn."
            )
    sentences += _describe_marks(spec)
    return " ".join(sentences)


def _describe_diagram(spec: dict[str, Any]) -> str:
    sentences = []
    for segment in (spec["segments"][name] for name in sorted(spec["segments"])):
        start, end = segment["from"], segment["to"]
        a, b = spec["vertices"][start], spec["vertices"][end]
        directions = []
        if a["y"] != b["y"]:
            directions.append("up" if a["y"] < b["y"] else "down")
        if a["x"] != b["x"]:
            directions.append("right" if a["x"] < b["x"] else "left")
        style = "dashed" if segment.get("style") == "dashed" else "solid"
        label = f', labeled {segment["label"]["text"]}' if "label" in segment else ""
        sentences.append(
            f"A {style} segment runs {' and '.join(directions)} from {start} to {end}{label}."
        )
    return " ".join(sentences)


def _describe_region(spec: dict[str, Any]) -> str:
    """The sentence that bounds a shaded region. An end where the two curves meet is a point,
    not an edge, so it is given as the point where they meet. A vertical line is named as a
    boundary only where the region has an edge of positive length along it (#357: a-q25 read
    "on the left by the vertical line x = 0" for curves that meet at the origin)."""
    curves = {c["id"]: c for c in spec["curves"]}
    region = spec["region"]
    upper, lower = curves[region["upper"]], curves[region["lower"]]
    start, end = float(region["from"]), region["to"]
    if end == "intersection":
        end = _intersection(upper, lower, start, spec["window"]["x"][1])
    fu, fl = _fn(upper["expr"]), _fn(lower["expr"])
    bounds = [f"above by the {_curve_name(upper)}", f"below by the {_curve_name(lower)}"]
    meets: list[tuple[str, str]] = []
    for side, x in (("left", start), ("right", float(end))):
        computed = side == "right" and region["to"] == "intersection"
        if computed or abs(fu(x) - fl(x)) <= EXACT_TO:
            meets.append((side, _coords(x, fu(x))))
        else:
            bounds.append(f"on the {side} by the vertical line x = {_about(x)}")
    sentence = f"The shaded region is bounded {_join(bounds)}"
    if not meets:
        return f"{sentence}."
    if len(meets) == 1:
        side, point = meets[0]
        return f"{sentence}; on the {side} the two curves meet at {point}."
    return (
        f"{sentence}; the two curves meet at {meets[0][1]} on the left and {meets[1][1]} on the "
        "right, and the region lies between them."
    )


def _describe_polar(spec: dict[str, Any]) -> str:
    polar = spec["polar"]
    name = polar["label"]["text"] if "label" in polar else polar["expr"]
    low, high = (_const(t) for t in polar["theta"])
    t0, t1 = (_angle(t) for t in polar["theta"])
    r = _fn(polar["expr"])
    thetas = [low + (high - low) * i / POLAR_SAMPLES for i in range(POLAR_SAMPLES + 1)]
    values = [r(t) for t in thetas]
    crossings = [t for t, _ in _crossings(r, thetas, values)]
    if not spec.get("points") and len(crossings) >= 2:
        return _describe_polar_loops(name, r, low, high, crossings)
    gap = 2 * (high - low) / POLAR_SAMPLES
    touches = []
    for i in range(1, POLAR_SAMPLES):
        before, here, after = abs(values[i - 1]), abs(values[i]), abs(values[i + 1])
        if here <= before and here < after:
            t = _refine(lambda u: abs(r(u)), thetas[i - 1], thetas[i + 1], False)
            if abs(r(t)) < 1e-6 and all(abs(t - z) > gap for z in crossings):
                touches.append(t)
    zeros = sorted([*crossings, *touches])
    cuts = [low, *crossings, high]
    names = [t0, *(_about(t) for t in crossings), t1]
    runs = []
    for index, (a_, b_) in enumerate(zip(cuts, cuts[1:], strict=False)):
        inside = [v for t, v in zip(thetas, values, strict=True) if a_ <= t <= b_]
        touching = any(a_ <= t <= b_ for t in touches)
        positive = sum(v > 1e-12 for v in inside) >= sum(v < -1e-12 for v in inside)
        zero = touching or any(abs(v) <= 1e-12 for v in inside)
        sign = (
            ("nonnegative" if zero else "positive")
            if positive
            else ("nonpositive" if zero else "negative")
        )
        runs.append(f"{sign} from \u03b8 = {names[index]} to {names[index + 1]}")
    sentences = [
        f"The polar curve {name} is drawn for \u03b8 from {t0} to {t1}, with r {_join(runs)}.",
        "Dashed circles about the pole mark each whole radius, and the polar axis is labelled "
        "with the radii.",
    ]
    if zeros:
        sentences.insert(
            1, f"The curve passes through the pole at \u03b8 = {_join([_about(z) for z in zeros])}."
        )
    marks = sorted(spec.get("points", []), key=lambda p: _const(str(p["theta"])))
    if marks:
        listed = [
            f"(r = {_about(float(p['r']))}, \u03b8 = {_angle(p['theta'])})"
            + (" (hollow)" if p.get("mark") == "hollow" else "")
            + (" (labelled)" if "label" in p else "")
            for p in marks
        ]
        sentences.append(f"Marked points: {_join(listed)}.")
    return " ".join(sentences)


def _describe_polar_loops(
    name: str, radius: Any, low: float, high: float, crossings: list[float]
) -> str:
    """Describe unmarked, pole-crossing petals by visible Cartesian geometry, not θ limits."""
    boundaries = [*crossings, crossings[0] + (high - low)]
    loops = []
    for index, start in enumerate(crossings):
        end = boundaries[index + 1]
        # The final arc wraps through the end of the full period.
        if end <= start:
            end += high - low
        count = max(24, int(POLAR_SAMPLES * (end - start) / (high - low)))
        samples = [start + (end - start) * i / count for i in range(count + 1)]
        def magnitude(t: float) -> float:
            return abs(radius(t if t <= high else t - (high - low)))

        magnitudes = [magnitude(t) for t in samples]
        peak = max(range(1, count), key=lambda i: magnitudes[i])
        a, b = samples[peak - 1], samples[peak + 1]
        peak_theta = _refine(magnitude, a, b, True)
        theta = peak_theta if peak_theta <= high else peak_theta - (high - low)
        signed_r = radius(theta)
        x, y = signed_r * math.cos(theta), signed_r * math.sin(theta)
        distance = math.hypot(x, y)
        if abs(x) <= 1e-7:
            position = "upper" if y > 0 else "lower"
        elif abs(y) <= 1e-7:
            position = "right" if x > 0 else "left"
        else:
            position = ("upper " if y > 0 else "lower ") + ("right" if x > 0 else "left")
        loops.append((position, x, y, distance))
    loops.sort(key=lambda loop: (0 if loop[2] > 0 else 1, loop[1]))
    petals = [
        f"the {position} loop at {_coords(x, y)}, about {_n(distance)} units from the pole"
        for position, x, y, distance in loops
    ]
    return (
        f"The polar curve {name} forms {_n(len(loops))} loops meeting at the pole. "
        f"The farthest point of each loop is {_join(petals)}. Dashed circles mark each whole "
        "radius, and the polar axis is labelled with the radii."
    )


def check_files(spec_path: Path, svg_path: Path) -> list[str]:
    """Check a committed figure: its spec is valid, its SVG equals a fresh render, and it is drawn
    to its function."""
    try:
        spec = load_spec(spec_path)
    except FigureError as error:
        return [f"{spec_path}: {line}" for line in str(error).splitlines()]
    try:
        have = svg_path.read_text(encoding="utf-8")
    except OSError as error:
        return [f"{svg_path}: cannot read: {error.strerror or error}"]
    found = [f"{svg_path}: {line}" for line in check_svg(spec, have)]
    if spec["kind"] not in CANONICAL_CHECK_KINDS and have != render(spec):
        found.append(f"{svg_path}: differs from a fresh render of {spec_path}; run `figure render`")
    return found


def render_file(spec_path: Path, svg_path: Path) -> None:
    svg_path.write_text(render(load_spec(spec_path)), encoding="utf-8", newline="\n")
