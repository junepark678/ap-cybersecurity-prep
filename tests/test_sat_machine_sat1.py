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
from apcy import sat_figures
from apcy.yamlio import load_yaml

LEDGER = Path("reviews/sat/sat-1/drafts.yaml")
MATH = sorted(machine.CHECKS)


@pytest.fixture(scope="module")
def recomputed() -> dict[str, dict]:
    return machine.records()


def drafted_math() -> list[str]:
    """The Math records on disk, by id (read from the files, not from `CHECKS`)."""
    return sorted(
        load_yaml(path)["id"]
        for path in machine.ITEMS.glob("sat-1-m*-q*.yaml")
        if load_yaml(path)["slot"]["module"].startswith("m")
    )


def test_every_math_item_has_a_record(recomputed: dict[str, dict]) -> None:
    assert sorted(recomputed) == drafted_math()
    first = next(m for m in load_yaml(machine.BLUEPRINT)["modules"] if m["id"] == "m1")
    assert {slot["id"] for slot in first["slots"]} <= set(recomputed)  # all 22 slots of m1


def test_the_ledger_is_the_recomputed_ledger() -> None:
    assert load_yaml(LEDGER) == yaml.safe_load(yaml.safe_dump(machine.ledger(), sort_keys=False))


STRUCTURAL = {"sat-1-m1-q02", "sat-1-m2-lower-q01", "sat-1-m2-lower-q19"}


def test_the_records_name_two_methods_and_reproduce_the_distractors(
    recomputed: dict[str, dict],
) -> None:
    for name, found in recomputed.items():
        assert (
            len(set(found["methods"])) == 2
            and found["distractors"] == "reproduced"
            and found["result"] == "pass"
        ), name
        assert found["kind"] == ("structural" if name in STRUCTURAL else "exact"), name


STRUCTURAL = {"sat-1-m1-q02", "sat-1-m2-upper-q01", "sat-1-m2-upper-q06", "sat-1-m2-upper-q19"}

SPR = {
    "sat-1-m1-q05": ["26"],
    "sat-1-m1-q06": ["8"],
    "sat-1-m1-q09": ["312.5"],
    "sat-1-m1-q12": ["42"],
    "sat-1-m1-q17": ["9"],
    "sat-1-m1-q18": ["5.4"],
}
M2_UPPER_SPR = {
    "sat-1-m2-upper-q04": [".45"],
    "sat-1-m2-upper-q06": ["6"],
    "sat-1-m2-upper-q07": ["14.66", "14.67", "44/3"],
    "sat-1-m2-upper-q11": ["7.2"],
    "sat-1-m2-upper-q18": ["2.666", "2.667", "8/3"],
}
SPR_ALL = {**SPR, **M2_UPPER_SPR}
M2_LOWER_SPR = {
    "sat-1-m2-lower-q04": [".32"],
    "sat-1-m2-lower-q06": ["15/4"],
    "sat-1-m2-lower-q07": ["3"],
    "sat-1-m2-lower-q11": ["9/4"],
    "sat-1-m2-lower-q18": ["11"],
}
SPR_ALL = {**SPR_ALL, **M2_LOWER_SPR}


def test_only_the_student_produced_responses_list_accepted_forms(
    recomputed: dict[str, dict],
) -> None:
    for name, forms in SPR_ALL.items():
        assert recomputed[name]["accepted_forms"] == forms, name
    assert all(recomputed[n]["accepted_forms"] == [] for n in MATH if n not in SPR_ALL)


def test_a_fraction_key_is_accepted_as_the_same_value_and_its_neighbours_are_refused() -> None:
    value = lib.parse("27/5")
    assert value == lib.parse("5.4")
    cut = lib.values_by_digit_cut(value)
    assert lib.accepts("5.4", value, cut) and lib.accepts("27/5", value, cut)
    assert not lib.accepts("5.3", value, cut) and not lib.accepts("5.5", value, cut)


def test_the_slots_that_ask_for_a_response_are_the_six_student_produced_ones() -> None:
    from apcy.yamlio import load_yaml as read

    blueprint = read(machine.BLUEPRINT)
    module = next(m for m in blueprint["modules"] if m["id"] == "m1")
    asked = sorted(s["id"] for s in module["slots"] if s["format"] == "spr")
    assert asked == sorted(n for n in SPR_ALL if "-m1-" in n)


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
        ("sat-1-m1-q01", "factor: 5", "factor: 6"),
        ("sat-1-m1-q01", "key: D", "key: C"),
        ("sat-1-m1-q03", "hours: 2", "hours: 3"),
        ("sat-1-m1-q03", "key: C", "key: B"),
        ("sat-1-m1-q04", "bottom: 10", "bottom: 11"),
        ("sat-1-m1-q04", "key: B", "key: C"),
        ("sat-1-m1-q05", "start: 4", "start: 5"),
        ("sat-1-m1-q05", 'key: ["26"]', 'key: ["22"]'),
        ("sat-1-m1-q07", "px: 3", "px: 4"),
        ("sat-1-m1-q07", "key: A", "key: B"),
        ("sat-1-m1-q08", "const: 5", "const: 6"),
        ("sat-1-m1-q08", "key: D", "key: C"),
        ("sat-1-m1-q10", "revenue: 470", "revenue: 480"),
        ("sat-1-m1-q10", "key: C", "key: B"),
        ("sat-1-m1-q11", "const3: 5", "const3: 6"),
        ("sat-1-m1-q11", "key: D", "key: C"),
        ("sat-1-m1-q12", "a_const: 10", "a_const: 11"),
        ("sat-1-m1-q12", 'key: ["42"]', 'key: ["69"]'),
        ("sat-1-m1-q13", "b2: 6", "b2: 7"),
        ("sat-1-m1-q13", "key: C", "key: B"),
        ("sat-1-m1-q15", "linear: 12", "linear: 10"),
        ("sat-1-m1-q15", "key: B", "key: A"),
        ("sat-1-m1-q17", "shift: 7", "shift: 8"),
        ("sat-1-m1-q17", 'key: ["9"]', 'key: ["6"]'),
        ("sat-1-m1-q18", "qy: 1", "qy: 2"),
        ("sat-1-m1-q18", 'key: ["5.4"]', 'key: ["6.6"]'),
        ("sat-1-m1-q19", "dc: 16", "dc: 17"),
        ("sat-1-m1-q19", "key: A", "key: B"),
        ("sat-1-m1-q20", "y4: 26", "y4: 27"),
        ("sat-1-m1-q20", "key: D", "key: C"),
        ("sat-1-m1-q21", "n2: 2", "n2: 3"),
        ("sat-1-m1-q21", "key: B", "key: A"),
        ("sat-1-m1-q22", "d: 9", "d: 8"),
        ("sat-1-m1-q22", "key: A", "key: B"),
    ],
)
def test_a_changed_input_or_key_fails_its_check(
    copy_of_items: Path, item: str, old: str, new: str
) -> None:
    edit(copy_of_items / f"{item}.yaml", old, new)
    with pytest.raises(machine.CheckFailure):
        machine.CHECKS[item]()


@pytest.mark.parametrize(
    ("item", "old", "new"),
    [
        ("sat-1-m1-q08", "op: plot\n    expr: 4*x", "op: evaluate\n    expr: 4*x"),
        ("sat-1-m1-q08", "op: plot\n    expr: x^2-5", "op: evaluate\n    expr: x^2-5"),
        ("sat-1-m1-q08", "is (5, 20)", "is (5, 21)"),
        ("sat-1-m1-q08", "with the window extended so y reaches 20, ", ""),
        ("sat-1-m1-q08", "y reaches 20", "y reaches 10"),
        ("sat-1-m1-q17", "once, at x = 9", "once, at x = 99"),
        ("sat-1-m1-q17", "starts at (5, 0)", "starts at (5, 0.5)"),
        ("sat-1-m1-q08", "opens upward", "meets the line"),
        ("sat-1-m1-q08", "at (0, -5)", "at (0, -4)"),
        ("sat-1-m1-q17", "op: plot\n    expr: x-7", "op: evaluate\n    expr: x-7"),
        ("sat-1-m1-q17", "starts at (5, 0)", "starts at (5, 1)"),
        ("sat-1-m1-q17", "once, at x = 9", "once, at x = 8"),
        ("sat-1-m1-q20", 'expr: 3*4.5+12\n    reads: "25.5"', 'expr: 3*4.5+12\n    reads: "99"'),
        ("sat-1-m1-q20", "expr: 3*4.5+12", "expr: 3*4.5+13"),
        ("sat-1-m1-q03", 'reads: "960"', 'reads: "96"'),
        ("sat-1-m1-q04", 'reads: "58"', 'reads: "57"'),
    ],
)
def test_the_calculator_path_is_checked_for_its_operations_and_what_it_reads(
    copy_of_items: Path, item: str, old: str, new: str
) -> None:
    """A plot cannot become an evaluation, a first plot cannot report a crossing with a curve not
    yet plotted, and a recorded readout that is false fails the check, schema and item rules
    notwithstanding."""
    edit(copy_of_items / f"{item}.yaml", old, new)
    with pytest.raises(machine.CheckFailure):
        machine.CHECKS[item]()


@pytest.mark.parametrize(
    ("item", "first", "second"),
    [("sat-1-m1-q08", "x^2-5", "4*x"), ("sat-1-m1-q17", "sqrt(x-5)", "x-7")],
)
def test_two_plots_swapped_describe_the_wrong_curves_and_fail(
    copy_of_items: Path, item: str, first: str, second: str
) -> None:
    path = copy_of_items / f"{item}.yaml"
    text = path.read_text(encoding="utf-8")
    assert f"expr: {first}\n" in text and f"expr: {second}\n" in text
    swapped = text.replace(f"expr: {first}\n", "expr: @@\n").replace(
        f"expr: {second}\n", f"expr: {first}\n"
    )
    path.write_text(swapped.replace("expr: @@\n", f"expr: {second}\n"), encoding="utf-8")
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


@pytest.mark.parametrize(
    ("item", "path", "old", "new"),
    [
        ("sat-1-m1-q04", "figures/sat-1-m1-q04.fig.yaml", '"10"', '"11"'),
        ("sat-1-m1-q04", "figures/sat-1-m1-q04.fig.yaml", "x: 10, y: 4", "x: 11, y: 4"),
        ("sat-1-m1-q19", "figures/sat-1-m1-q19.fig.yaml", "x: 9, y: 12", "x: 9, y: 13"),
        ("sat-1-m1-q19", "figures/sat-1-m1-q19.fig.yaml", '"16"', '"17"'),
        ("sat-1-m1-q05", "figures/sat-1-m1-q05.fig.yaml", "x: 4, y: 12", "x: 4, y: 13"),
        ("sat-1-m1-q20", "figures/sat-1-m1-q20.fig.yaml", "x: 4, y: 26", "x: 4, y: 27"),
    ],
)
def test_a_figure_changed_without_its_params_or_its_drawing_fails(
    copy_of_items: Path, item: str, path: str, old: str, new: str
) -> None:
    edit(copy_of_items / path, old, new)
    with pytest.raises(machine.CheckFailure):
        machine.CHECKS[item]()


def test_a_geometry_check_reads_the_coordinates_not_only_the_labels(copy_of_items: Path) -> None:
    """A to-scale spec cannot be re-drawn with a label that contradicts its coordinates, and the
    committed drawing no longer matches a spec whose corner moved, so the key check refuses it."""
    spec_path = copy_of_items / "figures" / "sat-1-m1-q04.fig.yaml"
    edit(spec_path, "x: 10, y: 0, label: B", "x: 12, y: 0, label: B")
    with pytest.raises(sat_figures.FigureError):
        sat_figures.render(sat_figures.load_spec(spec_path))
    with pytest.raises(machine.CheckFailure):
        machine.check_q04()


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


@pytest.mark.parametrize("key", ["27/5", "9.99996", "-5/7", "0.0004", "1/3"])
def test_indexed_spellings_match_the_original_scan(key: str) -> None:
    value = lib.parse(key)
    assert value is not None
    for derive in (lib.values_by_digit_cut, lib.values_by_places):
        approximations = derive(value)
        expected = [entry for entry in lib.spellings() if lib.accepts(entry, value, approximations)]
        assert lib.accepted_spellings(value, derive) == expected


def test_indexed_spellings_call_the_supplied_derivation_for_each_query() -> None:
    value = Fraction(1, 3)
    calls = 0

    def derive(key: Fraction) -> lib.Approximations:
        nonlocal calls
        calls += 1
        return lib.values_by_digit_cut(key)

    first = lib.accepted_spellings(value, derive)
    second = lib.accepted_spellings(value, derive)
    assert first == second and calls == 2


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
    names = [name for name in machine.CHECKS if name in SPR_ALL]
    assert sorted(names) == sorted(SPR_ALL)  # every drafted student-produced slot has a check
    drafted = [machine.load(name)["key"][0] for name in names]  # keys, read from their records
    keys = list(CARRY) + ["9.996", "1/3", "7/8", "0.0004", "99999.5", "-1/3", "8", "27/5", *drafted]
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
