"""Run the registered production checks against temporary, sparse exam directories."""

import shutil
import sys
from pathlib import Path

import pytest
import yaml
from apcy import cli
from apcy.blueprint_constants import ITEM_OPTION_ORDER
from apcy.yamlio import load_yaml
from helpers import edit_yaml

REPO = Path(__file__).resolve().parents[1]
FIXTURE = REPO / "exams/fixtures/fx-verify"
EXAM = Path("exams/exam-2")
SHARED = EXAM / "stimuli/exam-2-s02.yaml"
COUNT = EXAM / "items/q24.yaml"
CONCEPTUAL = EXAM / "items/q03.yaml"
INLINE = Path("exams/exam-5/items/q05.yaml")


def run(*args):
    with pytest.MonkeyPatch.context() as patch, pytest.raises(SystemExit) as result:
        patch.setattr(sys, "argv", ["apcy", *map(str, args)])
        cli.main()
    return result.value.code


def write_record(path, record):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(record, sort_keys=False), encoding="utf-8")


@pytest.fixture
def drafts(tmp_path, monkeypatch):
    """Use the fixture's two login-history hooks on one shared log, leaving q25 open."""
    monkeypatch.chdir(tmp_path)
    Path("blueprints").mkdir()
    for exam, records in (
        ("exam-2", [(3, 17), (24, 12), (26, 14)]),
        ("exam-5", [(5, 12)]),
    ):
        plan = Path("blueprints") / f"{exam}.yaml"
        shutil.copyfile(REPO / plan, plan)
        slots = {s["number"]: s for s in load_yaml(plan)["slots"]}
        for number, source in records:
            slot = slots[number]
            item = load_yaml(FIXTURE / f"items/q{source:02d}.yaml")
            for field in (
                "unit",
                "topic",
                "lo",
                "ek",
                "skill",
                "ai_support",
                "difficulty",
                "set_id",
            ):
                item[field] = slot[field]
            item.update(
                exam=exam,
                id=f"{exam}-q{number:02d}",
                number=number,
                skill_category=int(slot["skill"][0]),
                option_order=ITEM_OPTION_ORDER[slot["option_order"]],
            )
            if source == 14:
                for field in ("options", "option_evidence"):
                    choices = item[field]
                    choices["B"], choices["D"] = choices["D"], choices["B"]
                item["key"] = "B"
            assert item["key"] == slot["planned_key"]
            if slot["set_id"]:
                stimulus = dict(
                    schema_version=1,
                    id=slot["set_id"],
                    exam=exam,
                    title="Login history",
                    kind="log",
                    blocks=item["stimulus"]["blocks"],
                )
                if SHARED.exists():
                    assert load_yaml(SHARED) == stimulus
                else:
                    write_record(SHARED, stimulus)
                item["stimulus"] = {"ref": slot["set_id"]}
            write_record(Path("exams") / exam / "items" / f"q{number:02d}.yaml", item)


def test_registered_gate_skips_readmes_and_fixtures(tmp_path, monkeypatch, capsys):
    gates = (REPO / "registry/gates.txt").read_text().splitlines()
    assert gates.count("uv run apcy draft gate") == 1
    monkeypatch.chdir(tmp_path)
    EXAM.mkdir(parents=True)
    (EXAM / "README.md").touch()
    write_record(Path("exams/fixtures/exam-1/items/q01.yaml"), {})
    assert run("draft", "gate") == 0
    assert "no draft records yet" in capsys.readouterr().out
    assert run("verify", "--partial", EXAM) == 1
    assert run("validate", "--partial", EXAM) == 1


@pytest.mark.parametrize("name", ["unit-1/q05.yaml", "q05.yml", "q05.YAML", "../q05.yaml"])
def test_gate_rejects_unloaded_records_even_when_only_record(drafts, capsys, name):
    target = INLINE.parent / name
    target.parent.mkdir(parents=True, exist_ok=True)
    INLINE.rename(target)
    assert run("draft", "gate") == 1
    assert "unexpected draft record path" in capsys.readouterr().out


def test_gate_validates_layout_with_renderer_rules(drafts):
    layout = EXAM / "layout.yaml"
    write_record(layout, {"break_before": [1, 60]})
    assert run("draft", "gate") == 0
    for invalid in ({"break_before": [61]}, {"break_before": [True]}, {"key": "A"}):
        write_record(layout, invalid)
        assert run("draft", "gate") == 1
    layout.write_text("break_before: [", encoding="utf-8")
    assert run("draft", "gate") == 1


def test_partial_verify_rejects_duplicates_without_manifest(drafts, capsys):
    shutil.copyfile(INLINE, INLINE.with_name("q005.yaml"))
    assert run("verify", "--partial", INLINE.parents[1]) == 1
    output = capsys.readouterr()
    assert "repeated 5" in output.out + output.err


def test_gate_checks_both_partial_exams_and_reports_coverage(drafts, capsys):
    assert run("draft", "gate") == 0
    out = capsys.readouterr().out
    assert "exams/exam-2: 2 script-verified, 1 conceptual" in out
    assert "conceptual in exam-2 (not script-verified): q03" in out
    assert "exams/exam-5: 1 script-verified, 0 conceptual" in out
    assert "exam-2: 57 of 60 slots have no item yet" in out
    assert "exam-5: 1 of 60 keys drafted" in out
    assert "apcy blueprint conform: ok (2 exam(s))" in out
    assert "apcy keys check: ok (2 exam(s))" in out


@pytest.mark.parametrize("manifest", [False, True])
def test_partial_mode_is_explicit_and_allows_numbering_gaps(drafts, manifest):
    if manifest:
        data = load_yaml(FIXTURE / "manifest.yaml")
        data["exam"] = EXAM.name
        data["section1"]["question_count"] = 60
        write_record(EXAM / "manifest.yaml", data)
    for command in ("validate", "verify"):
        assert run(command, "--partial", EXAM) == 0
        assert run(command, EXAM) == 1
    assert run("draft", "gate") == 0


def test_gate_recomputes_from_printed_shared_log_without_a_key_change(drafts, capsys):
    def change_row(log):
        row = log["blocks"][0]["rows"][1]
        row["text"] = row["text"].replace("Failed password", "Accepted password")

    edit_yaml(SHARED, change_row)
    assert run("draft", "gate") == 1
    captured = capsys.readouterr()
    assert "exam-2-q24: key is B but the predicate of hook logs.count-matching selects A" in (
        captured.err
    )
    assert "apcy blueprint conform: ok" in captured.out
    assert "apcy keys check: ok" in captured.out


def test_missing_shared_stimulus_fails_both_checks(drafts, capsys):
    SHARED.unlink()
    assert run("draft", "gate") == 1
    assert "no stimulus record exam-2-s02" in capsys.readouterr().err
    assert run("verify", "--partial", EXAM) == 1
    assert "missing stimulus 'exam-2-s02'" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("path", "change", "expected"),
    [
        (COUNT, lambda d: d.pop("option_evidence"), "'option_evidence' is a required property"),
        (COUNT, lambda d: d.update(artifacts=[]), "artifacts: declared []"),
        (SHARED, lambda d: d.update(exam="exam-1"), "does not match directory 'exam-2'"),
        (CONCEPTUAL, lambda d: d.update(id="exam-1-q03"), "should be exam-2-q03"),
        (CONCEPTUAL, lambda d: d.update(difficulty="hard"), "slot match (difficulty)"),
        (CONCEPTUAL, lambda d: d.update(key="D"), "planned key"),
        (INLINE, lambda d: d["verification"].update(hook="logs.unknown"), "unknown hook"),
        # Leave the computed key and slot unchanged. Only the key-order gate can catch this.
        (INLINE, lambda d: d["options"]["D"][0].update(text="1"), "numbers ascending"),
    ],
)
def test_seeded_gate_failures(drafts, path, change, expected, capsys):
    edit_yaml(path, change)
    assert run("draft", "gate") == 1
    assert expected in capsys.readouterr().err


def test_broken_first_exam_does_not_hide_a_later_hook_failure(drafts, capsys):
    COUNT.write_text("id: [broken")
    edit_yaml(INLINE, lambda d: d["options"]["B"][0].update(text="8"))
    assert run("draft", "gate") == 1
    errors = capsys.readouterr().err
    assert "q24.yaml" in errors and "YAML error" in errors
    assert "exam-5-q05: no option satisfies" in errors
