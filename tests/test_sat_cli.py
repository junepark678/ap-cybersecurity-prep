"""`apcy blueprint sat check | generate | conform`, evidence files and conformance (#367)."""

from __future__ import annotations

import copy
import os
import shutil
from pathlib import Path

import pytest
import yaml
from apcy import sat_blueprint as B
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
