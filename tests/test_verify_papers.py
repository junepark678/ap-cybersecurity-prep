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
            {
                "plan": {
                    "modules": [
                        {"id": "r1", "items": [{"id": item, "pretest": True} for item in questions]}
                    ]
                }
            }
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

    monkeypatch.setattr(verify_papers, "verify_keys", lambda *args: None)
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

    with pytest.raises(verify_papers.VerificationError, match="three-column rows"):
        verify_papers.verify_exam(form, "pdf-a4")


def test_verify_exam_rejects_swapped_rows_in_three_column_layout(tmp_path, monkeypatch):
    form = tmp_path / "exam-1"
    (form / "compiled").mkdir(parents=True)
    (form / "compiled" / "package.json").write_text(
        json.dumps({"answers": {"alignment": list(range(60))}}), encoding="utf-8"
    )
    rows = [f"{n:<3} A B C D   {n + 20:<3} A B C D   {n + 40:<3} A B C D" for n in range(1, 21)]
    rows[1], rows[2] = rows[2], rows[1]
    monkeypatch.setattr(
        verify_papers,
        "pdf_pages",
        lambda path: ["Practice Exam 1\n" + "\n".join(rows)]
        if path.name == "answer-sheet.pdf"
        else "",
    )

    with pytest.raises(verify_papers.VerificationError, match="three-column rows"):
        verify_papers.verify_exam(form, "pdf-a4")


@pytest.mark.parametrize(
    "extra_rows",
    [
        ["1 A B C D"],
        ["61 A B C D", "61 A B C D"],
    ],
    ids=["single-column-row", "duplicate-singleton-row"],
)
def test_verify_exam_rejects_unmatched_answer_rows(tmp_path, monkeypatch, extra_rows):
    form = tmp_path / "exam-1"
    (form / "compiled").mkdir(parents=True)
    (form / "compiled" / "package.json").write_text(
        json.dumps({"answers": {"alignment": list(range(60))}}), encoding="utf-8"
    )
    rows = [f"{n:<3} A B C D   {n + 20:<3} A B C D   {n + 40:<3} A B C D" for n in range(1, 21)]
    monkeypatch.setattr(
        verify_papers,
        "pdf_pages",
        lambda path: ["Practice Exam 1\n" + "\n".join([*rows, *extra_rows])]
        if path.name == "answer-sheet.pdf"
        else "",
    )

    with pytest.raises(verify_papers.VerificationError, match="three-column rows"):
        verify_papers.verify_exam(form, "pdf-a4")


def test_verify_exam_rejects_title_only_student_booklet(tmp_path, monkeypatch):
    form = tmp_path / "exam-1"
    (form / "compiled").mkdir(parents=True)
    package = {
        "exam": "exam-1",
        "section1": {"questions": [{"number": n} for n in range(1, 61)]},
        "section2": {"sources": [], "parts": []},
        "answers": {
            "alignment": list(range(60)),
            "keys": [{"number": n, "key": "A"} for n in range(1, 61)],
        },
    }
    (form / "compiled" / "package.json").write_text(json.dumps(package), encoding="utf-8")
    sheet = "Practice Exam 1\n" + "\n".join(
        f"{n:<3} A B C D   {n + 20:<3} A B C D   {n + 40:<3} A B C D" for n in range(1, 21)
    )
    printed = "Practice Exam 1\n" + "\n".join(f"{n} A " for n in range(1, 61))
    monkeypatch.setattr(
        verify_papers,
        "pdf_pages",
        lambda path: [
            sheet if path.name == "answer-sheet.pdf" else printed
            if path.name == "answer-key.pdf"
            else "Practice Exam 1"
            if path.name == "section-i.pdf"
            else "Practice Exam 1"
        ],
    )

    with pytest.raises(verify_papers.VerificationError, match="numbered question sequence"):
        verify_papers.verify_exam(form, "pdf-a4")


def test_two_sizes_include_110_groups(tmp_path, monkeypatch):
    for family in ("exam", "bc", "sat"):
        for n in range(1, 6):
            (tmp_path / f"{family}-{n}").mkdir()
    monkeypatch.setattr(
        verify_papers, "verify_plan", lambda form, size, family: (6 if family == "sat" else 4, [])
    )
    monkeypatch.setattr(verify_papers, "verify_exam", lambda *args: (1, []))
    assert verify_papers.verify(tmp_path) == ([], [], 110)
    (tmp_path / "bc-1").rmdir()
    errors, _, count = verify_papers.verify(tmp_path)
    assert errors and count == 102


def test_printed_key_must_match_compiled_answer(tmp_path, monkeypatch):
    form = tmp_path / "sat-1"
    folder = form / "package/answers"
    folder.mkdir(parents=True)
    q = "sat-1-r1-q01"
    payload = {"exam_id": "sat/1/sat-1", "kind": "answers", "payload": {"items": {q: {"key": "C"}}}}
    (folder / "r1.js").write_text("JSON.parse(" + json.dumps(json.dumps(payload)) + ")")
    page = [f"1 {q}\n Answer: C"]
    monkeypatch.setattr(verify_papers, "pdf_pages", lambda path: page)
    verify_papers.verify_keys(form, "pdf-a4", "r1", [q], set())
    page[0] = f"1 {q}\n Answer: A"
    with pytest.raises(verify_papers.VerificationError, match="printed keys"):
        verify_papers.verify_keys(form, "pdf-a4", "r1", [q], set())
