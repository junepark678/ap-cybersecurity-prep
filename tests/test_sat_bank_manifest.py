"""Deterministic SAT bank proof parsing and drift detection."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest
from sat_bank_manifest import check_artifacts, expected_pdfs, read_proof


def test_expected_pdf_set_covers_both_sizes_and_all_module_documents() -> None:
    expected = expected_pdfs()
    assert all(
        f"pdf-{size}/booklet-{module}.pdf" in expected
        for size in ("a4", "letter")
        for module in ("r1", "r2-lower", "r2-upper", "m1", "m2-lower", "m2-upper")
    )
    assert "pdf-a4/render-check.json" in expected
    assert "pdf-letter/print-plan.json" in expected


def test_proof_requires_valid_unique_entries_and_every_expected_pdf(tmp_path: Path) -> None:
    digest = hashlib.sha256(b"x").hexdigest()
    proof = tmp_path / "proof.sha256"
    proof.write_text(f"{digest}  package/plan.js\n", encoding="utf-8")
    with pytest.raises(ValueError, match="missing expected PDF"):
        read_proof(proof)
    proof.write_text("not-a-digest  pdf-a4/booklet-r1.pdf\n", encoding="utf-8")
    with pytest.raises(ValueError, match="invalid or duplicate"):
        read_proof(proof)


def test_artifact_check_rejects_missing_and_changed_files(tmp_path: Path) -> None:
    path = tmp_path / "sat-1/package/plan.js"
    path.parent.mkdir(parents=True)
    path.write_bytes(b"current")
    digest = hashlib.sha256(b"current").hexdigest()
    check_artifacts(tmp_path / "sat-1", {"package/plan.js": digest})
    path.write_bytes(b"changed")
    with pytest.raises(ValueError, match="changed proof file"):
        check_artifacts(tmp_path / "sat-1", {"package/plan.js": digest})


def test_manifest_matches_all_accepted_sources_and_print_inventories() -> None:
    from sat_bank_manifest import main

    assert main([]) == 0


@pytest.mark.parametrize(
    "flag",
    ["full_solve", "answer_ok", "rationale_ok", "independence_ok", "accessibility_ok", "clue_ok"],
)
def test_current_review_must_pass_even_when_the_hash_matches(flag: str) -> None:
    from apcy.sat_bank_manifest import ROOT, require_accepted_review
    from apcy.yamlio import load_yaml

    review = load_yaml(ROOT / "reviews/sat/sat-2/checks.yaml")["rounds"][-1]
    hashes = {row["id"]: row["hash"] for row in review["covered_items"]}
    require_accepted_review("sat-2", review, hashes)
    review["covered_items"][0][flag] = False
    with pytest.raises(ValueError, match=flag):
        require_accepted_review("sat-2", review, hashes)


def test_unresolved_review_or_stale_item_stops_manifest() -> None:
    from apcy.sat_bank_manifest import ROOT, require_accepted_review
    from apcy.yamlio import load_yaml

    review = load_yaml(ROOT / "reviews/sat/sat-2/checks.yaml")["rounds"][-1]
    hashes = {row["id"]: row["hash"] for row in review["covered_items"]}
    review["findings"].append({"id": "missing-proof", "status": "disputed"})
    with pytest.raises(ValueError, match="missing-proof"):
        require_accepted_review("sat-2", review, hashes)
    review["findings"][0]["status"] = "fixed"
    hashes["sat-2-r1-q01"] = "0" * 64
    with pytest.raises(ValueError, match="stale item"):
        require_accepted_review("sat-2", review, hashes)
