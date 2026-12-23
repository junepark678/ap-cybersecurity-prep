"""The five committed Calculus BC forms: the batch rules, the generated matrix, the freeze, and the
small tooling items folded in from the review of part A (anchors, option ids, form ids, rounding).

These tests read the committed files. A change to a form is an approved allocation change (see
"Freezing the five forms" in docs/drafting/calculus-bc-blueprint-rules.md), so a test that breaks
here means the freeze procedure has not been followed.
"""

from __future__ import annotations

import copy
import json
import shutil
from collections import Counter
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy import bc_blueprint as bp
from apcy import bc_blueprint_constants as K
from apcy import bc_conform, bc_ledger
from apcy.blueprint import schema_violations
from apcy.blueprint_cli import blueprint_main
from apcy.yamlio import load_yaml
from bc_projection_tools import build_projection

BC = Path("blueprints/calculus-bc")
REVIEWS = Path("reviews/calculus-bc")
SCHEMAS = Path("schemas")
FORMS = tuple(f"bc-{n}" for n in range(1, 6))
STRICT_END = "(?![\\s\\S])"


def drafted_items(name: str) -> set[str]:
    """The slots drafted so far (issue #355, the bc-1 pilot), read from the committed ledger: a
    drafted slot is one with an author-side row and no solve yet. Nothing here lists them."""
    return {row["item"] for row in load_yaml(ledger_path(name))["rows"]}


def run_cli(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str, str]:
    code = blueprint_main(["bc", *argv])
    captured = capsys.readouterr()
    return code, captured.out, captured.err


@pytest.fixture(scope="module")
def batch() -> bp.Batch:
    loaded = bp.load_batch(BC, bp.FORM_NAMES)
    assert loaded.problems == []
    assert sorted(loaded.forms) == list(FORMS)
    return loaded


@pytest.fixture
def root(tmp_path: Path) -> Path:
    """A writable copy of the committed directory without the fixtures."""
    copy_root = tmp_path / "bc"
    shutil.copytree(BC, copy_root, ignore=shutil.ignore_patterns("fixtures"))
    return copy_root


def rewrite(path: Path, edit: Any) -> None:
    data = load_yaml(path)
    edit(data)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


# -- the five committed forms and the mandatory batch check ------------------------------------


def test_the_full_check_passes_on_the_committed_five_forms(
    capsys: pytest.CaptureFixture[str],
) -> None:
    code, out, err = run_cli(capsys, "check", "--root", str(BC))
    assert code == 0, err
    assert "ok (5 form(s))" in out
    assert "not checked" not in out  # the batch rules and the matrix were judged


def test_the_five_forms_have_the_shape_of_the_plan(batch: bp.Batch) -> None:
    for name, form in batch.forms.items():
        assert form["form"] == name and form["revision"] == K.REVISION
        assert [s["number"] for s in form["slots"]] == list(range(1, 43))
        assert [q["number"] for q in form["frq"]] == list(range(1, 7))
        assert tuple(form["practice_split"]) == K.ADOPTED_PRACTICE_SPLIT[name]
        assert sum(len(p["points"]) for q in form["frq"] for p in q["parts"]) == 54
    ids = [s["id"] for f in batch.forms.values() for s in f["slots"]]
    ids += [q["id"] for f in batch.forms.values() for q in f["frq"]]
    assert len(ids) == len(set(ids)) == 5 * 48


def test_every_form_uses_the_only_in_band_unit_vector(batch: bp.Batch) -> None:
    for form in batch.forms.values():
        counts = Counter(s["unit"] for s in form["slots"])
        assert tuple(counts[u] for u in range(1, 11)) == K.UNIT_VECTOR


def test_question_2_rotates_and_question_6_is_series(batch: bp.Batch) -> None:
    themes = {
        n: next(q for q in f["frq"] if q["number"] == 2)["theme"] for n, f in batch.forms.items()
    }
    assert themes == K.ADOPTED_Q2_THEME
    assert {"parametric", "polar", "vector"} <= set(themes.values())
    for form in batch.forms.values():
        q6 = next(q for q in form["frq"] if q["number"] == 6)
        assert q6["theme"] == "series"
        assert {p["strand"].split("-")[0] for p in q6["parts"]} == {"u10"}


def test_free_response_questions_of_section_ii_part_b_stand_alone(batch: bp.Batch) -> None:
    """Each question is a record of its own: no part names another question's strand-level
    dependency, and no question of frq-b lists a source in frq-a (the plan has no such field)."""
    for form in batch.forms.values():
        for question in form["frq"]:
            assert "depends_on" not in question and "uses" not in question


def test_the_pairwise_key_distance_of_the_committed_forms(batch: bp.Batch) -> None:
    grids = {n: bp.planned_grid(f) for n, f in batch.forms.items()}
    for first in FORMS:
        for second in FORMS:
            if first < second:
                distance = sum(a != b for a, b in zip(grids[first], grids[second], strict=True))
                assert distance >= K.KEY_GRID_MIN_DISTANCE, (first, second, distance)


@pytest.mark.parametrize("missing", FORMS)
def test_a_partial_batch_never_passes(
    missing: str, root: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (root / f"{missing}.yaml").unlink()
    code, _, err = run_cli(capsys, "check", "--root", str(root))
    assert code == 1 and "form ids" in err and missing in err


def test_an_empty_or_single_form_batch_never_passes(
    root: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    for name in FORMS[1:]:
        (root / f"{name}.yaml").unlink()
    code, _, err = run_cli(capsys, "check", "--root", str(root))
    assert code == 1 and err.count("form ids") == 4
    empty = tmp_path / "empty"
    empty.mkdir()
    code, _, err = run_cli(capsys, "check", "--root", str(empty))
    assert code == 1


def test_a_forms_subset_is_a_labelled_partial_check(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = run_cli(capsys, "check", "--forms", "bc-2,bc-3")
    assert code == 0 and "not checked" in out and "ok (2 form(s))" in out


def with_form(root: Path, name: str, edit: Any) -> None:
    rewrite(root / f"{name}.yaml", edit)


def test_batch_rules_fail_when_a_committed_form_moves_toward_another(
    root: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Key distance, concept and archetype rules run inside the mandatory check."""
    bc2 = load_yaml(root / "bc-2.yaml")

    def adopt_bc3_keys(data: dict[str, Any]) -> None:
        data["key_grid"] = copy.deepcopy(bc2["key_grid"])
        for slot, other in zip(data["slots"], bc2["slots"], strict=True):
            slot["planned_key"] = other["planned_key"]

    with_form(root, "bc-3", adopt_bc3_keys)
    code, _, err = run_cli(capsys, "check", "--root", str(root))
    assert code == 1 and "cross-form key distance" in err and "bc-2 and bc-3" in err

    shutil.copy(BC / "bc-3.yaml", root / "bc-3.yaml")

    def repeat_concept(data: dict[str, Any]) -> None:
        data["slots"][0]["fingerprint"]["concept"] = bc2["slots"][0]["fingerprint"]["concept"]

    with_form(root, "bc-3", repeat_concept)
    code, _, err = run_cli(capsys, "check", "--root", str(root))
    assert code == 1 and "concept unique" in err

    shutil.copy(BC / "bc-3.yaml", root / "bc-3.yaml")

    def repeat_archetype(data: dict[str, Any]) -> None:
        data["frq"][0]["archetype"] = bc2["frq"][0]["archetype"]

    with_form(root, "bc-3", repeat_archetype)
    code, _, err = run_cli(capsys, "check", "--root", str(root))
    assert code == 1 and "frq archetype unique" in err


def test_a_same_strand_slot_that_repeats_a_fingerprint_fails(
    root: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    bc1 = load_yaml(root / "bc-1.yaml")
    target = bc1["slots"][1]  # u1-limit-algebraic in bc-1

    def clone_fingerprint(data: dict[str, Any]) -> None:
        slot = next(s for s in data["slots"] if s["strand"] == target["strand"])
        for field in ("family", "representation", "answer_form"):
            slot[field] = target[field]
        slot["fingerprint"] = {**target["fingerprint"], "concept": "a-distinct-concept"}

    with_form(root, "bc-3", clone_fingerprint)
    _, _, err = run_cli(capsys, "check", "--root", str(root))
    assert "fingerprint distance" in err


# -- the generated matrix -----------------------------------------------------------------------


def test_the_committed_matrix_is_exactly_the_generated_one(batch: bp.Batch) -> None:
    forms = [batch.forms[name] for name in FORMS]
    text = bp.build_matrix(forms, batch.strands)
    assert (BC / bp.MATRIX_FILE).read_text(encoding="utf-8") == text
    assert text.startswith("# Generated by")
    assert bp.build_matrix(forms, batch.strands) == text  # deterministic
    data = yaml.safe_load(text)
    assert [f["form"] for f in data["forms"]] == list(FORMS)
    assert [len(f["questions"]) for f in data["forms"]] == [6] * 5


def test_matrix_check_command_and_drift(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = run_cli(capsys, "matrix", "--check", "--root", str(root))
    assert code == 0, err
    matrix = root / bp.MATRIX_FILE
    matrix.write_text(matrix.read_text(encoding="utf-8").replace("accumulation", "motion", 1))
    code, _, err = run_cli(capsys, "matrix", "--check", "--root", str(root))
    assert code == 1 and "frq matrix" in err
    code, _, err = run_cli(capsys, "check", "--root", str(root))
    assert code == 1 and "frq matrix" in err
    code, _, _ = run_cli(capsys, "matrix", "--write", "--root", str(root))
    assert code == 0 and matrix.read_text(encoding="utf-8") == (BC / bp.MATRIX_FILE).read_text(
        encoding="utf-8"
    )


def test_a_form_edit_without_regenerating_the_matrix_is_drift(
    root: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    def change_theme(data: dict[str, Any]) -> None:
        data["frq"][0]["theme"], data["frq"][2]["theme"] = (
            data["frq"][2]["theme"],
            data["frq"][0]["theme"],
        )

    with_form(root, "bc-4", change_theme)
    _, _, err = run_cli(capsys, "matrix", "--check", "--root", str(root))
    assert "frq matrix" in err


# -- the check ledgers and the freeze ----------------------------------------------------------


def ledger_path(name: str) -> Path:
    return REVIEWS / name / "checks.yaml"


@pytest.mark.parametrize("name", FORMS)
def test_each_committed_ledger_follows_its_form(name: str, batch: bp.Batch) -> None:
    ledger = load_yaml(ledger_path(name))
    assert schema_violations(ledger_path(name), "bc-checks", ledger) == []
    form = batch.forms[name]
    assert ledger["form"] == name and ledger["revision"] == K.REVISION
    assert ledger["blueprint_sha256"] == bp.file_sha256(BC / f"{name}.yaml")
    drafted = drafted_items(name)
    assert sorted({r["item"] for r in ledger["rows"]}) == sorted(drafted)
    assert bc_ledger.check_ledger(ledger, form, batch.strands, ledger["blueprint_sha256"]) == []
    records = {path.stem for path in Path("items/calculus-bc", name).glob("*.yaml")}
    assert drafted == records  # every drafted slot has its item record, and no record lacks a row
    assert len(ledger["inventory"]) == 48
    states = {e["id"]: e["state"] for e in ledger["inventory"]}
    assert {i for i, state in states.items() if state != "planned"} == drafted
    # a slot with no record is still `planned`; once the last question is drafted none is left
    assert {state for i, state in states.items() if i not in drafted} <= {"planned"}
    assert {e["id"] for e in ledger["inventory"]} == set(bp.item_records(form, batch.strands))


def structural_event(name: str) -> dict[str, Any]:
    """The committed structural plan event of a form (the validator run)."""
    events = [e for e in load_yaml(ledger_path(name))["events"] if e["kind"] == "structural"]
    assert len(events) == 1
    return events[0]


def write_ledger(path: Path, ledger: dict[str, Any]) -> Path:
    path.write_text(yaml.safe_dump(ledger, sort_keys=False), encoding="utf-8")
    return path


@pytest.mark.parametrize("name", FORMS)
def test_committed_ledger_is_frozen_by_both_plan_events(name: str) -> None:
    """Each committed ledger holds the validator run and an independent editorial plan review of
    the current blueprint hash, whose reports exist, and the ledger passes `bc ledger`."""
    ledger = load_yaml(ledger_path(name))
    current = bp.file_sha256(BC / f"{name}.yaml")
    assert ledger["blueprint_sha256"] == current
    plan_events = [e for e in ledger["events"] if e["phase"] == "plan"]
    assert len(plan_events) == 2
    plan = {e["kind"]: e for e in plan_events}
    assert set(plan) == {"structural", "editorial"}
    for kind, event in plan.items():
        assert event["source_sha256"] == current, kind
        assert event["verdict"] == "pass", kind
        assert event["author"]["family"] != event["reviewer"]["family"], kind
        assert event["report"] and Path(event["report"]).is_file(), kind
    assert plan["structural"]["reviewer"]["family"] == "apcy-validator"
    assert plan["editorial"]["reviewer"]["family"] not in ("apcy-validator", "claude")
    assert bc_ledger.run_ledger_check(ledger_path(name), BC) == ([], len(ledger["rows"]))


@pytest.mark.parametrize("name", FORMS)
def test_a_committed_ledger_without_its_events_does_not_pass(name: str, tmp_path: Path) -> None:
    for events in ([], [structural_event(name)]):
        ledger = load_yaml(ledger_path(name))
        ledger["events"] = events
        found, _ = bc_ledger.run_ledger_check(write_ledger(tmp_path / "checks.yaml", ledger), BC)
        if ledger["protocol"] == "bc-checks/4":
            # The replacement pins the complete original event list at load time.
            assert found and all(
                "ledger replacement" in problem and "history" in problem for problem in found
            )
        else:
            assert found and all("no editorial plan event" in problem for problem in found)


@pytest.mark.parametrize("name", FORMS)
def test_ledger_accepts_an_independent_editorial_event_with_the_structural_event(
    name: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Built from a fresh skeleton and the structural event only, so it never meets the committed
    editorial event (and its id) and stays valid whoever reviews the committed form."""
    code, out, err = run_cli(capsys, "ledger-init", name)
    assert code == 0, err
    ledger = yaml.safe_load(out)
    ledger["events"] = [structural_event(name)]
    number = name.split("-")[1]
    editorial = {
        "id": f"bc-{number}-E002",
        "phase": "plan",
        "kind": "editorial",
        "date": "2026-12-22",
        "author": {"model": "claude-sonnet-5-5", "family": "claude"},
        "reviewer": {"model": "gpt-6-2-luna", "family": "openai"},
        "source_sha256": ledger["blueprint_sha256"],
        "verdict": "pass",
        "report": None,
        "findings": [],
    }
    assert bc_ledger.run_ledger_check(write_ledger(tmp_path / "a.yaml", ledger), BC)[0] != []
    ledger["events"].append(editorial)
    assert bc_ledger.run_ledger_check(write_ledger(tmp_path / "b.yaml", ledger), BC) == ([], 0)


@pytest.mark.parametrize("name", FORMS)
def test_editing_a_form_makes_its_ledger_stale(name: str, root: Path, tmp_path: Path) -> None:
    shutil.copy(ledger_path(name), tmp_path / "checks.yaml")
    with_form(root, name, lambda data: data["slots"][0].update(seconds=999))
    found, _ = bc_ledger.run_ledger_check(tmp_path / "checks.yaml", root)
    text = "\n".join(found)
    assert "ledger blueprint hash" in text and "ledger slot hash" in text
    assert "ledger event" in text  # the plan events reviewed another hash


def test_committed_ledgers_stay_out_of_the_cybersecurity_scan() -> None:
    legacy = [p for p in Path("reviews").glob("*/ledger.yaml")]
    assert not [p for p in legacy if "calculus-bc" in p.parts]
    assert sorted(p.parent.name for p in REVIEWS.glob("*/checks.yaml")) == list(FORMS)


def test_ledger_init_prints_the_committed_inventory(
    batch: bp.Batch, capsys: pytest.CaptureFixture[str]
) -> None:
    for name in FORMS:
        code, out, err = run_cli(capsys, "ledger-init", name)
        assert code == 0, err
        skeleton = yaml.safe_load(out)
        committed = load_yaml(ledger_path(name))
        drafted = drafted_items(name)
        assert [
            {**e, "state": "planned"} if e["id"] in drafted else e for e in committed["inventory"]
        ] == skeleton["inventory"]
        assert skeleton["blueprint_sha256"] == committed["blueprint_sha256"]
        assert skeleton["events"] == skeleton["rows"] == skeleton["findings"] == []
        assert schema_violations(Path("skeleton"), "bc-checks", skeleton) == []


def test_a_skeleton_ledger_never_passes(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = run_cli(capsys, "ledger-init", "bc-3")
    path = tmp_path / "checks.yaml"
    path.write_text(out, encoding="utf-8")
    code, _, err = run_cli(capsys, "ledger", str(path))
    assert code == 1 and "no editorial plan event" in err


@pytest.mark.parametrize("form", ["bc-9", "bc-1\n", "BC-1", "", "bc-1,bc-2"])
def test_ledger_init_rejects_a_bad_form_as_bad_usage(
    form: str, capsys: pytest.CaptureFixture[str]
) -> None:
    code, _, err = run_cli(capsys, "ledger-init", form)
    assert code == 2 and "form" in err


# -- 5a: strict end-of-string anchors across the BC schemas ------------------------------------


def all_patterns(node: Any, path: str = "") -> list[tuple[str, str]]:
    found = []
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "pattern" and isinstance(value, str):
                found.append((path, value))
            else:
                found += all_patterns(value, f"{path}/{key}")
    elif isinstance(node, list):
        for index, value in enumerate(node):
            found += all_patterns(value, f"{path}/{index}")
    return found


@pytest.mark.parametrize("name", sorted(p.name for p in SCHEMAS.glob("bc-*.schema.json")))
def test_every_bc_schema_pattern_ends_strictly(name: str) -> None:
    """jsonschema applies `pattern` with re.search, so `$` accepts a trailing newline; the
    convention is to end a pattern with (?![\\s\\S]) (no character may follow)."""
    patterns = all_patterns(json.loads((SCHEMAS / name).read_text(encoding="utf-8")))
    assert patterns
    for where, pattern in patterns:
        assert pattern.endswith(STRICT_END), (name, where, pattern)
        assert not pattern.rstrip(STRICT_END).endswith("$"), (name, where, pattern)


@pytest.mark.parametrize("value", ["bc-1\n", "bc-1 ", " bc-1"])
def test_a_form_with_trailing_whitespace_fails_the_blueprint_schema(
    value: str, batch: bp.Batch
) -> None:
    data = copy.deepcopy(batch.forms["bc-1"])
    data["form"] = value
    found = schema_violations(Path("bc-1.yaml"), "bc-blueprint", data)
    assert [(v.rule, v.where) for v in found] == [("schema", "bc-1.yaml form")] or any(
        v.rule == "schema" and v.where.endswith("form") for v in found
    )


def test_item_ids_with_a_trailing_newline_fail_the_blueprint_schema(batch: bp.Batch) -> None:
    for place in ("slot", "frq"):
        data = copy.deepcopy(batch.forms["bc-1"])
        target = data["slots"][0] if place == "slot" else data["frq"][0]
        target["id"] += "\n"
        found = schema_violations(Path("bc-1.yaml"), "bc-blueprint", data)
        assert found and all(v.rule == "schema" for v in found), place


def test_hashes_with_a_trailing_newline_fail_the_checks_schema() -> None:
    ledger = load_yaml(ledger_path("bc-1"))
    for edit in (
        lambda d: d.update(blueprint_sha256=d["blueprint_sha256"] + "\n"),
        lambda d: d["inventory"][0].update(slot_sha256=d["inventory"][0]["slot_sha256"] + "\n"),
        lambda d: d["events"][0].update(source_sha256=d["events"][0]["source_sha256"] + "\n"),
        lambda d: d["inventory"][0].update(id=d["inventory"][0]["id"] + "\n"),
        lambda d: d.update(form="bc-1\n"),
        lambda d: d["events"][0].update(id="bc-1-E001\n"),
        lambda d: d["events"][0].update(date="2026-12-21\n"),
        lambda d: d["events"][0].update(report="reviews/x.md\n"),
    ):
        changed = copy.deepcopy(ledger)
        edit(changed)
        found = schema_violations(Path("checks.yaml"), "bc-checks", changed)
        assert found and all(v.rule == "schema" for v in found)


def test_ids_and_forms_with_a_trailing_newline_fail_the_other_bc_schemas(
    batch: bp.Batch,
) -> None:
    strands = load_yaml(BC / "strands.yaml")
    strands["strands"][0]["id"] += "\n"
    assert schema_violations(Path("strands.yaml"), "bc-strands", strands)
    profile = load_yaml(BC / "profile.yaml")
    profile["program"] += "\n"
    assert schema_violations(Path("profile.yaml"), "bc-profile-expectation", profile)
    projection = build_projection(batch.forms["bc-1"])
    for edit in (
        lambda d: d.update(form="bc-1\n"),
        lambda d: d["items"][0].update(id=d["items"][0]["id"] + "\n"),
        lambda d: d["items"][-1].update(id=d["items"][-1]["id"] + "\n"),
        lambda d: d["items"][-1]["parts"][0].update(part="a\n"),
        lambda d: d["items"][-1]["parts"][0]["points"][0].update(id="a1\n"),
    ):
        changed = copy.deepcopy(projection)
        edit(changed)
        assert schema_violations(Path("projection.yaml"), "bc-projection", changed)


# -- 5c: a form value with a trailing newline is a schema error, not a missing file -----------


def test_a_form_field_with_a_trailing_newline_is_a_schema_diagnostic(
    root: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with_form(root, "bc-2", lambda data: data.update(form="bc-2\n"))
    code, _, err = run_cli(capsys, "check", "--root", str(root))
    assert code == 1
    assert "schema" in err and "bc-2.yaml form" in err
    assert "not found" not in err and "file name" not in err


def test_a_ledger_and_projection_form_with_a_newline_fail_at_the_schema(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    ledger = load_yaml(ledger_path("bc-1"))
    ledger["form"] = "bc-1\n"
    path = tmp_path / "checks.yaml"
    path.write_text(yaml.safe_dump(ledger, sort_keys=False), encoding="utf-8")
    code, _, err = run_cli(capsys, "ledger", str(path))
    assert code == 1 and "schema" in err and "ledger form" not in err
    projection = {
        "schema_version": 1,
        "revision": K.REVISION,
        "program": K.PROGRAM,
        "edition": K.EDITION,
        "form": "bc-1\n",
        "items": [],
    }
    path = tmp_path / "projection.yaml"
    path.write_text(yaml.safe_dump(projection), encoding="utf-8")
    for command in ("conform", "keys"):
        code, _, err = run_cli(capsys, command, str(path))
        assert code == 1 and "projection" in err and "conform form" not in err


# -- 5b: conform checks option ids --------------------------------------------------------------


@pytest.fixture(scope="module")
def projection(batch: bp.Batch) -> dict[str, Any]:
    return build_projection(batch.forms["bc-2"])


@pytest.mark.parametrize(
    "ids",
    [
        ["A", "A", "C", "D"],
        ["A", "B", "C", "E"],
        ["a", "b", "c", "d"],
        ["B", "A", "C", "D"],
        ["A", "B", "C", "C"],
    ],
    ids=["repeated", "foreign", "lower-case", "out-of-order", "duplicate-last"],
)
@pytest.mark.parametrize("complete", [False, True])
def test_conform_rejects_option_ids_other_than_a_to_d(
    ids: list[str], complete: bool, projection: dict[str, Any], batch: bp.Batch
) -> None:
    form = batch.forms["bc-2"]
    assert bc_conform.conform(projection, form, complete=False)[0] == []
    changed = copy.deepcopy(projection)
    first = changed["items"][0]
    for option, option_id in zip(first["options"], ids, strict=True):
        option["id"] = option_id
    found, _ = bc_conform.conform(changed, form, complete=complete)
    assert [(v.rule, v.where) for v in found if v.rule == "options"] == [("options", first["id"])]
    keys_found, _ = bc_conform.keys_check(changed, form, complete=False)
    assert [(v.rule, v.where, v.measured) for v in keys_found if v.rule == "options"] == [
        (v.rule, v.where, v.measured) for v in found if v.rule == "options"
    ]  # one shared check, one message


def test_conform_accepts_the_options_a_to_d(projection: dict[str, Any], batch: bp.Batch) -> None:
    assert [o["id"] for o in projection["items"][0]["options"]] == list("ABCD")
    assert bc_conform.conform(projection, batch.forms["bc-2"], complete=False)[0] == []


# -- 5e: the rounding diagnostic keeps the precision that explains a failure ------------------


@pytest.mark.parametrize(
    ("distance", "shown"),
    [
        ("0.04999999999999999999999999999", "0.049999999999"),
        ("0.05", "0.05"),
        ("0.0499", "0.0499"),
        ("0", "0"),
        ("0.5", "0.5"),
        ("0.2500000000000001", "0.25"),
    ],
)
def test_show_distance_never_rounds_up_to_the_limit(distance: str, shown: str) -> None:
    text = bc_ledger.show_distance(Decimal(distance))
    assert text == shown


def test_rounding_diagnostic_shows_why_a_value_just_below_the_margin_failed() -> None:
    reference = "2.61804999999999999999999999999"  # 1000 x value is 0.04999... from 2618.0
    machine = {
        "kind": "numeric",
        "reference": reference,
        "methods": ["gauss-kronrod", "simpson-richardson"],
        "agreement": "1e-12",
        "rounded": "2.618",
        "truncated": "2.618",
        "margin_ok": True,
        "calc_path": "pending",
        "result": "pass",
    }
    parsed = bc_ledger.parse_decimal(reference)
    found = bc_ledger._rounding_rules("bc-1 item", {}, machine, parsed)
    assert [v.rule for v in found] == ["ledger rounding"]
    message = str(found[0])
    assert "0.049999999999" in message and "0.0500" not in message
    assert "at least 0.05" in message
