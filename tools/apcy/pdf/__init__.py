"""Build printable exams from the assembler's validated canonical records."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree
from xml.sax.saxutils import escape

from apcy.assemble import _artifacts, _figure_sources
from apcy.pdf.blocks import Document
from apcy.pdf.checks import FONTS, inspect
from apcy.pdf.documents import documents
from apcy.yamlio import LoadError, load_json

TEMPLATE = Path(__file__).with_name("booklet.latex").resolve()
ERRORS = (OSError, ValueError, LoadError, ElementTree.ParseError, subprocess.CalledProcessError)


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


def render(root: Path, output: Path, paper: str, check: bool) -> int:
    """Check mode never writes, invokes a typesetter or repairs an artifact."""
    try:
        artifacts = _artifacts(root)
        package = json.loads(artifacts["package.json"])
        books = documents(package, root / "layout.yaml")
        index = output / "pages.json"
        keys = output / "key.csv"
        if check:
            if keys.read_bytes() != artifacts["key.csv"]:
                raise ValueError(f"{keys} differs from the canonical key.csv")
        else:
            output.mkdir(exist_ok=True, parents=True)
            index.unlink(missing_ok=True)
            keys.write_bytes(artifacts["key.csv"])
            with TemporaryDirectory(prefix="apcy-pdf-") as tmp:
                work = Path(tmp)
                version = prepare(root, package, work)
                for name, doc in books.items():
                    typeset(name, doc, work, output, paper, version)
        pages = []
        for name in books:
            path = output / (name + ".pdf")
            try:
                rows = inspect(path, paper)
            except ERRORS as error:
                raise ValueError(f"{path}: {error}") from error
            print(f"{path}: ok ({len(rows)} pages)")
            pages.extend(rows)
        manifest = {"pages": pages}
        if check:
            if load_json(index) != manifest:
                raise ValueError(f"{index}: page hashes differ")
        else:
            index.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    except ERRORS as error:
        print(f"apcy render: {error}", file=sys.stderr)
        return 1
    return 0
