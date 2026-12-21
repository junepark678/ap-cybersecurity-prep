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
from apcy import bc_conform, bc_figures, bc_items
from apcy.blueprint import schema_violations
from apcy.blueprint_cli import blueprint_main
from apcy.versioned import compile_plan
from apcy.yamlio import load_yaml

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
FRQ_PILOT = ["bc-1-frq-a-q02", "bc-1-frq-b-q01"]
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


def test_item_sources_match_drafted_and_reviewed_inventory(
    items: dict[str, dict[str, Any]],
) -> None:
    ledger = load_yaml(Path("reviews/calculus-bc/bc-1/checks.yaml"))
    assert sorted(items) == sorted(
        entry["id"] for entry in ledger["inventory"] if entry["state"] != "planned"
    )


def test_the_committed_pilot_passes_every_rule(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    assert bc_items.check_form(form, items, BASE) == []


def test_default_q05_figure_description_discloses_the_key(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    item = copy.deepcopy(items["bc-1-mcq-a-q05"])
    spec = bc_figures.load_spec(BASE / item["figure"]["spec"])
    assert spec.pop("describe") == "shape"
    item["figure"]["long_description"] = bc_figures.describe_long(spec)
    assert "item figure disclosure" in rules(check(form, item))


@pytest.mark.parametrize(
    ("alt", "discloses"), [("x = 3", True), ("x = 13", False), ("x = 3.75", False)]
)
def test_figure_disclosure_matches_the_whole_numeric_key(
    form: bp.Form, items: dict[str, dict[str, Any]], alt: str, discloses: bool
) -> None:
    item = copy.deepcopy(items["bc-1-mcq-a-q05"])
    item["figure"]["alt"] = alt
    assert ("item figure disclosure" in rules(check(form, item))) == discloses


@pytest.mark.parametrize(
    ("answer", "text", "discloses"),
    [
        ("3", "crosses the x-axis from above to below at 3", True),
        ("3", "crosses the x-axis from above to below at 13", False),
        ("-26", "The integral is −26", True),
        ("-26", "The integral is −26.5", False),
        ("232.802", "The volume is 232.802", True),
        ("232.802", "The volume is 232.8021", False),
        ("3", "the point is (3, 0)", False),
        ("3", "x ≈ 0.3", False),
        ("3", "x equals 3", True),
        ("3", "the value is approximately 3", False),
        ("3", "an area of 3", True),
        ("3", "the areas are 3", True),
        ("3", "x ≈ 3", True),
        ("6", "y = 6 − x", False),
        ("6", "y = 6", True),
        ("6", "y = 6 x", False),
        ("6", "y = 6x", False),
        (r"\(\frac{dy}{dx} = x(y - 1)\)", "dy/dx = x(y − 1)", True),
        (r"\(\frac{dy}{dx} = x(y - 1)\)", "dy/dx = x(y − 2)", False),
        (r"\(\int_0^3 (3y - y^2)\,dy\)", r"\int_0^3 (3y − y^2)\,dy", True),
        (r"\(\int_0^3 (3y - y^2)\,dy\)", r"\int_0^3 (3y − y^3)\,dy", False),
        (r"\(x \cdot \left(y - 1\right)\)", "x(y − 1)", True),
        (r"\(\pi\)", r"the radius is \pi", False),
        ("x", "x", False),
    ],
)
def test_figure_disclosure_stated_answers(
    form: bp.Form, items: dict[str, dict[str, Any]], answer: str, text: str, discloses: bool
) -> None:
    item = copy.deepcopy(items["bc-1-mcq-a-q05"])
    item["options"][item["key"]] = answer
    item["figure"]["long_description"] = text
    assert ("item figure disclosure" in rules(check(form, item))) == discloses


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


@pytest.mark.parametrize(
    ("name", "path", "value", "expected_path"),
    [
        ("bc-1-mcq-a-q18", "stem__0__text", "Prompt <<missing>>", "stem[0].text"),
        ("bc-1-mcq-a-q18", "options__A", "Answer <<missing>>", "options.A"),
        ("bc-1-mcq-a-q18", "solution__0__text", "Why <<missing>>", "solution[0].text"),
        (
            "bc-1-mcq-a-q05",
            "figure__long_description",
            "Graph <<missing>>",
            "figure.long_description",
        ),
        (
            "bc-1-frq-a-q02",
            "parts__0__answer__text",
            "Result <<missing>>",
            "parts[0].answer.text",
        ),
        (
            "bc-1-frq-a-q02",
            "parts__0__rubric__0__earns",
            "Credit <<missing>>",
            "parts[0].rubric[0].earns",
        ),
    ],
)
def test_unresolved_placeholders_in_content_fail_with_field_path(
    name: str,
    path: str,
    value: str,
    expected_path: str,
    form: bp.Form,
    items: dict[str, dict[str, Any]],
) -> None:
    item = mutated(items, name, **{path: value})
    if "parts" in item:
        found = bc_items._unresolved_placeholder_rules(item)
    else:
        found = [v for v in check(form, item) if v.rule == "item placeholder"]
    assert len(found) == 1
    assert found[0].where == f"{name} {expected_path}"


def test_authoring_binding_templates_remain_allowed(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    item = copy.deepcopy(items["bc-1-mcq-a-q18"])
    item["bindings"] = [{"in": "stem", "text": "<<allowed_name>>"}]
    assert "item placeholder" not in rules(check(form, item))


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


# -- decision D3: the numbers of the stem and the figure are the item's params ---------------------


@pytest.mark.parametrize("name", PILOT)
def test_every_pilot_item_binds_its_numbers_to_params(
    name: str, items: dict[str, dict[str, Any]]
) -> None:
    assert items[name]["params"]
    assert bc_items.param_problems(items[name], BASE) == []


def test_a_stem_number_that_is_no_param_fails(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    text = items["bc-1-mcq-a-q18"]["stem"][0]["text"].replace("(2x + 1)^n", "(8x + 1)^n")
    found = check(form, mutated(items, "bc-1-mcq-a-q18", stem__0__text=text))
    assert "item params" in rules(found)
    assert any("8 is written in the stem" in v.measured for v in found)


def test_a_param_that_neither_the_stem_nor_the_figure_writes_fails(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    changed = mutated(items, "bc-1-mcq-a-q18", params__coefficient=8)
    found = [v for v in check(form, changed) if v.rule == "item params"]
    assert len(found) == 2  # the stem's 2 is now no param, and 8 is written nowhere
    assert any("written in neither" in v.measured for v in found)


def test_a_negative_param_is_matched_by_its_absolute_value(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    """The stem of b-q04 writes the table in math with a minus; the params hold the signed value."""
    assert items["bc-1-mcq-b-q04"]["params"]["f_0"] == -3
    assert "item params" not in rules(check(form, items["bc-1-mcq-b-q04"]))


def test_a_number_in_the_figure_expression_is_a_param(
    items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    name = "bc-1-mcq-a-q05"
    shutil.copytree(BASE, tmp_path / "bc-1")
    spec = tmp_path / "bc-1/figures" / f"{name}.fig.yaml"
    spec.write_text(spec.read_text(encoding="utf-8").replace("/24", "/36"), encoding="utf-8")
    found = bc_items.param_problems(items[name], tmp_path / "bc-1")
    assert any("36 is written in the figure" in v.measured for v in found)
    assert any("24" in v.where or "scale" in v.where for v in found)


def test_a_decimal_param_is_matched_in_its_written_form(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    assert items["bc-1-mcq-a-q23"]["params"]["cable_rate"] == "1.5"
    changed = mutated(items, "bc-1-mcq-a-q23", params__cable_rate="1.50")
    assert "item params" not in rules(check(form, changed))  # the same number
    other = mutated(items, "bc-1-mcq-a-q23", params__cable_rate="1.4")
    assert "item params" in rules(check(form, other))


@pytest.mark.parametrize("bad", ["x", 1.5, [1], True, "1/2", ""])
def test_a_param_that_is_not_an_integer_or_decimal_string_fails_the_schema(
    bad: Any, items: dict[str, dict[str, Any]]
) -> None:
    item = mutated(items, "bc-1-mcq-a-q18", params__start=bad)
    assert schema_violations(BASE / "x.yaml", "bc-item", item)


def test_an_item_without_params_or_skeleton_fails_the_schema(
    items: dict[str, dict[str, Any]],
) -> None:
    for field in ("params", "skeleton"):
        item = copy.deepcopy(items["bc-1-mcq-a-q18"])
        del item[field]
        assert schema_violations(BASE / "x.yaml", "bc-item", item), field


@pytest.mark.parametrize("name", PILOT)
def test_the_gate_itself_refuses_every_changed_number_and_role_swap(
    name: str, items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    """The generic D3 guard, in `bc items check` and not only in pytest's machine checks: every
    number of the stem and of the figure's mathematics is replaced by a number that is no param
    and by every other param's value, and every pair of params with other values is swapped; the
    validator refuses each mutant. (Options are held by the machine check, see
    `test_bc_machine_bc1.py`.)"""
    import bc_mutations

    item = items[name]
    base = tmp_path / "bc-1"
    shutil.copytree(BASE, base)
    spec_path = base / item["figure"]["spec"] if "figure" in item else None
    spec = yaml.safe_load(spec_path.read_text(encoding="utf-8")) if spec_path else None
    assert bc_items.param_problems(item, base) == []
    escaped, count = [], 0
    for label, changed, changed_spec in bc_mutations.mutants(item, spec, options=False):
        count += 1
        if spec_path is not None:
            spec_path.write_text(yaml.safe_dump(changed_spec, sort_keys=False), encoding="utf-8")
        if not bc_items.param_problems(changed, base):
            escaped.append(label)
    assert count >= 1 and escaped == [], escaped[:10]


def test_a_role_swap_is_a_binding_violation(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    """q18 with the coefficient 2 and the base 3 exchanged: every number is still a param."""
    item = mutated(items, "bc-1-mcq-a-q18", params__coefficient=3, params__base=2)
    found = check(form, item)
    assert "item binding" in rules(found) and "item params" not in rules(found)


def test_a_param_that_no_binding_uses_fails(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    item = copy.deepcopy(items["bc-1-mcq-b-q09"])
    item["bindings"] = [b for b in item["bindings"] if "<<region_from>>" not in b["text"]]
    found = [v for v in check(form, item) if v.rule == "item binding"]
    assert any("region_from" in v.where and "no binding uses" in v.measured for v in found)
    assert any("figure input region.from" in v.measured for v in found)


def test_a_stem_number_outside_every_binding_fails(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    """A number that is a param's value, written where no binding says what it is."""
    text = items["bc-1-mcq-a-q23"]["stem"][0]["text"].replace("is 9 feet from", "is 12 feet from")
    found = check(form, mutated(items, "bc-1-mcq-a-q23", stem__0__text=text))
    assert any(v.rule == "item binding" for v in found)


@pytest.mark.parametrize(
    ("name", "old", "new"),
    [
        ("bc-1-mcq-b-q04", "f(x) = 0", "f(x) = 5"),  # J1
        ("bc-1-mcq-b-q09", "y = -2", "y = -2 - 2"),  # J2, mutation 2
    ],
)
def test_the_second_round_stem_mutations_fail_the_gate(
    name: str, old: str, new: str, form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    text = items[name]["stem"][0]["text"]
    assert old in text
    found = check(form, mutated(items, name, stem__0__text=text.replace(old, new)))
    assert "item binding" in rules(found)


def test_a_region_bound_changed_in_the_figure_fails_the_gate(
    items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    """J2, mutation 1: `region.from` 0 -> 1 (the SVG re-rendered, the volume becomes 90.095)."""
    base = tmp_path / "bc-1"
    shutil.copytree(BASE, base)
    spec = base / "figures/bc-1-mcq-b-q09.fig.yaml"
    spec.write_text(
        spec.read_text(encoding="utf-8").replace("from: 0", "from: 1"), encoding="utf-8"
    )
    found = bc_items.param_problems(items["bc-1-mcq-b-q09"], base)
    assert any("region.from" in v.measured for v in found)


# -- solution skeletons (candidate A's convention) ----------------------------------------------


def test_the_item_skeletons_are_all_different() -> None:
    loaded, _ = bc_items.load_form_items(ITEMS, "bc-1")
    assert bc_items.skeleton_rules(list(loaded.values())) == []
    mcq = [i for i in loaded.values() if "-frq-" not in i["id"]]
    assert len({" ".join(i["skeleton"].split()) for i in mcq}) == len(mcq)
    parts = [p for i in loaded.values() if "-frq-" in i["id"] for p in i["parts"]]
    every = [" ".join(i["skeleton"].split()) for i in mcq] + [
        " ".join(p["skeleton"].split()) for p in parts
    ]
    assert len(set(every)) == len(mcq) + len(parts)


def test_two_items_with_one_skeleton_fail(items: dict[str, dict[str, Any]]) -> None:
    same = mutated(items, "bc-1-mcq-a-q10", skeleton=items["bc-1-mcq-a-q18"]["skeleton"])
    found = bc_items.skeleton_rules([items["bc-1-mcq-a-q18"], same])
    assert rules(found) == {"item skeleton"}
    assert same["id"] in {v.where for v in found}


def test_a_skeleton_with_a_constant_fails(items: dict[str, dict[str, Any]]) -> None:
    item = mutated(items, "bc-1-mcq-a-q18", skeleton="Apply the Ratio Test to a series in 3x.")
    assert "item skeleton" in rules(bc_items.skeleton_rules([item]))


def test_a_skeleton_shared_with_another_form_fails(
    capsys: pytest.CaptureFixture[str], items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    other = copy.deepcopy(items["bc-1-mcq-a-q18"])
    other["id"], other["form"] = "bc-2-mcq-a-q18", "bc-2"
    found = bc_items.check_form(
        next(iter([bp.load_form(BC / "bc-1.yaml")[0]])),
        items,
        BASE,
        other_items=[other],
    )
    assert "item skeleton" in rules(found)


# -- no option can be derived from the others (Opus J3, Astra N5) --------------------------------


@pytest.mark.parametrize(
    ("name", "edit", "relation"),
    [
        ("bc-1-mcq-b-q09", {"options__B": r"\(151.446\)"}, "double of A"),
        ("bc-1-mcq-b-q09", {"options__B": r"\(37.862\)"}, "half of A"),
        ("bc-1-mcq-b-q09", {"options__B": r"\(308.525\)"}, "the sum of A and C"),
        ("bc-1-mcq-b-q09", {"options__B": r"\(125.487\)"}, "the difference of C and D"),
        ("bc-1-mcq-a-q05", {"options__D": r"\(4\)"}, "the sum of B and C"),
        ("bc-1-mcq-a-q05", {"options__D": r"\(6\)"}, "double of C"),
    ],
)
def test_an_option_that_is_a_sum_difference_half_or_double_fails(
    name: str,
    edit: dict[str, str],
    relation: str,
    form: bp.Form,
    items: dict[str, dict[str, Any]],
) -> None:
    found = [v for v in check(form, mutated(items, name, **edit)) if v.rule == "option relation"]
    letter = next(iter(edit))[-1]
    assert any(v.where.endswith(f" {letter}") and relation in v.measured for v in found), found


def test_the_old_b_q11_options_would_fail_the_relation_rule(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    """The defect of the first draft: D - A = C and B = C / 2."""
    options = {"A": r"\(6.837\)", "B": r"\(13.131\)", "C": r"\(26.263\)", "D": r"\(33.100\)"}
    item = mutated(items, "bc-1-mcq-b-q11", **{f"options__{k}": v for k, v in options.items()})
    found = [v.measured for v in check(form, item) if v.rule == "option relation"]
    assert any("half of C" in m or "double of B" in m for m in found)
    assert any("difference" in m for m in found)


def test_the_committed_pilot_has_no_dependent_option() -> None:
    loaded, _ = bc_items.load_form_items(ITEMS, "bc-1")
    for item in loaded.values():
        if "-frq-" not in item["id"]:
            assert bc_items._dependent_option_rules(item) == [], item["id"]


# -- numeric options are written in math, and a minus is never a hyphen ---------------------------


def test_a_numeric_option_outside_math_delimiters_fails(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    found = check(form, mutated(items, "bc-1-mcq-b-q09", options__A="75.723"))
    assert "item options" in rules(found)


def test_a_table_cell_with_an_ascii_hyphen_minus_fails(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    found = check(form, mutated(items, "bc-1-mcq-b-q04", stem__1__rows__0__1="-3"))
    assert "item minus" in rules(found)
    assert "item minus" not in rules(check(form, items["bc-1-mcq-b-q04"]))
    typographic = check(form, mutated(items, "bc-1-mcq-b-q04", stem__1__rows__0__1="\u22123"))
    assert "item minus" not in rules(typographic)


def test_the_projection_unwraps_numeric_options(items: dict[str, dict[str, Any]]) -> None:
    form_data = bp.load_form(BC / "bc-1.yaml")[0]
    projected = bc_items.projection(form_data, items)
    by_id = {entry["id"]: entry for entry in projected["items"]}
    texts = {name: [o["text"] for o in by_id[name]["options"]] for name in PILOT}
    assert texts["bc-1-mcq-a-q05"] == ["0", "1", "3", "5"]
    assert texts["bc-1-mcq-b-q09"][2] == "232.802"


# -- the scenario registry (decision D2) ------------------------------------------------------


def test_the_applied_scenario_is_registered_under_bc_1() -> None:
    loaded, _ = bc_items.load_form_items(ITEMS, "bc-1")
    assert bc_items.registry_rules(list(loaded.values()), bc_items.REGISTRY_PATH) == []
    pool = yaml.safe_load(bc_items.REGISTRY_PATH.read_text(encoding="utf-8"))["namespaces"]["bc-1"]
    scenario = loaded["bc-1-mcq-a-q23"]["scenario"]
    assert scenario["setting"] in pool["settings"]
    assert set(scenario["objects"]) <= set(pool["objects"])


@pytest.mark.parametrize(
    "edit",
    [
        {"scenario__setting": "ship deck"},
        {"scenario__objects__0": "ladder"},
    ],
)
def test_an_applied_scenario_missing_from_the_registry_fails(
    edit: dict[str, Any], items: dict[str, dict[str, Any]]
) -> None:
    item = mutated(items, "bc-1-mcq-a-q23", **edit)
    found = bc_items.registry_rules([item], bc_items.REGISTRY_PATH)
    assert rules(found) == {"item registry"}


def test_a_named_person_must_be_registered(items: dict[str, dict[str, Any]]) -> None:
    item = copy.deepcopy(items["bc-1-mcq-a-q23"])
    item["scenario"]["people"] = ["Marisol"]
    assert rules(bc_items.registry_rules([item], bc_items.REGISTRY_PATH)) == {"item registry"}


def test_the_check_command_reads_a_registry_option(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    empty = tmp_path / "scenarios.yaml"
    registry = yaml.safe_load(bc_items.REGISTRY_PATH.read_text(encoding="utf-8"))
    registry["namespaces"]["bc-1"] = {"settings": [], "objects": [], "people": []}
    empty.write_text(yaml.safe_dump(registry), encoding="utf-8")
    code, out, err = run(capsys, "items", "check", "bc-1", "--registry", str(empty))
    assert code == 1 and "item registry" in err + out


# -- candidate A's item wording (Astra J1, J2, Fable J3) ----------------------------------------


def test_q10_speaks_of_the_absolute_values_of_the_terms(items: dict[str, dict[str, Any]]) -> None:
    item = items["bc-1-mcq-a-q10"]
    assert item["key"] == "D" and "conditionally" in item["options"]["D"]
    for letter in "ABCD":
        assert "absolute values" in item["options"][letter], letter
    for letter in "AB":
        assert "absolute values of its terms" in item["options"][letter], letter
    assert "absolute value of the" in item["solution"][0]["text"]


def test_b_q04_states_the_strongest_true_bound_and_no_exact_count(
    items: dict[str, dict[str, Any]],
) -> None:
    item = items["bc-1-mcq-b-q04"]
    options = item["options"]
    assert options["A"] == "There are at least three distinct solutions."
    assert options["B"] == "There are exactly three distinct solutions."
    assert "strongest" in item["stem"][0]["text"]
    text = " ".join(b["text"] for b in item["solution"])
    assert " only " not in f" {text} " and not any(" only " in f" {o} " for o in options.values())
    # "exactly three" and "at most three" are shown not to be forced; neither is excluded as
    # impossible, and each distractor is one error (P8 of the second review of #355: option D
    # used to combine a reversed bound with a miscount)
    assert options["D"] == "There are at most three distinct solutions."
    flat = " ".join(text.split())
    assert "neither exactly three nor at most three is guaranteed" in flat
    assert "five solutions" in flat
    assert "four" not in " ".join(o for k, o in options.items() if k == "D")
    assert item["distractors"][2]["error"] == "lower-bound-read-as-upper-bound"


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
    assert {
        f"{row['item']}/{row['part']}" if "part" in row else row["item"]: row["item_hash"]
        for row in ledger["rows"]
    } == current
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
    mcq = [i for i in items.values() if "-frq-" not in i["id"]]
    free = len(items) - len(mcq)
    if len(items) < 48:  # no warning once every slot has its item
        assert f"{48 - len(items)} of 48 slots have no item" in out + err
    code, out, err = run(capsys, "keys", str(path))
    assert code == 0, err
    if len(mcq) < 42:  # no warning once every multiple-choice key is drafted
        assert f"{len(mcq)} of 42 keys drafted" in out + err
    if 0 < free < 6:  # no warning once every free-response question is drafted
        assert f"{free} of 6 free-response questions drafted" in out + err


def test_the_projection_keys_are_the_planned_keys(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    planned = {s["id"]: s["planned_key"] for s in form["slots"]}
    projected = bc_items.projection(form, items)
    keys = {i["id"]: i["key"] for i in projected["items"] if "parts" not in i}
    assert keys == {n: planned[n] for n in items if "-frq-" not in n}


def test_a_projection_with_a_wrong_option_order_is_caught_by_keys(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    broken = copy.deepcopy(items)
    broken["bc-1-mcq-a-q05"]["options"].update({"A": "3", "D": "-3"})
    projected = bc_items.projection(form, broken)
    violations, _ = bc_conform.keys_check(projected, form, False)
    assert violations


# -- the command and the package source ---------------------------------------------------------


def test_the_check_command_passes_on_drafted_items(
    capsys: pytest.CaptureFixture[str], items: dict[str, dict[str, Any]]
) -> None:
    code, out, err = run(capsys, "items", "check", "bc-1")
    assert code == 0, err
    assert f"{len(items)} item(s)" in out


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
        "frq-a",
        "frq-b",
    ]
    assert "(drafted items only)" not in plan["title"]
    counts = {m["id"]: len(m["items"]) for m in plan["modules"]}
    assert counts == {
        module: sum(i["slot"]["module"] == module for i in items.values()) for module in counts
    }
    keys = json.loads((source / "keys/mcq-b.json").read_text(encoding="utf-8"))
    assert keys["bc-1-mcq-b-q09"]["key"] == "C"
    assert (source / "figures/bc-1-mcq-b-q11.svg").is_file()
    digest = compile_plan(source, tmp_path / "package")
    assert len(digest) == 64 and (tmp_path / "package").is_dir()


def test_partial_plan_source_keeps_drafted_items_title(
    form: bp.Form, items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    source = bc_items.plan_source(form, dict(list(items.items())[:-1]), BASE, tmp_path / "partial")
    plan = json.loads((source / "plan.json").read_text(encoding="utf-8"))
    assert plan["title"].endswith("(drafted items only)")


def test_the_plan_source_carries_each_figure_as_a_figure_block(
    form: bp.Form, items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    """#448 (ADR 0008 section 6): the figure marker becomes a v2 figure block in place, with the
    record's own file name, the digest `figure_bytes_sha256` gives, and the generated alt text and
    long description; the SVG is copied byte for byte and the package lists it."""
    source = bc_items.plan_source(form, items, BASE, tmp_path / "plan")
    plan = json.loads((source / "plan.json").read_text(encoding="utf-8"))
    entries = {entry["id"]: entry for module in plan["modules"] for entry in module["items"]}
    with_figures = sorted(name for name, item in items.items() if "figure" in item)
    assert with_figures == [
        "bc-1-frq-b-q01",
        "bc-1-mcq-a-q05",
        "bc-1-mcq-a-q07",
        "bc-1-mcq-a-q12",
        "bc-1-mcq-a-q25",
        "bc-1-mcq-a-q27",
        "bc-1-mcq-b-q09",
        "bc-1-mcq-b-q11",
    ]
    inventory = {}
    for name, item in items.items():
        stem = entries[name]["stem"]
        assert not any(
            block["type"] == "paragraph" and block["text"].startswith("Figure. ") for block in stem
        )
        figures = [block for block in stem if block["type"] == "figure"]
        if "figure" not in item:
            assert figures == []
            continue
        # In place: the block sits where the record's marker sits.
        assert [block["type"] for block in item["stem"]] == [block["type"] for block in stem]
        (block,) = figures
        record = item["figure"]
        assert block == {
            "type": "figure",
            "src": record["svg"],
            "sha256": bc_items.figure_bytes_sha256(item, BASE),
            "alt": record["alt"],
            "long_description": record["long_description"],
        }
        assert (source / block["src"]).read_bytes() == (BASE / record["svg"]).read_bytes()
        inventory[block["src"]] = block["sha256"]
    compile_plan(source, tmp_path / "package")
    script = (tmp_path / "package/plan.js").read_text(encoding="utf-8")
    tail = ");})(self.APCY_DATA=self.APCY_DATA||{});\n"
    raw = script.split("]=JSON.parse(", 1)[1].removesuffix(tail)
    manifest = json.loads(json.loads(raw))["payload"]
    assert manifest["figures"] == dict(sorted(inventory.items()))
    for src in inventory:
        assert (tmp_path / "package" / src).read_bytes() == (source / src).read_bytes()


def test_no_calculus_constant_is_edited_by_the_item_tooling() -> None:
    assert K.REVISION == "bc-2027-r1"


# -- the third review of #355 (P15, P16) -----------------------------------------------------


@pytest.mark.parametrize("blank", ["", " ", "   ", " \n"])
def test_a_blank_task_or_binding_is_a_rule_violation_and_not_a_crash(
    form: bp.Form, items: dict[str, dict[str, Any]], blank: str
) -> None:
    """P16: a task or a binding text that is blank after whitespace is normalised crashed
    `_matches` (an index into an empty string)."""
    found = check(form, mutated(items, "bc-1-mcq-a-q05", task=blank))
    assert "item task" in rules(found)
    item = mutated(items, "bc-1-mcq-a-q05")
    item["bindings"].append({"in": "stem", "text": blank})
    assert "item binding" in rules(check(form, item))


def test_the_accessible_texts_are_generated_from_the_inputs(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    """P15: the alt text and the long description of a figure, and the alt text of a table, equal
    the text generated from the spec or the cells, so a hand edit that drifts is refused."""
    for name in PILOT:
        assert not [v for v in check(form, items[name]) if v.rule == "item figure"], name
    for name, field, old, new in (
        ("bc-1-mcq-a-q05", "long_description", "(3, 0)", "(4, 0)"),
        ("bc-1-mcq-b-q09", "long_description", "line y = −2", "line y = 2"),
        ("bc-1-mcq-b-q11", "alt", "2 + 3", "2 − 3"),
        ("bc-1-mcq-a-q05", "alt", "−1 to 6", "−1 to 7"),
    ):
        text = items[name]["figure"][field].replace(old, new)
        assert text != items[name]["figure"][field]
        found = check(form, mutated(items, name, **{f"figure__{field}": text}))
        assert any(v.rule == "item figure" and field in v.where for v in found), (name, field)
    table = items["bc-1-mcq-b-q04"]["stem"][1]
    assert table["alt"] == bc_items.table_alt(table)
    found = check(form, mutated(items, "bc-1-mcq-b-q04", stem__1__alt=table["alt"] + " "))
    assert any(v.rule == "item figure" and "alt" in v.where for v in found)


def test_table_alt_names_columns_for_numeric_first_cells() -> None:
    numeric_first = {
        "columns": [r"\(x\)", r"\(f''(x)\)"],
        "rows": [[r"\(-3/2\)", r"\(-12\)"], [r"\(0.5\)", r"\(4\)"]],
    }
    assert bc_items.table_alt(numeric_first) == (
        "Table of values. x = −3/2, f''(x) = −12; x = 0.5, f''(x) = 4."
    )
    row_header = {
        "columns": [r"\(n\)", r"\(a_n\)"],
        "rows": [[r"\(n=1\)", r"\(2\)"], [r"\(n=2\)", r"\(4\)"]],
    }
    assert bc_items.table_alt(row_header) == "Table of values. n = a_n; n=1 = 2; n=2 = 4."


@pytest.mark.parametrize("command", ["frac", "tfrac", "dfrac"])
def test_table_alt_reads_tex_fractions_with_their_column_names(command: str) -> None:
    table = {
        "columns": [r"\(x\)", r"\(f(x)\)"],
        "rows": [[rf"\(-\{command}{{1}}{{2}}\)", "2"], ["1", r"\(\frac{3}{4}\)"]],
    }
    assert bc_items.table_alt(table) == "Table of values. x = −1/2, f(x) = 2; x = 1, f(x) = 3/4."


def test_numeric_table_width_errors_locate_each_bad_row(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    item = mutated(items, "bc-1-mcq-b-q04")
    item["stem"][1].update(columns=["x", "f(x)"], rows=[["1"], ["2", "3"], ["3", "4", "5"]])
    assert [v.where for v in check(form, item) if v.rule == "item figure"] == [
        "bc-1-mcq-b-q04 stem[1].rows[0]",
        "bc-1-mcq-b-q04 stem[1].rows[2]",
    ]
