"""Join Form 5's calculator checks, worked answers and keyed review to the draft inventory."""

from __future__ import annotations

import hashlib
import re

import assemble_bc5_checks as checks
import pytest
import yaml
from apcy.yamlio import load_yaml
from bc_draft_checks import draft_snapshot


def test_bc5_all_answers_and_original_authors_reproduce(tmp_path, monkeypatch) -> None:
    ledger = load_yaml(checks.LEDGER)
    assert len(ledger["inventory"]) == 48
    assert len(ledger["rows"]) == 65
    assert sum(len(row.get("points", [])) for row in ledger["rows"]) == 54
    assert {row["author"]["model"] for row in ledger["rows"]} == {"gpt-6-luna"}
    with pytest.raises(ValueError, match="beyond the draft stage"):
        checks.assemble(checks._records())
    draft = draft_snapshot(ledger)
    path = tmp_path / "draft.yaml"
    path.write_text(yaml.safe_dump(draft), encoding="utf-8")
    monkeypatch.setattr(checks, "LEDGER", path)
    assert checks.assemble(checks._records()) == draft


def test_bc5_all_current_responses_and_calculator_paths_are_checked() -> None:
    ledger = load_yaml(checks.LEDGER)
    assert {slot["state"] for slot in ledger["inventory"]} == {"checked"}
    assert sum(r["machine"]["calc_path"] == "verified" for r in ledger["rows"]) == 15
    missing = set()
    for row in ledger["rows"]:
        assert len(row["solves"]) == 2
        assert len({s["solver"]["model"] for s in row["solves"]}) == 2
        assert all(
            s["item_hash"] == row["item_hash"] and s["blind"] and s["agrees"] for s in row["solves"]
        )
        expected_time = "adjudicated" if row["item"] == "bc-5-mcq-a-q24" else "clear"
        assert row["screens"]["time"]["result"] == expected_time
        for point in row.get("points", []):
            assert point["reference"]
            for solve, earned in zip(row["solves"], point["solvers"], strict=True):
                if not earned:
                    assert solve["solver"]["model"] == "gpt-6.1-terra"
                    missing.add((row["item"], point["id"]))
    assert missing == {
        ("bc-5-frq-a-q01", "c2"),
        ("bc-5-frq-a-q01", "c3"),
        ("bc-5-frq-b-q01", "a2"),
        ("bc-5-frq-b-q04", "b1"),
        ("bc-5-frq-b-q04", "b2"),
    }
    assert {item for item, _ in missing} == {
        f["item"] for f in ledger["findings"] if f["kind"] == "rubric" and f["status"] == "fixed"
    }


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
    names = (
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
    )
    history = [reports / f"terra-{name}.md" for name in names]
    history.extend(reports / f"sol-{name}.md" for name in ("calculator", "distances", "endpoints"))
    for report in history:
        text = report.read_text(encoding="utf-8")
        for section in re.split(r"(?m)(?=^#{1,2} )", text):
            heading, _, body = section.partition("\n")
            match = re.search(r"(bc-5-[\w/-]+) — (PASS|REVISE|clear|revise)$", heading)
            if match:
                item, verdict = match.groups()
                # The endpoint memo also discusses a score on the unchanged series item.
                # Its independent item review remains Terra's.
                if report.name == "sol-endpoints.md" and item == "bc-5-frq-b-q04/b":
                    continue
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
    assert {event["reviewer"]["model"] for event in events} == {"gpt-6.1-terra", "gpt-6.2-sol"}
    assert {event["source_sha256"] for event in events} == {
        hashlib.sha256(yaml.safe_dump(hashes).encode()).hexdigest()
    }
    ledger = draft_snapshot(ledger)
    assert set(checks.draft_screens(ledger, hashes)) == set(hashes)
    hashes["bc-5-frq-b-q04/b"] = "0" * 64
    assert checks.draft_screens(ledger, hashes) == {}
