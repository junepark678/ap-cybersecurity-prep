"""End-to-end render tests: pandoc, LuaLaTeX and poppler build and check real PDFs.

They take a minute or two, so they run only with APCY_PDF_TESTS=1 (the PDF workflow sets it, in
the pinned pandoc/LuaLaTeX container). `make check` skips them.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest
from apcy.render import build, checks, documents, score
from apcy.render.fonts import licensed_file
from helpers import FIXTURES, copy_fixture, edit_yaml

pytestmark = pytest.mark.skipif(
    os.environ.get("APCY_PDF_TESTS") != "1"
    or any(shutil.which(tool) is None for tool in build.TOOLS + ("pdftoppm",)),
    reason="set APCY_PDF_TESTS=1 with pandoc, LuaLaTeX, rsvg-convert and poppler installed",
)


@pytest.fixture(scope="module")
def rendered(tmp_path_factory: pytest.TempPathFactory) -> dict[str, tuple[Path, checks.Report]]:
    out = {}
    for exam in ("fx-mini", "fx-full"):
        target = tmp_path_factory.mktemp(exam) / "pdf"
        out[exam] = (target, build.render(FIXTURES / exam, target, images=True))
    return out


def _text(pdf: Path) -> str:
    return "\f".join(checks.page_texts(pdf))


@pytest.mark.parametrize("exam", ["fx-mini", "fx-full"])
def test_fixture_produces_seven_documents_without_errors(rendered, exam: str) -> None:
    out, report = rendered[exam]
    assert report.failures == 0, report.text()
    for name in documents.DOCUMENTS:
        assert (out / f"{name}.pdf").is_file()
        for check in ("latex", "glyphs", "overfull", "text", "metadata", "fonts"):
            assert f"PASS {check} {name}.pdf" in report.text()
    assert (out / "render-check.log").read_text(encoding="utf-8") == report.text()
    manifest = json.loads((out / "pages.json").read_text(encoding="utf-8"))
    assert list(manifest) == ["pages"]
    assert {entry["document"] for entry in manifest["pages"]} == {
        f"{name}.pdf" for name in documents.DOCUMENTS
    }
    sums = (out / "SHA256SUMS").read_text(encoding="utf-8")
    assert "section-i.pdf" in sums and "pages/section-i-" in sums


def test_log_line_of_200_characters_wraps_with_a_continuation_mark(rendered) -> None:
    out, report = rendered["fx-mini"]
    text = _text(out / "section-i.pdf")
    lines = text.splitlines()
    first = next(index for index, line in enumerate(lines) if "placeholder-field=" in line)
    assert lines[first + 1].strip().startswith("↪")
    assert lines[first + 2].strip().startswith("↪")
    assert "FAIL overfull" not in report.text()
    assert list((out / "pages").glob("section-i-*.png"))


@pytest.mark.parametrize("exam", ["fx-mini", "fx-full"])
def test_answer_key_pdf_equals_key_csv(rendered, exam: str) -> None:
    out, _ = rendered[exam]
    exam_data = build.load_exam(FIXTURES / exam)
    found = checks.key_rows(_text(out / "answer-key.pdf"))
    assert dict(found) == checks.expected_keys(exam_data.key_csv)
    assert len(found) == len(exam_data.package["section1"]["questions"])


@pytest.mark.parametrize("exam", ["fx-mini", "fx-full"])
def test_pdfinfo_shows_neutral_metadata_and_fonts_are_ours(rendered, exam: str) -> None:
    out, _ = rendered[exam]
    for name in documents.DOCUMENTS:
        pdf = out / f"{name}.pdf"
        info = checks.pdf_info(pdf)
        assert info["Creator"] == info["Producer"] == checks.NEUTRAL
        assert not {"Author", "Title", "CreationDate", "ModDate"} & set(info)
        for font, embedded in checks.pdf_fonts(pdf):
            assert embedded == "yes" and licensed_file(font) is not None, font


@pytest.mark.parametrize("exam", ["fx-mini", "fx-full"])
def test_student_documents_hold_no_answer_material(rendered, exam: str) -> None:
    out, _ = rendered[exam]
    exam_data = build.load_exam(FIXTURES / exam)
    snippets, codes = checks.leak_material(exam_data.package, exam_data.records)
    keys = checks.expected_keys(exam_data.key_csv)
    for name in documents.STUDENT_DOCUMENTS:
        assert checks.leaks(_text(out / f"{name}.pdf"), snippets, codes, keys) == [], name
    # the check is not vacuous: the teacher documents do contain this material
    explanations = _text(out / "explanations.pdf")
    assert checks.leaks(explanations, snippets, codes, keys)


@pytest.mark.parametrize("exam", ["fx-mini", "fx-full"])
def test_score_worksheet_rows_are_exact(rendered, exam: str) -> None:
    out, _ = rendered[exam]
    package = build.load_exam(FIXTURES / exam).package
    questions = len(package["section1"]["questions"])
    points = sum(part["points"] for part in package["section2"]["parts"])
    found = checks.worked_rows(_text(out / "score-worksheet.pdf"))
    expected = [tuple(checks._worked(row)) for row in score.worked_rows(questions, points)]
    assert found == expected
    if exam == "fx-full":
        assert found[2] == ("41", "60", "47.83", "9", "14", "19.29", "67.12")


def test_seeded_unsupported_glyph_fails_the_render_check(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, "fx-mini")
    edit_yaml(
        root / "items/q02.yaml",
        lambda item: item["stem"][0].update(text="Placeholder stem with a snowman ☃."),
    )
    report = build.render(root, tmp_path / "pdf")
    assert report.failures
    assert "FAIL glyphs section-i.pdf" in report.text()
    assert "U+2603" in report.text()


def test_seeded_alignment_code_in_a_stem_fails_the_leak_check(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, "fx-mini")
    edit_yaml(
        root / "items/q02.yaml",
        lambda item: item["stem"][0].update(text="Placeholder stem citing 1.2.B by mistake."),
    )
    report = build.render(root, tmp_path / "pdf")
    assert "FAIL leak section-i.pdf: alignment code 1.2.B" in report.text()


def test_changed_key_in_records_fails_the_key_check(rendered, tmp_path: Path) -> None:
    out, _ = rendered["fx-mini"]
    root = copy_fixture(tmp_path, "fx-mini")
    edit_yaml(root / "items/q01.yaml", lambda item: item.update(key="A"))
    report = build.check(build.load_exam(root), out)
    assert "FAIL key answer-key.pdf" in report.text()


def test_changing_one_question_changes_only_its_pages(rendered, tmp_path: Path) -> None:
    out, _ = rendered["fx-full"]
    before = json.loads((out / "pages.json").read_text(encoding="utf-8"))["pages"]
    root = copy_fixture(tmp_path, "fx-full")
    edit_yaml(
        root / "items/q12.yaml",
        lambda item: item["stem"][0].update(text="Placeholder stem for question 12?"),
    )
    after_dir = tmp_path / "pdf"
    report = build.render(root, after_dir)
    assert report.failures == 0, report.text()
    after = json.loads((after_dir / "pages.json").read_text(encoding="utf-8"))["pages"]
    assert [(p["document"], p["page"]) for p in after] == [
        (p["document"], p["page"]) for p in before
    ]
    changed = [(a["document"], a["page"]) for a, b in zip(after, before) if a != b]
    texts = checks.page_texts(after_dir / "section-i.pdf")
    printed_on = [index + 1 for index, text in enumerate(texts) if "question 12?" in text]
    assert printed_on
    assert changed == [("section-i.pdf", page) for page in printed_on]


def test_letter_paper_builds_for_fx_mini(tmp_path: Path) -> None:
    report = build.render(FIXTURES / "fx-mini", tmp_path / "pdf", paper="letter")
    assert report.failures == 0, report.text()
    size = checks.pdf_info(tmp_path / "pdf" / "section-i.pdf")["Page size"]
    assert size.startswith("612 x 792")


def test_layout_hint_splits_a_set_with_continuation_marks(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, "fx-full")
    (root / "layout.yaml").write_text(
        "schema_version: 1\nexam: fx-full\nsection1:\n  break_before: [32]\n", encoding="utf-8"
    )
    report = build.render(root, tmp_path / "pdf")
    assert report.failures == 0, report.text()
    texts = checks.page_texts(tmp_path / "pdf" / "section-i.pdf")
    split = [i for i, t in enumerate(texts) if "Questions 30–33 continue on the next page" in t]
    assert len(split) == 1
    assert "Questions 30–33, continued" in texts[split[0] + 1]
    assert "Questions 30–33 use the material below." in texts[split[0]]


def test_render_command_line_exits_non_zero_on_failure(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, "fx-mini")
    edit_yaml(
        root / "items/q02.yaml",
        lambda item: item["stem"][0].update(text="Unsupported glyph ☃."),
    )
    result = subprocess.run(
        ["uv", "run", "apcy", "render", str(root), "-o", str(tmp_path / "pdf")],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1
    assert "FAIL glyphs" in result.stdout
