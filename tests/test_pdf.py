"""Fast preflight tests and print proofs from the optional PDF workflow."""

import hashlib
import json
import os
import re
import shutil
import subprocess
from fractions import Fraction
from pathlib import Path

import pytest
from apcy.pdf import prepare, render, typeset
from apcy.pdf.checks import check_fonts, check_info, check_log, check_text, inspect
from apcy.pdf.documents import composite, documents, page_breaks
from helpers import FIXTURES, copy_fixture, edit_yaml

BOOKS = {
    "section-i",
    "section-ii",
    "answer-sheet",
    "answer-key",
    "explanations",
    "scoring-guidelines",
    "score-worksheet",
}


def test_score_without_intermediate_rounding():
    assert composite(0, 0) == 0
    assert composite(60, 14) == 100
    assert composite(37, 9) == Fraction(2623, 42)


@pytest.mark.parametrize(
    "defect",
    [
        "! Undefined control sequence.",
        "LaTeX Error: lost float",
        "Missing character: no glyph",
        r"Overfull \hbox (2.00001pt too wide)",
        r"Overfull \vbox (12pt too high)",
    ],
)
def test_log_defects(defect):
    ok = "Overfull \\hbox (2.0pt too wide)\nOutput written on x.pdf\n"
    check_log(ok)
    with pytest.raises(ValueError):
        check_log(ok + defect)


@pytest.mark.parametrize("bad", ["\ufffd", "\ue700", "\U000f0100", "\U00101000", "\x00", "\x80"])
def test_text_defects(bad):
    with pytest.raises(ValueError, match="invalid character"):
        check_text("first\nsecond" + bad)


@pytest.mark.parametrize("name", ["Author", "Creator", "CreatorTool", "Producer"])
def test_metadata_defects(name):
    with pytest.raises(ValueError, match="non-neutral"):
        check_info(f"{name}: another tool\nPage size: 595 x 842 pts (A4)", "a4")


def test_fonts_must_be_embedded():
    with pytest.raises(ValueError, match="unembedded"):
        check_fonts("name\n----\nXY+SourceSans3-Regular Type 1C WinAnsi no no yes 42 0")


def test_layout_hints(tmp_path):
    path = tmp_path / "layout.yaml"
    assert not page_breaks(path, 8)
    path.write_text("break_before: [3, 7]\n")
    assert page_breaks(path, 8) == {3, 7}
    path.write_text("break_before: [9]\n")
    with pytest.raises(ValueError, match="question numbers"):
        page_breaks(path, 8)


@pytest.fixture
def proofs() -> Path:
    if "APCY_PDF_PROOFS" not in os.environ:
        pytest.skip("set APCY_PDF_PROOFS to the PDF workflow output directory")
    return Path(os.environ["APCY_PDF_PROOFS"])


def extracted(path: Path) -> list[str]:
    return (
        subprocess.check_output(["pdftotext", "-layout", str(path), "-"], encoding="utf-8")
        .removesuffix("\f")
        .split("\f")
    )


def hashes(output: Path) -> dict:
    return {
        (p["document"], p["page"]): p["sha256"]
        for p in json.loads((output / "pages.json").read_text())["pages"]
    }


@pytest.mark.parametrize("exam", ["fx-mini", "fx-full"])
def test_final_pages(proofs, exam):
    output = proofs / exam / "pdf"
    package = json.loads((FIXTURES / exam / "package.json").read_text())
    assert {p.stem for p in output.glob("*.pdf")} == BOOKS
    pages = {name: extracted(output / f"{name}.pdf") for name in BOOKS}
    assert hashes(output) == {
        (name + ".pdf", i): hashlib.sha256(page.encode()).hexdigest()
        for name, book in pages.items()
        for i, page in enumerate(book, 1)
    }
    assert render(FIXTURES / exam, output, "a4", True) == 0
    student = "\n".join(
        page for name in ("section-i", "section-ii", "answer-sheet") for page in pages[name]
    )
    assert not re.search(
        r"answer key|explanation|distractor|evidence in the stem|model response|criterion|"
        r"review.note|production.note|scorer note|non-earning|\b(skill|LO|difficulty)\b|"
        r"\b[1-5]\.(?:\d+\.)?[A-Z]\b|^\s*Question\s+Key|^\s*\d+\s+[ABCD]\s+\d+\.",
        student,
        re.I | re.M,
    )
    (sheet,) = pages["answer-sheet"]
    rows = re.findall(r"\b(\d+)\s+A\s+B\s+C\s+D\b", sheet)
    assert sorted(map(int, rows)) == list(range(1, 61))
    for part in package["section2"]["parts"]:
        assert any(
            part["prompt"][0]["text"] in page and "RESPONSE" in page for page in pages["section-ii"]
        )
    for stimulus in package["section1"]["stimuli"]:
        numbers = [
            q["number"]
            for q in package["section1"]["questions"]
            if (q["stimulus"] or {}).get("ref") == stimulus["id"]
        ]
        (page,) = [p for p in pages["section-i"] if stimulus["title"] in p]
        assert f"Questions {numbers[0]}–{numbers[-1]}" in page
        assert all(f"option D for question {n}." in page for n in numbers)
    log = next(
        b
        for q in package["section1"]["questions"]
        for b in (q["stimulus"] or {}).get("blocks", [])
        if b["type"] == "log"
    )
    line = log["rows"][1]["text"]
    assert len(line) == 200 and "→" in student
    assert line in re.sub(r"\s*→\s*", "", student)
    assert '<script>alert("fixture")</script>' in student
    (worksheet,) = pages["score-worksheet"]
    flat = " ".join(worksheet.split())
    assert "MCQ correct × 70/60 + FRQ points × 30/14" in flat
    assert "No official cut scores exist" in flat
    for row in ("0 / 60 0 / 14 0.00%", "37 / 60 9 / 14 62.45%", "60 / 60 14 / 14 100.00%"):
        assert row in flat


def test_mismatched_printed_key_rejected_read_only(proofs, tmp_path, capsys):
    output = tmp_path / "proof"
    shutil.copytree(proofs / "fx-mini/pdf", output)
    shutil.copyfile(proofs / "fx-full/pdf/answer-key.pdf", output / "answer-key.pdf")
    before = {p: p.stat().st_mtime_ns for p in output.iterdir()}
    assert render(FIXTURES / "fx-mini", output, "a4", True) == 1
    assert "printed key differs from key.csv" in capsys.readouterr().err
    assert {p: p.stat().st_mtime_ns for p in output.iterdir()} == before


def test_change_one_question(proofs, tmp_path):
    source = copy_fixture(tmp_path)
    edit_yaml(
        source / "items/q02.yaml",
        lambda q: q.update(
            review_note="ProductionMarker",
            stem=[{"type": "paragraph", "text": "Revised stem."}, q["stem"][1]],
        ),
    )
    output = tmp_path / "pdf"
    assert render(source, output, "a4", False) == 0
    first = hashes(proofs / "fx-mini/pdf")
    second = hashes(output)
    assert first.keys() == second.keys()
    changed = {page for page in first if first[page] != second[page]}
    assert changed == {("section-i.pdf", 2)}
    assert "Revised stem." in extracted(output / "section-i.pdf")[1]
    for name in ("section-i", "section-ii", "answer-sheet"):
        assert "ProductionMarker" not in "".join(extracted(output / f"{name}.pdf"))


def test_missing_svg_glyph(proofs, tmp_path):
    root = copy_fixture(tmp_path)
    svg = root / "figures/fx-network.svg"
    svg.write_text(svg.read_text().replace(">1</text>", ">🦄</text>"))
    with pytest.raises(ValueError, match="missing SVG character"):
        prepare(root, json.loads((root / "package.json").read_text()), tmp_path)


@pytest.mark.parametrize("seed", ["glyph", "hint", "oversized", "code"])
def test_seeded_section(proofs, seed, tmp_path):
    # Exercise the actual TeX page builder and text layer without editing the fixtures.
    root = FIXTURES / "fx-mini"
    package = json.loads((root / "package.json").read_text())
    hints = tmp_path / "layout.yaml"
    if seed == "glyph":
        package["section1"]["questions"][1]["stem"][0]["text"] += " 🦄"
    elif seed == "hint":
        hints.write_text("break_before: [7]\n")
    elif seed == "code":
        package["section1"]["questions"][1]["stem"][1]["text"] = "z" * 200
    else:
        package["section1"]["questions"][6]["stem"][0]["text"] += " long sentence." * 160
    work = tmp_path / "work"
    work.mkdir()
    version = prepare(root, package, work)
    typeset("section-i", documents(package, hints)["section-i"], work, tmp_path, "a4", version)
    pdf = tmp_path / "section-i.pdf"
    if seed == "glyph":
        with pytest.raises(ValueError, match="Missing character"):
            inspect(pdf, "a4")
    else:
        inspect(pdf, "a4")
        pages = extracted(pdf)
        if seed == "code":
            assert "z" * 200 in re.sub(r"\s*→\s*", "", "".join(pages))
        else:
            assert any(re.search(r"Questions 6–8\s+continued", p) for p in pages)
        if seed == "hint":
            assert any("continued" in p and "set question 7." in p for p in pages)
