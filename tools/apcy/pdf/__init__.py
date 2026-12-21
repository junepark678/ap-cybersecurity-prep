"""Build, inspect and publish printable exam and study documents."""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree
from xml.sax.saxutils import escape

from apcy.assemble import _figure_sources, _records, artifacts_from_records
from apcy.pdf import plan, study
from apcy.pdf.blocks import Document
from apcy.pdf.checks import FONTS, inspect
from apcy.pdf.documents import documents
from apcy.pdf.math import cmap, resolved_math_font
from apcy.pdf.report import ERRORS, Report
from apcy.pdf.student import PrivateMaterial
from apcy.svg_safe import check_svg
from apcy.versioned import package_with_figures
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
    shutil.copyfile(TEMPLATE.with_name("glyphs.lua"), work / "glyphs.lua")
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
    return _pandoc_version()


def _pandoc_version() -> list[int]:
    version = subprocess.check_output(["pandoc", "-f", "markdown", "-t", "json"], input=b"")
    return json.loads(version)["pandoc-api-version"]


def _pandoc_input(doc: Document, version: list[int]) -> bytes:
    return json.dumps(doc.pandoc(version)).encode()


def typeset(
    name: str, doc: Document, work: Path, output: Path, paper: str, version: list[int],
    *, projection: bytes | None = None,
):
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
        input=projection if projection is not None else _pandoc_input(doc, version),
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
        lines = result.stdout.decode(errors="replace").splitlines()
        error = next((line for line in lines if line.startswith("! ")), "")
        owner = next((line for line in reversed(lines) if line.startswith("APCY math: ")), "")
        detail = "\n".join([owner, error, *lines[-15:]])
        raise ValueError(f"LuaLaTeX failed for {name}. See {output}/{name}.log\n" + detail)


def is_study(root: Path) -> bool:
    return root.name == "study" and not any(
        (root / name).is_file() for name in ("manifest.yaml", "plan.json")
    )


def default_output(root: Path, paper: str) -> Path:
    # Underscores cannot occur in exam ids. Reserve this distinct path for
    # the exam whose id coincides with the collection name.
    name = "exam_study" if root.name == "study" and not is_study(root) else root.name
    return Path("build") / name / ("pdf" if paper == "a4" else "pdf-letter")


def _reset(output: Path, stage: Path, outputs: list[str]) -> None:
    """Invalidate the published build before validation or external tool calls."""
    if any((output / name).exists() for name in ("manifest.yaml", "plan.json", "plan.js")):
        raise ValueError("use a separate output directory for PDFs")
    other_evidence = {"key.csv", "sources.json", "print-plan.json"} - set(outputs)
    if any((folder / name).exists() for folder in (output, stage) for name in other_evidence):
        raise ValueError("use separate output directories for each kind of print proof")
    if stage.is_symlink():
        raise ValueError(f"refusing to write into symlink {stage}")
    if "print-plan.json" in outputs:
        # A revised plan can remove a module. Clear its reserved proof names too.
        owned = re.compile(
            r"(?:(?:booklet|sheet|responses|review|routing)-[a-z0-9-]+|math-reference|local-tally)\.(?:pdf|log)"
        )
        prior = {
            path.name
            for folder in (output, stage)
            if (folder / "print-plan.json").is_file()
            for path in folder.iterdir()
            if owned.fullmatch(path.name)
        }
        outputs = [*outputs, *sorted(prior - set(outputs))]
    output.mkdir(exist_ok=True, parents=True)
    (output / "pages.json").unlink(missing_ok=True)
    (output / "render-check.json").unlink(missing_ok=True)
    for name in outputs:
        (output / name).unlink(missing_ok=True)
    stage.mkdir(exist_ok=True)
    for name in ["pages.json", *outputs]:
        (stage / name).unlink(missing_ok=True)


def _renderer_hashes() -> dict[str, str]:
    """Fingerprint the renderer files and font resolved by the TeX installation."""
    root = TEMPLATE.parent
    paths = {p.name: p for pattern in ("*.latex", "*.lua") for p in root.glob(pattern)}
    paths["booklet.latex"] = TEMPLATE
    paths.update({f"fonts/{p.name}": p for p in FONTS.glob("*.otf")})
    paths["tex/latinmodern-math.otf"] = resolved_math_font()
    hashes = {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in paths.items()}
    for name, path in paths.items():
        if path.suffix == ".otf":
            codepoints = ",".join(map(str, sorted(cmap(path)))).encode()
            hashes[f"cmap/{name}"] = hashlib.sha256(codepoints).hexdigest()
    return hashes


def _plan_inventory(books: dict[str, plan.PlanDocument]) -> list[str]:
    return sorted([
        "print-plan.json", "render-check.json", "pages.json",
        *(name + ext for name in books for ext in (".pdf", ".log")),
    ])


def _check_plan_inventory(proof: Path, expected: list[str]) -> None:
    actual = set()
    for path in proof.iterdir():
        if path.name == "images" and path.is_dir() and not path.is_symlink():
            continue
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"unexpected proof path {path.name}")
        actual.add(path.name)
    if extra := actual - set(expected):
        raise ValueError(f"unexpected proof files: {', '.join(sorted(extra))}")
    if missing := set(expected) - actual:
        raise ValueError(f"missing proof files: {', '.join(sorted(missing))}")


def _run(
    root: Path,
    proof: Path,
    paper: str,
    check: bool,
    report: Report,
    sources: dict[str, tuple[Path, ...]],
    versioned: tuple[dict, dict[str, plan.PlanDocument], dict[str, bytes]] | None = None,
    *, keep_study_sections: bool = False,
) -> list[dict]:
    projections = {}
    staged: dict[str, bytes] = {}
    if versioned:
        manifest, books, staged = versioned
        figures = {src for doc in books.values() for src in doc.figures}
        inventory = _plan_inventory(books)
        # Before typesetting, the authored text with its math still in TeX (#360). The extracted
        # text of each PDF is checked again after.
        for name, doc in books.items():
            with report.check("leak", name + " source"):
                doc.check_withheld_source()
        if check:
            with report.check("inventory", str(proof)):
                _check_plan_inventory(proof, inventory)
        version = _pandoc_version()
        projections = {name: _pandoc_input(doc, version) for name, doc in books.items()}
        data = {
            **manifest, "renderer_hashes": _renderer_hashes(), "inventory": inventory,
            "projections": {
                name: hashlib.sha256(payload).hexdigest() for name, payload in projections.items()
            },
        }
        canonical = (json.dumps(data, indent=2, sort_keys=True) + "\n").encode()
        evidence = proof / "print-plan.json"
    elif sources:
        books = study.documents(root, sources, keep_sections=keep_study_sections)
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
            source = root
            if versioned:
                # ADR 0008: the exact bytes the compile checked, staged here, never reread.
                source = work / "staged"
                for src in sorted(figures):
                    (source / src).parent.mkdir(parents=True, exist_ok=True)
                    (source / src).write_bytes(staged[src])
            version = prepare(source, figures, work)
            # Each TeX job has a unique basename. Share the read-only fonts and figures.
            with ThreadPoolExecutor(max_workers=4 if sources else 1) as pool:
                jobs = {
                    name: pool.submit(
                        typeset, name, doc, work, proof, paper, version,
                        **({"projection": projections[name]} if versioned else {}),
                    )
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
        checks = books[name] if versioned or sources else material
        pages.extend(inspect(pdf, paper, checks, report))
    if check:
        with report.check("pages", "pages.json"):
            if load_json(proof / "pages.json") != {"pages": pages}:
                raise ValueError("page hashes differ")
    return pages


def render(
    root: Path, output: Path, paper: str, check: bool,
    *, study_sources: dict[str, tuple[Path, ...]] | None = None,
) -> int:
    """Publish only checked proofs, with pages.json as the final completion marker."""
    report = Report()
    proof = output if check else output / "failed"
    print(f"{'Checking' if check else 'Rendering'} {root} ({paper}) in {output}", flush=True)
    try:
        discovery_errors: list[LoadError | OSError] = []
        sources = study_sources
        if sources is None:
            sources = study.inventory(root, errors=discovery_errors) if is_study(root) else {}
        is_plan = (root / "plan.json").is_file() and not sources
        evidence = "print-plan.json" if is_plan else "sources.json" if sources else "key.csv"
        outputs = [evidence]
        if not is_plan:
            outputs.extend(name + ext for name in sources or DOCUMENTS for ext in (".log", ".pdf"))
        if not check:
            _reset(output, proof, outputs)
        versioned = None
        pages = []
        for error in discovery_errors:
            report.record("input", str(root), error)
        if not report.failures:
            try:
                if is_plan:
                    manifest, assets, staged = package_with_figures(root)
                    sizes = {
                        src: (drawing.width, drawing.height)
                        for src, data in staged.items()
                        for drawing in [check_svg(data, src)]
                    }
                    books = plan.documents(manifest, assets, sizes)
                    outputs.extend(name + ext for name in books for ext in (".log", ".pdf"))
                    versioned = manifest, books, staged
                pages = _run(
                    root, proof, paper, check, report, sources, versioned,
                    keep_study_sections=study_sources is not None,
                )
            except ERRORS as error:
                report.record("input", str(root), error)
        if not check:
            (output / "render-check.json").write_text(report.json(), encoding="utf-8")
            if not report.failures:
                for name in outputs:
                    (proof / name).replace(output / name)
                if not any(proof.iterdir()):
                    proof.rmdir()
                manifest = json.dumps({"pages": pages}, indent=2) + "\n"
                (output / "pages.json").write_text(manifest, encoding="utf-8")
    except ERRORS as error:
        report.record("output", str(output), error)
    report.print()
    return int(bool(report.failures))
