"""The SAT authoring guide is read first by every drafter and reviewer, so it must not hold what a
blind solve (#370) is blind to: the key of a drafted item, a table of them or the order of a
module's keys. Keys live in the item records and the ledger only."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

GUIDE = Path("docs/drafting/sat-authoring.md")
ITEMS = Path("items/sat")


def records() -> dict[str, dict]:
    found = {}
    for path in sorted(ITEMS.glob("*/*.yaml")):
        record = yaml.safe_load(path.read_text(encoding="utf-8"))
        found[record["id"]] = record
    return found


def cells(line: str) -> list[str]:
    return [c.strip().strip("`") for c in line.strip().strip("|").split("|")]


def test_the_guide_has_no_key_column() -> None:
    for line in GUIDE.read_text(encoding="utf-8").splitlines():
        if line.lstrip().startswith("|"):
            assert "key" not in [c.lower() for c in cells(line)], line


def test_the_guide_does_not_pair_an_item_with_its_key() -> None:
    """No line that names a drafted item holds that item's key as a whole table cell."""
    lines = GUIDE.read_text(encoding="utf-8").splitlines()
    for name, record in records().items():
        short = name.removeprefix("sat-1-")
        key = record["key"]
        keys = [key] if isinstance(key, str) else [str(k) for k in key]
        for line in lines:
            if name in line or f"`{short}`" in line:
                assert not set(keys) & set(cells(line)[1:]), (name, line)


def test_the_guide_gives_no_order_of_keys() -> None:
    text = GUIDE.read_text(encoding="utf-8")
    assert not re.search(r"(?:\b[A-D]\b[ ,]+){6,}", text), "a run of answer letters"


def test_the_guide_does_not_state_a_student_produced_key() -> None:
    text = GUIDE.read_text(encoding="utf-8")
    for name, record in records().items():
        if record["slot"]["format"] != "spr":
            continue
        for value in map(str, record["key"]):
            if "." in value or len(value) > 2:  # a short integer is too common a number to test
                assert not re.search(rf"(?<![\d.]){re.escape(value)}(?![\d])", text), (name, value)
