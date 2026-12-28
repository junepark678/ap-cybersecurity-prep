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
import yaml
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


# -- constants ------------------------------------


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


# -- schemas and data files ------------------------------------


def test_schemas_are_registered_and_closed() -> None:
    for name in BC_SCHEMAS:
        assert name in SCHEMA_NAMES
        schema = load_json(Path("schemas") / f"{name}.schema.json")
        assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"

        def objects(node: Any) -> list[dict[str, Any]]:
            found = []
            if isinstance(node, dict):
                # The if/else predicates constrain fields on the already closed
                # ledger object. They must not reject its unrelated fields.
                conditional = name == "bc-checks" and any(
                    node is schema.get(key) for key in ("if", "else")
                )
                if conditional:
                    assert node["properties"].keys() <= schema["properties"].keys()
                elif "properties" in node:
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


# -- keys reuse the legacy helpers ------------------------------------


def test_key_distance_and_grid_rules_are_the_legacy_helpers() -> None:
    assert bp.grid_distance is keyrules.grid_distance
    assert bp.grid_violations is keyrules.grid_violations


def with_key_grids(form: dict[str, Any], mcq_a: str, mcq_b: str) -> dict[str, Any]:
    """The form with new planned keys: slots and key_grid agree, so only the key rules can fire."""
    changed = copy.deepcopy(form)
    grid = mcq_a + mcq_b
    for slot in changed["slots"]:
        slot["planned_key"] = grid[slot["number"] - 1]
    changed["key_grid"] = {"mcq-a": mcq_a, "mcq-b": mcq_b}
    return changed


MCQ_B_GRID = "ADDABDCACBCCB"  # the bc-1 Part B grid: 3-4 of each letter
# Coherent Part A grids (7-8 of each letter in Part A, 10-11 in all) that break one key rule each.
KEY_GRIDS = [
    ("CDDADBACBBAACBBCDBBAAAADCDDCC", "run length", "bc-1 mcq-a questions 20 to 23"),
    ("BBCDBADCACDDCAAACDBDDCBBBCAAA", "run count", "bc-1 mcq-a"),
    ("ABCD" * 7 + "A", "periodic pattern", "bc-1 mcq-a questions 1 to 29"),
]


@pytest.mark.parametrize(("grid", "rule", "where"), KEY_GRIDS)
def test_run_and_period_rules_fire_through_bc_validation(
    grid: str, rule: str, where: str, bc1: dict[str, Any], strands: bp.Strands
) -> None:
    """The grids pass every other rule and the legacy helpers are reached by BC validation."""
    changed = with_key_grids(bc1, grid, MCQ_B_GRID)
    assert (
        bp.check_form_data(with_key_grids(bc1, bc1["key_grid"]["mcq-a"], MCQ_B_GRID), strands) == []
    )
    found = bp.check_form_data(changed, strands)
    assert {(v.rule, v.where) for v in found} == {(rule, where)}


def test_unmutated_grids_are_not_flagged_by_the_key_rules(
    bc1: dict[str, Any], strands: bp.Strands
) -> None:
    assert not [v for v in bp.check_form(bc1, strands) if v.rule in KEY_RULES]


KEY_RULES = {"key grid", "key count", "run length", "run count", "periodic pattern"}


# -- batch rules ------------------------------------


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
    root = partial_root(tmp_path, bc1, tuple(f"bc-{n}" for n in range(1, 6)))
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


def partial_root(tmp_path: Path, bc1: dict[str, Any], forms: tuple[str, ...]) -> Path:
    """A blueprint directory holding only the named forms, whatever the repository holds.

    The forms are copies of bc-1 under their own names, so the directory is the same before and
    after the other forms land in the repository.
    """
    root = tmp_path / "bc"
    root.mkdir()
    for name in ("strands.yaml", "profile.yaml"):
        shutil.copy(BC / name, root)
    for form in forms:
        (root / f"{form}.yaml").write_text(
            yaml.safe_dump(clone(bc1, int(form[-1])), sort_keys=False), encoding="utf-8"
        )
    return root


def test_matrix_is_never_written_from_a_partial_batch(
    bc1: dict[str, Any], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = partial_root(tmp_path, bc1, ("bc-1",))
    code, _, err = run_cli(capsys, "matrix", "--write", "--root", str(root))
    assert code == 1 and "form ids" in err
    assert not (root / "frq-matrix.yaml").exists()


# -- the command line ------------------------------------


def test_check_passes_bc1(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = run_cli(capsys, "check", "--forms", "bc-1")
    assert code == 0, err
    assert "ok (1 form" in out and "not checked" in out


def test_check_requires_all_five_forms_by_default(
    bc1: dict[str, Any], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = partial_root(tmp_path, bc1, ("bc-1", "bc-3"))
    code, _, err = run_cli(capsys, "check", "--root", str(root))
    assert code == 1
    assert "form ids" in err and "bc-2" in err and "bc-4" in err and "bc-5" in err


def test_check_output_is_deterministic(
    bc1: dict[str, Any], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = partial_root(tmp_path, bc1, ("bc-1",))
    first = run_cli(capsys, "check", "--root", str(root))
    second = run_cli(capsys, "check", "--root", str(root))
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


def test_legacy_commands_still_dispatch_and_bc_usage_is_its_own(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Only the BC part is pinned here; the legacy usage text is another command family's."""
    assert blueprint_main([]) == 2
    legacy = capsys.readouterr().err
    assert legacy.startswith("usage: apcy blueprint") and "check" in legacy and "conform" in legacy
    assert blueprint_main(["bc"]) == 2
    usage = capsys.readouterr().err
    assert usage.startswith("usage: apcy blueprint bc {")
    commands = usage.split("{", 1)[1].split("}", 1)[0].split("|")
    assert set(commands) == {
        "check",
        "conform",
        "keys",
        "matrix",
        "ledger",
        "ledger-init",
        "items",
        "packet",
        "seal",
        "score-init",
        "import-solves",
    }
    assert blueprint_main(["frobnicate"]) == 2
    capsys.readouterr()


def test_rules_document_names_the_protocol_and_identity() -> None:
    text = RULES_DOC.read_text(encoding="utf-8")
    for token in ("`bc-checks/2`", "revision: bc-2027-r1", "`mcq-a`", "`frq-b`", K.REVISION):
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


# -- the generated matrix, against a table written out by hand ------------------------------------

# The bc-1 Section II plan as the allocation tables of the reconciled decision give it (Fable 2.8,
# adopted by #354 R2): per question its id, module, scope, theme, archetype, setting, and per part
# the strand, calculator class and operations, answer form, check, method named and the skill group
# of each rubric point. Written out here so the test does not ask the generator what it should say.
BC1_FRQ_TABLE = [
    (
        ("frq-a-q01", "frq-a", "ab-common", "accumulation", "rate-in-rate-out", "applied"),
        [
            (
                "a",
                "u8-net-change",
                "active",
                ["integral"],
                "decimal-3",
                "numeric",
                False,
                ["1.C-1.D", "4.A-4.E"],
            ),
            (
                "b",
                "u4-rate-meaning",
                "active",
                ["evaluate"],
                "statement",
                "numeric",
                False,
                ["2.A-2.B", "3.E-3.G"],
            ),
            (
                "c",
                "u5-evt-critical",
                "active",
                ["root", "integral"],
                "decimal-3",
                "numeric",
                False,
                ["1.C-1.D", "1.E-1.F", "3.B-3.D"],
            ),
            (
                "d",
                "u2-average-vs-instant",
                "active",
                ["evaluate"],
                "decimal-3",
                "numeric",
                False,
                ["3.E-3.G", "4.A-4.E"],
            ),
        ],
    ),
    (
        ("frq-a-q02", "frq-a", "bc", "parametric", "parametric-motion", "applied"),
        [
            (
                "a",
                "u9-parametric-derivative",
                "active",
                ["evaluate"],
                "decimal-3",
                "numeric",
                False,
                ["1.E-1.F", "1.E-1.F"],
            ),
            (
                "b",
                "u9-planar-motion",
                "active",
                ["derivative"],
                "statement",
                "numeric",
                False,
                ["1.E-1.F", "3.E-3.G"],
            ),
            (
                "c",
                "u9-parametric-arc-length",
                "active",
                ["integral"],
                "decimal-3",
                "numeric",
                False,
                ["1.C-1.D", "4.A-4.E"],
            ),
            (
                "d",
                "u9-planar-motion",
                "active",
                ["integral"],
                "decimal-3",
                "numeric",
                False,
                ["3.B-3.D", "1.E-1.F", "3.E-3.G"],
            ),
        ],
    ),
    (
        (
            "frq-b-q01",
            "frq-b",
            "ab-common",
            "graph-analysis",
            "derivative-graph-accumulation",
            "none",
        ),
        [
            (
                "a",
                "u6-accumulation-function",
                "none",
                [],
                "exact-number",
                "exact",
                False,
                ["2.A-2.B", "2.A-2.B"],
            ),
            (
                "b",
                "u5-first-derivative",
                "none",
                [],
                "exact-number",
                "exact",
                False,
                ["2.C-2.E", "3.E-3.G"],
            ),
            ("c", "u5-concavity", "none", [], "interval", "exact", False, ["2.C-2.E", "3.E-3.G"]),
            (
                "d",
                "u5-evt-critical",
                "none",
                [],
                "exact-number",
                "exact",
                False,
                ["3.B-3.D", "1.E-1.F", "3.E-3.G"],
            ),
        ],
    ),
    (
        ("frq-b-q02", "frq-b", "ab-common", "implicit", "implicit-curve", "none"),
        [
            (
                "a",
                "u3-implicit",
                "none",
                [],
                "expression",
                "structural",
                False,
                ["1.E-1.F", "4.A-4.E"],
            ),
            (
                "b",
                "u4-linearization",
                "none",
                [],
                "exact-number",
                "exact",
                False,
                ["1.E-1.F", "1.E-1.F"],
            ),
            (
                "c",
                "u5-implicit-behavior",
                "none",
                [],
                "exact-number",
                "exact",
                False,
                ["2.C-2.E", "1.E-1.F", "3.B-3.D"],
            ),
            (
                "d",
                "u3-higher-order",
                "none",
                [],
                "statement",
                "editorial",
                False,
                ["1.E-1.F", "3.B-3.D"],
            ),
        ],
    ),
    (
        ("frq-b-q03", "frq-b", "bc", "differential-equation", "de-euler-partial-fractions", "none"),
        [
            ("a", "u7-euler", "none", [], "exact-number", "exact", True, ["1.E-1.F", "1.E-1.F"]),
            ("b", "u7-euler", "none", [], "statement", "editorial", False, ["1.E-1.F", "3.E-3.G"]),
            (
                "c",
                "u6-partial-fractions",
                "none",
                [],
                "expression",
                "structural",
                False,
                ["1.C-1.D", "1.E-1.F", "1.E-1.F", "4.A-4.E"],
            ),
            ("d", "u1-asymptotes", "none", [], "statement", "editorial", False, ["3.E-3.G"]),
        ],
    ),
    (
        ("frq-b-q04", "frq-b", "bc", "series", "maclaurin-ratio-alt-error", "none"),
        [
            (
                "a",
                "u10-series-operations",
                "none",
                [],
                "expression",
                "structural",
                False,
                ["2.C-2.E", "1.E-1.F", "4.A-4.E"],
            ),
            (
                "b",
                "u10-interval",
                "none",
                [],
                "interval",
                "exact",
                False,
                ["3.B-3.D", "3.B-3.D", "3.B-3.D"],
            ),
            (
                "c",
                "u10-alt-error",
                "none",
                [],
                "exact-number",
                "exact",
                False,
                ["1.E-1.F", "3.B-3.D", "3.E-3.G"],
            ),
        ],
    ),
]
BC_ONLY_SHARED = {
    "u6-parts",
    "u6-partial-fractions",
    "u6-improper",
    "u7-euler",
    "u7-logistic",
    "u8-arc-length",
}


def test_generated_matrix_says_what_the_plan_says(
    bc1: dict[str, Any], strands: bp.Strands, tmp_path: Path
) -> None:
    names = tuple(f"bc-{n}" for n in range(1, 6))
    forms = [clone(bc1, n) for n in range(1, 6)]
    document = yaml.safe_load(bp.build_matrix(forms, strands))
    assert {k: document[k] for k in ("schema_version", "revision", "program", "edition")} == {
        "schema_version": 1,
        "revision": "bc-2027-r1",
        "program": "calculus-bc",
        "edition": "may-2027",
    }
    assert [f["form"] for f in document["forms"]] == list(names)
    for entry in document["forms"]:
        name = entry["form"]
        assert len(entry["questions"]) == len(BC1_FRQ_TABLE) == 6
        for number, (question, (head, parts)) in enumerate(
            zip(entry["questions"], BC1_FRQ_TABLE, strict=True), start=1
        ):
            ident, module, scope, theme, archetype, setting = head
            assert (
                question["number"],
                question["id"],
                question["module"],
                question["scope"],
                question["theme"],
                question["archetype"],
                question["setting"],
            ) == (number, f"{name}-{ident}", module, scope, theme, archetype, setting)
            assert question["points"] == 9 == sum(len(skills) for *_, skills in parts)
            assert question["seconds"] == 810
            assert len(question["parts"]) == len(parts)
            for got, (part, strand, cls, ops, form_, check, named, skills) in zip(
                question["parts"], parts, strict=True
            ):
                unit = int(strand.split("-")[0][1:])
                bc_only = unit in (9, 10) or strand in BC_ONLY_SHARED
                assert (
                    got["part"],
                    got["strand"],
                    got["unit"],
                    got["scope"],
                    got["calculator"],
                    got["ops"],
                    got["answer_form"],
                    got["check"],
                    got["method_named"],
                    got["points"],
                    got["skills"],
                ) == (
                    part,
                    strand,
                    unit,
                    "bc-only" if bc_only else "ab",
                    cls,
                    ops,
                    form_,
                    check,
                    named,
                    len(skills),
                    skills,
                )


# -- Question 2 rotation and the adopted allocation (R6, R7) ------------------------------------

Q2_ROTATION = {1: "parametric", 2: "polar", 3: "vector", 4: "parametric", 5: "polar"}


def rotated_batch(bc1: dict[str, Any], strands: bp.Strands) -> list[dict[str, Any]]:
    """Five forms whose Question 2 labels follow the rotation while every Question 2 keeps the
    parametric strands of bc-1: the labels are right, the content is not."""
    forms = []
    for n in range(1, 6):
        form = clone(bc1, n)
        form["frq"][1]["theme"] = Q2_ROTATION[n]
        forms.append(form)
    return forms


def test_q2_rotation_needs_strand_evidence_not_labels(
    bc1: dict[str, Any], strands: bp.Strands
) -> None:
    forms = rotated_batch(bc1, strands)
    assert "frq q2 rotation" not in rules_of(bp.check_batch(forms, strands, full=True))
    flagged = {
        f["form"]: {v.where for v in bp.check_form(f, strands) if v.rule == "frq q2 strands"}
        for f in forms
    }
    assert flagged["bc-1"] == flagged["bc-4"] == set()
    assert flagged["bc-2"] == {"bc-2 frq 2"} | {f"bc-2 frq 2 part {p}" for p in "ac"}
    assert flagged["bc-3"] == {f"bc-3 frq 2 part {p}" for p in "ac"}
    assert flagged["bc-5"] == {"bc-5 frq 2"} | {f"bc-5 frq 2 part {p}" for p in "ac"}


@pytest.mark.parametrize(
    ("theme", "strands_by_part"),
    [
        (
            "polar",
            ["u9-polar-derivative", "u9-planar-motion", "u9-polar-area", "u9-polar-area-between"],
        ),
        (
            "vector",
            ["u9-vector-calculus", "u9-planar-motion", "u9-vector-calculus", "u9-planar-motion"],
        ),
        (
            "parametric",
            [
                "u9-parametric-second",
                "u9-planar-motion",
                "u9-parametric-arc-length",
                "u9-planar-motion",
            ],
        ),
    ],
)
def test_q2_strands_that_fit_the_label_pass_the_evidence_rule(
    theme: str,
    strands_by_part: list[str],
    bc1: dict[str, Any],
    strands: bp.Strands,
) -> None:
    form = clone(bc1, 1)
    question = form["frq"][1]
    question["theme"] = theme
    for part, strand in zip(question["parts"], strands_by_part, strict=True):
        part["strand"] = strand
    assert "frq q2 strands" not in rules_of(bp.check_form(form, strands))


def test_q2_label_with_only_the_shared_strand_is_not_evidence(
    bc1: dict[str, Any], strands: bp.Strands
) -> None:
    form = clone(bc1, 1)
    form["frq"][1]["theme"] = "polar"
    for part in form["frq"][1]["parts"]:
        part["strand"] = "u9-planar-motion"
    assert {v.where for v in bp.check_form(form, strands) if v.rule == "frq q2 strands"} == {
        "bc-1 frq 2"
    }


def test_adopted_allocation_is_internally_consistent() -> None:
    assert set(K.ADOPTED_PRACTICE_SPLIT) == set(K.ADOPTED_FRQ_PLAN) == set(K.ADOPTED_Q2_THEME)
    assert set(K.ADOPTED_PRACTICE_SPLIT) == {f"bc-{n}" for n in range(1, 6)}
    assert len(set(K.ADOPTED_PRACTICE_SPLIT.values())) == 5
    for split in K.ADOPTED_PRACTICE_SPLIT.values():
        assert sum(split) == 42
        assert all(lo <= n <= hi for n, (lo, hi) in zip(split, K.MCQ_PRACTICE_RANGES, strict=True))
    assert sorted(K.ADOPTED_Q2_THEME.values()) == [
        "parametric",
        "parametric",
        "polar",
        "polar",
        "vector",
    ]
    for form, plan in K.ADOPTED_FRQ_PLAN.items():
        totals = [0, 0, 0, 0]
        assert len(plan) == 6
        for layout, quota in plan:
            assert sum(layout) == sum(quota) == K.FRQ_QUESTION_POINTS
            assert K.FRQ_PARTS_RANGE[0] <= len(layout) <= K.FRQ_PARTS_RANGE[1]
            assert all(K.FRQ_PART_POINTS[0] <= n <= K.FRQ_PART_POINTS[1] for n in layout)
            totals = [a + b for a, b in zip(totals, quota, strict=True)]
        assert all(
            lo <= n <= hi for n, (lo, hi) in zip(totals, K.FRQ_PRACTICE_RANGES, strict=True)
        ), form


def test_bc1_equals_the_adopted_allocation(bc1: dict[str, Any]) -> None:
    assert tuple(bc1["practice_split"]) == K.ADOPTED_PRACTICE_SPLIT["bc-1"]
    assert bc1["frq"][1]["theme"] == K.ADOPTED_Q2_THEME["bc-1"]
    for question, (layout, quota) in zip(bc1["frq"], K.ADOPTED_FRQ_PLAN["bc-1"], strict=True):
        assert tuple(len(p["points"]) for p in question["parts"]) == layout
        assert tuple(question["practice_points"]) == quota


def test_moving_a_rubric_point_between_parts_leaves_the_adopted_layout(
    bc1: dict[str, Any], strands: bp.Strands
) -> None:
    """Part c of question 1 gains a units point and part d loses one; seconds follow the points,
    so every timing, quota and total rule still holds and only the adopted layout notices."""
    form = copy.deepcopy(bc1)
    parts = {p["part"]: p for p in form["frq"][0]["parts"]}
    parts["c"]["points"].append({"id": "c4", "skill_group": "4.A-4.E", "kind": "units"})
    parts["c"]["seconds"] += 90
    parts["d"]["points"].pop()
    parts["d"]["seconds"] -= 90
    found = bp.check_form_data(form, strands)
    assert [(v.rule, v.where) for v in found] == [("adopted allocation", "bc-1 frq 1 part points")]


# -- the accumulation-function strand (R8) ------------------------------------


@pytest.mark.parametrize(
    ("ops", "ok"),
    [
        (["root", "integral"], True),
        (["integral", "root"], True),
        (["integral"], False),
        (["root"], False),
        (["plot"], False),
        (["root", "integral", "plot"], False),
        (["root", "integral", "root"], False),
    ],
)
def test_active_accumulation_slot_reduces_to_a_root_and_one_integral(
    ops: list[str], ok: bool, bc1: dict[str, Any], strands: bp.Strands
) -> None:
    form = copy.deepcopy(bc1)
    form["slots"][35]["calculator"]["ops"] = ops
    found = [v for v in bp.check_form(form, strands) if v.rule == "calculator support"]
    assert (found == []) is ok
    assert all(v.where == "bc-1 slot 36" for v in found)


# -- empty and incomplete forms (R11, R12) ------------------------------------


def test_batch_with_an_empty_slot_array_reports_instead_of_crashing(
    bc1: dict[str, Any], strands: bp.Strands, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    forms = [clone(bc1, n) for n in range(1, 6)]
    forms[2]["slots"] = []
    found = bp.check_batch(forms, strands, full=True)
    assert ("slot numbers", "bc-3 slots") in {(v.rule, v.where) for v in found}

    root = partial_root(tmp_path, bc1, tuple(f"bc-{n}" for n in range(1, 6)))
    (root / "bc-3.yaml").write_text(yaml.safe_dump(forms[2], sort_keys=False), encoding="utf-8")
    code, _, err = run_cli(capsys, "check", "--root", str(root))
    assert code == 1 and "bc-3 slots: slot numbers" in err and "Traceback" not in err


def test_planned_keys_of_an_empty_form_are_rejected(
    bc1: dict[str, Any], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = partial_root(tmp_path, bc1, ("bc-1",))
    emptied = copy.deepcopy(bc1)
    emptied["slots"] = []
    (root / "bc-1.yaml").write_text(yaml.safe_dump(emptied, sort_keys=False), encoding="utf-8")
    code, _, err = run_cli(capsys, "keys", "--forms", "bc-1", "--root", str(root))
    assert code == 1 and "bc-1 slots: slot numbers" in err

    partly = copy.deepcopy(bc1)
    partly["slots"] = partly["slots"][:41]
    (root / "bc-1.yaml").write_text(yaml.safe_dump(partly, sort_keys=False), encoding="utf-8")
    code, _, err = run_cli(capsys, "keys", "--forms", "bc-1", "--root", str(root))
    assert code == 1 and "slot numbers" in err


def five_with_one_empty(bc1: dict[str, Any], tmp_path: Path) -> Path:
    """Five forms holding 24 free-response questions: four whole forms and one with `frq: []`."""
    root = partial_root(tmp_path, bc1, tuple(f"bc-{n}" for n in range(1, 6)))
    emptied = clone(bc1, 5)
    emptied["frq"] = []
    (root / "bc-5.yaml").write_text(yaml.safe_dump(emptied, sort_keys=False), encoding="utf-8")
    return root


def test_matrix_write_and_check_refuse_an_incomplete_batch(
    bc1: dict[str, Any], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = five_with_one_empty(bc1, tmp_path)
    code, _, err = run_cli(capsys, "matrix", "--write", "--root", str(root))
    assert code == 1 and "bc-5 frq: frq count" in err
    assert not (root / "frq-matrix.yaml").exists()

    forms = [bp.load_form(root / f"bc-{n}.yaml")[0] for n in range(1, 6)]
    strands, _ = bp.load_strands(root / "strands.yaml")
    (root / "frq-matrix.yaml").write_text(bp.build_matrix(forms, strands), encoding="utf-8")  # type: ignore[arg-type]
    code, _, err = run_cli(capsys, "matrix", "--check", "--root", str(root))
    assert code == 1 and "frq count" in err
    code, _, err = run_cli(capsys, "check", "--root", str(root))
    assert code == 1 and "frq count" in err


def test_matrix_with_invalid_utf8_is_a_diagnostic(
    bc1: dict[str, Any], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = partial_root(tmp_path, bc1, tuple(f"bc-{n}" for n in range(1, 6)))
    assert run_cli(capsys, "matrix", "--write", "--root", str(root))[0] == 0
    (root / "frq-matrix.yaml").write_bytes(b"\xff\xfe\x00 not utf-8")
    for command in (("matrix", "--check"), ("matrix",), ("check",)):
        code, _, err = run_cli(capsys, *command, "--root", str(root))
        assert code == 1, command
        assert "frq matrix" in err and "unreadable" in err and "Traceback" not in err


def test_matrix_write_to_an_unwritable_place_exits_two(
    bc1: dict[str, Any], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = partial_root(tmp_path, bc1, tuple(f"bc-{n}" for n in range(1, 6)))
    (root / "frq-matrix.yaml").mkdir()  # a directory where the file should go
    code, _, err = run_cli(capsys, "matrix", "--write", "--root", str(root))
    assert code == 2 and "cannot write" in err


# -- calculator vocabulary and its provenance (R18) ------------------------------------


def marker_of(name: str) -> str:
    lines = CONSTANTS.read_text(encoding="utf-8").splitlines()
    (lineno,) = [n for n, line in enumerate(lines, 1) if re.match(rf"{name}\s*=", line)]
    index = lineno - 2
    while index >= 0 and lines[index].startswith("#"):
        match = MARKER.match(lines[index])
        if match:
            return match.group(1)
        index -= 1
    raise AssertionError(f"{name} has no marker")


def test_calculator_vocabulary_separates_the_spec_from_practice_choices() -> None:
    assert set(K.CALCULATOR_SPEC_MINIMUM) == {"plot", "root", "derivative", "integral"}
    assert set(K.CALCULATOR_SPEC_PRACTICE_DESIGN) == {"table"}
    assert set(K.CALCULATOR_PRACTICE_OPS) == {"evaluate", "intersect", "extremum"}
    assert set(K.CALCULATOR_OPS) == (
        set(K.CALCULATOR_SPEC_MINIMUM)
        | set(K.CALCULATOR_SPEC_PRACTICE_DESIGN)
        | set(K.CALCULATOR_PRACTICE_OPS)
    )
    assert len(K.CALCULATOR_OPS) == 8
    assert marker_of("CALCULATOR_SPEC_MINIMUM") == "FACT"
    assert marker_of("CALCULATOR_OPS") == "PRACTICE"
    assert marker_of("CALCULATOR_PRACTICE_OPS") == "PRACTICE"
    assert marker_of("FRQ_SETUP_OPS") == "PRACTICE"


def test_spec_minimum_is_what_the_spec_lists() -> None:
    lines = SPEC_FILES["bc-tech"].read_text(encoding="utf-8").splitlines()
    listed = "\n".join(lines[21:25]).lower()
    for phrase in ("plot functions", "zeros", "derivative", "definite integral"):
        assert phrase in listed
    assert "table of function values" in lines[25].lower()
    assert "practice-design" in " ".join(lines[27:32]).lower()


def test_adr_0004_facts_cited_by_the_constants_exist() -> None:
    adr = Path("docs/decisions/0004-offline-calculator.md").read_text(encoding="utf-8").splitlines()
    assert "100,000 evaluation steps per job" in adr[29]
    assert "`limitExceeded` or `budgetExceeded`" in adr[29]
    assert K.ADR_STEP_BUDGET == 100_000
    codes = next(line for line in adr if line.startswith("**Ruling.** An operation returns either"))
    for code in K.ADR_REJECTED_CODES:
        assert f"`{code}`" in codes
    phrases = {
        "root": "simple root coordinate: 1e-8",
        "extremum": "extremum coordinate: 1e-6",
        "derivative": "derivative: 1e-8 relative",
        "integral": "integral and regression: 1e-9",
    }
    assert set(K.ADR_TOLERANCES) == set(phrases)
    tolerances = next(line for line in adr if phrases["root"] in line)
    for op, phrase in phrases.items():
        assert phrase in tolerances
        assert phrase.split(": ")[1].split(" ")[0] == K.ADR_TOLERANCES[op], op
    assert marker_of("ADR_STEP_BUDGET") == marker_of("ADR_TOLERANCES") == "FACT"
