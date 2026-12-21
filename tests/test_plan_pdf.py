"""Proofs for the v2 print path and its shared formula corpus."""

import json
import os
import re
import subprocess
from itertools import groupby
from pathlib import Path

import pytest
from apcy.pdf import prepare, typeset
from apcy.pdf.checks import inspect
from apcy.pdf.plan import PlanDocument, _booklet, _key, _points, _worksheet, formula
from apcy.pdf.report import Report
from apcy.pdf.study import StudyDocument
from study_math_matrix import cases as study_matrix_cases

ROOT = Path(__file__).resolve().parents[1]


def _source(doc: PlanDocument) -> str:
    """A booklet's text and raw TeX in order, for checks that need no typesetting."""
    parts = {"Str": lambda c: c, "Space": lambda c: " ", "RawInline": lambda c: c[1]}
    return "".join(parts[node["t"]](node.get("c")) for node in doc.inlines if node["t"] in parts)


def test_sat_booklet_prints_each_passage_above_its_question():
    from apcy.pdf.plan import documents
    from apcy.versioned import package_from_plan

    manifest, assets = package_from_plan(ROOT / "exams/fixtures/fx-sat-routing")
    booklets = documents(manifest, assets)
    source = _source(booklets["booklet-r1"])
    for number, item in enumerate(assets["questions"]["r1"]["items"], 1):
        label = source.index(item["id"])
        passage = source.index(f"Synthetic passage r1, item {number}.", label)
        question = source.index(r"\capline{QUESTION}", passage)
        assert question < source.index(item["stem"][0]["text"].split()[0], question)
    paired = source[source.index("fx-sat-routing-r1-q06") : source.index("fx-sat-routing-r1-q07")]
    assert paired.index("Text 1") < paired.index("Text 2") < paired.index(r"\capline{QUESTION}")
    assert r"\capline{PASSAGE}" not in _source(booklets["booklet-m1"])


def test_sat_booklet_humanizes_only_the_switchable_calculator_header():
    module = {
        "minutes": 35,
        "tools": {"calculator": {"mode": "switchable"}},
        "directions": [],
        "includes": [],
    }
    doc = PlanDocument("SAT", "Math", "Module 1")
    _booklet(doc, module, {}, [])
    assert "Calculator: scientific or graphing" in _source(doc)
    module["tools"]["calculator"]["mode"] = "scientific"
    doc = PlanDocument("SAT", "Math", "Module 1")
    _booklet(doc, module, {}, [])
    assert "Calculator: scientific" in _source(doc)


def test_print_math_checks_the_subset_and_escapes_literal_text():
    with pytest.raises(ValueError, match="math.unsupported"):
        formula(r"\input{sample}")
    rendered = formula(r"\text{80% #1 & a_b ^~}")
    assert rendered[0]["c"][1] == r"\text{80\% \#1 \& a\_b \textasciicircum{}\textasciitilde{}}"


def test_print_panels_and_shared_math_corpus(tmp_path, monkeypatch):
    if not os.environ.get("APCY_PDF_PROOFS"):
        pytest.skip("set APCY_PDF_PROOFS to enable PDF proof tests")
    monkeypatch.chdir(ROOT)
    fixture = ROOT / "tests/fixtures/print-343"
    source = Path("proof.md")
    study = StudyDocument("proof", (source,), {source: "proof"})
    study.append(source, (fixture / source).read_text())
    work = tmp_path / "work"
    work.mkdir()
    version = prepare(fixture, study.figures, work)
    report = Report()

    corpus = json.loads((ROOT / "app/src/content/math-print-corpus.json").read_text())
    doc = PlanDocument("Practice", "Math corpus", "Spacing and relations")
    for row in corpus:
        doc.line(formula(row["tex"], display=True))

    for name, book in (("panels", study), ("corpus", doc)):
        typeset(name, book, work, tmp_path, "a4", version)
        inspect(tmp_path / f"{name}.pdf", "a4", book, report)
    assert not report.failures, report.json()
    extracted = subprocess.check_output(["pdftotext", tmp_path / "corpus.pdf", "-"], text=True)
    normal = re.sub(r"\s", "", extracted).translate(str.maketrans("𝑥𝑦𝑓𝑎𝑏𝑐𝐴𝐵", "xyfabcAB"))
    for row in corpus:
        assert row["print"] in normal
    assert "Worked comparison of x^2 and 4 - x" in subprocess.check_output(
        ["pdftotext", tmp_path / "panels.pdf", "-"], text=True
    )


@pytest.mark.parametrize(
    "case", json.loads((ROOT / "tests/fixtures/rubric-eligibility.json").read_text())
)
def test_rubric_eligibility_in_key_and_tally(case):
    item = {"id": "practice-q01", "number": 1, **case["item"]}
    answer = case["answer"]
    doc = PlanDocument("Practice", "Review", "Rubrics")
    _key(doc, [item], {item["id"]: answer}, worked=True)
    assert ("Points available:" in str(doc.inlines)) == case["rubric"]
    assert _points(item, answer) == case["total"]


def test_worked_key_keeps_each_criterion_as_its_own_unit():
    item = {"id": "practice-q01", "number": 1, "kind": "paper"}
    answer = {
        "rationale": "First solution paragraph.\n\nSecond solution paragraph.",
        "scoring": {"points": 2, "criteria": [
            {"id": "a1", "points": 1, "text": "Earned one. Not earned: zero."},
            {"id": "a2", "points": 1, "text": "Earned two. Not earned: zero."},
        ]},
    }
    doc = PlanDocument("Practice", "Review", "Answers")
    _key(doc, [item], {item["id"]: answer}, worked=True)
    source = _source(doc)
    assert source.count(r"\begin{unit}") == source.count(r"\end{unit}") == 4
    assert source.count(r"\smallskip\begin{unit}") == 3
    assert source.index(r"\question{1}") < source.index("First solution paragraph.")
    assert source.index("a1 (1):") < source.index("a2 (1):")
    assert source.index(r"\end{unit}", source.index("First solution paragraph.")) < source.index(
        "Second solution paragraph."
    )
    assert source.index("Second solution paragraph.") < source.index("a1 (1):")


def test_complete_bc_local_tally_separates_totals_and_formula():
    doc = PlanDocument("Calculus BC", "bc-1", "Local practice tally")
    _worksheet(doc, [{"type": "module", "module": "mcq-a"}], {"mcq-a": 29},
               keyed_total=42, rubric_total=54)
    source = _source(doc)
    assert "Choice modules together: ______ / 42" in source
    assert "Written modules together: ______ / 54" in source
    assert "Add the two choice modules together" in source
    assert "the two written modules separately" in source
    assert "50 × (choice points / 42) + 50 × (written points / 54)" in source
    assert "After judging every written criterion" in source
    assert "nearest tenth" in source
    assert "Local practice estimate: ______%" in source
    assert "available on this path" not in source


def test_complete_ab_local_tally_matches_bc_and_response_sheets_stay_separate():
    from apcy.pdf.plan import documents
    from apcy.versioned import package_from_plan

    ab_manifest, ab_assets = package_from_plan(ROOT / "exams/fixtures/fx-ab-score")
    bc_manifest, bc_assets = package_from_plan(ROOT / "exams/fixtures/fx-bc-score")
    ab_books = documents(ab_manifest, ab_assets)
    bc_books = documents(bc_manifest, bc_assets)
    ab_tally = _source(ab_books["local-tally"])
    bc_tally = _source(bc_books["local-tally"])
    assert ab_tally.split(r"\heading{Local practice tally}", 1)[1] == bc_tally.split(
        r"\heading{Local practice tally}", 1
    )[1]
    assert "Choice modules together: ______ / 42" in ab_tally
    assert "Written modules together: ______ / 19" in ab_tally
    assert "50 × (choice points / 42) + 50 × (written points / 19)" in ab_tally
    assert [name for name in ab_books if name.startswith("sheet-frq-")] == [
        "sheet-frq-a", "sheet-frq-b"
    ]
    for module in ("frq-a", "frq-b"):
        written = ab_assets["questions"][module]["items"]
        answer_sheet = ab_books[f"sheet-{module}"]
        assert _source(answer_sheet).count(r"\begin{unit}") == len(written)


def test_unrubriced_mcq_key_keeps_answer_and_rationale_in_one_unit():
    item = {"id": "practice-q01", "number": 1, "kind": "choice"}
    answer = {"key": "B", "rationale": "First solution paragraph.\n\nSecond solution paragraph."}
    doc = PlanDocument("Practice", "Review", "Answers")
    _key(doc, [item], {item["id"]: answer}, worked=True)
    source = _source(doc)
    assert source.count(r"\begin{unit}") == source.count(r"\end{unit}") == 1
    assert source.index(r"\question{1}") < source.index("Answer: B")
    assert source.index("Answer: B") < source.index("First solution paragraph.")
    assert source.index("First solution paragraph.") < source.index("Second solution paragraph.")
    assert source.index("Second solution paragraph.") < source.index(r"\end{unit}")


def test_actual_bc_mcq_review_keeps_each_question_and_solution_together(tmp_path):
    from apcy.blueprint_cli import blueprint_main
    from apcy.pdf.plan import documents
    from apcy.svg_safe import check_svg
    from apcy.versioned import package_with_figures

    source_dir = tmp_path / "bc1"
    assert blueprint_main(["bc", "items", "plan", "bc-1", "-o", str(source_dir)]) == 0
    manifest, assets, figures = package_with_figures(source_dir)
    sizes = {}
    for src, data in figures.items():
        drawing = check_svg(data, src)
        sizes[src] = (drawing.width, drawing.height)
    books = documents(manifest, assets, sizes)
    review = _source(books["review-mcq-a"])
    units = re.findall(r"\\begin\{unit\}(.*?)\\end\{unit\}", review, flags=re.DOTALL)
    items = assets["questions"]["mcq-a"]["items"]
    assert len(units) == len(items) == 29
    for item, unit in zip(items, units, strict=True):
        answer = assets["answers"]["mcq-a"]["items"][item["id"]]
        assert item["id"] in unit
        assert f"Answer: {answer['key']}" in unit
        opening = answer["rationale"].split("\\", 1)[0].strip()
        assert opening in unit
    tally = _source(books["local-tally"])
    assert "Choice modules together: ______ / 42" in tally
    assert "Written modules together: ______ / 54" in tally


def test_partial_bc_plan_keeps_generic_local_tally():
    from apcy.pdf.plan import documents
    from apcy.versioned import package_from_plan

    manifest, assets = package_from_plan(ROOT / "exams/fixtures/fx-bc-frq")
    tally = _source(documents(manifest, assets)["local-tally"])
    assert "Local practice tally: ______ earned / ______ available on this path" in tally
    assert "Choice modules together:" not in tally


def test_entire_notation_corpus_prints(tmp_path):
    if not os.environ.get("APCY_PDF_PROOFS"):
        pytest.skip("set APCY_PDF_PROOFS to enable PDF proof tests")
    from apcy.mathtex import MathProblem, split_math

    shared = ROOT / "app/src/content"
    corpus = json.loads((shared / "math-corpus.json").read_text())
    doc = PlanDocument("Practice", "Notation corpus", "Accepted and rejected notation")
    for group in corpus.values():
        if not isinstance(group, list):
            continue
        for row in group:
            if "text" in row:
                parts = split_math(row["text"])
                if row.get("code") and isinstance(parts, MathProblem):
                    continue
                expressions = [tex for _, tex, _ in parts]
            else:
                expressions = [row["tex"]]
            for tex in expressions:
                if row.get("code"):
                    with pytest.raises(ValueError, match=r"math\."):
                        formula(tex)
                else:
                    if "😊" in tex:
                        with pytest.raises(ValueError, match=r"U\+1F60A"):
                            formula(tex)
                    else:
                        doc.line(formula(tex, display=True))
    for row in json.loads((shared / "math-print-corpus.json").read_text()):
        doc.line(formula(row["tex"], display=True))
    for tex in (r"A\setminus B", "y'_1^2", "x +\n\n y"):
        doc.line(formula(tex, display=True))
    work = tmp_path / "work"
    work.mkdir()
    version = prepare(ROOT, set(), work)
    typeset("all-notation", doc, work, tmp_path, "a4", version)
    assert "Missing character" not in (tmp_path / "all-notation.log").read_text()
    report = Report()
    inspect(tmp_path / "all-notation.pdf", "a4", doc, report)
    assert not report.failures, report.json()


def test_long_prompt_keeps_eight_response_rules(tmp_path):
    if not os.environ.get("APCY_PDF_PROOFS"):
        pytest.skip("set APCY_PDF_PROOFS to enable PDF proof tests")
    from apcy.pdf.plan import documents
    from apcy.versioned import package_from_plan

    manifest, assets = package_from_plan(ROOT / "exams/fixtures/fx-math")
    assets["questions"]["m2"]["items"][0]["stem"] = [
        {"type": "paragraph", "text": "Explain the next step."}
    ] * 39
    doc = documents(manifest, assets)["booklet-m2"]
    work = tmp_path / "work"
    work.mkdir()
    version = prepare(ROOT, set(), work)
    typeset("response", doc, work, tmp_path, "a4", version)
    pdf = tmp_path / "response.pdf"
    body = subprocess.check_output(["pdftotext", pdf, "-"], text=True)
    pages = [page for page, words in enumerate(body.split("\f"), 1) if "RESPONSE" in words]
    assert len(pages) == 1
    raster = subprocess.check_output(
        ["pdftoppm", "-gray", "-r", "144", "-f", str(pages[0]), "-singlefile", pdf]
    )
    _, size, _, pixels = raster.split(b"\n", 3)
    width, height = map(int, size.split())
    center = width // 3
    bbox = subprocess.check_output(
        ["pdftotext", "-bbox", "-f", str(pages[0]), "-l", str(pages[0]), pdf, "-"], text=True
    )
    heading = re.search(r'yMax="([^"]+)">RESPONSE</word>', bbox)
    assert heading
    start = int(2 * float(heading[1]))
    dark_rows = (
        max(pixels[y * width + center : y * width + center * 2]) < 245
        for y in range(start, height * 93 // 100)
    )
    assert sum(dark for dark, _ in groupby(dark_rows)) >= 8


def test_study_heading_validates_math_and_uses_linear_destination():
    from apcy.pdf.study import destination

    source = Path("proof.md")
    study = StudyDocument("proof", (source,), {source: "proof"})
    study.append(source, "# Comparing \\(x^2\\) and \\(x^3\\)\n\nA comparison.")
    assert study.titles[destination(source)] == "Comparing x^2 and x^3"
    assert destination(source, "comparing-x2-and-x3") in study.anchors
    assert [node["c"][1] for node in study.inlines if node["t"] == "Math"] == ["x^{2}", "x^{3}"]
    with pytest.raises(ValueError, match="math.unsupported"):
        study.append(source, r"# Unsupported \(\color{red}{x}\)")


@pytest.mark.parametrize("renderer_input", ["template", "lua", "font", "math_font"])
def test_check_rejects_changed_renderer_inputs(tmp_path, monkeypatch, renderer_input):
    if not os.environ.get("APCY_PDF_PROOFS"):
        pytest.skip("set APCY_PDF_PROOFS to enable PDF proof tests")
    import shutil

    import apcy.pdf as pdf

    source = ROOT / "exams/fixtures/fx-math"
    # Copy the qualified build so the regression test only changes one renderer input.
    proof = tmp_path / "proof"
    shutil.copytree(Path(os.environ["APCY_PDF_PROOFS"]) / "fx-math/pdf", proof)
    inputs = tmp_path / "renderer"
    shutil.copytree(pdf.TEMPLATE.parent, inputs)
    monkeypatch.setattr(pdf, "TEMPLATE", inputs / pdf.TEMPLATE.name)
    monkeypatch.setattr(pdf, "FONTS", inputs / "fonts")
    path = {
        "template": inputs / pdf.TEMPLATE.name,
        "lua": inputs / "links.lua",
        "font": inputs / "fonts/SourceSerif4-Regular.otf",
        "math_font": inputs / "latinmodern-math.otf",
    }[renderer_input]
    if renderer_input == "math_font":
        real = subprocess.check_output(["kpsewhich", path.name], text=True).strip()
        shutil.copyfile(real, path)
        monkeypatch.setenv("OPENTYPEFONTS", str(inputs) + os.pathsep)
    assert pdf.render(source, proof, "a4", check=True) == 0
    with path.open("ab") as handle:
        handle.write(b"\nchanged\n")
    assert pdf.render(source, proof, "a4", check=True) == 1


@pytest.mark.parametrize("fault", ["extra-pdf", "missing-report", "qualification-images"])
def test_plan_check_verifies_published_inventory(tmp_path, fault):
    if not os.environ.get("APCY_PDF_PROOFS"):
        pytest.skip("set APCY_PDF_PROOFS to enable PDF proof tests")
    import shutil

    from apcy.pdf import render

    proof = tmp_path / "proof"
    shutil.copytree(Path(os.environ["APCY_PDF_PROOFS"]) / "fx-math/pdf", proof)
    if fault == "extra-pdf":
        (proof / "booklet-stale.pdf").touch()
    elif fault == "missing-report":
        (proof / "render-check.json").unlink()
    else:
        (proof / "images").mkdir(exist_ok=True)
        (proof / "images/page.png").touch()
    result = render(ROOT / "exams/fixtures/fx-math", proof, "a4", check=True)
    assert result == (0 if fault == "qualification-images" else 1)


@pytest.mark.parametrize("breakable", [True, False])
def test_display_minimum_scale(tmp_path, breakable):
    if not os.environ.get("APCY_PDF_PROOFS"):
        pytest.skip("set APCY_PDF_PROOFS to enable PDF proof tests")
    expression = "+".join(["x"] * 120) if breakable else r"\left(" + "x" * 120 + r"\right)"
    doc = PlanDocument("Practice", "Width", "Wide formula")
    doc.line(r"\def\formulaowner{practice-q07}", formula(expression, display=True))
    work = tmp_path / "work"
    work.mkdir()
    version = prepare(ROOT, set(), work)
    if not breakable:
        with pytest.raises(ValueError, match="Display overflow for practice-q07"):
            typeset("wide", doc, work, tmp_path, "a4", version)
        return
    typeset("wide", doc, work, tmp_path, "a4", version)
    pdf = tmp_path / "wide.pdf"
    report = Report()
    inspect(pdf, "a4", doc, report)
    assert not report.failures, report.json()
    body = subprocess.check_output(["pdftotext", "-layout", pdf, "-"], text=True)
    lines = [line for line in body.splitlines() if "𝑥" in line]
    assert len(lines) > 1
    assert sum(line.count("𝑥") for line in lines) == 120
    assert sum(line.count("+") for line in lines) == 119
    bbox = subprocess.check_output(["pdftotext", "-bbox", pdf, "-"], text=True)
    heights = [
        float(end) - float(start)
        for start, end in re.findall(r'yMin="([^"]+)" xMax="[^"]+" yMax="([^"]+)">[^<]*𝑥', bbox)
    ]
    assert heights and min(heights) >= 7


def test_included_choice_prompts_keep_options_without_response_controls():
    from apcy.pdf.plan import documents
    from apcy.versioned import package_from_plan

    manifest, assets = package_from_plan(ROOT / "exams/fixtures/fx-math")
    manifest["plan"]["modules"][1]["includes"] = ["m1"]
    doc = documents(manifest, assets)["booklet-m2"]
    start = next(i for i, part in enumerate(doc.inlines)
                 if part["t"] == "RawInline" and "Earlier prompts" in part["c"][1])
    included = doc.inlines[start:]
    choices = [node["c"][1] for node in included
               if node["t"] == "RawInline" and node["c"][1].startswith(r"\choice")]
    assert choices == [r"\choice{A}", r"\choice{B}", r"\choice{C}", r"\choice{D}"] * 9
    assert r"\planresponse" not in [part["c"][1] for part in included if part["t"] == "RawInline"]


def test_print_production_inventory(tmp_path):
    if not os.environ.get("APCY_PDF_PROOFS"):
        pytest.skip("set APCY_PDF_PROOFS to enable PDF proof tests")
    from print_productions import productions

    work = tmp_path / "work"
    work.mkdir()
    version = prepare(ROOT, set(), work)
    doc = PlanDocument("Practice", "Production inventory", "Canonical math")
    for name, tex in productions().items():
        doc.paragraph(name + ":")
        doc.line(formula(tex, display=True))
    typeset("productions", doc, work, tmp_path, "a4", version)
    report = Report()
    inspect(tmp_path / "productions.pdf", "a4", doc, report)
    assert not report.failures, report.json()
    assert "Missing character" not in (tmp_path / "productions.log").read_text()
    extracted = subprocess.check_output(
        ["pdftotext", tmp_path / "productions.pdf", "-"], text=True
    )
    for literal in ("20°C", "μm", "ℝ", "50% off"):
        assert literal in extracted
    assert "[U+" not in extracted


def test_long_grouped_productions_have_no_breaks():
    from print_productions import unbreakable

    for tex in unbreakable().values():
        rendered = formula(tex, display=True)
        assert r"\formulaatom" not in rendered[-1]["c"][1], tex


def test_nested_heading_productions():
    from apcy.pdf.study import destination

    source = Path("proof.md")
    for heading, expected in [
        (r"Comparing **\(x^2\)**", "Comparing x^2"),
        (r"Comparing **\(x^2\)** and \(x^3\)", "Comparing x^2 and x^3"),
    ]:
        study = StudyDocument("proof", (source,), {source: "proof"})
        study.append(source, "# " + heading)
        assert study.titles[destination(source)] == expected
        assert any(part["t"] in {"Math", "Strong"} for part in study.inlines)
    linked = StudyDocument("proof", (source,), {source: "proof"})
    linked.append(source, r"# Comparing [**\(x^2\)**](#comparing-x2)")
    assert linked.titles[destination(source)] == "Comparing x^2"
    assert linked.links == [("proof", destination(source, "comparing-x2"))]
    with pytest.raises(ValueError, match="math.unsupported"):
        StudyDocument("proof", (source,), {source: "proof"}).append(
            source, r"# Comparing **\(\color{red}{x}\)**"
        )


def test_uncovered_text_glyph_refuses_print():
    if not os.environ.get("APCY_PDF_PROOFS"):
        pytest.skip("set APCY_PDF_PROOFS to enable PDF proof tests")
    with pytest.raises(ValueError, match=r"U\+901F"):
        formula(r"\text{速度}")


def test_check_rejects_changed_pandoc_projection(tmp_path, monkeypatch):
    if not os.environ.get("APCY_PDF_PROOFS"):
        pytest.skip("set APCY_PDF_PROOFS to enable PDF proof tests")
    import apcy.pdf as pdf

    def altered(doc, slots, denominators):
        worksheet(doc, slots, {**denominators, "m2": 4})

    source = ROOT / "exams/fixtures/fx-math"
    proof = tmp_path / "projection"
    worksheet = pdf.plan._worksheet
    with monkeypatch.context() as patch:
        patch.setattr(pdf.plan, "_worksheet", altered)
        assert pdf.render(source, proof, "a4", check=False) == 0
    assert pdf.render(source, proof, "a4", check=True) == 1


@pytest.mark.parametrize("left", [r"\lfloor", r"\lVert", "|"])
def test_grouped_overflow_names_item(tmp_path, left):
    if not os.environ.get("APCY_PDF_PROOFS"):
        pytest.skip("set APCY_PDF_PROOFS to enable PDF proof tests")
    from print_productions import unbreakable

    doc = PlanDocument("Practice", "Width", "Grouped display")
    doc.line(r"\def\formulaowner{practice-q07}", formula(unbreakable()[left], display=True))
    work = tmp_path / "work"
    work.mkdir()
    version = prepare(ROOT, set(), work)
    with pytest.raises(ValueError, match="Display overflow for practice-q07"):
        typeset("grouped", doc, work, tmp_path, "a4", version)
    assert not (tmp_path / "grouped.pdf").exists()


def _study_document(body):
    source = Path("inventory.md")
    study = StudyDocument("inventory", (source,), {source: "inventory"})
    study.append(source, body)
    return study


def _math_records(doc):
    return [record for record in doc.inlines if record["t"] == "Math"]


def _paper_math(markdown):
    from apcy.mathtex import split_math

    return [
        record
        for display, tex, _ in split_math(markdown)
        for record in formula(tex, display=display)
        if record["t"] == "Math"
    ]


@pytest.mark.parametrize("display", [False, True], ids=["inline", "display"])
def test_study_append_matches_paper_corpus(display):
    from print_productions import productions

    opener, closer = (r"\[", r"\]") if display else (r"\(", r"\)")
    mismatches = []
    for name, tex in productions().items():
        markdown = f"# Study\n\nCompare {opener}{tex}{closer} here."
        if _math_records(_study_document(markdown)) != _paper_math(markdown):
            mismatches.append(name)
    assert not mismatches


@pytest.mark.parametrize("display", [False, True], ids=["inline", "display"])
@pytest.mark.parametrize("breaks", ["\n", "\n\n"], ids=["newline", "blank-line"])
def test_study_append_preserves_multiline_corpus(display, breaks):
    from print_productions import productions

    opener, closer = (r"\[", r"\]") if display else (r"\(", r"\)")
    cases = [tex for tex in productions().values() if "\n" in tex]
    assert cases
    for tex in [*cases, "a\n+x"]:
        # Remove any indentation after the break so a leading + can introduce a list.
        variant = tex.replace("\n\n", "\n").replace("\n ", "\n").replace("\n", breaks)
        markdown = f"# Study\n\n{opener}{variant}{closer}"
        assert _math_records(_study_document(markdown)) == _paper_math(markdown)


@pytest.mark.parametrize("context", ["{}", "- {}", "## {}", "| Given |\n| --- |\n| {} |"],
                         ids=["paragraph", "list", "heading", "table"])
@pytest.mark.parametrize(
    "bad", [r"\[x\)y\]", r"\(x\[y\]z\)", r"\[x", r"\(x", r"\]", r"\[x\(y\)z\]"]
)
def test_study_append_rejects_paper_delimiter_errors(bad, context):
    from apcy.mathtex import MathProblem, split_math

    markdown = "# Study\n\n" + context.format(bad)
    problem = split_math(markdown)
    assert isinstance(problem, MathProblem)
    assert problem.code == "math.delimiter"
    with pytest.raises(ValueError) as error:
        _study_document(markdown)
    assert str(error.value).endswith(f"{problem.code}: {problem.detail}")


@pytest.mark.parametrize("body", [r"- Given \(x+1\).", r"> Given \[x+1\].",
                                  "| Given |\n| --- |\n" + r"| \(x\mid A\) |"],
                         ids=["list", "quote", "table"])
def test_study_append_preserves_math_in_container(body):
    markdown = "# Study\n\n" + body
    assert _math_records(_study_document(markdown)) == _paper_math(markdown)


def test_study_append_keeps_literal_code():
    literal = r"\[x\)y\]"
    study = _study_document(
        f"# Study\n\nCode `{literal}`.\n\n~~~text\n{literal}\n\n+x\n~~~\n\n"
        + r"Then \(x\)."
    )
    assert study.literals == [literal, "", "+x"]
    assert [record["c"][1] for record in study.inlines if record["t"] == "Code"] == [literal]
    assert _math_records(study) == [{"t": "Math", "c": [{"t": "InlineMath"}, "x"]}]


def test_study_print_production_inventory(tmp_path):
    if not os.environ.get("APCY_PDF_PROOFS"):
        pytest.skip("set APCY_PDF_PROOFS to enable PDF proof tests")
    from print_productions import productions

    markdown = "# Study math production inventory\n\n" + "\n\n".join(
        f"{opener}{tex}{closer}"
        for opener, closer in ((r"\(", r"\)"), (r"\[", r"\]"))
        for tex in productions().values()
    )
    study = _study_document(markdown)
    assert _math_records(study) == _paper_math(markdown)
    work = tmp_path / "work"
    work.mkdir()
    version = prepare(ROOT, set(), work)
    typeset("study-productions", study, work, tmp_path, "a4", version)
    report = Report()
    inspect(tmp_path / "study-productions.pdf", "a4", study, report)
    assert not report.failures, report.json()
    assert "Missing character" not in (tmp_path / "study-productions.log").read_text()


def _study_block_shape(body):
    from apcy.pdf.study import MARKDOWN

    return [(token.type, token.tag, token.level, token.attrs) for token in MARKDOWN.parse(body)]


@pytest.mark.parametrize("context,body,control,span,display", study_matrix_cases())
def test_study_math_context_matrix(context, body, control, span, display):
    if context in {"quote", "unordered"} and "\n" in span:
        with pytest.raises(ValueError, match="math.delimiter: keep math on one line"):
            _study_document(body)
        return
    study = _study_document(body)
    neutral = _study_document(control)
    assert _study_block_shape(body) == _study_block_shape(control)
    assert study.links == neutral.links
    # Heading and table cells typeset their math inline.
    inline_box = context in {"heading", "table"}
    if inline_box and display:
        span = r"\(" + span[2:-2] + r"\)"
    assert _math_records(study) == _paper_math(span)


@pytest.mark.parametrize(
    "suffix", ["", "[]", r"[See \(x\)]"], ids=["shortcut", "collapsed", "full"]
)
def test_study_reference_link_with_identical_math_label(suffix):
    from apcy.pdf.study import destination

    study = _study_document(
        r"# Study" + "\n\n" + rf"[See \(x\)]{suffix}" + "\n\n"
        + r"[See \(x\)]: #review" + "\n\n## Review"
    )
    assert study.links == [("inventory", destination(Path("inventory.md"), "review"))]
    assert _math_records(study) == _paper_math(r"\(x\)")


def test_study_math_reference_annotations(tmp_path):
    if not os.environ.get("APCY_PDF_PROOFS"):
        pytest.skip("set APCY_PDF_PROOFS to enable PDF proof tests")
    study = _study_document(
        "# Study\n\n" + r"[See \(x\)]" + "\n\n"
        + r"[See \(x\)]: #review" + "\n\n## Review"
    )
    work = tmp_path / "work"
    work.mkdir()
    version = prepare(ROOT, set(), work)
    typeset("reference", study, work, tmp_path, "a4", version)
    report = Report()
    inspect(tmp_path / "reference.pdf", "a4", study, report)
    assert study.links
    assert not report.failures, report.json()


def _frq_documents():
    from apcy.pdf.plan import documents
    from apcy.versioned import package_from_plan

    return documents(*package_from_plan(ROOT / "exams/fixtures/fx-bc-frq"))


def _raw(doc: PlanDocument) -> list[str]:
    return [part["c"][1] for part in doc.inlines if part["t"] == "RawInline"]


def _plain(doc: PlanDocument) -> str:
    """The document's words, with a space for each TeX command between them."""
    words = "".join(
        part["c"] if part["t"] == "Str" else "" if part["t"] == "Math" else " "
        for part in doc.inlines
    )
    return " ".join(words.split())


def test_response_booklet_maps_a_page_to_each_written_part():
    """#360: one blank page per question part, headed as the screen heads it, with the section's
    calculator rule for the part and the item ID, in order after a cover that lists each page's
    number. No prompt, key or rubric text."""
    from apcy.versioned import package_from_plan

    books = _frq_documents()
    responses = [name for name in books if name.startswith("responses-")]
    assert responses == ["responses-frq-a", "responses-frq-b"]
    manifest, assets = package_from_plan(ROOT / "exams/fixtures/fx-bc-frq")
    rules = {"frq-a": "A graphing calculator is permitted for this part.",
             "frq-b": "No calculator is permitted for this part."}
    for module in ("frq-a", "frq-b"):
        doc = books[f"responses-{module}"]
        items = assets["questions"][module]["items"]
        expected = [(item, part["part"]) for item in items for part in item["parts"]]
        pages = [line for line in _raw(doc) if line.startswith(r"\responsepage{")]
        assert len(pages) == len(expected) == len(doc.references)
        assert doc.references == [item["id"] for item, _ in expected]
        numbers = [line[2:-1] for line in _raw(doc) if re.fullmatch(r"\}\{\d+\}", line)]
        assert numbers == [str(page) for page in range(2, len(expected) + 2)]
        # Blank pages: no prompt blocks, parts or formulas, and no ruled response area.
        prompts = (r"\planpart", r"\question", r"\planresponse")
        assert not [line for line in _raw(doc) if line.startswith(prompts)]
        assert not [part for part in doc.inlines if part["t"] == "Math"]
        plain = _plain(doc)
        for page, (item, letter) in enumerate(expected, 2):
            assert f"{page} Question {item['number']} ({letter})" in plain
        assert plain.count(rules[module]) == 2 * len(expected)
        for item in items:
            for part in item["parts"]:
                assert part["stem"][0]["text"] not in plain
            answer = assets["answers"][module]["items"][item["id"]]
            assert answer["rationale"] not in plain
            assert not any(c["text"] in plain for c in answer["scoring"]["criteria"])
        first = assets["answers"][module]["items"][items[0]["id"]]
        assert first["rationale"] in doc.withheld


def test_question_booklet_prints_parts_and_points_to_the_response_booklet():
    books = _frq_documents()
    booklet = books["booklet-frq-b"]
    raw = _raw(booklet)
    # Each part of the section's four prompts, then of the two read-only earlier prompts.
    assert raw.count(r"\planpart{") == 3 + 3 + 4 + 3 + 4 + 3
    assert r"\planresponse" not in raw
    pointers = [index for index, line in enumerate(raw) if line == r"\planelsewhere{"]
    assert len(pointers) == 4
    plain = _plain(booklet)
    assert "on its own page: Question 5 (a) to Question 5 (d)." in plain
    sheet = _plain(books["sheet-frq-b"])
    assert "Written in the response booklet: Question 3 (a) to Question 3 (c)" in sheet
    assert "Worked answer" not in plain and "Rubric point" not in plain
    # The worked key still holds every criterion.
    assert "Rubric point for part (d) of synthetic prompt 5" in _plain(books["review-frq-b"])


def test_forms_without_written_parts_keep_their_documents():
    from apcy.pdf.plan import documents
    from apcy.versioned import package_from_plan

    for form in ("fx-math", "fx-paper4", "fx-bc-score", "fx-bc-timed"):
        books = documents(*package_from_plan(ROOT / f"exams/fixtures/{form}"))
        assert not [name for name in books if name.startswith("responses-")], form
        for doc in books.values():
            assert r"\planpart{" not in _raw(doc) and r"\planelsewhere{" not in _raw(doc)


def test_student_documents_refuse_key_or_rubric_text():
    books = _frq_documents()
    doc = books["responses-frq-a"]
    rationale = next(value for value in doc.withheld if value.startswith("Worked answer"))
    doc.check_withheld("Question 1 (a)\nfx-bc-frq-frq-a-q01\n")
    with pytest.raises(ValueError, match="key or rubric"):
        # Wrapped across lines as Poppler may extract it.
        doc.check_withheld("Question 1 (a)\n" + rationale.replace(" ", "\n", 3))
    assert books["review-frq-a"].withheld == []


def test_examples_are_withheld_from_student_print_documents():
    books = _frq_documents()
    verdict = r"Earned: each interval has width \(4\) and both endpoint rates contribute."
    for name, doc in books.items():
        assert "both endpoint rates contribute" not in _plain(doc)
        if name.startswith(("booklet-", "responses-", "sheet-")):
            assert verdict in doc.withheld
            doc.check_withheld_source()
            with pytest.raises(ValueError, match="key or rubric"):
                doc.check_withheld(
                    "Earned: each interval has width 4 and both endpoint rates contribute."
                )


def test_response_booklet_pages_are_blank_frames(tmp_path):
    if not os.environ.get("APCY_PDF_PROOFS"):
        pytest.skip("set APCY_PDF_PROOFS to enable PDF proof tests")
    books = _frq_documents()
    work = tmp_path / "work"
    work.mkdir()
    version = prepare(ROOT, set(), work)
    doc = books["responses-frq-b"]
    typeset("responses", doc, work, tmp_path, "a4", version)
    pdf = tmp_path / "responses.pdf"
    report = Report()
    inspect(pdf, "a4", doc, report)
    assert not report.failures, report.json()
    extracted = subprocess.check_output(["pdftotext", "-layout", pdf, "-"], text=True)
    pages = extracted.removesuffix("\f").split("\f")
    questions = ((3, "abc"), (4, "abc"), (5, "abcd"), (6, "abc"))
    headings = [f"Question {n} ({p})" for n, parts in questions for p in parts]
    assert len(pages) == 1 + len(headings)
    for page, heading in zip(pages[1:], headings, strict=True):
        lines = [line.strip() for line in page.splitlines() if line.strip()]
        # Running head, the part's heading with its item ID, its calculator rule, then nothing
        # but the running foot.
        assert lines[1].startswith(heading)
        assert lines[2] == "No calculator is permitted for this part."
        assert len(lines) == 4
    # The frame spans the text block: its sides run from under the heading to near the foot on
    # every part page.
    for number in range(2, len(pages) + 1):
        raster = subprocess.check_output(
            ["pdftoppm", "-gray", "-r", "72", "-f", str(number), "-singlefile", pdf]
        )
        _, size, _, pixels = raster.split(b"\n", 3)
        width, height = map(int, size.split())
        left = next(x for x in range(width) if pixels[(height // 2) * width + x] < 245)
        column = [pixels[y * width + left] < 245 for y in range(height)]
        assert sum(column) > height * 0.7, number


LEAKED = (
    r"The integral represents the volume of water added over the first \(12\) minutes, in litres."
)


def _edited_frq(
    tmp_path: Path, rubric: tuple[int, int, int], line: str,
    prompt: tuple[int, int, int] | None = None, added: str = "",
) -> Path:
    """fx-bc-frq with `line` as one rubric criterion (module, item, criterion indices) and, if
    `prompt` names a part (module, item, part indices), `added` appended to its student stem."""
    import shutil

    form = tmp_path / "fx-bc-frq"
    shutil.copytree(ROOT / "exams/fixtures/fx-bc-frq", form)
    plan = json.loads((form / "plan.json").read_text())
    if prompt:
        module, item, part = prompt
        stem = plan["modules"][module]["items"][item]["parts"][part]["stem"]
        stem.append({"type": "paragraph", "text": added})
    (form / "plan.json").write_text(json.dumps(plan, ensure_ascii=False))
    module, item, criterion = rubric
    mid = plan["modules"][module]["id"]
    keys = json.loads((form / f"keys/{mid}.json").read_text())
    criteria = keys[plan["modules"][module]["items"][item]["id"]]["scoring"]["criteria"]
    criteria[criterion]["text"] = line
    (form / f"keys/{mid}.json").write_text(json.dumps(keys, ensure_ascii=False))
    return form


def _leaking_frq(tmp_path: Path, prompt: str) -> Path:
    """fx-bc-frq with LEAKED as the rubric line for question 1 (b) and `prompt` added to its
    student stem."""
    return _edited_frq(tmp_path, (0, 0, 1), LEAKED, (0, 0, 1), prompt)


@pytest.mark.parametrize("prompt", [
    LEAKED,
    # The same line with its formula written as plain text, or spaced and set off differently.
    LEAKED.replace(r"\(12\)", "12"),
    LEAKED.replace(r"\(12\)", r"\( 12 \)").replace(" volume", "  volume"),
])
def test_rubric_text_with_math_in_a_prompt_is_refused_before_typesetting(tmp_path, prompt):
    """Review of #459: the extracted-text check could miss a rubric line with math, because the
    comparison kept the TeX delimiters that typesetting removes. Before typesetting, the authored
    text is compared with the keys, worked answers and rubric lines, math normalised alike."""
    from apcy.pdf.plan import documents
    from apcy.versioned import package_from_plan

    books = documents(*package_from_plan(_leaking_frq(tmp_path, prompt)))
    assert LEAKED in books["booklet-frq-a"].withheld
    with pytest.raises(ValueError, match="key or rubric"):
        books["booklet-frq-a"].check_withheld_source()
    # Section 2 prints question 1 as an earlier prompt, so its booklet is refused too.
    with pytest.raises(ValueError, match="key or rubric"):
        books["booklet-frq-b"].check_withheld_source()
    for name in ("sheet-frq-a", "responses-frq-a", "responses-frq-b"):
        books[name].check_withheld_source()
    # The worked key prints the line by design.
    books["review-frq-a"].check_withheld_source()


@pytest.mark.parametrize(("rubric", "line", "prompt", "added", "refused"), [
    # Review r2 of #459: a short result as question 1's rubric answer, and the same constant in
    # an unrelated part of question 6. Its TeX is 18 characters; what it says is "12".
    pytest.param((0, 0, 0), r"\(\frac{1}{\sqrt{2}}\)", (1, 3, 0),
                 r"Find the tangent line at \(x = \frac{1}{\sqrt{2}}\).", False,
                 id="short-constant"),
    # Question 3 (a)'s derivative as its rubric answer, which 3 (c) already integrates.
    pytest.param((1, 0, 0), r"\(\frac{2x}{x^2 + 1}\)", None, "", False, id="earlier-result"),
    # Review r1: a rubric sentence with inline math, copied into its prompt, is still refused.
    pytest.param((0, 0, 1), LEAKED, (0, 0, 1), LEAKED, True, id="rubric-sentence"),
])
def test_withheld_length_counts_content_not_tex(tmp_path, rubric, line, prompt, added, refused):
    """A key, worked answer or rubric line is tested for leaks only when what it says, without
    TeX syntax, reaches WITHHELD_MINIMUM. Short math results recur in ordinary prompts and are
    left to editorial review; sentences with or without math are still caught."""
    from apcy.pdf.plan import WITHHELD_MINIMUM, _comparable, _content, documents
    from apcy.versioned import package_from_plan

    manifest, assets = package_from_plan(_edited_frq(tmp_path, rubric, line, prompt, added))
    books = documents(manifest, assets)
    # Counted as TeX, the line would have been tested.
    assert len(_comparable(line)) >= WITHHELD_MINIMUM
    assert (len(_content(line)) >= WITHHELD_MINIMUM) is refused
    assert (line in books["booklet-frq-a"].withheld) is refused
    printed = [name for name, doc in books.items() if not name.startswith("review-")]
    if refused:
        for name in ("booklet-frq-a", "booklet-frq-b"):
            with pytest.raises(ValueError, match="key or rubric"):
                books[name].check_withheld_source()
    else:
        # The prompt really does repeat the answer's TeX.
        stems = [part["stem"] for module in assets["questions"].values()
                 for item in module["items"] for part in item["parts"]]
        assert any(_comparable(line) in _comparable(block["text"])
                   for stem in stems for block in stem if block["type"] == "paragraph")
        for name in printed:
            books[name].check_withheld_source()


def test_committed_plans_print_no_withheld_text():
    from apcy.pdf.plan import documents
    from apcy.versioned import package_from_plan

    for form in ("fx-bc-frq", "fx-bc-score", "fx-bc-timed", "fx-math", "fx-paper4", "fx-branch",
                 "fx-sat-routing"):
        for doc in documents(*package_from_plan(ROOT / f"exams/fixtures/{form}")).values():
            doc.check_withheld_source()


def test_sat_math_reference_requires_sat1_math_permission_and_is_in_inventory():
    from apcy.pdf import _plan_inventory, plan
    from apcy.sat_reference import SECTIONS, markdown

    manifest = {
        "profile": {"id": "sat/1"},
        "plan": {"program": "sat", "form": "sat-1", "title": "SAT 1", "modules": [
            {
                "id": "m1", "minutes": 35, "directions": [], "includes": [],
                "tools": {"calculator": {"mode": "off"}, "reference": True},
            },
        ], "slots": []},
    }
    assets = {"questions": {"m1": {"items": []}}, "answers": {"m1": {"items": {}}},
              "route-keys": {}}
    books = plan.documents(manifest, assets)
    assert sum(len(rows) for _, rows in SECTIONS) == 14
    assert "math-reference" in books
    assert "math-reference.pdf" in _plan_inventory(books)
    doc = books["math-reference"]
    for heading, rows in SECTIONS:
        assert heading in doc.sources
        for row in rows:
            for value in row:
                assert value in markdown() and value in doc.sources
    for form in ("sat-2", "sat-3", "sat-4", "sat-5"):
        other = {**manifest, "plan": {**manifest["plan"], "form": form}}
        assert "math-reference" in plan.documents(other, assets)

    for changed in (
        {**manifest, "profile": {"id": "sat/2"}},
        {**manifest, "plan": {**manifest["plan"], "form": "fx-sat-routing"}},
        {**manifest, "plan": {**manifest["plan"], "modules": [
            {
                "id": "m1", "minutes": 35, "directions": [], "includes": [],
                "tools": {"calculator": {"mode": "off"}, "reference": False},
            },
        ]}},
    ):
        assert "math-reference" not in plan.documents(changed, assets)


def test_render_and_check_report_rubric_text_with_math(tmp_path, capsys):
    if not os.environ.get("APCY_PDF_PROOFS"):
        pytest.skip("set APCY_PDF_PROOFS to enable PDF proof tests")
    from apcy.pdf import render

    form = _leaking_frq(tmp_path, LEAKED)
    output = tmp_path / "proof"
    assert render(form, output, "a4", check=False) == 1
    checks = json.loads((output / "render-check.json").read_text())["checks"]
    refused = [(row["check"], row["subject"]) for row in checks if not row["ok"]]
    assert ("leak", "booklet-frq-a source") in refused
    assert ("leak", "booklet-frq-b source") in refused
    capsys.readouterr()
    assert render(form, output, "a4", check=True) == 1
    assert "FAIL leak booklet-frq-a source" in capsys.readouterr().err


# ADR 0008 (#448): v2 figures in print.
FIGURE_FORM = ROOT / "exams/fixtures/fx-figure"


def _figure_documents(source=FIGURE_FORM):
    from apcy.pdf.plan import documents
    from apcy.svg_safe import check_svg
    from apcy.versioned import package_with_figures

    manifest, assets, staged = package_with_figures(source)
    sizes = {}
    for src, data in staged.items():
        drawing = check_svg(data, src)
        sizes[src] = (drawing.width, drawing.height)
    return manifest, assets, staged, documents(manifest, assets, sizes)


def _figure_latex(doc):
    return "".join(node["c"][1] for node in doc.inlines if node["t"] == "RawInline")


def _figure_words(doc):
    return "".join(
        node["c"] if node["t"] == "Str" else " " if node["t"] == "Space" else ""
        for node in doc.inlines
    )


def test_figures_print_in_the_question_booklet_only_at_their_own_size():
    manifest, assets, _, books = _figure_documents()
    single, panels, data, part, chart = (
        "figures/graph-single.svg", "figures/graph-panels.svg",
        "figures/data-two-panel.svg", "figures/part-velocity.svg", "figures/sign-chart.svg",
    )
    # 0.75 pt per user unit; the caption goes in the same box as the drawing.
    first, second = _figure_latex(books["booklet-m1"]), _figure_latex(books["booklet-m2"])
    captioned = r"\planfigure{figures/graph-single.svg.pdf}{270.000}{240.000}{\planfigurecaption{"
    assert captioned in first
    assert r"\planfigure{figures/graph-panels.svg.pdf}{360.000}{285.000}{}" in first
    assert r"\planfigure{figures/part-velocity.svg.pdf}{300.000}{234.000}{}" in second
    # A small drawing prints at its own size too, never scaled up.
    assert r"\planfigure{figures/sign-chart.svg.pdf}{120.000}{48.000}{}" in second
    assert books["booklet-m1"].figures == {single, panels, data}
    # The written question's passage and part figures, and the included prompts' figures under
    # "Earlier prompts".
    assert books["booklet-m2"].figures == {single, panels, data, part, chart}
    for name, doc in books.items():
        if not name.startswith("booklet-"):
            assert doc.figures == set() and r"\planfigure" not in _figure_latex(doc), name
    # Alt text and long descriptions are for the screen; captions print.
    figures = [
        block
        for asset in assets["questions"].values()
        for item in asset["items"]
        for blocks in [
            item["stem"], item.get("passage", []), *(p["stem"] for p in item.get("parts", []))
        ]
        for block in blocks
        if block["type"] == "figure"
    ]
    for doc in books.values():
        words = _figure_words(doc)
        for block in figures:
            assert block["alt"] not in words
            for paragraph in block["long_description"].split("\n"):
                assert paragraph not in words
    assert "Figure 1. The graph of f" in _figure_words(books["booklet-m1"])
    assert "Figure 1. The graph of f" in books["booklet-m1"].sources
    assert sorted(manifest["figures"]) == sorted({single, panels, data, part, chart})


@pytest.mark.parametrize(
    "book, number, src",
    [("booklet-m1", 3, "data-two-panel"), ("booklet-m2", 4, "sign-chart")],
)
def test_a_figure_in_a_passage_prints_above_the_question(book, number, src):
    """#373 prints a passage above its question; the data graphic in fx-figure's third question
    and the sign chart in its written question print in place, between the two captions."""
    _, _, _, books = _figure_documents()
    latex = _figure_latex(books[book])
    question = latex.index(rf"\question{{{number}}}")
    passage = latex.index(r"\capline{PASSAGE}", question)
    figure = latex.index(rf"\planfigure{{figures/{src}.svg.pdf}}", question)
    assert passage < figure < latex.index(r"\capline{QUESTION}", question)


def test_a_figure_without_a_checked_size_does_not_print():
    from apcy.pdf.plan import documents
    from apcy.versioned import package_with_figures

    manifest, assets, _ = package_with_figures(FIGURE_FORM)
    message = "figure figures/graph-single.svg has no checked drawing size"
    with pytest.raises(ValueError, match=message):
        documents(manifest, assets)


def test_figure_proofs_render_check_and_stay_grey(tmp_path):
    if not os.environ.get("APCY_PDF_PROOFS"):
        pytest.skip("set APCY_PDF_PROOFS to enable PDF proof tests")
    import shutil

    from apcy.pdf import render

    proof = tmp_path / "proof"
    assert render(FIGURE_FORM, proof, "a4", check=False) == 0
    assert render(FIGURE_FORM, proof, "a4", check=True) == 0
    manifest, _, staged, books = _figure_documents()
    # The print plan records the figure inventory by digest.
    recorded = json.loads((proof / "print-plan.json").read_text())["figures"]
    assert recorded == manifest["figures"]
    # The caption stays on the drawing's page, and no alt text or description is printed.
    booklet = proof / "booklet-m1.pdf"
    info = subprocess.check_output(["pdfinfo", booklet], text=True)
    pages = int(re.search(r"Pages:\s+(\d+)", info)[1])
    for number in range(1, pages + 1):
        page = subprocess.check_output(
            ["pdftotext", "-f", str(number), "-l", str(number), booklet, "-"], text=True
        )
        if "Figure 1. The graph of f" in page:
            assert "y = f(x)" in page
            break
    else:
        pytest.fail("the caption is not printed")
    for name in books:
        extracted = subprocess.check_output(["pdftotext", proof / f"{name}.pdf", "-"], text=True)
        printed = re.sub(r"\s+", " ", extracted)
        assert "five marked points" not in printed, name
        assert "grid lines at every unit" not in printed, name
    # Every converted figure is grey: each pixel's three channels are equal.
    work = tmp_path / "work"
    (work / "staged").mkdir(parents=True)
    for src, data in staged.items():
        (work / "staged" / src).parent.mkdir(parents=True, exist_ok=True)
        (work / "staged" / src).write_bytes(data)
    prepare(work / "staged", set(staged), work)
    for src in staged:
        raster = subprocess.check_output(["pdftoppm", "-r", "50", work / f"{src}.pdf"])
        header = re.match(rb"P6\s+(\d+)\s+(\d+)\s+255\s", raster)
        pixels = raster[header.end():]
        triples = range(0, len(pixels), 3)
        assert all(pixels[i] == pixels[i + 1] == pixels[i + 2] for i in triples), src
    # A changed figure fails the check: the bytes are verified against the block's digest.
    changed = tmp_path / "fx-figure"
    shutil.copytree(FIGURE_FORM, changed)
    with (changed / "figures/graph-single.svg").open("ab") as handle:
        handle.write(b" ")
    assert render(changed, proof, "a4", check=True) == 1
