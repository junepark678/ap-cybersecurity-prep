"""Proof the final study pages, including PDF destinations and printed literals."""

import re
import subprocess
from itertools import groupby
from pathlib import Path
from xml.etree import ElementTree

from apcy.pdf.report import Report
from apcy.pdf.study import StudyDocument

LINKS = Path(__file__).with_name("links.lua")


def check_bounds(page: ElementTree.Element, compact: bool) -> None:
    # Poppler reports PDF points. Allow sub-point rounding at the two geometry margins.
    margin = (11 if compact else 19) * 72 / 25.4 - 0.1
    width = float(page.attrib["width"])
    for word in page.iterfind(".//{*}word"):
        if float(word.attrib["xMin"]) < margin or float(word.attrib["xMax"]) > width - margin:
            raise ValueError(f"text outside the print area: {word.text!r}")


def check_links(doc: StudyDocument, annotations: str) -> None:
    # One logical link can have one annotation per line. Preserve order and require at
    # least one annotation per source link even for consecutive identical targets.
    def runs(links):
        return [(target, len(list(group))) for target, group in groupby(links)]

    wanted = runs(
        ("-" if target == doc.name else target + ".pdf", anchor) for target, anchor in doc.links
    )
    found = runs(tuple(row.split("\t")) for row in annotations.splitlines())
    for (target, count), (actual, copies) in zip(wanted, found, strict=True):
        if target != actual or copies < count:
            raise ValueError(f"expected link to {target}, got {actual} ({copies} annotations)")


def check_literals(lines: list[str], pages: list[str]) -> None:
    # Ignore Poppler's whitespace reconstruction and the continuation arrows in the gutter.
    body = "".join(pages).replace("→", "")
    offset = 0
    for line in lines:
        value = "".join(line.split())
        start = body.find(value, offset)
        if start < 0:
            raise ValueError(f"missing or damaged code/log line: {line[:60]!r}")
        offset = start + len(value)


def inspect_study(pdf: Path, doc: StudyDocument, texts: list[str], report: Report) -> None:
    if doc.reference:
        with report.check("reference", pdf.name):
            if len(texts) > 4:
                raise ValueError(f"{len(texts)} pages, maximum 4")
    anchors = {}
    with report.check("links", pdf.name):
        # Every linked anchor was checked against the target's source at composition.
        # Require the same destinations to exist on real pages in every output PDF.
        listing = subprocess.check_output(["pdfinfo", "-dests", pdf], text=True)
        anchors = {
            name: int(page) for page, name in re.findall(r'(?m)^\s*(\d+) \[.*\] "([^"]+)"', listing)
        }
        if anchors.keys() != doc.anchors or not all(1 <= p <= len(texts) for p in anchors.values()):
            raise ValueError("PDF destinations differ from the study headings")
        check_links(doc, subprocess.check_output(["texlua", LINKS, pdf], text=True))
    bodies = []
    with report.check("layout", pdf.name):
        tree = ElementTree.fromstring(subprocess.check_output(["pdftotext", "-bbox", pdf, "-"]))
        pages = tree.findall(".//{*}page")
        for i, (page, text) in enumerate(zip(pages, texts, strict=True), 1):
            # Strip the running head and folio so they can't mask an empty page.
            body = "".join("".join(text.strip().splitlines()[1:-1]).split())
            bodies.append(body)
            with report.check("page", f"{pdf.name}#{i}"):
                if not body:
                    raise ValueError("empty page")
                check_bounds(page, doc.compact)
    if doc.literals:
        with report.check("literals", pdf.name):
            check_literals(doc.literals, bodies)
    if doc.drill:
        with report.check("answers", pdf.name):
            for i, (anchor, title) in enumerate(doc.titles.items()):
                page = anchors.get(anchor, 0)
                if not (i < page <= len(bodies)) or not bodies[page - 1].startswith(
                    "".join(title.split())
                ):
                    raise ValueError(f"{title} must start on a fresh page after the worksheet")
