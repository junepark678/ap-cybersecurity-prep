"""Read-only preflight of TeX logs, final PDFs and the printed answer key."""

from __future__ import annotations

import csv
import hashlib
import re
import subprocess
import unicodedata
from pathlib import Path

from apcy.content_text import collapse
from apcy.pdf.plan import PlanDocument
from apcy.pdf.report import Report
from apcy.pdf.student import STUDENT_DOCUMENTS, PrivateMaterial, check_sheet
from apcy.pdf.study import StudyDocument
from apcy.pdf.study_checks import inspect_study

FONTS = Path(__file__).parent / "fonts"
FONT_NAMES = {p.stem.replace("RegularIt", "It") for p in FONTS.glob("*.otf")}


def check_log(log: str) -> None:
    errors = re.findall(
        r"^(?:!|.*?\bError:|Missing character:|.*?Fatal error).*", log, re.MULTILINE
    )
    for match in re.finditer(r"Overfull\s+\\[hv]box\s+\(([\d.]+)pt[^)]*\)", log):
        if float(match[1]) > 2:
            errors.append(match[0])
    if errors:
        raise ValueError("\n".join(errors))
    if "Output written on " not in log:
        raise ValueError("incomplete LaTeX log")


def check_text(value: str) -> None:
    for char in value:
        if char != "\n" and (char == "\ufffd" or unicodedata.category(char) in {"Cc", "Co"}):
            raise ValueError(f"invalid character U+{ord(char):04X} in text layer")


def check_fonts(report: str, *, math: bool = False) -> None:
    rows = report.splitlines()[2:]
    if not rows or not (FONTS / "OFL.txt").is_file():
        raise ValueError("missing fonts or font licence")
    for row in rows:
        fields = row.split()
        if len(fields) < 7:
            raise ValueError(f"invalid pdffonts row: {row}")
        name = fields[0].split("+")[-1]
        allowed = FONT_NAMES | ({"LatinModernMath-Regular"} if math else set())
        if name not in allowed or fields[-5] != "yes" or fields[-3] != "yes":
            raise ValueError(f"unexpected, unembedded or unmapped font: {row}")


def check_info(info: str, paper: str) -> None:
    for line in info.splitlines():
        name, _, value = line.partition(":")
        if name in {"Author", "Creator", "CreatorTool", "Producer"}:
            if value.strip() not in {"", "Practice"}:
                raise ValueError(f"non-neutral PDF metadata: {line}")
        if name == "Metadata Stream" and value.strip() != "no":
            raise ValueError("unexpected PDF metadata stream")
    if f"({paper.lower()})" not in info.lower():
        raise ValueError(f"expected {paper} paper")


def check_key(content: str, key_file: Path) -> None:
    with key_file.open(encoding="utf-8", newline="") as source:
        expected = [(row.get("question"), row.get("key")) for row in csv.DictReader(source)]
    rows = re.findall(r"^[ \t]*(\d+)[ \t]+([A-D])\b", content, re.MULTILINE)
    if not expected or rows != expected:
        raise ValueError("printed key differs from key.csv")


def check_worksheet(content: str) -> None:
    flat = collapse(content)
    if "MCQ correct × 70/60 + FRQ points × 30/14" not in map(collapse, content.splitlines()):
        raise ValueError("incorrect full-exam composite formula")
    if "No official cut scores exist" not in flat:
        raise ValueError("missing cut-score statement")
    # Independent of the renderer. The partial score is exactly 2623/42.
    rows = re.findall(r"\b\d+ / \d+ \d+ / \d+ \d+\.\d+%", flat)
    if rows != ["0 / 60 0 / 14 0.00%", "37 / 60 9 / 14 62.45%", "60 / 60 14 / 14 100.00%"]:
        raise ValueError(f"incorrect worked examples: {rows}")


def inspect(
    pdf: Path, paper: str, material: PrivateMaterial | StudyDocument | PlanDocument, report: Report
) -> list[dict]:
    def poppler(*args: str) -> str:
        return subprocess.check_output(args).decode("utf-8")

    with report.check("latex", pdf.name):
        check_log(pdf.with_suffix(".log").read_text(encoding="utf-8"))
    info = ""
    with report.check("metadata", pdf.name):
        info = poppler("pdfinfo", str(pdf))
        check_info(info, paper)
    with report.check("fonts", pdf.name):
        math = isinstance(material, PlanDocument) or (
            isinstance(material, StudyDocument) and material.has_math
        )
        check_fonts(poppler("pdffonts", str(pdf)), math=math)
    texts = []
    with report.check("text", pdf.name):
        pages = poppler("pdftotext", "-layout", "-eol", "unix", str(pdf), "-")
        texts = pages.removesuffix("\f").split("\f")
        if not re.search(rf"^Pages:\s+{len(texts)}$", info, re.MULTILINE):
            raise ValueError("text layer page count differs from pdfinfo")
        for number, content in enumerate(texts, 1):
            check_text(content)
            if not content.strip():
                raise ValueError(f"page {number} has no text")
    if not texts:
        return []
    content = "\n".join(texts)
    if isinstance(material, StudyDocument):
        inspect_study(pdf, material, texts, report)
    elif isinstance(material, PlanDocument):
        with report.check("references", pdf.name):
            material.check_references(content)
        with report.check("leak", pdf.name):
            material.check_withheld(content)
    elif pdf.stem in STUDENT_DOCUMENTS:
        with report.check("leak", pdf.name):
            material.check(content)
    if pdf.stem == "answer-sheet":
        with report.check("sheet", pdf.name):
            check_sheet(content)
    elif pdf.stem == "answer-key":
        with report.check("key", pdf.name):
            check_key(content, pdf.with_name("key.csv"))
    elif pdf.stem == "score-worksheet":
        with report.check("worksheet", pdf.name):
            check_worksheet(content)
    return [
        {
            "document": pdf.name,
            "page": number,
            "sha256": hashlib.sha256(content.encode()).hexdigest(),
        }
        for number, content in enumerate(texts, 1)
    ]
