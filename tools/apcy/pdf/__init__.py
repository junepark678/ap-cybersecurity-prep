"""Build, inspect and publish printable exam and study documents."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree
from xml.sax.saxutils import escape

from apcy.assemble import _figure_sources, _records, artifacts_from_records
from apcy.pdf import study
from apcy.pdf.blocks import Document
from apcy.pdf.checks import FONTS, inspect
from apcy.pdf.documents import documents
from apcy.pdf.report import ERRORS, Report
from apcy.pdf.student import PrivateMaterial
from apcy.yamlio import LoadError, load_json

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


def prepare(root: Path, package: dict | set[str], work: Path) -> list[int]:
    (work / "fonts").symlink_to(FONTS.resolve(), target_is_directory=True)
    config = work / "fonts.conf"
    config.write_text(
        '<fontconfig><dir prefix="relative">fonts</dir>'
        f"<cachedir>{escape(str(work))}/cache</cachedir>"
        '<match><edit name="family" mode="assign"><string>Source Sans 3</string></edit>'
        "</match></fontconfig>",
        encoding="utf-8",
    )
    sources = package if isinstance(package, set) else _figure_sources(package)
    for source in sorted(sources):
        target = work / (source + ".pdf")
        target.parent.mkdir(parents=True, exist_ok=True)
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


def is_study(root: Path) -> bool:
    return root.name == "study" and not (root / "manifest.yaml").is_file()


def default_output(root: Path, paper: str) -> Path:
    # Underscores cannot occur in exam ids. Reserve this distinct path for
    # the exam whose id coincides with the collection name.
    name = "exam_study" if root.name == "study" and not is_study(root) else root.name
    return Path("build") / name / ("pdf" if paper == "a4" else "pdf-letter")


def _reset(output: Path, stage: Path, outputs: list[str], *, collection: bool) -> None:
    """Invalidate the published build before validation or external tool calls."""
    if (output / "manifest.yaml").exists():
        raise ValueError("use a separate output directory for PDFs")
    other = "key.csv" if "sources.json" in outputs else "sources.json"
    if (output / other).exists() or (stage / other).exists():
        raise ValueError("use separate output directories for exam and study proofs")
    if stage.is_symlink():
        raise ValueError(f"refusing to write into symlink {stage}")
    if collection:
        study.cleanup_previous_references(output)
    output.mkdir(exist_ok=True, parents=True)
    (output / "pages.json").unlink(missing_ok=True)
    (output / "render-check.json").unlink(missing_ok=True)
    for name in outputs:
        (output / name).unlink(missing_ok=True)
    if stage.is_symlink():
        raise ValueError(f"refusing to write into symlink {stage}")
    stage.mkdir(exist_ok=True)
    for name in ["pages.json", *outputs]:
        (stage / name).unlink(missing_ok=True)


def _run(
    root: Path,
    proof: Path,
    paper: str,
    check: bool,
    report: Report,
    sources: dict[str, tuple[Path, ...]],
    reference_names: set[str],
) -> list[dict]:
    if sources:
        books = study.documents(root, sources)
        if not check:
            for name in sorted(reference_names):
                for parent in (proof.parent, proof):
                    for suffix in (".pdf", ".log"):
                        path = parent / (name + suffix)
                        if path.exists() or path.is_symlink():
                            source = root / sources[name][0]
                            raise ValueError(f"{source}: refusing to replace {path}")
        figures = {figure for doc in books.values() for figure in doc.figures}
        inputs = {source for paths in sources.values() for source in paths}
        inputs.update(map(Path, figures))
        hashes = {
            str(path): hashlib.sha256((root / path).read_bytes()).hexdigest()
            for path in sorted(inputs)
        }
        canonical = (json.dumps(hashes, indent=2) + "\n").encode()
        evidence = proof / "sources.json"
    else:
        records = _records(root)
        artifacts = artifacts_from_records(*records)
        package = json.loads(artifacts["package.json"])
        material = PrivateMaterial.from_records(records[1], package["answers"]["scoring"])
        books = documents(package, root / "layout.yaml")
        figures = _figure_sources(package)
        canonical = artifacts["key.csv"]
        evidence = proof / "key.csv"
    if not check:
        evidence.write_bytes(canonical)
        with TemporaryDirectory(prefix="apcy-pdf-") as tmp:
            work = Path(tmp)
            version = prepare(root, figures, work)
            # Each TeX job has a unique basename. Share the read-only fonts and figures.
            with ThreadPoolExecutor(max_workers=4 if sources else 1) as pool:
                jobs = {
                    name: pool.submit(typeset, name, doc, work, proof, paper, version)
                    for name, doc in books.items()
                }
                for name, job in jobs.items():
                    with report.check("typeset", name + ".pdf"):
                        job.result()
    with report.check("canonical", evidence.name):
        if evidence.read_bytes() != canonical:
            raise ValueError(f"{evidence} differs from the canonical {evidence.name}")
    pages = []
    for name in books:
        pdf = proof / (name + ".pdf")
        if not pdf.is_file():
            report.record("output", pdf.name, ValueError("missing PDF"))
            continue
        pages.extend(inspect(pdf, paper, books[name] if sources else material, report))
    if check:
        with report.check("pages", "pages.json"):
            recorded = load_json(proof / "pages.json")
            expected = {"pages": pages}
            if sources and isinstance(recorded, dict) and "reference_outputs" in recorded:
                expected["reference_outputs"] = study.reference_output_records(
                    proof, reference_names
                )
            if recorded != expected:
                if sources:
                    raise ValueError("page or reference output hashes differ")
                raise ValueError("page hashes differ")
    return pages


def render(root: Path, output: Path, paper: str, check: bool) -> int:
    """Publish only checked proofs, with pages.json as the final completion marker."""
    report = Report()
    proof = output if check else output / "failed"
    print(f"{'Checking' if check else 'Rendering'} {root} ({paper}) in {output}", flush=True)
    try:
        discovery_errors: list[LoadError | OSError] = []
        collection = is_study(root)
        fixed_names: set[str] = set()
        sources = (
            study.inventory(root, errors=discovery_errors, fixed_names=fixed_names)
            if collection else {}
        )
        manifest = "sources.json" if collection else "key.csv"
        outputs = [manifest]
        outputs.extend(name + ext for name in sources or DOCUMENTS for ext in (".log", ".pdf"))
        reference_names = sources.keys() - fixed_names
        if not check:
            cleanup = outputs
            if collection:
                cleanup = [manifest]
                cleanup.extend(
                    name + ext for name in sorted(fixed_names) for ext in (".log", ".pdf")
                )
            _reset(output, proof, cleanup, collection=collection)
        page_manifest: dict = {}
        for error in discovery_errors:
            report.record("input", str(root), error)
        if not report.failures:
            try:
                pages = _run(root, proof, paper, check, report, sources, reference_names)
                if not check and not report.failures:
                    page_manifest = {"pages": pages}
                    if collection:
                        page_manifest["reference_outputs"] = study.reference_output_records(
                            proof, reference_names
                        )
            except ERRORS as error:
                report.record("input", str(root), error)
        if not check:
            (output / "render-check.json").write_text(report.json(), encoding="utf-8")
            if not report.failures:
                for name in outputs:
                    (proof / name).replace(output / name)
                marker = proof / "pages.json"
                marker.write_text(json.dumps(page_manifest, indent=2) + "\n", encoding="utf-8")
                marker.replace(output / marker.name)
                if not any(proof.iterdir()):
                    proof.rmdir()
    except ERRORS as error:
        report.record("output", str(output), error)
    report.print()
    return int(bool(report.failures))
