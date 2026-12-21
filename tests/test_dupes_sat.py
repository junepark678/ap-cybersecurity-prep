"""`apcy dupes` over the SAT item records: a student-produced response has no options, a passage is
part of the context, and a figure's alt text is read."""

from __future__ import annotations

import copy
import shutil
from pathlib import Path

import yaml
from apcy.dupes import registry_entries
from apcy.dupes.bank import load_bank
from apcy.dupes.checks import FAIL_AT, REPORT_AT, compare
from apcy.dupes.normalize import registry_masks

ITEMS = Path("items/sat")
REGISTRY = Path("registry/scenarios.yaml")


def bank(root: Path = ITEMS):
    entries, _ = registry_entries(REGISTRY)
    return load_bank([root], [], registry_masks(entries), skip_fixtures=False)


def drafted_records() -> dict[str, dict]:
    """Every drafted record under items/sat, read straight from its file."""
    found = {}
    for path in sorted(ITEMS.glob("*/*.yaml")):
        record = yaml.safe_load(path.read_text(encoding="utf-8"))
        found[record["id"]] = record
    return found


def test_every_drafted_record_is_a_unit_including_the_student_produced_responses() -> None:
    loaded = bank()
    assert loaded.errors == []
    drafted = drafted_records()
    assert len(drafted) >= 26  # the nine pilot records and the 17 of module m1 of sat-1
    # The same ids, each once: a loader that drops a record or doubles one fails here.
    assert sorted(u.id for u in loaded.units) == sorted(drafted)
    spr = {name for name, record in drafted.items() if record["slot"]["format"] == "spr"}
    assert {"sat-1-m1-q06", "sat-1-m1-q09", "sat-1-m1-q05", "sat-1-m1-q18"} <= spr
    assert {u.id for u in loaded.units if not u.options} == spr


def test_the_passage_the_table_and_the_figure_text_are_context() -> None:
    units = {u.id: u for u in bank().units}
    assert "songbook" in " ".join(units["sat-1-r1-q08"].context)
    assert "lupine" in " ".join(units["sat-1-r1-q12"].context)
    assert "marlowe" in " ".join(units["sat-1-r1-q25"].context)
    assert "students" in " ".join(units["sat-1-m1-q14"].context)


def test_the_committed_pilot_has_no_reported_pair() -> None:
    assert compare(bank().units, REPORT_AT, FAIL_AT, False) == []


def test_a_copied_record_with_a_new_id_is_reported(tmp_path: Path) -> None:
    shutil.copytree(ITEMS, tmp_path / "sat")
    source = tmp_path / "sat" / "sat-1" / "sat-1-m1-q06.yaml"
    record = yaml.safe_load(source.read_text(encoding="utf-8"))
    twin = copy.deepcopy(record)
    twin["id"] = "sat-1-m1-q99"
    (source.parent / "sat-1-m1-q99.yaml").write_text(yaml.safe_dump(twin), encoding="utf-8")
    found = compare(bank(tmp_path / "sat").units, REPORT_AT, FAIL_AT, False)
    assert any({f.a.id, f.b.id} == {"sat-1-m1-q06", "sat-1-m1-q99"} for f in found)
