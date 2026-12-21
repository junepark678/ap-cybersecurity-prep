"""The Calculus BC figure generator: the four pilot figures, the function-graph fixture, and the
half-minor-grid-unit rule that ties every marked point to its function.

The rule is judged twice: by `bc_figures.check_svg`, and here by an independent read of the circles
in the SVG, so a bug in the checker cannot excuse a bad figure.
"""

from __future__ import annotations

import copy
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import pytest
from apcy import bc_calc_expr as expr
from apcy import bc_figures as figures

ITEMS = Path("items/calculus-bc/bc-1/figures")
FIXTURES = Path("tests/fixtures/bc_figures")
BC2 = Path("items/calculus-bc/bc-2/figures")
PARAMETRIC = Path("items/calculus-bc/bc-3/figures/bc-3-frq-a-q02.fig.yaml")
PILOT = {
    "bc-1-mcq-a-q05": "derivative-graph",
    "bc-1-mcq-a-q07": "slope-field",
    "bc-1-mcq-b-q09": "region",
    "bc-1-mcq-b-q11": "polar-curve",
}
FIGURE_SPECS = [ITEMS / f"{name}.fig.yaml" for name in PILOT] + [
    FIXTURES / "function-graph.fig.yaml",
    BC2 / "bc-2-mcq-b-q10.fig.yaml",
    BC2 / "bc-2-mcq-b-q13.fig.yaml",
    PARAMETRIC,
]
SVG = "{http://www.w3.org/2000/svg}"


def circles(svg: str) -> list[ET.Element]:
    return [e for e in ET.fromstring(svg).iter(f"{SVG}circle") if e.get("class") == "mark"]


def frame_of(svg: str) -> dict[str, float]:
    group = next(e for e in ET.fromstring(svg).iter(f"{SVG}g") if e.get("id") == "frame")
    return {k[5:]: float(v) for k, v in group.attrib.items() if k != "data-kind" and k != "id"}


def drawn_point(svg: str, circle: ET.Element) -> tuple[float, float]:
    """A circle's centre in data coordinates, from the frame and the pixel position only."""
    f = frame_of(svg)
    x = f["xmin"] + (float(circle.get("cx")) - f["left"]) / f["scale"]
    y = f["ymax"] - (float(circle.get("cy")) - f["top"]) / f["scale"]
    return x, y


@pytest.mark.parametrize("path", FIGURE_SPECS, ids=lambda p: p.stem)
def test_every_spec_renders_to_a_checked_figure(path: Path) -> None:
    spec = figures.load_spec(path)
    svg = figures.render(spec)
    assert svg == figures.render(spec)  # deterministic: the bytes are hashed
    assert figures.check_svg(spec, svg) == []
    assert svg.startswith("<svg ") and "<script" not in svg and "href" not in svg


def test_all_figure_kinds_are_exercised() -> None:
    kinds = {figures.load_spec(path)["kind"] for path in FIGURE_SPECS}
    assert kinds == set(figures.KINDS)


def test_parametric_pixels_follow_the_path_and_arrow_points_forward() -> None:
    spec = figures.load_spec(PARAMETRIC)
    svg_path = PARAMETRIC.with_name("bc-3-frq-a-q02.svg")
    svg = svg_path.read_text(encoding="utf-8")
    assert figures.check_files(PARAMETRIC, svg_path) == []
    root = ET.fromstring(svg)
    frame = frame_of(svg)

    def vertices(tag: str, klass: str) -> list[tuple[float, float]]:
        element = root.find(f".//{SVG}{tag}[@class='{klass}']")
        assert element is not None
        return [
            (float(x), float(y))
            for x, y in (pair.split(",") for pair in element.attrib["points"].split())
        ]

    curve = vertices("polyline", "parametric-curve")
    assert len(curve) == 401
    for i, (px, py) in enumerate(curve):
        x = frame["xmin"] + (px - frame["left"]) / frame["scale"]
        y = frame["ymax"] - (py - frame["top"]) / frame["scale"]
        t = 2 * i / 400
        assert (x, y) == pytest.approx((t, t**2), abs=0.0051 / frame["scale"])

    tip, left_wing, right_wing = vertices("polygon", "parametric-arrow")
    base_x, base_y = ((left + right) / 2 for left, right in zip(left_wing, right_wing, strict=True))
    dx, dy = tip[0] - base_x, tip[1] - base_y
    assert tip == curve[len(curve) // 2]
    assert math.hypot(dx, dy) == pytest.approx(10, abs=0.01)
    assert dx > 0 and dy / dx == pytest.approx(-2, abs=0.01)

    marks = root.findall(f".//{SVG}circle[@class='parametric-endpoint']")
    assert [drawn_point(svg, mark) for mark in marks] == [(0, 0), (2, 4)]
    labels = root.findall(f".//{SVG}text[@class='parametric-label']")
    assert [label.text for label in labels] == ["t = 0", "t = 2"]
    description = figures.describe_long(spec)
    for phrase in ("(0, 0), labeled t = 0", "(2, 4), labeled t = 2", "(1, 1)", "arrow"):
        assert phrase in description
    assert not any(
        word in description for word in ("velocity", "speed", "acceleration", "distance traveled")
    )


def test_parametric_arrow_tracks_time_when_x_decreases() -> None:
    spec = figures.load_spec(PARAMETRIC)
    spec["parametric"]["x"] = "2-t"
    root = ET.fromstring(figures.render(spec))
    arrow = root.find(f".//{SVG}polygon[@class='parametric-arrow']")
    assert arrow is not None
    tip_x, wing_x, other_wing_x = [
        float(pair.split(",")[0]) for pair in arrow.attrib["points"].split()
    ]
    assert tip_x < (wing_x + other_wing_x) / 2
    assert "(2, 0), labeled t = 0" in figures.describe_long(spec)
    assert "(0, 4), labeled t = 2" in figures.describe_long(spec)


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        ("  y: t^2\n", "", r"parametric\.y: schema: measured absent"),
        ("  y: t^2", "  y: t^2\n  labels: []", "unknown field 'labels'"),
        ("  domain: [0, 2]", "  domain: [2, 0]", "finite increasing interval"),
        ("  y: t^2", "  y: x^2", r"parametric\.y"),
        ("  y: t^2", "  y: 1/(t-1)", "sampled coordinates must be real and finite"),
        ("  y: t^2", "  y: (-t)^0.5", "sampled coordinates must be real and finite"),
        ("  y: t^2", "  y: 10^400", "sampled coordinates must be real and finite"),
        ("  y: t^2", "  y: 2*t^2", "sampled path leaves the window"),
        ("  x: t\n  y: t^2", "  x: 0*t\n  y: 0*t", "midpoint needs a direction"),
        ("grid: {step: 1}", "grid: {step: 0}", "grid.step must be finite"),
    ],
)
def test_parametric_spec_rejects_invalid_inputs(
    tmp_path: Path, old: str, new: str, problem: str
) -> None:
    path = tmp_path / PARAMETRIC.name
    source = PARAMETRIC.read_text(encoding="utf-8")
    assert old in source
    path.write_text(source.replace(old, new), encoding="utf-8")
    with pytest.raises(figures.FigureError, match=problem):
        figures.load_spec(path)


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ('class="parametric-curve"', 'class="wrong-curve"'),
        ('class="parametric-arrow"', 'class="wrong-arrow"'),
        (">t = 2</text>", ">t = 3</text>"),
    ],
)
def test_parametric_svg_rejects_edits(old: str, new: str) -> None:
    spec = figures.load_spec(PARAMETRIC)
    svg = figures.render(spec)
    assert old in svg
    assert figures.check_svg(spec, svg.replace(old, new)) == ["the SVG differs from a fresh render"]


@pytest.mark.parametrize("name", sorted(PILOT))
def test_a_committed_pilot_figure_is_the_render_of_its_spec(name: str) -> None:
    spec_path, svg_path = ITEMS / f"{name}.fig.yaml", ITEMS / f"{name}.svg"
    assert figures.load_spec(spec_path)["kind"] == PILOT[name]
    assert figures.check_files(spec_path, svg_path) == []


def test_a_hand_edited_figure_is_not_the_render_of_its_spec(tmp_path: Path) -> None:
    name = "bc-1-mcq-a-q05"
    svg = (ITEMS / f"{name}.svg").read_text(encoding="utf-8")
    edited = tmp_path / "edited.svg"
    edited.write_text(svg.replace('stroke-width="1.6"', 'stroke-width="2"', 1), encoding="utf-8")
    found = figures.check_files(ITEMS / f"{name}.fig.yaml", edited)
    assert any("differs from a fresh render" in line for line in found)


@pytest.mark.parametrize(
    "path",
    [
        p
        for p in FIGURE_SPECS
        if figures.load_spec(p)["kind"] in ("function-graph", "derivative-graph")
    ],
    ids=lambda p: p.stem,
)
def test_every_mark_lies_within_half_a_grid_unit_of_the_function(path: Path) -> None:
    """The half-grid-unit rule, judged from the pixels of the SVG and the spec's expression."""
    spec = figures.load_spec(path)
    svg = figures.render(spec)
    half = spec["grid"]["step"] / 2
    curves = {c["id"]: expr.compile_expr(c["expr"]) for c in spec["curves"]}
    marks = circles(svg)
    assert len(marks) == len(spec["points"]) >= 3
    for circle in marks:
        x, y = drawn_point(svg, circle)
        value = curves[circle.get("data-curve")](x)
        assert abs(y - value) <= half, (path.stem, x, y, value)


def test_polar_marks_lie_on_the_curve_within_half_a_grid_unit() -> None:
    spec = figures.load_spec(ITEMS / "bc-1-mcq-b-q11.fig.yaml")
    svg = figures.render(spec)
    radius = expr.compile_expr(spec["polar"]["expr"])
    half = spec["grid"]["step"] / 2
    for circle in circles(svg):
        x, y = drawn_point(svg, circle)
        theta = float(circle.get("data-theta"))
        r = radius(theta)
        assert abs(x - r * expr.compile_expr("cos(x)")(theta)) <= half
        assert abs(y - r * expr.compile_expr("sin(x)")(theta)) <= half


def test_unmarked_polar_crossing_description_reports_visible_loop_geometry() -> None:
    path = BC2 / "bc-2-mcq-a-q28.fig.yaml"
    spec = figures.load_spec(path)
    description = figures.describe_long(spec)
    assert "forms 4 loops meeting at the pole" in description
    assert "upper loop at (0, 2), about 2 units from the pole" in description
    assert "right loop at (6, 0), about 6 units from the pole" in description
    assert "left loop at (−6, 0), about 6 units from the pole" in description
    assert "lower loop at (0, −2), about 2 units from the pole" in description
    assert "whole radius" in description
    assert all(word not in description for word in ("θ =", "positive", "negative"))
    assert "Marked points:" in figures.describe_long(
        figures.load_spec(ITEMS / "bc-1-mcq-b-q11.fig.yaml")
    )
    assert figures.check_svg(spec, figures.render(spec)) == []


def with_point(spec: dict[str, Any], **change: Any) -> dict[str, Any]:
    moved = copy.deepcopy(spec)
    moved["points"][0].update(change)
    return moved


def test_a_mark_just_inside_half_a_unit_passes_and_just_outside_fails() -> None:
    spec = figures.load_spec(FIXTURES / "function-graph.fig.yaml")  # grid step 1
    inside = with_point(spec, y=-1.5 + 0.49)
    outside = with_point(spec, y=-1.5 + 0.51)
    assert figures.check_svg(inside, figures.render(inside)) == []
    found = figures.check_svg(outside, figures.render(outside))
    assert any("half a minor grid unit" in line for line in found)


@pytest.mark.parametrize(("offset", "passes"), [(0.4, True), (0.6, False)])
def test_a_mark_moved_two_fifths_of_a_grid_unit_passes_and_three_fifths_fails(
    offset: float, passes: bool
) -> None:
    """The mutation evidence of the half-grid-unit rule (#355): a mark moved 0.6 of a grid unit
    off its function fails the check, and 0.4 passes."""
    spec = figures.load_spec(FIXTURES / "function-graph.fig.yaml")  # grid step 1
    moved = with_point(spec, y=-1.5 + offset)
    found = figures.check_svg(moved, figures.render(moved))
    assert (found == []) is passes, found
    if not passes:
        assert any("half a minor grid unit" in line for line in found)


def test_the_pilot_figures_mark_the_end_points_of_their_curves() -> None:
    """Astra N3: a curve that stops is drawn with a mark at each end, and the long description
    says where it stops."""
    q05 = figures.load_spec(ITEMS / "bc-1-mcq-a-q05.fig.yaml")
    low, high = (float(v) for v in q05["curves"][0]["domain"])
    marked = {(float(p["x"]), p["curve"]) for p in q05["points"]}
    assert {(low, "fprime"), (high, "fprime")} <= marked
    q09 = figures.load_spec(ITEMS / "bc-1-mcq-b-q09.fig.yaml")
    marked = {(float(p["x"]), p["curve"]) for p in q09["points"]}
    for curve in q09["curves"]:
        low, high = (float(v) for v in curve["domain"])
        assert {(low, curve["id"]), (high, curve["id"])} <= marked, curve["id"]


def test_the_polar_figure_labels_every_ring_clear_of_the_curve_and_the_edge() -> None:
    """Fable J6: the radial labels 1 to 6 are all drawn, right of their ring's crossing of the
    polar axis and inside the picture, and the curve label does not sit on the vertical axis."""
    spec = figures.load_spec(ITEMS / "bc-1-mcq-b-q11.fig.yaml")
    svg = figures.render(spec)
    root = ET.fromstring(svg)
    width = float(root.get("width"))
    frame = frame_of(svg)
    labels = {
        t.text: float(t.get("x"))
        for g in root.iter(f"{SVG}g")
        if g.get("class") == "radial-labels"
        for t in g.iter(f"{SVG}text")
    }
    assert sorted(labels) == ["1", "2", "3", "4", "5", "6"]
    for ring, x in labels.items():
        crossing = frame["left"] + (int(ring) - frame["xmin"]) * frame["scale"]
        assert crossing < x and x + 8 <= width, ring
    curve_label = next(t for t in root.iter(f"{SVG}text") if t.get("class") == "curve-label")
    axis = frame["left"] + (0 - frame["xmin"]) * frame["scale"]
    assert float(curve_label.get("x")) > axis + 20


def test_a_mark_dragged_off_its_function_in_the_svg_fails_the_check() -> None:
    spec = figures.load_spec(FIXTURES / "function-graph.fig.yaml")
    svg = figures.render(spec)
    first = circles(svg)[0]
    dragged = svg.replace(f'cy="{first.get("cy")}"', f'cy="{float(first.get("cy")) + 40}"', 1)
    assert dragged != svg
    assert figures.check_svg(spec, dragged)


def test_a_curve_changed_in_the_svg_fails_the_check() -> None:
    spec = figures.load_spec(ITEMS / "bc-1-mcq-a-q05.fig.yaml")
    other = copy.deepcopy(spec)
    other["curves"][0]["expr"] = "-x*(x-3)*(x-5)^2/30"
    assert figures.check_svg(spec, figures.render(other))


def test_slope_field_segments_follow_the_equation_and_have_equal_length() -> None:
    spec = figures.load_spec(ITEMS / "bc-1-mcq-a-q07.fig.yaml")
    other = copy.deepcopy(spec)
    other["field"]["expr"] = "y*(x-1)"
    assert figures.check_svg(spec, figures.render(spec)) == []
    assert figures.check_svg(spec, figures.render(other))  # drawn to a different equation


def test_the_slope_field_description_is_generated_from_the_spec() -> None:
    spec = figures.load_spec(ITEMS / "bc-1-mcq-a-q07.fig.yaml")
    text = figures.describe_slope_field(spec)
    assert len(re.findall(r"y = −?\d: ", text)) == 7 and "flat" in text and "steeply" in text


def test_a_spec_with_an_unknown_field_or_kind_is_refused(tmp_path: Path) -> None:
    good = (FIXTURES / "function-graph.fig.yaml").read_text(encoding="utf-8")
    for name, text in {
        "extra": good + "extra: 1\n",
        "kind": good.replace("kind: function-graph", "kind: bar-chart"),
    }.items():
        path = tmp_path / f"{name}.fig.yaml"
        path.write_text(text, encoding="utf-8")
        with pytest.raises(figures.FigureError):
            figures.load_spec(path)


def test_a_curve_leaving_the_window_is_refused(tmp_path: Path) -> None:
    text = (FIXTURES / "function-graph.fig.yaml").read_text(encoding="utf-8")
    path = tmp_path / "tall.fig.yaml"
    path.write_text(text.replace("y: [-3, 3]", "y: [-1, 1]"), encoding="utf-8")
    with pytest.raises(figures.FigureError, match="outside the window"):
        figures.load_spec(path)


def test_a_spec_expression_outside_the_calculator_subset_is_refused(tmp_path: Path) -> None:
    text = (FIXTURES / "function-graph.fig.yaml").read_text(encoding="utf-8")
    path = tmp_path / "bad.fig.yaml"
    path.write_text(text.replace('"x^3/6-x"', '"x^3/6-sinh(x)"'), encoding="utf-8")
    with pytest.raises(figures.FigureError):
        figures.load_spec(path)


def test_the_region_figure_marks_the_intersection_it_solves() -> None:
    spec = figures.load_spec(ITEMS / "bc-1-mcq-b-q09.fig.yaml")
    svg = figures.render(spec)
    assert 'class="region"' in svg or "region" in svg
    assert figures.check_svg(spec, svg) == []


# -- the third review of #355 (P10, P15): labels, inputs of another kind, generated texts -------


def _pilot(name: str) -> dict[str, Any]:
    return figures.load_spec(ITEMS / f"{name}.fig.yaml")


def test_a_point_label_is_the_points_own_coordinates() -> None:
    spec = _pilot("bc-1-mcq-a-q05")
    spec["points"][2]["label"] = {"text": "(3, 0)"}
    assert figures.spec_problems(spec) == []
    spec["points"][2]["label"] = {"text": "(4, 0)"}
    (problem,) = figures.spec_problems(spec)
    assert "(4, 0)" in problem and "(3, 0)" in problem
    polar = _pilot("bc-1-mcq-b-q11")
    polar["points"][2]["label"] = {"text": "r = 1"}
    assert "is not the point's own coordinates" in figures.spec_problems(polar)[0]
    polar["points"][2]["label"] = {"text": "(r = -1, θ = π)".replace("-", "−")}
    assert figures.spec_problems(polar) == []


@pytest.mark.parametrize(
    ("name", "extra"),
    [
        ("bc-1-mcq-a-q05", {"field": {"expr": "x", "lattice": {"x": [-1, 1], "y": [-1, 1]}}}),
        ("bc-1-mcq-a-q05", {"polar": {"expr": "1", "theta": ["0", "pi"]}}),
        ("bc-1-mcq-a-q07", {"curves": [{"id": "c", "expr": "x", "domain": [-1, 1]}]}),
        ("bc-1-mcq-b-q11", {"axis": {"y": -1}}),
    ],
)
def test_an_input_of_another_kind_is_refused(name: str, extra: dict[str, Any]) -> None:
    spec = {**_pilot(name), **extra}
    assert any("has no" in p for p in figures.spec_problems(spec))


def test_the_description_of_a_graph_is_read_from_its_curve() -> None:
    spec = _pilot("bc-1-mcq-a-q05")
    shape_text = figures.describe_long(spec)
    assert spec.pop("describe") == "shape"
    text = figures.describe_long(spec)
    assert "crosses the x-axis from below to above at x = 0" in text
    assert "crosses the x-axis from above to below at x = 3" in text
    assert "touches the x-axis without crossing it at x = 5" in text
    shape, axis_events, marks = text.split(". The curve y = f′(x) ")
    assert axis_events.startswith("crosses the x-axis")
    assert shape_text == f"{shape}. The curve y = f′(x) {marks}"
    assert "starts at (−1, −6)" in text and "falls to (6, −0.75)" in text
    # an extra curve, a moved mark or another expression changes the text
    for edit in (
        lambda s: s["curves"].append({"id": "b", "data": [[-1, 2], [6, -5]]}),
        lambda s: s["points"][2].update(x=4),
        lambda s: s["curves"][0].update(expr="-x*(x-3)*(x-5)^2/30"),
        lambda s: s["points"].pop(),
    ):
        other = copy.deepcopy(spec)
        edit(other)
        assert figures.describe_long(other) != text or figures.describe_alt(other) != (
            figures.describe_alt(spec)
        )


def test_the_description_of_a_region_and_a_polar_curve_state_the_geometry() -> None:
    region = figures.describe_long(_pilot("bc-1-mcq-b-q09"))
    assert "on the left by the vertical line x = 0" in region
    assert "on the right the two curves meet at" in region and "labelled line y = −2" in region
    polar = figures.describe_long(_pilot("bc-1-mcq-b-q11"))
    assert "r positive from θ = 0 to about 2.3, negative from θ = about 2.3 to about 3.98" in polar
    assert "positive from θ = about 3.98 to 2π." in polar and "6.28" not in polar
    assert "(r = −1, θ = π)" in polar


def _region(upper: str, lower: str, start: Any, end: Any) -> dict[str, Any]:
    spec = _pilot("bc-1-mcq-a-q25")
    for curve, text in zip(spec["curves"], (upper, lower), strict=True):
        curve.update(expr=text, label={**curve["label"], "text": f"y = {text}"})
    spec["region"].update({"from": start, "to": end})
    spec.pop("points")
    return spec


def _bounds(spec: dict[str, Any]) -> str:
    (sentence,) = [s for s in figures.describe_long(spec).split(". ") if "shaded" in s]
    return sentence if sentence.endswith(".") else f"{sentence}."


def test_a_region_end_where_the_curves_meet_is_a_point_not_a_vertical_edge() -> None:
    """#357: a-q25 read "on the left by the vertical line x = 0" for curves that meet at the
    origin, which names the y-axis as the left boundary (the error one distractor is built on).
    An end where the curves meet is given as the meeting point; a vertical line is named only
    where the region has an edge of positive length along it."""
    both = _bounds(_pilot("bc-1-mcq-a-q25"))
    assert "vertical line" not in both and "x = 0" not in both and "x = 9" not in both
    assert both == (
        "The shaded region is bounded above by the curve y = √x and below by the curve "
        "y = x/3; the two curves meet at (0, 0) on the left and (9, 3) on the right, and the "
        "region lies between them."
    )
    # the alt text keeps the extent, which is true of the drawing
    assert "shaded from x = 0 to x = 9" in figures.describe_alt(_pilot("bc-1-mcq-a-q25"))
    # a numeric end where the curves meet is a point too, on either side
    left = _bounds(_region("2*x", "x^2/2", 0, 3))
    assert left.endswith(
        "and on the right by the vertical line x = 3; on the left the two curves meet at (0, 0)."
    )
    assert "x = 0" not in left
    right = _bounds(_region("2*x", "x^2/2", 1, 4))
    assert "on the left by the vertical line x = 1;" in right
    assert right.endswith("on the right the two curves meet at (4, 8).")
    # an intersection end is always a meeting point
    found = _bounds(_region("2*x", "x^2/2", 1, "intersection"))
    assert found.endswith("on the right the two curves meet at (4, 8).")


def test_a_region_with_true_vertical_edges_names_both_lines() -> None:
    spec = _region("4", "x/2", 1, 3)
    assert _bounds(spec) == (
        "The shaded region is bounded above by the curve y = 4, below by the curve y = x/2, on "
        "the left by the vertical line x = 1 and on the right by the vertical line x = 3."
    )
    assert "meet" not in figures.describe_long(spec)
    # a sliver of positive length is still an edge
    assert "vertical line x = 1" in _bounds(_region("x/2 + 0.001", "x/2", 1, 3))


def test_a_rounded_value_in_a_description_says_about() -> None:
    """#357: b-q09 read "on the right by x = 2.5" for an intersection at 2.5035, and b-q11 gave
    the pole crossings 2.3005 and 3.9827 as 2.3 and 3.98, as if exact. A value that two decimals
    change reads "about"; an exact one, or a refined root a few 1e-8 off it, does not."""
    region = figures.describe_long(_pilot("bc-1-mcq-b-q09"))
    assert "on the right the two curves meet at (about 2.5, about 3.5)." in region
    assert "(−1, about 0.61)" in region and "(0, 1)" in region and "(4, 2)" in region
    polar = figures.describe_long(_pilot("bc-1-mcq-b-q11"))
    assert "passes through the pole at θ = about 2.3 and about 3.98" in polar
    graph = figures.describe_long(_pilot("bc-1-mcq-a-q05"))
    assert "a high point at (1, about 1.33)" in graph
    assert "a low point at (3.75, about −0.18)" in graph and "(5, 0)" in graph
    exact = _graph([{"id": "f", "data": [[-3, -1], [0, 2], [3, -1]]}])
    assert "about" not in figures.describe_long(exact)
    assert "(−3, −1), (0, 2) and (3, −1)" in figures.describe_long(exact)
    assert "2 + 3 cos θ" in figures.describe_alt(_pilot("bc-1-mcq-b-q11"))


# -- the final narrow check of #355 (PR #454, c9e4cad1): three inputs of the generator ----


def _graph(
    curves: list[dict[str, Any]], points: list[dict[str, Any]] | None = None
) -> dict[str, Any]:
    spec = {
        "schema_version": 1,
        "id": "bc-1-mcq-a-q99",
        "kind": "function-graph",
        "title": "Graph of a function",
        "window": {"x": [-4, 4], "y": [-4, 4]},
        "grid": {"step": 1},
        "curves": curves,
    }
    if points:
        spec["points"] = points
    return figures.normalize(spec)


def test_a_graph_given_by_data_alone_is_described_from_its_points() -> None:
    """The final check, bug 1: `{id: f, data: [[-3,-1],[0,2],[3,-1]]}` with no marks raised
    `ValueError: min() iterable argument is empty` in `describe_alt`."""
    spec = _graph([{"id": "f", "data": [[-3, -1], [0, 2], [3, -1]]}])
    assert figures.spec_problems(spec) == []
    assert figures.describe_alt(spec) == (
        "Graph of the curve f on the interval from x = −3 to 3, with no marked points."
    )
    assert "(−3, −1), (0, 2) and (3, −1)" in figures.describe_long(spec)
    figures.render(spec)


def test_a_constant_curve_is_level_and_never_rising_or_falling() -> None:
    """Bug 2: `expr: "2"` on [-3, 3] read "starts at (−3, 2), falls to (3, 2)"."""
    spec = _graph([{"id": "f", "expr": "2", "domain": [-3, 3]}])
    text = figures.describe_long(spec)
    assert "starts at (−3, 2), stays level to (3, 2)" in text
    assert "rises" not in text and "falls" not in text


def test_a_polar_radius_that_is_nonnegative_with_a_zero_on_a_sample_is_not_negative() -> None:
    """Bug 3: q11's curve changed to `2+2*cos(x)` (the zero at pi falls exactly on a sample)
    read "r negative from θ = 0 to 6.28"."""
    spec = _pilot("bc-1-mcq-b-q11")
    spec["polar"]["expr"] = "2+2*cos(x)"
    spec["polar"]["label"]["text"] = "r = 2 + 2 cos θ"
    for point, r in zip(spec["points"], [4, 2, 0, 2], strict=True):
        point["r"] = float(r)
        point.pop("label", None)
    assert figures.spec_problems(spec) == []
    text = figures.describe_long(spec)
    assert "negative" not in text.replace("nonnegative", "")
    assert "r nonnegative from θ = 0 to 2π" in text and "positive from" not in text
    assert "passes through the pole at θ = about 3.14" in text
    # a true crossing through a sample is still a sign change (q11 itself, and x on [-1, 1])
    polar = figures.describe_long(_pilot("bc-1-mcq-b-q11"))
    assert "negative from θ = about 2.3 to about 3.98" in polar
    line = figures.describe_long(_graph([{"id": "f", "expr": "x", "domain": [-1, 1]}]))
    assert "crosses the x-axis from below to above at x = 0" in line


# -- the last generator round (PR #454, ec0130a3): zero intervals, level pieces, nonnegative r --


def test_a_zero_interval_is_on_the_axis_and_not_a_crossing() -> None:
    """`x+(abs(x-1)-abs(x+1))/2` on [-2, 2] is 0 on all of [-1, 1]; the description invented a
    crossing at x = 0.25."""
    spec = _graph([{"id": "f", "expr": "x+(abs(x-1)-abs(x+1))/2", "domain": [-2, 2]}])
    text = figures.describe_long(spec)
    assert "lies on the x-axis from x = −1 to x = 1" in text
    assert "crosses" not in text
    assert "rises to (−1, 0), stays level to (1, 0) and rises to (2, 1)" in text


def test_a_data_segment_on_the_axis_is_a_zero_interval_too() -> None:
    spec = _graph([{"id": "f", "data": [[-2, -1], [-1, 0], [1, 0], [2, 1]]}])
    text = figures.describe_long(spec)
    assert "lies on the x-axis from x = −1 to x = 1" in text and "crosses" not in text
    crossing = _graph([{"id": "f", "data": [[-3, -1], [1, 3], [3, 1]]}])
    assert "crosses the x-axis from below to above at x = −2" in figures.describe_long(crossing)
    touching = _graph([{"id": "f", "data": [[-2, 1], [0, 0], [2, 1]]}])
    assert "touches the x-axis without crossing it at x = 0" in figures.describe_long(touching)


def test_equal_endpoints_are_not_a_constant_curve() -> None:
    """`abs(x+1)+abs(x-1)-3` on [-2, 2] falls, is level, then rises; it was read as level."""
    spec = _graph([{"id": "f", "expr": "abs(x+1)+abs(x-1)-3", "domain": [-2, 2]}])
    text = figures.describe_long(spec)
    assert (
        "starts at (−2, 1), falls to (−1, −1), stays level to (1, −1) and rises to (2, 1)" in text
    )
    constant = figures.describe_long(_graph([{"id": "f", "expr": "2", "domain": [-3, 3]}]))
    assert "stays level to (3, 2)" in constant


def test_a_sampled_crossing_is_not_a_zero_interval() -> None:
    """`x^5` on [-1, 1] is below 1e-9 in size for |x| < 0.016, which made a zero interval from
    −0.02 to 0.01; a value is zero only to rounding precision of the curve's own scale."""
    for formula in ("x^5", "x^3", "x"):
        text = figures.describe_long(_graph([{"id": "f", "expr": formula, "domain": [-1, 1]}]))
        assert "crosses the x-axis from below to above at x = 0" in text, formula
        assert "lies on the x-axis" not in text and "stays level" not in text, formula
    interval = figures.describe_long(
        _graph([{"id": "f", "expr": "x+(abs(x-1)-abs(x+1))/2", "domain": [-2, 2]}])
    )
    assert "lies on the x-axis from x = −1 to x = 1" in interval and "crosses" not in interval


# -- the vertex-only long description (free response, #356) ---------------------------------------


def _zigzag(**extra: Any) -> dict[str, Any]:
    spec = _graph([{"id": "f", "data": [[-2, 2], [0, -2], [2, -2], [4, 2]]}])
    spec.update(extra)
    return spec


def test_the_default_long_description_of_a_data_curve_still_names_the_crossings() -> None:
    """The option is per figure: a spec without it reads exactly as before, so the hash of every
    multiple-choice figure is unchanged."""
    text = figures.describe_long(_zigzag())
    assert "crosses the x-axis from above to below at x = -1" in text.replace("−", "-")
    assert "crosses the x-axis from below to above at x = 3" in text


def test_a_vertex_only_description_lists_the_points_and_the_segment_shapes() -> None:
    spec = _zigzag(describe="vertices")
    assert figures.spec_problems(spec) == []
    text = figures.describe_long(spec)
    assert "drawn through the points (−2, 2), (0, −2), (2, −2) and (4, 2)" in text
    assert (
        "falls from (−2, 2) to (0, −2), stays level from (0, −2) to (2, −2) "
        "and rises from (2, −2) to (4, 2)"
    ) in text
    for word in ("cross", "touch", "x-axis", "above", "below", "positive", "negative"):
        assert word not in text
    assert figures.describe_alt(spec) == figures.describe_alt(_zigzag())
    figures.render(spec)


def test_the_committed_free_response_figure_uses_the_vertex_only_description() -> None:
    spec = figures.load_spec(ITEMS / "bc-1-frq-b-q01.fig.yaml")
    assert spec["describe"] == "vertices"
    assert "x-axis" not in figures.describe_long(spec)
    assert figures.check_svg(spec, (ITEMS / "bc-1-frq-b-q01.svg").read_text(encoding="utf-8")) == []


@pytest.mark.parametrize(
    "spec",
    [
        _graph([{"id": "f", "expr": "x", "domain": [-1, 1]}]),
        _zigzag(kind="region"),
    ],
    ids=["an expression curve", "a region"],
)
def test_the_vertex_only_option_needs_a_graph_drawn_through_points(spec: dict[str, Any]) -> None:
    spec["describe"] = "vertices"
    assert any("describe: vertices" in p for p in figures.spec_problems(spec))
