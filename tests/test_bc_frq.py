"""The Calculus BC free-response source records (issue #356): schema, the plan echo, the rubric and
answer rules, hashes, the projection that `bc conform` and `bc keys` read, and the schema-v2
package source (`bc items plan`) that `compile-plan` accepts."""

from __future__ import annotations

import copy
import json
import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy import bc_blueprint as bp
from apcy import bc_conform, bc_frq, bc_items
from apcy.blueprint import schema_violations
from apcy.blueprint_cli import blueprint_main
from apcy.versioned import compile_plan

BC = Path("blueprints/calculus-bc")
ITEMS = Path("items/calculus-bc")
BASE = ITEMS / "bc-1"
Q01 = "bc-1-frq-b-q01"
Q02 = "bc-1-frq-a-q02"
QUESTIONS = [Q02, Q01]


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


def plan_of(form: bp.Form, name: str) -> dict[str, Any]:
    return next(q for q in form["frq"] if q["id"] == name)


def run(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str, str]:
    code = blueprint_main(["bc", *argv])
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def violations(
    form: bp.Form,
    items: dict[str, dict[str, Any]],
    name: str,
    edit: Callable[[dict[str, Any]], None],
) -> set[str]:
    """The rules a mutated copy of a committed question breaks (`check_frq` over the plan)."""
    item = copy.deepcopy(items[name])
    edit(item)
    return {v.rule for v in bc_frq.check_frq(item, plan_of(form, name), BASE)}


def part(item: dict[str, Any], letter: str) -> dict[str, Any]:
    return next(p for p in item["parts"] if p["part"] == letter)


def criterion(item: dict[str, Any], letter: str, point: str) -> dict[str, Any]:
    return next(c for c in part(item, letter)["rubric"] if c["id"] == point)


# -- the committed questions -----------------------------------------------------------------------


@pytest.mark.parametrize("name", QUESTIONS)
def test_a_committed_question_meets_its_plan(
    form: bp.Form, items: dict[str, dict[str, Any]], name: str
) -> None:
    assert bc_frq.check_frq(items[name], plan_of(form, name), BASE) == []
    assert bc_items.check_form(form, items, BASE) == []


def test_the_questions_have_the_planned_parts_and_points(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    for name in QUESTIONS:
        plan = plan_of(form, name)
        assert [p["part"] for p in items[name]["parts"]] == [p["part"] for p in plan["parts"]]
        for record, wanted in zip(items[name]["parts"], plan["parts"], strict=True):
            assert [(c["id"], c["skill_group"], c["kind"]) for c in record["rubric"]] == [
                (p["id"], p["skill_group"], p["kind"]) for p in wanted["points"]
            ]
            assert record["slot"]["seconds"] == wanted["seconds"]
            assert record["slot"]["check"] == wanted["check"]
        assert sum(len(p["rubric"]) for p in items[name]["parts"]) == 9


def test_every_criterion_has_an_earning_and_a_non_earning_example(
    items: dict[str, dict[str, Any]],
) -> None:
    for name in QUESTIONS:
        for record in items[name]["parts"]:
            for crit in record["rubric"]:
                assert crit["examples"]["earning"]["verdict"].startswith("Earned:")
                assert crit["examples"]["not_earning"]["verdict"].startswith("Not earned:")
                assert (
                    crit["examples"]["earning"]["response"]
                    != crit["examples"]["not_earning"]["response"]
                )


def test_no_question_depends_on_another_question_or_on_an_earlier_part(
    items: dict[str, dict[str, Any]],
) -> None:
    """frq-b stands alone: nothing in it reads frq-a, and no part's stem reads another part."""
    assert Q01 in items and Q02 in items
    for name in QUESTIONS:
        scope = bc_frq.shared_scope(items[name])
        assert not any(bc_frq.OTHER_QUESTION.search(t) for _, t in bc_items.stem_units(scope))
        for record in items[name]["parts"]:
            texts = [t for _, t in bc_items.stem_units(bc_frq.part_scope(items[name], record))]
            assert not any(bc_frq.PART_REFERENCE.search(t) for t in texts)
    for point_dependency in (
        c["depends"]
        for name in QUESTIONS
        for record in items[name]["parts"]
        for c in record["rubric"]
        if "depends" in c
    ):
        assert point_dependency["rule"] in ("requires", "follows")


# -- the schema ------------------------------------------------------------------------------------


def write_copy(tmp_path: Path, name: str, edit: Callable[[dict[str, Any]], None]) -> Path:
    data = yaml.safe_load((BASE / f"{name}.yaml").read_text(encoding="utf-8"))
    edit(data)
    target = tmp_path / f"{name}.yaml"
    target.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8")
    return target


SCHEMA_CASES: list[tuple[str, Callable[[dict[str, Any]], None]]] = [
    ("an unknown question field", lambda d: d.update(note="x")),
    ("an unknown part field", lambda d: d["parts"][0].update(note="x")),
    ("two pages of response space", lambda d: d["parts"][0]["space"].update(pages=2)),
    ("an unknown criterion kind", lambda d: d["parts"][0]["rubric"][0].update(kind="guess")),
    (
        "an unknown example field",
        lambda d: d["parts"][0]["rubric"][0]["examples"]["earning"].update(x=1),
    ),
    ("a criterion with no example", lambda d: d["parts"][0]["rubric"][0].pop("examples")),
    ("two parts only", lambda d: d.update(parts=d["parts"][:2])),
    ("a skill group that is not one", lambda d: d["parts"][0]["tags"].update(skill_groups=["x"])),
    (
        "a premature value with a wrong shape",
        lambda d: d["parts"][0]["rubric"][0].update(
            rounding={"accepted": ["5.2"], "premature": None}
        ),
    ),
    ("a trailing newline in the id", lambda d: d.update(id=d["id"] + "\n")),
]


@pytest.mark.parametrize(("label", "edit"), SCHEMA_CASES, ids=[c[0] for c in SCHEMA_CASES])
def test_the_schema_is_closed_and_strict(
    tmp_path: Path, label: str, edit: Callable[[dict[str, Any]], None]
) -> None:
    path = write_copy(tmp_path, Q02, edit)
    data, problems = bc_items.load_item(path)
    assert data is None and problems, label
    assert {v.rule for v in problems} == {"item schema"}


def test_the_schema_is_chosen_by_the_id() -> None:
    data, problems = bc_items.load_item(BASE / f"{Q02}.yaml")
    assert problems == [] and data is not None and "parts" in data
    data, problems = bc_items.load_item(BASE / "bc-1-mcq-a-q05.yaml")
    assert problems == [] and data is not None and "options" in data


# -- the rules -------------------------------------------------------------------------------------


def swap_text(old: str, new: str, path: Callable[[dict[str, Any]], dict[str, Any]], key: str):
    def edit(item: dict[str, Any]) -> None:
        target = path(item)
        assert old in target[key], (old, target[key])
        target[key] = target[key].replace(old, new)

    return edit


def drop_last_criterion(item: dict[str, Any]) -> None:
    part(item, "a")["rubric"].pop()


def too_long(item: dict[str, Any]) -> None:
    part(item, "a")["solution"] += [{"type": "paragraph", "text": "More."}] * 13


def add_unused_param(item: dict[str, Any]) -> None:
    item["params"]["spare"] = 7


def reuse_name(item: dict[str, Any]) -> None:
    part(item, "a").setdefault("params", {})["t_lo"] = 1


def set_depends(letter: str, point: str, rule: str, on: str) -> Callable[[dict[str, Any]], None]:
    def edit(item: dict[str, Any]) -> None:
        criterion(item, letter, point)["depends"] = {"rule": rule, "on": on}

    return edit


def chain(item: dict[str, Any]) -> None:
    criterion(item, "d", "d2")["depends"] = {"rule": "requires", "on": "d1"}
    criterion(item, "d", "d3")["depends"] = {"rule": "requires", "on": "d2"}


def without(letter: str, point: str, field: str) -> Callable[[dict[str, Any]], None]:
    def edit(item: dict[str, Any]) -> None:
        criterion(item, letter, point).pop(field)

    return edit


def add_method(item: dict[str, Any]) -> None:
    part(item, "c")["methods"].append(
        {"name": "unused-method", "summary": "A method no point credits."}
    )


def add_figure_marker(item: dict[str, Any]) -> None:
    part(item, "a")["stem"].append({"type": "figure"})


def drop_figure_marker(item: dict[str, Any]) -> None:
    item["stem"] = [b for b in item["stem"] if b["type"] != "figure"]


RULE_CASES: list[tuple[str, str, Callable[[dict[str, Any]], None], str]] = [
    ("question number", Q02, lambda i: i["slot"].update(number=5), "item slot (number)"),
    ("question theme", Q02, lambda i: i["slot"].update(theme="polar"), "item slot (theme)"),
    (
        "practice points",
        Q02,
        lambda i: i["slot"].update(practice_points=[9, 0, 0, 0]),
        "item slot (practice_points)",
    ),
    ("part seconds", Q02, lambda i: part(i, "a")["slot"].update(seconds=60), "item slot (seconds)"),
    (
        "part answer form",
        Q02,
        lambda i: part(i, "a")["slot"].update(answer_form="statement"),
        "item slot (answer_form)",
    ),
    (
        "part check",
        Q01,
        lambda i: part(i, "a")["slot"].update(check="numeric"),
        "item slot (check)",
    ),
    (
        "part calculator ops",
        Q02,
        lambda i: part(i, "a")["slot"]["calculator"].update(ops=["integral"]),
        "item slot (calculator ops)",
    ),
    (
        "part calculator class",
        Q01,
        lambda i: part(i, "a")["slot"]["calculator"].update({"class": "neutral"}),
        "item slot (calculator class)",
    ),
    (
        "part strand",
        Q02,
        lambda i: part(i, "a")["slot"].update(strand="u9-planar-motion"),
        "item slot (strand)",
    ),
    ("parts", Q02, lambda i: i["parts"].pop(), "item slot (parts)"),
    ("unit tag", Q02, lambda i: part(i, "a")["tags"].update(unit=7), "frq tags"),
    (
        "skill tags",
        Q02,
        lambda i: part(i, "b")["tags"].update(skill_groups=["1.E-1.F"]),
        "frq tags",
    ),
    ("point kind", Q02, lambda i: criterion(i, "a", "a1").update(kind="answer"), "frq rubric"),
    (
        "point skill group",
        Q02,
        lambda i: criterion(i, "a", "a1").update(skill_group="1.C-1.D"),
        "frq rubric",
    ),
    ("a missing criterion", Q02, drop_last_criterion, "frq rubric"),
    (
        "a minus written as a hyphen",
        Q02,
        lambda i: criterion(i, "a", "a1").update(
            earns=criterion(i, "a", "a1")["earns"] + " The value -3."
        ),
        "item minus",
    ),
    (
        "a stem that names another part",
        Q02,
        lambda i: part(i, "b")["stem"][0].update(
            text=part(i, "b")["stem"][0]["text"] + " Use part (a)."
        ),
        "frq part dependence",
    ),
    (
        "a stem that names another question",
        Q01,
        lambda i: part(i, "b")["stem"][0].update(
            text=part(i, "b")["stem"][0]["text"] + " See question three."
        ),
        "frq question dependence",
    ),
    (
        "a verdict without its prefix",
        Q02,
        lambda i: criterion(i, "a", "a1")["examples"]["earning"].update(
            verdict="Correct work shown here."
        ),
        "frq example",
    ),
    (
        "one response for both examples",
        Q02,
        lambda i: criterion(i, "a", "a1")["examples"]["not_earning"].update(
            response=criterion(i, "a", "a1")["examples"]["earning"]["response"]
        ),
        "frq example",
    ),
    (
        "an earning example without the value",
        Q02,
        lambda i: criterion(i, "a", "a2")["examples"]["earning"].update(response="dy/dx = 5.2"),
        "frq example",
    ),
    (
        "a non-earning example with the value",
        Q02,
        lambda i: criterion(i, "a", "a2")["examples"]["not_earning"].update(
            response="dy/dx = 5.210 rounded early"
        ),
        "frq example",
    ),
    ("a method no point credits", Q02, add_method, "frq rubric"),
    ("a setup point without a setup", Q02, without("c", "c1", "setup"), "frq rubric"),
    ("a decimal answer without rounding", Q02, without("a", "a2", "rounding"), "frq rubric"),
    (
        "a premature value that is accepted",
        Q02,
        lambda i: criterion(i, "a", "a2")["rounding"].update(premature="5.210"),
        "frq rubric",
    ),
    (
        "an accepted value that is not the answer",
        Q02,
        lambda i: criterion(i, "a", "a2")["rounding"].update(accepted=["5.211"]),
        "frq rubric",
    ),
    ("a dependence on a later point", Q01, set_depends("b", "b1", "requires", "b2"), "frq depends"),
    ("a requirement that is two links long", Q02, chain, "frq depends"),
    (
        "an answer point that does not need its setup",
        Q02,
        without("c", "c2", "depends"),
        "frq depends",
    ),
    (
        "answer values for the wrong points",
        Q01,
        lambda i: part(i, "a")["answer"].update(values={"a1": "-2", "a3": "0"}),
        "frq answer",
    ),
    (
        "an interval out of order",
        Q01,
        lambda i: part(i, "c")["answer"].update(interval=["0", "-2"]),
        "frq answer",
    ),
    (
        "a decimal value of two places",
        Q02,
        lambda i: part(i, "a")["answer"].update(value="5.21"),
        "frq answer",
    ),
    (
        "a value and values together",
        Q01,
        lambda i: part(i, "a")["answer"].update(value="-2"),
        "frq answer",
    ),
    ("a solution too long for one page", Q01, too_long, "frq space"),
    (
        "a number of a part stem that is no param",
        Q02,
        swap_text("t = 4", "t = 5", lambda i: part(i, "a")["stem"][0], "text"),
        "item binding",
    ),
    ("a param no binding uses", Q02, add_unused_param, "item binding"),
    ("a param name used in two scopes", Q02, reuse_name, "item params"),
    (
        "a task that is not in the stem",
        Q01,
        lambda i: part(i, "b").update(task="Find the zero of the graph"),
        "item task",
    ),
    ("no scenario for an applied question", Q02, lambda i: i.pop("scenario"), "item scenario"),
    (
        "a scenario for a context-free question",
        Q01,
        lambda i: i.update(scenario={"setting": "a lab", "objects": ["a bench"]}),
        "item scenario",
    ),
    ("a figure marker in a part stem", Q01, add_figure_marker, "item figure"),
    ("a missing figure marker", Q01, drop_figure_marker, "item figure"),
    (
        "an alt text that differs from the figure",
        Q01,
        lambda i: i["figure"].update(alt=i["figure"]["alt"] + " Edited."),
        "item figure",
    ),
    (
        "a calculator step that is not the plan's",
        Q02,
        lambda i: part(i, "a")["calculator_path"][0].update(op="plot"),
        "item calculator",
    ),
    (
        "no calculator path on an active part",
        Q02,
        lambda i: part(i, "a").pop("calculator_path"),
        "item calculator",
    ),
    (
        "a calculator path on a part with none",
        Q01,
        lambda i: part(i, "a").update(calculator_path=[{"op": "evaluate", "expr": "x", "at": "1"}]),
        "item calculator",
    ),
]


@pytest.mark.parametrize(
    ("label", "name", "edit", "rule"), RULE_CASES, ids=[c[0] for c in RULE_CASES]
)
def test_a_rule_is_broken_by_its_named_edit(
    form: bp.Form,
    items: dict[str, dict[str, Any]],
    label: str,
    name: str,
    edit: Callable[[dict[str, Any]], None],
    rule: str,
) -> None:
    assert rule in violations(form, items, name, edit), label


def test_a_record_without_a_plan_fails(items: dict[str, dict[str, Any]]) -> None:
    found = bc_frq.check_frq(items[Q02], None, BASE)
    assert [v.rule for v in found] == ["item slot"]


def test_two_parts_with_one_skeleton_fail(items: dict[str, dict[str, Any]]) -> None:
    same = copy.deepcopy(items[Q02])
    part(same, "b")["skeleton"] = part(items[Q01], "a")["skeleton"]
    other = copy.deepcopy(items[Q01])
    found = bc_items.skeleton_rules([other, same])
    assert {v.rule for v in found} == {"item skeleton"}
    assert f"{Q02}/b" in {v.where for v in found}


def test_a_part_skeleton_shared_with_a_multiple_choice_item_fails(
    items: dict[str, dict[str, Any]],
) -> None:
    changed = copy.deepcopy(items[Q02])
    part(changed, "a")["skeleton"] = items["bc-1-mcq-a-q18"]["skeleton"]
    found = bc_items.skeleton_rules([items["bc-1-mcq-a-q18"], changed])
    assert f"{Q02}/a" in {v.where for v in found}


def test_a_scenario_shared_with_another_question_fails(items: dict[str, dict[str, Any]]) -> None:
    twin = copy.deepcopy(items[Q02])
    twin["id"] = "bc-1-frq-a-q01"
    found = bc_items.scenario_rules([items[Q02], twin])
    assert {v.rule for v in found} == {"scenario unique"}


def test_the_scenario_is_registered_under_bc_1(items: dict[str, dict[str, Any]]) -> None:
    assert bc_items.registry_rules(list(items.values()), bc_items.REGISTRY_PATH) == []
    changed = copy.deepcopy(items[Q02])
    changed["scenario"]["objects"] = ["an unregistered object"]
    assert bc_items.registry_rules([changed], bc_items.REGISTRY_PATH)


# -- hashes ----------------------------------------------------------------------------------------


def test_each_part_has_its_own_hash(items: dict[str, dict[str, Any]]) -> None:
    current = bc_items.hashes(items, BASE)
    parts = {k: v for k, v in current.items() if "/" in k}
    assert sorted(parts) == [f"{q}/{p}" for q in QUESTIONS for p in "abcd"]
    assert len(set(parts.values())) == 8
    assert all(len(v) == 64 for v in parts.values())
    mcq = {k: v for k, v in current.items() if "/" not in k}
    assert len(mcq) == len(items) - len(QUESTIONS)


def test_what_the_scorer_reads_enters_the_part_hash(items: dict[str, dict[str, Any]]) -> None:
    base = bc_frq.part_hash(items[Q02], part(items[Q02], "a"), BASE)
    assert base == bc_frq.part_hash(copy.deepcopy(items[Q02]), part(items[Q02], "a"), BASE)

    def changed(edit: Callable[[dict[str, Any]], None]) -> str:
        item = copy.deepcopy(items[Q02])
        edit(item)
        return bc_frq.part_hash(item, part(item, "a"), BASE)

    for edit in (
        lambda i: i["stem"][0].update(text="Different."),
        lambda i: part(i, "a")["stem"][0].update(text="Different."),
        lambda i: part(i, "a")["answer"].update(text="Different."),
        lambda i: part(i, "a")["solution"][0].update(text="Different."),
        lambda i: criterion(i, "a", "a1").update(earns="Different earning text of the point."),
        lambda i: criterion(i, "a", "a1")["examples"]["earning"].update(response="Different."),
        lambda i: part(i, "a")["calculator_path"][0].update(at="5"),
    ):
        assert changed(edit) != base
    # the slot echo, the tags, the response space, the skeleton and the params are annotations
    for edit in (
        lambda i: part(i, "a")["slot"].update(seconds=999),
        lambda i: part(i, "a")["tags"].update(unit=1),
        lambda i: part(i, "a")["space"].update(fits="A different reason that it fits."),
        lambda i: part(i, "a").update(skeleton="A different sentence with no constants at all."),
        lambda i: part(i, "a")["params"].update(a_t=9),
    ):
        assert changed(edit) == base


def test_a_change_to_one_part_leaves_the_other_hashes(items: dict[str, dict[str, Any]]) -> None:
    item = copy.deepcopy(items[Q02])
    part(item, "b")["answer"]["text"] = "Different."
    before, after = bc_frq.hashes(items[Q02], BASE), bc_frq.hashes(item, BASE)
    assert {k for k in before if before[k] != after[k]} == {f"{Q02}/b"}


def test_the_figure_bytes_enter_every_part_hash(
    items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    shutil.copytree(BASE, tmp_path / "bc-1")
    original = bc_frq.hashes(items[Q01], tmp_path / "bc-1")
    assert original == bc_frq.hashes(items[Q01], BASE)
    svg = tmp_path / "bc-1/figures" / f"{Q01}.svg"
    svg.write_text(svg.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    after = bc_frq.hashes(items[Q01], tmp_path / "bc-1")
    assert all(after[k] != original[k] for k in original)


def test_the_hashes_command_lists_every_item_and_part(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = run(capsys, "items", "hashes", "bc-1")
    assert code == 0, err
    listed = yaml.safe_load(out)
    items, _ = bc_items.load_form_items(ITEMS, "bc-1")
    assert sorted(listed) == sorted(bc_items.hashes(items, BASE))
    assert f"{Q01}/d" in listed and "bc-1-mcq-b-q11" in listed


# -- the projection, conform and keys --------------------------------------------------------------


def test_the_projection_of_a_question_is_read_from_the_record(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    projected = bc_items.projection(form, items)
    assert schema_violations(Path("projection.yaml"), "bc-projection", projected) == []
    rows = {row["id"]: row for row in projected["items"] if "parts" in row}
    assert sorted(rows) == sorted(QUESTIONS)
    row = rows[Q01]
    assert row["figure"] == "derivative-graph" and row["practice_points"] == [1, 4, 4, 0]
    assert [p["seconds"] for p in row["parts"]] == [180, 180, 180, 270]
    assert [p["reference"] for p in row["parts"]][
        2
    ] == "The open interval (−2, 0), because f′ is decreasing there (f″ is negative)"
    assert [pt["kind"] for pt in row["parts"][3]["points"]] == [
        "setup",
        "procedure",
        "justification",
    ]
    found, warnings = bc_conform.conform(projected, form, False)
    assert found == [] and warnings
    found, warnings = bc_conform.keys_check(projected, form, False)
    assert found == [] and any("2 of 6 free-response" in w for w in warnings)


def test_an_edit_of_a_record_is_a_conform_difference(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    def conform_rules(edit: Callable[[dict[str, Any]], None]) -> set[str]:
        changed = copy.deepcopy(items)
        edit(changed[Q02])
        found, _ = bc_conform.conform(bc_items.projection(form, changed), form, False)
        return {v.rule for v in found}

    assert "slot match (part a seconds)" in conform_rules(
        lambda i: part(i, "a")["slot"].update(seconds=60)
    )
    assert "slot match (part a point kinds)" in conform_rules(
        lambda i: criterion(i, "a", "a1").update(kind="answer")
    )
    assert "slot match (practice_points)" in conform_rules(
        lambda i: i["slot"].update(practice_points=[4, 1, 3, 1])
    )
    assert "slot match (archetype)" in conform_rules(lambda i: i["slot"].update(archetype="other"))
    assert "slot match (representations)" in conform_rules(
        lambda i: i["slot"].update(representations=["verbal"])
    )
    assert "slot match (figure)" in conform_rules(
        lambda i: i["slot"].update(figure="function-graph")
    )
    assert "slot match (part b calculator ops)" in conform_rules(
        lambda i: part(i, "b")["slot"]["calculator"].update(ops=["integral"])
    )
    assert "slot match (part c points)" in conform_rules(
        lambda i: criterion(i, "c", "c2").update(skill_group="1.E-1.F")
    )


def test_keys_require_a_reference_answer_on_a_drafted_question(
    form: bp.Form, items: dict[str, dict[str, Any]]
) -> None:
    projected = bc_items.projection(form, items)
    row = next(r for r in projected["items"] if r["id"] == Q02)
    row["parts"][1].pop("reference")
    row["parts"][2]["points"][0].pop("kind")
    found, _ = bc_conform.keys_check(projected, form, False)
    assert {(v.rule, v.where) for v in found} == {
        ("frq reference", f"{Q02}/b"),
        ("frq reference", f"{Q02}/c"),
    }


def test_the_commands_accept_the_projection(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code, out, err = run(capsys, "items", "projection", "bc-1")
    assert code == 0, err
    path = tmp_path / "projection.yaml"
    path.write_text(out, encoding="utf-8")
    for command in ("conform", "keys"):
        code, _, err = run(capsys, command, str(path))
        assert code == 0, (command, err)


# -- the package source ----------------------------------------------------------------------------


def test_the_plan_source_is_a_v2_paper_item_with_parts_and_a_scoring_record(
    form: bp.Form, items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    source = bc_items.plan_source(form, items, BASE, tmp_path / "plan")
    plan = json.loads((source / "plan.json").read_text(encoding="utf-8"))
    modules = {m["id"]: m for m in plan["modules"]}
    assert list(modules) == ["mcq-a", "mcq-b", "frq-a", "frq-b"]
    for module, name in (("frq-a", Q02), ("frq-b", Q01)):
        (entry,) = modules[module]["items"]
        assert entry["id"] == name and entry["kind"] == "paper" and entry["options"] == []
        assert entry["response"] == "paper"
        assert [p["part"] for p in entry["parts"]] == ["a", "b", "c", "d"]
        keys = json.loads((source / f"keys/{module}.json").read_text(encoding="utf-8"))
        scoring = keys[name]["scoring"]
        plan_points = [pt["id"] for p in plan_of(form, name)["parts"] for pt in p["points"]]
        assert [c["id"] for c in scoring["criteria"]] == plan_points
        assert sum(c["points"] for c in scoring["criteria"]) == scoring["points"] == 9
        assert keys[name]["rationale"].startswith("(a)\n")
    assert modules["frq-a"]["tools"]["calculator"]["mode"] == "graphing"
    assert modules["frq-b"]["tools"]["calculator"]["mode"] == "off"
    assert (source / f"figures/{Q01}.svg").is_file()
    digest = compile_plan(source, tmp_path / "package")
    assert len(digest) == 64 and (tmp_path / "package").is_dir()


def test_the_student_plan_holds_no_key_or_rubric_text(
    form: bp.Form, items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    source = bc_items.plan_source(form, items, BASE, tmp_path / "plan")
    text = (source / "plan.json").read_text(encoding="utf-8")
    for name in QUESTIONS:
        for record in items[name]["parts"]:
            assert record["answer"]["text"] not in text
            for crit in record["rubric"]:
                assert crit["not_earned"] not in text and crit["earns"] not in text
    assert "Not earned" not in text


def test_the_multiple_choice_output_is_the_same_without_the_free_response(
    form: bp.Form, items: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    """Adding free-response questions changes no multiple-choice module, key or figure byte."""
    mcq = {k: v for k, v in items.items() if "-frq-" not in k}
    only = bc_items.plan_source(form, mcq, BASE, tmp_path / "only")
    both = bc_items.plan_source(form, items, BASE, tmp_path / "both")
    only_plan = json.loads((only / "plan.json").read_text(encoding="utf-8"))
    both_plan = json.loads((both / "plan.json").read_text(encoding="utf-8"))
    assert both_plan["modules"][:2] == only_plan["modules"]
    for module in ("mcq-a", "mcq-b"):
        assert (both / f"keys/{module}.json").read_bytes() == (
            only / f"keys/{module}.json"
        ).read_bytes()
    for svg in (only / "figures").iterdir():
        assert (both / "figures" / svg.name).read_bytes() == svg.read_bytes()


def test_the_check_and_plan_commands_run_on_the_pilot(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code, out, err = run(capsys, "items", "check", "bc-1")
    assert code == 0, err
    code, out, err = run(capsys, "items", "plan", "bc-1", "-o", str(tmp_path / "plan"))
    assert code == 0, err
    assert (tmp_path / "plan/keys/frq-b.json").is_file()


def test_the_figures_command_renders_the_free_response_figure(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    shutil.copytree(ITEMS, tmp_path / "items")
    svg = tmp_path / f"items/bc-1/figures/{Q01}.svg"
    svg.write_text(svg.read_text(encoding="utf-8") + " ", encoding="utf-8")
    code, _, err = run(capsys, "items", "figures", "bc-1", "--items", str(tmp_path / "items"))
    assert code == 1 and Q01 in err
    code, _, err = run(
        capsys, "items", "figures", "bc-1", "--items", str(tmp_path / "items"), "--write"
    )
    assert code == 0, err
