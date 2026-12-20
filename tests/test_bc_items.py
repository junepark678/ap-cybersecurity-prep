"""The Calculus BC item source records: schema, slot echo, rules, hashes, the projection that
`bc conform` and `bc keys` read, the CLI, and the schema-v2 package source derived from them."""

from __future__ import annotations

import copy
import json
import shutil
from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy import bc_blueprint as bp
from apcy import bc_blueprint_constants as K
from apcy import bc_conform, bc_items
from apcy.blueprint import schema_violations
from apcy.blueprint_cli import blueprint_main
from apcy.versioned import compile_plan

BC = Path("blueprints/calculus-bc")
ITEMS = Path("items/calculus-bc")
BASE = ITEMS / "bc-1"
PILOT = [
    "bc-1-mcq-a-q05",
    "bc-1-mcq-a-q07",
    "bc-1-mcq-a-q10",
    "bc-1-mcq-a-q18",
    "bc-1-mcq-a-q23",
    "bc-1-mcq-b-q04",
    "bc-1-mcq-b-q09",
    "bc-1-mcq-b-q11",
]
FIGURED = {
    "bc-1-mcq-a-q05": "derivative-graph",
    "bc-1-mcq-a-q07": "slope-field",
    "bc-1-mcq-b-q09": "region",
    "bc-1-mcq-b-q11": "polar-curve",
}


@pytest.fixture(scope="module")
def form() -> bp.Form:
    data, errors = bp.load_form(BC / "bc-1.yaml")
    assert errors == [] and data is not None
    return data


@pytest.fixture(scope="module")
def items() -> dict[str, dict[str, Any]]:
    loaded, problems = bc_items.load_form_items(ITEMS, "bc-1")
    assert problems == []
    return loaded


def run(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str, str]:
    code = blueprint_main(["bc", *argv])
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def rules(found: list[Any]) -> set[str]:
    return {v.rule for v in found}


def check(form: bp.Form, item: dict[str, Any]) -> list[Any]:
    slot = next(s for s in form["slots"] if s["id"] == item["id"])
    return bc_items.check_item(item, slot, BASE)


# -- the committed pilot ----------------------------------------------------------------------


def test_the_pilot_is_exactly_the_eight_planned_slots(items: dict[str, dict[str, Any]]) -> None:
    assert sorted(items) == PILOT


def test_the_committed_pilot_passes_every_rule(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    assert bc_items.check_form(form, items, BASE) == []


@pytest.mark.parametrize("name", PILOT)
def test_every_record_matches_the_blueprint_slot(
    name: str, form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    slot = next(s for s in form["slots"] if s["id"] == name)
    echo = items[name]["slot"]
    for field in bc_items.SLOT_FIELDS:
        assert echo[field] == slot[field], field
    assert items[name]["key"] == slot["planned_key"]
    assert echo["calculator"] == slot["calculator"] and echo["fingerprint"] == slot["fingerprint"]


@pytest.mark.parametrize("name", PILOT)
def test_every_record_passes_its_schema(name: str, items: dict[str, dict[str, Any]]) -> None:
    assert schema_violations(BASE / f"{name}.yaml", "bc-item", items[name]) == []


@pytest.mark.parametrize("name", PILOT)
def test_each_wrong_option_names_one_distinct_error_and_every_method_is_listed(
    name: str, items: dict[str, dict[str, Any]]
) -> None:
    item = items[name]
    assert sorted(d["option"] for d in item["distractors"]) == sorted(set("ABCD") - {item["key"]})
    assert len({d["error"] for d in item["distractors"]}) == 3
    assert len(item["methods"]) >= 1 and all(m["summary"] for m in item["methods"])
    assert item["solution"]


@pytest.mark.parametrize("name", sorted(FIGURED))
def test_a_figure_has_its_spec_svg_alt_text_and_long_description(
    name: str, items: dict[str, dict[str, Any]]
) -> None:
    figure = items[name]["figure"]
    assert (BASE / figure["spec"]).is_file() and (BASE / figure["svg"]).is_file()
    assert len(figure["alt"]) > 20 and len(figure["long_description"]) > 60
    assert [b["type"] for b in items[name]["stem"]].count("figure") == 1
    unfigured = [n for n in PILOT if n not in FIGURED]
    assert all("figure" not in items[n] for n in unfigured)


def test_the_calculator_active_items_carry_their_exact_strings(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    for slot in form["slots"]:
        if slot["id"] in items and slot["calculator"]["class"] == "active":
            ops = [step["op"] for step in items[slot["id"]]["calculator_path"]]
            assert ops == slot["calculator"]["ops"]
    assert [
        items[n].get("calculator_path")
        for n in PILOT
        if n not in ("bc-1-mcq-b-q09", "bc-1-mcq-b-q11")
    ] == [None] * 6


def test_the_applied_item_has_a_scenario(items: dict[str, dict[str, Any]]) -> None:
    assert items["bc-1-mcq-a-q23"]["scenario"]["objects"]
    assert all("scenario" not in items[n] for n in PILOT if n != "bc-1-mcq-a-q23")


# -- the rules fail on what they name ----------------------------------------------------------


def mutated(items: dict[str, dict[str, Any]], name: str, **edit: Any) -> dict[str, Any]:
    item = copy.deepcopy(items[name])
    for dotted, value in edit.items():
        node = item
        *path, last = dotted.split("__")
        for part in path:
            node = node[int(part)] if isinstance(node, list) else node[part]
        node[int(last) if isinstance(node, list) else last] = value
    return item


def test_a_key_that_differs_from_the_slot_fails(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    assert "item key" in rules(check(form, mutated(items, "bc-1-mcq-a-q05", key="A")))


def test_a_slot_echo_that_drifted_from_the_blueprint_fails(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    found = check(form, mutated(items, "bc-1-mcq-a-q05", slot__difficulty="hard"))
    assert "item slot (difficulty)" in rules(found)


def test_a_repeated_option_fails(form: bp.Form, items: dict[str, dict[str, Any]]) -> None:
    found = check(form, mutated(items, "bc-1-mcq-b-q09", options__A="232.802"))
    assert "item options" in rules(found)


def test_decimal_options_need_three_places_and_separation(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    assert "decimal options" in rules(
        check(form, mutated(items, "bc-1-mcq-b-q09", options__A="75.72"))
    )
    close = mutated(items, "bc-1-mcq-b-q09", options__D="232.805")
    assert "decimal options" in rules(check(form, close))


def test_a_key_that_stands_out_by_length_fails(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    long_key = "At least 3 solutions lie in the open interval (0, 8), because " * 3
    found = check(form, mutated(items, "bc-1-mcq-b-q04", options__A=long_key))
    assert "option length" in rules(found)


def test_a_distractor_without_a_named_error_fails(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    repeated = mutated(
        items,
        "bc-1-mcq-a-q05",
        distractors__1__error=items["bc-1-mcq-a-q05"]["distractors"][0]["error"],
    )
    assert "item distractors" in rules(check(form, repeated))
    wrong_letter = mutated(items, "bc-1-mcq-a-q05", distractors__0__option="C")
    assert "item distractors" in rules(check(form, wrong_letter))


@pytest.mark.parametrize(
    "text",
    [r"Find $x^2$", r"Find \(x^2", r"Find \(\mathbb{R}\)", r"Use \alpha here", r"\(\frac{1}{2\)"],
)
def test_notation_outside_adr_0005_fails(
    text: str, form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    found = check(form, mutated(items, "bc-1-mcq-a-q18", options__A=text))
    assert "item math" in rules(found)


def test_a_calculator_expression_with_an_implicit_product_fails(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    item = mutated(items, "bc-1-mcq-b-q09", calculator_path__1__expr="pi((8-x)^2-(exp(x/2)+2)^2)")
    assert "item calculator" in rules(check(form, item))


def test_a_calculator_path_in_the_wrong_order_fails(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    item = copy.deepcopy(items["bc-1-mcq-b-q09"])
    item["calculator_path"].reverse()
    assert "item calculator" in rules(check(form, item))


def test_a_calculator_path_on_a_calculator_free_item_fails(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    item = copy.deepcopy(items["bc-1-mcq-a-q05"])
    item["calculator_path"] = copy.deepcopy(items["bc-1-mcq-b-q09"]["calculator_path"])
    assert "item calculator" in rules(check(form, item))


def test_a_missing_scenario_on_an_applied_slot_fails(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    item = copy.deepcopy(items["bc-1-mcq-a-q23"])
    del item["scenario"]
    assert "item scenario" in rules(check(form, item))


def test_two_items_sharing_a_setting_fail() -> None:
    shared = {"id": "x", "scenario": {"setting": "Theater", "objects": ["rod"]}}
    other = {"id": "y", "scenario": {"setting": "theater", "objects": ["track"]}}
    assert "scenario unique" in rules(bc_items.scenario_rules([shared, other]))


def test_a_figure_shared_between_items_or_missing_fails(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    item = mutated(items, "bc-1-mcq-a-q05", figure__svg="figures/bc-1-mcq-a-q07.svg")
    assert "item figure" in rules(check(form, item))
    no_figure = copy.deepcopy(items["bc-1-mcq-a-q05"])
    del no_figure["figure"]
    assert "item figure" in rules(check(form, no_figure))
    stray = copy.deepcopy(items["bc-1-mcq-a-q18"])
    stray["figure"] = copy.deepcopy(items["bc-1-mcq-a-q05"]["figure"])
    assert "item figure" in rules(check(form, stray))


def test_a_slope_field_description_must_match_the_drawing(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    long = items["bc-1-mcq-a-q07"]["figure"]["long_description"].replace("flat", "up", 1)
    found = check(form, mutated(items, "bc-1-mcq-a-q07", figure__long_description=long))
    assert "item figure" in rules(found)


def test_a_hand_edited_figure_fails_the_item(
    form: bp.Form, items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    shutil.copytree(BASE, tmp_path / "bc-1")
    svg = tmp_path / "bc-1/figures/bc-1-mcq-a-q05.svg"
    svg.write_text(
        svg.read_text(encoding="utf-8").replace("#111111", "#222222", 1), encoding="utf-8"
    )
    slot = next(s for s in form["slots"] if s["id"] == "bc-1-mcq-a-q05")
    found = bc_items.check_item(items["bc-1-mcq-a-q05"], slot, tmp_path / "bc-1")
    assert "item figure" in rules(found)


# -- hashes ------------------------------------------------------------------------------------


def test_the_hash_follows_what_the_student_sees_and_the_key_rests_on(
    items: dict[str, dict[str, Any]],
) -> None:
    name = "bc-1-mcq-a-q18"
    base = bc_items.item_hash(items[name], BASE)
    assert base == bc_items.item_hash(copy.deepcopy(items[name]), BASE)
    for field, value in (
        ("options", {**items[name]["options"], "A": r"\((-2, 1)\)"}),
        ("key", "A"),
        ("stem", [{"type": "paragraph", "text": "Different."}]),
    ):
        assert bc_items.item_hash({**items[name], field: value}, BASE) != base, field
    # the distractor notes and the slot echo are annotations: they do not move the hash
    annotated = {**items[name], "distractors": [], "slot": {}}
    assert bc_items.item_hash(annotated, BASE) == base


def test_the_figure_bytes_enter_the_hash(items: dict[str, dict[str, Any]], tmp_path: Path) -> None:
    name = "bc-1-mcq-a-q05"
    shutil.copytree(BASE, tmp_path / "bc-1")
    original = bc_items.item_hash(items[name], tmp_path / "bc-1")
    assert original == bc_items.item_hash(items[name], BASE)
    svg = tmp_path / "bc-1/figures" / f"{name}.svg"
    svg.write_text(svg.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    assert bc_items.item_hash(items[name], tmp_path / "bc-1") != original


def test_the_alt_text_enters_the_hash(items: dict[str, dict[str, Any]]) -> None:
    name = "bc-1-mcq-a-q05"
    changed = copy.deepcopy(items[name])
    changed["figure"]["alt"] += " Edited."
    assert bc_items.item_hash(changed, BASE) != bc_items.item_hash(items[name], BASE)


def test_the_committed_ledger_holds_the_current_hashes(
    items: dict[str, dict[str, Any]], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    current = bc_items.hashes(items, BASE)
    ledger = yaml.safe_load(
        Path("reviews/calculus-bc/bc-1/checks.yaml").read_text(encoding="utf-8")
    )
    assert {row["item"]: row["item_hash"] for row in ledger["rows"]} == current
    path = tmp_path / "hashes.yaml"
    path.write_text(yaml.safe_dump(current), encoding="utf-8")
    code, out, err = run(
        capsys, "ledger", "reviews/calculus-bc/bc-1/checks.yaml", "--hashes", str(path)
    )
    assert code == 0, err


# -- the projection, conform and keys ------------------------------------------------------------


def test_the_projection_conforms_with_only_the_missing_slot_warning(
    form: bp.Form,
    items: dict[str, dict[str, Any]],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    projected = bc_items.projection(form, items)
    assert schema_violations(Path("projection.yaml"), "bc-projection", projected) == []
    path = tmp_path / "projection.yaml"
    path.write_text(yaml.safe_dump(projected, sort_keys=False), encoding="utf-8")
    code, out, err = run(capsys, "conform", str(path))
    assert code == 0, err
    assert "40 of 48 slots have no item" in out + err
    code, out, err = run(capsys, "keys", str(path))
    assert code == 0, err
    assert "8 of 42 keys drafted" in out + err


def test_the_projection_keys_are_the_planned_keys(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    planned = {s["id"]: s["planned_key"] for s in form["slots"]}
    projected = bc_items.projection(form, items)
    assert {i["id"]: i["key"] for i in projected["items"]} == {n: planned[n] for n in PILOT}


def test_a_projection_with_a_wrong_option_order_is_caught_by_keys(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    broken = copy.deepcopy(items)
    broken["bc-1-mcq-a-q05"]["options"].update({"A": "3", "D": "-3"})
    projected = bc_items.projection(form, broken)
    violations, _ = bc_conform.keys_check(projected, form, False)
    assert violations


# -- the command and the package source ---------------------------------------------------------


def test_the_check_command_passes_on_the_pilot(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = run(capsys, "items", "check", "bc-1")
    assert code == 0, err
    assert "8 item(s)" in out


def test_the_check_command_reports_an_unknown_form(capsys: pytest.CaptureFixture[str]) -> None:
    code, _, err = run(capsys, "items", "check", "bc-9")
    assert code == 2 and "form" in err


def test_the_figures_command_checks_every_drawing(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = run(capsys, "items", "figures", "bc-1")
    assert code == 0, err


def test_the_plan_source_compiles_with_the_v2_tooling(
    form: bp.Form, items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    source = bc_items.plan_source(form, items, BASE, tmp_path / "plan")
    plan = json.loads((source / "plan.json").read_text(encoding="utf-8"))
    assert plan["profile"] == "calculus-bc/1" and [m["id"] for m in plan["modules"]] == [
        "mcq-a",
        "mcq-b",
    ]
    counts = {m["id"]: len(m["items"]) for m in plan["modules"]}
    assert counts == {"mcq-a": 5, "mcq-b": 3}
    keys = json.loads((source / "keys/mcq-b.json").read_text(encoding="utf-8"))
    assert keys["bc-1-mcq-b-q09"]["key"] == "C"
    assert (source / "figures/bc-1-mcq-b-q11.svg").is_file()
    digest = compile_plan(source, tmp_path / "package")
    assert len(digest) == 64 and (tmp_path / "package").is_dir()


def test_no_calculus_constant_is_edited_by_the_item_tooling() -> None:
    assert K.REVISION == "bc-2027-r1"
