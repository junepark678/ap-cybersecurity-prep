"""Build printable exams from the assembler's validated canonical records."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree
from xml.sax.saxutils import escape

from apcy.assemble import _figure_sources, _records, artifacts_from_records
from apcy.pdf.blocks import Document
from apcy.pdf.checks import FONTS, inspect
from apcy.pdf.documents import documents
from apcy.pdf.report import ERRORS, Report
from apcy.pdf.student import PrivateMaterial
from apcy.yamlio import load_json

TEMPLATE = Path(__file__).with_name("booklet.latex").resolve()
DOCUMENTS = (
    "section-i",
    "section-ii",
    "answer-sheet",
    "answer-key",
    "explanations",
    "scoring-guidelines",
    "score-worksheet",
)
OUTPUTS = ["key.csv", *(name + ext for name in DOCUMENTS for ext in (".log", ".pdf"))]


def prepare(root: Path, package: dict, work: Path) -> list[int]:
    (work / "fonts").symlink_to(FONTS.resolve(), target_is_directory=True)
    config = work / "fonts.conf"
    config.write_text(
        '<fontconfig><dir prefix="relative">fonts</dir>'
        f"<cachedir>{escape(str(work))}/cache</cachedir>"
        '<match><edit name="family" mode="assign"><string>Source Sans 3</string></edit>'
        "</match></fontconfig>",
        encoding="utf-8",
    )
    for source in sorted(_figure_sources(package)):
        target = work / (source + ".pdf")
        target.parent.mkdir(exist_ok=True)
        subprocess.run(
            ["rsvg-convert", "-f", "pdf", "-o", target, root / source],
            check=True,
            env={**os.environ, "FONTCONFIG_FILE": str(config)},
        )
        # LuaLaTeX cannot diagnose missing glyphs inside an imported graphic.
        labels = ElementTree.parse(root / source).iterfind(".//{*}text")
        rendered = subprocess.check_output(["pdftotext", target, "-"]).decode()
        for label in labels:
            for char in "".join(label.itertext()):
                if not char.isspace() and char not in rendered:
                    raise ValueError(f"{source}: missing SVG character U+{ord(char):04X}")
    version = subprocess.check_output(["pandoc", "-f", "markdown", "-t", "json"], input=b"")
    return json.loads(version)["pandoc-api-version"]


def typeset(name: str, doc: Document, work: Path, output: Path, paper: str, version: list[int]):
    subprocess.run(
        [
            "pandoc",
            "-f",
            "json",
            "-t",
            "latex",
            "--wrap=none",
            "--template",
            TEMPLATE,
            "-V",
            f"paper={paper}",
            "-o",
            name + ".tex",
        ],
        input=json.dumps(doc.pandoc(version)).encode(),
        cwd=work,
        check=True,
    )
    result = subprocess.run(
        [
            "lualatex",
            "-halt-on-error",
            "-interaction=nonstopmode",
            "-no-shell-escape",
            name + ".tex",
        ],
        cwd=work,
        stdout=subprocess.PIPE,
        env={**os.environ, "SOURCE_DATE_EPOCH": "1704067200", "FORCE_SOURCE_DATE": "1"},
    )
    for suffix in (".log", ".pdf"):
        path = work / (name + suffix)
        if path.exists():
            shutil.copyfile(path, output / path.name)
    if result.returncode:
        tail = result.stdout.decode(errors="replace").splitlines()[-15:]
        raise ValueError(f"LuaLaTeX failed for {name}. See {output}/{name}.log\n" + "\n".join(tail))


def _reset(output: Path, stage: Path) -> None:
    """Invalidate the published build before validation or external tool calls."""
    if (output / "manifest.yaml").exists():
        raise ValueError("use a separate output directory for PDFs")
    output.mkdir(exist_ok=True, parents=True)
    (output / "pages.json").unlink(missing_ok=True)
    (output / "render-check.json").unlink(missing_ok=True)
    for name in OUTPUTS:
        (output / name).unlink(missing_ok=True)
    if stage.is_symlink():
        raise ValueError(f"refusing to write into symlink {stage}")
    stage.mkdir(exist_ok=True)
    for name in ["pages.json", *OUTPUTS]:
        (stage / name).unlink(missing_ok=True)


def _run(root: Path, proof: Path, paper: str, check: bool, report: Report) -> list[dict]:
    records = _records(root)
    artifacts = artifacts_from_records(*records)
    package = json.loads(artifacts["package.json"])
    material = PrivateMaterial.from_records(records[1], package["answers"]["scoring"])
    books = documents(package, root / "layout.yaml")
    keys = proof / "key.csv"
    if not check:
        keys.write_bytes(artifacts["key.csv"])
        with TemporaryDirectory(prefix="apcy-pdf-") as tmp:
            work = Path(tmp)
            version = prepare(root, package, work)
            for name, doc in books.items():
                with report.check("typeset", name + ".pdf"):
                    typeset(name, doc, work, proof, paper, version)
    with report.check("canonical", keys.name):
        if keys.read_bytes() != artifacts["key.csv"]:
            raise ValueError(f"{keys} differs from the canonical key.csv")
    pages = []
    for name in DOCUMENTS:
        pdf = proof / (name + ".pdf")
        if not pdf.is_file():
            report.record("output", pdf.name, ValueError("missing PDF"))
            continue
        pages.extend(inspect(pdf, paper, material, report))
    if check:
        with report.check("pages", "pages.json"):
            if load_json(proof / "pages.json") != {"pages": pages}:
                raise ValueError("page hashes differ")
    return pages


def render(root: Path, output: Path, paper: str, check: bool) -> int:
    """Publish only checked proofs, with pages.json as the final completion marker."""
    report = Report()
    proof = output if check else output / "failed"
    print(f"{'Checking' if check else 'Rendering'} {root} ({paper}) in {output}", flush=True)
    try:
        if not check:
            _reset(output, proof)
        pages = []
        try:
            pages = _run(root, proof, paper, check, report)
        except ERRORS as error:
            report.record("input", str(root), error)
        if not check:
            (output / "render-check.json").write_text(report.json(), encoding="utf-8")
            if not report.failures:
                for name in OUTPUTS:
                    (proof / name).replace(output / name)
                if not any(proof.iterdir()):
                    proof.rmdir()
                manifest = json.dumps({"pages": pages}, indent=2) + "\n"
                (output / "pages.json").write_text(manifest, encoding="utf-8")
    except ERRORS as error:
        report.record("output", str(output), error)
    report.print()
    return int(bool(report.failures))
