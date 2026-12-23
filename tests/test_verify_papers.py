"""Focused inventory tests for the offline paper verifier."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import verify_papers


def make_plan(tmp_path: Path, ids: list[str] | None = None) -> Path:
    form = tmp_path / "sat-1"
    size_dir = form / "pdf-a4"
    size_dir.mkdir(parents=True)
    questions = ids or ["sat-1-r1-q01", "sat-1-r1-q02"]
    (size_dir / "print-plan.json").write_text(
        json.dumps(
            {"plan": {"modules": [{"id": "r1", "items": [{"id": item} for item in questions]}]}}
        ),
        encoding="utf-8",
    )
    return form


def patch_small_sat(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(verify_papers, "SAT_MODULES", ("r1",))
    monkeypatch.setitem(verify_papers.MODULE_COUNTS, "r1", 2)


def test_verify_plan_accepts_expected_sheet_and_booklet(tmp_path, monkeypatch):
    patch_small_sat(monkeypatch)
    form = make_plan(tmp_path)
    texts = {
        "sheet-r1.pdf": ["Answer sheet sat-1 / r1\nsat-1-r1-q01\nsat-1-r1-q02"],
        "booklet-r1.pdf": ["sat-1-r1-q01\nsat-1-r1-q02"],
    }
    monkeypatch.setattr(verify_papers, "pdf_pages", lambda path: texts[path.name])

    count, report = verify_papers.verify_plan(form, "pdf-a4", "sat")

    assert count == 1
    assert "2 questions" in report[0]
    assert "densest=1" in report[0]


@pytest.mark.parametrize(
    "sheet_ids",
    [
        ["sat-1-r1-q01"],
        ["sat-1-r1-q02", "sat-1-r1-q01"],
        ["sat-1-r1-q01", "sat-1-m1-q02"],
    ],
)
def test_verify_plan_rejects_missing_or_swapped_sheet_ids(tmp_path, monkeypatch, sheet_ids):
    patch_small_sat(monkeypatch)
    form = make_plan(tmp_path)
    texts = {
        "sheet-r1.pdf": ["Answer sheet r1\n" + "\n".join(sheet_ids)],
        "booklet-r1.pdf": ["sat-1-r1-q01\nsat-1-r1-q02"],
    }
    monkeypatch.setattr(verify_papers, "pdf_pages", lambda path: texts[path.name])

    with pytest.raises(verify_papers.VerificationError, match="answer-sheet IDs"):
        verify_papers.verify_plan(form, "pdf-a4", "sat")


def test_verify_exam_requires_all_60_answer_rows(tmp_path, monkeypatch):
    form = tmp_path / "exam-1"
    (form / "compiled").mkdir(parents=True)
    (form / "compiled" / "package.json").write_text(
        json.dumps({"answers": {"alignment": list(range(60))}}), encoding="utf-8"
    )
    monkeypatch.setattr(
        verify_papers,
        "pdf_pages",
        lambda path: [
            "".join(f"{number} A B C D\n" for number in range(1, 60))
            if path.name == "answer-sheet.pdf"
            else "student booklet"
        ],
    )

    with pytest.raises(verify_papers.VerificationError, match="expected 1–60"):
        verify_papers.verify_exam(form, "pdf-a4")
