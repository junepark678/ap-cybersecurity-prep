"""Compose the student Markdown with the same Pandoc inlines as the exam booklets."""

from __future__ import annotations

import hashlib
import os
import posixpath
import re
import stat
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import BinaryIO
from urllib.parse import unquote
from xml.etree import ElementTree

from markdown_it import MarkdownIt
from markdown_it.tree import SyntaxTreeNode as Node

from apcy.drill_bank import SHEETS
from apcy.drills import collection
from apcy.framework_constants import TOPICS_PER_UNIT
from apcy.pdf.blocks import Document, Record, text
from apcy.study import _FRONT, TAG, _plain_text, _slug, _unique_slug, guide_candidates, guide_files
from apcy.yamlio import LoadError, load_json_text, read_guide_text

MARKDOWN = MarkdownIt("commonmark").enable("table")
_REFERENCE_NAME = re.compile(r"[a-z0-9-]+")
_SHA256 = re.compile(r"[0-9a-f]{64}")


def inventory(
    root: Path,
    *,
    errors: list[LoadError | OSError] | None = None,
    fixed_names: set[str] | None = None,
) -> dict[str, tuple[Path, ...]]:
    """Map each output stem to its source pages in print order, including skipped seeds."""
    books = {name: (Path(name + ".md"),) for name in ("plan", "checklist", "glossary")}
    for unit, count in enumerate(TOPICS_PER_UNIT, 1):
        books[f"unit-{unit}"] = (Path(f"guides/unit-{unit}.md"),)
        for number in range(1, count + 1):
            topic = f"topic-{unit}.{number}"
            folder = Path(f"drills/unit-{unit}") / topic
            books[topic] = tuple(folder / sheet for sheet in SHEETS)
    if fixed_names is not None:
        fixed_names.update(books)
    try:
        references = guide_candidates(root / "reference", missing_ok=True)
    except (LoadError, OSError) as error:
        if errors is None:
            raise
        errors.append(error)
        references = []
    for source in references:
        # The inventory comparison rejects sources we cannot map to a booklet.
        if _REFERENCE_NAME.fullmatch(source.stem) and source.stem not in books:
            books[source.stem] = (source.relative_to(root),)
    for page in collection():
        if not page.stem.endswith("-answers"):
            sheet = Path("drills/generated") / page
            name = f"{page.parent.name}-{page.stem}"
            books[name] = (sheet, sheet.with_name(sheet.stem + "-answers.md"))
            if fixed_names is not None:
                fixed_names.add(name)
    return books


@contextmanager
def _regular_binary(path: Path) -> Iterator[BinaryIO]:
    with open(
        path, "rb", opener=lambda name, flags: os.open(name, flags | os.O_NOFOLLOW | os.O_NONBLOCK)
    ) as file:
        if not stat.S_ISREG(os.fstat(file.fileno()).st_mode):
            raise ValueError(f"{path}: expected a regular file")
        yield file


def _fingerprint(path: Path) -> dict[str, str | int]:
    with _regular_binary(path) as file:
        return {
            "size": os.fstat(file.fileno()).st_size,
            "sha256": hashlib.file_digest(file, "sha256").hexdigest(),
        }


def reference_output_records(directory: Path, names: set[str]) -> dict[str, dict]:
    return {
        name + suffix: _fingerprint(directory / (name + suffix))
        for name in sorted(names)
        for suffix in (".log", ".pdf")
    }


def previous_reference_outputs(output: Path) -> dict[str, dict]:
    """Read cleanup ownership from the last completed study publication."""
    path = output / "pages.json"
    try:
        with _regular_binary(path) as file:
            data = load_json_text(file.read().decode("utf-8"), path)
    except (OSError, ValueError, RecursionError, LoadError):
        return {}
    if not isinstance(data, dict) or set(data) != {"pages", "reference_outputs"}:
        return {}
    rows, records = data["pages"], data["reference_outputs"]
    if not isinstance(rows, list) or not rows or not isinstance(records, dict):
        return {}
    pages: set[tuple[str, int]] = set()
    for row in rows:
        if not isinstance(row, dict):
            return {}
        document, page, digest = row.get("document"), row.get("page"), row.get("sha256")
        if (
            not isinstance(document, str)
            or not re.fullmatch(r"[a-z0-9.-]+\.pdf", document)
            or type(page) is not int
            or page < 1
            or not isinstance(digest, str)
            or not _SHA256.fullmatch(digest)
            or (document, page) in pages
        ):
            return {}
        pages.add((document, page))
    documents = {document for document, _ in pages}
    for name, record in records.items():
        relative = Path(name)
        if (
            relative.as_posix() != name
            or relative.parent not in {Path("."), Path("failed")}
            or not _REFERENCE_NAME.fullmatch(relative.stem)
            or relative.suffix not in {".pdf", ".log"}
            or f"{relative.stem}.pdf" not in documents
            or not isinstance(record, dict)
            or set(record) != {"size", "sha256"}
            or type(record["size"]) is not int
            or record["size"] < 0
            or not isinstance(record["sha256"], str)
            or not _SHA256.fullmatch(record["sha256"])
        ):
            return {}
    return records


def cleanup_previous_references(output: Path) -> None:
    for name, record in previous_reference_outputs(output).items():
        path = output / name
        try:
            if _fingerprint(path) == record:
                path.unlink()
                continue
        except FileNotFoundError:
            continue
        except (OSError, ValueError):
            pass
        print(
            f"warning: keeping {path}: differs from the published reference output",
            file=sys.stderr,
        )


def destination(source: Path, fragment: str = "") -> str:
    # Never interpolate a path or Markdown fragment directly into a TeX/PDF command.
    key = f"{source.as_posix()}#{fragment}"
    return "s" + hashlib.sha256(key.encode()).hexdigest()[:24]


def raw(command: str) -> Record:
    return {"t": "RawInline", "c": ["latex", command]}


def html_text(element: ElementTree.Element) -> list[Record]:
    """Topic drill HTML comes from the repository's worksheet generator."""
    result = text(element.text or "")
    for child in element:
        if child.tag == "code":
            result.extend(text([{"code": child.text or ""}]))
        elif child.tag in {"strong", "em"}:
            kind = "Strong" if child.tag == "strong" else "Emph"
            result.append({"t": kind, "c": html_text(child)})
        else:
            raise ValueError(f"unsupported drill tag {child.tag}")
        result.extend(text(child.tail or ""))
    return result


class StudyDocument(Document):
    def __init__(self, name: str, paths: tuple[Path, ...], names: dict[Path, str]):
        self.name = name
        self.names = names
        self.reference = paths[0].parent == Path("reference")
        self.compact = name in {"log-indicators", "crypto-and-hashing"}
        self.drill = len(paths) == 2
        self.procedural = "generated" in paths[0].parts
        self.links: list[tuple[str, str]] = []
        self.anchors: set[str] = set()
        self.figures: set[str] = set()
        self.literals: list[str] = []
        self.titles: dict[str, str] = {}
        label = "Reference" if self.reference else "Study guide"
        if self.drill:
            label = "Practice"
        section = name.replace("-", " ").capitalize()
        if self.procedural:
            kind, seed, count = section.rsplit(" ", 2)
            section = f"{kind.removesuffix(' seed')} · Seed {seed} · {count} problems"
        super().__init__(label, section)

    def pandoc(self, version: list[int]) -> Record:
        document = super().pandoc(version)
        document["meta"] = {
            "study": {"t": "MetaBool", "c": True},
            "compact": {"t": "MetaBool", "c": self.compact},
            "dense": {"t": "MetaBool", "c": self.name == "log-indicators"},
            "procedural": {"t": "MetaBool", "c": self.procedural},
        }
        return document

    def link(self, href: str, label: list[Record]) -> list[Record]:
        path, _, fragment = unquote(href).partition("#")
        target = self.source if not path else Path(posixpath.normpath(self.source.parent / path))
        if target not in self.names:
            raise ValueError(f"{self.source}: unknown print target {href}")
        name = self.names[target]
        anchor = destination(target, fragment)
        self.links.append((name, anchor))
        action = "/S /GoTo" if name == self.name else f"/S /GoToR /F ({name}.pdf)"
        return [raw(r"\studylink{" + action + f" /D ({anchor})" + "}{"), *label, raw("}")]

    def inlines_for(self, node: Node) -> list[Record]:
        result = []
        for child in node.children:
            if child.type == "text":
                result.extend(text(child.content))
            elif child.type == "code_inline":
                result.extend(text([{"code": child.content}]))
            elif child.type in {"softbreak", "hardbreak"}:
                result.append({"t": "Space" if child.type == "softbreak" else "LineBreak"})
            elif child.type in {"em", "strong"}:
                kind = "Emph" if child.type == "em" else "Strong"
                result.append({"t": kind, "c": self.inlines_for(child)})
            elif child.type == "link":
                result.extend(self.link(child.attrs["href"], self.inlines_for(child)))
            elif child.type == "image":
                image = posixpath.normpath(self.source.parent / child.attrs["src"])
                if not re.fullmatch(r"assets/(?:[\w-]+/)*[\w-]+\.svg", image):
                    raise ValueError(f"invalid study figure {image}")
                self.figures.add(image)
                result.append(
                    raw(
                        r"\centerline{\includegraphics[width=.97\linewidth,height=72mm,"
                        "keepaspectratio]{" + image + ".pdf}}"
                    )
                )
            else:
                raise ValueError(f"{self.source}: unsupported inline {child.type}")
        return result

    def table(self, rows: list[list[tuple[str, list[Record]]]]) -> None:
        # Leave room for short headers and IDs while sharing the rest among prose columns.
        weights = [
            10 + min(52, max(len(value) for value, _ in column))
            for column in zip(*rows, strict=True)
        ]
        self.grid_rows(weights, ([content for _, content in row] for row in rows))

    def block(self, node: Node) -> None:
        if node.type == "paragraph":
            self.line(self.inlines_for(node.children[0]), r"\par")
        elif node.type == "blockquote":
            self.line(r"\begingroup\leftskip=14pt\color{muted}")
            for paragraph in node.children:
                self.block(paragraph)
            self.line(r"\endgroup")
        elif node.type in {"bullet_list", "ordered_list"}:
            # A checkbox or term and its guide links belong on the same sheet.
            keep_entries = self.name in {"checklist", "glossary"}
            if keep_entries:
                self.line(r"\begingroup\interlinepenalty=10000")
            for i, item in enumerate(node.children, int(node.attrs.get("start", 1))):
                label = "•" if node.type == "bullet_list" else f"{i}."
                inline = item.children[0].children[0]
                if inline.content.startswith("[ ] "):
                    label = r"\tickbox"
                    inline.children[0].token.content = inline.children[0].content[4:]
                self.line(rf"\choice{{{label}}}", self.inlines_for(inline), r"\par")
                for extra in item.children[1:]:
                    self.block(extra)
            if keep_entries:
                self.line(r"\endgroup")
        elif node.type == "table":
            self.table(
                [
                    [
                        (c.content, self.inlines_for(c))
                        for cell in row.children
                        for c in cell.children
                    ]
                    for section in node.children
                    for row in section.children
                ]
            )
        elif node.type == "html_block" and self.drill:
            element = ElementTree.fromstring(node.content)
            if element.tag == "p":
                self.line(html_text(element), r"\par")
            elif element.tag == "table":
                self.table(
                    [
                        [("".join(cell.itertext()), html_text(cell)) for cell in row]
                        for row in element.iter("tr")
                    ]
                )
            else:
                raise ValueError(f"{self.source}: unsupported drill block {element.tag}")
        elif node.type == "fence":
            self.line(r"\par\nobreak\vskip2pt")
            for line in node.content.splitlines():
                self.literals.append(line)
                self.literal(line, cells=131 if self.compact else 86)
            self.line(r"\vskip2pt")
        else:
            raise ValueError(f"{self.source}: unsupported block {node.type}")

    def append(self, source: Path, body: str) -> None:
        self.source = source
        nodes = Node(MARKDOWN.parse(_FRONT.sub("", body))).children
        if not nodes or nodes[0].tag != "h1":
            raise ValueError(f"{source}: missing title")
        if self.anchors:
            self.line(r"\newpage")
        anchor = destination(source)
        self.anchors.add(anchor)
        self.titles[anchor] = _plain_text(nodes[0].children[0].token)
        self.line(rf"\studyanchor{{{anchor}}}")
        slugs = {}
        in_unit = False
        for node in nodes:
            if node.type != "heading":
                self.block(node)
                continue
            if in_unit:
                self.line(r"\end{unit}")
            in_unit = self.drill and node.tag == "h2"
            if in_unit:
                self.line(r"\begin{unit}")
            heading = _plain_text(node.children[0].token)
            slug = _unique_slug(_slug(heading), slugs)
            anchor = destination(source, slug)
            self.anchors.add(anchor)
            style = {"h1": "title", "h2": "section", "h3": "lesson"}.get(node.tag)
            if not style:
                raise ValueError(f"{source}: unsupported heading level {node.tag}")
            tag = TAG.search(heading)
            self.line(
                rf"\studyhead{{{anchor}}}{{\study{style}}}{{",
                text(TAG.sub("", heading).strip()),
                "}{",
                text(tag[0] if tag else ""),
                "}",
            )
            if node.tag == "h1":
                self.line(r"\hairline")
        if in_unit:
            self.line(r"\end{unit}")


def documents(root: Path, books: dict[str, tuple[Path, ...]]) -> dict[str, StudyDocument]:
    names = {source: name for name, paths in books.items() for source in paths}
    result = {}
    for name, paths in books.items():
        doc = StudyDocument(name, paths, names)
        for path in paths:
            doc.append(path, read_guide_text(root / path))
        result[name] = doc
    files = {path.relative_to(root) for path in guide_files(root)}
    if files != names.keys():
        raise ValueError(f"missing or unpaired study pages: {sorted(files ^ names.keys())}")
    for name, doc in result.items():
        for target, anchor in doc.links:
            if anchor not in result[target].anchors:
                raise ValueError(f"{name}: missing destination in {target}: {anchor}")
    return result
