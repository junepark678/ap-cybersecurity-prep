"""Join Form 5's calculator checks, worked answers and keyed review to the draft inventory."""

from __future__ import annotations

import hashlib
import re

import assemble_bc5_checks as checks
import yaml
from apcy.yamlio import load_yaml


def test_bc5_all_answers_and_original_authors_reproduce() -> None:
    ledger = load_yaml(checks.LEDGER)
    assert len(ledger["inventory"]) == 48
    assert len(ledger["rows"]) == 65
    assert sum(len(row.get("points", [])) for row in ledger["rows"]) == 54
    assert {row["author"]["model"] for row in ledger["rows"]} == {"gpt-6-luna"}
    assert checks.assemble(checks._records()) == ledger


def _current_reviews() -> dict[str, tuple[str, str]]:
    """Apply the independent reports in review order, keeping the last ruling per ID."""
    reports = checks.LEDGER.parent / "editorial"
    decisions = {}
    # The first complete MCQ A recheck used one bullet per decision.
    for item, digest, verdict in re.findall(
        r"^- \*\*(bc-5-mcq-a-q\d+) — ([a-f0-9]{64}) — (PASS|REVISE)\.",
        (reports / "terra-a3.md").read_text(encoding="utf-8"),
        re.MULTILINE,
    ):
        decisions[item] = (digest, verdict.lower())
    assert len(decisions) == 29
    # Later reports give the ID and disposition on a heading and the hash in its body.
    for name in (
        "b2",
        "frq3",
        "mcq4",
        "mcq5",
        "final",
        "last",
        "kiln",
        "context",
        "pigment",
        "derivative",
    ):
        text = (reports / f"terra-{name}.md").read_text(encoding="utf-8")
        for section in re.split(r"(?m)(?=^#{1,2} )", text):
            heading, _, body = section.partition("\n")
            match = re.search(r"(bc-5-[\w/-]+) — (PASS|REVISE|clear|revise)$", heading)
            if match:
                item, verdict = match.groups()
                digest = re.search(r"\b[a-f0-9]{64}\b", body)
                assert digest, item
                decisions[item] = (digest.group(), verdict.lower())
    return decisions


def test_bc5_current_reviews_cover_each_part_and_the_same_inventory() -> None:
    ledger = load_yaml(checks.LEDGER)
    hashes = {
        row["item"] + ("/" + row["part"] if "part" in row else ""): row["item_hash"]
        for row in ledger["rows"]
    }
    decisions = _current_reviews()
    assert decisions.keys() == hashes.keys()
    for item, current in hashes.items():
        digest, verdict = decisions[item]
        assert digest == current, item
        assert verdict in {"pass", "clear"}, item
    events = [event for event in ledger["events"] if event["phase"] == "draft"]
    assert {event["author"]["model"] for event in events} == {
        row["author"]["model"] for row in ledger["rows"]
    }
    assert {event["reviewer"]["model"] for event in events} == {"gpt-6.1-terra"}
    assert {event["source_sha256"] for event in events} == {
        hashlib.sha256(yaml.safe_dump(hashes).encode()).hexdigest()
    }
    assert set(checks.draft_screens(ledger, hashes)) == set(hashes)
    hashes["bc-5-frq-b-q04/b"] = "0" * 64
    assert checks.draft_screens(ledger, hashes) == {}
