"""Figure, binding and recomputation controls for BC-2 Part B q10 and q13."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy import bc_figures as figures
from apcy import bc_items
from bc2_mcq_b10 import B10, B13, CHECKS, records
from bc_machine_forms import CheckFailure, load, spec_of
from bc_mutations import mutants

ITEMS = Path("items/calculus-bc/bc-2")
SVG = "{http://www.w3.org/2000/svg}"


@pytest.mark.parametrize("item_id", [B10, B13])
def test_generated_assets_and_accessible_text(item_id: str) -> None:
    figure = load(item_id)["figure"]
    spec_path, svg_path = (ITEMS / figure[field] for field in ("spec", "svg"))
    spec = figures.load_spec(spec_path)
    assert figures.check_files(spec_path, svg_path) == []
    assert figure["alt"] == figures.describe_alt(spec)
    assert figure["long_description"] == figures.describe_long(spec)
    root = ET.fromstring(svg_path.read_text(encoding="utf-8"))
    assert root.findtext(f"{SVG}desc") == figure["long_description"]


def test_panels_share_grid_and_keep_labels_with_their_curves() -> None:
    item = load(B10)
    spec = figures.load_spec(ITEMS / item["figure"]["spec"])
    svg = figures.render(spec)
    panels = ET.fromstring(svg).findall(f"{SVG}g")
    assert [panel.attrib["id"] for panel in panels] == [f"graph-{letter}" for letter in "ABCD"]
    assert len({panel.attrib["transform"] for panel in panels}) == 4
    expected_x = [panel.find(f"{SVG}polyline").attrib["points"].split() for panel in panels]
    assert all(
        [pair.partition(",")[0] for pair in points]
        == [pair.partition(",")[0] for pair in expected_x[0]]
        for points in expected_x
    )
    for letter, panel in zip("ABCD", panels, strict=True):
        assert panel.findtext(f"{SVG}text") == letter
        assert panel.find(f"{SVG}polyline").get("data-curve") == letter.lower()
        assert f"{letter}:" in item["figure"]["long_description"]
    assert figures.check_svg(spec, svg.replace(">C</text>", ">D</text>", 1))


def test_diagram_spans_connect_at_the_labeled_vertices() -> None:
    spec = figures.load_spec(ITEMS / load(B13)["figure"]["spec"])
    svg = figures.render(spec)
    root = ET.fromstring(svg)
    for name, segment in spec["segments"].items():
        line = root.find(f"{SVG}line[@id='segment-{name}']")
        for end, index in (("from", 1), ("to", 2)):
            vertex = root.find(f"{SVG}circle[@id='vertex-{segment[end]}']")
            assert (line.get(f"x{index}"), line.get(f"y{index}")) == (
                vertex.get("cx"),
                vertex.get("cy"),
            )
        if "label" in segment:
            assert root.findtext(f"{SVG}text[@id='label-{name}']") == segment["label"]["text"]
    assert figures.check_svg(spec, svg.replace(">12 cm</text>", ">24 cm</text>", 1))


@pytest.mark.parametrize(
    ("item_id", "section", "key", "value", "error"),
    [
        (B10, "graphs", "E", "x", "unknown field"),
        (B10, "graphs", "C", "exp(30*x)", "outside the window"),
        (B13, "segments", "cord-left", {"from": "Z", "to": "P"}, "must name vertices"),
        (B13, "segments", "cord-left", {"from": "A", "to": "P", "curved": True}, "unknown field"),
    ],
)
def test_composed_specs_are_closed_and_checked(
    tmp_path: Path,
    item_id: str,
    section: str,
    key: str,
    value: Any,
    error: str,
) -> None:
    spec = spec_of(load(item_id))
    spec[section][key] = value
    path = tmp_path / "mutated.fig.yaml"
    path.write_text(yaml.safe_dump(spec), encoding="utf-8")
    with pytest.raises(figures.FigureError, match=error):
        figures.load_spec(path)


def test_records_keep_editorial_and_exact_status() -> None:
    got = records()
    assert got[B10]["kind"] == "none" and got[B10]["result"] == "n/a"
    assert got[B10]["calc_path"] == "pending"
    assert got[B13]["kind"] == "exact" and got[B13]["reference"] == "34"
    assert got[B13]["result"] == "pass"


@pytest.mark.parametrize("item_id", [B10, B13])
def test_number_role_and_task_mutations_fail(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    item_id: str,
) -> None:
    item = load(item_id)
    spec = spec_of(item)
    monkeypatch.chdir(tmp_path)
    item_path = ITEMS / f"{item_id}.yaml"
    spec_path = ITEMS / item["figure"]["spec"]
    spec_path.parent.mkdir(parents=True)
    for label, changed, changed_spec in mutants(item, spec, options=True):
        item_path.write_text(yaml.safe_dump(changed), encoding="utf-8")
        spec_path.write_text(yaml.safe_dump(changed_spec), encoding="utf-8")
        if not label.startswith("options."):
            assert bc_items.param_problems(changed, ITEMS), label
        with pytest.raises(CheckFailure):
            CHECKS[item_id]()


@pytest.mark.parametrize(
    ("item_id", "section", "key", "field", "value", "error"),
    [
        (B10, "window", None, "x", [1, 3], "window must show the intercept"),
        (B13, "vertices", "P", "x", 7, "diagram geometry"),
        (B13, "segments", "slot-left", "to", "R", "figure input.*segments.slot-left.to"),
    ],
)
def test_cropping_geometry_and_segment_roles_are_guarded(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    item_id: str,
    section: str,
    key: str | None,
    field: str,
    value: Any,
    error: str,
) -> None:
    item = load(item_id)
    spec = spec_of(item)
    target = spec[section] if key is None else spec[section][key]
    target[field] = value
    monkeypatch.chdir(tmp_path)
    spec_path = ITEMS / item["figure"]["spec"]
    spec_path.parent.mkdir(parents=True)
    spec_path.write_text(yaml.safe_dump(spec), encoding="utf-8")
    (ITEMS / f"{item_id}.yaml").write_text(yaml.safe_dump(item), encoding="utf-8")
    with pytest.raises(CheckFailure, match=error):
        CHECKS[item_id]()
