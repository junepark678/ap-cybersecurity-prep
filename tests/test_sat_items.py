"""The SAT item source records: schema, slot echo, passage and answer rules, hashes, the
projection `sat conform` reads, the CLI and the schema-v2 plan source derived from them.

The nine pilot records of `sat-1` are checked as committed, then each rule is shown to fire on a
mutated copy, so a rule that stops working fails here and not silently."""

from __future__ import annotations

import copy
import hashlib
import json
import re
import shutil
from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy import sat_blueprint_constants as K
from apcy import sat_clues, sat_figures, svg_safe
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
DRAFTED = sorted(path.stem for path in BASE.glob("sat-1-*.yaml"))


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


def test_the_nine_pilot_slots_are_drafted(items: dict[str, dict[str, Any]]) -> None:
    assert set(PILOT) <= set(items)


def test_every_drafted_record_is_a_reserved_slot_of_the_form(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    """The nine pilot records remain; every other drafted record is a reserved slot of the form."""
    assert set(PILOT) <= set(items)
    assert set(items) <= set(I.reservations(record))


def test_the_committed_pilot_passes_every_rule(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    assert I.check_form(record, items, BASE) == []


def test_math_table_alt_names_each_row_and_column_value() -> None:
    table = {
        "columns": ["Commuter type", "Bus", "Bicycle", "Car"],
        "rows": [["Student", "18", "27", "13"], ["Employee", "22", "21", "37"]],
    }
    assert I.math_table_alt(table) == (
        "Commuter type Student, Bus 18, Bicycle 27, Car 13. "
        "Commuter type Employee, Bus 22, Bicycle 21, Car 37."
    )
    table["rows"][0][2] = "28"
    assert I.math_table_alt(table).startswith("Commuter type Student, Bus 18, Bicycle 28, Car 13.")


@pytest.mark.parametrize("name", DRAFTED)
def test_every_record_matches_its_blueprint_slot(
    name: str, record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    module, slot = I.reservations(record)[name]
    echo = items[name]["slot"]
    for field, value in slot.items():
        if field != "id":
            assert echo[field if field != "number" else "number"] == value, field
    assert echo["module"] == module["id"]


@pytest.mark.parametrize("name", DRAFTED)
def test_every_record_passes_its_schema(name: str, items: dict[str, dict[str, Any]]) -> None:
    assert schema_violations(BASE / f"{name}.yaml", "sat-item", items[name]) == []


def test_the_first_reading_and_writing_module_is_whole_and_its_keys_are_balanced(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    module = next(m for m in record["modules"] if m["id"] == "r1")
    assert [s["id"] for s in module["slots"] if s["id"] not in items] == []
    keys = [items[s["id"]]["key"] for s in module["slots"]]
    assert len(keys) == 27 and sat_clues.key_balance_problems("sat-1/r1", keys, "rw") == []
    assert {s["stimulus"]["graphic"] for s in module["slots"]} == {"none", "table", "bar-graph"}
    figured = items["sat-1-r1-q13"]
    assert figured["figure"]["spec"] == "figures/sat-1-r1-q13.fig.yaml"
    assert not any(block["type"] == "figure" for block in figured["stem"])
    blocks = I.passage_blocks(figured, BASE)
    assert [b["type"] for b in blocks] == ["paragraph", "figure"]
    assert_figure_block(blocks[-1], figured)


def assert_figure_block(block: dict[str, Any], item: dict[str, Any]) -> None:
    """The v2 figure block of a record's figure: its file, digest and both texts equal the record's
    and the bytes of the committed SVG."""
    svg = BASE / item["figure"]["svg"]
    assert block["type"] == "figure" and block["src"] == item["figure"]["svg"]
    assert block["sha256"] == hashlib.sha256(svg.read_bytes()).hexdigest()
    assert block["alt"] == item["figure"]["alt"]
    assert block["long_description"] == item["figure"]["long_description"]


def test_the_lower_second_reading_and_writing_module_is_whole_and_its_keys_are_balanced(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    module = next(m for m in record["modules"] if m["id"] == "r2-lower")
    assert [s["id"] for s in module["slots"] if s["id"] not in items] == []
    keys = [items[s["id"]]["key"] for s in module["slots"]]
    assert len(keys) == 27 and sat_clues.key_balance_problems("sat-1/r2-lower", keys, "rw") == []
    assert {s["stimulus"]["graphic"] for s in module["slots"]} == {"none", "table", "line-graph"}
    for slot in module["slots"]:
        item = items[slot["id"]]
        graphic = slot["stimulus"]["graphic"]
        assert ("figure" in item) == (graphic == "line-graph"), slot["id"]
        assert ("table" in item["passage"]) == (graphic == "table"), slot["id"]
        assert not any(block["type"] == "figure" for block in item["stem"]), slot["id"]
    assert items["sat-1-r2-lower-q11"]["figure"]["spec"] == "figures/sat-1-r2-lower-q11.fig.yaml"


def test_the_names_of_the_lower_second_module_are_its_own(items: dict[str, dict[str, Any]]) -> None:
    def registered(module_id: str) -> set[str]:
        return {
            name
            for item in items.values()
            if item["slot"]["module"] == module_id
            for group in item["provenance"].get("registered", {}).values()
            for name in group
        }

    assert registered("r2-lower") and not registered("r2-lower") & registered("r1")


def test_the_upper_second_reading_and_writing_module_is_whole_and_its_keys_are_balanced(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    module = next(m for m in record["modules"] if m["id"] == "r2-upper")
    drafted = [n for n in items if items[n]["slot"]["module"] == "r2-upper"]
    assert len(drafted) == 27 and sorted(drafted) == sorted(s["id"] for s in module["slots"])
    keys = [items[s["id"]]["key"] for s in module["slots"]]
    assert len(keys) == 27 and sat_clues.key_balance_problems("sat-1/r2-upper", keys, "rw") == []
    assert {s["stimulus"]["graphic"] for s in module["slots"]} == {"none", "table", "line-graph"}
    for slot in module["slots"]:
        item = items[slot["id"]]
        graphic = slot["stimulus"]["graphic"]
        assert ("figure" in item) == (graphic == "line-graph"), slot["id"]
        assert ("table" in item["passage"]) == (graphic == "table"), slot["id"]
        assert not any(block["type"] == "figure" for block in item["stem"]), slot["id"]
        assert item["slot"]["difficulty"] == slot["difficulty"], slot["id"]
    assert [items[s["id"]]["slot"]["difficulty"] for s in module["slots"]].count("hard") == 14
    figured = items["sat-1-r2-upper-q11"]
    assert figured["figure"]["spec"] == "figures/sat-1-r2-upper-q11.fig.yaml"
    blocks = I.passage_blocks(figured, BASE)
    assert [b["type"] for b in blocks] == ["paragraph", "figure"]
    assert_figure_block(blocks[-1], figured)
    table = items["sat-1-r2-upper-q12"]["passage"]["table"]
    assert table["alt"] == I.table_alt(table) and len(table["rows"]) == 5

    def stimulus_total(module_id: str) -> int:
        return sum(I.passage_length(i) for i in items.values() if i["slot"]["module"] == module_id)

    upper, lower = stimulus_total("r2-upper"), stimulus_total("r2-lower")
    assert 100 * abs(upper - lower) <= K.STIMULUS_PAIR_TOLERANCE_PERCENT * min(upper, lower)


def test_the_names_of_the_upper_second_module_are_its_own(items: dict[str, dict[str, Any]]) -> None:
    def registered(module_id: str) -> set[str]:
        return {
            name
            for item in items.values()
            if item["slot"]["module"] == module_id
            for group in item["provenance"].get("registered", {}).values()
            for name in group
        }

    upper = registered("r2-upper")
    assert upper and not upper & registered("r1") and not upper & registered("r2-lower")


def test_the_pilot_keys_and_formats(items: dict[str, dict[str, Any]]) -> None:
    keys = {name: items[name]["key"] for name in PILOT}
    assert keys == {
        "sat-1-r1-q08": "C",
        "sat-1-r1-q12": "A",
        "sat-1-r1-q16": "B",
        "sat-1-r1-q25": "B",
        "sat-1-m1-q02": "B",
        "sat-1-m1-q06": ["8"],
        "sat-1-m1-q09": ["312.5"],
        "sat-1-m1-q14": "A",
        "sat-1-m1-q16": "C",
    }
    assert {n for n in PILOT if "options" not in items[n]} == SPR


def test_every_rw_stimulus_is_in_the_length_band(items: dict[str, dict[str, Any]]) -> None:
    reading = [n for n in items if items[n]["slot"]["module"].startswith("r")]
    assert set(PILOT[:4]) <= set(reading)
    for name in reading:
        assert 150 <= I.passage_length(items[name]) <= 900, name


def test_the_hashes_are_stable_and_cover_the_figure_bytes(items: dict[str, dict[str, Any]]) -> None:
    first = I.hashes(items, BASE)
    assert first == I.hashes(items, BASE) and len(set(first.values())) == len(items)
    changed = copy.deepcopy(items)
    changed["sat-1-m1-q14"]["figure"]["alt"] += " "
    assert I.hashes(changed, BASE)["sat-1-m1-q14"] != first["sat-1-m1-q14"]


def test_the_authored_projection_conforms_to_the_blueprint(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    assert conform(record, I.authored(record, items), complete=True) == ([], [])
    partial = {name: item for name, item in items.items() if name != "sat-1-m2-upper-q22"}
    found, notices = conform(record, I.authored(record, partial), complete=False, label="sat-1")
    assert found == []
    assert any("146 of 147 items drafted" in n for n in notices)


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


def test_unresolved_parameters_in_student_and_answer_text_are_found(
    items: dict[str, dict[str, Any]],
) -> None:
    edits = [
        lambda item: item["stem"][0].update(text="Find the value of <<missing>>."),
        lambda item: item["rationale"][0].update(text="The answer is <<missing>>."),
        lambda item: item["options"].update(A=r"\(<<missing>>\)"),
        lambda item: item.update(
            calculator_path=[{"op": "evaluate", "expr": "x", "reads": "The result is <<missing>>."}]
        ),
    ]
    for edit in edits:
        item = mutate(items, "sat-1-m1-q16", edit)
        assert I._unresolved_parameter_rules(item)


def test_parameter_templates_and_literal_inequality_are_not_item_errors(
    items: dict[str, dict[str, Any]],
) -> None:
    item = mutate(
        items,
        "sat-1-m1-q16",
        lambda i: i["stem"][0].update(text="Use x << y as the literal comparison."),
    )
    item["bindings"] = [{"in": "stem", "text": "Use <<x>> and <<y>>."}]
    assert I._unresolved_parameter_rules(item) == []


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


def test_math_table_width_is_checked_before_generating_alt_text(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    item = mutate(items, "sat-1-m2-upper-q04", lambda i: i["stem"][1]["rows"][0].pop())
    assert any(v.where == "sat-1-m2-upper-q04 stem[1].rows[0]" for v in check(record, item))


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
    assert [m["id"] for m in plan["modules"]] == [
        "r1", "r2-lower", "r2-upper", "m1", "m2-lower", "m2-upper"
    ]
    for module in plan["modules"]:
        assert [i["id"] for i in module["items"]] == sorted(
            n for n in items if items[n]["slot"]["module"] == module["id"]
        )
    assert (out / "figures" / "sat-1-m1-q14.svg").is_file()
    reading = {i["id"]: i for i in plan["modules"][0]["items"]}["sat-1-r1-q13"]
    assert [b["type"] for b in reading["passage"]] == ["paragraph", "figure"]
    assert not any(b["type"] == "figure" for b in reading["stem"])
    assert_figure_block(reading["passage"][-1], items["sat-1-r1-q13"])
    assert (out / "figures" / "sat-1-r1-q13.svg").is_file()
    notes = next(i for i in plan["modules"][0]["items"] if i["id"] == "sat-1-r1-q25")
    assert notes["passage"][0]["type"] == "paragraph" and notes["passage"][1]["text"].startswith(
        "• "
    )
    spr = {i["id"]: i for i in plan["modules"][3]["items"]}["sat-1-m1-q09"]
    assert spr["kind"] == "numeric" and "options" not in spr
    assert (
        json.loads((out / "keys" / "m1.json").read_text(encoding="utf-8"))["sat-1-m1-q09"]["key"]
        == "312.5"
    )


@pytest.mark.parametrize("scaffold", [False, True], ids=["complete", "one-placeholder"])
def test_the_whole_form_compiles_without_a_profile_override(
    record: dict[str, Any], items: dict[str, dict[str, Any]], tmp_path: Path, scaffold: bool
) -> None:
    if scaffold:
        items = {name: item for name, item in items.items() if name != "sat-1-m2-upper-q22"}
    out = I.plan_source(
        record,
        items,
        BASE,
        tmp_path / "plan",
        complete=True,
        scaffold=scaffold,
    )
    plan = json.loads((out / "plan.json").read_text(encoding="utf-8"))
    assert ("Placeholder for " in json.dumps(plan)) == scaffold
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
    planned = {i["id"]: i for m in plan["modules"] for i in m["items"]}["sat-1-r1-q13"]
    assert [b["type"] for b in planned["passage"]] == ["paragraph", "figure"]
    assert_figure_block(planned["passage"][-1], items["sat-1-r1-q13"])
    assert list((tmp_path / "compiled").rglob("sat-1-r1-q13.svg"))


def test_directions_and_all_four_path_projections_are_paper_neutral(
    record: dict[str, Any], items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    rw = " ".join(I.DIRECTIONS["rw"])
    math = " ".join(I.DIRECTIONS["math"])
    assert "Read the passage and the question" in rw
    assert "left" not in rw and "right" not in rw
    assert "reference sheet" in math and "scientific or graphing calculator" in math
    for phrase in (
        "five characters",
        "six if it begins with a minus sign",
        "fraction slash",
        "truncated or rounded",
        "mixed number",
        "percent sign",
    ):
        assert phrase in math
    assert "toolbar" not in math and "type your answer" not in math

    out = I.plan_source(record, items, BASE, tmp_path / "full", complete=True)
    plan = json.loads((out / "plan.json").read_text(encoding="utf-8"))
    modules = {module["id"]: module for module in plan["modules"]}
    for r2 in ("r2-lower", "r2-upper"):
        for m2 in ("m2-lower", "m2-upper"):
            visited = {"r1", "m1", r2, m2}
            ids = [item["id"] for module_id in visited for item in modules[module_id]["items"]]
            assert len(ids) == len(set(ids)) == 98
            assert visited.intersection({"r2-lower", "r2-upper"}) == {r2}
            assert visited.intersection({"m2-lower", "m2-upper"}) == {m2}
            pretests = [
                item
                for module_id in visited
                for item in modules[module_id]["items"]
                if item.get("pretest")
            ]
            assert len(pretests) == 8
            assert len(ids) - len(pretests) == 90
            assert {
                slot["rule"]["threshold"] for slot in plan["slots"] if slot["type"] == "route"
            } == {15, 12}


def test_a_complete_plan_without_every_item_is_refused(
    record: dict[str, Any], items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    partial = {name: item for name, item in items.items() if name != "sat-1-m2-upper-q22"}
    with pytest.raises(ValueError, match="no item"):
        I.plan_source(record, partial, BASE, tmp_path, complete=True)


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


# -- the whole form: pretest keys, figure text, titles -------------------------------------------


def pretest_item(record: dict[str, Any], items: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """A drafted record for the pretest slot r1-q04: a pilot record under that slot echo."""
    module, slot = I.reservations(record)["sat-1-r1-q04"]
    item = copy.deepcopy(items["sat-1-r1-q08"])
    item["id"] = slot["id"]
    item["slot"] = {key: value for key, value in slot.items() if key != "id"} | {
        "module": module["id"]
    }
    return item


def js_json(path: Path) -> Any:
    """The JSON of a compiled `*.js` file (`r["..."]=JSON.parse("...")`)."""
    match = re.search(r'JSON\.parse\((".*")\)', path.read_text(encoding="utf-8"), re.DOTALL)
    assert match is not None, path
    return json.loads(json.loads(match.group(1)))


def compiled(out: Path, tmp_path: Path) -> Path:
    compile_plan(out, tmp_path / "compiled")
    return tmp_path / "compiled"


def test_a_pretest_question_has_no_key_in_the_package_and_every_route_compiles(
    record: dict[str, Any], items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    drafted = {**items, "sat-1-r1-q04": pretest_item(record, items)}
    assert drafted["sat-1-r1-q04"]["slot"]["pretest"] is True
    out = I.plan_source(record, drafted, BASE, tmp_path / "plan", complete=True, scaffold=True)
    keys = json.loads((out / "keys" / "r1.json").read_text(encoding="utf-8"))
    assert "sat-1-r1-q04" not in keys and "sat-1-r1-q08" in keys
    plan = json.loads((out / "plan.json").read_text(encoding="utf-8"))
    entry = next(i for i in plan["modules"][0]["items"] if i["id"] == "sat-1-r1-q04")
    assert entry["pretest"] is True
    result = compiled(out, tmp_path)
    # Every route combination: the scored keys of a module are its non-pretest questions, so
    # whichever second module a student reaches, the presented and the scored counts are the plan's.
    scored = {
        module["id"]: sum(1 for item in module["items"] if not item.get("pretest"))
        for module in plan["modules"]
    }
    profile = json.loads(Path("profiles/sat/1.json").read_text(encoding="utf-8"))
    assert scored["r1"] == profile["route_scorable"]["r1"]
    assert scored["m1"] == profile["route_scorable"]["m1"]
    for module in scored:
        answers = js_json(result / "answers" / f"{module}.js")["payload"]["items"]
        assert len(answers) == scored[module], module
        assert "sat-1-r1-q04" not in answers
    assert {"r1", "r2-lower", "r2-upper", "m1", "m2-lower", "m2-upper"} == set(scored)


def test_the_package_carries_a_figure_as_a_v2_figure_block(
    record: dict[str, Any], items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    for name in ("sat-1-m1-q02", "sat-1-m1-q14"):
        item = items[name]
        blocks = I.stem_blocks(item, BASE)
        assert not any(
            b["type"] == "paragraph" and b["text"].startswith("Figure") for b in blocks
        ), name
        figures = [b for b in blocks if b["type"] == "figure"]
        assert len(figures) == 1, name
        digest = hashlib.sha256((BASE / item["figure"]["svg"]).read_bytes()).hexdigest()
        assert figures[0] == {
            "type": "figure",
            "src": item["figure"]["svg"],
            "sha256": digest,
            "alt": item["figure"]["alt"],
            "long_description": item["figure"]["long_description"],
        }, name
        # in place: the block sits where the record's marker sits
        assert [b["type"] for b in item["stem"]] == [b["type"] for b in blocks], name


def test_the_figure_text_does_not_state_the_key(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    q02 = items["sat-1-m1-q02"]
    block = next(b for b in I.stem_blocks(q02, BASE) if b["type"] == "figure")
    text = block["alt"] + " " + block["long_description"]
    squashed = text.replace(" ", "").replace("\u2212", "-")
    assert "(x-1)^2-4" not in squashed and "f(x)=" not in squashed.replace("y=f(x)", "")
    assert "f(3)" not in squashed
    assert check(record, q02) == []
    # a description that works the answer out is refused
    leaky = copy.deepcopy(q02)
    leaky["figure"]["long_description"] += " So f(x) = (x - 1)^2 - 4."
    assert "item figure" in rules(check(record, leaky))
    q14 = copy.deepcopy(items["sat-1-m1-q14"])
    q14["figure"]["alt"] += " The mean is 2.65 books."
    assert "item figure" in rules(check(record, q14))


def test_an_option_that_repeats_the_word_before_the_blank_is_refused(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    q16 = copy.deepcopy(items["sat-1-r1-q16"])
    assert "item blank" not in rules(check(record, q16))
    q16["passage"]["paragraphs"][0] = q16["passage"]["paragraphs"][0].replace(
        "period's ______", "period's cloth ______"
    )
    found = [v for v in check(record, q16) if v.rule == "item blank"]
    assert len(found) == 4 and "cloth" in found[0].measured
    # an option that does not start with that word is fine, whatever its other words
    q16["options"]["A"] = "weave, however,"
    assert len([v for v in check(record, q16) if v.rule == "item blank"]) == 3
    # every committed record passes the rule
    assert all("item blank" not in rules(check(record, item)) for item in items.values())


def test_the_disclosure_rule_refuses_a_keyed_value_and_expression_directly(
    items: dict[str, dict[str, Any]],
) -> None:
    """`_disclosure_rules` itself, not the older text-equals-generated rule, with a keyed value."""
    for name, leak in (
        ("sat-1-m1-q14", " The mean is 0.15 books."),
        ("sat-1-m1-q02", " So f(x) = (x - 1)^2 - 4."),
    ):
        item = copy.deepcopy(items[name])
        spec = sat_figures.load_spec(BASE / item["figure"]["spec"])
        assert I._disclosure_rules(item, spec) == [], name
        item["figure"]["long_description"] += leak
        assert [v.rule for v in I._disclosure_rules(item, spec)] == ["item figure"], name


def scatter_item(slope: int, intercept: int) -> tuple[dict[str, Any], dict[str, Any]]:
    spec = {
        "schema_version": 1,
        "id": "s",
        "kind": "scatterplot",
        "title": "Height against age",
        "x_label": "Age (years)",
        "y_label": "Height (cm)",
        "x": {"min": 0, "max": 10, "step": 2},
        "y": {"min": 0, "max": 100, "step": 10},
        "scale": 24,
        "points": [{"x": 2, "y": 40}, {"x": 4, "y": 60}, {"x": 6, "y": 80}],
        "line": {"slope": slope, "intercept": intercept},
    }
    assert sat_figures.spec_problems(spec) == []
    item = {
        "id": "s",
        "key": [str(slope)],
        "figure": {
            "alt": sat_figures.describe_alt(spec),
            "long_description": sat_figures.describe_long(spec),
        },
    }
    return item, spec


def test_a_fitted_slope_is_never_described_and_never_exempt() -> None:
    item, spec = scatter_item(7, 20)
    text = item["figure"]["long_description"]
    assert "slope" not in text and "passes through (2, 34) and (10, 90)" in text
    assert I._disclosure_rules(item, spec) == []
    # the generated text names two points; a text that states the slope is a leak, although the
    # spec holds the slope (it is worked out from the figure, not drawn on it)
    item["figure"]["long_description"] += " The dashed line has slope 7."
    assert [v.rule for v in I._disclosure_rules(item, spec)] == ["item figure"]
    # a keyed intercept is not stated either
    item, spec = scatter_item(7, 20)
    item["key"] = ["24"]
    item["figure"]["long_description"] += " It starts near 24."
    assert [v.rule for v in I._disclosure_rules(item, spec)] == ["item figure"]


def test_metadata_of_a_spec_is_not_displayed_and_never_exempt() -> None:
    """`schema_version: 1` and `scale: 24` are in the spec and nowhere on the figure."""
    item, spec = scatter_item(1, 24)
    assert spec["schema_version"] == 1 and spec["scale"] == 24
    for key, leak in (("1", "The slope is 1."), ("24", "The intercept is 24.")):
        probe = copy.deepcopy(item)
        probe["key"] = [key]
        assert I._disclosure_rules(probe, spec) == [], "the generated text states neither"
        probe["figure"]["long_description"] += " " + leak
        assert [v.rule for v in I._disclosure_rules(probe, spec)] == ["item figure"], key
    # what is displayed is exempt: a tick label, a labelled point, a point of the fitted line
    shown = sat_figures.visible_numbers(spec)
    assert {"0", "10", "100", "2", "40"} <= shown
    assert "1" not in shown and "24" not in shown
    labelled = {**spec, "point_labels": True}
    assert {"2", "40"} <= sat_figures.visible_numbers(labelled)
    unlabelled = {**spec, "points": [{"x": 2, "y": 45}]}
    assert "45" not in sat_figures.visible_numbers(unlabelled)
    assert "45" in sat_figures.visible_numbers({**unlabelled, "point_labels": True})


def test_the_complete_form_compiles_with_its_figures_listed(
    record: dict[str, Any], items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    """Every SVG the SAT generators drew passes ADR 0008's compile-time checks, and the compiled
    package lists the figures and carries them byte for byte."""
    source = I.plan_source(record, items, BASE, tmp_path / "src", complete=True, scaffold=True)
    out = tmp_path / "out"
    compile_plan(source, out)
    names = {"sat-1-m1-q02", "sat-1-m1-q14"}
    for name in names:
        svg = items[name]["figure"]["svg"]
        data = (BASE / svg).read_bytes()
        svg_safe.check_svg(data, svg)
        assert (out / "figures" / Path(svg).name).read_bytes() == data
    package = (out / "plan.js").read_text(encoding="utf-8")
    shipped = {q["id"]: q for q in js_json(out / "questions" / "m1.js")["payload"]["items"]}
    for name in names:
        assert Path(items[name]["figure"]["svg"]).name in package
        figures = [b for b in shipped[name]["stem"] if b["type"] == "figure"]
        assert figures == [b for b in I.stem_blocks(items[name], BASE) if b["type"] == "figure"]


def test_no_trademark_reaches_a_title(
    record: dict[str, Any], items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    banned = re.compile(r"\bSAT\b|college\s*board|bluebook", re.IGNORECASE)
    for complete in (False, True):
        out = I.plan_source(
            record, items, BASE, tmp_path / str(complete), complete=complete, scaffold=complete
        )
        plan = json.loads((out / "plan.json").read_text(encoding="utf-8"))
        assert not banned.search(plan["title"]), plan["title"]
    result = compiled(out, tmp_path)
    titles: list[str] = []

    def collect(node: Any) -> None:
        if isinstance(node, dict):
            titles.extend(v for k, v in node.items() if k == "title" and isinstance(v, str))
            for child in node.values():
                collect(child)
        elif isinstance(node, list):
            for child in node:
                collect(child)

    collect(js_json(result / "plan.js"))
    assert titles and not any(banned.search(t) for t in titles), titles
    assert "Reading, Writing and Math Practice, form 1" in titles
