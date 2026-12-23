"""The machine checks of the six bc-1 free-response questions, and their agreement with the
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

import bc2_frq_a01 as rice_hopper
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
A01 = "bc-1-frq-a-q01"
B02 = "bc-1-frq-b-q02"
B03 = "bc-1-frq-b-q03"
B04 = "bc-1-frq-b-q04"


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
        assert sorted(parts) == sorted(p["part"] for p in items[question]["parts"]), question
    assert sorted(len(parts) for parts in recomputed.values()) == [3, 4, 4, 4, 4, 4]


def test_the_ledger_rows_are_the_recomputed_records(recomputed: dict[str, dict[str, dict]]) -> None:
    rows = {(r["item"], r["part"]): r for r in load_yaml(LEDGER)["rows"] if "part" in r}
    assert sorted(rows) == sorted((q, p) for q, parts in recomputed.items() for p in parts)
    claims = {(A01, "b"): "positive", (Q02, "b"): "negative"}
    for question, parts in recomputed.items():
        for letter, record in parts.items():
            expected = dict(record)
            if sign := claims.get((question, letter)):
                expected["claim"] = {"kind": "sign", "sign": sign}
            assert rows[(question, letter)]["machine"] == expected, f"{question}/{letter}"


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
        assert [p["id"] for p in row["points"]] == [c["id"] for c in record["rubric"]]
        for point in row["points"]:
            assert point["reference"] is True
            assert len(point["solvers"]) == len(row["solves"])
            assert all(type(earned) is bool for earned in point["solvers"])
        assert row["item_hash"] == hashes[f"{row['item']}/{row['part']}"]
        if row["item"] == "bc-1-frq-b-q04":
            assert row["author"] == {"family": "openai", "model": "gpt-6.2-sol"}
        else:
            assert row["author"]["family"] == "claude"


def test_the_recorded_kind_follows_the_plan_check(recomputed: dict[str, dict[str, dict]]) -> None:
    items, _ = bc_items.load_form_items(ITEMS, "bc-1")
    for question, parts in recomputed.items():
        for letter, record in parts.items():
            plan = next(p for p in items[question]["parts"] if p["part"] == letter)["slot"]
            editorial = plan["check"] == "editorial"  # a statement part has no machine value
            assert record["kind"] == ("none" if editorial else plan["check"]), (
                f"{question}/{letter}"
            )
            assert record["result"] == ("n/a" if editorial else "pass")
            active = plan["calculator"]["class"] == "active"
            assert record["calc_path"] == ("pending" if active else "n/a"), f"{question}/{letter}"


def test_each_record_names_two_distinct_methods(recomputed: dict[str, dict[str, dict]]) -> None:
    for question, parts in recomputed.items():
        for letter, record in parts.items():
            if record["kind"] == "none":  # editorial: a sanity check, no machine key
                assert record["methods"] == [] and record["agreement"] is None
                continue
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
    a01 = recomputed[A01]
    # the value and its truncation differ where the fourth decimal is 1 to 9 after a 0 to 4
    for letter, rounded, truncated in (
        ("a", "106.472", "106.471"),
        ("c", "268.213", "268.212"),
        ("d", "2.728", "2.727"),
    ):
        assert (a01[letter]["rounded"], a01[letter]["truncated"]) == (rounded, truncated), letter
        assert a01[letter]["margin_ok"] is True
    assert a01["b"]["rounded"] is None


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


def test_rice_hopper_machine_records_cover_the_full_part_ids() -> None:
    prefix = rice_hopper.ID
    recomputed = rice_hopper.records()
    assert {part: row["kind"] for part, row in recomputed.items()} == {
        f"{prefix}/a": "exact",
        f"{prefix}/b": "numeric",
        f"{prefix}/c": "none",
        f"{prefix}/d": "numeric",
    }
    assert recomputed[f"{prefix}/a"]["reference"] == "125.908"
    assert recomputed[f"{prefix}/b"]["rounded"] == "144.994"
    assert recomputed[f"{prefix}/b"]["truncated"] == "144.993"
    assert recomputed[f"{prefix}/d"]["reference"] == "2.548766651655"
    assert recomputed[f"{prefix}/d"]["claim"] == {"kind": "sign", "sign": "positive"}
    assert recomputed[f"{prefix}/d"]["rounded"] is None


@pytest.mark.parametrize("letter", [None, "a", "b", "c", "d"], ids=["shared", "a", "b", "c", "d"])
def test_rice_hopper_rejects_mutated_numbers_and_roles(letter: str | None) -> None:
    original = load_yaml(rice_hopper.BASE / f"{rice_hopper.ID}.yaml")
    mutants = list(mutations.mutants(scope_item(original, letter), None, options=False))
    assert mutants
    escaped = []
    for label, changed, _ in mutants:
        item = copy.deepcopy(original)
        write_back(item, letter, changed)
        try:
            rice_hopper.check(item)
        except machine.CheckFailure:
            continue
        escaped.append(label)
    assert escaped == []


def test_rice_hopper_checks_table_data_against_the_model() -> None:
    item = load_yaml(rice_hopper.BASE / f"{rice_hopper.ID}.yaml")
    # The final rate is outside the left sum, so changing it leaves all the answer values alone.
    item["params"]["tab_r4"] = "26.729"
    table = item["stem"][1]
    table["rows"][0][-1] = r"\(26.729\)"
    table["alt"] = bc_items.table_alt(table)
    with pytest.raises(machine.CheckFailure, match="the model rounds to 26.728"):
        rice_hopper.check(item)


@pytest.mark.parametrize(
    ("letter", "field", "value", "message"),
    [
        ("b", "from", "2", "path limits"),
        ("b", "reads", "144.9944815", "calculator readout"),
        ("d", "at", "4", "path evaluation time"),
        ("d", "expr", "2+3/4*cos(x/4)", "calculator path"),
    ],
)
def test_rice_hopper_checks_the_calculator_path(
    letter: str, field: str, value: str, message: str
) -> None:
    item = load_yaml(rice_hopper.BASE / f"{rice_hopper.ID}.yaml")
    machine.part_of(item, letter)["calculator_path"][0][field] = value
    with pytest.raises(machine.CheckFailure, match=message):
        rice_hopper.check(item)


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


# -- the four questions drafted after the pilot -------------------------------------------------


def edited(question: str, change: Callable[[dict[str, Any]], None]) -> dict[str, Any]:
    """A copy of the committed question with `change` applied."""
    item = copy.deepcopy(base_machine.load(question))
    change(item)
    return item


def point(item: dict[str, Any], letter: str, ident: str) -> dict[str, Any]:
    part = next(p for p in item["parts"] if p["part"] == letter)
    return next(c for c in part["rubric"] if c["id"] == ident)


def part_record(item: dict[str, Any], letter: str) -> dict[str, Any]:
    return next(p for p in item["parts"] if p["part"] == letter)


MUTANT_ANSWERS = [
    pytest.param(
        A01, lambda i: part_record(i, "a")["answer"].update(value="106.473"), id="a-q01 a value"
    ),
    pytest.param(
        A01,
        lambda i: point(i, "a", "a2")["rounding"].update(accepted=["106.472"]),
        id="a-q01 truncated value dropped",
    ),
    pytest.param(
        A01,
        lambda i: point(i, "c", "c2")["rounding"].update(premature="268.211"),
        id="a-q01 premature value invented",
    ),
    pytest.param(
        A01,
        lambda i: part_record(i, "c")["calculator_path"][1].update(to="7.7"),
        id="a-q01 integral to a rounded root",
    ),
    pytest.param(
        A01,
        lambda i: part_record(i, "b")["answer"].update(text="Decreasing: the rate is negative"),
        id="a-q01 b the wrong direction",
    ),
    pytest.param(
        A01,
        lambda i: part_record(i, "d")["calculator_path"][0].update(
            expr="(24+18*sin(x/3)-(24+18*sin(0/3)))/x"
        ),
        id="a-q01 d quotient without the width",
    ),
    pytest.param(
        B02,
        lambda i: part_record(i, "a")["answer"].update(
            text=r"\(\frac{dy}{dx} = \frac{x - y}{3y - x}\)"
        ),
        id="b-q02 a the wrong sign",
    ),
    pytest.param(
        B02,
        lambda i: part_record(i, "a")["answer"].update(
            text=r"\(\frac{dy}{dx} = \frac{y - x}{3y + x}\)"
        ),
        id="b-q02 a the wrong denominator",
    ),
    pytest.param(
        B02, lambda i: part_record(i, "b")["answer"].update(value="11/5"), id="b-q02 b value"
    ),
    pytest.param(
        B02, lambda i: part_record(i, "c")["answer"].update(value="-6"), id="b-q02 c value"
    ),
    pytest.param(
        B02,
        lambda i: part_record(i, "d")["answer"].update(text="Concave down: it is negative"),
        id="b-q02 d the other direction",
    ),
    pytest.param(
        B03, lambda i: part_record(i, "a")["answer"].update(value="9/2"), id="b-q03 a value"
    ),
    pytest.param(
        B03,
        lambda i: part_record(i, "c")["answer"].update(text=r"\(y = \frac{12e^{x}}{1 + 3e^{x}}\)"),
        id="b-q03 c the wrong exponent",
    ),
    pytest.param(
        B03,
        lambda i: part_record(i, "c")["answer"].update(
            text=r"\(y = \frac{12e^{2x}}{1 - 3e^{2x}}\)"
        ),
        id="b-q03 c the wrong sign",
    ),
    pytest.param(
        B03,
        lambda i: part_record(i, "b")["answer"].update(text="Less than f(1): concave up"),
        id="b-q03 b the other direction",
    ),
    pytest.param(
        B03,
        lambda i: part_record(i, "d")["answer"].update(text="The limit is 3: it starts at 3"),
        id="b-q03 d the limit",
    ),
    pytest.param(
        B04,
        lambda i: part_record(i, "a")["answer"].update(
            text=r"\(f(x) = "
            r"\sum_{n=0}^{\infty} \frac{(-9)^n x^{2n}}{2n+1}\)"
        ),
        id="b-q04 a the exponent of the general term",
    ),
    pytest.param(
        B04,
        lambda i: part_record(i, "a")["answer"].update(
            text=r"\(f(x) = \sum_{n=0}^{\infty} (-9)^n x^{2n+1}\)"
        ),
        id="b-q04 a missing divisor",
    ),
    pytest.param(
        B04,
        lambda i: part_record(i, "b")["answer"].update(interval=["1", "4"]),
        id="b-q04 b interval",
    ),
    pytest.param(
        B04, lambda i: part_record(i, "c")["answer"].update(value="2"), id="b-q04 c count"
    ),
    # Text-only changes of a reference answer, with every numeric field left as it was: the text
    # is compared with the recomputed value, so each one fails the check.
    pytest.param(
        A01,
        lambda i: part_record(i, "a")["answer"].update(text="106.473 tons"),
        id="a-q01 a text value",
    ),
    pytest.param(
        A01,
        lambda i: part_record(i, "c")["answer"].update(text="268.213 tons, at time t = 7.875"),
        id="a-q01 c text time",
    ),
    pytest.param(
        B02,
        lambda i: part_record(i, "b")["answer"].update(
            text=r"\(y - 2 = 3(x - 10)\), so \(y \approx \frac{9}{5}\) at \(x = 9.9\)"
        ),
        id="b-q02 b text slope",
    ),
    pytest.param(
        B03,
        lambda i: part_record(i, "a")["answer"].update(
            text=r"\(f(1) \approx \frac{245}{64}\) (3.984375)"
        ),
        id="b-q03 a text value",
    ),
    pytest.param(
        B04,
        lambda i: part_record(i, "a")["answer"].update(
            text=r"\(f(x) = \sum_{n=1}^{\infty} \frac{(-9)^n x^{2n+1}}{2n+1}\)"
        ),
        id="b-q04 a wrong starting index",
    ),
    pytest.param(
        B04,
        lambda i: part_record(i, "b")["answer"].update(
            text=r"The interval of absolute convergence is \([1,3]\). "
            "Both endpoints converge conditionally."
        ),
        id="b-q04 b text closed absolute interval",
    ),
    pytest.param(
        B04,
        lambda i: part_record(i, "b")["answer"].update(
            text=r"The interval of absolute convergence is \((1,3)\). "
            "Only the right endpoint converges."
        ),
        id="b-q04 b text endpoint classification",
    ),
    pytest.param(
        B04,
        lambda i: part_record(i, "c")["answer"].update(
            text=r"Three terms. The next-term bounds for three and two terms are "
            r"\(\frac{1}{480}<\frac{1}{1000}<\frac{1}{2688}\)."
        ),
        id="b-q04 c text bound",
    ),
]


@pytest.mark.parametrize(("question", "change"), MUTANT_ANSWERS)
def test_a_changed_answer_or_rubric_value_fails_the_check(
    question: str, change: Callable[[dict[str, Any]], None], monkeypatch: pytest.MonkeyPatch
) -> None:
    changed = edited(question, change)
    monkeypatch.setattr(machine, "load", lambda name: copy.deepcopy(changed))
    with pytest.raises(machine.CheckFailure):
        machine.CHECKS[question]()


def test_each_check_is_registered_under_the_id_of_its_record() -> None:
    assert sorted(machine.CHECKS) == sorted([A01, Q02, Q01, B02, B03, B04])
    items, _ = bc_items.load_form_items(ITEMS, "bc-1")
    assert sorted(machine.CHECKS) == sorted(i for i in items if "-frq-" in i)


def test_a_three_part_question_has_no_part_d() -> None:
    parts = machine.records()[B04]
    assert sorted(parts) == ["a", "b", "c"]


def test_the_series_records_give_the_absolute_interval_and_minimum_term_count(
    recomputed: dict[str, dict[str, dict]],
) -> None:
    parts = recomputed[B04]
    assert parts["b"]["reference"] == "(1,3); both endpoints conditional"
    assert parts["c"]["reference"] == "3"
