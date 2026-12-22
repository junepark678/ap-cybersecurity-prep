"""Join Form 5's calculator checks, worked answers and keyed review to the draft inventory."""

from __future__ import annotations

import re

import assemble_bc5_checks as checks
import pytest
import yaml
from apcy.yamlio import load_yaml
from bc_draft_checks import check_draft_reviews, draft_snapshot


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
    time_flags = {"bc-5-mcq-a-q20", "bc-5-mcq-a-q24"}
    for row in ledger["rows"]:
        assert len(row["solves"]) == 2
        assert len({s["solver"]["model"] for s in row["solves"]}) == 2
        assert all(
            s["item_hash"] == row["item_hash"] and s["blind"] and s["agrees"] for s in row["solves"]
        )
        expected_time = "adjudicated" if row["item"] in time_flags else "clear"
        assert row["screens"]["time"]["result"] == expected_time
        for point in row.get("points", []):
            assert point["reference"]
            assert point["solvers"] == [True, True]
    # The current response files do not erase earlier scoring findings.
    assert {
        f["id"] for f in ledger["findings"] if f["kind"] == "rubric" and f["status"] == "fixed"
    } == {"bc-5-F005", "bc-5-F007", "bc-5-F008", "bc-5-F010", "bc-5-F018"}


# These three parts retain Sol's rubric text. Only the later, independent
# adjudications supply the current review, even where Sol found the same result.
RUBRIC_REVIEWS = {
    "bc-5-frq-b-q01/c": ("A004", "E005", "gpt-6.3-astra"),
    "bc-5-frq-b-q01/d": ("A005", "E006", "gpt-6.1-terra"),
    "bc-5-frq-a-q01/c": ("A007", "E006", "gpt-6.1-terra"),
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
    rulings = (
        "calculator",
        "distances",
        "endpoints",
        "independent",
        "directions",
        "final",
        "precision",
        "bank5-final",
        "bank5-bound",
    )
    history.extend(reports / f"sol-{name}.md" for name in rulings)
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
    ledger = load_yaml(checks.LEDGER)
    events = {e["id"]: e for e in ledger["events"]}
    for row in ledger["rows"]:
        name = row["item"] + "/" + row.get("part", "")
        if name not in RUBRIC_REVIEWS:
            continue
        aid, eid, reviewer = RUBRIC_REVIEWS[name]
        ruling = row["adjudication"]
        event = events["bc-5-" + eid]
        assert ruling["id"] == "bc-5-" + aid and ruling["by"] == [reviewer]
        assert event["reviewer"]["model"] == reviewer and event["verdict"] == "pass"
        report = (checks.LEDGER.parents[3] / event["report"]).read_text(encoding="utf-8")
        assert reviewer in report and aid in report
        section = report.rsplit(aid, 1)[1].split("\n## ", 1)[0]
        assert "PASS" in section and ruling["supersedes_hash"] in section
        assert row["item_hash"] in section
        decisions[name] = (row["item_hash"], "pass")
    return decisions


def test_bc5_reviews_cover_each_part_at_the_reviewed_revision() -> None:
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
    assert {event["reviewer"]["model"] for event in events} == {
        "gpt-6.1-terra",
        "gpt-6.2-sol",
        "gpt-6.3-astra",
    }
    check_draft_reviews(ledger, hashes)
    assert {event["source_sha256"] for event in events[:4]} == {
        "ef636b425f5a83fd39de986ea66081019fa2236a9c596e7e9ab6977b6ce3d9dc"
    }
    ledger = draft_snapshot(ledger)
    assert set(checks.draft_screens(ledger, hashes)) == set(hashes)
    hashes["bc-5-frq-b-q04/b"] = "0" * 64
    assert checks.draft_screens(ledger, hashes) == {}
