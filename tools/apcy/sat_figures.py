"""Offline figures of the SAT practice forms: data displays drawn from specs, and the safety check.

A SAT figure is a spec plus a generated SVG, both committed, exactly as for Calculus BC (see
docs/drafting/calculus-bc-authoring.md, decision 2). Two generators draw them:

* `bc_figures` draws a coordinate graph (`function-graph`: a function of x, with marked points);
  nothing is copied from it, `sat_figures` delegates to it for that kind;
* this module draws the three data displays of the SAT blueprint: `bar-graph`, `line-graph` and
  `scatterplot`. They share one frame (axes, grid, ticks), grayscale ink and the same read-back
  check as BC: `check_svg` reads the drawing, not the spec, and recomputes every value from the
  pixels. A value that a student must read lies on a grid line (a multiple of the axis step) or is
  printed beside its mark (`value_labels`, `point_labels`).

`safety_problems` is the offline-figure allowlist: a fixed set of elements and attributes, no
script, no `href`, no `style`, no external `url(...)`, grayscale colours only and a size cap. It is
stricter than, and then also runs, the compile-time check of the v2 figure block (ADR 0008,
`svg_safe.check_svg`, with its 256 KiB cap), so a figure this module draws always compiles.

A geometry figure (`geometry`: named points, segments with an optional label, angles marked as a
right angle or an arc with an optional label, and circles) is the fourth kind. It has no axes: its
frame is the bounding box of its points and circles, and the drawing is to scale unless the spec
says `to_scale: false` (a note then says so). The read-back reads the SVG, not the spec: every
vertex, segment end, circle, angle arc and right-angle mark must sit where the spec's coordinates
put it, and in a to-scale figure each numeric length, radius and angle label equals the drawn
measure (a check of the spec, so a label cannot say what the drawing does not). Coordinates are
positions only; a student reads the labels, never a coordinate.
"""

from __future__ import annotations

import math
import re
import xml.etree.ElementTree as ET
from fractions import Fraction
from pathlib import Path
from typing import Any

from apcy import bc_figures, bc_items, svg_safe
from apcy.blueprint import schema_violations
from apcy.yamlio import LoadError, load_yaml

SAT_KINDS = ("bar-graph", "line-graph", "scatterplot", "geometry")
KINDS = ("function-graph", *SAT_KINDS)
INK = "#111111"
GRID = "#d0d0d0"
FILLS = ("#555555", "#bdbdbd")
SVG_NS = "http://www.w3.org/2000/svg"
MARGIN = {"left": 62, "right": 24, "top": 40, "bottom": 62}
CATEGORY_WIDTH = 56
PLOT_HEIGHT = 480  # about the tallest plot worth naming when a `scale` makes one too tall
# A graph of two series carries a legend: a row of its own under the title, so that the title, the
# legend and the vertical axis title never share a line, and a frame wide enough for both.
LEGEND_ROW = 22
TITLE_CHARACTER_WIDTH = 7.4  # bold 12 px sans-serif, rounded up
LEGEND_CHARACTER_WIDTH = 7
LEGEND_ENTRY_PAD = 34  # the swatch, its gap and the space before the next entry
BAR_FRACTION = 0.62
SVG_BYTE_CAP = svg_safe.MAX_BYTES
MINUS = "−"

ALLOWED_ELEMENTS = frozenset(
    "svg title desc defs clipPath pattern rect line polyline polygon path circle g text".split()
)
ALLOWED_ATTRIBUTES = frozenset(
    "xmlns width height viewBox role font-family font-size id class x y x1 x2 y1 y2 cx cy r points "
    "d fill stroke stroke-width stroke-dasharray stroke-linecap stroke-linejoin text-anchor "
    "font-style font-weight clip-path patternUnits patternTransform".split()
)
LOCAL_URL = re.compile(r"^url\(#[A-Za-z][A-Za-z0-9_-]*\)$")
GRAY_HEX = re.compile(r"^#(?:([0-9a-fA-F])\1\1|([0-9a-fA-F]{2})\2\2)$")
COLOUR_ATTRIBUTES = ("fill", "stroke")


class FigureError(ValueError):
    """A spec that cannot be drawn."""


# -- reading ------------------------------------------------------------------------------------


def _number(value: Any) -> Fraction:
    return Fraction(str(value))


def _text(value: float | Fraction) -> str:
    number = float(value)
    return str(int(number)) if number == int(number) else f"{number:.2f}".rstrip("0").rstrip(".")


def _label(value: Fraction) -> str:
    text = _text(value)
    return MINUS + text[1:] if text.startswith("-") else text


def load_spec(path: Path) -> dict[str, Any]:
    """Read a figure spec of any SAT kind; raises `FigureError` listing every problem."""
    try:
        data = load_yaml(path)
    except LoadError as error:
        raise FigureError(f"{path}: {error}") from error
    if isinstance(data, dict) and data.get("kind") == "function-graph":
        return bc_figures.load_spec(path)
    found = [str(v) for v in schema_violations(path, "sat-figure", data)]
    if not found:
        found = spec_problems(data)
    if found:
        raise FigureError("\n".join(found))
    return data


def spec_problems(spec: dict[str, Any]) -> list[str]:
    """Why a data-display spec cannot be drawn faithfully (empty when it can)."""
    kind = spec["kind"]
    if kind == "geometry":
        return geometry_problems(spec)
    found: list[str] = []
    y = spec["y"]
    low, high, step = _number(y["min"]), _number(y["max"]), _number(y["step"])
    scale = spec.get("scale", 32)
    if not isinstance(scale, int) or isinstance(scale, bool) or not 1 <= scale <= 60:
        found.append("scale: needs an integer from 1 to 60")
    elif scale < 16 and step * scale < 16:
        found.append("scale: y step times scale must be at least 16 pixels")
    if not low < high or step <= 0 or (high - low) / step > 40 or (high - low) % step:
        # nothing below can be read against an axis that is not one (a step of 0 or less would
        # divide by it and loop over it)
        return ["y: needs min < max, a positive step and a range of whole steps (at most 40)"]
    if isinstance(scale, int) and not found:
        found += _too_tall(spec, high - low, step, scale)
    labelled = bool(spec.get("value_labels") or spec.get("point_labels"))
    if kind == "scatterplot":
        x = spec["x"]
        xlow, xhigh, xstep = _number(x["min"]), _number(x["max"]), _number(x["step"])
        if not xlow < xhigh or xstep <= 0 or (xhigh - xlow) / xstep > 40 or (xhigh - xlow) % xstep:
            return ["x: needs min < max, a positive step and a range of whole steps"]
        for index, point in enumerate(spec["points"]):
            px, py = _number(point["x"]), _number(point["y"])
            if not (xlow <= px <= xhigh and low <= py <= high):
                found.append(f"points[{index}]: ({px}, {py}) is outside the window")
            elif not labelled and (px % xstep or py % step):
                found.append(f"points[{index}]: not on a grid point and not labelled")
        line = spec.get("line")
        if line is not None:
            slope, intercept = _number(line["slope"]), _number(line["intercept"])
            ends = [slope * xlow + intercept, slope * xhigh + intercept]
            if not all(low <= v <= high for v in ends):
                found.append("line: leaves the window within the x range; shorten the range")
            elif len(fit_points(spec)) < 2:
                found.append(
                    "line: needs two x ticks, apart from 0 where possible, whose fitted y has at "
                    "most two decimals, to be described by points"
                )
        return found
    categories = spec["categories"]
    if len(set(categories)) != len(categories):
        found.append("categories: a repeated category")
    ids = [s["id"] for s in spec["series"]]
    if len(set(ids)) != len(ids):
        found.append("series: a repeated id")
    for series in spec["series"]:
        if len(series["values"]) != len(categories):
            found.append(
                f"series {series['id']}: {len(series['values'])} values for {len(categories)} "
                "categories"
            )
            continue
        for index, value in enumerate(series["values"]):
            number = _number(value)
            if not low <= number <= high:
                found.append(f"series {series['id']}[{index}]: {number} is outside the y range")
            elif not labelled and (number - low) % step:
                found.append(
                    f"series {series['id']}[{index}]: {number} is not on a grid line and not "
                    "labelled"
                )
    if kind == "bar-graph" and low != 0:
        found.append("bar-graph: the y axis starts at 0 (a bar's length is its value)")
    return found


def _too_tall(spec: dict[str, Any], span: Fraction, step: Fraction, scale: int) -> list[str]:
    """A data display over the side an SVG may have, with a `scale` that brings it within."""
    around = MARGIN["top"] + MARGIN["bottom"]
    around += LEGEND_ROW if len(spec.get("series", [])) > 1 else 0
    if around + span * scale <= svg_safe.MAX_SIDE:
        return []
    fits = max(1, int(PLOT_HEIGHT / span))
    if fits < 16:  # a grid step keeps 16 pixels
        fits = max(fits, min(16, math.ceil(16 / step)))
    height = around + span * fits
    if height > svg_safe.MAX_SIDE:
        advice = "no scale fits this range: count the axis in a larger unit"
    else:
        advice = f"set `scale: {fits}` (a figure {math.ceil(height)} pixels high)"
    return [
        f"scale: at {scale} pixels per unit the figure is {math.ceil(around + span * scale)} "
        f"pixels high, over {svg_safe.MAX_SIDE}; {advice}"
    ]


# -- drawing ------------------------------------------------------------------------------------


class _Frame:
    def __init__(self, spec: dict[str, Any]) -> None:
        self.scale = float(spec.get("scale", 32))
        self.ymin, self.ymax = float(_number(spec["y"]["min"])), float(_number(spec["y"]["max"]))
        self.legend = len(spec.get("series", [])) > 1
        self.left = MARGIN["left"]
        self.top = MARGIN["top"] + (LEGEND_ROW if self.legend else 0)
        if spec["kind"] == "scatterplot":
            self.xmin, self.xmax = (
                float(_number(spec["x"]["min"])),
                float(_number(spec["x"]["max"])),
            )
            self.xscale = float(spec.get("x_scale", 32))
            self.width = (self.xmax - self.xmin) * self.xscale
        else:
            self.count = len(spec["categories"])
            self.width = self.count * CATEGORY_WIDTH
            self.xscale = 0.0
            self.xmin = self.xmax = 0.0
        self.height = (self.ymax - self.ymin) * self.scale
        self.total_width = self.left + self.width + MARGIN["right"]
        if self.legend:
            title = TITLE_CHARACTER_WIDTH * len(spec["title"])
            wide = max(title, self.legend_width(spec))
            self.total_width = max(self.total_width, math.ceil(self.left + wide + 8))
        self.total_height = self.top + self.height + MARGIN["bottom"]

    def legend_width(self, spec: dict[str, Any]) -> float:
        return sum(
            LEGEND_CHARACTER_WIDTH * len(s["label"]) + LEGEND_ENTRY_PAD for s in spec["series"]
        )

    def py(self, y: float) -> float:
        return self.top + (self.ymax - y) * self.scale

    def px(self, x: float) -> float:
        return self.left + (x - self.xmin) * self.xscale

    def cx(self, index: int) -> float:
        return self.left + (index + 0.5) * CATEGORY_WIDTH


def _escape(text: str) -> str:
    return (
        text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
    )


def render(spec: dict[str, Any]) -> str:
    """The SVG text of a data-display spec (the BC generator draws `function-graph`)."""
    if spec["kind"] == "function-graph":
        return bc_figures.render(spec)
    problems = spec_problems(spec)
    if problems:
        raise FigureError("\n".join(problems))
    if spec["kind"] == "geometry":
        return render_geometry(spec)
    frame = _Frame(spec)
    kind = spec["kind"]
    out: list[str] = []
    add = out.append
    w, h = _text(frame.total_width), _text(frame.total_height)
    add(
        f'<svg xmlns="{SVG_NS}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
        'font-family="sans-serif" font-size="12">'
    )
    add(f"<title>{_escape(spec['title'])}</title>")
    add(f'<rect width="{w}" height="{h}" fill="#ffffff"/>')
    attrs = (
        f'data-kind="{kind}" data-ymin="{_text(frame.ymin)}" data-ymax="{_text(frame.ymax)}" '
        f'data-left="{_text(frame.left)}" data-top="{_text(frame.top)}" '
        f'data-scale="{_text(frame.scale)}"'
    )
    if kind == "scatterplot":
        attrs += (
            f' data-xmin="{_text(frame.xmin)}" data-xmax="{_text(frame.xmax)}" '
            f'data-xscale="{_text(frame.xscale)}"'
        )
    else:
        attrs += f' data-count="{frame.count}" data-catw="{CATEGORY_WIDTH}"'
    add(f'<g id="frame" {attrs}>')
    add(
        f'<text class="title" x="{_text(frame.left)}" y="22" font-weight="bold" '
        f'fill="{INK}">{_escape(spec["title"])}</text>'
    )
    _grid(add, frame, spec)
    if kind == "bar-graph":
        _bars(add, frame, spec)
    elif kind == "line-graph":
        _lines(add, frame, spec)
    else:
        _scatter(add, frame, spec)
    _axis_titles(add, frame, spec)
    if len(spec.get("series", [])) > 1:
        _legend(add, frame, spec)
    add("</g>")
    add("</svg>")
    return "\n".join(out) + "\n"


def _steps(low: Fraction, high: Fraction, step: Fraction) -> list[Fraction]:
    out, current = [], low
    while current <= high:
        out.append(current)
        current += step
    return out


def _grid(add: Any, frame: _Frame, spec: dict[str, Any]) -> None:
    y = spec["y"]
    step = _number(y["step"])
    every = int(spec.get("label_every", 1))
    ticks = _steps(_number(y["min"]), _number(y["max"]), step)
    add(f'<g class="grid" stroke="{GRID}" stroke-width="0.6">')
    for value in ticks:
        pos = _text(frame.py(float(value)))
        add(
            f'<line x1="{_text(frame.left)}" y1="{pos}" x2="{_text(frame.left + frame.width)}" '
            f'y2="{pos}"/>'
        )
    if spec["kind"] == "scatterplot":
        x = spec["x"]
        for value in _steps(_number(x["min"]), _number(x["max"]), _number(x["step"])):
            pos = _text(frame.px(float(value)))
            add(
                f'<line x1="{pos}" y1="{_text(frame.top)}" x2="{pos}" '
                f'y2="{_text(frame.top + frame.height)}"/>'
            )
    add("</g>")
    add(f'<g class="axes" stroke="{INK}" stroke-width="1.4" fill="none">')
    base = _text(frame.py(frame.ymin))
    add(
        f'<line x1="{_text(frame.left)}" y1="{base}" x2="{_text(frame.left + frame.width)}" '
        f'y2="{base}"/>'
    )
    add(
        f'<line x1="{_text(frame.left)}" y1="{_text(frame.top)}" x2="{_text(frame.left)}" '
        f'y2="{base}"/>'
    )
    add("</g>")
    add(f'<g class="ticks" fill="{INK}" text-anchor="end">')
    for index, value in enumerate(ticks):
        if index % every == 0:
            add(
                f'<text x="{_text(frame.left - 8)}" '
                f'y="{_text(frame.py(float(value)) + 4)}">{_label(value)}</text>'
            )
    add("</g>")
    add(f'<g class="ticks" fill="{INK}" text-anchor="middle">')
    if spec["kind"] == "scatterplot":
        x = spec["x"]
        xevery = int(spec.get("x_label_every", 1))
        for index, value in enumerate(
            _steps(_number(x["min"]), _number(x["max"]), _number(x["step"]))
        ):
            if index % xevery == 0:
                add(
                    f'<text x="{_text(frame.px(float(value)))}" '
                    f'y="{_text(frame.top + frame.height + 18)}">{_label(value)}</text>'
                )
    else:
        for index, name in enumerate(spec["categories"]):
            add(
                f'<text x="{_text(frame.cx(index))}" '
                f'y="{_text(frame.top + frame.height + 18)}">{_escape(str(name))}</text>'
            )
    add("</g>")


def _axis_titles(add: Any, frame: _Frame, spec: dict[str, Any]) -> None:
    middle = frame.left + frame.width / 2
    add(
        f'<text class="x-title" x="{_text(middle)}" y="{_text(frame.top + frame.height + 44)}" '
        f'text-anchor="middle" fill="{INK}">{_escape(spec["x_label"])}</text>'
    )
    add(
        f'<text class="y-title" x="{_text(frame.left)}" y="{_text(frame.top - 6)}" '
        f'text-anchor="start" fill="{INK}" font-style="italic">{_escape(spec["y_label"])}</text>'
    )


def _legend(add: Any, frame: _Frame, spec: dict[str, Any]) -> None:
    left = float(frame.left)
    for index, series in enumerate(spec["series"]):
        if spec["kind"] == "line-graph":
            # Match the plotted series encoding in the legend: line style plus marker fill.
            dash = ' stroke-dasharray="5 3"' if index else ""
            marker_fill = INK if index == 0 else "none"
            add(
                f'<line class="swatch" x1="{_text(left)}" y1="36" '
                f'x2="{_text(left + 16)}" y2="36" stroke="{INK}" stroke-width="2"{dash}/>'
            )
            add(
                f'<circle class="swatch-marker" cx="{_text(left + 8)}" cy="36" r="3.5" '
                f'fill="{marker_fill}" stroke="{INK}" stroke-width="1.25"/>'
            )
            text_left, spacing = left + 22, 4
        else:
            add(
                f'<rect class="swatch" x="{_text(left)}" y="30" width="12" height="12" '
                f'fill="{FILLS[index]}" stroke="{INK}" stroke-width="1"/>'
            )
            text_left, spacing = left + 18, 0
        add(
            f'<text class="legend" x="{_text(text_left)}" y="40" '
            f'fill="{INK}">{_escape(series["label"])}</text>'
        )
        left += LEGEND_CHARACTER_WIDTH * len(series["label"]) + LEGEND_ENTRY_PAD + spacing


def _bars(add: Any, frame: _Frame, spec: dict[str, Any]) -> None:
    count = len(spec["series"])
    group = CATEGORY_WIDTH * BAR_FRACTION
    width = group / count
    base = frame.py(frame.ymin)
    for s, series in enumerate(spec["series"]):
        for index, value in enumerate(series["values"]):
            number = float(_number(value))
            left = frame.cx(index) - group / 2 + s * width
            top = frame.py(number)
            add(
                f'<rect class="bar" data-series="{series["id"]}" '
                f'data-category="{_escape(str(spec["categories"][index]))}" '
                f'data-value="{_text(number)}" x="{_text(left)}" y="{_text(top)}" '
                f'width="{_text(width)}" '
                f'height="{_text(base - top)}" fill="{FILLS[s]}" stroke="{INK}" stroke-width="1"/>'
            )
            if spec.get("value_labels"):
                add(
                    f'<text class="value-label" x="{_text(left + width / 2)}" y="{_text(top - 5)}" '
                    f'text-anchor="middle" fill="{INK}">{_label(_number(value))}</text>'
                )


def _lines(add: Any, frame: _Frame, spec: dict[str, Any]) -> None:
    for s, series in enumerate(spec["series"]):
        points = " ".join(
            f"{_text(frame.cx(i))},{_text(frame.py(float(_number(v))))}"
            for i, v in enumerate(series["values"])
        )
        dash = ' stroke-dasharray="7 4"' if s == 1 else ""
        add(
            f'<polyline class="series" data-series="{series["id"]}" fill="none" stroke="{INK}" '
            f'stroke-width="2.2"{dash} points="{points}"/>'
        )
        for index, value in enumerate(series["values"]):
            number = float(_number(value))
            tied_to_earlier_series = s > 0 and any(
                _number(values[index]) == _number(value)
                for values in [previous["values"] for previous in spec["series"][:s]]
            )
            # Draw an open marker larger than the filled marker at shared values. The later
            # series is emitted after earlier ones, keeping the open marker visible on top.
            radius = 6.5 if tied_to_earlier_series else 4
            stroke_width = 2.2 if tied_to_earlier_series else 1.6
            add(
                f'<circle class="mark" data-series="{series["id"]}" '
                f'data-category="{_escape(str(spec["categories"][index]))}" '
                f'data-value="{_text(number)}" cx="{_text(frame.cx(index))}" '
                f'cy="{_text(frame.py(number))}" r="{radius}" '
                f'fill="{INK if s == 0 else "none"}" stroke="{INK}" '
                f'stroke-width="{stroke_width}"/>'
            )
            if spec.get("value_labels") and not tied_to_earlier_series:
                add(
                    f'<text class="value-label" x="{_text(frame.cx(index))}" '
                    f'y="{_text(frame.py(number) - 9)}" '
                    f'text-anchor="middle" fill="{INK}">{_label(_number(value))}</text>'
                )


def _scatter(add: Any, frame: _Frame, spec: dict[str, Any]) -> None:
    line = spec.get("line")
    if line is not None:
        slope, intercept = float(_number(line["slope"])), float(_number(line["intercept"]))
        x1, x2 = frame.xmin, frame.xmax
        add(
            f'<line class="fit" data-slope="{_text(slope)}" data-intercept="{_text(intercept)}" '
            f'x1="{_text(frame.px(x1))}" y1="{_text(frame.py(slope * x1 + intercept))}" '
            f'x2="{_text(frame.px(x2))}" y2="{_text(frame.py(slope * x2 + intercept))}" '
            f'stroke="{INK}" stroke-width="1.6" stroke-dasharray="7 4"/>'
        )
    for point in spec["points"]:
        x, y = float(_number(point["x"])), float(_number(point["y"]))
        add(
            f'<circle class="mark" data-x="{_text(x)}" data-y="{_text(y)}" '
            f'cx="{_text(frame.px(x))}" '
            f'cy="{_text(frame.py(y))}" r="4" fill="{INK}" stroke="{INK}" stroke-width="1.6"/>'
        )
        if spec.get("point_labels"):
            add(
                f'<text class="point-label" x="{_text(frame.px(x) + 7)}" '
                f'y="{_text(frame.py(y) - 7)}" '
                f'fill="{INK}">({_label(_number(point["x"]))}, '
                f"{_label(_number(point['y']))})</text>"
            )


# -- the check of a drawn figure ----------------------------------------------------------------


def _classes(root: ET.Element, klass: str) -> list[ET.Element]:
    return [e for e in root.iter() if e.attrib.get("class") == klass]


def check_svg(spec: dict[str, Any], svg: str) -> list[str]:
    """Read the SVG, not the spec: every mark must sit where its value says. Includes the safety
    allowlist."""
    if spec["kind"] == "function-graph":
        return bc_figures.check_svg(spec, svg) + safety_problems(svg)
    try:
        root = ET.fromstring(svg)
    except ET.ParseError as error:
        return [f"not well-formed SVG: {error}"]
    frame_node = next((e for e in root.iter() if e.attrib.get("id") == "frame"), None)
    if frame_node is None:
        return ["no frame group"]
    found: list[str] = safety_problems(svg)
    if spec["kind"] == "geometry":
        return found + check_geometry(spec, root, frame_node)
    a = frame_node.attrib
    top, left, scale = float(a["data-top"]), float(a["data-left"]), float(a["data-scale"])
    ymin, ymax = float(a["data-ymin"]), float(a["data-ymax"])
    spec_ymin, spec_ymax = float(_number(spec["y"]["min"])), float(_number(spec["y"]["max"]))
    if (ymin, ymax) != (spec_ymin, spec_ymax) or a.get("data-kind") != spec["kind"]:
        found.append("the frame does not state the spec's kind and y range")

    def value_of(py: float) -> float:
        return ymax - (py - top) / scale

    tolerance = 0.005
    if spec["kind"] == "bar-graph":
        bars = _classes(root, "bar")
        wanted = [(s["id"], i) for s in spec["series"] for i in range(len(spec["categories"]))]
        if len(bars) != len(wanted):
            found.append(f"{len(bars)} bars drawn, {len(wanted)} in the spec")
        base_y = top + (ymax - ymin) * scale
        for bar, (sid, index) in zip(bars, wanted, strict=False):
            want = float(
                _number(next(s for s in spec["series"] if s["id"] == sid)["values"][index])
            )
            drawn = value_of(float(bar.attrib["y"]))
            bottom = float(bar.attrib["y"]) + float(bar.attrib["height"])
            if abs(drawn - want) > tolerance or abs(bottom - base_y) > 0.01:
                found.append(
                    f"bar {sid}/{spec['categories'][index]} is drawn at {drawn:.3f}, the spec says "
                    f"{want}"
                )
            if bar.attrib.get("data-category") != str(spec["categories"][index]):
                found.append(f"bar {index} names category {bar.attrib.get('data-category')!r}")
    elif spec["kind"] == "line-graph":
        marks = _classes(root, "mark")
        wanted = [(s["id"], i) for s in spec["series"] for i in range(len(spec["categories"]))]
        if len(marks) != len(wanted):
            found.append(f"{len(marks)} marks drawn, {len(wanted)} in the spec")
        for mark, (sid, index) in zip(marks, wanted, strict=False):
            want = float(
                _number(next(s for s in spec["series"] if s["id"] == sid)["values"][index])
            )
            if abs(value_of(float(mark.attrib["cy"])) - want) > tolerance:
                found.append(f"mark {sid}/{spec['categories'][index]} is not at {want}")
        for line in _classes(root, "series"):
            sid = line.attrib["data-series"]
            series = next(s for s in spec["series"] if s["id"] == sid)
            ys = [float(p.split(",")[1]) for p in line.attrib["points"].split()]
            for index, py in enumerate(ys):
                if abs(value_of(py) - float(_number(series["values"][index]))) > tolerance:
                    found.append(f"polyline {sid} vertex {index} is off its value")
    else:
        xmin, xscale = float(a["data-xmin"]), float(a["data-xscale"])
        marks = _classes(root, "mark")
        if len(marks) != len(spec["points"]):
            found.append(f"{len(marks)} points drawn, {len(spec['points'])} in the spec")
        for mark, point in zip(marks, spec["points"], strict=False):
            x = xmin + (float(mark.attrib["cx"]) - left) / xscale
            y = value_of(float(mark.attrib["cy"]))
            if (
                abs(x - float(_number(point["x"]))) > tolerance
                or abs(y - float(_number(point["y"]))) > tolerance
            ):
                found.append(f"point ({point['x']}, {point['y']}) is drawn at ({x:.3f}, {y:.3f})")
        fits = _classes(root, "fit")
        if bool(fits) != ("line" in spec):
            found.append("a fit line is drawn exactly when the spec has one")
        for fit in fits:
            slope, intercept = (
                float(_number(spec["line"]["slope"])),
                float(_number(spec["line"]["intercept"])),
            )
            for end in ("1", "2"):
                x = xmin + (float(fit.attrib["x" + end]) - left) / xscale
                if (
                    abs(value_of(float(fit.attrib["y" + end])) - (slope * x + intercept))
                    > tolerance
                ):
                    found.append("the fit line is not drawn on its equation")
    if spec.get("value_labels") or spec.get("point_labels"):
        want_labels = len(_classes(root, "value-label")) + len(_classes(root, "point-label"))
        if want_labels == 0:
            found.append("labels are asked for and none is drawn")
    return found


# -- the safety allowlist (ADR 0008) --------------------------------------------------------------


def safety_problems(svg: str) -> list[str]:
    """Why an SVG is not an offline, grayscale, script-free figure (empty when it is)."""
    found: list[str] = []
    if len(svg.encode("utf-8")) > SVG_BYTE_CAP:
        found.append(f"{len(svg.encode('utf-8'))} bytes (cap {SVG_BYTE_CAP})")
    try:
        root = ET.fromstring(svg)
    except ET.ParseError as error:
        return [*found, f"not well-formed SVG: {error}"]
    for element in root.iter():
        name = element.tag.split("}")[-1]
        if name not in ALLOWED_ELEMENTS:
            found.append(f"<{name}> is not an allowed element")
        for attribute, value in element.attrib.items():
            local = attribute.split("}")[-1]
            if "}" in attribute:
                found.append(f"{name} {attribute}: a namespaced attribute")
            elif local.startswith("data-"):
                continue
            elif local not in ALLOWED_ATTRIBUTES:
                found.append(f"{name} {local}: not an allowed attribute")
            if "url(" in value and not LOCAL_URL.match(value):
                found.append(f"{name} {local}: a reference outside the document")
            if local in COLOUR_ATTRIBUTES and value != "none" and not LOCAL_URL.match(value):
                if not GRAY_HEX.match(value):
                    found.append(f"{name} {local}={value}: not grayscale")
            if re.search(r"(?i)javascript:|https?:|data:", value):
                found.append(f"{name} {local}: an external or script reference")
    if re.search(r"(?i)<!ENTITY|<!DOCTYPE", svg):
        found.append("a DOCTYPE or ENTITY declaration")
    try:
        svg_safe.check_svg(svg.encode("utf-8"), "figure")
    except svg_safe.FigureProblem as error:
        found.append(f"the compile-time figure check refuses it: {error}")
    return found


# -- accessible text ----------------------------------------------------------------------------


def _join(items: list[str]) -> str:
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


def describe_alt(spec: dict[str, Any]) -> str:
    """What the figure is, never what it answers."""
    if spec["kind"] == "function-graph":
        return bc_figures.describe_alt(spec)
    if spec["kind"] == "geometry":
        return geometry_alt(spec)
    y = spec["y"]
    axis = (
        f"the vertical axis shows {spec['y_label']} from {_label(_number(y['min']))} "
        f"to {_label(_number(y['max']))}"
    )
    if spec["kind"] == "scatterplot":
        return (
            f"Scatterplot: {spec['title']}. The horizontal axis shows {spec['x_label']} from "
            f"{_label(_number(spec['x']['min']))} to {_label(_number(spec['x']['max']))}; {axis}; "
            f"{len(spec['points'])} points are plotted"
            + (", with a dashed line of fit." if "line" in spec else ".")
        )
    name = "Bar graph" if spec["kind"] == "bar-graph" else "Line graph"
    series = _join([s["label"] for s in spec["series"]])
    return (
        f"{name}: {spec['title']}. The horizontal axis shows {spec['x_label']}, with the "
        "categories "
        f"{_join([str(c) for c in spec['categories']])}; {axis}. It shows {series}."
    )


label = _label


def fit_points(spec: dict[str, Any]) -> list[tuple[Fraction, Fraction]]:
    """Two points that lie on the fitted line of a scatterplot, at x ticks, for its description: the
    description names where the line is, never its slope or intercept (which a question may ask
    for). Ticks off 0 and on a y tick are preferred, then the widest apart."""
    line = spec.get("line")
    if line is None:
        return []
    slope, intercept = _number(line["slope"]), _number(line["intercept"])
    xs, ys = spec["x"], spec["y"]
    xlow, xstep = _number(xs["min"]), _number(xs["step"])
    xhigh, ystep = _number(xs["max"]), _number(ys["step"])
    if xstep <= 0 or ystep <= 0 or not xlow < xhigh or (xhigh - xlow) / xstep > 40:
        return []  # an axis that is not one has no ticks to describe
    ticks: list[tuple[Fraction, Fraction]] = []
    x = xlow
    while x <= xhigh:
        y = slope * x + intercept
        if (y * 100).denominator == 1:
            ticks.append((x, y))
        x += xstep

    def rank(point: tuple[Fraction, Fraction]) -> tuple[bool, bool]:
        return (point[0] == 0, bool(point[1] % ystep))

    best = min((rank(p) for p in ticks), default=None)
    chosen = [p for p in ticks if rank(p) == best] if best else []
    if len(chosen) < 2:
        chosen = sorted(ticks, key=lambda p: (rank(p), p[0]))[:2]
    return sorted(chosen[:1] + chosen[-1:]) if len(chosen) >= 2 else []


def _ticks(low: Fraction, high: Fraction, step: Fraction) -> list[Fraction]:
    ticks: list[Fraction] = []
    if step <= 0 or (high - low) / step > 400:
        return ticks
    value = low
    while value <= high:
        ticks.append(value)
        value += step
    return ticks


def visible_numbers(spec: dict[str, Any]) -> set[str]:
    """The numbers a figure displays, as text: the numbers in its title, axis texts and categories,
    its tick labels, the coordinates of a point that is labelled, the values of a series that is
    labelled and the two points its description places a fitted line through. Metadata of the spec
    (`schema_version`, `scale`, the slope and intercept of a fitted line, a curve's expression) is
    not on the figure, so it is not among them."""
    texts: list[str] = [str(spec.get(k, "")) for k in ("title", "x_label", "y_label")]
    kind = spec["kind"]
    if kind == "function-graph":
        window, step = spec["window"], _number(spec["grid"]["step"])
        every = int(spec.get("label_every", 1))
        for axis in ("x", "y"):
            ticks = _ticks(_number(window[axis][0]), _number(window[axis][1]), step)
            texts += [label(t) for index, t in enumerate(ticks) if index % every == 0]
        texts += [c["label"]["text"] for c in spec.get("curves", []) if "label" in c]
        for point in spec.get("points", []):
            if "label" in point:
                texts.append(point["label"]["text"])
        if "axis" in spec and "label" in spec["axis"]:
            texts.append(str(spec["axis"]["label"]))
    elif kind == "geometry":
        texts += geometry_texts(spec)
    else:
        y = spec["y"]
        low, high, step = _number(y["min"]), _number(y["max"]), _number(y["step"])
        texts += [label(t) for t in _ticks(low, high, step)]
        if kind == "scatterplot":
            x = spec["x"]
            texts += [
                label(t) for t in _ticks(_number(x["min"]), _number(x["max"]), _number(x["step"]))
            ]
            if spec.get("point_labels"):
                texts += [
                    f"({label(_number(p['x']))}, {label(_number(p['y']))})" for p in spec["points"]
                ]
            texts += [f"{label(px)} {label(py)}" for px, py in fit_points(spec)]
        else:
            texts += [str(c) for c in spec["categories"]]
            texts += [str(s.get("label", "")) for s in spec["series"]]
            if spec.get("value_labels"):
                texts += [label(_number(v)) for s in spec["series"] for v in s["values"]]
    return set(re.findall(r"(?<![\d.])-?\d+(?:\.\d+)?", " ".join(texts).replace("\u2212", "-")))


def describe_long(spec: dict[str, Any]) -> str:
    """What a solver needs to read the figure: every plotted value."""
    if spec["kind"] == "function-graph":
        return bc_figures.describe_long(spec)
    if spec["kind"] == "geometry":
        return geometry_long(spec)
    if spec["kind"] == "scatterplot":
        points = [f"({_label(_number(p['x']))}, {_label(_number(p['y']))})" for p in spec["points"]]
        text = f"The points are {_join(points)}."
        if "line" in spec:
            first, second = (f"({_label(x)}, {_label(y)})" for x, y in fit_points(spec))
            text += f" The dashed line passes through {first} and {second}."
        return text
    lines = []
    for series in spec["series"]:
        pairs = [
            f"{c}: {_label(_number(v))}"
            for c, v in zip(spec["categories"], series["values"], strict=True)
        ]
        lines.append(f"{series['label']} by {spec['x_label'].lower()}: {'; '.join(pairs)}.")
    return " ".join(lines)


def input_map(spec: dict[str, Any]) -> dict[str, str]:
    """The strings of a data-display spec that carry numbers or words a student reads, by label, for
    the `bindings` of an item: the title and axis texts, the categories and every series' values as
    one comma-joined input each, the points of a scatterplot and its line."""
    if spec["kind"] == "geometry":
        return geometry_inputs(spec)
    out = {"title": spec["title"], "x_label": spec["x_label"], "y_label": spec["y_label"]}
    if spec["kind"] == "scatterplot":
        out["points.x"] = ", ".join(str(p["x"]) for p in spec["points"])
        out["points.y"] = ", ".join(str(p["y"]) for p in spec["points"])
        if "line" in spec:
            out["line.slope"] = str(spec["line"]["slope"])
            out["line.intercept"] = str(spec["line"]["intercept"])
        return out
    out["categories"] = ", ".join(str(c) for c in spec["categories"])
    for series in spec["series"]:
        out[f"series.{series['id']}.label"] = series["label"]
        out[f"series.{series['id']}.values"] = ", ".join(str(v) for v in series["values"])
    return out


# -- geometry ------------------------------------------------------------------------------------

GEOMETRY_PAD = {"left": 44, "right": 44, "top": 48, "bottom": 40}
ARC_RADIUS = 20.0
RIGHT_MARK = 11.0
LABEL_OFFSET = 14.0
CHAR_WIDTH = 8.4  # a 14 px label, to size the box the overlap rule keeps clear
NOT_TO_SCALE = "Not drawn to scale."
GEOMETRY_TOLERANCE = 0.02  # pixels between a drawn mark and the spec's position
PLAIN_NUMBER = re.compile(r"^-?\d+(?:\.\d+)?$")


def _point_map(spec: dict[str, Any]) -> dict[str, tuple[Fraction, Fraction]]:
    return {p["id"]: (_number(p["x"]), _number(p["y"])) for p in spec["points"]}


def _plain(text: str) -> Fraction | None:
    """The number a label states when it is only a number, else None."""
    return Fraction(text) if PLAIN_NUMBER.match(text) else None


def _angle_of(spec: dict[str, Any], angle: dict[str, Any]) -> float:
    """The drawn measure of an angle, in degrees."""
    pts = _point_map(spec)
    (vx, vy) = pts[angle["at"]]
    (ax, ay), (bx, by) = pts[angle["from"]], pts[angle["to"]]
    first = math.atan2(float(ay - vy), float(ax - vx))
    second = math.atan2(float(by - vy), float(bx - vx))
    turn = abs(math.degrees(first - second)) % 360
    return min(turn, 360 - turn)


def _ray_is_drawn(
    pts: dict[str, tuple[Fraction, Fraction]], spec: dict[str, Any], vertex: str, target: str
) -> bool:
    """Whether some segment of the figure runs from `vertex` toward `target` along the arm."""
    (vx, vy), (tx, ty) = pts[vertex], pts[target]
    dx, dy = tx - vx, ty - vy
    for seg in spec.get("segments", []):
        if seg["from"] not in pts or seg["to"] not in pts:
            continue  # reported where it is named
        ends = [pts[seg["from"]], pts[seg["to"]]]
        if any((x - vx) * dy - (y - vy) * dx != 0 for x, y in ends):
            continue  # the segment is not on the arm's line
        if any((x - vx) * dx + (y - vy) * dy > 0 for x, y in ends):
            return True
    return False


def geometry_problems(spec: dict[str, Any]) -> list[str]:
    """Why a geometry spec cannot be drawn faithfully (empty when it can): unknown or repeated
    names, a zero-length segment, an angle with an arm that is not drawn, a right angle whose arms
    are not perpendicular or that carries a label, a numeric label (with or without the degree
    sign) that is not the measure it sits on in a to-scale figure, two labels bound to one address
    and two labels that overprint."""
    found: list[str] = []
    scale = spec.get("scale", 32)
    if not isinstance(scale, int) or isinstance(scale, bool) or not 16 <= scale <= 60:
        found.append("scale: geometry needs an integer from 16 to 60")
    ids = [p["id"] for p in spec["points"]]
    if len(set(ids)) != len(ids):
        return ["points: a repeated id"]  # nothing below can name a point
    known = set(ids)
    pts = _point_map(spec)
    labelled = [p["id"] for p in spec["points"] if "label" in p]
    if len(set(labelled)) and len({p["label"] for p in spec["points"] if "label" in p}) != len(
        labelled
    ):
        found.append("points: a repeated label")
    to_scale = spec.get("to_scale", True)
    seen: set[frozenset[str]] = set()
    addresses: list[str] = []
    for index, seg in enumerate(spec.get("segments", [])):
        name = f"segments[{index}]"
        if seg["from"] not in known or seg["to"] not in known:
            found.append(f"{name}: names a point that is not in `points`")
            continue
        ends = frozenset((seg["from"], seg["to"]))
        if len(ends) < 2 or pts[seg["from"]] == pts[seg["to"]]:
            found.append(f"{name}: a segment of no length")
            continue
        if ends in seen:
            found.append(f"{name}: a repeated segment")
        seen.add(ends)
        if "label" in seg:
            addresses.append(f"segments.{seg['from']}{seg['to']}.label".lower())
        value = _plain(str(seg.get("label", "")))
        if to_scale and value is not None:
            (x1, y1), (x2, y2) = pts[seg["from"]], pts[seg["to"]]
            if abs(math.hypot(float(x2 - x1), float(y2 - y1)) - float(value)) > 0.01:
                found.append(f"{name}: labelled {value} and drawn to another length")
    for index, angle in enumerate(spec.get("angles", [])):
        name = f"angles[{index}]"
        names = (angle["at"], angle["from"], angle["to"])
        if not set(names) <= known or len(set(names)) < 3:
            found.append(f"{name}: needs three different points of `points`")
            continue
        (vx, vy) = pts[angle["at"]]
        (ax, ay), (bx, by) = pts[angle["from"]], pts[angle["to"]]
        dot = (ax - vx) * (bx - vx) + (ay - vy) * (by - vy)
        cross = (ax - vx) * (by - vy) - (ay - vy) * (bx - vx)
        if cross == 0:
            found.append(f"{name}: the arms lie on one line")
        for arm in (angle["from"], angle["to"]):
            if not _ray_is_drawn(pts, spec, angle["at"], arm):
                found.append(f"{name}: the arm from {angle['at']} toward {arm} is not drawn")
        if angle.get("right") and dot != 0:
            found.append(f"{name}: marked as a right angle and not perpendicular")
        if angle.get("right") and "label" in angle:
            found.append(f"{name}: a right-angle mark carries no label")
        text = str(angle.get("label", ""))
        digits = text.strip().removesuffix("°").strip()  # "90 °" and "90° " state 90 too
        if to_scale and _plain(digits) is not None and cross != 0:
            if abs(_angle_of(spec, angle) - float(_number(digits))) > 0.6:
                found.append(f"{name}: labelled {text} and drawn to another measure")
        if "label" in angle:
            addresses.append(f"angles.{angle['from']}{angle['at']}{angle['to']}.label".lower())
    for index, circle in enumerate(spec.get("circles", [])):
        name = f"circles[{index}]"
        if circle["center"] not in known:
            found.append(f"{name}: names a point that is not in `points`")
        if _number(circle["radius"]) <= 0:
            found.append(f"{name}: needs a positive radius")
        value = _plain(str(circle.get("label", "")))
        if to_scale and value is not None and value != _number(circle["radius"]):
            found.append(f"{name}: labelled {value} and drawn to another radius")
        if "label" in circle:
            addresses.append(f"circles.{circle['center']}.label".lower())
    for address in sorted({a for a in addresses if addresses.count(a) > 1}):
        found.append(f"two labels share the binding address {address}")
    if not spec.get("segments") and not spec.get("circles"):
        found.append("a geometry figure needs a segment or a circle")
    if not found:
        found += _overlaps(spec)
    return found


class _Plane:
    """The map from a geometry spec's coordinates to pixels."""

    def __init__(self, spec: dict[str, Any]) -> None:
        self.scale = float(spec.get("scale", 24))
        xs: list[float] = []
        ys: list[float] = []
        pts = _point_map(spec)
        for x, y in pts.values():
            xs.append(float(x))
            ys.append(float(y))
        for circle in spec.get("circles", []):
            cx, cy = pts[circle["center"]]
            r = float(_number(circle["radius"]))
            xs += [float(cx) - r, float(cx) + r]
            ys += [float(cy) - r, float(cy) + r]
        self.xmin, self.xmax = min(xs), max(xs)
        self.ymin, self.ymax = min(ys), max(ys)
        self.left, self.top = GEOMETRY_PAD["left"], GEOMETRY_PAD["top"]
        self.width = (self.xmax - self.xmin) * self.scale
        self.height = (self.ymax - self.ymin) * self.scale
        extra = 18 if spec.get("to_scale", True) is False else 0
        self.total_width = self.left + self.width + GEOMETRY_PAD["right"]
        self.total_height = self.top + self.height + GEOMETRY_PAD["bottom"] + extra
        self.centroid = (
            sum(float(x) for x, _ in pts.values()) / len(pts),
            sum(float(y) for _, y in pts.values()) / len(pts),
        )

    def px(self, x: float) -> float:
        return self.left + (x - self.xmin) * self.scale

    def py(self, y: float) -> float:
        return self.top + (self.ymax - y) * self.scale

    def at(self, point: tuple[Fraction, Fraction]) -> tuple[float, float]:
        return self.px(float(point[0])), self.py(float(point[1]))


def _unit(dx: float, dy: float) -> tuple[float, float]:
    length = math.hypot(dx, dy) or 1.0
    return dx / length, dy / length


def _segment_label_at(
    plane: _Plane, spec: dict[str, Any], seg: dict[str, Any]
) -> tuple[float, float]:
    """Where a segment's label stands: beside its midpoint, away from the figure's centre (or on
    the `side` of the direction from `from` to `to` the spec names)."""
    pts = _point_map(spec)
    (x1, y1), (x2, y2) = pts[seg["from"]], pts[seg["to"]]
    mx, my = float(x1 + x2) / 2, float(y1 + y2) / 2
    nx, ny = _unit(-float(y2 - y1), float(x2 - x1))  # the left normal, in plane coordinates
    side = seg.get("side")
    if side is None:
        away = (mx - plane.centroid[0]) * nx + (my - plane.centroid[1]) * ny
        side = "left" if away >= 0 else "right"
    sign = 1 if side == "left" else -1
    return plane.px(mx) + sign * nx * LABEL_OFFSET, plane.py(my) - sign * ny * LABEL_OFFSET + 4


def _arms(
    plane: _Plane, spec: dict[str, Any], angle: dict[str, Any]
) -> tuple[tuple[float, float], tuple[float, float], tuple[float, float]]:
    pts = _point_map(spec)
    vx, vy = plane.at(pts[angle["at"]])
    ax, ay = plane.at(pts[angle["from"]])
    bx, by = plane.at(pts[angle["to"]])
    return (vx, vy), _unit(ax - vx, ay - vy), _unit(bx - vx, by - vy)


def _exact(value: float) -> str:
    """A frame coordinate to six places: the frame is the key to read the drawing back, so it must
    not lose the position of the origin."""
    return f"{value:.6f}".rstrip("0").rstrip(".") if value != int(value) else str(int(value))


def _sweep(u: tuple[float, float], w_: tuple[float, float]) -> int:
    return 1 if u[0] * w_[1] - u[1] * w_[0] > 0 else 0


def _radius_ray(spec: dict[str, Any], circle: dict[str, Any]) -> tuple[float, float]:
    """The unit direction, in plane coordinates, of the radius a labelled circle draws."""
    turn = math.radians(float(_number(circle.get("radius_angle", 0))))
    return math.cos(turn), math.sin(turn)


def _box(x: float, y: float, text: str) -> tuple[float, float, float, float]:
    """The box a 14 px label occupies: left, top, right, bottom (the text is centred on x)."""
    half = len(text) * CHAR_WIDTH / 2
    return x - half, y - 12, x + half, y + 4


def _crosses(box: tuple[float, float, float, float], line: tuple[float, ...]) -> bool:
    """Whether a drawn line passes through a box (Liang-Barsky clipping)."""
    left, top, right, bottom = box
    x1, y1, x2, y2 = line
    low, high = 0.0, 1.0
    for p, q in (
        (x1 - x2, x1 - left),
        (x2 - x1, right - x1),
        (y1 - y2, y1 - top),
        (y2 - y1, bottom - y1),
    ):
        if p == 0:
            if q < 0:
                return False
        else:
            t = q / p
            if p < 0:
                low = max(low, t)
            else:
                high = min(high, t)
    return low <= high


def _obstacles(plane: _Plane, spec: dict[str, Any]) -> tuple[list[tuple[Any, ...]], list[Any]]:
    """The drawn lines (segments, and the radius a labelled circle draws, tagged by its centre) and
    the vertex dots a label must keep clear of, in pixels."""
    pts = _point_map(spec)
    lines: list[tuple[Any, ...]] = []
    for seg in spec.get("segments", []):
        (x1, y1), (x2, y2) = plane.at(pts[seg["from"]]), plane.at(pts[seg["to"]])
        lines.append((x1, y1, x2, y2, None))
    for circle in spec.get("circles", []):
        if "label" in circle:
            cx, cy = plane.at(pts[circle["center"]])
            rx, ry = _radius_ray(spec, circle)
            reach = float(_number(circle["radius"])) * plane.scale
            lines.append((cx, cy, cx + rx * reach, cy - ry * reach, circle["center"]))
    dots = [plane.at(pts[p["id"]]) for p in spec["points"] if "label" in p]
    return lines, dots


def _clear(
    box: tuple[float, float, float, float],
    lines: list[tuple[Any, ...]],
    dots: list[Any],
    own: Any = None,
) -> bool:
    left, top, right, bottom = box
    if any(left < x + 4 and x - 4 < right and top < y + 4 and y - 4 < bottom for x, y in dots):
        return False
    return not any(line[4] is None or line[4] != own for line in lines if _crosses(box, line[:4]))


def _point_label_at(
    plane: _Plane, spec: dict[str, Any], point: dict[str, Any], lines: list[Any], dots: list[Any]
) -> tuple[float, float]:
    """Where a point's name stands: away from the figure's centre when that is clear of every line
    and dot, else in the nearest of sixteen directions that is (up when the point is the centre)."""
    x, y = plane.at(_point_map(spec)[point["id"]])
    away = (x - plane.px(plane.centroid[0]), y - plane.py(plane.centroid[1]))
    first = math.atan2(away[1], away[0]) if math.hypot(*away) > 1e-9 else -math.pi / 2
    tries = [0.0]
    for k in range(1, 9):
        tries += [k * math.pi / 8, -k * math.pi / 8]
    for turn in tries:
        dx, dy = math.cos(first + turn), math.sin(first + turn)
        at = (x + dx * LABEL_OFFSET, y + dy * LABEL_OFFSET + 5)
        if _clear(_box(at[0], at[1], str(point["label"])), lines, dots):
            return at
    dx, dy = math.cos(first), math.sin(first)
    return x + dx * LABEL_OFFSET, y + dy * LABEL_OFFSET + 5


def _labels(plane: _Plane, spec: dict[str, Any]) -> list[dict[str, Any]]:
    """Every text the figure prints, with the names that tie it to the spec and where it stands.
    The one place that places a label: the renderer, the overlap rule and the read-back use it."""
    pts = _point_map(spec)
    lines, dots = _obstacles(plane, spec)
    out: list[dict[str, Any]] = []
    for point in spec["points"]:
        if "label" not in point:
            continue
        x, y = _point_label_at(plane, spec, point, lines, dots)
        out.append(
            {
                "class": "point-label",
                "data": {"data-id": point["id"]},
                "x": x,
                "y": y,
                "text": str(point["label"]),
            }
        )
    for seg in spec.get("segments", []):
        if "label" in seg:
            x, y = _segment_label_at(plane, spec, seg)
            out.append(
                {
                    "class": "segment-label",
                    "data": {"data-from": seg["from"], "data-to": seg["to"]},
                    "x": x,
                    "y": y,
                    "text": str(seg["label"]),
                }
            )
    for angle in spec.get("angles", []):
        if "label" in angle:
            (vx, vy), u, w_ = _arms(plane, spec, angle)
            bx, by = _unit(u[0] + w_[0], u[1] + w_[1])
            reach = ARC_RADIUS + 16
            out.append(
                {
                    "class": "angle-label",
                    "data": {
                        "data-at": angle["at"],
                        "data-from": angle["from"],
                        "data-to": angle["to"],
                    },
                    "x": vx + bx * reach,
                    "y": vy + by * reach + 5,
                    "text": str(angle["label"]),
                }
            )
    for circle in spec.get("circles", []):
        if "label" in circle:
            (cx, cy), (rx, ry) = pts[circle["center"]], _radius_ray(spec, circle)
            radius = float(_number(circle["radius"]))
            mx, my = float(cx) + rx * radius / 2, float(cy) + ry * radius / 2
            out.append(
                {
                    "class": "circle-label",
                    "data": {"data-center": circle["center"]},
                    "x": plane.px(mx) - ry * LABEL_OFFSET,
                    "y": plane.py(my) - rx * LABEL_OFFSET + 4,
                    "text": str(circle["label"]),
                }
            )
    return out


def _overlaps(spec: dict[str, Any]) -> list[str]:
    """Labels whose boxes overprint one another, and a point or radius label that stands on a drawn
    line or a vertex dot, so that a student cannot read it."""
    plane = _Plane(spec)
    labels = _labels(plane, spec)
    lines, dots = _obstacles(plane, spec)
    boxes = [(label, _box(label["x"], label["y"], label["text"])) for label in labels]
    found = []
    for i, (one, (l1, t1, r1, b1)) in enumerate(boxes):
        for two, (l2, t2, r2, b2) in boxes[i + 1 :]:
            if l1 < r2 and l2 < r1 and t1 < b2 and t2 < b1:
                found.append(f"labels {one['text']!r} and {two['text']!r} overprint")
    for label, box in boxes:
        if label["class"] in ("point-label", "circle-label"):
            own = label["data"].get("data-center")
            if not _clear(box, lines, dots, own):
                found.append(f"label {label['text']!r} stands on a line or a vertex")
    return found


def render_geometry(spec: dict[str, Any]) -> str:
    """The SVG text of a geometry spec."""
    problems = geometry_problems(spec)
    if problems:
        raise FigureError("\n".join(problems))
    plane = _Plane(spec)
    pts = _point_map(spec)
    w, h = _text(plane.total_width), _text(plane.total_height)
    out: list[str] = []
    add = out.append
    add(
        f'<svg xmlns="{SVG_NS}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
        'font-family="sans-serif" font-size="14">'
    )
    add(f"<title>{_escape(spec['title'])}</title>")
    add(f'<rect width="{w}" height="{h}" fill="#ffffff"/>')
    add(
        f'<g id="frame" data-kind="geometry" data-left="{_text(plane.left)}" '
        f'data-top="{_text(plane.top)}" data-scale="{_text(plane.scale)}" '
        f'data-xmin="{_exact(plane.xmin)}" data-ymax="{_exact(plane.ymax)}">'
    )
    add(
        f'<text class="title" x="12" y="22" font-weight="bold" '
        f'fill="{INK}">{_escape(spec["title"])}</text>'
    )
    add(f'<g class="shapes" stroke="{INK}" stroke-width="1.8" fill="none">')
    for circle in spec.get("circles", []):
        cx, cy = plane.at(pts[circle["center"]])
        radius = float(_number(circle["radius"]))
        add(
            f'<circle class="round" data-center="{circle["center"]}" cx="{_text(cx)}" '
            f'cy="{_text(cy)}" r="{_text(radius * plane.scale)}"/>'
        )
        if "label" in circle:
            rx, ry = _radius_ray(spec, circle)
            add(
                f'<line class="radius" data-center="{circle["center"]}" x1="{_text(cx)}" '
                f'y1="{_text(cy)}" x2="{_text(cx + rx * radius * plane.scale)}" '
                f'y2="{_text(cy - ry * radius * plane.scale)}"/>'
            )
    for seg in spec.get("segments", []):
        (x1, y1), (x2, y2) = plane.at(pts[seg["from"]]), plane.at(pts[seg["to"]])
        dash = ' stroke-dasharray="6 4"' if seg.get("style") == "dashed" else ""
        add(
            f'<line class="segment" data-from="{seg["from"]}" data-to="{seg["to"]}" '
            f'x1="{_text(x1)}" y1="{_text(y1)}" x2="{_text(x2)}" y2="{_text(y2)}"{dash}/>'
        )
    for angle in spec.get("angles", []):
        (vx, vy), u, w_ = _arms(plane, spec, angle)
        names = f'data-at="{angle["at"]}" data-from="{angle["from"]}" data-to="{angle["to"]}"'
        if angle.get("right"):
            points = " ".join(f"{_text(x)},{_text(y)}" for x, y in _square(vx, vy, u, w_))
            add(f'<polyline class="right-angle" {names} points="{points}"/>')
        else:
            start = (vx + ARC_RADIUS * u[0], vy + ARC_RADIUS * u[1])
            end = (vx + ARC_RADIUS * w_[0], vy + ARC_RADIUS * w_[1])
            add(
                f'<path class="angle-arc" {names} d="M {_text(start[0])} {_text(start[1])} '
                f"A {_text(ARC_RADIUS)} {_text(ARC_RADIUS)} 0 0 {_sweep(u, w_)} "
                f'{_text(end[0])} {_text(end[1])}"/>'
            )
    add("</g>")
    add(f'<g class="labels" fill="{INK}" text-anchor="middle">')
    for point in spec["points"]:
        if "label" in point:
            x, y = plane.at(pts[point["id"]])
            add(
                f'<circle class="vertex" data-id="{point["id"]}" cx="{_text(x)}" cy="{_text(y)}" '
                'r="3"/>'
            )
    for label in _labels(plane, spec):
        data = " ".join(f'{key}="{value}"' for key, value in label["data"].items())
        add(
            f'<text class="{label["class"]}" {data} x="{_text(label["x"])}" '
            f'y="{_text(label["y"])}">{_escape(label["text"])}</text>'
        )
    add("</g>")
    if spec.get("to_scale", True) is False:
        add(
            f'<text class="note" x="12" y="{_text(plane.total_height - 10)}" fill="{INK}" '
            f'font-style="italic">{NOT_TO_SCALE}</text>'
        )
    add("</g>")
    add("</svg>")
    return "\n".join(out) + "\n"


def _square(
    vx: float, vy: float, u: tuple[float, float], w_: tuple[float, float]
) -> list[tuple[float, float]]:
    """The three corners of the right-angle mark that is not the vertex."""
    p1 = (vx + RIGHT_MARK * u[0], vy + RIGHT_MARK * u[1])
    return [
        p1,
        (p1[0] + RIGHT_MARK * w_[0], p1[1] + RIGHT_MARK * w_[1]),
        (vx + RIGHT_MARK * w_[0], vy + RIGHT_MARK * w_[1]),
    ]


def _near(a: float, b: float, tolerance: float = GEOMETRY_TOLERANCE) -> bool:
    return abs(a - b) <= tolerance


def _frame_numbers(a: dict[str, str]) -> tuple[float, ...] | None:
    """The five numbers of the frame, or None when one is missing, not a number or out of range."""
    try:
        mapped = tuple(
            float(a[name])
            for name in ("data-left", "data-top", "data-scale", "data-xmin", "data-ymax")
        )
    except (KeyError, ValueError):
        return None
    if not all(math.isfinite(n) for n in mapped) or mapped[2] <= 0:
        return None
    return mapped


def check_geometry(spec: dict[str, Any], root: ET.Element, frame_node: ET.Element) -> list[str]:
    """Read the SVG, not the spec: vertices, segment ends, circles, radii, angle marks (their
    arms, radius and sweep), every label (text, names and position) and the scale note are where
    and what the spec says, and the frame states the spec's own map."""
    found: list[str] = []
    try:
        plane = _Plane(spec)
    except (KeyError, ValueError):
        return ["the spec has no points to draw"]
    pts = _point_map(spec)
    mapped = _frame_numbers(frame_node.attrib)
    if mapped is None:
        return [
            "the frame's map from coordinates to pixels is missing, not a number or not positive"
        ]
    wanted_map = (plane.left, plane.top, plane.scale, plane.xmin, plane.ymax)
    if frame_node.attrib.get("data-kind") != "geometry" or not all(
        _near(m, w, 1e-4 if i >= 3 else GEOMETRY_TOLERANCE)
        for i, (m, w) in enumerate(zip(mapped, wanted_map, strict=True))
    ):
        found.append("the frame does not state the spec's map from coordinates to pixels")
    left, top, scale, xmin, ymax = mapped

    def at(element: ET.Element, x: str, y: str) -> tuple[float, float]:
        return (
            xmin + (float(element.attrib[x]) - left) / scale,
            ymax - (float(element.attrib[y]) - top) / scale,
        )

    def where(name: str) -> tuple[float, float]:
        return (float(pts[name][0]), float(pts[name][1]))

    def same(drawn: tuple[float, float], name: str) -> bool:
        wanted = where(name)
        return abs(drawn[0] - wanted[0]) <= GEOMETRY_TOLERANCE / scale and (
            abs(drawn[1] - wanted[1]) <= GEOMETRY_TOLERANCE / scale
        )

    labelled = [p for p in spec["points"] if "label" in p]
    vertices = _classes(root, "vertex")
    if len(vertices) != len(labelled):
        found.append(f"{len(vertices)} vertices drawn, {len(labelled)} labelled in the spec")
    for vertex in vertices:
        name = vertex.attrib.get("data-id", "")
        if name not in pts or not same(at(vertex, "cx", "cy"), name):
            found.append(f"vertex {name} is not drawn at its point")
    segments = _classes(root, "segment")
    wanted_segments = spec.get("segments", [])
    if len(segments) != len(wanted_segments):
        found.append(f"{len(segments)} segments drawn, {len(wanted_segments)} in the spec")
    for drawn, seg in zip(segments, wanted_segments, strict=False):
        ends = (drawn.attrib.get("data-from"), drawn.attrib.get("data-to"))
        if ends != (seg["from"], seg["to"]):
            found.append(f"a segment joins {ends}, the spec says {(seg['from'], seg['to'])}")
        elif not (
            same(at(drawn, "x1", "y1"), seg["from"]) and same(at(drawn, "x2", "y2"), seg["to"])
        ):
            found.append(f"segment {seg['from']}{seg['to']} is not drawn between its points")
        if ("stroke-dasharray" in drawn.attrib) != (seg.get("style") == "dashed"):
            found.append(
                f"segment {seg['from']}{seg['to']} is dashed exactly when the spec says so"
            )
    circles = _classes(root, "round")
    wanted_circles = spec.get("circles", [])
    if len(circles) != len(wanted_circles):
        found.append(f"{len(circles)} circles drawn, {len(wanted_circles)} in the spec")
    for drawn, circle in zip(circles, wanted_circles, strict=False):
        radius = float(drawn.attrib["r"]) / scale
        if (
            drawn.attrib.get("data-center") != circle["center"]
            or not same(at(drawn, "cx", "cy"), circle["center"])
            or not _near(radius, float(_number(circle["radius"])), GEOMETRY_TOLERANCE / scale)
        ):
            found.append(f"the circle at {circle['center']} is not drawn to its centre and radius")
    radii = _classes(root, "radius")
    labelled_circles = [c for c in wanted_circles if "label" in c]
    if len(radii) != len(labelled_circles):
        found.append(f"{len(radii)} radii drawn, {len(labelled_circles)} labelled in the spec")
    for drawn, circle in zip(radii, labelled_circles, strict=False):
        rx, ry = _radius_ray(spec, circle)
        cx, cy = where(circle["center"])
        radius = float(_number(circle["radius"]))
        end = at(drawn, "x2", "y2")
        if (
            drawn.attrib.get("data-center") != circle["center"]
            or not same(at(drawn, "x1", "y1"), circle["center"])
            or not _near(end[0], cx + rx * radius, GEOMETRY_TOLERANCE / scale)
            or not _near(end[1], cy + ry * radius, GEOMETRY_TOLERANCE / scale)
        ):
            found.append(
                f"the radius of the circle at {circle['center']} is not drawn as specified"
            )
    marks = [e for e in root.iter() if e.attrib.get("class") in ("right-angle", "angle-arc")]
    wanted_angles = spec.get("angles", [])
    if len(marks) != len(wanted_angles):
        found.append(f"{len(marks)} angle marks drawn, {len(wanted_angles)} in the spec")
    for drawn, angle in zip(marks, wanted_angles, strict=False):
        want_class = "right-angle" if angle.get("right") else "angle-arc"
        if drawn.attrib.get("class") != want_class:
            found.append(f"angle at {angle['at']} is drawn as a {drawn.attrib.get('class')}")
            continue
        names = (angle["at"], angle["from"], angle["to"])
        if tuple(drawn.attrib.get(k) for k in ("data-at", "data-from", "data-to")) != names:
            found.append(f"the angle mark at {angle['at']} names other points than the spec")
        (vx, vy), u, w_ = _arms(plane, spec, angle)
        if drawn.attrib["class"] == "right-angle":
            wanted_points = _square(vx, vy, u, w_)
            have = [tuple(float(n) for n in p.split(",")) for p in drawn.attrib["points"].split()]
        else:
            numbers = [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", drawn.attrib["d"])]
            wanted_points = [
                (vx + ARC_RADIUS * u[0], vy + ARC_RADIUS * u[1]),
                (vx + ARC_RADIUS * w_[0], vy + ARC_RADIUS * w_[1]),
            ]
            if len(numbers) != 9 or numbers[2:7] != [ARC_RADIUS, ARC_RADIUS, 0, 0, _sweep(u, w_)]:
                found.append(f"the arc at {angle['at']} has another radius or sweep than the spec")
                continue
            have = [(numbers[0], numbers[1]), (numbers[7], numbers[8])]
        if len(have) != len(wanted_points) or not all(
            _near(h[0], w[0]) and _near(h[1], w[1])
            for h, w in zip(have, wanted_points, strict=True)
        ):
            found.append(f"the angle mark at {angle['at']} is not drawn between its arms")
    wanted_labels = _labels(plane, spec)
    for klass in ("point-label", "segment-label", "angle-label", "circle-label"):
        drawn_labels = _classes(root, klass)
        wanted = [label for label in wanted_labels if label["class"] == klass]
        if len(drawn_labels) != len(wanted):
            found.append(f"{len(drawn_labels)} {klass}s drawn, {len(wanted)} in the spec")
        for drawn, label in zip(drawn_labels, wanted, strict=False):
            printed = "".join(drawn.itertext())
            have_data = {k: v for k, v in drawn.attrib.items() if k.startswith("data-")}
            try:
                standing = (float(drawn.attrib["x"]), float(drawn.attrib["y"]))
            except (KeyError, ValueError):
                standing = (math.nan, math.nan)
            if printed != label["text"] or have_data != label["data"]:
                found.append(f"a {klass} reads {printed!r}, the spec says {label['text']!r}")
            elif not (_near(standing[0], label["x"]) and _near(standing[1], label["y"])):
                found.append(f"the {klass} {label['text']!r} does not stand where it belongs")
    notes = _classes(root, "note")
    if (spec.get("to_scale", True) is False) != bool(notes):
        found.append(f"the note {NOT_TO_SCALE!r} is drawn exactly when the spec says so")
    elif notes and "".join(notes[0].itertext()) != NOT_TO_SCALE:
        found.append(f"the note does not read {NOT_TO_SCALE!r}")
    return found


def geometry_texts(spec: dict[str, Any]) -> list[str]:
    """Every text a geometry figure prints: its title, the names of its points and the labels."""
    texts = [str(spec["title"])]
    texts += [str(p["label"]) for p in spec["points"] if "label" in p]
    for key in ("segments", "angles", "circles"):
        texts += [str(item["label"]) for item in spec.get(key, []) if "label" in item]
    return texts


def _named(spec: dict[str, Any], name: str) -> str:
    """The label a figure prints for a point: the only name a reader can find it by."""
    for point in spec["points"]:
        if point["id"] == name and "label" in point:
            return str(point["label"])
    raise FigureError(
        f"points: {name} has no label, so a description cannot name it; give it a label, or write "
        "the figure's long_description yourself, naming each line and angle by what is drawn on it"
    )


def geometry_alt(spec: dict[str, Any]) -> str:
    """What the figure is, never what it answers."""
    parts = [f"Diagram: {spec['title']}."]
    counts = []
    for key, noun in (("segments", "segment"), ("angles", "marked angle"), ("circles", "circle")):
        count = len(spec.get(key, []))
        if count:
            counts.append(f"{count} {noun}{'' if count == 1 else 's'}")
    labelled = len([p for p in spec["points"] if "label" in p])
    if labelled:
        counts.insert(0, f"{labelled} labelled point{'' if labelled == 1 else 's'}")
    parts.append(f"It shows {_join(counts)}.")
    if spec.get("to_scale", True) is False:
        parts.append("It is not drawn to scale.")
    return " ".join(parts)


def _outline(spec: dict[str, Any]) -> tuple[list[str], list[str]] | None:
    """The points of the figure in order round its boundary when its segments form one closed
    polygon through every point, with the points where it turns inward; None for another figure."""
    points = [p["id"] for p in spec["points"]]
    segments = spec.get("segments", [])
    if len(points) < 3 or len(segments) != len(points):
        return None
    ring: dict[str, list[str]] = {p: [] for p in points}
    for seg in segments:
        ring[seg["from"]].append(seg["to"])
        ring[seg["to"]].append(seg["from"])
    if any(len(near) != 2 for near in ring.values()):
        return None
    order = [points[0]]
    while len(order) < len(points):
        nxt = [n for n in ring[order[-1]] if n not in order[-2:]]
        if not nxt or nxt[0] in order:
            return None
        order.append(nxt[0])
    if points[0] not in ring[order[-1]]:
        return None
    pts = _point_map(spec)
    turns = []
    for i, name in enumerate(order):
        (px, py), (x, y), (nx, ny) = (
            pts[order[i - 1]],
            pts[name],
            pts[order[(i + 1) % len(order)]],
        )
        turns.append((x - px) * (ny - y) - (y - py) * (nx - x))
    area = sum(
        pts[order[i]][0] * pts[order[(i + 1) % len(order)]][1]
        - pts[order[(i + 1) % len(order)]][0] * pts[order[i]][1]
        for i in range(len(order))
    )
    inward = [name for name, turn in zip(order, turns, strict=True) if turn * area < 0]
    return order, inward


def geometry_long(spec: dict[str, Any]) -> str:
    """Every labelled length, angle and radius and every right angle the figure marks, by the names
    of its points; never a value worked out from them."""
    name = lambda ident: _named(spec, ident)  # noqa: E731
    lines = []
    names = [str(p["label"]) for p in spec["points"] if "label" in p]
    if names:
        lines.append(f"The labelled points are {_join(names)}.")
    outline = _outline(spec)
    if outline:
        ring = "".join(name(i) for i in outline[0])
        lines.append(f"The segments form the closed outline {ring}.")
        if outline[1]:
            corners = _join([name(i) for i in outline[1]])
            lines.append(f"The outline turns inward at {corners}.")
    for seg in spec.get("segments", []):
        text = f"Segment {name(seg['from'])}{name(seg['to'])}"
        text += f" is labelled {seg['label']}" if "label" in seg else " has no label"
        text += ", drawn dashed." if seg.get("style") == "dashed" else "."
        lines.append(text)
    for angle in spec.get("angles", []):
        arms = f"{name(angle['from'])}{name(angle['at'])}{name(angle['to'])}"
        if angle.get("right"):
            text = f"Angle {arms} is marked as a right angle."
        elif "label" in angle:
            text = f"Angle {arms} is labelled {angle['label']}."
        else:
            text = f"Angle {arms} is marked with an arc."
        lines.append(text)
    for circle in spec.get("circles", []):
        text = f"A circle has its center at {name(circle['center'])}."
        if "label" in circle:
            center = name(circle["center"])
            text += f" A radius drawn from {center} to the circle is labelled {circle['label']}."
        lines.append(text)
    if spec.get("to_scale", True) is False:
        lines.append("The figure is not drawn to scale.")
    return " ".join(lines)


def geometry_inputs(spec: dict[str, Any]) -> dict[str, str]:
    """The labels a student reads, by address, for the `bindings` of an item: the title, each
    segment label (`segments.ab.label`), angle label (`angles.abc.label`, vertex in the middle)
    and circle label (`circles.o.label`). The addresses are lower case, as an item's `at` is."""
    out = {"title": spec["title"]}
    for seg in spec.get("segments", []):
        if "label" in seg:
            out[f"segments.{seg['from']}{seg['to']}.label".lower()] = str(seg["label"])
    for angle in spec.get("angles", []):
        if "label" in angle:
            out[f"angles.{angle['from']}{angle['at']}{angle['to']}.label".lower()] = str(
                angle["label"]
            )
    for circle in spec.get("circles", []):
        if "label" in circle:
            out[f"circles.{circle['center']}.label".lower()] = str(circle["label"])
    return out


# -- files --------------------------------------------------------------------------------------


def check_files(spec_path: Path, svg_path: Path) -> list[str]:
    """A committed figure: a valid spec, an SVG equal to a fresh render, drawn to its values."""
    try:
        spec = load_spec(spec_path)
    except FigureError as error:
        return [f"{spec_path}: {line}" for line in str(error).splitlines()]
    try:
        have = svg_path.read_text(encoding="utf-8")
    except OSError as error:
        return [f"{svg_path}: cannot read: {error.strerror or error}"]
    found = [f"{svg_path}: {line}" for line in check_svg(spec, have)]
    if have != render(spec):
        found.append(f"{svg_path}: differs from a fresh render of {spec_path}; render it again")
    return found


def render_file(spec_path: Path, svg_path: Path) -> None:
    svg_path.write_text(render(load_spec(spec_path)), encoding="utf-8", newline="\n")


def figure_input_map(spec: dict[str, Any]) -> dict[str, str]:
    """The figure inputs of any SAT figure spec: a data display names its own (`input_map`), a
    coordinate graph is the Calculus BC `function-graph` and keeps its map."""
    if spec.get("kind") in SAT_KINDS:
        return input_map(spec)
    return bc_items.figure_input_map(spec)
