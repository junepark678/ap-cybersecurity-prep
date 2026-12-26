"""Compose the student Markdown with the same Pandoc inlines as the exam booklets."""

from __future__ import annotations

import hashlib
import posixpath
import re
from bisect import bisect_right
from pathlib import Path
from string import punctuation
from urllib.parse import unquote
from xml.etree import ElementTree

from markdown_it import MarkdownIt
from markdown_it.rules_core import StateCore
from markdown_it.rules_inline import StateInline, backtick
from markdown_it.tree import SyntaxTreeNode as Node

from apcy.drill_bank import SHEETS
from apcy.drills import collection_paths
from apcy.framework_constants import TOPICS_PER_UNIT
from apcy.mathtex import MathProblem, scan_math_span
from apcy.pdf.blocks import Document, Record, svg_graphic, text
from apcy.pdf.heading_math import heading_linear
from apcy.pdf.plan import formula
from apcy.study import _FRONT, TAG, _plain_text, _slug, _unique_slug, guide_candidates, guide_files
from apcy.yamlio import LoadError, read_guide_text

_INLINE_WRAPPERS = {
    "em": "Emph", "strong": "Strong", "s": "Strikeout", "strikeout": "Strikeout",
    "sup": "Superscript", "sub": "Subscript", "span": "Span",
    "superscript": "Superscript", "subscript": "Subscript",
}


_MATH_CANDIDATE = re.compile(r"[\\`]")
_MATH_MARKER = re.compile(r"\\\((APCYPRINTMATHX*[0-9]+)\\\)")
_LITERAL_BLOCK_TYPES = {"fence", "code_block", "html_block"}


def _protect_math(state: StateCore) -> None:
    """Hide formula contents from the real block pass using opaque inline markers."""
    source = state.src
    if not any(marker in source for marker in (r"\(", r"\[", r"\)", r"\]")):
        return

    # Discover literal blocks and the ranges in which a code span can close.
    # Use a separate environment so this pass cannot register reference links.
    preliminary = []
    state.md.block.parse(source, state.md, {}, preliminary)
    offsets = [0, *(i + 1 for i, char in enumerate(source) if char == "\n"), len(source)]
    line_ends = offsets[1:]
    literal_blocks = {}
    container_lines = set()
    for token in preliminary:
        if token.map is None:
            continue
        first, last = token.map
        if token.type in _LITERAL_BLOCK_TYPES:
            bounds = (offsets[first], offsets[last])
            literal_blocks.update(dict.fromkeys(range(first, last), bounds))
        elif token.type in {"blockquote_open", "list_item_open"}:
            container_lines.update(range(first, last))
        elif token.type == "inline":
            line_ends[first:last] = [offsets[last]] * (last - first)

    code_state = StateInline(source, state.md, {}, [])
    prefix = "APCYPRINTMATH"
    while prefix in source:
        prefix += "X"
    spans = {}
    span_keys = {}
    parts = []
    at = copied = 0
    while candidate := _MATH_CANDIDATE.search(source, at):
        at = candidate.start()
        line = bisect_right(offsets, at) - 1
        literal = literal_blocks.get(line)
        # A literal-looking block whose opener was inside a protected formula
        # disappears when the real block pass sees that formula's marker.
        if literal and literal[0] >= copied:
            at = literal[1]
            continue
        if candidate[0] == "`":
            code_state.pos = at
            code_state.posMax = line_ends[line]
            backtick(code_state, silent=True)
            at = code_state.pos
            continue

        span = scan_math_span(source, at, len(source))
        if span is None:
            escaped = at + 1 < len(source) and source[at + 1] in punctuation
            at += 2 if escaped else 1
            continue
        key = None
        if not isinstance(span, MathProblem):
            display, tex, _ = span
            if line in container_lines and "\n" in tex:
                raise ValueError("math.delimiter: keep math on one line in quotes and lists")
            # Markdown compares the source of reference labels and definitions.
            # Identical formulas must leave identical text on both sides.
            key = span_keys.get((display, tex))
        if key is None:
            key = f"{prefix}{len(spans)}"
            spans[key] = span
            if not isinstance(span, MathProblem):
                span_keys[(display, tex)] = key
        parts.extend((source[copied:at], rf"\({key}\)"))
        at = copied = at + 2 if isinstance(span, MathProblem) else span[2]

    if spans:
        state.src = "".join([*parts, source[copied:]])
        state.env["print_math_spans"] = spans


def _math_inline(state: StateInline, silent: bool) -> bool:
    span = scan_math_span(state.src, state.pos, state.posMax)
    if span is None:
        return False
    if isinstance(span, MathProblem):
        raise ValueError(f"{span.code}: {span.detail}")
    display, tex, end = span
    protected = state.env.get("print_math_spans", {}).get(tex)
    if isinstance(protected, MathProblem):
        raise ValueError(f"{protected.code}: {protected.detail}")
    if protected is not None:
        display, tex, _ = protected
    if not silent:
        token = state.push("print_math", "", 0)
        token.content = tex
        token.meta["display"] = display
    state.pos = end
    return True


def _restore_math_sources(state: StateCore) -> None:
    spans = state.env.get("print_math_spans")
    if not spans:
        return

    def original(match: re.Match[str]) -> str:
        span = spans.get(match[1])
        if span is None or isinstance(span, MathProblem):
            return match[0]
        display, tex, _ = span
        return rf"\[{tex}\]" if display else rf"\({tex}\)"

    # Study table widths use the inline token's source length. Keep that
    # measurement independent of the placeholder used by the block parser.
    for token in state.tokens:
        if token.type == "inline":
            token.content = _MATH_MARKER.sub(original, token.content)


MARKDOWN = MarkdownIt("commonmark").enable("table")
MARKDOWN.core.ruler.before("block", "protect_print_math", _protect_math)
MARKDOWN.core.ruler.after("inline", "restore_math_sources", _restore_math_sources)
MARKDOWN.inline.ruler.before("escape", "print_math", _math_inline)


def inventory(
    root: Path, *, errors: list[LoadError | OSError] | None = None
) -> dict[str, tuple[Path, ...]]:
    """Map each output stem to its source pages in print order, including skipped seeds."""
    books = {name: (Path(name + ".md"),) for name in ("plan", "checklist", "glossary")}
    for unit, count in enumerate(TOPICS_PER_UNIT, 1):
        books[f"unit-{unit}"] = (Path(f"guides/unit-{unit}.md"),)
        for number in range(1, count + 1):
            topic = f"topic-{unit}.{number}"
            folder = Path(f"drills/unit-{unit}") / topic
            books[topic] = tuple(folder / sheet for sheet in SHEETS)
    try:
        references = guide_candidates(root / "reference", missing_ok=True)
    except (LoadError, OSError) as error:
        if errors is None:
            raise
        errors.append(error)
        references = []
    # Preserve names of unreadable entries so their previous proofs are invalidated.
    for source in references:
        # Only allow safe, distinct names into the output cleanup list. The inventory
        # comparison after cleanup rejects any source we cannot map to a booklet.
        if re.fullmatch(r"[a-z0-9-]+", source.stem) and source.stem not in books:
            books[source.stem] = (source.relative_to(root),)
    for page in collection_paths():
        if not page.stem.endswith("-answers"):
            sheet = Path("drills/generated") / page
            books[f"{page.parent.name}-{page.stem}"] = (
                sheet,
                sheet.with_name(sheet.stem + "-answers.md"),
            )
    return books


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
    def __init__(
        self, name: str, paths: tuple[Path, ...], names: dict[Path, str],
        *, keep_sections: bool = False,
    ):
        self.name = name
        self.names = names
        self.reference = paths[0].parent == Path("reference")
        self.compact = name in {"log-indicators", "crypto-and-hashing"}
        self.drill = len(paths) == 2
        self.keep_sections = keep_sections
        self.procedural = "generated" in paths[0].parts
        self.links: list[tuple[str, str]] = []
        self.anchors: set[str] = set()
        self.figures: set[str] = set()
        self.has_math = False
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
        if self.has_math:
            document["meta"]["planmath"] = {"t": "MetaBool", "c": True}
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

    def inlines_for(
        self, node: Node, *, in_cell: bool = False, heading: bool = False
    ) -> list[Record]:
        result = []
        for child in node.children:
            if child.type == "text":
                result.extend(text(TAG.sub("", child.content) if heading else child.content))
            elif child.type == "print_math":
                self.has_math = True
                result.extend(formula(
                    child.content, child.meta["display"] and not in_cell, owner=str(self.source)
                ))
            elif child.type == "code_inline":
                result.extend(text([{"code": child.content}]))
            elif child.type in {"softbreak", "hardbreak"}:
                result.append({"t": "Space" if child.type == "softbreak" else "LineBreak"})
            elif child.type in _INLINE_WRAPPERS:
                kind = _INLINE_WRAPPERS[child.type]
                children = self.inlines_for(child, in_cell=in_cell, heading=heading)
                content = [["", [], []], children] if kind == "Span" else children
                result.append({"t": kind, "c": content})
            elif child.type == "link":
                label = self.inlines_for(child, in_cell=in_cell, heading=heading)
                result.extend(self.link(child.attrs["href"], label))
            elif child.type == "image":
                image = posixpath.normpath(self.source.parent / child.attrs["src"])
                if not re.fullmatch(r"assets/(?:[\w-]+/)*[\w-]+\.svg", image):
                    raise ValueError(f"invalid study figure {image}")
                self.figures.add(image)
                result.append(raw(svg_graphic(image, width=".97", height=72)))
            else:
                raise ValueError(f"{self.source}: unsupported inline {child.type}")
        return result

    def heading_label(self, node: Node) -> tuple[str, list[Record]]:
        terminal = {"print_math", "text", "code_inline", "image", "softbreak", "hardbreak"}

        def leaves(parent: Node):
            for child in parent.children:
                if child.type in terminal:
                    yield child
                else:
                    yield from leaves(child)

        pieces = list(leaves(node))
        if not any(child.type == "print_math" for child in pieces):
            plain = _plain_text(node.token)
            return plain, text(TAG.sub("", plain).strip())
        parts = []
        for child in pieces:
            if child.type == "print_math":
                try:
                    parts.append(heading_linear(child.content))
                except ValueError as error:
                    raise ValueError(f"{self.source}: {error}") from None
            elif child.type in {"text", "code_inline", "image"}:
                parts.append(child.content)
            else:
                parts.append(" ")
        plain = "".join(parts)
        label = TAG.sub("", plain).strip()
        encoded = "FEFF" + label.encode("utf-16-be").hex().upper()
        rendered = self.inlines_for(node, in_cell=True, heading=True)
        # ActualText keeps the extracted heading identical to its anchor label.
        return plain, [
            raw(rf"\pdfextension literal direct {{/Span <</ActualText <{encoded}>>> BDC}}"),
            *rendered,
            raw(r"\pdfextension literal direct {EMC}"),
        ]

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
                        (c.content, self.inlines_for(c, in_cell=True))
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
        title_heading = self.heading_label(nodes[0].children[0])
        self.titles[anchor] = title_heading[0]
        self.line(rf"\studyanchor{{{anchor}}}")
        slugs = {}
        in_unit = False
        for node in nodes:
            if node.type != "heading":
                self.block(node)
                continue
            if node.tag != "h3" or not self.keep_sections:
                if in_unit:
                    self.line(r"\end{unit}")
                in_unit = (self.drill or self.keep_sections) and node.tag == "h2"
                if in_unit:
                    self.line(r"\begin{unit}")
            heading, label = (
                title_heading if node is nodes[0] else self.heading_label(node.children[0])
            )
            slug = _unique_slug(_slug(heading), slugs)
            anchor = destination(source, slug)
            self.anchors.add(anchor)
            style = {"h1": "title", "h2": "section", "h3": "lesson"}.get(node.tag)
            if not style:
                raise ValueError(f"{source}: unsupported heading level {node.tag}")
            tag = TAG.search(heading)
            self.line(
                rf"\studyhead{{{anchor}}}{{\study{style}}}{{",
                label,
                "}{",
                text(tag[0] if tag else ""),
                "}",
            )
            if node.tag == "h1":
                self.line(r"\hairline")
        if in_unit:
            self.line(r"\end{unit}")


def documents(
    root: Path, books: dict[str, tuple[Path, ...]], *, keep_sections: bool = False,
) -> dict[str, StudyDocument]:
    names = {source: name for name, paths in books.items() for source in paths}
    result = {}
    for name, paths in books.items():
        doc = StudyDocument(name, paths, names, keep_sections=keep_sections)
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
