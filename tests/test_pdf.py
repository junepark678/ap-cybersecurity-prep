"""Fast preflight tests and print proofs from the optional PDF workflow."""

import hashlib
import json
import os
import re
import shutil
import subprocess
from fractions import Fraction
from itertools import chain
from pathlib import Path

import pytest
from apcy.assemble import _records
from apcy.pdf import prepare, render, typeset
from apcy.pdf.blocks import Document, text
from apcy.pdf.checks import check_fonts, check_info, check_log, check_text, check_worksheet, inspect
from apcy.pdf.documents import composite, documents, page_breaks
from apcy.pdf.report import Report
from apcy.pdf.student import PrivateMaterial
from apcy.yamlio import load_yaml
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


@pytest.mark.parametrize("missing", ["70/60", "30/14", "0.00%", "62.45%", "100.00%", "cut scores"])
def test_worksheet_rejects_wrong_printed_values(missing):
    valid = (
        "MCQ correct × 70/60 + FRQ points × 30/14\n"
        "0 / 60   0 / 14   0.00%\n37 / 60   9 / 14   62.45%\n60 / 60   14 / 14   100.00%\n"
        "No official cut scores exist for this practice exam."
    )
    check_worksheet(valid)
    with pytest.raises(ValueError):
        check_worksheet(valid.replace(missing, "wrong"))


def test_log_continuations_preserve_fields_and_literal_spacing():
    doc = Document("Demo", "Evidence")
    doc.literal("x" * 64 + " from 192.0.2.1 port 41320", "7")
    doc.literal("a" * 78)
    doc.literal("b" * 90, "8")
    doc.literal("")
    rows = [node["c"][1] for node in doc.inlines if node["c"][1].startswith(r"\literal{")]
    assert rows == [
        r"\literal{7}{" + "x" * 64 + r"\char32{}}",
        r"\literal{→}{from\char32{}192.0.2.1\char32{}port\char32{}41320}",
        r"\literal{}{" + "a" * 78 + "}",
        r"\literal{8}{" + "b" * 88 + "}",
        r"\literal{→}{bb}",
        r"\literal{}{}",
    ]


def test_literal_breaks_do_not_interpolate_record_text_into_latex():
    token = r"\foo{}%$#&_~^" * 10
    for value in [token, [{"code": token}]]:
        nodes = text(value)
        raw = [node["c"] for node in nodes if node["t"] == "RawInline"]
        assert raw and all(node == ["latex", r"\literalbreak{}"] for node in raw)
        assert token == "".join(
            node["c"] if node["t"] == "Str" else node["c"][1]
            for node in nodes
            if node["t"] != "RawInline"
        )


def test_message_header_separators():
    message = load_yaml(Path("exams/exam-3/items/q06.yaml"))["stimulus"]["blocks"][0]
    doc = Document("Demo", "Evidence")
    doc.blocks([message])
    rendered = "".join(
        node["c"][1] if node["t"] == "RawInline" else node["c"] for node in doc.inlines
    )
    sender, recipient, subject = [
        rendered.index(r"\textbf{" + field["name"] + ":} " + field["value"])
        for field in message["headers"]
    ]
    assert rendered.count(r"\hairline") == 1
    assert sender < recipient < rendered.index(r"\hairline") < subject


def grid_widths(columns, row, *, numbered=True):
    doc = Document("Demo", "Evidence")
    doc.blocks([{"type": "table", "columns": columns, "rows": [row], "row_numbers": numbered}])
    (declaration,) = [
        node["c"][1]
        for node in doc.inlines
        if node["t"] == "RawInline" and node["c"][1].startswith(r"\begin{grid}")
    ]
    return [float(value) for value in re.findall(r"L\{([\d.]+)\}", declaration)]


def test_numbered_grid_protects_header_and_tokens_across_inline_runs():
    # The first token is in the header. The second spans runs. The digest
    # already breaks every eight characters, so its column can give up space.
    columns = [["North", {"em": "wind"}, "-Guest-East"], "ID", "Notes", "Digest"]
    row = ["A", ["02:18:", {"code": "20:41"}, ":20:12"], "workstation " * 4, [{"code": "a" * 64}]]
    widths = grid_widths(columns, row)
    assert widths == [0.055, 0.205, 0.175, 0.311475, 0.253525]
    assert sum(widths) == pytest.approx(1)


def test_only_crowded_generated_row_columns_are_adjusted():
    # An authored Row header with the same data must retain the original proportions.
    row = ["1", "x" * 20, "y" * 17, "short " * 6, "text " * 8]
    widths = grid_widths(["Row", "Name", "ID", "From", "To"], row, numbered=False)
    assert widths == [0.040984, 0.180328, 0.155738, 0.311475, 0.311475]
    assert grid_widths(["Name", "ID"], row[1:3]) == [0.108696, 0.478261, 0.413043]


@pytest.mark.parametrize(
    ("row", "weights"),
    [
        # Infeasible even if every column were resized.
        (["a" * 31] * 3 + ["b" * 20], [5, 33, 33, 33, 22]),
        # Enough room in aggregate, but neither prose column can cover the deficit alone.
        (["a" * 31] * 2 + ["b" * 15 + " text" * 5] * 2, [5, 33, 33, 38, 38]),
    ],
)
def test_numbered_grid_keeps_original_weights_when_no_donor_can_cover_deficit(row, weights):
    widths = grid_widths(["A", "B", "C", "D"], row)
    assert widths == [round(w / sum(weights), 6) for w in weights]


def test_exam_3_q03_public_text_and_private_evidence():
    item = load_yaml(Path("exams/exam-3/items/q03.yaml"))
    scoring = {"assessed_lo": [], "assessed_skills": [], "parts": []}
    material = PrivateMaterial.from_records([item], scoring)
    blocks = chain(item["stem"], *item["options"].values())
    public = "\n".join(block["text"] for block in blocks)
    material.check(public)
    for evidence in item["option_evidence"].values():
        with pytest.raises(ValueError, match="option evidence"):
            material.check(public + "\n" + evidence.replace(" ", "\n", 1))


def test_private_record_material():
    root = FIXTURES / "fx-mini"
    items = _records(root)[1]
    items[0]["review_note"] = "HiddenNote"
    scoring = json.loads((root / "package.json").read_text())["answers"]["scoring"]
    material = PrivateMaterial.from_records(items, scoring)
    material.check("v1.A   1.2.Beta\n1 A B C D  2 A B C D  3 A B C D")
    for seed in (
        "1.2.B.",
        "1.A",
        "1.1.A.2",
        "HiddenNote",
        items[0]["runner_up"]["why"],
        items[1]["option_evidence"]["D"],
        "1 B\n2 D\n3 A",
        "1 B\n2 D something\n3 A",
        "1 B 2 D 3 A",
        "1 2 3 4 5 6 7 8\nB D A C B A B C",
        "2 1B2D3A",
        "Placeholder explanation for ques-\ntion 2. Option D is keyed.",
        "Placeholder earning response with code-run.",
        scoring["parts"][0]["earn_rules"][0]["text"],
        scoring["parts"][0]["model_response"][0]["text"],
    ):
        with pytest.raises(ValueError):
            material.check(seed)


def test_early_failure_invalidates_stale_build(tmp_path):
    root = copy_fixture(tmp_path)
    output = tmp_path / "proof"
    output.mkdir()
    old = ["pages.json", "key.csv", "section-i.pdf", "answer-key.log"]
    for name in [*old, "keep.txt"]:
        (output / name).write_text("prior run")
    (root / "layout.yaml").write_text("break_before: [900]\n")
    assert render(root, output, "a4", False) == 1
    assert not any((output / name).exists() for name in old)
    assert (output / "keep.txt").read_text() == "prior run"
    assert json.loads((output / "render-check.json").read_text())["failures"] == 1
    (root / "layout.yaml").unlink()
    assert render(root, output, "a4", True) == 1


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


@pytest.mark.parametrize("paper", ["a4", "letter"])
def test_crowded_numbered_tables_in_print(proofs, tmp_path, paper):
    doc = Document("Site records", "Evidence")
    doc.blocks(
        [
            {
                "type": "table",
                "row_numbers": True,
                "columns": ["Network", "Radio ID", "Location", "Access"],
                "rows": [
                    [
                        "Redwillow-Guest-East",
                        "02:18:20:41:20:12",
                        "Maintenance depot beyond the east gate",
                        "Open to visiting staff during the week",
                    ]
                ],
            },
            {
                "type": "table",
                "row_numbers": True,
                "first_row": 7,
                "columns": ["Address", "Request", "Status", "Next step"],
                "rows": [
                    [
                        "nleon@greenfield.test",
                        "Room pass and desk number",
                        "archived by ops",
                        "File a copy with the front desk before departure",
                    ]
                ],
            },
        ]
    )
    work = tmp_path / "work"
    work.mkdir()
    version = prepare(tmp_path, set(), work)
    typeset("tables", doc, work, tmp_path, paper, version)
    log = (tmp_path / "tables.log").read_text()
    check_log(log)
    assert "Overfull" not in log
    (page,) = extracted(tmp_path / "tables.pdf")
    flat = " ".join(page.split())
    assert "Row Network" in flat and "Row Address" in flat
    assert "1 Redwillow-Guest-East 02:18:20:41:20:12" in flat
    assert "7 nleon@greenfield.test" in flat


def hashes(output: Path) -> dict:
    return {
        (p["document"], p["page"]): p["sha256"]
        for p in json.loads((output / "pages.json").read_text())["pages"]
    }


@pytest.mark.parametrize("exam", ["fx-mini", "fx-full", "fx-verify"])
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
    report = json.loads((output / "render-check.json").read_text())
    assert report["failures"] == 0
    assert {r["subject"] for r in report["checks"] if r["check"] == "leak" and r["ok"]} == {
        "section-i.pdf",
        "section-ii.pdf",
        "answer-sheet.pdf",
    }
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
    if exam == "fx-verify":
        digest = package["section1"]["questions"][8]["options"]["D"][0]["text"]
        assert len(digest) == 128
        page = next(p for p in pages["section-i"] if digest[:16] in p)
        assert digest not in page and digest in re.sub(r"\s*→\s*", "", page)
        assert "Overfull" not in (output / "section-i.log").read_text()
        return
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


def test_paper_defaults_in_cli(proofs, tmp_path):
    output = tmp_path / "build/fx-mini"
    output.mkdir(parents=True)
    (output / "pdf").symlink_to(proofs.resolve() / "fx-mini/pdf")
    (output / "pdf-letter").symlink_to(proofs.resolve() / "fx-mini/letter")
    for options in [[], ["--paper", "letter"]]:
        subprocess.run(
            ["apcy", "render", str((FIXTURES / "fx-mini").resolve()), "--check", *options],
            cwd=tmp_path,
            check=True,
        )


@pytest.mark.parametrize(
    ("seed", "expected"),
    [
        ("alignment", "alignment code 1.2.B"),
        ("explanation", "answer material (explanation"),
        ("keys", "key table"),
        ("horizontal", "key table"),
        ("quotes", "answer material (review note)"),
        ("worksheet", "incorrect worked examples"),
    ],
)
def test_seeded_failure_in_both_modes(proofs, seed, expected, tmp_path, capsys, monkeypatch):
    root = copy_fixture(tmp_path)
    output = tmp_path / "proof"
    shutil.copytree(proofs / "fx-mini/pdf", output)

    if seed == "worksheet":

        def wrong_score(name, doc, *args):
            if name == "score-worksheet":
                for node in doc.inlines:
                    if node["c"] == "62.45%":
                        node["c"] = "62.46%"
            typeset(name, doc, *args)

        monkeypatch.setattr("apcy.pdf.typeset", wrong_score)
    else:

        def leak(item):
            if seed == "horizontal":
                item["stimulus"]["blocks"][0].update(
                    caption="Answer key",
                    columns=list("12345678"),
                    rows=[list("BDACBABC")],
                    row_numbers=False,
                )
                return
            if seed == "quotes":
                item["review_note"] = "Don't print the reviewer's private note."
                item["stem"][0]["text"] = "Don’t print the reviewer’s private note."
                return
            item["stem"][0]["text"] = {
                "alignment": "Read 1.2.B.",
                "explanation": item["explanation"][0]["text"],
                "keys": "1 B 2 D 3 A",
            }[seed]

        edit_yaml(root / ("items/q04.yaml" if seed == "horizontal" else "items/q02.yaml"), leak)

    assert render(root, output, "a4", False) == 1
    assert expected in capsys.readouterr().err
    assert not list(output.glob("*.pdf")) and not (output / "pages.json").exists()
    report = json.loads((output / "render-check.json").read_text())
    assert report["failures"] == 1
    failed = output / "failed"
    assert {p.stem for p in failed.glob("*.pdf")} == BOOKS
    # Even a matching page manifest must not let a bad PDF pass --check.
    pages = [
        {"document": pdf.name, "page": n, "sha256": hashlib.sha256(page.encode()).hexdigest()}
        for pdf in failed.glob("*.pdf")
        for n, page in enumerate(extracted(pdf), 1)
    ]
    names = [row["subject"] for row in report["checks"] if row["check"] == "text"]
    pages.sort(key=lambda p: names.index(p["document"]))
    (failed / "pages.json").write_text(json.dumps({"pages": pages}))
    before = {p: p.stat().st_mtime_ns for p in failed.iterdir()}
    assert render(root, failed, "a4", True) == 1
    result = capsys.readouterr()
    assert expected in result.err and "PASS pages pages.json" in result.out
    assert {p: p.stat().st_mtime_ns for p in failed.iterdir()} == before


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


def test_split_after_last_question_has_no_continuation(proofs, tmp_path):
    root = FIXTURES / "fx-mini"
    work = tmp_path / "work"
    work.mkdir()
    version = prepare(root, json.loads((root / "package.json").read_text()), work)
    doc = Document("Test", "Section I")
    doc.line(r"\begin{questionset}{1–2}")
    doc.line(r"\begin{unit}First question.\end{unit}")
    doc.line(r"\begin{unit}Last question.\end{unit}")
    # Force a split at the last unit's penalty, leaving only discardable glue.
    doc.line(r"\vskip\textheight\end{questionset}")
    doc.line(r"\begin{unit}Independent question.\end{unit}")
    typeset("section-i", doc, work, tmp_path, "a4", version)
    pages = extracted(tmp_path / "section-i.pdf")
    assert len(pages) == 1
    assert "Last question." in pages[0] and "Independent question." in pages[0]
    assert "continue" not in pages[0]


@pytest.mark.parametrize("seed", ["glyph", "hint", "oversized", "code", "inline"])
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
    elif seed == "inline":
        token = "foo_%&{}" * 25
        package["section1"]["questions"][1]["stem"][0]["text"] = ["Token ", {"code": token}]
    else:
        package["section1"]["questions"][6]["stem"][0]["text"] += " long sentence." * 160
    work = tmp_path / "work"
    work.mkdir()
    version = prepare(root, package, work)
    typeset("section-i", documents(package, hints)["section-i"], work, tmp_path, "a4", version)
    pdf = tmp_path / "section-i.pdf"
    report = Report()
    material = PrivateMaterial.from_records(_records(root)[1], package["answers"]["scoring"])
    inspect(pdf, "a4", material, report)
    if seed == "glyph":
        assert report.failures and "Missing character" in report.json()
    else:
        assert report.failures == 0, report.json()
        pages = extracted(pdf)
        if seed in {"code", "inline"}:
            value = "z" * 200 if seed == "code" else token
            assert value in re.sub(r"\s*→\s*", "", "".join(pages))
        else:
            footer = "Questions 6–8 continue on the next page →"
            splits = [i for i, p in enumerate(pages) if footer in p]
            assert splits
            for i in splits:
                assert re.search(r"Questions 6–8\s+continued", pages[i + 1])
            assert footer not in pages[-1]
        if seed == "hint":
            assert any("continued" in p and "set question 7." in p for p in pages)
