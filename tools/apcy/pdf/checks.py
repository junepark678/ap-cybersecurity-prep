"""Read-only preflight of TeX logs, final PDFs and the printed answer key."""

from __future__ import annotations

import csv
import hashlib
import re
import subprocess
import unicodedata
from pathlib import Path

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


def check_fonts(report: str) -> None:
    rows = report.splitlines()[2:]
    if not rows or not (FONTS / "OFL.txt").is_file():
        raise ValueError("missing fonts or font licence")
    for row in rows:
        fields = row.split()
        name = fields[0].split("+")[-1]
        if name not in FONT_NAMES or fields[-5] != "yes" or fields[-3] != "yes":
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
        expected = [(row["question"], row["key"]) for row in csv.DictReader(source)]
    rows = re.findall(r"^[ \t]*(\d+)[ \t]+([A-D])\b", content, re.MULTILINE)
    if not expected or rows != expected:
        raise ValueError("printed key differs from key.csv")


def inspect(pdf: Path, paper: str) -> list[dict]:
    def poppler(*args: str) -> str:
        return subprocess.check_output(args).decode("utf-8")

    check_log(pdf.with_suffix(".log").read_text(encoding="utf-8"))
    info = poppler("pdfinfo", str(pdf))
    check_info(info, paper)
    check_fonts(poppler("pdffonts", str(pdf)))
    pages = poppler("pdftotext", "-layout", "-eol", "unix", str(pdf), "-").removesuffix("\f")
    texts = pages.split("\f")
    if not re.search(rf"^Pages:\s+{len(texts)}$", info, re.MULTILINE):
        raise ValueError("text layer page count differs from pdfinfo")
    if pdf.stem == "answer-key":
        check_key("\n".join(texts), pdf.with_name("key.csv"))
    hashes = []
    for number, content in enumerate(texts, 1):
        check_text(content)
        if not content.strip():
            raise ValueError(f"page {number} has no text")
        hashes.append(
            {
                "document": pdf.name,
                "page": number,
                "sha256": hashlib.sha256(content.encode()).hexdigest(),
            }
        )
    return hashes
