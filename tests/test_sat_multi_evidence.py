from __future__ import annotations

import shutil
from pathlib import Path

import pytest
import yaml
from apcy.sat_solves import SolveError, SolveModule
from sat_form_checks import ledger
from sat_multi_evidence import imported_module

ROOT = Path(__file__).resolve().parents[1]
TIMED = ROOT / "reviews/sat/sat-2/timed"


@pytest.fixture
def evidence(tmp_path: Path) -> tuple[Path, Path]:
    reviews = tmp_path / "reviews/sat/sat-2"
    reviews.mkdir(parents=True)
    (reviews / "drafts.yaml").write_text(yaml.safe_dump(ledger("sat-2"), sort_keys=False))
    return reviews, TIMED


@pytest.mark.parametrize("module_id", ["r1", "m1", "r2-lower", "m2-lower"])
def test_imports_current_two_seal_pair(evidence: tuple[Path, Path], module_id: str) -> None:
    reviews, timed = evidence
    result = imported_module("sat-2", module_id, reviews=reviews, timed=timed)
    source = SolveModule.load("sat-2", module_id, reviews=reviews.parent)
    assert result["form"] == "sat-2"
    assert result["module"] == module_id
    assert result["source_sha256"] == source.source_sha256
    assert {seal["solver"]["line"] for seal in result["seals"]} == {"gpt-astra", "gpt-terra"}
    assert len(result["rows"]) == len(source.questions)


def test_rejects_tampered_seal(evidence: tuple[Path, Path], tmp_path: Path) -> None:
    reviews, timed = evidence
    source = SolveModule.load("sat-2", "m1", reviews=reviews.parent)
    changed = tmp_path / "mutated-timed"
    shutil.copytree(timed, changed)
    target = changed / "m1" / source.source_sha256 / "gpt-astra" / "answers.yaml"
    target.write_bytes(target.read_bytes() + b" ")
    with pytest.raises(SolveError):
        imported_module("sat-2", "m1", reviews=reviews, timed=changed)
    assert (timed / "m1" / source.source_sha256 / "gpt-astra" / "answers.yaml").is_file()


def test_rejects_incomplete_pair(evidence: tuple[Path, Path], tmp_path: Path) -> None:
    reviews, timed = evidence
    source = SolveModule.load("sat-2", "r1", reviews=reviews.parent)
    changed = tmp_path / "incomplete-timed"
    shutil.copytree(timed, changed)
    (changed / "r1" / source.source_sha256 / "gpt-terra" / "seal.json").unlink()
    with pytest.raises(SolveError, match="astra and terra"):
        imported_module("sat-2", "r1", reviews=reviews, timed=changed)


