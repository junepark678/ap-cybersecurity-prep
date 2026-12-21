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
