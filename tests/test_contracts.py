"""Contract tests: fixtures, seeded defects, block coverage, question-only packages."""

from __future__ import annotations

import copy
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
from apcy import blocks as blk
from apcy import package as pkg
from apcy.schemas import schema_errors
from apcy.validate import Report, validate_path
from apcy.yamlio import load_json, load_yaml
from helpers import FIXTURES, copy_fixture, edit_yaml, run_validate

DOC = Path("docs/contracts.md")


def test_fixtures_validate_through_the_command_line() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "apcy.cli", "validate", "exams/fixtures"],
        capture_output=True,
        text=True,
        check=False,
        env={"PYTHONPATH": "tools", "PATH": ""},
    )
    assert result.returncode == 0, result.stderr
    assert "fx-mini" in result.stdout and "fx-full" in result.stdout


def test_fixtures_have_no_problems() -> None:
    assert run_validate(FIXTURES) == []


# -- seeded defects ----------------------------------------------------------


def _drop_option(d: dict[str, Any]) -> None:
    del d["options"]["D"]


def _bad_key(d: dict[str, Any]) -> None:
    d["key"] = "E"


def _dangling_set(d: dict[str, Any]) -> None:
    d["set_id"] = "fx-mini-s09"
    d["stimulus"] = {"ref": "fx-mini-s09"}


def _lo_outside_topic(d: dict[str, Any]) -> None:
    d["lo"] = "2.1.3"


def _unknown_block(d: dict[str, Any]) -> None:
    d["stem"][0]["type"] = "banner"


def _no_runner_up(d: dict[str, Any]) -> None:
    d["judgment"] = True
    d["runner_up"] = None


def _missing_runner_up_key(d: dict[str, Any]) -> None:
    d["judgment"] = True
    d.pop("runner_up", None)


def _row_missing(d: dict[str, Any]) -> None:
    d["parts"][0]["evidence_rows"][0]["row"] = 99


def _points_two(d: dict[str, Any]) -> None:
    d["parts"][0]["earn_rules"][0]["points"] = 2


def _version(d: dict[str, Any]) -> None:
    d["schema_version"] = 2


def _quoted_anchor(d: dict[str, Any]) -> None:
    d["calibration_anchor"] = "a quoted sentence from somewhere"


def _runner_is_key(d: dict[str, Any]) -> None:
    d["judgment"] = True
    d["runner_up"] = {"option": d["key"], "why": "same as key"}


def _artifacts_wrong(d: dict[str, Any]) -> None:
    d["artifacts"] = ["log", "table"]


def _wide_row(d: dict[str, Any]) -> None:
    d["stimulus"]["blocks"][0]["rows"][0].append("extra")


def _missing_figure(d: dict[str, Any]) -> None:
    d["stimulus"]["blocks"][0]["src"] = "figures/nope.svg"


SEEDS = [
    ("missing option", "items/q03.yaml", _drop_option, "q03.yaml: options: 'D' is a required"),
    ("key outside A-D", "items/q01.yaml", _bad_key, "q01.yaml: key: 'E' is not one of"),
    ("dangling set_id", "items/q06.yaml", _dangling_set, "q06.yaml: set_id: no stimulus record"),
    (
        "lo outside topic",
        "items/q01.yaml",
        _lo_outside_topic,
        "q01.yaml: lo: lo 2.1.3 does not belong",
    ),
    ("unknown block type", "items/q01.yaml", _unknown_block, "q01.yaml: stem[0].type: 'banner'"),
    ("judgment without runner_up", "items/q02.yaml", _no_runner_up, "q02.yaml: runner_up"),
    (
        "judgment with runner_up absent",
        "items/q02.yaml",
        _missing_runner_up_key,
        "q02.yaml: (whole file): 'runner_up' is a required",
    ),
    (
        "FRQ row citation",
        "frq.yaml",
        _row_missing,
        "frq.yaml: parts[0].evidence_rows[0]: row 99 does not exist",
    ),
    (
        "points not 0 or 1",
        "frq.yaml",
        _points_two,
        "frq.yaml: parts[0].earn_rules[0].points: 2 is not one of",
    ),
    (
        "unknown schema_version",
        "manifest.yaml",
        _version,
        "manifest.yaml: schema_version: unknown schema_version 2",
    ),
    (
        "unknown schema_version in item",
        "items/q05.yaml",
        _version,
        "q05.yaml: schema_version: unknown",
    ),
    ("quoted calibration anchor", "items/q01.yaml", _quoted_anchor, "q01.yaml: calibration_anchor"),
    ("runner-up equals key", "items/q01.yaml", _runner_is_key, "q01.yaml: runner_up.option"),
    ("artifacts mismatch", "items/q03.yaml", _artifacts_wrong, "q03.yaml: artifacts: declared"),
    ("table row width", "items/q04.yaml", _wide_row, "q04.yaml: stimulus.blocks[0].rows[0]"),
    ("missing figure file", "items/q05.yaml", _missing_figure, "q05.yaml: stimulus.blocks[0].src"),
]


@pytest.mark.parametrize(
    ("label", "relative", "change", "expected"), SEEDS, ids=[s[0] for s in SEEDS]
)
def test_seeded_defect_names_file_and_field(
    tmp_path: Path, label: str, relative: str, change: Any, expected: str
) -> None:
    root = copy_fixture(tmp_path)
    edit_yaml(root / relative, change)
    errors = run_validate(root)
    assert any(expected in error for error in errors), (expected, errors)


def test_repeated_yaml_key_is_rejected(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path)
    path = root / "items" / "q02.yaml"
    text = path.read_text(encoding="utf-8")
    path.write_text(text.replace("key: D\n", "key: D\nkey: A\n", 1), encoding="utf-8")
    errors = run_validate(root)
    assert any("q02.yaml" in e and "repeated key 'key'" in e for e in errors), errors


def test_dangling_stimulus_ref_without_set_id(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path)
    edit_yaml(root / "items" / "q06.yaml", lambda d: d.update(stimulus={"ref": "fx-mini-s09"}))
    errors = run_validate(root)
    assert any("q06.yaml" in e and "fx-mini-s09" in e for e in errors), errors


def test_package_must_match_records(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path)
    edit_yaml(root / "items" / "q02.yaml", lambda d: d["stem"][0].update(text="changed"))
    errors = run_validate(root)
    assert any("package.json" in e and "does not match" in e for e in errors), errors


def test_unknown_files_and_empty_directories_fail(tmp_path: Path) -> None:
    (tmp_path / "empty").mkdir()
    assert any("nothing to validate" in e for e in run_validate(tmp_path / "empty"))
    note = tmp_path / "notes.txt"
    note.write_text("x", encoding="utf-8")
    assert run_validate(note)


# -- coverage ---------------------------------------------------------------


def _all_blocks(root: Path) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []

    def walk(value: Any) -> None:
        if isinstance(value, dict):
            if (
                "type" in value
                and isinstance(value["type"], str)
                and value["type"]
                in ("paragraph", "list", "code", "log", "table", "figure", "message", "excerpt")
            ):
                found.append(value)
            for child in value.values():
                walk(child)
        elif isinstance(value, list):
            for child in value:
                walk(child)

    for path in sorted(root.rglob("*.yaml")):
        walk(load_yaml(path))
    return found


def test_every_block_kind_appears_in_the_fixtures() -> None:
    blocks = _all_blocks(FIXTURES)
    types = {b["type"] for b in blocks}
    assert types == {"paragraph", "list", "code", "log", "table", "figure", "message", "excerpt"}
    assert {b["style"] for b in blocks if b["type"] == "list"} == {"ordered", "unordered"}
    assert {b.get("variant", "code") for b in blocks if b["type"] == "code"} == {"code", "terminal"}
    assert any(b["type"] == "table" and b.get("row_numbers") for b in blocks)
    runs = []
    for b in blocks:
        if b["type"] == "paragraph" and isinstance(b["text"], list):
            runs += [r for r in b["text"] if isinstance(r, dict)]
    assert {"em", "code"} <= {k for r in runs for k in r}


def test_mini_fixture_shape() -> None:
    root = FIXTURES / "fx-mini"
    items = [load_yaml(p) for p in sorted((root / "items").glob("q*.yaml"))]
    assert len(items) == 8
    inline = [i for i in items if isinstance(i["stimulus"], dict) and "blocks" in i["stimulus"]]
    kinds = {b["type"] for i in inline for b in i["stimulus"]["blocks"]}
    assert {"log", "table", "figure"} <= kinds
    assert sum(1 for i in items if i["stimulus"] is None) == 2  # the two stem-only questions
    assert [i["number"] for i in items if i["set_id"]] == [6, 7, 8]
    frq = load_yaml(root / "frq.yaml")
    assert len(frq["sources"]) == 3
    assert [p["part"] for p in frq["parts"]] == ["A", "B"]


def test_full_fixture_shape() -> None:
    root = FIXTURES / "fx-full"
    items = [load_yaml(p) for p in sorted((root / "items").glob("q*.yaml"))]
    assert len(items) == 60
    sizes: dict[str, int] = {}
    for item in items:
        if item["set_id"]:
            sizes[item["set_id"]] = sizes.get(item["set_id"], 0) + 1
    assert sorted(sizes.values()) == [2, 3, 4]
    frq = load_yaml(root / "frq.yaml")
    assert len(frq["sources"]) == 6
    assert sorted({p["part"] for p in frq["parts"]}) == ["A", "B", "C", "D", "E"]
    total = sum(r["points"] for p in frq["parts"] for r in p["earn_rules"])
    assert total == sum(p["points"] for p in frq["parts"]) == 14
    package = load_json(root / "package.json")
    assert len(package["section1"]["questions"]) == 60
    assert len(package["answers"]["keys"]) == 60
    assert sum(p["points"] for p in package["section2"]["parts"]) == 14


def test_stress_cases_exist_where_the_contract_says() -> None:
    for name, log_q, table_q, wrap_q, markup_q in (
        ("fx-mini", 3, 4, 1, 2),
        ("fx-full", 5, 15, 35, 45),
    ):
        root = FIXTURES / name / "items"
        log_item = load_yaml(root / f"q{log_q:02d}.yaml")
        lines = [r["text"] for r in log_item["stimulus"]["blocks"][0]["rows"]]
        assert max(len(line) for line in lines) == 200
        table = load_yaml(root / f"q{table_q:02d}.yaml")["stimulus"]["blocks"][0]
        assert len(table["columns"]) == 9
        wrap = load_yaml(root / f"q{wrap_q:02d}.yaml")
        stem_text = "".join(str(b.get("text", "")) for b in wrap["stem"])
        assert len(stem_text) >= 600
        assert all(len(str(o[0]["text"])) >= 300 for o in wrap["options"].values())
        markup = load_yaml(root / f"q{markup_q:02d}.yaml")
        code = [b for b in markup["stem"] if b["type"] == "code"][0]["text"]
        assert "<script>" in code and "**" in code and "&amp;" in code
        text = DOC.read_text(encoding="utf-8")
        for number in (log_q, table_q, wrap_q, markup_q):
            assert f"| {name} | {number} |" in text, (name, number)


# -- question-only packages -------------------------------------------------


@pytest.mark.parametrize("name", ["fx-mini", "fx-full"])
def test_answers_can_be_removed(name: str) -> None:
    package = load_json(FIXTURES / name / "package.json")
    assert schema_errors("exam-package", package) == []
    stripped = pkg.question_part(package)
    assert "answers" not in stripped
    assert schema_errors("exam-package-questions", stripped) == []
    assert schema_errors("exam-package", stripped)  # the full schema needs answers


FORBIDDEN_OUTSIDE_ANSWERS = {
    "key",
    "explanation",
    "option_evidence",
    "skill",
    "skill_category",
    "lo",
    "ek",
    "unit",
    "topic",
    "difficulty",
    "review_note",
    "misconception_tags",
    "runner_up",
    "judgment",
    "alignment",
    "scoring",
    "answers",
}


def _walk_names(value: Any, found: set[str]) -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            found.add(key)
            _walk_names(child, found)
    elif isinstance(value, list):
        for child in value:
            _walk_names(child, found)


@pytest.mark.parametrize("name", ["fx-mini", "fx-full"])
def test_question_part_carries_no_answer_material(name: str) -> None:
    package = load_json(FIXTURES / name / "package.json")
    names: set[str] = set()
    _walk_names(pkg.question_part(package), names)
    assert not names & FORBIDDEN_OUTSIDE_ANSWERS


def _inject(path: list[Any], key: str, value: Any):
    def change(data: dict[str, Any]) -> None:
        node = data
        for step in path:
            node = node[step]
        node[key] = value

    return change


LEAKS = [
    ("key", ["section1", "questions", 0], "key", "A"),
    (
        "explanation",
        ["section1", "questions", 0],
        "explanation",
        [{"type": "paragraph", "text": "x"}],
    ),
    (
        "option evidence",
        ["section1", "questions", 0],
        "option_evidence",
        {"A": "x", "B": "x", "C": "x", "D": "x"},
    ),
    ("skill tag", ["section1", "questions", 0], "skill", "SC1.1"),
    ("lo tag", ["section1", "questions", 0], "lo", "1.1.1"),
    ("review note", ["section1", "questions", 0], "review_note", "x"),
    ("difficulty", ["section1", "questions", 0], "difficulty", "easy"),
    ("review note in a stimulus", ["section1", "stimuli", 0], "review_note", "x"),
    ("lo tag in a part", ["section2", "parts", 0], "lo", ["1.1.1"]),
    ("skill in a source", ["section2", "sources", 0], "skill", "SC1.1"),
    ("key at top level", [], "key", "A"),
    ("whole answers object", [], "answers", {}),
]


@pytest.mark.parametrize(("label", "path", "key", "value"), LEAKS, ids=[x[0] for x in LEAKS])
def test_question_only_schema_rejects_leaks(
    label: str, path: list[Any], key: str, value: Any
) -> None:
    package = pkg.question_part(load_json(FIXTURES / "fx-mini" / "package.json"))
    _inject(path, key, value)(package)
    errors = schema_errors("exam-package-questions", package)
    assert errors, label
    assert any(key in message for _, message in errors), errors


# -- hashes -------------------------------------------------------------------


def _load_records(name: str):
    root = FIXTURES / name
    items = [load_yaml(p) for p in sorted((root / "items").glob("q*.yaml"))]
    stimuli = {
        d["id"]: d for d in (load_yaml(p) for p in sorted((root / "stimuli").glob("*.yaml")))
    }
    return items, stimuli, load_yaml(root / "frq.yaml")


def test_hash_ignores_administrative_fields_and_tracks_content() -> None:
    items, stimuli, frq = _load_records("fx-mini")
    base = [pkg.item_hash(i, stimuli) for i in items]
    changed = copy.deepcopy(items)
    changed[0]["review_note"] = "a note"
    changed[0]["est_seconds"] += 1
    changed[0]["calibration_anchor"] = "anchor-1"
    assert [pkg.item_hash(i, stimuli) for i in changed] == base
    changed[0]["options"]["A"][0]["text"] = "different"
    after = [pkg.item_hash(i, stimuli) for i in changed]
    assert after[0] != base[0] and after[1:] == base[1:]
    shared = copy.deepcopy(stimuli)
    shared["fx-mini-s01"]["blocks"][0]["body"][0]["text"] = "different"
    after = [pkg.item_hash(i, shared) for i in items]
    assert [a != b for a, b in zip(after, base, strict=True)] == [False] * 5 + [True] * 3


def test_frq_hash_ignores_notes() -> None:
    _, _, frq = _load_records("fx-mini")
    base = pkg.frq_hash(frq)
    other = copy.deepcopy(frq)
    other["parts"][0]["notes"] = "scorer note"
    assert pkg.frq_hash(other) == base
    other["parts"][0]["earn_rules"][0]["text"] = "different"
    assert pkg.frq_hash(other) != base


def test_blocks_helpers() -> None:
    table = {
        "type": "table",
        "columns": ["a"],
        "rows": [["1"], ["2"]],
        "row_numbers": True,
        "first_row": 5,
    }
    assert blk.row_numbers([table]) == [5, 6]
    assert blk.check_unique_rows([table, table], "x")
    report = Report()
    validate_path(FIXTURES / "fx-mini" / "manifest.yaml", report)
    assert report.errors == []


# -- documentation ------------------------------------------------------------


def _property_names(node: Any, found: set[str]) -> None:
    if isinstance(node, dict):
        for key, child in node.items():
            if key == "properties" and isinstance(child, dict):
                found.update(child)
            _property_names(child, found)
    elif isinstance(node, list):
        for child in node:
            _property_names(child, found)


def test_contracts_document_every_schema_field() -> None:
    import json

    names: set[str] = set()
    for path in sorted(Path("schemas").glob("*.schema.json")):
        _property_names(json.loads(path.read_text(encoding="utf-8")), names)
    text = DOC.read_text(encoding="utf-8")
    missing = sorted(n for n in names if len(n) > 1 and f"`{n}`" not in text)
    assert missing == []


def test_item_hash_column_matches_the_recipe() -> None:
    text = DOC.read_text(encoding="utf-8")
    section = text.split("## Item record", 1)[1].split("## Stimulus record", 1)[0]
    hashed = set()
    for line in section.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 3 and cells[0].startswith("`") and cells[1] in ("yes", "no"):
            if cells[1] == "yes":
                hashed.add(cells[0].strip("`"))
    assert hashed == set(pkg.ITEM_HASH_FIELDS)
