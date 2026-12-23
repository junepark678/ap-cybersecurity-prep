"""Small pinned fixtures for stage-plan proof and atomicity rules."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest
from apcy import stage_plans

ROOT = Path(__file__).resolve().parents[1]


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def test_compiled_inventory_must_match_proof(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(stage_plans.bc_bank_manifest, "print_paths", lambda: set())
    proof = tmp_path / "bank.sha256"
    pinned = {"bc-1/src/plan.json": sha(b"plan"), "bc-1/compiled/plan.js": sha(b"compiled")}
    lines = "".join(f"{value}  {key}\n" for key, value in pinned.items())
    proof.write_text(lines)
    read = stage_plans.bc_bank_manifest.read_proof
    assert read(proof, pinned) == pinned
    for actual in (
        {"bc-1/src/plan.json": pinned["bc-1/src/plan.json"]},
        {**pinned, "bc-1/compiled/extra.js": sha(b"extra")},
        {**pinned, "bc-1/compiled/plan.js": sha(b"changed")},
    ):
        with pytest.raises(ValueError):
            read(proof, actual)
    for malformed in (lines + lines, "z" * 64 + "  plan.js\n"):
        proof.write_text(malformed)
        with pytest.raises(ValueError, match="invalid"):
            read(proof, pinned)


def test_build_failure_never_publishes_partial_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def write(_root: Path, dest: Path) -> None:
        (dest / "bc-1").mkdir()

    def stop(_root: Path, dest: Path) -> None:
        assert (dest / "bc-1").exists()
        raise ValueError("fixture digest mismatch")

    monkeypatch.setattr(stage_plans, "stage_bc", write)
    monkeypatch.setattr(stage_plans, "stage_sat", stop)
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
        bc = form.name.startswith("bc-")
        proof = (
            (ROOT / "reviews/calculus-bc/batch/bank.sha256")
            if bc
            else (ROOT / "reviews/sat" / form.name / "proof.sha256")
        )
        prefix = f"{form.name}/compiled/" if bc else "package/"
        expected = {
            name.removeprefix(prefix): digest
            for line in proof.read_text().splitlines()
            for digest, name in [line.split("  ", 1)]
            if name.startswith(prefix)
        }
        assert {
            path.relative_to(form).as_posix(): sha(path.read_bytes())
            for path in form.rglob("*")
            if path.is_file()
        } == expected
        for folder in ("answers", "questions", "figures", "route-keys"):
            assets = form / folder
            assert assets.is_dir()
            assert all(path.is_file() for path in assets.iterdir())
            if folder in ("answers", "questions"):
                assert len(list(assets.iterdir())) == (6 if form.name.startswith("sat-") else 4)
    assert list(tmp_path.iterdir()) == [output]


def test_bc_manifest_rejects_changed_pin(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    pin = tmp_path / "reviews/calculus-bc/batch/manifest.sha256"
    pin.parent.mkdir(parents=True)
    pin.write_text("0" * 64 + "  bank.json\n")
    monkeypatch.setattr(stage_plans.bc_bank_manifest, "build_manifest", lambda *a, **kw: {})
    with pytest.raises(ValueError, match="BC manifest digest"):
        stage_plans.build(tmp_path, tmp_path / "out")
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize("change", ["forms", "hash", "reviews", "malformed"])
def test_sat_manifest_rejects_drift_despite_matching_proof(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, change: str
) -> None:
    pin = tmp_path / "reviews/sat/batch/manifest.json"
    pin.parent.mkdir(parents=True)
    current = json.loads((ROOT / "reviews/sat/batch/manifest.json").read_bytes())
    stale = json.loads((ROOT / "reviews/sat/batch/manifest.json").read_bytes())
    if change == "forms":
        stale["forms"] = []
    elif change == "hash":
        stale["forms"][0]["items"][0]["item_sha256"] = "0" * 64
    else:
        row = next(r for r in stale["reviews"] if r["path"].endswith("sat-2/checks.yaml"))
        row["sha256"] = "bad" if change == "malformed" else "0" * 64
    pin.write_text(json.dumps(stale, indent=2, sort_keys=True) + "\n")
    monkeypatch.setattr(stage_plans, "stage_bc", lambda *a: None)
    monkeypatch.setattr(stage_plans.sat_blueprint, "check_root", lambda *a, **kw: ([], 5))
    monkeypatch.setattr(stage_plans.sat_bank_manifest, "build_manifest", lambda *a, **kw: current)
    with pytest.raises(ValueError, match="SAT manifest differs"):
        stage_plans.build(tmp_path, tmp_path / "out")
    assert not (tmp_path / "out").exists()
    assert not list(tmp_path.glob(".stage-plans-*"))
