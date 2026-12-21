"""The SAT item source records: schema, slot echo, passage and answer rules, hashes, the
projection `sat conform` reads, the CLI and the schema-v2 plan source derived from them.

The nine pilot records of `sat-1` are checked as committed, then each rule is shown to fire on a
mutated copy, so a rule that stops working fails here and not silently."""

from __future__ import annotations

import copy
import json
import shutil
from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy import sat_items as I  # noqa: E741
from apcy.blueprint import schema_violations
from apcy.sat_cli import sat_main
from apcy.sat_conform import conform
from apcy.versioned import compile_plan
from apcy.yamlio import load_yaml

ROOT = Path("items/sat")
BASE = ROOT / "sat-1"
BLUEPRINT = Path("blueprints/sat/sat-1.yaml")
PILOT = [
    "sat-1-r1-q08",
    "sat-1-r1-q12",
    "sat-1-r1-q16",
    "sat-1-r1-q25",
    "sat-1-m1-q02",
    "sat-1-m1-q06",
    "sat-1-m1-q09",
    "sat-1-m1-q14",
    "sat-1-m1-q16",
]
SPR = {"sat-1-m1-q06", "sat-1-m1-q09"}


@pytest.fixture(scope="module")
def record() -> dict[str, Any]:
    return load_yaml(BLUEPRINT)


@pytest.fixture(scope="module")
def items() -> dict[str, dict[str, Any]]:
    loaded, problems = I.load_form_items(ROOT, "sat-1")
    assert problems == []
    return loaded


def rules(found: list[Any]) -> set[str]:
    return {v.rule.split(" (")[0] for v in found}


def check(record: dict[str, Any], item: dict[str, Any], base: Path = BASE) -> list[Any]:
    module, slot = I.reservations(record)[item["id"]]
    return I.check_item(item, module, slot, base)


def mutate(items: dict[str, dict[str, Any]], name: str, edit: Any) -> dict[str, Any]:
    item = copy.deepcopy(items[name])
    edit(item)
    return item


# -- the committed pilot ------------------------------------------------------------------------


def test_the_pilot_is_exactly_the_nine_planned_slots(items: dict[str, dict[str, Any]]) -> None:
    assert sorted(items) == sorted(PILOT)


def test_the_committed_pilot_passes_every_rule(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    assert I.check_form(record, items, BASE) == []


@pytest.mark.parametrize("name", PILOT)
def test_every_record_matches_its_blueprint_slot(
    name: str, record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    module, slot = I.reservations(record)[name]
    echo = items[name]["slot"]
    for field, value in slot.items():
        if field != "id":
            assert echo[field if field != "number" else "number"] == value, field
    assert echo["module"] == module["id"]


@pytest.mark.parametrize("name", PILOT)
def test_every_record_passes_its_schema(name: str, items: dict[str, dict[str, Any]]) -> None:
    assert schema_violations(BASE / f"{name}.yaml", "sat-item", items[name]) == []


def test_the_pilot_keys_and_formats(items: dict[str, dict[str, Any]]) -> None:
    keys = {name: items[name]["key"] for name in PILOT}
    assert keys == {
        "sat-1-r1-q08": "C",
        "sat-1-r1-q12": "A",
        "sat-1-r1-q16": "D",
        "sat-1-r1-q25": "B",
        "sat-1-m1-q02": "B",
        "sat-1-m1-q06": ["8"],
        "sat-1-m1-q09": ["312.5"],
        "sat-1-m1-q14": "A",
        "sat-1-m1-q16": "C",
    }
    assert {n for n in PILOT if "options" not in items[n]} == SPR


def test_every_rw_stimulus_is_in_the_length_band(items: dict[str, dict[str, Any]]) -> None:
    for name in PILOT[:4]:
        assert 150 <= I.passage_length(items[name]) <= 900, name


def test_the_hashes_are_stable_and_cover_the_figure_bytes(items: dict[str, dict[str, Any]]) -> None:
    first = I.hashes(items, BASE)
    assert first == I.hashes(items, BASE) and len(set(first.values())) == len(PILOT)
    changed = copy.deepcopy(items)
    changed["sat-1-m1-q14"]["figure"]["alt"] += " "
    assert I.hashes(changed, BASE)["sat-1-m1-q14"] != first["sat-1-m1-q14"]


def test_the_authored_projection_conforms_to_the_blueprint(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    found, notices = conform(record, I.authored(record, items), complete=False, label="sat-1")
    assert found == []
    assert any("9 of 147" in n for n in notices)


# -- each rule fires ----------------------------------------------------------------------------


def test_a_slot_echo_that_differs_is_found(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    item = mutate(items, "sat-1-r1-q08", lambda i: i["slot"].update(difficulty="hard"))
    assert "item slot" in rules(check(record, item))


def test_a_passage_outside_the_band_is_found(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    item = mutate(
        items,
        "sat-1-r1-q16",
        lambda i: i["passage"]["paragraphs"].__setitem__(0, "Too short ______ now."),
    )
    assert "item passage" in rules(check(record, item))


def test_a_paired_text_needs_both_labels(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    item = mutate(items, "sat-1-r1-q08", lambda i: i["passage"]["texts"][1].update(label="Text 3"))
    assert rules(check(record, item)) & {"item passage", "item schema"}


def test_a_quote_that_is_not_in_the_passage_is_found(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    item = mutate(
        items,
        "sat-1-r1-q08",
        lambda i: i["support"]["quotes"].append("a sentence the passage never says"),
    )
    assert "item support" in rules(check(record, item))


def test_a_rationale_that_skips_a_choice_is_found(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    item = mutate(items, "sat-1-m1-q16", lambda i: i["rationale"].pop())
    assert "item rationale" in rules(check(record, item))


def test_a_key_that_is_also_a_distractor_is_found(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    item = mutate(items, "sat-1-m1-q16", lambda i: i.update(key="B"))
    assert rules(check(record, item)) & {"item answer", "item rationale"}


def test_an_spr_key_that_is_not_exact_is_found(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    item = mutate(items, "sat-1-m1-q09", lambda i: i.update(key=["312.5x"]))
    assert "item key" in rules(check(record, item))
    item = mutate(items, "sat-1-m1-q09", lambda i: i.update(key=["1/0"]))
    assert "item key" in rules(check(record, item))
    item = mutate(items, "sat-1-m1-q09", lambda i: i.update(key=["100000"]))
    assert "item key" in rules(check(record, item))


def test_an_spr_wrong_value_that_is_a_key_is_found(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    item = mutate(items, "sat-1-m1-q09", lambda i: i["distractors"][0].update(value="312.5"))
    assert "item distractors" in rules(check(record, item))


def test_a_param_changed_in_one_place_is_found(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    item = mutate(items, "sat-1-m1-q16", lambda i: i["params"].update(f_slope=4))
    assert rules(check(record, item)) & {"item param", "item binding", "item math"}


def test_a_digit_in_the_skeleton_is_found(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    item = mutate(items, "sat-1-m1-q16", lambda i: i.update(skeleton="Find the 3 inputs."))
    assert "item math" in rules(check(record, item)) or "item skeleton" in rules(
        check(record, item)
    )


def test_options_that_derive_from_each_other_are_found(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    item = mutate(
        items,
        "sat-1-m1-q16",
        lambda i: i["options"].update(A="\\(6\\)", B="\\(7\\)", C="\\(13\\)", D="\\(25\\)"),
    )
    assert "option relation" in rules(check(record, item))


def test_a_figure_that_differs_from_its_spec_is_found(
    record: dict[str, Any], items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    shutil.copytree(BASE, tmp_path / "sat-1")
    svg = tmp_path / "sat-1" / "figures" / "sat-1-m1-q14.svg"
    svg.write_text(
        svg.read_text(encoding="utf-8")
        .replace("<rect", "<rect data-moved='1' ", 1)
        .replace('height="', 'height="1', 1),
        encoding="utf-8",
    )
    assert "item figure" in rules(check(record, items["sat-1-m1-q14"], tmp_path / "sat-1"))


def test_alt_text_that_is_not_the_generated_one_is_found(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    item = mutate(items, "sat-1-m1-q14", lambda i: i["figure"].update(alt="A bar graph."))
    assert "item figure" in rules(check(record, item))


def test_a_table_alt_that_is_not_the_generated_one_is_found(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    item = mutate(items, "sat-1-r1-q12", lambda i: i["passage"]["table"].update(alt="A table."))
    assert rules(check(record, item)) & {"item passage", "item figure"}


def test_an_unregistered_name_is_found(items: dict[str, dict[str, Any]], tmp_path: Path) -> None:
    registry = tmp_path / "scenarios.yaml"
    data = load_yaml(I.REGISTRY_PATH)
    data["namespaces"]["sat-1"]["settings"] = [
        s for s in data["namespaces"]["sat-1"]["settings"] if s != "camera shop"
    ]
    registry.write_text(yaml.safe_dump(data), encoding="utf-8")
    assert "item registry" in rules(I.registry_rules(list(items.values()), registry))


# -- the plan source and the compiler -----------------------------------------------------------


def test_the_partial_plan_names_only_drafted_modules_and_carries_the_figures(
    record: dict[str, Any], items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    out = I.plan_source(record, items, BASE, tmp_path, complete=False)
    plan = json.loads((out / "plan.json").read_text(encoding="utf-8"))
    assert [m["id"] for m in plan["modules"]] == ["r1", "m1"]
    assert [i["id"] for i in plan["modules"][0]["items"]] == PILOT[:4]
    assert (out / "figures" / "sat-1-m1-q14.svg").is_file()
    notes = next(i for i in plan["modules"][0]["items"] if i["id"] == "sat-1-r1-q25")
    assert notes["passage"][0]["type"] == "paragraph" and notes["passage"][1]["text"].startswith(
        "• "
    )
    spr = {i["id"]: i for i in plan["modules"][1]["items"]}["sat-1-m1-q09"]
    assert spr["kind"] == "numeric" and "options" not in spr
    assert (
        json.loads((out / "keys" / "m1.json").read_text(encoding="utf-8"))["sat-1-m1-q09"]["key"]
        == "312.5"
    )


def test_the_whole_form_compiles_with_placeholders_once_the_calculator_mode_is_mapped(
    record: dict[str, Any], items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    out = I.plan_source(
        record,
        items,
        BASE,
        tmp_path / "plan",
        complete=True,
        scaffold=True,
        calculator_mode="graphing",
    )
    plan = json.loads((out / "plan.json").read_text(encoding="utf-8"))
    assert [m["id"] for m in plan["modules"]] == [
        "r1",
        "r2-lower",
        "r2-upper",
        "m1",
        "m2-lower",
        "m2-upper",
    ]
    assert [s["type"] for s in plan["slots"]] == ["module", "route", "break", "module", "route"]
    assert {s["rule"]["threshold"] for s in plan["slots"] if s["type"] == "route"} == {15, 12}
    assert sum(len(m["items"]) for m in plan["modules"]) == 147
    digest = compile_plan(out, tmp_path / "compiled")
    assert len(digest) == 64
    assert (tmp_path / "compiled").is_dir()


def test_the_blueprint_calculator_mode_is_refused_by_the_profile_until_it_is_settled(
    record: dict[str, Any], items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    out = I.plan_source(record, items, BASE, tmp_path / "plan", complete=True, scaffold=True)
    with pytest.raises(ValueError) as refused:
        compile_plan(out, tmp_path / "compiled")
    lines = str(refused.value).splitlines()
    assert lines and all(
        line.startswith("profile.policy") and "calculator/mode" in line for line in lines
    ), (
        "the profile now permits `switchable` or another rule fails: drop `--calculator-mode` and "
        "this test"
    )
    assert len(lines) == 3


def test_a_complete_plan_without_every_item_is_refused(
    record: dict[str, Any], items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    with pytest.raises(ValueError, match="no item"):
        I.plan_source(record, items, BASE, tmp_path, complete=True)


# -- the CLI ------------------------------------------------------------------------------------


@pytest.mark.parametrize("command", ["check", "figures", "hashes", "authored", "ledger"])
def test_the_cli_commands_pass_on_the_pilot(
    command: str, capsys: pytest.CaptureFixture[str]
) -> None:
    assert sat_main(["items", command, "sat-1"]) == 0
    captured = capsys.readouterr()
    if command in ("hashes", "authored"):
        assert captured.out.strip()


def test_the_cli_reports_a_violation_and_a_missing_form(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    shutil.copytree(ROOT, tmp_path / "items")
    path = tmp_path / "items" / "sat-1" / "sat-1-m1-q16.yaml"
    path.write_text(path.read_text(encoding="utf-8").replace("key: C", "key: B"), encoding="utf-8")
    assert sat_main(["items", "check", "sat-1", "--items", str(tmp_path / "items")]) == 1
    assert "sat-1-m1-q16" in capsys.readouterr().err
    assert sat_main(["items", "check", "sat-9"]) == 2
    assert sat_main(["items", "nonsense"]) == 2
