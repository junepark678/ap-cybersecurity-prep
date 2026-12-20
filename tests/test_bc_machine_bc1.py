"""The machine checks of the eight bc-1 pilot items, and their agreement with the ledger.

`tests/bc_machine_bc1.py` recomputes every key by two distinct methods. These tests run it, hold the
records it returns equal to the committed ledger rows, and run the numerical helpers against values
known in closed form, so a helper that drifts cannot make two methods agree on a wrong number.
"""

from __future__ import annotations

import copy
import math
import re
from collections.abc import Callable
from pathlib import Path

import bc_machine_bc1 as machine
import bc_machine_lib as lib
import pytest
from apcy import bc_items
from apcy.yamlio import load_yaml

LEDGER = Path("reviews/calculus-bc/bc-1/checks.yaml")
ITEMS = Path("items/calculus-bc")


@pytest.fixture(scope="module")
def recomputed() -> dict[str, dict]:
    return machine.records()


def test_every_pilot_item_has_a_machine_record(recomputed: dict[str, dict]) -> None:
    items, problems = bc_items.load_form_items(ITEMS, "bc-1")
    assert problems == []
    assert sorted(recomputed) == sorted(items) == sorted(machine.CHECKS)


def test_the_ledger_rows_are_the_recomputed_records(recomputed: dict[str, dict]) -> None:
    rows = {row["item"]: row for row in load_yaml(LEDGER)["rows"]}
    assert sorted(rows) == sorted(recomputed)
    for item, record in recomputed.items():
        assert rows[item]["machine"] == record, item


def test_the_recorded_kind_follows_the_slot_check(recomputed: dict[str, dict]) -> None:
    items, _ = bc_items.load_form_items(ITEMS, "bc-1")
    for item, record in recomputed.items():
        check = items[item]["slot"]["check"]
        assert record["kind"] == ("none" if check == "editorial" else check), item
        assert record["result"] == ("n/a" if check == "editorial" else "pass"), item
        active = items[item]["slot"]["calculator"]["class"] == "active"
        assert record["calc_path"] == ("pending" if active else "n/a"), item


def test_each_record_names_two_distinct_methods_unless_editorial(
    recomputed: dict[str, dict],
) -> None:
    for item, record in recomputed.items():
        if record["kind"] == "none":
            assert record["methods"] == [], item
        else:
            assert len(set(record["methods"])) == 2, item
            assert all(len(name) <= 60 for name in record["methods"])


def test_the_numeric_records_carry_their_rounding(recomputed: dict[str, dict]) -> None:
    nine = recomputed["bc-1-mcq-b-q09"]
    eleven = recomputed["bc-1-mcq-b-q11"]
    assert (nine["rounded"], nine["truncated"]) == ("232.802", "232.802")
    assert (eleven["rounded"], eleven["truncated"]) == ("26.263", "26.262")
    assert nine["margin_ok"] is eleven["margin_ok"] is True
    for record in (nine, eleven):
        assert len(record["reference"].replace(".", "").lstrip("-0")) >= 10
        assert float(record["agreement"]) <= 1e-9


def test_a_wrong_key_makes_the_check_fail(monkeypatch: pytest.MonkeyPatch) -> None:
    original = machine.load

    def wrong(item: str) -> dict:
        data = original(item)
        if item == "bc-1-mcq-a-q23":
            data["options"] = {**data["options"], "A": "\\(8\\)", "B": "\\(7\\)"}
        return data

    monkeypatch.setattr(machine, "load", wrong)
    with pytest.raises(machine.CheckFailure):
        machine.check_q23()


def test_a_figure_that_disagrees_with_the_options_makes_the_slope_check_fail(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = machine.load

    def wrong(item: str) -> dict:
        data = original(item)
        if item == "bc-1-mcq-a-q07":
            data["options"] = {**data["options"], "B": "\\(\\frac{dy}{dx} = x(y + 1)\\)"}
        return data

    monkeypatch.setattr(machine, "load", wrong)
    with pytest.raises(machine.CheckFailure):
        machine.check_q07()


# -- decision D3: the checks read the record's params and the stem and figure they came from ------


def mutate(monkeypatch: pytest.MonkeyPatch, item_id: str, change: Callable[[dict], None]) -> None:
    """Make `machine.load` return the item with `change` applied to a copy of its record."""
    original = machine.load

    def mutated(item: str) -> dict:
        data = copy.deepcopy(original(item))
        if item == item_id:
            change(data)
        return data

    monkeypatch.setattr(machine, "load", mutated)


def test_a_stem_coefficient_changed_alone_fails_the_machine_check(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """q18: the stem's 2x + 1 becomes 8x + 1 and nothing else changes. Not the hash pin: the check
    itself, which rebuilds the series from the params and finds a stem number that is no param."""

    def change(data: dict) -> None:
        text = data["stem"][0]["text"]
        assert "(2x + 1)^n" in text
        data["stem"][0]["text"] = text.replace("(2x + 1)^n", "(8x + 1)^n")

    mutate(monkeypatch, "bc-1-mcq-a-q18", change)
    with pytest.raises(machine.CheckFailure, match="8 is written in the stem and is no param"):
        machine.check_q18()


def test_a_param_changed_alone_fails_the_machine_check(monkeypatch: pytest.MonkeyPatch) -> None:
    mutate(monkeypatch, "bc-1-mcq-a-q18", lambda data: data["params"].update(coefficient=8))
    with pytest.raises(machine.CheckFailure, match="no param|written in neither"):
        machine.check_q18()


def test_a_stem_and_param_changed_together_fail_on_the_options(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The stem and the params agree on 8x + 1, so the numbers are consistent; the recomputed
    interval has end points that the options do not show."""

    def change(data: dict) -> None:
        data["params"]["coefficient"] = 8
        data["stem"][0]["text"] = data["stem"][0]["text"].replace("(2x + 1)^n", "(8x + 1)^n")

    mutate(monkeypatch, "bc-1-mcq-a-q18", change)
    with pytest.raises(machine.CheckFailure):
        machine.check_q18()


def test_a_figure_function_that_differs_from_the_params_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = machine.spec_of

    def other(item: dict) -> dict:
        spec = copy.deepcopy(original(item))
        if item["id"] == "bc-1-mcq-a-q05":
            spec["curves"][0]["expr"] = "-x*(x-3)*(x-5)^2/12"
        return spec

    monkeypatch.setattr(machine, "spec_of", other)
    with pytest.raises(machine.CheckFailure):
        machine.check_q05()


def first_number_replaced(data: dict) -> None:
    """Replace the first number of the first paragraph (an interval end, a speed) by 99."""
    block = next(b for b in data["stem"] if b["type"] == "paragraph")
    block["text"] = re.sub(r"(?<![\w.])\d+(\.\d+)?", "99", block["text"], count=1)


@pytest.mark.parametrize(
    ("item_id", "check"),
    [
        ("bc-1-mcq-a-q05", "check_q05"),
        ("bc-1-mcq-a-q10", "check_q10"),
        ("bc-1-mcq-a-q18", "check_q18"),
        ("bc-1-mcq-a-q23", "check_q23"),
        ("bc-1-mcq-b-q04", "check_b_q04"),
        ("bc-1-mcq-b-q09", "check_b_q09"),
        ("bc-1-mcq-b-q11", "check_b_q11"),
    ],
)
def test_every_check_fails_when_a_stem_number_is_changed(
    monkeypatch: pytest.MonkeyPatch, item_id: str, check: str
) -> None:
    mutate(monkeypatch, item_id, first_number_replaced)
    with pytest.raises(machine.CheckFailure):
        getattr(machine, check)()


def test_q07_fails_when_the_figure_field_is_not_the_param(monkeypatch: pytest.MonkeyPatch) -> None:
    original = machine.spec_of

    def other(item: dict) -> dict:
        spec = copy.deepcopy(original(item))
        spec["field"]["expr"] = "x*(y-3)"
        return spec

    monkeypatch.setattr(machine, "spec_of", other)
    with pytest.raises(machine.CheckFailure):
        machine.check_q07()


def test_the_calculator_path_is_rebuilt_from_the_params(monkeypatch: pytest.MonkeyPatch) -> None:
    """b-q11: a typed integrand with another amplitude is not the one the params give."""

    def change(data: dict) -> None:
        data["calculator_path"][1]["expr"] = "(2+4*cos(x))^2"

    mutate(monkeypatch, "bc-1-mcq-b-q11", change)
    with pytest.raises(machine.CheckFailure, match="calculator path"):
        machine.check_b_q11()


def test_the_script_prints_the_ledger_records(capsys: pytest.CaptureFixture[str]) -> None:
    assert machine.main() == 0
    out = capsys.readouterr().out
    assert "bc-1-mcq-b-q09:" in out and "232.802" in out


# -- the numerical helpers against closed forms ----------------------------------------------------


def test_the_two_integrators_agree_with_closed_forms() -> None:
    for rule in (lib.gauss_kronrod, lib.romberg):
        assert rule(math.sin, 0.0, math.pi) == pytest.approx(2.0, abs=1e-12)
        assert rule(math.exp, 0.0, 1.0) == pytest.approx(math.e - 1, abs=1e-12)
        assert rule(lambda x: x**3, -1.0, 2.0) == pytest.approx(15 / 4, abs=1e-12)
        assert rule(lambda x: 1 / (1 + x * x), 0.0, 1.0) == pytest.approx(math.pi / 4, abs=1e-12)


def test_the_root_finders_agree() -> None:
    def f(x: float) -> float:
        return x * x - 2

    assert lib.bisect(f, 0.0, 2.0) == pytest.approx(math.sqrt(2), abs=1e-14)
    assert lib.newton(f, lambda x: 2 * x, 1.0) == pytest.approx(math.sqrt(2), abs=1e-14)
    with pytest.raises(ValueError):
        lib.bisect(f, 2.0, 3.0)


def test_the_richardson_derivative() -> None:
    assert lib.derivative(math.sin, 1.0) == pytest.approx(math.cos(1.0), abs=1e-9)


def test_rounding_helpers() -> None:
    assert lib.rounded_text(2.6185) == "2.619"  # half away from zero
    assert lib.rounded_text(-2.6185) == "-2.619"
    assert lib.truncated_text(2.6189) == "2.618"
    assert lib.truncated_text(-2.6189) == "-2.618"
    assert lib.rounds_stably(26.26265778819) is True
    assert lib.rounds_stably(2.6185) is False  # 1000 x value is a multiple of 0.5
    assert lib.agreement_text(0.0) == "0"
    assert lib.relative_gap(200.0, 200.0000001) == pytest.approx(5e-10, rel=1e-3)


def test_the_premature_rounding_rule_rejects_a_value_near_a_distractor() -> None:
    assert machine.premature_rounding_ok(10.0, [20.0, 3.0], 10.1)
    assert not machine.premature_rounding_ok(10.0, [11.0, 3.0], 10.8)
