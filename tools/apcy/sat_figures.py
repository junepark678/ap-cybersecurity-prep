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

Geometry figures (triangles, circles, labelled points) are the one SAT figure kind not drawn yet.
They are drawn by a `geometry` kind of this module when the first geometry slot is drafted (see
docs/drafting/sat-authoring.md, decision 6); no slot of the pilot needs one.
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

SAT_KINDS = ("bar-graph", "line-graph", "scatterplot")
KINDS = ("function-graph", *SAT_KINDS)
INK = "#111111"
GRID = "#d0d0d0"
FILLS = ("#555555", "#bdbdbd")
SVG_NS = "http://www.w3.org/2000/svg"
MARGIN = {"left": 62, "right": 24, "top": 40, "bottom": 62}
CATEGORY_WIDTH = 56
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
    found: list[str] = []
    y = spec["y"]
    low, high, step = _number(y["min"]), _number(y["max"]), _number(y["step"])
    if not low < high or step <= 0 or (high - low) / step > 40 or (high - low) % step:
        # nothing below can be read against an axis that is not one (a step of 0 or less would
        # divide by it and loop over it)
        return ["y: needs min < max, a positive step and a range of whole steps (at most 40)"]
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
        add(
            f'<rect class="swatch" x="{_text(left)}" y="30" width="12" height="12" '
            f'fill="{FILLS[index]}" stroke="{INK}" stroke-width="1"/>'
        )
        add(
            f'<text class="legend" x="{_text(left + 18)}" y="40" '
            f'fill="{INK}">{_escape(series["label"])}</text>'
        )
        left += LEGEND_CHARACTER_WIDTH * len(series["label"]) + LEGEND_ENTRY_PAD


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
            add(
                f'<circle class="mark" data-series="{series["id"]}" '
                f'data-category="{_escape(str(spec["categories"][index]))}" '
                f'data-value="{_text(number)}" cx="{_text(frame.cx(index))}" '
                f'cy="{_text(frame.py(number))}" r="4" '
                f'fill="{INK if s == 0 else "#ffffff"}" stroke="{INK}" stroke-width="1.6"/>'
            )
            if spec.get("value_labels"):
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
