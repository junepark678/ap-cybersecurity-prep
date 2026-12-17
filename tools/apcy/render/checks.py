"""Read-only render checks over a finished PDF directory.

Every check reads the PDFs, their LaTeX logs and the exam records; none writes anything except the
caller's report. Any failure makes `apcy render` and `apcy render-check` exit non-zero.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from apcy.render import fonts, score
from apcy.render.documents import DOCUMENTS, STUDENT_DOCUMENTS, plain_text

NEUTRAL = "apcy render"
OVERFULL_LIMIT_PT = 2.0
# pdfinfo keys that must be absent: the only document information allowed is the neutral
# creator and producer.
FORBIDDEN_INFO = ("Title", "Subject", "Keywords", "Author", "CreationDate", "ModDate")
# Characters that must not reach the text layer: the replacement character, private-use code
# points and control characters other than tab, line feed, form feed and carriage return.
BAD_CHARACTER = re.compile(
    "[�-\U000f0000-\U000ffffd\U00100000-\U0010fffd\x00-\x08\x0b\x0e-\x1f\x7f-\x9f]"
)
OVERFULL = re.compile(r"^Overfull \\([hv])box \((\d+(?:\.\d+)?)pt too (?:wide|high)\)(.*)$")
MISSING = re.compile(r"^Missing character: .*$")
KEY_ROW = re.compile(r"^\s*(\d{1,3})\s+([A-D])\s+[1-5]\s")
# A line that looks like a row of a key table: a number, then one letter A-D that is not followed
# by another lone letter (an answer-sheet row prints all four).
KEY_LIKE = re.compile(r"^\s*(\d{1,3})\s+([A-D])(?!\s+[A-D](?:\s|$))(?:\s|$)")
WORKED_ROW = re.compile(r"(\d+) of (\d+)\s+(\d+\.\d+)\s+(\d+) of (\d+)\s+(\d+\.\d+)\s+(\d+\.\d+)")
MIN_SNIPPET = 16


@dataclass
class Report:
    lines: list[str] = field(default_factory=list)
    failures: int = 0

    def ok(self, check: str, subject: str, note: str = "") -> None:
        self.lines.append(f"PASS {check} {subject}" + (f": {note}" if note else ""))

    def fail(self, check: str, subject: str, message: str) -> None:
        self.failures += 1
        self.lines.append(f"FAIL {check} {subject}: {message}")

    def text(self) -> str:
        verdict = "ok" if not self.failures else f"{self.failures} failure(s)"
        return "\n".join(self.lines + [f"render check: {verdict}"]) + "\n"


# ---------------------------------------------------------------------------- tool wrappers


def _run(command: list[str]) -> str:
    return subprocess.run(command, capture_output=True, text=True, check=True).stdout


def page_texts(pdf: Path) -> list[str]:
    """The text layer of each page, as pdftotext -layout extracts it."""
    output = subprocess.run(
        ["pdftotext", "-enc", "UTF-8", "-layout", str(pdf), "-"],
        capture_output=True,
        check=True,
    ).stdout.decode("utf-8")
    pages = output.split("\f")
    if pages and pages[-1] == "":
        pages.pop()
    return pages


def pdf_info(pdf: Path) -> dict[str, str]:
    info: dict[str, str] = {}
    for line in _run(["pdfinfo", str(pdf)]).splitlines():
        key, _, value = line.partition(":")
        info[key.strip()] = value.strip()
    return info


def pdf_fonts(pdf: Path) -> list[tuple[str, str]]:
    """(name, embedded) for each font pdffonts lists."""
    rows = []
    lines = _run(["pdffonts", str(pdf)]).splitlines()[2:]
    for line in lines:
        parts = line.split()
        if len(parts) < 7:
            continue
        # name type... encoding emb sub uni object generation: count from the right.
        rows.append((parts[0], parts[-5]))
    return rows


def pages_manifest(pdf_dir: Path) -> dict[str, Any]:
    """pages.json: the SHA-256 of each page's extracted text, documents in their fixed order."""
    pages = []
    for name in DOCUMENTS:
        pdf = pdf_dir / f"{name}.pdf"
        for number, page in enumerate(page_texts(pdf), start=1):
            digest = hashlib.sha256(page.encode("utf-8")).hexdigest()
            pages.append({"document": pdf.name, "page": number, "sha256": digest})
    return {"pages": pages}


def dumps_manifest(manifest: dict[str, Any]) -> str:
    return json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"


# ---------------------------------------------------------------------------- parsers


def log_problems(log: str) -> tuple[list[str], list[str], list[str]]:
    """(errors, missing glyphs, overfull boxes above the limit) found in a LaTeX log."""
    errors, missing, overfull = [], [], []
    for line in log.splitlines():
        if line.startswith("! ") or re.match(r"^\S+:\d+: ", line):
            errors.append(line)
        elif MISSING.match(line):
            missing.append(line)
        else:
            match = OVERFULL.match(line)
            if match and float(match.group(2)) > OVERFULL_LIMIT_PT:
                overfull.append(line)
    # Measured blocks are typeset twice, so the same message can appear twice.
    return _unique(errors), _unique(missing), _unique(overfull)


def _unique(lines: list[str]) -> list[str]:
    return list(dict.fromkeys(lines))


def bad_characters(text: str) -> list[str]:
    return sorted({f"U+{ord(char):04X}" for char in BAD_CHARACTER.findall(text)})


def info_problems(info: dict[str, str]) -> list[str]:
    problems = []
    for key in ("Creator", "Producer"):
        if info.get(key, "") != NEUTRAL:
            problems.append(f"{key} is {info.get(key, '')!r}, expected {NEUTRAL!r}")
    for key in FORBIDDEN_INFO:
        if info.get(key):
            problems.append(f"{key} is set ({info[key]!r})")
    if info.get("Metadata Stream", "no") != "no":
        problems.append("an XMP metadata stream is present")
    return problems


def key_rows(text: str) -> list[tuple[int, str]]:
    return [(int(m.group(1)), m.group(2)) for m in map(KEY_ROW.match, text.splitlines()) if m]


def expected_keys(key_csv: bytes) -> dict[int, str]:
    reader = csv.DictReader(io.StringIO(key_csv.decode("utf-8")))
    return {int(row["question"]): row["key"] for row in reader}


def worked_rows(text: str) -> list[tuple[str, ...]]:
    return [match.groups() for match in WORKED_ROW.finditer(text)]


def _normal(text: str) -> str:
    return " ".join(text.split())


def _blocks_text(blocks: Any) -> list[str]:
    """Paragraph-sized strings from blocks: paragraphs, list items, captions, cells, code lines."""
    found: list[str] = []
    if isinstance(blocks, dict):
        kind = blocks.get("type")
        if kind == "paragraph":
            found.append(plain_text(blocks["text"]))
        elif kind == "list":
            found.extend(plain_text(item) for item in blocks["items"])
        for key in ("body", "blocks"):
            if key in blocks:
                found.extend(_blocks_text(blocks[key]))
    elif isinstance(blocks, list):
        for block in blocks:
            found.extend(_blocks_text(block))
    return found


def leak_material(
    package: dict[str, Any], records: tuple[Any, list[dict[str, Any]], Any, dict[str, Any]]
) -> tuple[list[str], list[str]]:
    """(text snippets, codes) that must never appear in a student document."""
    _, items, _, frq = records
    answers = package["answers"]
    snippets: list[str] = []
    for entry in answers["explanations"]:
        snippets.extend(_blocks_text(entry["explanation"]))
        snippets.extend(entry["option_evidence"].values())
    for part in answers["scoring"]["parts"]:
        snippets.extend(_blocks_text(part["model_response"]))
        snippets.extend(plain_text(rule["text"]) for rule in part["earn_rules"])
        snippets.extend(plain_text(rule["text"]) for rule in part["no_earn_rules"])
        snippets.extend(plain_text(example) for example in part["earn_examples"])
        snippets.extend(plain_text(example) for example in part["no_earn_examples"])
        if part.get("notes"):
            snippets.append(part["notes"])
    for item in items:
        if item.get("review_note"):
            snippets.append(item["review_note"])
        if item.get("runner_up"):
            snippets.append(item["runner_up"]["why"])
    codes: set[str] = set()
    for row in answers["alignment"]:
        codes.update([row["lo"], row["skill"], *row["ek"]])
    for part in answers["scoring"]["parts"]:
        codes.update([part["skill"], *part["lo"]])
    unique = sorted({_normal(s) for s in snippets if len(_normal(s)) >= MIN_SNIPPET})
    return unique, sorted(codes)


def leaks(text: str, snippets: list[str], codes: list[str], keys: dict[int, str]) -> list[str]:
    found = []
    flat = _normal(text)
    joined = _normal(re.sub(r"-\n\s*", "", text))
    for snippet in snippets:
        if snippet in flat or snippet in joined:
            found.append(f"answer material {snippet[:60]!r}")
    for code in codes:
        if re.search(rf"(?<![\w.]){re.escape(code)}(?!\w|\.\w)", text):
            found.append(f"alignment code {code}")
    matches = [m for m in map(KEY_LIKE.match, text.splitlines()) if m]
    agreeing = [m for m in matches if keys.get(int(m.group(1))) == m.group(2)]
    if len(agreeing) >= 3:
        found.append(f"a key table ({len(agreeing)} rows that match the key)")
    return found


# ---------------------------------------------------------------------------- the checks


def run(
    pdf_dir: Path,
    package: dict[str, Any],
    records: tuple[Any, list[dict[str, Any]], Any, dict[str, Any]],
    key_csv: bytes,
) -> Report:
    report = Report()
    texts: dict[str, list[str]] = {}
    for name in DOCUMENTS:
        pdf = pdf_dir / f"{name}.pdf"
        log_path = pdf_dir / "logs" / f"{name}.log"
        if not log_path.is_file():
            report.fail("latex", pdf.name, f"no LaTeX log at {log_path}")
        else:
            errors, missing, overfull = log_problems(
                log_path.read_text(encoding="utf-8", errors="replace")
            )
            if errors:
                report.fail("latex", pdf.name, "; ".join(errors[:5]))
            else:
                report.ok("latex", pdf.name)
            if missing:
                report.fail("glyphs", pdf.name, "; ".join(missing[:5]))
            else:
                report.ok("glyphs", pdf.name)
            if overfull:
                report.fail("overfull", pdf.name, "; ".join(overfull[:5]))
            else:
                report.ok("overfull", pdf.name, f"no box above {OVERFULL_LIMIT_PT} pt")
        if not pdf.is_file():
            report.fail("output", pdf.name, "missing")
            continue
        texts[name] = page_texts(pdf)
        info = pdf_info(pdf)
        if int(info.get("Pages", "0")) != len(texts[name]):
            report.fail("text", pdf.name, "page count differs between pdfinfo and pdftotext")
        bad = bad_characters("".join(texts[name]))
        if bad:
            report.fail("text", pdf.name, "text layer contains " + ", ".join(bad))
        else:
            report.ok("text", pdf.name, f"{len(texts[name])} page(s)")
        problems = info_problems(info)
        if problems:
            report.fail("metadata", pdf.name, "; ".join(problems))
        else:
            report.ok("metadata", pdf.name, f"creator and producer {NEUTRAL!r} only")
        font_rows = pdf_fonts(pdf)
        font_problems = [
            f"{font} not embedded" for font, embedded in font_rows if embedded != "yes"
        ] + [
            f"{font} has no vendored, licensed file"
            for font, _ in font_rows
            if fonts.licensed_file(font) is None
        ]
        if font_problems:
            report.fail("fonts", pdf.name, "; ".join(font_problems))
        else:
            names = sorted({fonts.base_name(font) for font, _ in font_rows})
            report.ok("fonts", pdf.name, "embedded and licensed: " + ", ".join(names))

    keys = expected_keys(key_csv)
    if "answer-key" in texts:
        found = key_rows("\n".join(texts["answer-key"]))
        if dict(found) != keys or len(found) != len(keys):
            missing = sorted(set(keys) - {number for number, _ in found})
            wrong = sorted(n for n, k in found if keys.get(n) not in (None, k))
            report.fail(
                "key",
                "answer-key.pdf",
                f"key table differs from key.csv (rows {len(found)}, expected {len(keys)}; "
                f"missing {missing}; different {wrong})",
            )
        else:
            report.ok("key", "answer-key.pdf", f"{len(found)} rows equal key.csv")

    snippets, codes = leak_material(package, records)
    for name in STUDENT_DOCUMENTS:
        if name not in texts:
            continue
        found = leaks("\n".join(texts[name]), snippets, codes, keys)
        if found:
            report.fail("leak", f"{name}.pdf", "; ".join(found[:5]))
        else:
            report.ok("leak", f"{name}.pdf", "no key table, explanation, LO/skill tag or note")

    if "score-worksheet" in texts:
        questions = len(package["section1"]["questions"])
        max_points = sum(part["points"] for part in package["section2"]["parts"])
        expected = [tuple(_worked(row)) for row in score.worked_rows(questions, max_points)]
        text = "\n".join(texts["score-worksheet"])
        found_rows = worked_rows(text)
        formula = score.formula_text(questions, max_points)
        if found_rows != expected or formula not in _normal(text):
            report.fail(
                "worksheet",
                "score-worksheet.pdf",
                f"worked rows {found_rows} or formula differ from {expected} / {formula!r}",
            )
        else:
            report.ok("worksheet", "score-worksheet.pdf", "formula and three worked rows exact")

    manifest_path = pdf_dir / "pages.json"
    if len(texts) == len(DOCUMENTS):
        expected_manifest = pages_manifest(pdf_dir)
        if not manifest_path.is_file():
            report.fail("pages", "pages.json", "missing")
        elif json.loads(manifest_path.read_text(encoding="utf-8")) != expected_manifest:
            report.fail("pages", "pages.json", "does not match the PDFs' text layers")
        else:
            report.ok("pages", "pages.json", f"{len(expected_manifest['pages'])} pages hashed")
    return report


def _worked(row: score.Row) -> list[str]:
    """A worked row as the WORKED_ROW pattern captures it."""
    return [
        str(row.correct),
        str(row.questions),
        score.display(row.mc),
        str(row.points),
        str(row.max_points),
        score.display(row.fr),
        score.display(row.total),
    ]
