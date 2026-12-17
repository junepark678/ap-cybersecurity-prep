"""Page composition. The student documents receive only the question package."""

from __future__ import annotations

from fractions import Fraction
from itertools import batched, groupby
from pathlib import Path

from apcy.package import question_part
from apcy.pdf.blocks import Document, Record, text
from apcy.yamlio import load_yaml


def page_breaks(path: Path, count: int) -> set[int]:
    if not path.exists():
        return set()
    layout = load_yaml(path)
    if not isinstance(layout, dict) or layout.keys() - {"break_before"}:
        raise ValueError(f"{path}: expected a mapping with optional break_before")
    breaks = layout.get("break_before", [])
    if not isinstance(breaks, list) or any(
        type(n) is not int or not 1 <= n <= count for n in breaks
    ):
        raise ValueError(f"{path}: break_before must list question numbers in 1..{count}")
    return set(breaks)


def question(doc: Document, item: Record) -> None:
    doc.line(r"\begin{unit}", rf"\question{{{item['number']}}}")
    if item["stimulus"] and "blocks" in item["stimulus"]:
        doc.blocks(item["stimulus"]["blocks"])
    doc.blocks(item["stem"])
    for key in "ABCD":
        doc.line(rf"\choice{{{key}}}")
        doc.blocks(item["options"][key])
    doc.line(r"\end{unit}")


def section_one(title: str, section: Record, breaks: set[int]) -> Document:
    questions = section["questions"]
    doc = Document(
        title,
        "Section I",
        "Multiple choice",
        f"{len(questions)} questions   /   {section['minutes']} minutes",
    )
    doc.blocks(section["directions"])
    stimuli = {s["id"]: s for s in section["stimuli"]}
    for ref, group in groupby(questions, key=lambda q: (q["stimulus"] or {}).get("ref")):
        items = list(group)
        if ref:
            stimulus = stimuli[ref]
            span = str(items[0]["number"])
            if len(items) > 1:
                span += f"–{items[-1]['number']}"
        # Keep the final pair together if possible, avoiding a lone last question.
        pair = (
            not ref
            and len(items) > 1
            and items[-1] is questions[-1]
            and items[-1]["number"] not in breaks
        )
        for i, item in enumerate(items):
            forced = item["number"] in breaks
            if forced:
                if ref and i:
                    doc.line(r"\end{questionset}")
                    doc.line(rf"\setpagebreak{{{span}}}")
                else:
                    doc.line(r"\newpage")
            if ref and (i == 0 or forced):
                doc.line(rf"\begin{{questionset}}{{{span}}}\begin{{unit}}")
                doc.line(
                    rf"\setlabel{{{span}}}{{", text("continued" if i else stimulus["title"]), "}"
                )
                if not i:
                    doc.blocks(stimulus["blocks"])
                doc.line(r"\end{unit}")
            if pair and i == len(items) - 2:
                doc.line(r"\begin{unit}")
            question(doc, item)
        if pair:
            doc.line(r"\end{unit}")
        if ref:
            doc.line(r"\end{questionset}")
    return doc


def part_name(part: Record) -> str:
    return "Part " + part["part"] + (f"({part['sub']})" if part["sub"] else "")


def points(part: Record) -> str:
    return f"{part['points']} point" + ("s" if part["points"] != 1 else "")


def section_two(title: str, section: Record) -> Document:
    doc = Document(
        title,
        "Section II",
        "Free response",
        f"{len(section['sources'])} sources   /   {section['minutes']} minutes",
    )
    doc.blocks(section["directions"])
    doc.line(r"Write each response on the page marked with its part.\par")
    for i, source in enumerate(section["sources"]):
        if i and i % 3 == 0:
            doc.line(r"\newpage")
        doc.line(r"\begin{unit}\subhead{", text(source["id"] + "   /   " + source["title"]), "}{}")
        doc.blocks(source["blocks"])
        doc.line(r"\vskip6pt\hairline\end{unit}")
    for part in section["parts"]:
        doc.line(r"\newpage\heading{", text(part_name(part)), "}{", text(points(part)), "}")
        doc.line(r"\labeltext{", text(part["verb"]), r"}\par")
        doc.blocks(part["prompt"])
        doc.line(r"\response")
    return doc


def answer_sheet(title: str, count: int) -> Document:
    doc = Document(title, "Section I", "Answer sheet", "Multiple choice")
    doc.line(
        r"\vskip9pt\labeltext{Name}\enspace\hrulefill\qquad"
        r"\labeltext{Date}\enspace\rule{32mm}{.4pt}\par\vskip8pt"
    )
    doc.line(
        "Fill one circle per question. ",
        text(f"Use rows 1 to {count} for this exam."),
        r"\par\vskip12pt",
    )
    for start in range(1, 61, 20):
        if start > 1:
            doc.line(r"\hfill")
        doc.line(
            r"\begin{minipage}[t]{.303\linewidth}",
            rf"\labeltext{{QUESTIONS {start}–{start + 19}}}\par\vskip5pt\hairline",
        )
        for n in range(start, start + 20):
            doc.line(
                rf"\par\vskip9pt\makebox[25pt][l]{{\sffamily\bfseries {n}}}",
                r"\hfill".join(rf"\bubble{{{letter}}}" for letter in "ABCD"),
                r"\kern3pt",
            )
            if n % 5 == 0:
                doc.line(r"\par\vskip6pt\hairline")
        doc.line(r"\end{minipage}")
    return doc


def answer_key(title: str, answers: Record) -> Document:
    doc = Document(title, "Section I   /   Review", "Answer key", "Alignment by question")
    rows = [
        [str(k["number"]), k["key"], a["skill"], a["lo"], a["topic"], a["difficulty"]]
        for k, a in zip(answers["keys"], answers["alignment"], strict=True)
    ]
    for i, group in enumerate(batched(rows, 30)):
        if i:
            doc.line(r"\newpage")
        doc.line(rf"\subhead{{Questions {group[0][0]}–{group[-1][0]}}}{{}}")
        doc.grid(["Question", "Key", "Skill", "LO", "Topic", "Difficulty"], group)
    return doc


def explanations(title: str, answers: Record) -> Document:
    doc = Document(title, "Section I   /   Review", "Explanations", "Evidence by option")
    for key, item in zip(answers["keys"], answers["explanations"], strict=True):
        doc.line(
            r"\begin{unit}\subhead{Question ", str(item["number"]), "}{Answer ", key["key"], "}"
        )
        doc.blocks(item["explanation"])
        for letter in "ABCD":
            doc.line(rf"\choice{{{letter}}}", text(item["option_evidence"][letter]), r"\par")
        doc.line(r"\vskip6pt\hairline\end{unit}")
    return doc


def guidelines(title: str, parts: list[Record]) -> Document:
    doc = Document(
        title,
        "Section II   /   Review",
        "Scoring guidelines",
        f"{sum(p['points'] for p in parts)} points",
    )
    for part in parts:
        doc.line(r"\begin{unit}\subhead{", text(part_name(part)), "}{", text(points(part)), "}")
        for rule in part["earn_rules"]:
            doc.line(rf"\choice{{+{rule['points']}}}", text(rule["text"]), r"\par")
        for rule in part["no_earn_rules"]:
            doc.line(r"\choice{0}", text(rule["text"]), r"\par")
        doc.line(r"\capline{MODEL RESPONSE}{}")
        doc.blocks(part["model_response"])
        for kind, label in [("earn_examples", "Earns credit"), ("no_earn_examples", "No credit")]:
            for example in part[kind]:
                doc.line(r"\labeltext{", label, r"}\quad ", text(example), r"\par")
        if part["evidence_rows"]:
            rows = (f"{r['source']} row {r['row']}" for r in part["evidence_rows"])
            doc.line(r"\labeltext{Evidence}\quad ", text(", ".join(rows)), r"\par")
        if part["notes"]:
            doc.line(r"\labeltext{Scorer note}\quad ", text(part["notes"]), r"\par")
        doc.line(r"\vskip9pt\hairline\end{unit}")
    return doc


def composite(correct: int, points: int) -> Fraction:
    return correct * Fraction(70, 60) + points * Fraction(30, 14)


def worksheet(title: str, mini: bool) -> Document:
    doc = Document(title, "Review", "Score worksheet", "Full exam   /   100%")
    doc.line(
        r"\subhead{Calculate your composite}{}"
        r"Count one correct answer per match on the answer key. Add the points earned "
        r"under the scoring guidelines. Keep both fractions exact until the final step.\par"
    )
    doc.line(r"\vskip10pt{\large\bfseries MCQ correct × 70/60 + FRQ points × 30/14\par}")
    if mini:
        doc.line(
            r"The short fixture has fewer questions and points. Use the worked examples "
            r"to practise the full exam calculation.\par"
        )
    doc.line(r"\vskip18pt\subhead{Record your totals}{}")
    doc.grid(
        ["Section", "Raw score", "Weight", "Contribution"],
        [
            ["I    Multiple choice", "________ / 60", "70%", "________"],
            ["II   Free response", "________ / 14", "30%", "________"],
        ],
    )
    doc.line(r"\vskip16pt\labeltext{Composite}\quad\rule{32mm}{.4pt}\enspace\%\par")
    doc.line(r"\vskip24pt\subhead{Worked examples}{Rounded to two decimals}")
    doc.grid(
        ["MCQ correct", "FRQ points", "Composite"],
        [
            [f"{c} / 60", f"{p} / 14", f"{composite(c, p):.2f}%"]
            for c, p in [(0, 0), (37, 9), (60, 14)]
        ],
    )
    doc.line(
        r"\vskip16pt\hairline\vskip6pt"
        r"No official cut scores exist for this practice exam.\par"
    )
    return doc


def documents(package: Record, layout: Path) -> dict[str, Document]:
    student = question_part(package)
    title, first = student["title"], student["section1"]
    count = len(first["questions"])
    answers = package["answers"]
    return {
        "section-i": section_one(title, first, page_breaks(layout, count)),
        "section-ii": section_two(title, student["section2"]),
        "answer-sheet": answer_sheet(title, count),
        "answer-key": answer_key(title, answers),
        "explanations": explanations(title, answers),
        "scoring-guidelines": guidelines(title, answers["scoring"]["parts"]),
        "score-worksheet": worksheet(title, count != 60),
    }
