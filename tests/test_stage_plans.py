"""Small pinned fixtures for stage-plan proof and atomicity rules."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest
from apcy import stage_plans

ROOT = Path(__file__).resolve().parents[1]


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
    def stop(_root: Path, _dest: Path, name: str, *_validated: bool) -> None:
        if name == "sat-1":
            raise ValueError("fixture digest mismatch")
        (_dest / "plan.js").write_text("fixture", encoding="utf-8")

    monkeypatch.setattr(stage_plans, "compile_bc", stop)
    monkeypatch.setattr(stage_plans, "compile_sat", stop)
    monkeypatch.setattr(stage_plans, "validate_roots", lambda _root: None)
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


def test_complete_build_preserves_compiled_assets_and_exact_directories(tmp_path: Path) -> None:
    output = tmp_path / "plans"
    stage_plans.build(ROOT, output)
    assert {path.name for path in output.iterdir()} == {
        *(f"bc-{n}" for n in range(1, 6)),
        *(f"sat-{n}" for n in range(1, 6)),
    }
    for form in output.iterdir():
        assert (form / "plan.js").is_file()
        assert {path.name for path in form.iterdir()} == {
            "plan.js",
            "answers",
            "questions",
            "figures",
            "route-keys",
        }
        assert not any(path.is_symlink() for path in form.rglob("*"))
        for folder in ("answers", "questions", "figures", "route-keys"):
            assets = form / folder
            assert assets.is_dir()
            assert all(path.is_file() for path in assets.iterdir())
            if folder in ("answers", "questions"):
                assert len(list(assets.iterdir())) == (6 if form.name.startswith("sat-") else 4)
    assert list(tmp_path.iterdir()) == [output]


def test_sat_manifest_rejects_malformed_reviews(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    manifest_path = tmp_path / "reviews/sat/batch/manifest.json"
    manifest_path.parent.mkdir(parents=True)
    manifest_path.write_text(
        '{"schema":"apcy.sat-bank-manifest/1","reviews":[{"path":"x","sha256":"bad"}]}',
        encoding="utf-8",
    )
    monkeypatch.setattr(stage_plans.sat_blueprint, "check_root", lambda *_a, **_kw: ([], 5))
    monkeypatch.setattr(stage_plans.sat_blueprint, "load_form", lambda *_a: ({}, []))
    monkeypatch.setattr(stage_plans.sat_items, "load_form_items", lambda *_a: ({}, []))
    monkeypatch.setattr(stage_plans.sat_items, "reservations", lambda *_a: {})
    monkeypatch.setattr(stage_plans.sat_items, "check_form", lambda *_a: [])

    def write_source(
        _record: object, _items: object, _base: Path, source: Path, **_kw: object
    ) -> None:
        source.mkdir(parents=True)
        (source / "plan.json").write_bytes(b"x")

    def write_package(_source: Path, package: Path) -> None:
        package.mkdir(parents=True)
        (package / "plan.js").write_bytes(b"y")

    monkeypatch.setattr(stage_plans.sat_items, "plan_source", write_source)
    monkeypatch.setattr(stage_plans.versioned, "compile_plan", write_package)
    proof = tmp_path / "reviews/sat/sat-1/proof.sha256"
    proof.parent.mkdir(parents=True)
    proof.write_text(
        f"{sha(b'x')}  source/plan.json\n{sha(b'y')}  package/plan.js\n", encoding="utf-8"
    )
    with pytest.raises(ValueError, match="malformed review"):
        stage_plans.compile_sat(tmp_path, tmp_path / "dest", "sat-1", validated=True)
