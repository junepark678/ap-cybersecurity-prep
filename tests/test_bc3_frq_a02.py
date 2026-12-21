from __future__ import annotations

import bc3_frq_a02 as machine
import pytest
from bc_machine_forms import CheckFailure, load
from bc_machine_frq import part_of


def test_vectors_recompute_all_four_part_records() -> None:
    rows = machine.records()
    assert set(rows) == {f"{machine.ID}/{letter}" for letter in "abcd"}
    assert rows[f"{machine.ID}/a"]["rounded"] == "2.236"
    assert rows[f"{machine.ID}/b"]["rounded"] == "4.647"
    assert rows[f"{machine.ID}/b"]["truncated"] == "4.646"
    assert rows[f"{machine.ID}/c"]["kind"] == "none"
    assert rows[f"{machine.ID}/d"]["rounded"] == "1.789"
    assert all(rows[f"{machine.ID}/{letter}"]["result"] == "pass" for letter in "abd")


@pytest.mark.parametrize(
    ("part", "field", "value", "problem"),
    [
        ("a", "at", "2", "calculator evaluation time|binding"),
        ("b", "to", "1", "calculator integration limits|binding"),
        ("d", "op", "evaluate", "the step is evaluate"),
        ("d", "reads", "Instantaneous rate of change of speed is 2.", "calculator readout"),
    ],
)
def test_machine_rejects_incorrect_calculator_steps(
    part: str, field: str, value: str, problem: str
) -> None:
    item = load(machine.ID)
    part_of(item, part)["calculator_path"][0][field] = value
    with pytest.raises(CheckFailure, match=problem):
        machine.check(item)
