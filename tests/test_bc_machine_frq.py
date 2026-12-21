"""The machine checks of the two bc-1 free-response pilot questions, and their agreement with the
ledger rows.

`tests/bc_machine_frq.py` recomputes every part's answer by two distinct methods. These tests run
it, hold the records it returns equal to the committed ledger rows (one for each part), and run the
D3 guard of the multiple-choice checks over the stems, the figure and the params: every number or
role the student reads that is changed must fail the machine check itself.
"""

from __future__ import annotations

import copy
import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Any

import bc_machine_bc1 as base_machine
import bc_machine_frq as machine
import bc_mutations as mutations
import pytest
import yaml
from apcy import bc_items
from apcy.yamlio import load_yaml

LEDGER = Path("reviews/calculus-bc/bc-1/checks.yaml")
ITEMS = Path("items/calculus-bc")
Q01 = "bc-1-frq-b-q01"
Q02 = "bc-1-frq-a-q02"


@pytest.fixture(scope="module")
def recomputed() -> dict[str, dict[str, dict]]:
    return machine.records()


def test_every_part_of_each_question_has_a_machine_record(
    recomputed: dict[str, dict[str, dict]],
) -> None:
    items, problems = bc_items.load_form_items(ITEMS, "bc-1")
    assert problems == []
    free = sorted(i for i in items if "-frq-" in i)
    assert sorted(recomputed) == free == sorted(machine.CHECKS)
    for question, parts in recomputed.items():
        assert sorted(parts) == ["a", "b", "c", "d"], question


def test_the_ledger_rows_are_the_recomputed_records(recomputed: dict[str, dict[str, dict]]) -> None:
    rows = {(r["item"], r["part"]): r for r in load_yaml(LEDGER)["rows"] if "part" in r}
    assert sorted(rows) == sorted((q, p) for q, parts in recomputed.items() for p in parts)
    for question, parts in recomputed.items():
        for letter, record in parts.items():
            assert rows[(question, letter)]["machine"] == record, f"{question}/{letter}"


def test_the_ledger_rows_hold_the_reference_and_every_point(
    recomputed: dict[str, dict[str, dict]],
) -> None:
    items, _ = bc_items.load_form_items(ITEMS, "bc-1")
    hashes = bc_items.hashes(items, ITEMS / "bc-1")
    for row in load_yaml(LEDGER)["rows"]:
        if "part" not in row:
            continue
        record = next(p for p in items[row["item"]]["parts"] if p["part"] == row["part"])
        assert row["reference_answer"] == record["answer"]["text"]
        assert row["points"] == [
            {"id": c["id"], "reference": True, "solvers": []} for c in record["rubric"]
        ]
        assert row["solves"] == [] and row["status"] == "agree"
        assert row["item_hash"] == hashes[f"{row['item']}/{row['part']}"]
        assert row["author"]["family"] == "claude"


def test_the_recorded_kind_follows_the_plan_check(recomputed: dict[str, dict[str, dict]]) -> None:
    items, _ = bc_items.load_form_items(ITEMS, "bc-1")
    for question, parts in recomputed.items():
        for letter, record in parts.items():
            plan = next(p for p in items[question]["parts"] if p["part"] == letter)["slot"]
            assert record["kind"] == plan["check"], f"{question}/{letter}"
            assert record["result"] == "pass"
            active = plan["calculator"]["class"] == "active"
            assert record["calc_path"] == ("pending" if active else "n/a"), f"{question}/{letter}"


def test_each_record_names_two_distinct_methods(recomputed: dict[str, dict[str, dict]]) -> None:
    for question, parts in recomputed.items():
        for letter, record in parts.items():
            assert len(set(record["methods"])) == 2, f"{question}/{letter}"
            assert record["agreement"] is not None


def test_the_three_decimal_parts_round_and_truncate_alike(
    recomputed: dict[str, dict[str, dict]],
) -> None:
    q02 = recomputed[Q02]
    for letter, value in (("a", "5.210"), ("c", "22.367"), ("d", "28.745")):
        assert q02[letter]["rounded"] == q02[letter]["truncated"] == value
        assert q02[letter]["margin_ok"] is True
    assert q02["b"]["rounded"] is None  # a statement part has no three-decimal key


def test_the_script_prints_the_ledger_records(capsys: pytest.CaptureFixture[str]) -> None:
    assert machine.main() == 0
    out = capsys.readouterr().out
    assert f"{Q02}:" in out and "5.21025115686" in out and f"{Q01}:" in out


# -- the figure, read from the SVG alone --------------------------------------------------------


@pytest.fixture
def workdir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A copy of the pilot records the checks read, so a mutated figure is written without
    touching the repository."""
    work = tmp_path / "bc-1"
    shutil.copytree(machine.ITEMS, work)
    monkeypatch.setattr(machine, "ITEMS", work)
    monkeypatch.setattr(base_machine, "ITEMS", work)
    return work


def test_a_mark_off_the_drawn_curve_fails_the_figure_check(workdir: Path) -> None:
    svg_path = workdir / "figures" / f"{Q01}.svg"
    svg = svg_path.read_text(encoding="utf-8")
    # move the mark at (0, -2) up by two grid units: its centre is no longer on the curve
    moved = svg.replace(
        'data-x="0.0" data-y="-2.0" cx="276" cy="260"',
        'data-x="0.0" data-y="-2.0" cx="276" cy="168"',
    )
    assert moved != svg
    svg_path.write_text(moved, encoding="utf-8")
    with pytest.raises(machine.CheckFailure, match="mark|marks|figure"):
        machine.check_q01()


def test_a_mark_off_the_grid_fails_the_figure_check(workdir: Path) -> None:
    svg_path = workdir / "figures" / f"{Q01}.svg"
    svg = svg_path.read_text(encoding="utf-8")
    # shift the last vertex and its mark by half a grid unit: still near the curve, off the grid
    changed = svg.replace("552,76", "552,99").replace('cx="552" cy="76"', 'cx="552" cy="99"')
    assert changed != svg
    svg_path.write_text(changed, encoding="utf-8")
    with pytest.raises(machine.CheckFailure):
        machine.check_q01()


def test_a_drawn_curve_that_is_not_the_spec_fails(workdir: Path) -> None:
    svg_path = workdir / "figures" / f"{Q01}.svg"
    svg = svg_path.read_text(encoding="utf-8")
    svg_path.write_text(svg.replace("276,260 368,260", "276,260 368,214"), encoding="utf-8")
    with pytest.raises(machine.CheckFailure, match="drawn"):
        machine.check_q01()


# -- the D3 guard over the stems, the figure and the params ------------------------------------


def scope_item(item: dict[str, Any], letter: str | None) -> dict[str, Any]:
    """A shared stem or one part's stem as the item-like record `bc_mutations` reads."""
    if letter is None:
        return {
            "stem": item["stem"],
            "params": item["params"],
            "task": "\x00",
        }
    part = next(p for p in item["parts"] if p["part"] == letter)
    return {
        "stem": part["stem"],
        "params": {
            **item["params"],
            **{k: v for k, v in part.get("params", {}).items()},
        },
        "task": part["task"],
    }


def write_back(item: dict[str, Any], letter: str | None, changed: dict[str, Any]) -> None:
    """Put a mutated scope back into a copy of the question."""
    part = None if letter is None else next(p for p in item["parts"] if p["part"] == letter)
    target = item if part is None else part
    target["stem"] = changed["stem"]
    for name, value in changed["params"].items():
        if name in item["params"]:
            item["params"][name] = value
        elif part is not None and name in part.get("params", {}):
            part["params"][name] = value


@pytest.mark.parametrize("question", sorted(machine.CHECKS))
def test_every_mutation_of_a_number_or_a_role_fails_the_machine_check(
    question: str, workdir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Each number of a stem (the shared one and each part's) and of the figure's mathematics is
    replaced by a number that is no param and by every other param's value; every pair of params
    with different values is swapped, each formula pair of a stem changes places and each word of
    a task is deleted. Every mutant must fail the machine check itself, not only the hash pin."""
    original = base_machine.load(question)
    spec_path = workdir / original["figure"]["spec"] if "figure" in original else None
    spec = yaml.safe_load(spec_path.read_text(encoding="utf-8")) if spec_path else None
    current: dict[str, Any] = {}
    monkeypatch.setattr(machine, "load", lambda name: copy.deepcopy(current[name]))
    monkeypatch.setattr(base_machine, "load", lambda name: copy.deepcopy(current[name]))
    check: Callable[[], Any] = machine.CHECKS[question]
    escaped, crashed, count = [], [], 0
    for letter in [None, *[p["part"] for p in original["parts"]]]:
        scope = scope_item(original, letter)
        for label, changed, changed_spec in mutations.mutants(
            scope, spec if letter is None else None, options=False
        ):
            count += 1
            item = copy.deepcopy(original)
            write_back(item, letter, changed)
            current[question] = item
            if spec_path is not None:
                shown = changed_spec if (letter is None and changed_spec is not None) else spec
                spec_path.write_text(yaml.safe_dump(shown, sort_keys=False), encoding="utf-8")
            try:
                check()
            except machine.CheckFailure:
                continue
            except Exception as error:  # noqa: BLE001 - a crash is reported, never counted as caught
                crashed.append(f"{letter}: {label}: {type(error).__name__}: {error}")
                continue
            escaped.append(f"{letter}: {label}")
    assert count >= 1
    assert crashed == [] and escaped == [], (escaped, crashed[:5])


def test_the_calculator_path_is_rebuilt_from_the_params(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """q02 part c: an integrand with another coefficient is not the one the params give."""
    changed = base_machine.load(Q02)
    part = next(p for p in changed["parts"] if p["part"] == "c")
    part["calculator_path"][0]["expr"] = part["calculator_path"][0]["expr"].replace(
        "3*cos", "4*cos"
    )
    monkeypatch.setattr(machine, "load", lambda name: copy.deepcopy(changed))
    with pytest.raises(machine.CheckFailure, match="path"):
        machine.check_q02()


def test_a_changed_answer_value_fails_the_check(monkeypatch: pytest.MonkeyPatch) -> None:
    changed = base_machine.load(Q02)
    next(p for p in changed["parts"] if p["part"] == "d")["answer"]["value"] = "28.746"
    monkeypatch.setattr(machine, "load", lambda name: copy.deepcopy(changed))
    with pytest.raises(machine.CheckFailure):
        machine.check_q02()


def test_a_changed_accepted_value_or_premature_value_fails_the_check(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for field, value in (("accepted", ["5.211"]), ("premature", "5.208")):
        changed = base_machine.load(Q02)
        point = next(p for p in changed["parts"] if p["part"] == "a")["rubric"][1]
        point["rounding"][field] = value
        monkeypatch.setattr(machine, "load", lambda name, changed=changed: copy.deepcopy(changed))
        with pytest.raises(machine.CheckFailure):
            machine.check_q02()


def test_a_changed_reference_answer_fails_the_check(monkeypatch: pytest.MonkeyPatch) -> None:
    changed = base_machine.load(Q01)
    next(p for p in changed["parts"] if p["part"] == "d")["answer"]["value"] = "-1"
    monkeypatch.setattr(machine, "load", lambda name: copy.deepcopy(changed))
    with pytest.raises(machine.CheckFailure):
        machine.check_q01()
    changed = base_machine.load(Q01)
    next(p for p in changed["parts"] if p["part"] == "a")["answer"]["values"]["a2"] = "-5"
    monkeypatch.setattr(machine, "load", lambda name: copy.deepcopy(changed))
    with pytest.raises(machine.CheckFailure):
        machine.check_q01()


def test_a_task_changed_with_its_stem_fails_the_check(monkeypatch: pytest.MonkeyPatch) -> None:
    """The task phrase and bindings are constants of the check: an edit made in the record alone,
    consistently, still fails."""
    changed = base_machine.load(Q01)
    part = next(p for p in changed["parts"] if p["part"] == "b")
    part["stem"][0]["text"] = part["stem"][0]["text"].replace(
        "relative minimum", "relative maximum"
    )
    part["task"] = part["task"].replace("relative minimum", "relative maximum")
    for binding in part["bindings"]:
        binding["text"] = binding["text"].replace("relative minimum", "relative maximum")
    monkeypatch.setattr(machine, "load", lambda name: copy.deepcopy(changed))
    with pytest.raises(machine.CheckFailure, match="task"):
        machine.check_q01()
