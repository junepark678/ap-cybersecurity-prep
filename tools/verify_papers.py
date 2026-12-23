#!/usr/bin/env python3
"""Check the expected offline print inventory and extracted PDF contents."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

SIZES = ("pdf-a4", "pdf-letter")
FAMILIES = ("sat", "bc", "exam")
SAT_MODULES = ("r1", "r2-lower", "r2-upper", "m1", "m2-lower", "m2-upper")
BC_MODULES = ("mcq-a", "mcq-b", "frq-a", "frq-b")
MODULE_COUNTS = {
    "r1": 27,
    "r2-lower": 27,
    "r2-upper": 27,
    "m1": 22,
    "m2-lower": 22,
    "m2-upper": 22,
    "mcq-a": 29,
    "mcq-b": 13,
    "frq-a": 2,
    "frq-b": 4,
}
EXPECTED_GROUPS = 110
LEGACY_QUESTIONS = 60


class VerificationError(ValueError):
    """A print artifact is missing or differs from its expected inventory."""


def run(args: list[str]) -> str:
    try:
        process = subprocess.run(args, text=True, capture_output=True, check=False)
    except OSError as exc:
        raise VerificationError(f"cannot run {args[0]}: {exc}") from exc
    if process.returncode:
        raise VerificationError(
            f"{args[0]} failed ({process.returncode}): {process.stderr.strip()}"
        )
    return process.stdout


def pdf_pages(path: Path) -> list[str]:
    if not path.is_file() or path.stat().st_size < 100:
        raise VerificationError(f"missing or empty PDF: {path.name}")
    info = run(["pdfinfo", str(path)])
    match = re.search(r"^Pages:\s+(\d+)\s*$", info, re.MULTILINE)
    if not match or int(match.group(1)) < 1:
        raise VerificationError(f"invalid page count in {path.name}")
    pages = run(["pdftotext", "-layout", str(path), "-"]).split("\f")
    if pages and not pages[-1].strip():
        pages.pop()
    if len(pages) != int(match.group(1)):
        raise VerificationError(f"page extraction mismatch in {path.name}")
    return pages


def expected_ids(form: str, module: str, count: int) -> list[str]:
    return [f"{form}-{module}-q{number:02d}" for number in range(1, count + 1)]


def id_sequence(text: str, form: str, module: str) -> list[str]:
    prefix = re.escape(f"{form}-{module}-q")
    return re.findall(prefix + r"\d{2}\b", text, re.IGNORECASE)


def verify_keys(
    form: Path, size: str, module: str, expected: list[str], unscored: set[str]
) -> None:
    folder = "package" if form.name.startswith("sat-") else "compiled"
    answers = form / folder / "answers" / f"{module}.js"
    try:
        # Read the literal JSON string in the package registration without executing JS.
        encoded = answers.read_text(encoding="utf-8").split("JSON.parse(", 1)[1]
        envelope = json.loads(json.JSONDecoder().raw_decode(encoded)[0])
        items = envelope["payload"]["items"]
        if envelope["kind"] != "answers" or not envelope["exam_id"].endswith("/" + form.name):
            raise VerificationError(f"{answers.name}: unexpected package identity")
        scored = [q for q in expected if q not in unscored]
        if sorted(items) != scored:
            raise VerificationError(f"{answers.name}: compiled answer inventory differs")
        keys = {} if module.startswith("frq") else {q: items[q]["key"] for q in scored}
    except (OSError, IndexError, KeyError, TypeError, json.JSONDecodeError) as exc:
        raise VerificationError(f"{module}: cannot read compiled answers: {exc}") from exc
    review = form / size / f"review-{module}.pdf"
    text = "\n".join(pdf_pages(review))
    if id_sequence(text, form.name, module) != expected:
        raise VerificationError(f"{review.name}: answer references missing or out of order")
    entries = re.findall(r"(?m)^\s*\d+\s+(\S+-q\d{2})\s*\n\s*([^\n]+)", text.replace("−", "-"))
    if keys:
        for q, line in entries:
            if q in unscored:
                if line.strip() != "Unscored practice item":
                    raise VerificationError(f"{review.name}: missing unscored label for {q}")
            elif line.strip() != f"Answer: {keys[q]}":
                raise VerificationError(f"{review.name}: printed keys differ at {q}: {line}")
        if [q for q, _ in entries] != expected:
            raise VerificationError(f"{review.name}: missing answer rows")


def verify_plan(form: Path, size: str, family: str) -> tuple[int, list[str]]:
    plan_path = form / size / "print-plan.json"
    try:
        data = json.loads(plan_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise VerificationError(f"cannot read {plan_path.name}: {exc}") from exc
    expected_modules = SAT_MODULES if family == "sat" else BC_MODULES
    modules = data.get("plan", {}).get("modules")
    if not isinstance(modules, list):
        raise VerificationError("print plan has no module list")
    found_modules = [module.get("id") for module in modules if isinstance(module, dict)]
    if found_modules != list(expected_modules):
        raise VerificationError(
            f"module inventory mismatch: expected {list(expected_modules)}, found {found_modules}"
        )

    report: list[str] = []
    for module in modules:
        module_id = module["id"]
        expected = expected_ids(form.name, module_id, MODULE_COUNTS[module_id])
        items = module.get("items")
        ids = [item.get("id") for item in items] if isinstance(items, list) else []
        if ids != expected:
            raise VerificationError(
                f"{module_id}: planned question IDs/count mismatch; expected {len(expected)} "
                f"sequential IDs, found {len(ids)} (first difference or swapped sheet ID)"
            )
        sheet = form / size / f"sheet-{module_id}.pdf"
        sheet_pages = pdf_pages(sheet)
        sheet_text = "\n".join(sheet_pages)
        if id_sequence(sheet_text, form.name, module_id) != expected:
            raise VerificationError(
                f"{sheet.name}: answer-sheet IDs missing, duplicated, or swapped; "
                f"expected {len(expected)} IDs for {module_id}"
            )
        if "Answer sheet" not in sheet_text or module_id not in sheet_text:
            raise VerificationError(f"{sheet.name}: missing answer-sheet/module label")

        booklet_path = form / size / f"booklet-{module_id}.pdf"
        booklet_pages = pdf_pages(booklet_path)
        booklet_text = "\n".join(booklet_pages)
        if id_sequence(booklet_text, form.name, module_id) != expected:
            raise VerificationError(f"{booklet_path.name}: question ID sequence/count mismatch")
        if re.search(r"(?i)answer\s*(key|guide)|correct\s+answer|答案", booklet_text):
            raise VerificationError(f"{booklet_path.name}: answer-key marker found")

        unscored = {item["id"] for item in items if item.get("pretest")}
        if len(unscored) != (2 if family == "sat" else 0):
            raise VerificationError(f"{module_id}: wrong number of unscored items")
        verify_keys(form, size, module_id, expected, unscored)
        dense_sheet = (
            max(range(len(sheet_pages)), key=lambda i: len(re.sub(r"\s", "", sheet_pages[i]))) + 1
        )
        dense_booklet = (
            max(range(len(booklet_pages)), key=lambda i: len(re.sub(r"\s", "", booklet_pages[i])))
            + 1
        )
        report.append(
            f"{form.name}/{size}/{module_id}: {len(expected)} questions; "
            f"sheet pages={len(sheet_pages)}, densest={dense_sheet}; "
            f"booklet pages={len(booklet_pages)}, densest={dense_booklet}"
        )
    return len(modules), report


def verify_exam(form: Path, size: str) -> tuple[int, list[str]]:
    try:
        package = json.loads((form / "compiled/package.json").read_text(encoding="utf-8"))
        alignment = package["answers"]["alignment"]
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        raise VerificationError(f"cannot read legacy answer inventory: {exc}") from exc
    if len(alignment) != LEGACY_QUESTIONS:
        raise VerificationError(
            f"legacy expected {LEGACY_QUESTIONS} questions, found {len(alignment)}"
        )

    answer_pages = pdf_pages(form / size / "answer-sheet.pdf")
    answer_text = "\n".join(answer_pages)
    # pdftotext -layout preserves the three printed columns on each row.
    # Check each column independently so swapping two rows cannot pass.
    row_pattern = re.compile(
        r"^[ \t]*(\d{1,2})[ \t]+A[ \t]+B[ \t]+C[ \t]+D[ \t]+"
        r"(\d{1,2})[ \t]+A[ \t]+B[ \t]+C[ \t]+D[ \t]+"
        r"(\d{1,2})[ \t]+A[ \t]+B[ \t]+C[ \t]+D[ \t]*$"
    )
    answer_row_marker = re.compile(r"\d{1,2}[ \t]+A[ \t]+B[ \t]+C[ \t]+D")
    rows = []
    malformed_row = False
    for line in answer_text.splitlines():
        match = row_pattern.fullmatch(line)
        if match:
            rows.append(tuple(map(int, match.groups())))
        elif answer_row_marker.search(line):
            malformed_row = True
    expected_rows = [(number, number + 20, number + 40) for number in range(1, 21)]
    if malformed_row or rows != expected_rows:
        raise VerificationError(
            "answer-sheet three-column rows missing, duplicated, or out of order: "
            "expected 1–20, 21–40, and 41–60 in layout order"
        )
    title = f"Practice Exam {form.name.split('-')[-1]}"
    if title not in answer_text or package.get("exam") != form.name:
        raise VerificationError("legacy answer-sheet form label mismatch")
    review = "\n".join(pdf_pages(form / size / "answer-key.pdf"))
    printed = re.findall(r"(?m)^\s*(\d+)\s+([ABCD])\s+", review)
    compiled = [(str(row["number"]), row["key"]) for row in package["answers"]["keys"]]
    if title not in review or printed != compiled or len(compiled) != LEGACY_QUESTIONS:
        raise VerificationError("legacy printed answer keys do not match the compiled form")
    section_i = "\n".join(pdf_pages(form / size / "section-i.pdf"))
    if title not in section_i:
        raise VerificationError("section-i.pdf: incorrect form label")
    try:
        source_question_numbers = [
            question["number"] for question in package["section1"]["questions"]
        ]
    except (KeyError, TypeError) as exc:
        raise VerificationError(f"legacy section-I question inventory is invalid: {exc}") from exc
    # Question headings sit at the left margin; indented numbered stimulus rows
    # are excluded. Compare in page reading order, preserving swaps.
    headings = [
        int(number)
        for number in re.findall(
            r"(?m)^ {0,1}(\d{1,2})(?=\s+(?:LOG\b|TABLE\b|FIGURE\b|TERMINAL\b|[A-Z]))",
            section_i,
        )
    ]
    if headings != source_question_numbers or len(source_question_numbers) != LEGACY_QUESTIONS:
        raise VerificationError("section-i.pdf: numbered question sequence differs from source")
    if re.search(r"(?i)answer\s*key|correct\s+answer", section_i):
        raise VerificationError("section-i.pdf: answer-key marker found")

    section_ii = "\n".join(pdf_pages(form / size / "section-ii.pdf"))
    try:
        source_ids = [source["id"] for source in package["section2"]["sources"]]
        part_ids = [f"{part['part']}({part['sub']})" for part in package["section2"]["parts"]]
    except (KeyError, TypeError) as exc:
        raise VerificationError(f"legacy section-II source inventory is invalid: {exc}") from exc
    printed_sources = re.findall(r"(?m)^\s*(S\d+)\s*/", section_ii)
    printed_parts = re.findall(r"(?m)^\s*Part\s+([A-E]\([ivx]+\))", section_ii)
    if printed_sources != source_ids:
        raise VerificationError("section-ii.pdf: source inventory differs from compiled form")
    if printed_parts != part_ids:
        raise VerificationError("section-ii.pdf: answer-part references differ from compiled form")
    for name, body in (("section-ii.pdf", section_ii),):
        if title not in body:
            raise VerificationError(f"{name}: incorrect form label")
        if re.search(r"(?i)answer\s*key|correct\s+answer", body):
            raise VerificationError(f"{name}: answer-key marker found")
    dense = max(range(len(answer_pages)), key=lambda i: len(re.sub(r"\s", "", answer_pages[i]))) + 1
    return 1, [
        f"{form.name}/{size}/answer-sheet: {LEGACY_QUESTIONS} questions; "
        f"pages={len(answer_pages)}, densest={dense}"
    ]


def verify(root: Path) -> tuple[list[str], list[str], int]:
    errors: list[str] = []
    report: list[str] = []
    groups = 0
    form_count = 0
    for family in FAMILIES:
        for number in range(1, 6):
            form = root / f"{family}-{number}"
            if not form.is_dir():
                errors.append(f"missing form {form.name}")
                continue
            form_count += 1
            for size in SIZES:
                try:
                    count, lines = (
                        verify_exam(form, size)
                        if family == "exam"
                        else verify_plan(form, size, family)
                    )
                except VerificationError as exc:
                    errors.append(f"{form.name}/{size}: {exc}")
                else:
                    groups += count
                    report.extend(lines)
    if form_count != 15:
        errors.append(f"form count mismatch: expected 15, found {form_count}")
    if groups != EXPECTED_GROUPS:
        errors.append(
            f"sheet group count mismatch: expected {EXPECTED_GROUPS} "
            "across A4/Letter, "
            f"verified {groups}"
        )
    return errors, report, groups


def main() -> int:
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
        print("usage: verify_papers.py ABSOLUTE_PRINT_ROOT", file=sys.stderr)
        return 2
    root = Path(sys.argv[1])
    if not root.is_dir():
        print("print root is not a directory", file=sys.stderr)
        return 2
    errors, report, groups = verify(root)
    print(f"verified sheet groups={groups}; expected={EXPECTED_GROUPS} across A4 and Letter")
    for line in report:
        print("OK " + line)
    if errors:
        for error in errors:
            print("FAIL " + error, file=sys.stderr)
        return 1
    print("PASS: structural checks completed; booklet scans and densest pages are reported")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
