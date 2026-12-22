"""`apcy blueprint sat check | generate | conform`, evidence files and conformance (#367)."""

from __future__ import annotations

import copy
import os
import shutil
from pathlib import Path

import pytest
import yaml
from apcy import sat_blueprint as B
from apcy import sat_blueprint_constants as K
from apcy import sat_evidence as E
from apcy import sat_fixtures as F
from apcy.blueprint_cli import blueprint_main
from apcy.sat_conform import conform
from apcy.sat_evidence import KIND_OF_FORMAT
from apcy.yamlio import load_yaml


@pytest.fixture(scope="module")
def generated(tmp_path_factory: pytest.TempPathFactory) -> Path:
    directory = tmp_path_factory.mktemp("sat") / "forms"
    assert blueprint_main(["sat", "generate", str(directory)]) == 0
    return directory


@pytest.fixture
def forms(generated: Path, tmp_path: Path) -> Path:
    target = tmp_path / "forms"
    shutil.copytree(generated, target)
    return target


def run(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str, str]:
    status = blueprint_main(["sat", *argv])
    captured = capsys.readouterr()
    return status, captured.out, captured.err


def snapshot(directory: Path) -> list[tuple[str, int, int]]:
    return [(p.name, p.stat().st_mtime_ns, p.stat().st_size) for p in sorted(directory.rglob("*"))]


# -- generate and check ------------------------------------------------------------------------


def test_generate_writes_five_manifests_that_check_clean(generated: Path, capsys) -> None:
    assert sorted(p.name for p in generated.iterdir()) == [f"sat-{n}.yaml" for n in range(1, 6)]
    status, out, err = run(capsys, "check", "--root", str(generated))
    assert (status, err) == (0, "")
    assert "ok (5 form(s))" in out


def test_check_never_writes(forms: Path, capsys) -> None:
    (forms / "sat-2.yaml").write_text("form: broken\n", encoding="utf-8")
    before = snapshot(forms)
    assert run(capsys, "check", "--root", str(forms))[0] == 1
    assert snapshot(forms) == before


def test_check_reports_violations_with_exit_1_in_a_stable_order(forms: Path, capsys) -> None:
    path = forms / "sat-1.yaml"
    text = path.read_text(encoding="utf-8")
    path.write_text(
        text.replace("scorable: 25", "scorable: 24").replace("minutes: 35", "minutes: 36"),
        encoding="utf-8",
    )
    first = run(capsys, "check", "--root", str(forms))
    second = run(capsys, "check", "--root", str(forms))
    assert first == second and first[0] == 1
    lines = first[2].splitlines()
    rules = [line.split(": ")[1] for line in lines if ": measured " in line]
    ranks = [B.RULE_ORDER.index(rule) for rule in rules]
    assert ranks == sorted(ranks), "diagnostics are grouped in rule order"
    assert "scorable record" in rules and "module minutes" in rules
    assert lines[-1].endswith("problem(s)")


def test_a_missing_form_is_a_violation_not_a_partial_success(forms: Path, capsys) -> None:
    (forms / "sat-3.yaml").unlink()
    status, _, err = run(capsys, "check", "--root", str(forms))
    assert status == 1 and "sat-3" in err and "absent" in err


def test_a_missing_and_an_extra_form_are_reported_under_form_ids(forms: Path) -> None:
    (forms / "sat-3.yaml").unlink()
    shutil.copy(forms / "sat-1.yaml", forms / "sat-6.yaml")
    violations, read = B.check_root(forms)
    assert read == 4
    assert {(v.rule, v.where) for v in violations} == {
        ("form ids", "sat-3"),
        ("form ids", "sat-6"),
    }


def test_an_empty_directory_fails(tmp_path: Path, capsys) -> None:
    status, _, err = run(capsys, "check", "--root", str(tmp_path))
    assert status == 1 and err.count("absent") == 5


def test_an_extra_form_file_is_a_violation(forms: Path, capsys) -> None:
    shutil.copy(forms / "sat-1.yaml", forms / "sat-6.yaml")
    status, _, err = run(capsys, "check", "--root", str(forms))
    assert status == 1 and "sat-6" in err


def test_a_repeated_yaml_key_is_a_load_error(forms: Path, capsys) -> None:
    path = forms / "sat-4.yaml"
    path.write_text(path.read_text(encoding="utf-8") + "form: sat-4\n", encoding="utf-8")
    status, _, err = run(capsys, "check", "--root", str(forms))
    assert status == 1 and "load" in err and "repeated key" in err


def test_a_form_that_does_not_match_its_file_name_is_refused(forms: Path, capsys) -> None:
    shutil.copy(forms / "sat-2.yaml", forms / "sat-1.yaml")
    status, _, err = run(capsys, "check", "--root", str(forms))
    assert status == 1 and "equal to file name sat-1" in err


def test_two_identical_forms_fail_the_batch_rule(forms: Path, capsys) -> None:
    text = (forms / "sat-1.yaml").read_text(encoding="utf-8")
    (forms / "sat-2.yaml").write_text(text.replace("sat-1", "sat-2"), encoding="utf-8")
    status, _, err = run(capsys, "check", "--root", str(forms))
    assert status == 1 and "form distinct" in err


def test_spec_pin_follows_the_working_tree(forms: Path, capsys) -> None:
    path = forms / "sat-1.yaml"
    text = path.read_text(encoding="utf-8")
    path.write_text(
        text.replace("8bbf0180858a9112ac172eeababe0157325a6b39", "1" * 40), encoding="utf-8"
    )
    assert run(capsys, "check", "--root", str(forms))[0] == 1
    assert run(capsys, "check", "--root", str(forms), "--no-spec-pin")[0] == 1, (
        "the record still differs"
    )


def test_bad_usage_exits_2(tmp_path: Path, capsys) -> None:
    for argv in (
        [],
        ["bogus"],
        ["check", "--bogus"],
        ["check", "--root", str(tmp_path / "nowhere")],
        ["check", "--reviews", str(tmp_path / "nowhere"), "--root", str(tmp_path)],
        ["generate"],
        ["generate", str(tmp_path / "a"), str(tmp_path / "b")],
        ["conform"],
        ["conform", "--subject", "rw", "x.yaml"],
        ["conform", "--complete", "--subject", "history", "x.yaml"],
        ["conform", "--root", str(tmp_path / "nowhere"), "x.yaml"],
        ["conform", "--root", str(tmp_path), str(tmp_path / "missing.yaml")],
    ):
        assert run(capsys, *argv)[0] == 2, argv


def test_generate_refuses_a_file_as_the_destination(tmp_path: Path, capsys) -> None:
    target = tmp_path / "file"
    target.write_text("x", encoding="utf-8")
    assert run(capsys, "generate", str(target))[0] == 2


def test_the_legacy_commands_still_dispatch(capsys) -> None:
    assert blueprint_main([]) == 2
    assert "sat" in capsys.readouterr().err


# -- evidence ----------------------------------------------------------------------------------


def freeze(record: dict) -> dict:
    return E.freeze_evidence(
        record,
        date="2027-01-04",
        reviewer_model="synthetic-reviewer",
        report="reviews/sat/synthetic-freeze.md",
    )


def test_freeze_rows_cover_every_slot_and_path() -> None:
    record = B.build_form(2)
    evidence = freeze(record)
    assert E.check_evidence(record, evidence) == []
    [entry] = evidence["rounds"]
    assert len(entry["slots"]) == 147 and len(entry["paths"]) == 4
    assert all(len(p["item_ids"]) == 98 and len(p["pretests"]) == 8 for p in entry["paths"])
    assert {row["kind"] for row in entry["slots"]} == {"choice", "numeric"}
    assert entry["blueprint_hash"] == E.blueprint_hash(record)


def test_slot_hash_covers_the_slot_and_its_policy_but_not_its_siblings() -> None:
    record = B.build_form(1)
    base = {row["id"]: row["slot_hash"] for row in E.slot_rows(record)}
    sibling = copy.deepcopy(record)
    sibling["modules"][0]["slots"][1]["seconds"] += 5
    changed = {row["id"]: row["slot_hash"] for row in E.slot_rows(sibling)}
    assert [i for i in base if base[i] != changed[i]] == ["sat-1-r1-q02"]
    policy = copy.deepcopy(record)
    policy["modules"][0]["minutes"] = 33
    moved = {row["id"]: row["slot_hash"] for row in E.slot_rows(policy)}
    assert all(base[i] != moved[i] for i in base if i.startswith("sat-1-r1-"))
    assert all(base[i] == moved[i] for i in base if not i.startswith("sat-1-r1-"))


def test_a_blueprint_edit_makes_the_freeze_stale() -> None:
    record = B.build_form(1)
    evidence = freeze(record)
    record["modules"][0]["slots"][0]["seconds"] += 1
    rules = {v.rule for v in E.check_evidence(record, evidence)}
    assert {"evidence hash", "evidence slots"} <= rules


def test_check_reviews_reads_the_evidence_files_it_finds(
    forms: Path, tmp_path: Path, capsys
) -> None:
    reviews = tmp_path / "reviews"
    (reviews / "sat-1").mkdir(parents=True)
    record = load_yaml(forms / "sat-1.yaml")
    evidence = freeze(record)
    (reviews / "sat-1" / "blueprint.yaml").write_text(
        yaml.safe_dump(evidence, sort_keys=False), encoding="utf-8"
    )
    status, out, err = run(capsys, "check", "--root", str(forms), "--reviews", str(reviews))
    assert (status, err) == (0, ""), out
    evidence["rounds"][0]["slots"][3]["slot_hash"] = "0" * 64
    (reviews / "sat-1" / "blueprint.yaml").write_text(
        yaml.safe_dump(evidence, sort_keys=False), encoding="utf-8"
    )
    status, _, err = run(capsys, "check", "--root", str(forms), "--reviews", str(reviews))
    assert status == 1 and "evidence slots" in err and "stale row" in err


def test_synthetic_checks_and_screen_records_are_valid() -> None:
    record = B.build_form(1)
    assert E.check_checks(record, F.synthetic_checks(record)) == []
    assert E.check_screen(F.synthetic_screen()) == []


# -- conform (synthetic authored records only, R10) ---------------------------------------------


def authored(record: dict, subject: str | None = None) -> dict:
    items = []
    for module in record["modules"]:
        if subject and module["section"] != subject:
            continue
        for slot in module["slots"]:
            item = {
                "id": slot["id"],
                "module": module["id"],
                "number": slot["number"],
                "domain": slot["domain"],
                "skill": slot["skill"],
                "difficulty": slot["difficulty"],
                "kind": KIND_OF_FORMAT[slot["format"]],
                "pretest": slot["pretest"],
                "scored": not slot["pretest"],
                "stimulus": dict(slot["stimulus"]),
                "est_seconds": slot["seconds"],
            }
            for field in ("subject_area", "calculator_use"):
                if field in slot:
                    item[field] = slot[field]
            items.append(item)
    return {"schema_version": 1, "form": record["form"], "items": items}


def rules_of(violations) -> set[str]:
    return {v.rule for v in violations}


def test_a_full_authored_record_conforms_and_a_subset_is_pending() -> None:
    record = B.build_form(3)
    violations, notices = conform(record, authored(record), complete=True)
    assert (violations, notices) == ([], [])
    partial = authored(record)
    partial["items"] = partial["items"][:50]
    violations, notices = conform(record, partial)
    assert violations == [] and notices == ["authored: 50 of 147 items drafted"]
    violations, _ = conform(record, partial, complete=True)
    assert rules_of(violations) == {"conform count"}


def test_complete_by_subject_needs_81_or_66_items() -> None:
    record = B.build_form(1)
    assert conform(record, authored(record, "rw"), complete=True, subject="rw")[0] == []
    assert conform(record, authored(record, "math"), complete=True, subject="math")[0] == []
    assert rules_of(conform(record, authored(record, "rw"), complete=True)[0]) == {"conform count"}
    rw_only = authored(record, "rw")
    assert len(rw_only["items"]) == 81 and len(authored(record, "math")["items"]) == 66
    rw_only["items"].pop()
    violations, _ = conform(record, rw_only, complete=True, subject="rw")
    assert "80 of 81" in str(violations[0])


@pytest.mark.parametrize(
    ("name", "edit", "rule"),
    [
        ("unknown-id", lambda r: r["items"][0].update(id="sat-1-r1-q99"), "conform id"),
        ("duplicate", lambda r: r["items"].append(copy.deepcopy(r["items"][0])), "conform id"),
        ("misplaced-module", lambda r: r["items"][0].update(module="r2-lower"), "conform id"),
        ("wrong-number", lambda r: r["items"][0].update(number=2), "conform id"),
        ("wrong-form", lambda r: r.update(form="sat-2"), "conform id"),
        ("skill", lambda r: r["items"][0].update(skill="RW-C-02"), "conform annotation"),
        ("difficulty", lambda r: r["items"][0].update(difficulty="hard"), "conform annotation"),
        (
            "graphic",
            lambda r: r["items"][0]["stimulus"].update(graphic="table"),
            "conform annotation",
        ),
        (
            "subject-area",
            lambda r: r["items"][0].update(subject_area="literature"),
            "conform annotation",
        ),
        (
            "area-on-math",
            lambda r: r["items"][-1].update(subject_area="science"),
            "conform annotation",
        ),
        ("kind", lambda r: r["items"][0].update(kind="numeric"), "conform kind"),
        (
            "pretest-flag",
            lambda r: r["items"][3].update(pretest=False, scored=True),
            "conform scoring",
        ),
        ("scored-tag-on-pretest", lambda r: r["items"][3].update(scored=True), "conform scoring"),
        ("seconds", lambda r: r["items"][0].update(est_seconds=1), "conform timing"),
        (
            "tool-override",
            lambda r: r["items"][-1].update(
                tools={"calculator": {"mode": "off", "onEnter": "keep"}, "reference": False}
            ),
            "conform policy",
        ),
    ],
)
def test_each_mismatch_is_rejected_under_its_rule(name, edit, rule) -> None:
    record = B.build_form(1)
    data = authored(record)
    edit(data)
    violations, _ = conform(record, data)
    assert rule in rules_of(violations), f"{name}: {violations}"


def test_a_closed_schema_guards_the_authored_record() -> None:
    record = B.build_form(1)
    data = authored(record)
    data["items"][0]["key"] = "A"
    violations, _ = conform(record, data)
    assert rules_of(violations) == {"schema"}


def test_conform_cli_joins_files_to_blueprints(forms: Path, tmp_path: Path, capsys) -> None:
    record = load_yaml(forms / "sat-1.yaml")
    data = authored(record, "rw")
    path = tmp_path / "authored-rw.yaml"
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    status, out, err = run(capsys, "conform", "--root", str(forms), str(path))
    assert status == 0, err
    assert "notice: authored-rw.yaml: 81 of 147 items drafted" in out
    assert run(capsys, "conform", "--root", str(forms), "--complete", str(path))[0] == 1
    status, _, err = run(
        capsys, "conform", "--root", str(forms), "--complete", "--subject", "rw", str(path)
    )
    assert status == 0, err
    data["items"][0]["est_seconds"] = 1
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    status, _, err = run(capsys, "conform", "--root", str(forms), str(path))
    assert status == 1 and "conform timing" in err and "sat-1-r1-q01" in err


def test_conform_cli_refuses_a_broken_blueprint_and_an_unknown_form(
    forms: Path, tmp_path: Path, capsys
) -> None:
    record = load_yaml(forms / "sat-1.yaml")
    path = tmp_path / "authored.yaml"
    path.write_text(yaml.safe_dump(authored(record, "rw"), sort_keys=False), encoding="utf-8")
    broken = forms / "sat-1.yaml"
    broken.write_text(
        broken.read_text(encoding="utf-8").replace("scorable: 25", "scorable: 9"), encoding="utf-8"
    )
    status, _, err = run(capsys, "conform", "--root", str(forms), str(path))
    assert status == 1 and "scorable record" in err
    os.remove(broken)
    status, _, err = run(capsys, "conform", "--root", str(forms), str(path))
    assert status == 1 and "a blueprint in" in err
    path.write_text("form: [\n", encoding="utf-8")
    status, _, err = run(capsys, "conform", "--root", str(forms), str(path))
    assert status == 1 and "load" in err


# -- empty and null documents are not valid documents (R1) ---------------------------------------

NULL_DOCUMENTS = ["", "\n", "null\n", "~\n", "# only a comment\n", "---\n"]


@pytest.mark.parametrize(
    "text", NULL_DOCUMENTS, ids=["empty", "newline", "null", "tilde", "comment", "marker"]
)
def test_an_empty_or_null_blueprint_file_is_a_schema_violation(
    forms: Path, capsys, text: str
) -> None:
    (forms / "sat-3.yaml").write_text(text, encoding="utf-8")
    status, out, err = run(capsys, "check", "--root", str(forms))
    assert status == 1, "exit 0 with 'ok (4 form(s))' was the defect"
    assert "ok" not in out
    assert "sat-3" in err and "schema" in err
    # The file was read: five forms were seen, one of them wrong.
    assert B.check_root(forms)[1] == 5


@pytest.mark.parametrize(
    "text", NULL_DOCUMENTS, ids=["empty", "newline", "null", "tilde", "comment", "marker"]
)
def test_an_empty_or_null_authored_record_is_a_schema_violation(
    forms: Path, tmp_path: Path, capsys, text: str
) -> None:
    path = tmp_path / "authored.yaml"
    path.write_text(text, encoding="utf-8")
    for extra in ([], ["--complete"], ["--complete", "--subject", "rw"]):
        status, out, err = run(capsys, "conform", "--root", str(forms), *extra, str(path))
        assert status == 1, extra
        assert "ok" not in out and "schema" in err, "`ok (0 record(s))` was the defect"


@pytest.mark.parametrize("text", ["", "null\n", "# nothing\n"], ids=["empty", "null", "comment"])
def test_an_empty_or_null_evidence_file_is_a_schema_violation(
    forms: Path, tmp_path: Path, capsys, text: str
) -> None:
    for relative in ("sat-1/blueprint.yaml", "sat-1/checks.yaml", "batch/screen.yaml"):
        reviews = tmp_path / "reviews"
        target = reviews / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        status, _, err = run(capsys, "check", "--root", str(forms), "--reviews", str(reviews))
        assert status == 1 and "schema" in err, relative
        target.unlink()


def test_null_records_are_rejected_by_every_checker_without_raising() -> None:
    record = B.build_form(1)
    for check in (
        lambda: B.check_form(None, stem="sat-1"),
        lambda: E.check_evidence(record, None),
        lambda: E.check_checks(record, None),
        lambda: E.check_screen(None),
        lambda: conform(record, None)[0],
    ):
        assert rules_of(check()) == {"schema"}


# -- one id is authored once per invocation (R6) -------------------------------------------------


def write_authored(path: Path, data: dict) -> Path:
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return path


def test_the_same_complete_record_given_twice_is_rejected(
    forms: Path, tmp_path: Path, capsys
) -> None:
    record = load_yaml(forms / "sat-1.yaml")
    path = write_authored(tmp_path / "complete.yaml", authored(record))
    status, _, err = run(capsys, "conform", "--root", str(forms), "--complete", str(path))
    assert status == 0, err
    status, out, err = run(
        capsys, "conform", "--root", str(forms), "--complete", str(path), str(path)
    )
    assert status == 1 and "ok" not in out, "exit 0 for a repeated complete record was the defect"
    assert "authored twice" in err and "first in complete.yaml" in err
    assert err.count("authored twice") == 147


def test_overlapping_files_are_rejected_and_disjoint_files_are_not(
    forms: Path, tmp_path: Path, capsys
) -> None:
    record = load_yaml(forms / "sat-1.yaml")
    rw = write_authored(tmp_path / "rw.yaml", authored(record, "rw"))
    math = write_authored(tmp_path / "math.yaml", authored(record, "math"))
    status, _, err = run(capsys, "conform", "--root", str(forms), str(rw), str(math))
    assert status == 0, err
    overlap = authored(record, "math")
    overlap["items"] = overlap["items"][:3] + authored(record, "rw")["items"][:2]
    both = write_authored(tmp_path / "overlap.yaml", overlap)
    status, _, err = run(capsys, "conform", "--root", str(forms), str(rw), str(both))
    assert status == 1 and err.count("authored twice") == 2 and "first in rw.yaml" in err


# -- draft evidence is bound to the current revision, history to its own (R7) --------------------


def test_the_current_checks_round_must_carry_the_current_revision_and_digest() -> None:
    record = B.build_form(1)
    checks = F.synthetic_checks(record)
    assert E.check_checks(record, checks) == []
    assert checks["rounds"][0]["blueprint_hash"] == E.blueprint_hash(record), "a genuine digest"
    checks["rounds"][0]["blueprint_hash"] = F.HEX
    checks["rounds"][0]["revision"] = 2
    found = E.check_checks(record, checks)
    assert rules_of(found) == {"checks join"}
    assert len(found) == 2


def test_a_valid_historical_round_stays_valid_when_the_revision_moves() -> None:
    record = B.build_form(1)
    later, checks = F.synthetic_checks_history(record)
    assert later["blueprint_version"] == 2
    assert E.check_checks(later, checks) == [], "round 1 is history, round 2 is current"
    old = checks["rounds"][0]["covered_items"][0]["slot_hash"]
    new = checks["rounds"][1]["covered_items"][0]["slot_hash"]
    assert old != new, "the revision is part of the slot hash, so the rows differ"
    # The history is still bound to the blueprint: the same pair against revision 1 fails.
    assert "checks join" in rules_of(E.check_checks(record, checks))
    # And the current round alone is held to the current hash.
    checks["rounds"][1]["covered_items"][0]["slot_hash"] = old
    found = E.check_checks(later, checks)
    assert [v.where for v in found] == ["sat-1/checks round 2/sat-1-r1-q01"]


def test_freeze_evidence_over_two_revisions_checks_only_the_last_round_against_the_slots() -> None:
    record = B.build_form(1)
    later, evidence = F.synthetic_evidence_history(record)
    assert E.check_evidence(later, evidence) == []
    evidence["rounds"][0]["slots"][0]["slot_hash"] = F.HEX  # history is not recomputed
    assert E.check_evidence(later, evidence) == []


# -- screening rules (R8) ------------------------------------------------------------------------


def screen_row(**changes) -> dict:
    screen = F.synthetic_screen()
    screen["rounds"][0]["adjudications"][0].update(changes)
    return screen


def test_each_screen_rule_fixes_how_many_distinct_items_it_names() -> None:
    ids = list(F.SCREEN_IDS)
    digest = F.synthetic_digest
    cases = [
        ("prompt-similarity", [ids[0]], False),
        ("prompt-similarity", [ids[0], ids[0]], False),
        ("prompt-similarity", [ids[0], ids[2]], True),
        ("option-multiset", [ids[0]], False),
        ("key-leak", [ids[0]], False),
        ("key-leak", [ids[2], ids[0]], True),  # the source of the clue first: not sorted
        ("answer-phrase", [ids[2], ids[0]], True),
        ("internal-clue", [ids[0]], True),
        ("internal-clue", [ids[0], ids[2]], False),
        ("manual", [ids[0]], True),
        ("manual", [ids[0], ids[2]], True),
        ("manual", [ids[0], ids[0]], False),
    ]
    for rule, items, valid in cases:
        screen = F.synthetic_screen()
        row = screen["rounds"][0]["adjudications"][0]
        row.update(
            rule=rule,
            items=items,
            hashes=[digest(i) for i in items],
            score_ppm=None
            if rule in ("internal-clue", "key-leak", "answer-phrase", "manual")
            else 540000,
        )
        # the closing row follows its predecessor, so it is about the same candidate
        closing = screen["rounds"][0]["adjudications"][1]
        closing.update(rule=rule, items=items, hashes=row["hashes"], score_ppm=row["score_ppm"])
        found = E.check_screen(screen)
        assert (found == []) is valid, (rule, items, [str(v) for v in found])


def test_a_closing_row_must_be_about_its_predecessors_rule_and_items() -> None:
    screen = F.synthetic_screen()
    closing = screen["rounds"][0]["adjudications"][1]
    closing["items"] = [F.SCREEN_IDS[1], F.SCREEN_IDS[2]]
    closing["hashes"] = [F.synthetic_digest(i) for i in closing["items"]]
    found = E.check_screen(screen)
    assert [v.where for v in found] == ["reviews/sat/batch/screen round 1/sat-d-0002"]
    assert "the same rule and items" in found[0].limit
    # An open row is superseded once, and a closed row is not superseded at all.
    screen = F.synthetic_screen()
    rows = screen["rounds"][0]["adjudications"]
    rows.append(dict(rows[1], id="sat-d-0003"))
    found = E.check_screen(screen)
    assert [v.measured for v in found if "already superseded" in v.measured] == [
        "sat-d-0001 already superseded by sat-d-0002"
    ]
    screen = F.synthetic_screen()
    rows = screen["rounds"][0]["adjudications"]
    rows.append(dict(rows[1], id="sat-d-0003", supersedes="sat-d-0002"))
    found = E.check_screen(screen)
    assert any("already withdrawn" in v.measured for v in found)


@pytest.mark.parametrize("identifier", ["sat-d-0001", "sat-d-9999", "sat-d-10000", "sat-d-999999"])
def test_screen_accepts_canonical_id_boundaries(identifier: str) -> None:
    screen = F.synthetic_screen()
    rows = screen["rounds"][0]["adjudications"]
    predecessor = "sat-d-0000" if identifier == "sat-d-0001" else "sat-d-0001"
    rows[0]["id"] = predecessor
    rows[1]["id"] = identifier
    rows[1]["supersedes"] = predecessor
    assert E.check_screen(screen) == []


@pytest.mark.parametrize("identifier", ["sat-d-00000", "sat-d-01000", "sat-d-1000000"])
def test_screen_rejects_noncanonical_or_out_of_range_ids(identifier: str) -> None:
    screen = F.synthetic_screen()
    screen["rounds"][0]["adjudications"][0]["id"] = identifier
    assert any(v.rule == "schema" for v in E.check_screen(screen))


def test_screen_orders_and_supersedes_numerically_across_four_digit_boundary() -> None:
    screen = F.synthetic_screen()
    rows = screen["rounds"][0]["adjudications"]
    rows[0]["id"] = "sat-d-9999"
    rows[1]["id"] = "sat-d-10000"
    rows[1]["supersedes"] = "sat-d-9999"
    assert E.check_screen(screen) == []

    rows.reverse()
    found = E.check_screen(screen)
    assert any(v.measured == "id out of order" for v in found)
    assert any(v.measured == "supersedes sat-d-9999" for v in found)


# -- finding carry (R9) --------------------------------------------------------------------------


def test_an_open_finding_is_carried_until_it_is_closed() -> None:
    record = B.build_form(1)
    later, evidence = F.synthetic_evidence_history(record)
    assert E.check_evidence(later, evidence) == []
    evidence["rounds"][1]["findings"][0]["status"] = "disputed"
    assert E.check_evidence(later, evidence) == []
    evidence["rounds"][1]["findings"][0]["status"] = "fixed"
    assert E.check_evidence(later, evidence) == []
    # Closed in round 2, a finding may be absent from a later round, but never open again.
    evidence["rounds"].append(copy.deepcopy(evidence["rounds"][1]))
    evidence["rounds"][2].update(revision=3, date="2027-01-06")
    evidence["rounds"][2]["findings"] = []
    later["blueprint_version"] = 3
    for entry in evidence["rounds"][2:]:
        entry["blueprint_hash"] = E.blueprint_hash(later)
        entry["slots"] = E.slot_rows(later)
    assert E.check_evidence(later, evidence) == []
    # Removing the open finding from the next round is what used to pass cleanly.
    _, evidence = F.synthetic_evidence_history(record)
    evidence["rounds"][1]["findings"] = []
    found = E.check_evidence(later_of(record), evidence)
    assert [(v.rule, v.where) for v in found] == [("finding carry", "sat-1/evidence round 2/F-1")]


def later_of(record: dict) -> dict:
    return F.revised(record)


LEDGERS = ("evidence", "checks")


def history(ledger: str) -> tuple[dict, dict, dict]:
    """(the record, the later blueprint, the two-round ledger with F-1 open in both rounds)."""
    record = B.build_form(1)
    if ledger == "evidence":
        later, data = F.synthetic_evidence_history(record)
        return record, later, data
    later, data = F.synthetic_checks_history(record)
    return record, later, data


def check_ledger(ledger: str, later: dict, data: dict) -> list:
    return (E.check_evidence if ledger == "evidence" else E.check_checks)(later, data)


@pytest.mark.parametrize("ledger", LEDGERS)
def test_a_finding_keeps_its_item_and_criterion_until_it_is_closed(ledger: str) -> None:
    """R18: an open F-1 against one item, then a fixed F-1 against another, used to pass both
    validators, and the original concern vanished unresolved."""
    _, later, data = history(ledger)
    assert check_ledger(ledger, later, data) == []
    entry = data["rounds"][1]["findings"][0]
    entry.update(item="sat-1-r1-q02", status="fixed")
    found = check_ledger(ledger, later, data)
    assert [(v.rule, v.where) for v in found] == [("finding carry", f"sat-1/{ledger} round 2/F-1")]
    assert "item sat-1-r1-q02 after sat-1-r1-q01" in found[0].measured
    # The same id, still open, but about another item or criterion, is not a carry either.
    entry.update(status="open")
    assert rules_of(check_ledger(ledger, later, data)) == {"finding carry"}
    entry.update(item="sat-1-r1-q01", criterion="2" if ledger == "checks" else "3")
    entry.update(status="fixed")
    found = check_ledger(ledger, later, data)
    assert [(v.rule, v.where) for v in found] == [("finding carry", f"sat-1/{ledger} round 2/F-1")]
    assert "criterion" in found[0].measured
    # A closure about the same item and criterion is valid, and so is a new id for the new concern.
    entry.update(criterion="plan" if ledger == "evidence" else "1")
    assert check_ledger(ledger, later, data) == []
    data["rounds"][1]["findings"].append(dict(entry, id="F-2", item="sat-1-r1-q02", status="open"))
    assert check_ledger(ledger, later, data) == []


def test_the_freeze_compares_path_ids_with_the_written_table_not_the_derivation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """R15: a derivation that omits ``uu`` or names it ``zz`` used to validate generated evidence,
    because the absent row was skipped and the rest agreed with the same derivation."""
    record = B.build_form(1)
    original = E.derive_paths
    for name, substitute in (
        ("omitted", lambda plan: original(plan)[:3]),
        ("renamed", lambda plan: [*original(plan)[:3], ("zz", original(plan)[3][1])]),
    ):
        monkeypatch.setattr(E, "derive_paths", substitute)
        evidence = freeze(record)
        assert [row["id"] for row in evidence["rounds"][0]["paths"]] != list(K.PATH_IDS), name
        found = E.check_evidence(record, evidence)
        assert [(v.rule, v.where) for v in found] == [
            ("evidence paths", "sat-1/evidence round 1")
        ], name
    monkeypatch.undo()
    assert E.check_evidence(record, freeze(record)) == []


def test_a_historical_checks_round_cannot_claim_the_current_blueprint_digest() -> None:
    """R16: the digest includes the revision, so an earlier revision cannot share it; a round that
    names it is not history, and used to carry an arbitrary slot hash."""
    record, later, checks = history("checks")
    assert E.check_checks(later, checks) == []
    old = checks["rounds"][0]
    assert old["blueprint_hash"] == E.blueprint_hash(record) != E.blueprint_hash(later)
    old["blueprint_hash"] = E.blueprint_hash(later)
    old["covered_items"][0]["slot_hash"] = F.HEX
    found = E.check_checks(later, checks)
    assert [(v.rule, v.where) for v in found] == [("checks join", "sat-1/checks round 1")]
    assert "earlier revision" in found[0].limit
    # A genuinely historical digest, with a hash that no revision recomputes, stays valid.
    old["blueprint_hash"] = F.HEX
    assert E.check_checks(later, checks) == []


def test_historical_freeze_rounds_keep_a_valid_inventory_of_this_forms_ids() -> None:
    """R17: history is not recomputed against the current slot hashes, but it is not free text: a
    foreign or repeated slot id, empty slots or paths and a path of foreign items are rejected."""
    record, later, evidence = history("evidence")
    first = evidence["rounds"][0]
    assert E.check_evidence(later, evidence) == []
    assert first["slots"][0]["slot_hash"] != E.slot_rows(later)[0]["slot_hash"]

    def mutated(edit) -> list:
        copied = copy.deepcopy(evidence)
        edit(copied["rounds"][0])
        return E.check_evidence(later, copied)

    def foreign(round_: dict) -> None:
        round_["slots"][0]["id"] = "sat-2-r1-q01"

    def repeated(round_: dict) -> None:
        round_["slots"][1] = dict(round_["slots"][0])

    def renumbered(round_: dict) -> None:
        round_["slots"][0]["number"] = 9

    def empty_slots(round_: dict) -> None:
        round_["slots"] = []

    def empty_paths(round_: dict) -> None:
        round_["paths"] = []

    def reordered(round_: dict) -> None:
        round_["paths"].reverse()

    def path_foreign(round_: dict) -> None:
        round_["paths"][0]["item_ids"][0] = "sat-2-r1-q01"

    def path_other_module(round_: dict) -> None:
        round_["paths"][0]["item_ids"][0] = "sat-1-m2-upper-q01"

    def path_repeat(round_: dict) -> None:
        round_["paths"][1]["item_ids"][1] = round_["paths"][1]["item_ids"][0]

    def path_count(round_: dict) -> None:
        round_["paths"][2]["scored"] += 1

    def path_empty(round_: dict) -> None:
        round_["paths"][3].update(item_ids=[], presented=0, scored=0, pretests=[])

    def path_stray_pretest(round_: dict) -> None:
        round_["paths"][0]["pretests"][0] = "sat-1-m1-q01"

    def current_digest(round_: dict) -> None:
        round_["blueprint_hash"] = E.blueprint_hash(later)

    for edit in (
        foreign,
        repeated,
        renumbered,
        empty_slots,
        empty_paths,
        reordered,
        path_foreign,
        path_other_module,
        path_repeat,
        path_count,
        path_empty,
        path_stray_pretest,
        current_digest,
    ):
        found = mutated(edit)
        assert found, edit.__name__
        assert {v.rule for v in found} <= {"evidence slots", "evidence paths", "evidence hash"}
        assert all("round 1" in v.where for v in found), edit.__name__
    # A genuine earlier freeze with different hashes, and the same ids, is still history.
    evidence["rounds"][0]["slots"][0]["slot_hash"] = F.HEX
    assert E.check_evidence(later, evidence) == []
    assert record["form"] == "sat-1"


def _history_path(round_: dict, label: str) -> dict:
    return next(row for row in round_["paths"] if row["id"] == label)


def test_historical_paths_are_the_complete_ordered_reservations_of_their_modules() -> None:
    """R17 (round 3): a path with an item dropped and the counts adjusted, a reordered path and a
    one-item path used to pass; each must list every reserved id of its module tuple in order."""
    _, later, evidence = history("evidence")
    assert E.check_evidence(later, evidence) == []

    def mutated(edit) -> list:
        copied = copy.deepcopy(evidence)
        edit(_history_path(copied["rounds"][0], "ll"))
        return E.check_evidence(later, copied)

    def dropped(row: dict) -> None:
        row["item_ids"].remove("sat-1-r1-q01")
        row.update(presented=97, scored=89)

    def reordered(row: dict) -> None:
        row["item_ids"][0], row["item_ids"][1] = row["item_ids"][1], row["item_ids"][0]

    def one_item(row: dict) -> None:
        row.update(item_ids=["sat-1-r1-q01"], presented=1, scored=1, pretests=[])

    for edit in (dropped, reordered, one_item):
        found = mutated(edit)
        assert [(v.rule, v.where) for v in found] == [
            ("evidence paths", "sat-1/evidence round 1/path ll")
        ], edit.__name__
        assert "module and number order" in found[0].measured, edit.__name__


def test_a_historical_round_may_have_placed_its_pretests_elsewhere() -> None:
    """R17 (round 3): counts come from the round's own pretest flags, so a valid earlier freeze with
    other pretest slots still passes."""
    _, later, evidence = history("evidence")
    first = evidence["rounds"][0]
    row = next(r for r in first["slots"] if r["id"] == "sat-1-r1-q04")
    other = next(r for r in first["slots"] if r["id"] == "sat-1-r1-q05")
    assert row["pretest"] and not other["pretest"]
    row["pretest"], other["pretest"] = False, True
    for path in first["paths"]:
        if "sat-1-r1-q04" in path["item_ids"]:
            path["pretests"] = [
                "sat-1-r1-q05" if name == "sat-1-r1-q04" else name for name in path["pretests"]
            ]
    assert E.check_evidence(later, evidence) == []
    # The moved flag must still be reflected by the path.
    _history_path(first, "ll")["pretests"] = _history_path(evidence["rounds"][1], "ll")["pretests"]
    assert rules_of(E.check_evidence(later, evidence)) == {"evidence paths"}


def test_a_float_slot_number_in_history_is_a_violation_not_a_crash(
    forms: Path, tmp_path: Path, capsys
) -> None:
    """R21: ``number: !!float 1.0`` passes the schema and used to crash the formatter."""
    record = load_yaml(forms / "sat-1.yaml")
    later = copy.deepcopy(record)
    later["blueprint_version"] = 2
    evidence = {
        "schema_version": 1,
        "form": "sat-1",
        "rounds": [
            freeze(record)["rounds"][0],
            {**freeze(later)["rounds"][0], "revision": 2, "date": "2027-01-05"},
        ],
    }
    text = yaml.safe_dump(evidence, sort_keys=False).replace(
        "number: 1\n", "number: !!float 1.0\n", 1
    )
    assert "!!float" in text
    reviews = tmp_path / "reviews"
    (reviews / "sat-1").mkdir(parents=True)
    (reviews / "sat-1" / "blueprint.yaml").write_text(text, encoding="utf-8")
    (forms / "sat-1.yaml").write_text(yaml.safe_dump(later, sort_keys=False), encoding="utf-8")
    status, _, err = run(capsys, "check", "--root", str(forms), "--reviews", str(reviews))
    assert status == 1 and "Traceback" not in err and "Unknown format" not in err
    assert "evidence slots" in err


def test_a_finding_must_name_a_reservation_a_path_or_the_form() -> None:
    record = B.build_form(1)
    evidence = freeze(record)
    for name, valid in (
        ("sat-1-r1-q01", True),
        ("sat-1-m2-upper-q22", True),
        ("ll", True),
        ("uu", True),
        ("sat-1", True),
        ("sat-1-r1-q28", False),
        ("sat-2-r1-q01", False),
        ("xx", False),
    ):
        evidence["rounds"][0]["findings"] = [
            {"id": "F-1", "item": name, "criterion": "plan", "summary": "x", "status": "open"}
        ]
        assert (E.check_evidence(record, evidence) == []) is valid, name


# -- the freeze gate: --require-freeze (judgment call 9) ----------------------------------------


def write_reviews(reviews: Path, forms: Path, *, skip: tuple[str, ...] = ()) -> None:
    for number in range(1, 6):
        name = f"sat-{number}"
        record = load_yaml(forms / f"{name}.yaml")
        files = {
            "blueprint.yaml": freeze(record),
            "checks.yaml": {"schema_version": 1, "form": name, "rounds": []},
        }
        for file, data in files.items():
            if f"{name}/{file}" in skip:
                continue
            target = reviews / name / file
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    if "batch/screen.yaml" not in skip:
        (reviews / "batch").mkdir(parents=True, exist_ok=True)
        (reviews / "batch" / "screen.yaml").write_text(
            yaml.safe_dump({"schema_version": 1, "rounds": []}, sort_keys=False), encoding="utf-8"
        )


def test_an_empty_reviews_directory_passes_only_without_the_freeze_gate(
    forms: Path, tmp_path: Path, capsys
) -> None:
    reviews = tmp_path / "reviews"
    reviews.mkdir()
    assert run(capsys, "check", "--root", str(forms), "--reviews", str(reviews))[0] == 0
    status, _, err = run(
        capsys, "check", "--root", str(forms), "--reviews", str(reviews), "--require-freeze"
    )
    assert status == 1
    assert err.count("evidence files") == 11, "five blueprints, five checks and one screen"
    assert "sat-5/checks" in err and "batch/screen" in err


@pytest.fixture(scope="module")
def frozen(generated: Path, tmp_path_factory: pytest.TempPathFactory) -> Path:
    reviews = tmp_path_factory.mktemp("frozen") / "reviews"
    write_reviews(reviews, generated)
    return reviews


def test_the_freeze_gate_passes_with_all_eleven_files_and_names_a_missing_one(
    forms: Path, frozen: Path, tmp_path: Path, capsys
) -> None:
    status, out, err = run(
        capsys, "check", "--root", str(forms), "--reviews", str(frozen), "--require-freeze"
    )
    assert (status, err) == (0, ""), out
    for missing in ("sat-3/blueprint.yaml", "sat-5/checks.yaml", "batch/screen.yaml"):
        reviews = tmp_path / missing.replace("/", "-")
        shutil.copytree(frozen, reviews)
        (reviews / missing).unlink()
        status, _, err = run(
            capsys, "check", "--root", str(forms), "--reviews", str(reviews), "--require-freeze"
        )
        assert status == 1 and err.count("evidence files") == 1 and Path(missing).name in err


def test_the_freeze_gate_still_names_the_missing_files_of_a_broken_form(
    forms: Path, tmp_path: Path, capsys
) -> None:
    reviews = tmp_path / "reviews"
    write_reviews(reviews, forms, skip=("sat-2/blueprint.yaml",))
    (forms / "sat-2.yaml").write_text("null\n", encoding="utf-8")
    status, _, err = run(
        capsys, "check", "--root", str(forms), "--reviews", str(reviews), "--require-freeze"
    )
    assert status == 1 and "sat-2/blueprint" in err and "schema" in err


def test_the_freeze_gate_needs_the_reviews_option(forms: Path, capsys) -> None:
    assert run(capsys, "check", "--root", str(forms), "--require-freeze")[0] == 2


# -- the spec pin follows the spec file, not only the record (R12) --------------------------------


def test_a_changed_spec_file_fails_the_pin_while_the_manifests_keep_their_pins(
    forms: Path, tmp_path: Path, capsys, monkeypatch
) -> None:
    repo = tmp_path / "repo"
    for file, _blob in K.SPEC_PINS:
        (repo / file).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(B.REPO / file, repo / file)
    manifests_before = {p.name: p.read_bytes() for p in forms.iterdir()}
    assert B.check_root(forms, spec_root=repo)[0] == []
    with (repo / "specs/sat/calculator.md").open("a", encoding="utf-8") as handle:
        handle.write("\nA revised sentence.\n")
    violations, _ = B.check_root(forms, spec_root=repo)
    assert {v.rule for v in violations} == {"spec pin"} and len(violations) == 5
    assert all("calculator.md" in v.measured for v in violations)
    assert {p.name: p.read_bytes() for p in forms.iterdir()} == manifests_before
    monkeypatch.setattr(B, "REPO", repo)
    status, _, err = run(capsys, "check", "--root", str(forms))
    assert status == 1 and "review the blueprint against the revised file" in err
    assert run(capsys, "check", "--root", str(forms), "--no-spec-pin")[0] == 0
    (repo / "specs/sat/calculator.md").unlink()
    assert "absent" in run(capsys, "check", "--root", str(forms))[2]
