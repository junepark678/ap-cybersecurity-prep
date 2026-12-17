"""Checks for the clean UI spec of the exam shell and Section I."""

import json
import re
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
YAML_PATH = ROOT / "specs/ui/requirements-shell.yaml"
SCHEMA_PATH = ROOT / "specs/ui/requirements-shell.schema.json"
MD_PATH = ROOT / "specs/ui/shell-and-section-1.md"

SCOPE_AREAS = [
    "FRAME", "TYPE", "HEAD", "TIMER", "QCOL", "QBAR", "CHOICE",
    "SPLIT", "FOOT", "NAV", "REVIEW", "DIR", "FOCUS", "SEP",
]
HEX = re.compile(r"#[0-9a-fA-F]{6}\b")


@pytest.fixture(scope="module")
def spec() -> dict:
    return yaml.safe_load(YAML_PATH.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def markdown() -> str:
    return MD_PATH.read_text(encoding="utf-8")


def unknowns_section(markdown: str) -> str:
    return markdown[markdown.index("\n## Unknowns") :]


def test_schema_is_valid_and_yaml_conforms(spec: dict) -> None:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    errors = list(Draft202012Validator(schema).iter_errors(spec))
    assert not errors, [f"{list(e.absolute_path)}: {e.message}" for e in errors]


def test_ids_unique_and_match_area(spec: dict) -> None:
    ids = [item["id"] for item in spec["requirements"]]
    assert len(ids) == len(set(ids))
    for item in spec["requirements"]:
        assert item["id"].split("-")[1] == item["area"]


def test_every_scope_area_has_a_requirement(spec: dict) -> None:
    present = {item["area"] for item in spec["requirements"]}
    assert present == set(SCOPE_AREAS)


def test_measured_requirements_are_complete(spec: dict) -> None:
    measured = [item for item in spec["requirements"] if item["basis"] == "measured"]
    assert measured
    for item in measured:
        for key in ("value", "unit", "tolerance", "source"):
            assert key in item, f"{item['id']} lacks {key}"
        assert item["viewport"] == "reference_viewport"


def test_viewport_is_stated_once(spec: dict) -> None:
    assert list(spec).count("reference_viewport") == 1
    viewport = spec["reference_viewport"]
    assert viewport["device_scale"] > 0
    assert sum(item.get("viewport") is not None for item in spec["requirements"]) > 0


def test_controls_have_label_states_and_activation(spec: dict) -> None:
    controls = [item for item in spec["requirements"] if item["kind"] == "control"]
    assert len(controls) >= 15
    for item in controls:
        assert item["label"] and item["states"] and item["activation"], item["id"]
        assert len(item["label"].split()) <= 5, item["id"]


def test_labels_are_short(spec: dict) -> None:
    for item in spec["requirements"]:
        if "label" in item:
            assert len(item["label"].split()) <= 5, item["id"]
            assert not item["label"].rstrip().endswith("."), item["id"]


def test_third_party_never_backs_a_value(spec: dict) -> None:
    for item in spec["requirements"]:
        if item.get("source") == "THIRD-PARTY":
            assert item["basis"] == "unverified", item["id"]
            assert "value" not in item, item["id"]


def test_no_images_code_or_reference_paths(markdown: str) -> None:
    combined = markdown + "\n" + YAML_PATH.read_text(encoding="utf-8")
    assert "```" not in markdown
    assert not re.search(r"!\[[^\]]*\]\(", markdown)
    assert "http://" not in combined and "https://" not in combined
    for forbidden in ("bluebook-refs", "scratchpad", "clones/", ".png", ".jpg", "<style", "<svg"):
        assert forbidden not in combined, forbidden
    assert not re.search(r"College Board|Bluebook|Advanced Placement", combined, re.IGNORECASE)


def test_unknowns_cover_every_open_item(spec: dict, markdown: str) -> None:
    section = unknowns_section(markdown)
    for item in spec["requirements"]:
        open_item = item["basis"] in ("unknown", "unverified")
        open_state = any(
            state.get("basis") in ("unknown", "unverified") for state in item.get("states", [])
        )
        if open_item or open_state:
            assert item["id"] in section, f"{item['id']} missing from Unknowns"


@pytest.mark.parametrize(
    "required_ids",
    [
        ["UI-CHOICE-06"],  # selected-choice appearance
        ["UI-CHOICE-07"],  # hover states
        ["UI-SPLIT-04"],  # split-pane divider behaviour
        ["UI-DIR-06"],  # directions screen before the first question
        ["UI-REVIEW-03"],  # review page guidance text
        ["UI-NAV-09"],  # navigator answered-cell colour
    ],
)
def test_required_unknowns_are_listed(spec: dict, markdown: str, required_ids: list[str]) -> None:
    by_id = {item["id"]: item for item in spec["requirements"]}
    for requirement_id in required_ids:
        assert by_id[requirement_id]["basis"] in ("unknown", "unverified")
        assert requirement_id in unknowns_section(markdown)


def test_separator_records_placement_and_function_only(spec: dict, markdown: str) -> None:
    separator = [item for item in spec["requirements"] if item["area"] == "SEP"]
    assert len(separator) >= 2
    for item in separator:
        assert not HEX.search(json.dumps(item)), item["id"]
    start = markdown.index("## 12. Decorative separator")
    end = markdown.index("\n## Unknowns")
    section = markdown[start:end]
    assert not HEX.search(section)
    assert "own colour sequence" in section and "own" in section
    # No colour sequence or dash-length list anywhere that mentions dashes by size.
    for text in (markdown, YAML_PATH.read_text(encoding="utf-8")):
        for line in text.splitlines():
            lowered = line.lower()
            if "dash" in lowered and ("separator" in lowered or "rule" in lowered):
                assert not HEX.search(line)
                assert not re.search(r"\d+\s*(?:px)?\s*(?:dash|gap)", lowered)
