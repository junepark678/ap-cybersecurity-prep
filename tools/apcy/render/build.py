"""`apcy render` and `apcy render-check`: build the seven PDFs of an exam and check them.

Pipeline per document: pandoc AST (documents.py) -> pandoc with our template -> LuaLaTeX. Figures
are converted from their SVG sources with rsvg-convert, with fontconfig limited to the vendored
fonts. After the build, pages.json, optional page images and SHA256SUMS are written and the
read-only checks (checks.py) produce render-check.log.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from apcy import assemble
from apcy.render import checks, documents
from apcy.render import pandoc as pd
from apcy.render.fonts import FONT_DIR, FONTS, LICENCE
from apcy.render.layout import load_layout
from apcy.yamlio import LoadError

TEMPLATE = Path(__file__).resolve().parent / "template.latex"
PAPERS = ("a4", "letter")
TOOLS = ("pandoc", "lualatex", "rsvg-convert", "pdftotext", "pdfinfo", "pdffonts")
TARGETS = ("fixtures", "exam", "study", "all")
EXAMS_ROOT = Path("exams")
FIXTURES_ROOT = EXAMS_ROOT / "fixtures"
CHECK_LOG = "render-check.log"
SUMS = "SHA256SUMS"
PAGES = "pages.json"
DEFAULT_DPI = 150
# Fixed so that the same records give the same PDF bytes (dates are suppressed anyway).
SOURCE_DATE_EPOCH = "0"


class RenderError(Exception):
    """The render could not run (missing tool, invalid records); distinct from check failures."""


@dataclass
class Exam:
    root: Path
    package: dict[str, Any]
    records: tuple[Any, ...]
    key_csv: bytes


def load_exam(root: Path) -> Exam:
    try:
        records = assemble._records(root)
        artifacts = assemble._artifacts(root)
    except (OSError, ValueError, KeyError, LoadError) as error:
        raise RenderError(f"{root}: records do not validate:\n{error}") from error
    package = json.loads(artifacts["package.json"])
    return Exam(root, package, records, artifacts["key.csv"])


def default_output(root: Path, paper: str) -> Path:
    return Path("build") / root.name / ("pdf" if paper == "a4" else f"pdf-{paper}")


def resolve_targets(target: str, exam: str | None = None) -> list[Path]:
    """Exam directories for a workflow target. `study` has none until study PDFs exist (A7.1)."""
    fixtures = sorted(path.parent for path in FIXTURES_ROOT.glob("*/manifest.yaml"))
    exams = sorted(
        path.parent for path in EXAMS_ROOT.glob("*/manifest.yaml") if path.parent != FIXTURES_ROOT
    )
    if target == "fixtures":
        return fixtures
    if target == "exam":
        if not exam:
            raise RenderError("target exam needs --exam <id>")
        for candidate in (EXAMS_ROOT / exam, FIXTURES_ROOT / exam):
            if (candidate / "manifest.yaml").is_file():
                return [candidate]
        raise RenderError(f"exam {exam!r} has no records (no {EXAMS_ROOT / exam}/manifest.yaml)")
    if target == "study":
        return []
    if target == "all":
        return fixtures + exams
    raise RenderError(f"unknown target {target!r}")


# ---------------------------------------------------------------------------- building


def _require_tools(names: tuple[str, ...]) -> None:
    missing = [name for name in names if shutil.which(name) is None]
    if missing:
        raise RenderError("missing tools: " + ", ".join(missing))


def _fontconfig(work: Path) -> Path:
    """A fontconfig file that knows only the vendored fonts, for SVG text."""
    config = work / "fonts.conf"
    config.write_text(
        '<?xml version="1.0"?>\n<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">\n'
        f"<fontconfig>\n  <dir>{work / 'fonts'}</dir>\n  <cachedir>{work / 'fc-cache'}</cachedir>\n"
        '  <match target="pattern"><edit name="family" mode="assign" binding="strong">'
        "<string>IBM Plex Sans</string></edit></match>\n</fontconfig>\n",
        encoding="utf-8",
    )
    return config


def _prepare(work: Path, exam: Exam) -> documents.Context:
    (work / "fonts").mkdir()
    for file_name in FONTS.values():
        shutil.copyfile(FONT_DIR / file_name, work / "fonts" / file_name)
    shutil.copyfile(LICENCE, work / "fonts" / LICENCE.name)
    env = dict(os.environ, FONTCONFIG_FILE=str(_fontconfig(work)))
    ctx = documents.Context()
    (work / "fig").mkdir()
    for source in sorted(documents.figure_sources(exam.package)):
        target = f"fig/{Path(source).stem}.pdf"
        subprocess.run(
            ["rsvg-convert", "--format=pdf", f"--output={work / target}", str(exam.root / source)],
            check=True,
            env=env,
            capture_output=True,
        )
        ctx.figures[source] = target
    return ctx


def _latex_env() -> dict[str, str]:
    return dict(
        os.environ,
        SOURCE_DATE_EPOCH=SOURCE_DATE_EPOCH,
        FORCE_SOURCE_DATE="1",
        max_print_line="10000",
        error_line="254",
        half_error_line="238",
    )


def _compile(work: Path, name: str, doc: dict[str, Any], paper: str) -> tuple[Path | None, str]:
    """Compile one document; return its PDF (None on failure) and its LaTeX log."""
    directory = work / name
    directory.mkdir()
    (directory / "fonts").symlink_to(work / "fonts", target_is_directory=True)
    (directory / "fig").symlink_to(work / "fig", target_is_directory=True)
    tex = directory / f"{name}.tex"
    pd.to_latex(doc, TEMPLATE, {"paper": paper, "producer": checks.NEUTRAL}, tex)
    result = subprocess.run(
        [
            "lualatex",
            "--interaction=nonstopmode",
            "--halt-on-error",
            "--file-line-error",
            tex.name,
        ],
        cwd=directory,
        env=_latex_env(),
        capture_output=True,
        text=True,
        errors="replace",
    )
    log_path = directory / f"{name}.log"
    log = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else ""
    if result.returncode != 0:
        log += f"\n! lualatex exited with status {result.returncode}\n"
        return None, log
    return directory / f"{name}.pdf", log


def _warm_up(work: Path) -> None:
    """Compile a tiny document that loads every font shape once, so that the parallel runs find
    luaotfload's cache filled instead of writing it at the same time."""
    doc = pd.document(
        {"examtitle": pd.text("warm-up"), "doctitle": pd.text("warm-up")},
        [
            pd.raw(
                "\\rmfamily a\\itshape a\\bfseries a\\upshape a\\sffamily a\\itshape a"
                "\\mdseries a\\upshape a\\ttfamily a\\itshape a\\bfseries a\\upshape a"
            )
        ],
    )
    _compile(work, "warm-up", doc, "a4")


def _clean(out_dir: Path) -> None:
    """Remove the outputs a previous render left here, and nothing else."""
    for name in documents.DOCUMENTS:
        (out_dir / f"{name}.pdf").unlink(missing_ok=True)
    for name in (PAGES, CHECK_LOG, SUMS):
        (out_dir / name).unlink(missing_ok=True)
    for name in ("logs", "pages"):
        if (out_dir / name).is_dir():
            shutil.rmtree(out_dir / name)


def _page_images(out_dir: Path, dpi: int) -> None:
    images = out_dir / "pages"
    images.mkdir()
    for name in documents.DOCUMENTS:
        pdf = out_dir / f"{name}.pdf"
        if pdf.is_file():
            subprocess.run(
                ["pdftoppm", "-r", str(dpi), "-png", str(pdf), str(images / name)], check=True
            )


def _checksums(out_dir: Path) -> None:
    lines = []
    for path in sorted(out_dir.rglob("*")):
        if path.is_file() and path.name not in (SUMS, CHECK_LOG):
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            lines.append(f"{digest}  {path.relative_to(out_dir).as_posix()}")
    (out_dir / SUMS).write_text("\n".join(lines) + "\n", encoding="utf-8")


def check(exam: Exam, out_dir: Path) -> checks.Report:
    return checks.run(out_dir, exam.package, exam.records, exam.key_csv)


def render(
    exam_dir: Path,
    out_dir: Path,
    *,
    paper: str = "a4",
    images: bool = False,
    dpi: int = DEFAULT_DPI,
    jobs: int | None = None,
    keep_work: bool = False,
) -> checks.Report:
    if paper not in PAPERS:
        raise RenderError(f"paper must be one of {', '.join(PAPERS)}")
    _require_tools(TOOLS + (("pdftoppm",) if images else ()))
    exam = load_exam(exam_dir)
    try:
        layout = load_layout(exam_dir, exam.package)
    except (LoadError, ValueError) as error:
        raise RenderError(str(error)) from error
    out_dir.mkdir(parents=True, exist_ok=True)
    _clean(out_dir)
    (out_dir / "logs").mkdir()
    work = Path(tempfile.mkdtemp(prefix=f"apcy-render-{exam_dir.name}-"))
    try:
        ctx = _prepare(work, exam)
        docs = {
            name: documents.build(name, exam.package, ctx, layout) for name in documents.DOCUMENTS
        }
        _warm_up(work)
        workers = jobs or min(len(docs), os.cpu_count() or 1)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            results = dict(
                zip(
                    docs,
                    pool.map(lambda item: _compile(work, item[0], item[1], paper), docs.items()),
                )
            )
        for name, (pdf, log) in results.items():
            (out_dir / "logs" / f"{name}.log").write_text(log, encoding="utf-8")
            if pdf is not None:
                shutil.copyfile(pdf, out_dir / f"{name}.pdf")
    finally:
        if keep_work:
            print(f"apcy render: work directory kept at {work}", file=sys.stderr)
        else:
            shutil.rmtree(work, ignore_errors=True)
    if all((out_dir / f"{name}.pdf").is_file() for name in documents.DOCUMENTS):
        (out_dir / PAGES).write_text(
            checks.dumps_manifest(checks.pages_manifest(out_dir)), encoding="utf-8"
        )
        if images:
            _page_images(out_dir, dpi)
    _checksums(out_dir)
    report = check(exam, out_dir)
    (out_dir / CHECK_LOG).write_text(report.text(), encoding="utf-8")
    return report


# ---------------------------------------------------------------------------- command line


def _tool_failure(error: subprocess.CalledProcessError) -> str:
    """Describe a failed external tool run in one message instead of a traceback."""
    stderr = error.stderr
    if isinstance(stderr, bytes):
        stderr = stderr.decode("utf-8", errors="replace")
    command = error.cmd[0] if isinstance(error.cmd, list | tuple) else str(error.cmd)
    detail = f": {stderr.strip()}" if stderr and stderr.strip() else ""
    return f"{command} exited with status {error.returncode}{detail}"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="apcy render", description="Render an exam's print booklets and check them."
    )
    parser.add_argument("exam_dir", type=Path, nargs="?", help="exam directory")
    parser.add_argument("-o", "--output", type=Path, help="output directory")
    parser.add_argument("--target", choices=TARGETS, help="render a workflow target instead")
    parser.add_argument("--exam", help="exam id for --target exam")
    parser.add_argument("--paper", choices=PAPERS, default="a4")
    parser.add_argument("--images", action="store_true", help="also write page images")
    parser.add_argument("--dpi", type=int, default=DEFAULT_DPI)
    parser.add_argument("--jobs", type=int, help="documents compiled in parallel")
    parser.add_argument("--keep-work", action="store_true", help="keep the LaTeX work directory")
    args = parser.parse_args(argv)
    if (args.exam_dir is None) == (args.target is None):
        parser.error("give either an exam directory or --target")
    if args.target and args.output:
        parser.error("--output applies to a single exam directory")
    try:
        if args.target:
            roots = resolve_targets(args.target, args.exam)
            if args.target in ("study", "all"):
                print("apcy render: study: no study documents to render yet (A7.1)")
            if not roots and args.target != "study":
                raise RenderError(f"target {args.target} has no exams to render")
            plan = [(root, default_output(root, args.paper)) for root in roots]
        else:
            plan = [(args.exam_dir, args.output or default_output(args.exam_dir, args.paper))]
        status = 0
        for root, out_dir in plan:
            report = render(
                root,
                out_dir,
                paper=args.paper,
                images=args.images,
                dpi=args.dpi,
                jobs=args.jobs,
                keep_work=args.keep_work,
            )
            print(f"== {root} -> {out_dir}")
            print(report.text(), end="")
            status = status or (1 if report.failures else 0)
        return status
    except RenderError as error:
        print(f"apcy render: {error}", file=sys.stderr)
        return 2
    except subprocess.CalledProcessError as error:
        print(f"apcy render: {_tool_failure(error)}", file=sys.stderr)
        return 2


def check_main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="apcy render-check",
        description="Re-run the read-only render checks on an existing PDF directory.",
    )
    parser.add_argument("exam_dir", type=Path)
    parser.add_argument("pdf_dir", type=Path)
    args = parser.parse_args(argv)
    try:
        _require_tools(("pdftotext", "pdfinfo", "pdffonts"))
        report = check(load_exam(args.exam_dir), args.pdf_dir)
    except RenderError as error:
        print(f"apcy render-check: {error}", file=sys.stderr)
        return 2
    except subprocess.CalledProcessError as error:
        print(f"apcy render-check: {_tool_failure(error)}", file=sys.stderr)
        return 2
    print(report.text(), end="")
    return 1 if report.failures else 0
