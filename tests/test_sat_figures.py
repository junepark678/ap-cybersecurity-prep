"""The SAT data-display figure generator: specs, drawing, the read-back check, the safety allowlist
and the accessible text."""

from __future__ import annotations

import copy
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


@pytest.mark.parametrize("path", [BAR, FUNCTION, POLYGON, TRIANGLE])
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
        "segments": [{"from": "O", "to": "P", "label": "5"}, {"from": "P", "to": "Q"}],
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
