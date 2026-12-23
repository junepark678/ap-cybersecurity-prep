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
