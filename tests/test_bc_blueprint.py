"""Calculus BC blueprints: constants, schemas, the bc-1 plan, batch rules and the command line."""

from __future__ import annotations

import ast
import copy
import itertools
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
from apcy import bc_blueprint as bp
from apcy import bc_blueprint_constants as K
from apcy import keyrules
from apcy.blueprint_cli import blueprint_main
from apcy.schemas import SCHEMA_NAMES
from apcy.yamlio import load_json, load_yaml

BC = Path("blueprints/calculus-bc")
CONSTANTS = Path("tools/apcy/bc_blueprint_constants.py")
RULES_DOC = Path("docs/drafting/calculus-bc-blueprint-rules.md")
SPEC_FILES = {
    "bc-draft": Path("specs/calculus/bc-draft.md"),
    "bc-tech": Path("specs/calculus/bc-tech.md"),
}
BC_SCHEMAS = ("bc-blueprint", "bc-strands", "bc-profile-expectation", "bc-checks")
MARKER = re.compile(r"^#\s*(FACT|PRACTICE|DERIVED)\b")


def run_cli(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str, str]:
    code = blueprint_main(["bc", *argv])
    captured = capsys.readouterr()
    return code, captured.out, captured.err


@pytest.fixture(scope="module")
def strands() -> bp.Strands:
    loaded, errors = bp.load_strands(BC / "strands.yaml")
    assert errors == [] and loaded is not None
    return loaded


@pytest.fixture(scope="module")
def bc1() -> dict[str, Any]:
    data = load_yaml(BC / "bc-1.yaml")
    assert isinstance(data, dict)
    return data


def clone(form: dict[str, Any], number: int) -> dict[str, Any]:
    text = json.dumps(form).replace("bc-1", f"bc-{number}")
    return json.loads(text)


def rules_of(violations: list[Any]) -> set[str]:
    return {v.rule for v in violations}


# -- constants ----------------------------------------------------------------------------------


def _assignment_lines() -> list[tuple[str, int]]:
    tree = ast.parse(CONSTANTS.read_text(encoding="utf-8"))
    found = []
    for node in tree.body:
        if isinstance(node, ast.Assign):
            names = [t.id for t in node.targets if isinstance(t, ast.Name)]
            found.append((names[0], node.lineno))
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            found.append((node.target.id, node.lineno))
    return found


def test_every_constant_carries_a_provenance_marker() -> None:
    lines = CONSTANTS.read_text(encoding="utf-8").splitlines()
    unmarked = []
    for name, lineno in _assignment_lines():
        index = lineno - 2
        block = []
        while index >= 0 and lines[index].strip():
            block.append(lines[index])
            index -= 1
        if not any(MARKER.match(line) for line in block):
            unmarked.append(name)
    assert unmarked == []


def test_fact_markers_name_real_spec_lines() -> None:
    text = CONSTANTS.read_text(encoding="utf-8")
    counts = {
        name: len(path.read_text(encoding="utf-8").splitlines())
        for name, path in SPEC_FILES.items()
    }
    found = 0
    for match in re.finditer(r"^# FACT (bc-draft|bc-tech)\.md:([0-9,\- ]+?)(?::|$)", text, re.M):
        found += 1
        for first, last in re.findall(r"(\d+)(?:-(\d+))?", match.group(2)):
            end = int(last or first)
            assert 1 <= int(first) <= end <= counts[match.group(1)], match.group(0)
    assert found >= 10


def test_unit_vector_is_the_only_allocation_inside_every_band() -> None:
    bands = [K.UNIT_BANDS[unit] for unit in range(1, 11)]
    solutions = [
        counts
        for counts in itertools.product(*(range(lo, hi + 1) for lo, hi in bands))
        if sum(counts) == K.MCQ_COUNT
    ]
    assert solutions == [K.UNIT_VECTOR]


def test_bands_are_the_ceiling_and_floor_of_the_certified_percentages() -> None:
    for unit, (low, high) in K.UNIT_WEIGHT_PERCENT.items():
        lo, hi = K.UNIT_BANDS[unit]
        assert lo >= low * K.MCQ_COUNT / 100 > lo - 1
        assert hi <= high * K.MCQ_COUNT / 100 < hi + 1


def test_module_table_matches_the_spec_totals() -> None:
    assert sum(m["count"] for m in K.MODULES.values() if m["kind"] == "choice") == 42
    assert sum(m["count"] for m in K.MODULES.values() if m["kind"] == "paper") == 6
    assert sum(m["minutes"] for m in K.MODULES.values()) == 190
    assert sum(m["weight_tenths"] for m in K.MODULES.values()) in (999, 1000)


def test_spec_facts_cited_by_the_rules_document_exist() -> None:
    text = RULES_DOC.read_text(encoding="utf-8")
    for name, first, last in re.findall(r"`(bc-draft|bc-tech)\.md:(\d+)(?:-(\d+))?", text):
        total = len(SPEC_FILES[name].read_text(encoding="utf-8").splitlines())
        assert 1 <= int(first) <= int(last or first) <= total


# -- schemas and data files ---------------------------------------------------------------------


def test_schemas_are_registered_and_closed() -> None:
    for name in BC_SCHEMAS:
        assert name in SCHEMA_NAMES
        schema = load_json(Path("schemas") / f"{name}.schema.json")
        assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"

        def objects(node: Any) -> list[dict[str, Any]]:
            found = []
            if isinstance(node, dict):
                if "properties" in node:
                    found.append(node)
                for child in node.values():
                    found += objects(child)
            elif isinstance(node, list):
                for child in node:
                    found += objects(child)
            return found

        for obj in objects(schema):
            assert obj.get("additionalProperties") is False, name


def test_profile_and_strands_are_valid() -> None:
    assert bp.load_profile(BC / "profile.yaml") == []
    loaded, errors = bp.load_strands(BC / "strands.yaml")
    assert errors == [] and loaded is not None
    assert len(loaded) == 74
    with_topics = {s: r["topic_ids"] for s, r in loaded.items() if r["topic_ids"]}
    assert set(with_topics) == {
        "u6-parts",
        "u6-partial-fractions",
        "u6-improper",
        "u7-euler",
        "u7-logistic",
        "u8-arc-length",
    }
    assert {r["scope"] for r in loaded.values()} == {"ab", "bc-only"}
    assert all(r["scope"] == "bc-only" for r in loaded.values() if r["unit"] in (9, 10))


def test_profile_equals_the_constants_table() -> None:
    profile = load_yaml(BC / "profile.yaml")
    assert profile["revision"] == K.REVISION
    assert {
        m["id"]: {k: v for k, v in m.items() if k != "id"} for m in profile["modules"]
    } == K.MODULES


def test_bc1_passes_every_per_form_rule(bc1: dict[str, Any], strands: bp.Strands) -> None:
    assert bp.check_form_data(bc1, strands) == []


def test_bc1_has_the_planned_shape(bc1: dict[str, Any]) -> None:
    assert [s["number"] for s in bc1["slots"]] == list(range(1, 43))
    assert [q["number"] for q in bc1["frq"]] == list(range(1, 7))
    assert bc1["slots"][29]["id"] == "bc-1-mcq-b-q01"
    assert bc1["frq"][2]["id"] == "bc-1-frq-b-q01"
    units = [0] * 10
    for slot in bc1["slots"]:
        units[slot["unit"] - 1] += 1
    assert tuple(units) == K.UNIT_VECTOR
    assert bc1["practice_split"] == [27, 8, 7]
    assert bc1["revision"] == K.REVISION


# -- keys reuse the legacy helpers --------------------------------------------------------------


def test_key_distance_and_grid_rules_are_the_legacy_helpers() -> None:
    assert bp.grid_distance is keyrules.grid_distance
    assert bp.grid_violations is keyrules.grid_violations


@pytest.mark.parametrize(
    ("grid", "rule"),
    [
        ("AAAA" + "BCDA" * 6 + "B", "run length"),
        ("ABCD" * 7 + "A", "periodic pattern"),
    ],
)
def test_run_and_period_rules_fire_on_synthetic_grids(grid: str, rule: str) -> None:
    found = keyrules.grid_violations("synthetic", list(grid), {}, complete=False)
    assert rule in rules_of(found)


# -- batch rules --------------------------------------------------------------------------------


def test_five_copies_of_one_form_trip_the_batch_rules(
    bc1: dict[str, Any], strands: bp.Strands
) -> None:
    forms = [clone(bc1, n) for n in range(1, 6)]
    found = rules_of(bp.check_batch(forms, strands, full=True))
    assert {
        "practice split distinct",
        "cross-form key distance",
        "fingerprint distance",
        "concept unique",
        "frq archetype unique",
        "frq q2 rotation",
        "frq tabular forms",
        "bc-only batch coverage",
        "strand batch coverage",
    } <= found


def test_partial_batch_skips_the_whole_batch_rules(
    bc1: dict[str, Any], strands: bp.Strands
) -> None:
    forms = [clone(bc1, 1), clone(bc1, 2)]
    found = rules_of(bp.check_batch(forms, strands, full=False))
    assert "practice split distinct" in found
    assert "strand batch coverage" not in found
    assert "frq q2 rotation" not in found


def test_matrix_is_generated_and_drift_is_detected(
    bc1: dict[str, Any], strands: bp.Strands, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = tmp_path / "bc"
    root.mkdir()
    shutil.copy(BC / "strands.yaml", root)
    shutil.copy(BC / "profile.yaml", root)
    import yaml

    for n in range(1, 6):
        (root / f"bc-{n}.yaml").write_text(
            yaml.safe_dump(clone(bc1, n), sort_keys=False), encoding="utf-8"
        )
    code, _, err = run_cli(capsys, "matrix", "--root", str(root))
    assert code == 1 and "frq matrix" in err
    code, out, _ = run_cli(capsys, "matrix", "--write", "--root", str(root))
    assert code == 0 and (root / "frq-matrix.yaml").is_file()
    code, _, _ = run_cli(capsys, "matrix", "--check", "--root", str(root))
    assert code == 0
    matrix = root / "frq-matrix.yaml"
    matrix.write_text(matrix.read_text(encoding="utf-8") + "# drift\n", encoding="utf-8")
    code, _, err = run_cli(capsys, "matrix", "--check", "--root", str(root))
    assert code == 1 and "frq matrix" in err


def test_matrix_is_never_written_from_a_partial_batch(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = tmp_path / "bc"
    shutil.copytree(BC, root, ignore=shutil.ignore_patterns("fixtures"))
    code, _, err = run_cli(capsys, "matrix", "--write", "--root", str(root))
    assert code == 1 and "form ids" in err
    assert not (root / "frq-matrix.yaml").exists()


# -- the command line ---------------------------------------------------------------------------


def test_check_passes_bc1(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = run_cli(capsys, "check", "--forms", "bc-1")
    assert code == 0, err
    assert "ok (1 form" in out and "not checked" in out


def test_check_requires_all_five_forms_by_default(capsys: pytest.CaptureFixture[str]) -> None:
    code, _, err = run_cli(capsys, "check")
    assert code == 1
    assert "form ids" in err and "bc-2" in err


def test_check_output_is_deterministic(capsys: pytest.CaptureFixture[str]) -> None:
    first = run_cli(capsys, "check")
    second = run_cli(capsys, "check")
    assert first == second
    lines = first[2].splitlines()
    problems = [line for line in lines if ": " in line and not line.startswith("apcy ")]
    assert problems == sorted(problems)


@pytest.mark.parametrize(
    "argv",
    [
        ["check", "--forms", "bc-9"],
        ["check", "--forms", ""],
        ["check", "--root", "does/not/exist"],
        ["matrix", "--root", "does/not/exist"],
        ["ledger", "--root", "does/not/exist", "x.yaml"],
        ["frobnicate"],
        [],
    ],
)
def test_bad_usage_exits_two(capsys: pytest.CaptureFixture[str], argv: list[str]) -> None:
    code, _, err = run_cli(capsys, *argv)
    assert code == 2 and err


def test_command_line_through_the_module() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "apcy.cli", "blueprint", "bc", "check", "--forms", "bc-1"],
        capture_output=True,
        text=True,
        check=False,
        env={"PYTHONPATH": "tools", "PATH": ""},
    )
    assert result.returncode == 0, result.stderr


def test_keys_command_checks_the_planned_keys(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = run_cli(capsys, "keys", "--forms", "bc-1")
    assert code == 0, err


def test_legacy_blueprint_usage_is_unchanged(capsys: pytest.CaptureFixture[str]) -> None:
    assert blueprint_main([]) == 2
    assert "usage: apcy blueprint {check|conform} ..." in capsys.readouterr().err
    assert blueprint_main(["bc"]) == 2
    capsys.readouterr()
    assert blueprint_main(["frobnicate"]) == 2


def test_rules_document_names_the_protocol_and_identity() -> None:
    text = RULES_DOC.read_text(encoding="utf-8")
    for token in ("`bc-checks/1`", "revision: bc-2027-r1", "`mcq-a`", "`frq-b`", K.REVISION):
        assert token in text


def test_calculator_vocabulary_matches_adr_0004() -> None:
    assert set(K.CALCULATOR_OPS) == {
        "evaluate",
        "plot",
        "table",
        "root",
        "intersect",
        "extremum",
        "derivative",
        "integral",
    }
    assert K.UNSUPPORTED_CALCULATOR
    assert not set(K.UNSUPPORTED_CALCULATOR) & set(K.CALCULATOR_OPS)


def test_bc1_planned_copy_is_untouched_by_the_checks(
    bc1: dict[str, Any], strands: bp.Strands
) -> None:
    before = copy.deepcopy(bc1)
    bp.check_form_data(bc1, strands)
    assert bc1 == before
