"""Release inventory invariants and stale-manifest detection for Calculus BC."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
from bc_bank_manifest import ROOT, build_manifest, main


def test_manifest_pins_bank_counts_and_representative_slot() -> None:
    manifest = build_manifest()
    assert manifest["counts"] == {
        "forms": 5,
        "mcq": 210,
        "frq": 30,
        "frq_parts": 112,
        "study_strands": 74,
    }
    assert len(manifest["authoritative_blueprint"]) == 8
    assert manifest["reproducible_derived_files"] == []
    bc1 = next(form for form in manifest["forms"] if form["id"] == "bc-1")
    q1 = next(item for item in bc1["items"] if item["id"] == "bc-1-mcq-a-q01")
    assert q1["slot"] == {
        "number": 1,
        "skill": "1.E-1.F",
        "response_format": "choice-4",
    }
    frq = next(item for item in bc1["items"] if item["id"] == "bc-1-frq-a-q01")
    assert [part["id"] for part in frq["parts"]] == [
        f"bc-1-frq-a-q01/{letter}" for letter in "abcd"
    ]
    assert all(len(part["content_sha256"]) == 64 for part in frq["parts"])


def test_check_reports_source_drift(tmp_path: Path) -> None:
    for directory in (
        "blueprints/calculus-bc",
        "items/calculus-bc",
        "reviews/calculus-bc",
        "study-bc",
    ):
        shutil.copytree(ROOT / directory, tmp_path / directory)
    original = build_manifest(tmp_path)
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(
        json.dumps(original, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    source = tmp_path / "study-bc/guides/unit-1.md"
    source.write_text(source.read_text(encoding="utf-8") + "\nDrift.\n", encoding="utf-8")
    assert main(["--root", str(tmp_path), "--check", str(manifest_path)]) == 1


def test_cli_check_rejects_nonmatching_json(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "manifest.json"
    path.write_text("{}\n", encoding="utf-8")
    assert main(["--check", str(path)]) == 1
    assert "manifest differs" in capsys.readouterr().err
