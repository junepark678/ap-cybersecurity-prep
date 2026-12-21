from __future__ import annotations

import copy

import bc2_mcq_b11 as machine
import pytest
from bc_machine_forms import CheckFailure, load


def test_records_cover_the_two_requested_items() -> None:
    records = machine.records()
    assert set(records) == {"bc-2-mcq-b-q11", "bc-2-mcq-b-q12"}
    assert all(row["result"] == "pass" for row in records.values())


def test_q11_rejects_a_changed_stem_binding() -> None:
    item = copy.deepcopy(load("bc-2-mcq-b-q11"))
    item["bindings"][0]["text"] = item["bindings"][0]["text"].replace("<<shift>>", "4")
    with pytest.raises(CheckFailure, match="binding"):
        machine.check_q11(item)


def test_q12_rejects_a_changed_split_calculator_integrand() -> None:
    item = copy.deepcopy(load("bc-2-mcq-b-q12"))
    item["calculator_path"][1]["expr"] = "0.5*(2+2*cos(x))^2"
    with pytest.raises(CheckFailure, match="calculator path|binding"):
        machine.check_q12(item)


def test_q12_rejects_a_changed_cardioid_interval() -> None:
    item = copy.deepcopy(load("bc-2-mcq-b-q12"))
    item["calculator_path"][1]["to"] = "2*pi"
    with pytest.raises(CheckFailure, match="split common-area integral|binding"):
        machine.check_q12(item)


def test_q12_rejects_removing_the_dashed_circle_from_the_stem_binding() -> None:
    item = copy.deepcopy(load("bc-2-mcq-b-q12"))
    item["bindings"][1]["text"] = "The other boundary is a circle."
    with pytest.raises(CheckFailure, match="binding"):
        machine.check_q12(item)


def test_q12_rejects_inconsistent_partial_area_despite_correct_total() -> None:
    item = copy.deepcopy(load("bc-2-mcq-b-q12"))
    step = item["calculator_path"][1]
    step["reads"] = step["reads"].replace("2π-9√3/4", "7π/2-9√3/4")
    with pytest.raises(CheckFailure, match="cardioid contribution"):
        machine.check_q12(item)
