"""Join Form 3's calculator checks, worked answers and keyed review to the draft inventory."""

from __future__ import annotations

import assemble_bc3_checks as checks
import pytest
import yaml
from apcy.yamlio import load_yaml
from bc_draft_checks import check_draft_reviews, draft_snapshot


def test_bc3_all_answers_and_original_authors_reproduce(tmp_path, monkeypatch) -> None:
    ledger = load_yaml(checks.LEDGER)
    assert len(ledger["inventory"]) == 48
    assert len(ledger["rows"]) == 64
    assert sum(len(row.get("points", [])) for row in ledger["rows"]) == 54
    assert {row["item"] for row in ledger["rows"] if row["author"]["model"] == "gpt-6.2-sol"} == {
        f"bc-3-mcq-a-q{i:02d}" for i in range(5, 9)
    }
    with pytest.raises(ValueError, match="beyond the draft stage"):
        checks.assemble(checks._records())
    draft = draft_snapshot(ledger)
    path = tmp_path / "draft.yaml"
    path.write_text(yaml.safe_dump(draft), encoding="utf-8")
    monkeypatch.setattr(checks, "LEDGER", path)
    assert checks.assemble(checks._records()) == draft


def test_bc3_all_current_responses_and_calculator_paths_are_checked() -> None:
    ledger = load_yaml(checks.LEDGER)
    assert {slot["state"] for slot in ledger["inventory"]} == {"checked"}
    assert sum(r["machine"]["calc_path"] == "verified" for r in ledger["rows"]) == 16
    for row in ledger["rows"]:
        assert len(row["solves"]) == 2
        assert len({s["solver"]["model"] for s in row["solves"]}) == 2
        assert all(
            s["item_hash"] == row["item_hash"] and s["blind"] and s["agrees"] for s in row["solves"]
        )
        assert row["screens"]["time"]["result"] == "clear"
        assert all(point["solvers"] == [True, True] for point in row.get("points", []))


def test_bc3_reviews_cover_each_part_at_the_reviewed_revision() -> None:
    ledger = load_yaml(checks.LEDGER)
    hashes = {
        row["item"] + ("/" + row["part"] if "part" in row else ""): row["item_hash"]
        for row in ledger["rows"]
    }
    reports = (checks.LEDGER.parent / "editorial").glob("*.md")
    evidence = "\n".join(report.read_text(encoding="utf-8") for report in reports)
    assert all(digest in evidence for digest in hashes.values())
    events = [event for event in ledger["events"] if event["phase"] == "draft"]
    assert {event["author"]["model"] for event in events} == {
        row["author"]["model"] for row in ledger["rows"]
    }
    assert {event["reviewer"]["model"] for event in events} == {
        "gpt-6.1-terra",
        "gpt-6.3-astra",
    }
    check_draft_reviews(ledger, hashes)
    assert {event["source_sha256"] for event in events[:2]} == {
        "3646b02a89b5981e8b61b6a0cecd77118c3bc7cc3b14246095e41da715b1c71f"
    }
    ledger = draft_snapshot(ledger)
    assert set(checks.draft_screens(ledger, hashes)) == set(hashes)
    hashes["bc-3-frq-b-q04/c"] = "0" * 64
    assert checks.draft_screens(ledger, hashes) == {}


def test_bc3_displacement_retains_the_dissent_and_independent_revision_review() -> None:
    ledger = load_yaml(checks.LEDGER)
    row = next(
        r
        for r in ledger["rows"]
        if r["item"] == "bc-3-frq-a-q01" and r.get("part") == "b"
    )
    ruling = row["adjudication"]
    assert ruling["outcome"] == "item-revised"
    assert ruling["superseded_dissenting_lines"] == ["gpt-terra"]
    assert ruling["supersedes_hash"] == (
        "096a5b3f0a9ee6638048f2fb8f3849db66590850c8eca3daeffffd78e27452ca"
    )
    # Luna and Sol authored the motion problem. Terra supplied the dissent.
    assert ruling["by"] == ["gpt-6.3-astra"]
    event = next(
        e for e in ledger["events"] if str(e.get("report")).endswith("/astra-bank3-displacement.md")
    )
    assert event["reviewer"]["model"] in ruling["by"] and event["verdict"] == "pass"
    report = (checks.LEDGER.parent / "editorial/astra-bank3-displacement.md").read_text()
    assert ruling["id"] == "bc-3-A005"
    for value in ("bc-3-frq-a-q01/b", "A005", ruling["supersedes_hash"], row["item_hash"]):
        assert value in report
