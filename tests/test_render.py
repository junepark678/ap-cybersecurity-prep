"""Unit tests for the print pipeline that need no TeX: wrapping, scoring, documents and checks."""

from __future__ import annotations

import json
import subprocess
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
from apcy.render import build, checks, documents, mono, score
from apcy.render.fonts import FONT_DIR, FONTS, LICENCE, licensed_file
from apcy.render.layout import Layout, check_layout, load_layout
from apcy.yamlio import load_json, load_yaml
from helpers import FIXTURES, copy_fixture

LOG_LINE = (FIXTURES / "fx-mini/items/q03.yaml", 1)


def _package(exam: str) -> dict[str, Any]:
    return load_json(FIXTURES / exam / "package.json")


def _strings(value: Any) -> list[str]:
    """Every string in a pandoc AST (Str, Code and RawInline/RawBlock contents)."""
    found: list[str] = []
    if isinstance(value, str):
        found.append(value)
    elif isinstance(value, dict):
        for child in value.values():
            found.extend(_strings(child))
    elif isinstance(value, list):
        for child in value:
            found.extend(_strings(child))
    return found


def _ast(name: str, exam: str) -> dict[str, Any]:
    package = _package(exam)
    ctx = documents.Context(
        {src: f"fig/{Path(src).stem}.pdf" for src in documents.figure_sources(package)}
    )
    blocks = documents.BUILDERS[name](package, ctx, Layout())
    return {"blocks": blocks}


# ---------------------------------------------------------------------------- wrapping


def test_fixture_log_line_of_200_characters_wraps_within_the_column() -> None:
    item = load_yaml(LOG_LINE[0])
    line = item["stimulus"]["blocks"][0]["rows"][LOG_LINE[1]]["text"]
    assert len(line) == 200
    segments = mono.wrap(line, mono.LOG_COLUMNS)
    assert len(segments) == 3
    assert all(len(segment) <= mono.LOG_COLUMNS for segment in segments)
    assert "".join(segments) == line
    assert segments[0].endswith("placeholder-field=")  # broke after punctuation, not mid-word


@pytest.mark.parametrize("columns", [2, 10, 70, 73])
def test_wrap_never_exceeds_columns_and_loses_nothing(columns: int) -> None:
    line = "a b\tcc " + "x" * 150 + " /path/to/thing?query=1&b=2 " + "y" * 3
    segments = mono.wrap(line, columns)
    assert all(len(segment) <= columns for segment in segments)
    assert "".join(segments) == line.expandtabs(mono.TAB_WIDTH)


def test_short_and_empty_lines_are_kept() -> None:
    assert mono.wrap("", 10) == [""]
    assert mono.wrap("abc", 10) == ["abc"]


def test_mono_escape_keeps_markup_literal_and_every_space() -> None:
    assert mono.escape("<b>  {x} $ & # _ % ~ ^ \\") == (
        "<b>\\ \\ \\{x\\}\\ \\$\\ \\&\\ \\#\\ \\_\\ \\%\\ "
        "\\textasciitilde{}\\ \\textasciicircum{}\\ \\textbackslash{}"
    )
    assert mono.escape_plain("1.1.A_x y") == "1.1.A\\_x y"


# ---------------------------------------------------------------------------- score worksheet


def test_worked_rows_are_exact_and_rounded_only_for_display() -> None:
    empty, full, partial = score.worked_rows(60, 14)
    assert (empty.correct, empty.points, empty.total) == (0, 0, 0)
    assert (full.correct, full.points, full.total) == (60, 14, 100)
    assert (partial.correct, partial.points) == (41, 9)
    assert partial.mc == Fraction(41 * 70, 60)
    assert partial.fr == Fraction(9 * 30, 14)
    assert partial.total == Fraction(41 * 70, 60) + Fraction(9 * 30, 14)
    assert score.row_cells(empty) == ["0 of 60", "0.00", "0 of 14", "0.00", "0.00"]
    assert score.row_cells(full) == ["60 of 60", "70.00", "14 of 14", "30.00", "100.00"]
    assert score.row_cells(partial) == ["41 of 60", "47.83", "9 of 14", "19.29", "67.12"]


def test_display_rounds_half_up_from_the_exact_value() -> None:
    assert score.display(Fraction(1, 8)) == "0.13"
    assert score.display(Fraction(5, 1000)) == "0.01"
    assert score.display(Fraction(4999, 1000000)) == "0.00"
    assert score.display(Fraction(201, 2), 0) == "101"


def test_total_is_not_the_sum_of_rounded_parts() -> None:
    row = score.composite(5, 60, 1, 14)  # 5.8333... + 2.1428... = 7.9761...
    rounded_parts = Fraction(score.display(row.mc)) + Fraction(score.display(row.fr))
    assert rounded_parts == Fraction("7.97")
    assert score.display(row.total) == "7.98"


def test_out_of_range_scores_are_rejected() -> None:
    with pytest.raises(ValueError):
        score.composite(61, 60, 0, 14)


# ---------------------------------------------------------------------------- documents


@pytest.mark.parametrize("exam", ["fx-mini", "fx-full"])
@pytest.mark.parametrize("name", documents.STUDENT_DOCUMENTS)
def test_student_documents_carry_no_answer_material(exam: str, name: str) -> None:
    package = _package(exam)
    text = "\n".join(_strings(_ast(name, exam)))
    snippets, codes = checks.leak_material(package, (None, [], None, {}))
    assert snippets and codes
    assert checks.leaks(text, snippets, codes, {}) == []
    assert "Key" not in text.split()


@pytest.mark.parametrize("exam", ["fx-mini", "fx-full"])
def test_every_question_and_option_reaches_section_i(exam: str) -> None:
    package = _package(exam)
    raw = "\n".join(_strings(_ast("section-i", exam)))
    for question in package["section1"]["questions"]:
        assert f"\\apcyquestion{{{question['number']}}}" in raw
    assert raw.count("\\apcyoption{") == 4 * len(package["section1"]["questions"])


def test_set_stimulus_is_labelled_with_its_questions() -> None:
    raw = "\n".join(_strings(_ast("section-i", "fx-full")))
    for label in ("Questions 10–11", "Questions 20–22", "Questions 30–33"):
        assert f"\\apcyset{{{label}}}" in raw


def test_table_row_numbers_follow_the_record() -> None:
    node = documents.table(["a", "b"], [["1", "2"], ["3", "4"]], first_row=7)
    raw = "".join(_strings(node))
    assert "\\apcyrownum{7}" in raw and "\\apcyrownum{8}" in raw and "\\apcyth{Row}" in raw
    plain = "".join(_strings(documents.table(["a"], [["1"]])))
    assert "apcyrownum" not in plain


def test_layout_hint_breaks_before_a_question(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, "fx-full")
    (root / "layout.yaml").write_text(
        "schema_version: 1\nexam: fx-full\nsection1:\n  break_before: [5, 32]\n"
        "section2:\n  break_before: [S3]\n",
        encoding="utf-8",
    )
    package = _package("fx-full")
    layout = load_layout(root, package)
    assert layout == Layout(frozenset({5, 32}), frozenset({"S3"}))
    ctx = documents.Context({src: "fig/x.pdf" for src in documents.figure_sources(package)})
    raw = "\n".join(_strings(documents.section_i(package, ctx, layout)))
    assert raw.count("\\apcybreak") == 2
    assert raw.index("\\apcybreak") < raw.index("\\apcyquestion{5}")
    assert "\\apcybreak" in raw[raw.index("\\apcyquestion{31}") : raw.index("\\apcyquestion{32}")]


def test_layout_errors_are_reported() -> None:
    package = _package("fx-mini")
    assert check_layout({"schema_version": 1, "exam": "fx-mini"}, package) == []
    problems = check_layout(
        {
            "schema_version": 1,
            "exam": "fx-full",
            "section1": {"break_before": [99]},
            "section2": {"break_before": ["S9"]},
        },
        package,
    )
    assert any("does not match" in p for p in problems)
    assert any("no question 99" in p for p in problems)
    assert any("no source S9" in p for p in problems)
    assert check_layout({"schema_version": 1, "exam": "fx-mini", "pages": 3}, package)


# ---------------------------------------------------------------------------- checks


def test_log_parser_finds_errors_glyphs_and_large_overfull_boxes() -> None:
    log = "\n".join(
        [
            "./x.tex:12: Undefined control sequence.",
            "! Emergency stop.",
            "Missing character: There is no ☃ (U+2603) in font IBMPlexSerif-Regular!",
            r"Overfull \hbox (1.99pt too wide) in paragraph at lines 3--4",
            r"Overfull \hbox (2.5pt too wide) in paragraph at lines 5--6",
            r"Overfull \vbox (30.0pt too high) has occurred while \output is active",
            r"Underfull \hbox (badness 10000) in paragraph at lines 7--8",
        ]
    )
    errors, missing, overfull = checks.log_problems(log)
    assert len(errors) == 2
    assert len(missing) == 1 and "U+2603" in missing[0]
    assert len(overfull) == 2 and "2.5pt" in overfull[0]


def test_log_parser_reports_a_repeated_message_once() -> None:
    line = r"Overfull \hbox (9.0pt too wide) in paragraph at lines 5--5"
    assert checks.log_problems(f"{line}\n{line}\n")[2] == [line]


def test_failed_tool_run_is_one_message() -> None:
    error = subprocess.CalledProcessError(1, ["rsvg-convert", "x.svg"], stderr=b"bad svg\n")
    assert build._tool_failure(error) == "rsvg-convert exited with status 1: bad svg"


def test_text_layer_character_check() -> None:
    assert checks.bad_characters("plain text\f\n\tok ↪ – é") == []
    assert checks.bad_characters("a�bc\x07d\x9b") == [
        "U+0007",
        "U+009B",
        "U+E000",
        "U+FFFD",
    ]


def test_metadata_check_accepts_only_the_neutral_strings() -> None:
    good = {"Creator": checks.NEUTRAL, "Producer": checks.NEUTRAL, "Metadata Stream": "no"}
    assert checks.info_problems(good) == []
    assert checks.info_problems({**good, "Author": "someone"})
    assert checks.info_problems({**good, "Producer": "LuaTeX-1.24.0"})
    assert checks.info_problems({**good, "CreationDate": "Thu Jan  1 00:00:00 1970 UTC"})
    assert checks.info_problems({**good, "Metadata Stream": "yes"})
    assert checks.info_problems({"Producer": checks.NEUTRAL})


def test_key_rows_parse_the_answer_key_layout_only() -> None:
    text = "  1   B   1   1.1   1.1.A   1.1.A.1, 1.1.A.2   1.A   medium\n 12  D  3  3.4  x\n"
    assert checks.key_rows(text) == [(1, "B"), (12, "D")]
    assert checks.key_rows("1 A B C D       21 A B C D") == []


def test_leak_check_flags_codes_snippets_and_key_tables() -> None:
    keys = {1: "B", 2: "D", 3: "A"}
    snippets = ["Placeholder explanation for question 1. Option B is keyed."]
    assert checks.leaks("nothing here 1.1.Alpha v1.A", snippets, ["1.1.A", "1.A"], keys) == []
    found = checks.leaks(
        "See LO 1.1.A.\nPlaceholder explanation for question 1.\nOption B is keyed.",
        snippets,
        ["1.1.A"],
        keys,
    )
    assert len(found) == 2
    table = "1  B\n2  D  something\n3  A\n"
    assert any("key table" in item for item in checks.leaks(table, [], [], keys))
    sheet = "1 A B C D\n2 A B C D\n3 A B C D\n"
    assert checks.leaks(sheet, [], [], keys) == []


def test_worked_row_parser() -> None:
    text = "MC correct ...\n 41 of 60    47.83     9 of 14   19.29    67.12\n"
    assert checks.worked_rows(text) == [("41", "60", "47.83", "9", "14", "19.29", "67.12")]


def test_every_vendored_font_has_its_file_and_licence() -> None:
    assert LICENCE.is_file() and "SIL OPEN FONT LICENSE Version 1.1" in LICENCE.read_text()
    for name, file_name in FONTS.items():
        assert (FONT_DIR / file_name).is_file()
        assert licensed_file(f"ABCDEF+{name}") == FONT_DIR / file_name
    assert licensed_file("ABCDEF+LMRoman10-Regular") is None
    assert licensed_file("CairoFont-0-0") is None


def test_pages_manifest_shape(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(checks, "page_texts", lambda pdf: [f"{pdf.name} one", "two"])
    manifest = checks.pages_manifest(tmp_path)
    assert list(manifest) == ["pages"]
    first = manifest["pages"][0]
    assert list(first) == ["document", "page", "sha256"]
    assert first["document"] == "section-i.pdf" and first["page"] == 1
    assert len(first["sha256"]) == 64 and first["sha256"] == first["sha256"].lower()
    assert [entry["document"] for entry in manifest["pages"][::2]] == [
        f"{name}.pdf" for name in documents.DOCUMENTS
    ]
    assert json.loads(checks.dumps_manifest(manifest)) == manifest


# ---------------------------------------------------------------------------- targets and workflow


def test_targets_resolve_to_exam_directories(monkeypatch: pytest.MonkeyPatch) -> None:
    assert build.resolve_targets("fixtures") == [FIXTURES / "fx-full", FIXTURES / "fx-mini"]
    assert build.resolve_targets("exam", "fx-mini") == [FIXTURES / "fx-mini"]
    assert build.resolve_targets("study") == []
    assert build.resolve_targets("all")[:2] == [FIXTURES / "fx-full", FIXTURES / "fx-mini"]
    with pytest.raises(build.RenderError):
        build.resolve_targets("exam", "exam-1")  # no records yet
    with pytest.raises(build.RenderError):
        build.resolve_targets("exam")
    assert build.default_output(FIXTURES / "fx-mini", "a4") == Path("build/fx-mini/pdf")
    assert build.default_output(FIXTURES / "fx-mini", "letter") == Path("build/fx-mini/pdf-letter")


def test_render_command_reports_missing_tools(monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    monkeypatch.setattr(build.shutil, "which", lambda name: None)
    assert build.main([str(FIXTURES / "fx-mini"), "-o", "unused"]) == 2
    assert "missing tools" in capsys.readouterr().err
    assert build.check_main([str(FIXTURES / "fx-mini"), "unused"]) == 2


def test_pdf_workflow_triggers_and_uploads() -> None:
    workflow = load_yaml(Path(".github/workflows/pdf.yml"))
    triggers = workflow["on"]
    assert set(triggers["pull_request"]["types"]) >= {"labeled", "synchronize"}
    assert "unlabeled" not in triggers["pull_request"]["types"]
    inputs = triggers["workflow_dispatch"]["inputs"]
    assert inputs["target"]["options"] == ["fixtures", "exam", "study", "all"]
    job = workflow["jobs"]["render"]
    assert "qualify:pdf" in job["if"] and "github.event.label.name" in job["if"]
    assert "@sha256:" in job["container"]["image"]
    upload = job["steps"][-1]
    assert upload["if"] == "always()" and "upload-artifact" in upload["uses"]
    assert "build/*/pdf/" in upload["with"]["path"]
    run = "\n".join(step.get("run", "") for step in job["steps"])
    assert "--paper letter" in run and "--images" in run
