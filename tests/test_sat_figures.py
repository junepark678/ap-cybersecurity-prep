"""The SAT data-display figure generator: specs, drawing, the read-back check, the safety allowlist
and the accessible text."""

from __future__ import annotations

import copy
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import pytest
from apcy import sat_figures, svg_safe

FIGURES = Path("items/sat/sat-1/figures")
BAR = FIGURES / "sat-1-m1-q14.fig.yaml"
FUNCTION = FIGURES / "sat-1-m1-q02.fig.yaml"


def bar() -> dict[str, Any]:
    return copy.deepcopy(sat_figures.load_spec(BAR))


def scatter() -> dict[str, Any]:
    return {
        "schema_version": 1,
        "id": "s",
        "kind": "scatterplot",
        "title": "Height against age",
        "x_label": "Age (years)",
        "y_label": "Height (cm)",
        "x": {"min": 0, "max": 10, "step": 2},
        "y": {"min": 0, "max": 100, "step": 20},
        "scale": 24,
        "points": [{"x": 2, "y": 40}, {"x": 4, "y": 60}, {"x": 6, "y": 80}],
        "line": {"slope": 8, "intercept": 20},
    }


def line() -> dict[str, Any]:
    return {
        "schema_version": 1,
        "id": "l",
        "kind": "line-graph",
        "title": "Rainfall by month",
        "x_label": "Month",
        "y_label": "Rainfall (mm)",
        "categories": ["Jan", "Feb", "Mar"],
        "series": [{"id": "rain", "label": "Rain", "values": [10, 20, 30]}],
        "y": {"min": 0, "max": 40, "step": 10},
        "scale": 24,
    }


def two_series(kind: str, narrow: bool = False) -> dict[str, Any]:
    """Two series. The wide fixture has six categories and a long title, each wide enough for the
    legend; the narrow one has three categories and a short title, so only the legend can widen
    the frame."""
    spec = bar()
    spec.update(
        kind=kind,
        title="Fish counts" if narrow else "Average fish species counted per reef in a long survey",
        categories=["Small", "Medium", "Large"] if narrow else [1, 2, 3, 4, 5, 6],
        series=[
            {"id": "first", "label": "Protected area", "values": [8, 14, 22, 20, 18, 16]},
            {"id": "second", "label": "Open waters", "values": [6, 8, 10, 12, 12, 8]},
        ],
        y={"min": 0, "max": 24, "step": 2},
    )
    if narrow:
        for series in spec["series"]:
            series["values"] = series["values"][:3]
    return spec


def boxes(svg: str) -> dict[str, list[tuple[float, float, float, float]]]:
    """The (left, top, right, bottom) of the title, legend texts, swatches and vertical axis title,
    with text widths taken at 7.4 pixels a character (the bold title) or 7 (the rest)."""
    root = ET.fromstring(svg)
    ns = "{http://www.w3.org/2000/svg}"
    out: dict[str, list[tuple[float, float, float, float]]] = {}
    for node in root.iter():
        name = node.tag.removeprefix(ns)
        kind = node.get("class")
        if name == "text" and kind in ("title", "legend", "y-title"):
            x, y = float(node.get("x", 0)), float(node.get("y", 0))
            width = (7.4 if kind == "title" else 7) * len(node.text or "")
            out.setdefault(kind, []).append((x, y - 12, x + width, y + 3))
        if name == "rect" and kind == "swatch":
            x, y = float(node.get("x", 0)), float(node.get("y", 0))
            out.setdefault("swatch", []).append((x, y, x + 12, y + 12))
    return out


@pytest.mark.parametrize("narrow", [False, True])
@pytest.mark.parametrize("kind", ["bar-graph", "line-graph"])
def test_a_two_series_graph_keeps_its_title_legend_and_axis_title_apart(
    kind: str, narrow: bool
) -> None:
    spec = two_series(kind, narrow)
    svg = sat_figures.render(spec)
    assert sat_figures.check_svg(spec, svg) == []
    width = float(re.search(r'viewBox="0 0 ([\d.]+) ', svg).group(1))  # type: ignore[union-attr]
    found = boxes(svg)
    assert len(found["swatch"]) == 2 and len(found["legend"]) == 2
    every = [b for group in found.values() for b in group]
    assert all(0 <= left and right <= width for left, _, right, _ in every)
    ordered = sorted(found["swatch"] + found["legend"] + found["title"] + found["y-title"])
    for first in ordered:
        for second in ordered:
            if first is second:
                continue
            apart = first[2] <= second[0] or second[2] <= first[0]
            apart = apart or first[3] <= second[1] or second[3] <= first[1]
            assert apart, (first, second)


@pytest.mark.parametrize("path", [BAR, FUNCTION])
def test_the_committed_figures_are_fresh_and_read_back(path: Path) -> None:
    assert (
        sat_figures.check_files(path, path.with_name(path.name.replace(".fig.yaml", ".svg"))) == []
    )


@pytest.mark.parametrize("make", [bar, scatter, line])
def test_every_kind_draws_and_reads_back_to_its_values(make: Any) -> None:
    spec = make()
    assert sat_figures.spec_problems(spec) == []
    svg = sat_figures.render(spec)
    assert sat_figures.check_svg(spec, svg) == []
    assert sat_figures.render(spec) == svg  # deterministic


def test_every_drawn_figure_passes_the_compile_time_figure_check() -> None:
    """ADR 0008: each kind's SVG (and each committed one) is accepted by `svg_safe.check_svg`, so a
    figure the generator draws always compiles."""
    spec = sat_figures.load_spec(FUNCTION)
    svgs = [sat_figures.render(make()) for make in (bar, scatter, line)]
    svgs.append(sat_figures.render(spec))
    svgs += [path.read_text(encoding="utf-8") for path in FIGURES.glob("*.svg")]
    assert len(svgs) >= 6
    for svg in svgs:
        assert sat_figures.safety_problems(svg) == []
        svg_safe.check_svg(svg.encode("utf-8"), "figure")


def test_a_figure_the_compile_time_check_refuses_is_refused_here() -> None:
    too_big = "<svg xmlns='http://www.w3.org/2000/svg' width='10' height='10' viewBox='0 0 10 10'>"
    too_big += "<!--" + "x" * svg_safe.MAX_BYTES + "--></svg>"
    assert sat_figures.safety_problems(too_big) != []
    lowered = sat_figures.render(bar()).replace("viewBox", "viewbox")
    assert sat_figures.safety_problems(lowered) != []


@pytest.mark.parametrize("step", [0, -2])
@pytest.mark.parametrize("axis", ["x", "y"])
def test_an_invalid_axis_step_is_reported_and_never_loops(axis: str, step: int) -> None:
    for labels in (False, True):
        spec = scatter()
        spec[axis]["step"] = step
        spec["point_labels"] = labels
        problems = sat_figures.spec_problems(spec)
        assert problems and problems[0].startswith(f"{axis}:")
        assert sat_figures.fit_points(spec) == []
    bars = bar()
    bars["y"]["step"] = step
    assert sat_figures.spec_problems(bars)[0].startswith("y:")


def test_a_moved_bar_is_found_from_the_pixels() -> None:
    spec = bar()
    svg = sat_figures.render(spec)
    spec["series"][0]["values"][2] = 5
    assert sat_figures.check_svg(spec, svg) != []


def test_a_value_off_the_grid_needs_a_label() -> None:
    spec = bar()
    spec["series"][0]["values"][0] = "1.5"
    assert any("not on a grid line" in p for p in sat_figures.spec_problems(spec))
    spec["value_labels"] = True
    assert sat_figures.spec_problems(spec) == []


def test_a_bar_graph_axis_starts_at_zero() -> None:
    spec = bar()
    spec["y"]["min"] = 1
    assert any("starts at 0" in p for p in sat_figures.spec_problems(spec))


def test_a_scatter_line_that_leaves_the_window_is_found() -> None:
    spec = scatter()
    spec["line"]["slope"] = 50
    assert any("leaves the window" in p for p in sat_figures.spec_problems(spec))


@pytest.mark.parametrize(
    "bad",
    [
        "<svg xmlns='http://www.w3.org/2000/svg'><script>1</script></svg>",
        "<svg xmlns='http://www.w3.org/2000/svg'><rect fill='#ff0000'/></svg>",
        "<svg xmlns='http://www.w3.org/2000/svg'><image href='http://x/y.png'/></svg>",
        "<svg xmlns='http://www.w3.org/2000/svg'><rect style='fill:#000'/></svg>",
        "<svg xmlns='http://www.w3.org/2000/svg'><rect fill='url(http://x)'/></svg>",
    ],
)
def test_the_allowlist_refuses_scripts_colour_and_external_references(bad: str) -> None:
    assert sat_figures.safety_problems(bad) != []


def test_the_committed_svgs_pass_the_allowlist() -> None:
    for svg in FIGURES.glob("*.svg"):
        assert sat_figures.safety_problems(svg.read_text(encoding="utf-8")) == [], svg


def test_the_accessible_text_names_every_value() -> None:
    spec = bar()
    assert "0: 1; 1: 3; 2: 6; 3: 4; 4: 4; 5: 2" in sat_figures.describe_long(spec)
    assert "Bar graph" in sat_figures.describe_alt(spec)


def test_a_bar_graph_feeds_the_binding_inputs() -> None:
    inputs = sat_figures.figure_input_map(bar())
    assert (
        inputs["series.students.values"] == "1, 3, 6, 4, 4, 2"
        and inputs["categories"] == "0, 1, 2, 3, 4, 5"
    )


def test_a_function_graph_still_goes_to_the_calculus_generator() -> None:
    spec = sat_figures.load_spec(FUNCTION)
    assert spec["kind"] == "function-graph"
    assert sat_figures.render(spec).startswith("<svg")
