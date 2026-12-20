"""Proofs for the v2 print path and its shared formula corpus."""

import json
import os
import re
import subprocess
from pathlib import Path

import pytest
from apcy.pdf import prepare, typeset
from apcy.pdf.checks import inspect
from apcy.pdf.plan import PlanDocument, formula
from apcy.pdf.report import Report
from apcy.pdf.study import StudyDocument

ROOT = Path(__file__).resolve().parents[1]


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
