"""Small pinned fixtures for stage-plan proof and atomicity rules."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest
from apcy import stage_plans


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def test_proof_accepts_exact_inventory_and_rejects_missing_extra_or_changed() -> None:
    pinned = {"bc-1/src/plan.json": sha(b"plan"), "bc-1/compiled/plan.js": sha(b"compiled")}
    stage_plans.verify_exact(pinned, dict(pinned), "bc-1")
    for actual in (
        {"bc-1/src/plan.json": pinned["bc-1/src/plan.json"]},
        {**pinned, "bc-1/compiled/extra.js": sha(b"extra")},
        {**pinned, "bc-1/compiled/plan.js": sha(b"changed")},
    ):
        with pytest.raises(ValueError):
            stage_plans.verify_exact(pinned, actual, "bc-1")


def test_read_proof_rejects_duplicate_names_and_bad_digest(tmp_path: Path) -> None:
    proof = tmp_path / "proof.sha256"
    good = f"{sha(b'x')}  source/plan.json\n"
    proof.write_text(good + good, encoding="utf-8")
    with pytest.raises(ValueError, match="duplicate"):
        stage_plans.read_proof(proof)
    proof.write_text(f"{'z' * 64}  source/plan.json\n", encoding="utf-8")
    with pytest.raises(ValueError, match="invalid"):
        stage_plans.read_proof(proof)


def test_build_failure_never_publishes_partial_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def stop(_root: Path, _dest: Path, name: str) -> None:
        if name == "sat-1":
            raise ValueError("fixture digest mismatch")
        (_dest / "plan.js").write_text("fixture", encoding="utf-8")

    monkeypatch.setattr(stage_plans, "compile_bc", stop)
    monkeypatch.setattr(stage_plans, "compile_sat", stop)
    output = tmp_path / "new-plans"
    with pytest.raises(ValueError, match="fixture digest mismatch"):
        stage_plans.build(tmp_path, output)
    assert not output.exists()
    assert list(tmp_path.iterdir()) == []


def test_output_must_be_new(tmp_path: Path) -> None:
    output = tmp_path / "existing"
    output.mkdir()
    with pytest.raises(ValueError, match="new directory"):
        stage_plans.build(tmp_path, output)
