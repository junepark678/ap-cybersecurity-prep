"""Check the #21 rulings against the certified inputs, including open control states."""

import math
import re
from pathlib import Path

import yaml

UI = Path(__file__).resolve().parents[1] / "specs/ui"
OPEN = {"unknown", "unverified"}


def _unknowns(filename: str) -> str:
    text = (UI / filename).read_text(encoding="utf-8")
    section = re.search(r"^## (?:\d+\. )?Unknowns\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    assert section, f"Missing Unknowns section in {filename}"
    return section[1]


def _owners(markdown: str) -> dict[str, str]:
    decisions = set()
    owners = {}
    for row in markdown.splitlines():
        if not re.match(r"^\|\s*DEC-", row):
            continue
        decision, ids, ruling, reason = (cell.strip() for cell in row.strip("|").split("|"))
        assert re.fullmatch(r"DEC-\d{2,}", decision) and decision not in decisions, decision
        assert ruling and reason, decision
        decisions.add(decision)
        for item in ids.split(","):
            identifier = item.strip()
            assert identifier not in owners, f"{identifier} in {owners[identifier]} and {decision}"
            owners[identifier] = decision
    return owners


def _records() -> dict[str, dict]:
    return {
        record["id"]: record
        for filename in ("requirements-shell.yaml", "requirements-flow.yaml")
        for record in yaml.safe_load((UI / filename).read_text(encoding="utf-8"))["requirements"]
    }


def test_ui_decisions_cover_each_open_id_once() -> None:
    # Both shell tables list IDs in column one. The ring cited between them is a
    # measured cross-reference. Flow's bullets can contain several IDs per line.
    shell = _unknowns("shell-and-section-1.md")
    flow = _unknowns("flow-tools-section-2.md")
    expected = set(re.findall(r"^\|\s*(UI-[A-Z]+-\d+)\s*\|", shell, re.M))
    expected.update(re.findall(r"\bUI-[A-Z]+-\d+\b", flow))

    records = _records()
    for identifier, record in records.items():
        if record["basis"] in OPEN or any(
            state.get("basis") in OPEN for state in record.get("states", [])
        ):
            expected.add(identifier)

    assert expected <= records.keys()
    assert len(expected) == 120
    assert set(_owners((UI / "decisions.md").read_text(encoding="utf-8"))) == expected


def test_ui_decision_values_only_fill_gaps() -> None:
    records = _records()
    markdown = (UI / "decisions.md").read_text(encoding="utf-8")
    owners = _owners(markdown)

    # Match the fences read by app/e2e/support/requirements.ts. Supplement
    # missing values only, even for measured controls with open states.
    fences = re.findall(r"^~~~yaml requirements[ \t]*\n(.*?)^~~~[ \t]*$", markdown, re.M | re.S)
    supplied = set()
    for fence in fences:
        for entry in yaml.safe_load(fence):
            identifier = entry["id"]
            assert identifier not in supplied, identifier
            supplied.add(identifier)
            assert entry["decision"] == owners[identifier]
            assert records[identifier]["basis"] in OPEN and "value" not in records[identifier]
            assert entry["property"]
            value = entry["value"]
            if isinstance(value, str):
                assert value.strip()
            else:
                assert type(value) in (int, float) and type(entry["tolerance"]) in (int, float)
                assert math.isfinite(value) and 0 <= entry["tolerance"] < math.inf
    assert supplied
