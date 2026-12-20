"""Proofs for the v2 print path and its shared formula corpus."""

import json
import os
import re
import subprocess
from pathlib import Path

import pytest
from apcy.pdf import prepare, typeset
from apcy.pdf.checks import inspect
from apcy.pdf.plan import PlanDocument, _key, _points, formula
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
