"""The machine checks of the five Math pilot items of sat-1, the accepted-forms derivation, and
their agreement with the ledger.

`tests/sat_machine_sat1.py` recomputes every key by two methods; these tests hold its records equal
to the committed ledger rows and show that the checks fail when an input is changed."""

from __future__ import annotations

import copy
import json
import shutil
import subprocess
from fractions import Fraction
from pathlib import Path

import pytest
import sat_machine_lib as lib
import sat_machine_sat1 as machine
import yaml
from apcy.yamlio import load_yaml

LEDGER = Path("reviews/sat/sat-1/drafts.yaml")
MATH = sorted(machine.CHECKS)


@pytest.fixture(scope="module")
def recomputed() -> dict[str, dict]:
    return machine.records()


def test_every_math_pilot_item_has_a_record(recomputed: dict[str, dict]) -> None:
    assert sorted(recomputed) == MATH


def test_the_ledger_is_the_recomputed_ledger() -> None:
    assert load_yaml(LEDGER) == yaml.safe_load(yaml.safe_dump(machine.ledger(), sort_keys=False))


def test_the_records_name_two_methods_and_reproduce_the_distractors(
    recomputed: dict[str, dict],
) -> None:
    for name, found in recomputed.items():
        assert (
            len(set(found["methods"])) == 2
            and found["distractors"] == "reproduced"
            and found["result"] == "pass"
        ), name
        assert found["kind"] == ("structural" if name.endswith("q02") else "exact")


def test_only_the_student_produced_responses_list_accepted_forms(
    recomputed: dict[str, dict],
) -> None:
    assert recomputed["sat-1-m1-q06"]["accepted_forms"] == ["8"]
    assert recomputed["sat-1-m1-q09"]["accepted_forms"] == ["312.5"]
    assert all(
        recomputed[n]["accepted_forms"] == []
        for n in ("sat-1-m1-q02", "sat-1-m1-q14", "sat-1-m1-q16")
    )


# -- a changed input fails the check ------------------------------------------------------------


@pytest.fixture
def copy_of_items(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    target = tmp_path / "sat-1"
    shutil.copytree(machine.ITEMS, target)
    monkeypatch.setattr(machine, "ITEMS", target)
    return target


def edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


@pytest.mark.parametrize(
    ("item", "old", "new"),
    [
        ("sat-1-m1-q06", "extra: 7", "extra: 6"),
        ("sat-1-m1-q06", 'key: ["8"]', 'key: ["15"]'),
        ("sat-1-m1-q09", "raise: 20", "raise: 25"),
        ("sat-1-m1-q09", 'key: ["312.5"]', 'key: ["300"]'),
        ("sat-1-m1-q14", "count3: 4", "count3: 5"),
        ("sat-1-m1-q14", "key: A", "key: B"),
        ("sat-1-m1-q16", "h_const: 1", "h_const: 2"),
        ("sat-1-m1-q16", "key: C", "key: D"),
        ("sat-1-m1-q02", "key: B", "key: A"),
        ("sat-1-m1-q02", "h: 1", "h: 2"),
    ],
)
def test_a_changed_input_or_key_fails_its_check(
    copy_of_items: Path, item: str, old: str, new: str
) -> None:
    edit(copy_of_items / f"{item}.yaml", old, new)
    with pytest.raises(machine.CheckFailure):
        machine.CHECKS[item]()


def test_a_figure_changed_without_its_params_fails(copy_of_items: Path) -> None:
    edit(
        copy_of_items / "figures" / "sat-1-m1-q14.fig.yaml",
        "[1, 3, 6, 4, 4, 2]",
        "[1, 3, 6, 4, 3, 3]",
    )
    with pytest.raises(machine.CheckFailure):
        machine.check_q14()


def test_a_task_edited_with_its_binding_still_fails(copy_of_items: Path) -> None:
    path = copy_of_items / "sat-1-m1-q09.yaml"
    edit(path, "lowers the new price by <<cut>>%", "lowers the new price by <<cut>> percent")
    with pytest.raises(machine.CheckFailure):
        machine.check_q09()


# -- the accepted-forms derivation --------------------------------------------------------------

CARRY = {
    "9.99996": ["9.999", "10"],
    "4.37682": ["4.376", "4.377"],
    "2/3": ["2/3", ".6666", ".6667", "0.666", "0.667"],
    "1234.56": ["1234", "1235"],
    "-5/7": ["-5/7", "-.7142", "-.7143", "-0.714"],
    "0": ["0"],
    "-12.34": ["-12.34"],
    "312.5": ["312.5"],
    "12345.67": ["12345", "12346"],
}


@pytest.mark.parametrize(("key", "forms"), CARRY.items())
def test_the_forms_of_carry_cases_and_exact_keys(key: str, forms: list[str]) -> None:
    value = lib.parse(key)
    assert value is not None
    assert lib.accepted_spellings(value) == lib.accepted_spellings(value, lib.values_by_places)
    shortest = lib.forms_of(value)
    assert {lib.parse(f) for f in forms} == {lib.parse(f) for f in shortest}


def test_the_rejection_examples_of_the_specification() -> None:
    four = lib.parse("4.37682")
    assert lib.accepts("4.376", four, lib.values_by_digit_cut(four)) and lib.accepts(
        "4.377", four, lib.values_by_digit_cut(four)
    )
    assert not lib.accepts("4.37", four, lib.values_by_digit_cut(four))
    two_thirds = lib.parse("2/3")
    cut = lib.values_by_digit_cut(two_thirds)
    assert not lib.accepts(".666", two_thirds, cut) and not lib.accepts("0.6667", two_thirds, cut)
    assert lib.accepts(".6667", two_thirds, cut) and lib.accepts("0.667", two_thirds, cut)
    assert not lib.accepts("1 1/2", lib.parse("1.5"), {})


def test_a_carry_case_accepts_the_rounded_whole_number() -> None:
    key = Fraction(999996, 100000)
    approx = lib.values_by_digit_cut(key)
    assert (
        lib.accepts("10", key, approx)
        and lib.accepts("10.00", key, approx)
        and lib.accepts("9.999", key, approx)
    )
    assert not lib.accepts("9.99", key, approx) and not lib.accepts("10.1", key, approx)
    assert lib.parse("9.996") is not None and not lib.accepts(
        "10", Fraction(9996, 1000), lib.values_by_digit_cut(Fraction(9996, 1000))
    )


def test_the_derivation_agrees_with_the_typescript_grader(tmp_path: Path) -> None:
    """Skipped only when node is absent; with node on PATH a failure to read the grader fails."""
    if shutil.which("node") is None:
        pytest.skip("node is not installed")
    keys = list(CARRY) + ["9.996", "1/3", "7/8", "0.0004", "99999.5", "-1/3", "8"]
    spells = lib.spellings()
    (tmp_path / "in.json").write_text(
        json.dumps({"keys": keys, "spells": spells}), encoding="utf-8"
    )
    script = tmp_path / "grade.mjs"
    reference = Path("app/src/contracts/numeric-entry.ts").resolve().as_posix()
    script.write_text(
        f"import {{ gradeEntry }} from '{reference}';\nimport fs from 'fs';\n"
        "const d = JSON.parse(fs.readFileSync(process.argv[2]));\nconst out = {};\n"
        "for (const k of d.keys) out[k] = d.spells.filter(s => gradeEntry(s, k) === 'correct');\n"
        "fs.writeFileSync(process.argv[3], JSON.stringify(out));\n",
        encoding="utf-8",
    )
    done = subprocess.run(
        ["node", str(script), str(tmp_path / "in.json"), str(tmp_path / "out.json")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert done.returncode == 0, f"node cannot read the TypeScript grader: {done.stderr[-300:]}"
    graded = json.loads((tmp_path / "out.json").read_text(encoding="utf-8"))
    for key in keys:
        value = lib.parse(key)
        assert value is not None
        assert sorted(graded[key]) == sorted(lib.accepted_spellings(value)), key


def test_a_check_failure_reports_not_passes(copy_of_items: Path) -> None:
    edit(copy_of_items / "sat-1-m1-q16.yaml", "f_slope: 3", "f_slope: 2")
    with pytest.raises(machine.CheckFailure):
        machine.check_q16()
    assert copy.deepcopy(machine.CHECKS) == machine.CHECKS


def test_regenerating_the_ledger_keeps_the_editorial_events_and_findings(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    committed = load_yaml(LEDGER)
    committed["editorial"] = [
        {
            "id": "sat-1-E001",
            "date": "2026-12-21",
            "author_lines": ["claude-sonnet"],
            "reviewer": {"model": "gpt-6.3-astra", "family": "openai", "line": "gpt-astra"},
            "items": [committed["rows"][0]["item"]],
            "source_sha256": "0" * 64,
            "verdict": "pass",
            "report": "reviews/sat/sat-1/editorial-pilot.md",
            "findings": [],
        }
    ]
    committed["findings"] = [
        {
            "id": "sat-1-F001",
            "item": committed["rows"][0]["item"],
            "kind": "clue",
            "status": "open",
            "summary": "A cue.",
        }
    ]
    path = tmp_path / "drafts.yaml"
    path.write_text(yaml.safe_dump(committed, sort_keys=False), encoding="utf-8")
    monkeypatch.setattr(machine, "LEDGER", path)
    again = machine.ledger()
    assert again["editorial"] == committed["editorial"]
    assert again["findings"] == committed["findings"]
