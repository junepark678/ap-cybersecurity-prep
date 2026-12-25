"""The SAT data-display figure generator: specs, drawing, the read-back check, the safety allowlist
and the accessible text."""

from __future__ import annotations

import copy
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import pytest
from apcy import sat_figures, svg_safe

FIGURES = Path("items/sat/sat-1/figures")
BAR = FIGURES / "sat-1-m1-q14.fig.yaml"
FUNCTION = FIGURES / "sat-1-m1-q02.fig.yaml"
POLYGON = FIGURES / "sat-1-m1-q04.fig.yaml"
TRIANGLE = FIGURES / "sat-1-m1-q19.fig.yaml"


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
        if name == "line" and kind == "swatch":
            x1, x2 = float(node.get("x1", 0)), float(node.get("x2", 0))
            out.setdefault("swatch", []).append((x1, 30, x2, 42))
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


@pytest.mark.parametrize("path", [BAR, FUNCTION, POLYGON, TRIANGLE])
def test_the_committed_figures_are_fresh_and_read_back(path: Path) -> None:
    assert (
        sat_figures.check_files(path, path.with_name(path.name.replace(".fig.yaml", ".svg"))) == []
    )


def test_line_graph_ties_render_larger_open_markers_after_filled_markers() -> None:
    spec = sat_figures.load_spec(FIGURES / "sat-1-r2-lower-q11.fig.yaml")
    svg = sat_figures.render(spec)
    root = ET.fromstring(svg)
    ns = "{http://www.w3.org/2000/svg}"
    for category in ("Noon", "2pm", "6pm", "8pm"):
        pair = [
            node
            for node in root.iter(ns + "circle")
            if node.get("class") == "mark" and node.get("data-category") == category
        ]
        assert [node.get("data-series") for node in pair] == ["sunny", "shaded"]
        assert float(pair[0].get("r", "0")) == 4
        assert float(pair[1].get("r", "0")) > float(pair[0].get("r", "0"))
        assert pair[1].get("fill") == "none"
        circles = [node for node in root.iter(ns + "circle") if node.get("class") == "mark"]
        assert circles.index(pair[1]) > circles.index(pair[0])
    assert sat_figures.check_svg(spec, svg) == []


@pytest.mark.parametrize("make", [bar, scatter, line])
def test_every_kind_draws_and_reads_back_to_its_values(make: Any) -> None:
    spec = make()
    assert sat_figures.spec_problems(spec) == []
    svg = sat_figures.render(spec)
    assert sat_figures.check_svg(spec, svg) == []
    assert sat_figures.render(spec) == svg  # deterministic


@pytest.mark.parametrize("kind", ["bar-graph", "line-graph"])
def test_small_y_scale_keeps_a_100_high_chart_compact_and_readable(kind: str) -> None:
    spec = line()
    spec.update(
        kind=kind,
        y={"min": 0, "max": 100, "step": 20},
        scale=3,
        series=[{"id": "s", "label": "Series", "values": [0, 20, 40]}],
    )
    svg = sat_figures.render(spec)
    root = ET.fromstring(svg)
    assert float(root.get("height", "0")) < 500
    assert 'data-scale="3"' in svg
    assert sat_figures.check_svg(spec, svg) == []


def test_small_y_scale_requires_sixteen_pixels_per_y_tick() -> None:
    spec = line()
    spec["scale"] = 3
    spec["y"]["step"] = 5
    assert any("at least 16 pixels" in p for p in sat_figures.spec_problems(spec))
    with pytest.raises(sat_figures.FigureError, match="at least 16 pixels"):
        sat_figures.render(spec)


def test_geometry_scale_still_has_a_sixteen_pixel_minimum() -> None:
    spec = triangle()
    spec["scale"] = 3
    assert any("geometry needs an integer from 16" in p for p in sat_figures.spec_problems(spec))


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


# -- geometry -------------------------------------------------------------------------------------


def triangle() -> dict[str, Any]:
    return copy.deepcopy(sat_figures.load_spec(TRIANGLE))


def disc() -> dict[str, Any]:
    return {
        "schema_version": 1,
        "id": "c",
        "kind": "geometry",
        "title": "Circle with center O and a chord",
        "scale": 24,
        "points": [
            {"id": "O", "x": 0, "y": 0, "label": "O"},
            {"id": "P", "x": 3, "y": 4, "label": "P"},
            {"id": "Q", "x": -5, "y": 0, "label": "Q"},
        ],
        "segments": [
            {"from": "O", "to": "P", "label": "5"},
            {"from": "O", "to": "Q"},
            {"from": "P", "to": "Q"},
        ],
        "angles": [{"at": "O", "from": "P", "to": "Q", "label": "127°"}],
        "circles": [{"center": "O", "radius": 5, "label": "5"}],
    }


def test_the_geometry_kind_is_a_sat_kind_with_no_axes() -> None:
    assert "geometry" in sat_figures.SAT_KINDS
    spec = triangle()
    assert spec["kind"] == "geometry" and "y" not in spec and "x_label" not in spec


@pytest.mark.parametrize("make", [triangle, disc])
def test_a_geometry_figure_draws_reads_back_and_is_deterministic(make: Any) -> None:
    spec = make()
    assert sat_figures.spec_problems(spec) == []
    svg = sat_figures.render(spec)
    assert sat_figures.check_svg(spec, svg) == []
    assert sat_figures.render(spec) == svg
    assert sat_figures.safety_problems(svg) == []
    svg_safe.check_svg(svg.encode("utf-8"), "figure")


def test_a_geometry_figure_is_grayscale_and_has_a_title_and_no_script() -> None:
    import re

    svg = sat_figures.render(disc())
    assert "<title>Circle with center O and a chord</title>" in svg
    paints = set(re.findall(r'(?:fill|stroke)="([^"]+)"', svg))
    assert paints <= {"#111111", "#ffffff", "none"}
    for banned in ("rgb(", "<script", "href", "style=", "url("):
        assert banned not in svg.lower()


@pytest.mark.parametrize(
    ("edit", "expected"),
    [
        (lambda s: s["segments"][0].update(label="10"), "labelled 10 and drawn to another length"),
        (lambda s: s["angles"][0].update(at="D", **{"from": "A"}), "not perpendicular"),
        (lambda s: s["segments"][0].update(to="Z"), "not in `points`"),
        (lambda s: s["points"][1].update(x=0, y=0, id="A"), "a repeated id"),
        (lambda s: s["segments"].append(dict(s["segments"][0])), "a repeated segment"),
        (lambda s: s["points"][1].update(x=0, y=0), "a segment of no length"),
    ],
)
def test_a_geometry_spec_that_contradicts_itself_is_refused(edit: Any, expected: str) -> None:
    spec = triangle()
    edit(spec)
    problems = sat_figures.spec_problems(spec)
    assert any(expected in p for p in problems), problems
    with pytest.raises(sat_figures.FigureError):
        sat_figures.render(spec)


def test_an_angle_or_radius_label_must_match_what_is_drawn() -> None:
    spec = disc()
    spec["angles"][0]["label"] = "90°"
    assert any("another measure" in p for p in sat_figures.spec_problems(spec))
    spec = disc()
    spec["circles"][0]["label"] = "6"
    assert any("another radius" in p for p in sat_figures.spec_problems(spec))


def test_a_figure_not_to_scale_says_so_and_may_label_freely() -> None:
    spec = triangle()
    spec["segments"][0]["label"] = "10"
    spec["to_scale"] = False
    assert sat_figures.spec_problems(spec) == []
    svg = sat_figures.render(spec)
    assert "Not drawn to scale." in svg and sat_figures.check_svg(spec, svg) == []
    assert "not drawn to scale" in sat_figures.describe_alt(spec)
    assert "Not drawn to scale." not in sat_figures.render(triangle())


def test_a_moved_vertex_segment_circle_or_angle_mark_is_found_from_the_pixels() -> None:
    spec = disc()
    svg = sat_figures.render(spec)
    for old in (
        'class="vertex" data-id="P" cx="',
        'class="segment" data-from="O" data-to="P" x1="',
        'class="round" data-center="O" cx="',
    ):
        index = svg.index(old) + len(old)
        end = svg.index('"', index)
        moved = svg[:index] + str(float(svg[index:end]) + 3) + svg[end:]
        assert sat_figures.check_svg(spec, moved) != [], old
    radius = svg.index('class="round"')
    start = svg.index(' r="', radius) + 4
    end = svg.index('"', start)
    smaller = svg[:start] + str(float(svg[start:end]) - 4) + svg[end:]
    assert any("circle" in p for p in sat_figures.check_svg(spec, smaller))
    arc = svg.index('class="angle-arc"')
    d = svg.index(' d="M ', arc) + 6
    bent = svg[:d] + "1" + svg[d:]
    assert any("angle mark" in p for p in sat_figures.check_svg(spec, bent))


def test_a_missing_note_label_or_mark_is_found() -> None:
    spec = triangle()
    svg = sat_figures.render(spec)
    assert any(
        "right-angle" in p or "angle marks" in p
        for p in sat_figures.check_svg(spec, svg.replace('class="right-angle"', 'class="x"', 1))
    )
    assert any(
        "segment-label" in p
        for p in sat_figures.check_svg(spec, svg.replace('class="segment-label"', 'class="x"', 1))
    )


def test_a_right_angle_is_drawn_as_a_square_and_another_angle_as_an_arc() -> None:
    triangle_svg = sat_figures.render(triangle())
    assert triangle_svg.count('class="right-angle"') == 2 and "angle-arc" not in triangle_svg
    circle_svg = sat_figures.render(disc())
    assert circle_svg.count('class="angle-arc"') == 1 and "right-angle" not in circle_svg


def test_the_geometry_accessible_text_names_labels_and_right_angles_only() -> None:
    spec = triangle()
    long = sat_figures.describe_long(spec)
    assert "Segment AD is labelled 9" in long and "Segment DC is labelled 16" in long
    assert "Angle ABC is marked as a right angle" in long
    # the coordinates, the unlabelled lengths and every value a student works out stay out of it
    for hidden in ("25", "12", "15", "20", "3/5", "(9, 12)"):
        assert hidden not in long and hidden not in sat_figures.describe_alt(spec), hidden


def test_only_the_printed_labels_are_visible_numbers_of_a_geometry_figure() -> None:
    assert sat_figures.visible_numbers(triangle()) == {"9", "16"}
    assert sat_figures.visible_numbers(disc()) == {"5", "127"}


def test_a_geometry_figure_feeds_lower_case_binding_inputs() -> None:
    assert sat_figures.figure_input_map(triangle()) == {
        "title": "Right triangle ABC with segment BD to side AC",
        "segments.ad.label": "9",
        "segments.dc.label": "16",
    }
    assert sat_figures.figure_input_map(disc())["angles.poq.label"] == "127°"
    assert sat_figures.figure_input_map(disc())["circles.o.label"] == "5"


def test_the_schema_keeps_axes_out_of_geometry_and_shapes_out_of_data_displays() -> None:
    spec = triangle()
    spec["y"] = {"min": 0, "max": 4, "step": 1}
    assert sat_figures.spec_problems(spec) is not None  # the drawing itself ignores it
    from apcy.blueprint import schema_violations

    assert schema_violations(TRIANGLE, "sat-figure", spec) != []
    chart = bar()
    chart["segments"] = [{"from": "A", "to": "B"}]
    assert schema_violations(BAR, "sat-figure", chart) != []
    bare = triangle()
    del bare["points"]
    assert schema_violations(TRIANGLE, "sat-figure", bare) != []


# -- geometry: the findings of the review of the first batch ------------------------------------


def moved(svg: str, marker: str, by: float) -> str:
    """`svg` with the number that follows `marker` moved by `by`."""
    start = svg.index(marker) + len(marker)
    end = svg.index('"', start)
    return svg[:start] + f"{float(svg[start:end]) + by:g}" + svg[end:]


def test_a_numeric_angle_label_must_match_the_drawing_with_or_without_the_degree_sign() -> None:
    for label in ("90", "90°", "90 °", "90° ", " 90 ° "):
        spec = disc()
        spec["angles"][0]["label"] = label
        assert any("another measure" in p for p in sat_figures.spec_problems(spec)), label
    spec = disc()
    spec["angles"][0]["label"] = "127"
    assert sat_figures.spec_problems(spec) == []


def test_a_right_angle_mark_carries_no_label() -> None:
    spec = triangle()
    spec["angles"][0]["label"] = "40"
    assert any("carries no label" in p for p in sat_figures.spec_problems(spec))


def test_an_angle_whose_arm_is_not_drawn_is_refused() -> None:
    spec = disc()
    spec["segments"] = [s for s in spec["segments"] if (s["from"], s["to"]) != ("O", "Q")]
    assert any("arm from O toward Q is not drawn" in p for p in sat_figures.spec_problems(spec))
    spec = triangle()  # the arm toward A along the longer segment AC is drawn as AD and DC
    assert sat_figures.spec_problems(spec) == []


def test_two_labels_bound_to_one_address_are_refused() -> None:
    spec = disc()
    spec["circles"].append({"center": "O", "radius": 3, "label": "3"})
    assert any(
        "share the binding address circles.o.label" in p for p in sat_figures.spec_problems(spec)
    )
    spec = disc()
    spec["circles"].append({"center": "O", "radius": 3})
    assert sat_figures.spec_problems(spec) == []  # an unlabelled circle binds nothing


def test_every_accepted_label_stays_available_to_bind() -> None:
    for make in (triangle, disc):
        spec = make()
        inputs = sat_figures.input_map(spec)
        labels = (
            sum("label" in s for s in spec.get("segments", []))
            + sum("label" in a for a in spec.get("angles", []))
            + sum("label" in c for c in spec.get("circles", []))
        )
        assert len(inputs) == labels + 1  # and the title


def test_labels_that_overprint_are_refused() -> None:
    spec = {
        "schema_version": 1,
        "id": "o",
        "kind": "geometry",
        "title": "Two points that nearly coincide",
        "scale": 16,
        "points": [
            {"id": "A", "x": 0, "y": 0, "label": "A"},
            {"id": "B", "x": 0.1, "y": 0.1, "label": "B"},
            {"id": "C", "x": 3, "y": 0, "label": "C"},
        ],
        "segments": [{"from": "A", "to": "C"}, {"from": "B", "to": "C"}],
    }
    problems = sat_figures.spec_problems(spec)
    assert any("overprint" in p for p in problems), problems
    with pytest.raises(sat_figures.FigureError):
        sat_figures.render(spec)


def test_the_committed_circle_keeps_its_labels_clear_and_its_radius_label_beside_the_radius() -> (
    None
):
    spec = disc()
    assert sat_figures.spec_problems(spec) == []
    plane = sat_figures._Plane(spec)
    stands = {lab["class"]: lab for lab in sat_figures._labels(plane, spec)}
    center = plane.at((0, 0))
    radius_label = stands["circle-label"]
    # on the radius that runs right from O, above it, and not on top of the name O
    assert radius_label["x"] > center[0] + 24 and radius_label["y"] < center[1]


def test_the_radius_label_is_identified_in_the_description_and_the_radius_is_drawn() -> None:
    spec = disc()
    long = sat_figures.describe_long(spec)
    assert "A radius drawn from O to the circle is labelled 5." in long
    assert "Segment OQ has no label." in long
    svg = sat_figures.render(spec)
    assert svg.count('class="radius"') == 1
    assert sat_figures.check_svg(spec, svg) == []
    spec["circles"][0].pop("label")
    assert 'class="radius"' not in sat_figures.render(spec)


def test_the_radius_the_label_belongs_to_is_where_the_spec_puts_it() -> None:
    spec = disc()
    spec["circles"][0]["radius_angle"] = 300
    svg = sat_figures.render(spec)
    assert sat_figures.check_svg(spec, svg) == []
    other = disc()
    assert sat_figures.check_svg(other, svg) != []


def test_an_outline_names_its_inward_corner_and_a_triangle_has_none() -> None:
    long = sat_figures.describe_long(
        sat_figures.load_spec(Path("items/sat/sat-1/figures/sat-1-m1-q04.fig.yaml"))
    )
    assert "closed outline ABCDEF" in long and "turns inward at D" in long
    assert "outline" not in sat_figures.describe_long(triangle())  # B has three segments
    spec = triangle()
    spec["segments"] = [
        {"from": "A", "to": "B"},
        {"from": "B", "to": "C"},
        {"from": "C", "to": "A"},
    ]
    spec["angles"] = []
    spec["points"] = spec["points"][:3]
    long = sat_figures.describe_long(spec)
    assert "closed outline ABC" in long and "inward" not in long


@pytest.mark.parametrize(
    ("find", "replace"),
    [
        ("A 20 20", "A 20 25"),  # another radius
        ("A 20 20 0 0 0", "A 20 20 0 0 1"),  # the other sweep
        (">127°<", ">17°<"),  # another measure
        (">P<", ">R<"),  # another name
        ('class="circle-label" data-center="O"', 'class="circle-label" data-center="P"'),
        ("Not drawn", "Drawn"),
    ],
)
def test_the_read_back_finds_a_wrong_arc_label_or_name(find: str, replace: str) -> None:
    spec = disc()
    spec["to_scale"] = False if find.startswith("Not") else True
    svg = sat_figures.render(spec)
    if find not in svg:
        pytest.skip(f"{find!r} is not in this drawing")
    assert sat_figures.check_svg(spec, svg.replace(find, replace, 1)) != []


def test_the_read_back_finds_a_circle_label_that_says_another_number() -> None:
    spec = disc()
    svg = sat_figures.render(spec)
    index = svg.index('class="circle-label"')
    start = svg.index(">", index) + 1
    assert svg[start] == "5"
    assert sat_figures.check_svg(spec, svg[:start] + "6" + svg[start + 1 :]) != []


def test_the_read_back_finds_a_label_moved_onto_another() -> None:
    spec = triangle()
    svg = sat_figures.render(spec)
    index = svg.index('class="segment-label" data-from="A" data-to="D" x="')
    moved_svg = moved(svg, 'class="segment-label" data-from="A" data-to="D" x="', 200)
    assert index >= 0 and any("belongs" in p for p in sat_figures.check_svg(spec, moved_svg))


def test_the_read_back_finds_a_mark_that_names_other_points() -> None:
    spec = triangle()
    svg = sat_figures.render(spec).replace(
        'data-at="B" data-from="A" data-to="C"', 'data-at="D" data-from="A" data-to="C"', 1
    )
    assert any("names other points" in p for p in sat_figures.check_svg(spec, svg))


def test_the_scale_note_must_read_as_the_contract_says() -> None:
    spec = triangle()
    spec["to_scale"] = False
    svg = sat_figures.render(spec)
    assert sat_figures.check_svg(spec, svg) == []
    assert any(
        "note" in p
        for p in sat_figures.check_svg(spec, svg.replace("Not drawn to scale.", "Drawn to scale."))
    )


@pytest.mark.parametrize("shift", [0.123, 0.5, -1.234, 12.3456])
def test_a_figure_with_decimal_coordinates_reads_back_what_it_drew(shift: float) -> None:
    spec = triangle()
    for point in spec["points"]:
        point["x"] = float(f"{point['x'] + shift:.4f}")
        point["y"] = float(f"{point['y'] + shift:.4f}")
    assert sat_figures.spec_problems(spec) == []
    svg = sat_figures.render(spec)
    assert sat_figures.check_svg(spec, svg) == []


def test_an_equilateral_triangle_of_decimal_height_reads_back() -> None:
    spec = {
        "schema_version": 1,
        "id": "e",
        "kind": "geometry",
        "title": "Equilateral triangle",
        "scale": 48,
        "points": [
            {"id": "A", "x": 0, "y": 0, "label": "A"},
            {"id": "B", "x": 2, "y": 0, "label": "B"},
            {"id": "C", "x": 1, "y": 1.732, "label": "C"},
        ],
        "segments": [
            {"from": "A", "to": "B", "label": "2"},
            {"from": "B", "to": "C"},
            {"from": "C", "to": "A"},
        ],
    }
    assert sat_figures.spec_problems(spec) == []
    assert sat_figures.check_svg(spec, sat_figures.render(spec)) == []


@pytest.mark.parametrize("bad", ["0", "-16", "x", "nan", ""])
def test_a_hand_edited_frame_is_reported_not_raised(bad: str) -> None:
    spec = triangle()
    svg = sat_figures.render(spec)
    edited = svg.replace('data-scale="16"', f'data-scale="{bad}"', 1)
    problems = sat_figures.check_svg(spec, edited)
    assert any("frame" in p for p in problems), problems


def clear_of_drawing(spec: dict[str, Any]) -> bool:
    """Every point and radius label stands clear of every line and vertex dot, by its box."""
    plane = sat_figures._Plane(spec)
    lines, dots = sat_figures._obstacles(plane, spec)
    return all(
        sat_figures._clear(
            sat_figures._box(lab["x"], lab["y"], lab["text"]),
            lines,
            dots,
            lab["data"].get("data-center"),
        )
        for lab in sat_figures._labels(plane, spec)
        if lab["class"] in ("point-label", "circle-label")
    )


@pytest.mark.parametrize("angle", [0, 45, 90, 135, 180, 225, 270, 300, 315])
def test_the_center_name_stands_clear_of_the_radius_at_any_angle(angle: int) -> None:
    """An angle either draws a clear figure or is refused for a label that cannot be read."""
    spec = disc()
    spec["circles"][0]["radius_angle"] = angle
    problems = sat_figures.spec_problems(spec)
    if problems:
        assert all("stands on" in p or "overprint" in p for p in problems), problems
        return
    assert clear_of_drawing(spec)
    assert sat_figures.check_svg(spec, sat_figures.render(spec)) == []


def test_the_radius_label_standing_on_a_segment_is_refused() -> None:
    spec = disc()
    spec["circles"][0]["radius_angle"] = 90  # beside OP, which it would overprint
    assert any("stands on" in p for p in sat_figures.spec_problems(spec))


def test_a_symmetric_diameter_does_not_put_the_center_name_on_the_dot_or_the_line() -> None:
    spec = {
        "schema_version": 1,
        "id": "d",
        "kind": "geometry",
        "title": "Circle with a diameter",
        "scale": 24,
        "points": [
            {"id": "O", "x": 0, "y": 0, "label": "O"},
            {"id": "P", "x": 5, "y": 0, "label": "P"},
            {"id": "Q", "x": -5, "y": 0, "label": "Q"},
        ],
        "segments": [{"from": "P", "to": "Q"}],
        "circles": [{"center": "O", "radius": 5, "label": "5", "radius_angle": 90}],
    }
    assert sat_figures.spec_problems(spec) == [] and clear_of_drawing(spec)
    assert sat_figures.check_svg(spec, sat_figures.render(spec)) == []


def test_a_label_with_no_clear_place_is_refused() -> None:
    spokes = [
        {
            "id": f"S{k}",
            "x": round(3 * math.cos(k * math.pi / 8), 3),
            "y": round(3 * math.sin(k * math.pi / 8), 3),
        }
        for k in range(16)
    ]
    spec = {
        "schema_version": 1,
        "id": "w",
        "kind": "geometry",
        "title": "A wheel",
        "scale": 16,
        "points": [{"id": "O", "x": 0, "y": 0, "label": "O"}, *spokes],
        "segments": [{"from": "O", "to": s["id"]} for s in spokes],
    }
    spec["to_scale"] = False
    problems = sat_figures.spec_problems(spec)
    assert any("stands on a line or a vertex" in p for p in problems), problems


def test_the_committed_polygon_names_stand_clear_of_its_sides() -> None:
    spec = sat_figures.load_spec(Path("items/sat/sat-1/figures/sat-1-m1-q04.fig.yaml"))
    assert clear_of_drawing(spec)
    assert clear_of_drawing(triangle())


@pytest.mark.parametrize(
    ("top", "step", "scale"),
    [(160, 40, 3), (200, 5, 4), (5000, 500, None)],
)
def test_a_graph_too_tall_to_draw_names_a_scale_that_fits(
    top: int, step: int, scale: int | None
) -> None:
    spec = {**line(), "y": {"min": 0, "max": top, "step": step}}
    spec["series"] = [{"id": "rain", "label": "Rain", "values": [0, step, top]}]
    del spec["scale"]
    (problem,) = sat_figures.spec_problems(spec)
    if scale is None:
        assert "no scale fits this range" in problem
        return
    assert f"set `scale: {scale}`" in problem
    svg_safe.check_svg(sat_figures.render({**spec, "scale": scale}).encode(), "l.svg")


def test_a_point_without_a_label_is_drawn_and_never_described_by_its_id() -> None:
    spec = sat_figures.load_spec(TRIANGLE)
    point = next(p for p in spec["points"] if "label" in p)
    del point["label"]
    sat_figures.render(spec)
    with pytest.raises(sat_figures.FigureError, match="has no label.*long_description"):
        sat_figures.describe_long(spec)
