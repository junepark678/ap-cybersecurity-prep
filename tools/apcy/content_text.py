"""Find the exam content files and turn their blocks into rendered text.

The three content gates (`apcy registry check`, `apcy lint safety`, `apcy lint style`) share this
module. It follows the block contract in docs/contracts.md: a paragraph is one run of inline text
(its runs concatenated, never separated), a list entry is one inline text, a code block is literal
text, a log shows its rows and not their numbers, a table shows its cells, a figure shows its
caption (its alt text is read aloud, not shown), and a message or excerpt shows its headers or
title followed by its body. Block types, field names and row numbers are metadata and never count
as text.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from apcy import drill_bank
from apcy.yamlio import LoadError, load_yaml

PROSE = "prose"
CODE = "code"
LOG = "log"
HEADER = "header"  # message headers: `Host: router` is read like a Host header in code
FILE_COLUMN = re.compile(
    r"\b(?:files?|file\s*names?|paths?|attachments?|documents?|scripts?)\b", re.IGNORECASE
)


@dataclass(frozen=True)
class Segment:
    """One piece of rendered text with the field it came from."""

    field: str
    text: str
    ctx: str = PROSE  # prose, code (code blocks), log (log rows) or header (message headers)
    visible: bool = True  # False for text that is read aloud but not drawn (figure alt text)
    file_field: bool = False  # a table cell under a column that lists files
    inline_code: tuple[tuple[int, int], ...] = ()  # offsets in normalized text


@dataclass(frozen=True)
class ContentFile:
    namespace: str
    exam_dir: Path
    kind: str  # item, stimulus, frq, manifest or other
    path: Path


def posix(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def content_files(root: Path, errors: list[str] | None = None) -> list[ContentFile]:
    """Exam and topic drill records, grouped for style by exam or drill unit."""
    found: list[ContentFile] = []
    drills = root / drill_bank.ROOT
    if drills.exists() or drills.is_symlink():
        topics = drill_bank.discover(drills, errors if errors is not None else [])
        for topic, files in topics.items():
            found.extend(ContentFile("study", topic.parent, "item", path) for path in files)
    exams = root / "exams"
    if not exams.is_dir():
        return found
    for top in sorted(exams.iterdir()):
        if not top.is_dir():
            continue
        if top.name == "fixtures":
            exam_dirs = [(d, "fixtures") for d in sorted(top.iterdir()) if d.is_dir()]
        else:
            exam_dirs = [(top, top.name)]
        for exam_dir, namespace in exam_dirs:
            for path in sorted(exam_dir.rglob("*.yaml")):
                relative = path.relative_to(exam_dir).parts
                if relative == ("manifest.yaml",):
                    kind = "manifest"
                elif relative == ("frq.yaml",):
                    kind = "frq"
                elif relative[0] == "items":
                    kind = "item"
                elif relative[0] == "stimuli":
                    kind = "stimulus"
                else:
                    kind = "other"
                found.append(ContentFile(namespace, exam_dir, kind, path))
    return found


def load_content(
    files: list[ContentFile], root: Path, errors: list[str]
) -> Iterator[tuple[ContentFile, Any]]:
    """Yield each file with its parsed data; a file that does not parse is reported and skipped."""
    for item in files:
        try:
            yield item, load_yaml(item.path)
        except LoadError as exc:
            errors.append(str(exc))


def scan_text(text: str) -> str:
    """Text as the lint scans it: compatibility-normalized, without invisible format characters."""
    normalized = unicodedata.normalize("NFKC", text)
    return "".join(char for char in normalized if unicodedata.category(char) != "Cf")


def collapse(text: str) -> str:
    return " ".join(text.split())


# -- generic walking -------------------------------------------------------------------------


def format_field(parts: list[str | int]) -> str:
    text = ""
    for part in parts:
        if isinstance(part, int):
            text += f"[{part}]"
        else:
            text += f".{part}" if text else str(part)
    return text or "(file)"


def all_strings(value: Any, parts: list[str | int] | None = None) -> Iterator[tuple[str, str]]:
    """Every string in a record with its field path; keys are not text."""
    parts = parts or []
    if isinstance(value, str):
        yield format_field(parts), value
    elif isinstance(value, dict):
        for key, child in value.items():
            yield from all_strings(child, [*parts, str(key)])
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from all_strings(child, [*parts, index])


def _fallback(value: Any, field: str, ctx: str = PROSE) -> Iterator[Segment]:
    for path, text in all_strings(value):
        yield Segment(field if path == "(file)" else f"{field}.{path}", text, ctx)


# -- inline text and blocks ------------------------------------------------------------------


def inline(value: Any) -> str:
    """Inline text with its runs concatenated: `["None of the ", {"em": "above"}]` reads as one."""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "".join(_run(run) for run in value)
    return " ".join(text for _, text in all_strings(value))


def _run(run: Any) -> str:
    if isinstance(run, str):
        return run
    if isinstance(run, dict):
        for key in ("em", "code"):
            if isinstance(run.get(key), str):
                return run[key]
    return " ".join(text for _, text in all_strings(run))


def block_segments(blocks: Any, field: str) -> Iterator[Segment]:
    """The rendered text of a blocks value, one segment per drawn piece of text."""
    if not isinstance(blocks, list):
        yield from _fallback(blocks, field)
        return
    for index, block in enumerate(blocks):
        here = f"{field}[{index}]"
        if not isinstance(block, dict):
            yield from _fallback(block, here)
            continue
        kind = block.get("type")
        if kind == "paragraph":
            yield Segment(f"{here}.text", inline(block.get("text")))
        elif kind == "list":
            for number, entry in enumerate(block.get("items") or []):
                yield Segment(f"{here}.items[{number}]", inline(entry))
        elif kind == "code":
            yield Segment(f"{here}.text", str(block.get("text", "")), CODE)
        elif kind == "log":
            if "caption" in block:
                yield Segment(f"{here}.caption", inline(block["caption"]))
            for number, row in enumerate(block.get("rows") or []):
                if isinstance(row, dict):
                    yield Segment(f"{here}.rows[{number}].text", str(row.get("text", "")), LOG)
                else:
                    yield from _fallback(row, f"{here}.rows[{number}]", LOG)
        elif kind == "table":
            if "caption" in block:
                yield Segment(f"{here}.caption", inline(block["caption"]))
            columns = block.get("columns")
            columns = columns if isinstance(columns, list) else []
            for number, cell in enumerate(columns):
                yield Segment(f"{here}.columns[{number}]", inline(cell))
            for row_number, row in enumerate(block.get("rows") or []):
                cells = row if isinstance(row, list) else [row]
                for number, cell in enumerate(cells):
                    listed = number < len(columns) and bool(
                        FILE_COLUMN.search(inline(columns[number]))
                    )
                    yield Segment(
                        f"{here}.rows[{row_number}][{number}]", inline(cell), file_field=listed
                    )
        elif kind == "figure":
            if "caption" in block:
                yield Segment(f"{here}.caption", inline(block["caption"]))
            if isinstance(block.get("alt"), str):
                yield Segment(f"{here}.alt", block["alt"], PROSE, visible=False)
        elif kind == "message":
            for number, header in enumerate(block.get("headers") or []):
                if isinstance(header, dict):
                    text = f"{header.get('name', '')}: {header.get('value', '')}"
                    yield Segment(f"{here}.headers[{number}]", text, HEADER)
                else:
                    yield from _fallback(header, f"{here}.headers[{number}]")
            yield from block_segments(block.get("body"), f"{here}.body")
        elif kind == "excerpt":
            if isinstance(block.get("title"), str):
                yield Segment(f"{here}.title", block["title"])
            yield from block_segments(block.get("body"), f"{here}.body")
        else:
            yield from _fallback(block, here)


def visible_length(segments: list[Segment]) -> int:
    """Characters a reader sees: whitespace collapsed, nothing added between pieces."""
    return sum(len(collapse(segment.text)) for segment in segments if segment.visible)


def scan_words(segments: list[Segment]) -> str:
    """All rendered text of an option or explanation, pieces on separate lines."""
    return "\n".join(collapse(scan_text(segment.text)) for segment in segments)


# -- per record kind -------------------------------------------------------------------------


def _text(value: Any, field: str) -> Iterator[Segment]:
    if isinstance(value, str):
        yield Segment(field, value)
    elif value is not None:
        yield from _fallback(value, field)


def _list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def option_segments(data: dict[str, Any]) -> dict[str, list[Segment]]:
    options = data.get("options")
    if not isinstance(options, dict):
        return {}
    return {
        str(key): list(block_segments(value, f"options.{key}")) for key, value in options.items()
    }


def item_segments(data: dict[str, Any]) -> Iterator[Segment]:
    yield from block_segments(data.get("stem"), "stem")
    for segments in option_segments(data).values():
        yield from segments
    stimulus = data.get("stimulus")
    if isinstance(stimulus, dict) and "blocks" in stimulus:
        yield from block_segments(stimulus["blocks"], "stimulus.blocks")
    yield from block_segments(data.get("explanation"), "explanation")
    evidence = data.get("option_evidence")
    if isinstance(evidence, dict):
        for key, value in evidence.items():
            yield from _text(value, f"option_evidence.{key}")
    runner_up = data.get("runner_up")
    if isinstance(runner_up, dict):
        yield from _text(runner_up.get("why"), "runner_up.why")
    yield from _text(data.get("review_note"), "review_note")


def stimulus_segments(data: dict[str, Any]) -> Iterator[Segment]:
    yield from _text(data.get("title"), "title")
    yield from block_segments(data.get("blocks"), "blocks")


def frq_segments(data: dict[str, Any]) -> Iterator[Segment]:
    yield from _text(data.get("title"), "title")
    for index, source in enumerate(_list(data.get("sources"))):
        if isinstance(source, dict):
            yield from _text(source.get("title"), f"sources[{index}].title")
            yield from block_segments(source.get("blocks"), f"sources[{index}].blocks")
    for index, part in enumerate(_list(data.get("parts"))):
        if not isinstance(part, dict):
            continue
        here = f"parts[{index}]"
        yield from block_segments(part.get("prompt"), f"{here}.prompt")
        yield from block_segments(part.get("model_response"), f"{here}.model_response")
        for name in ("earn_rules", "no_earn_rules"):
            for number, rule in enumerate(_list(part.get(name))):
                if isinstance(rule, dict):
                    text = inline(rule.get("text"))
                    yield Segment(f"{here}.{name}[{number}].text", text)
        for name in ("earn_examples", "no_earn_examples"):
            for number, example in enumerate(_list(part.get(name))):
                yield Segment(f"{here}.{name}[{number}]", inline(example))
        yield from _text(part.get("notes"), f"{here}.notes")


def manifest_segments(data: dict[str, Any]) -> Iterator[Segment]:
    yield from _text(data.get("title"), "title")
    for name in ("section1", "section2"):
        section = data.get(name)
        if isinstance(section, dict):
            yield from block_segments(section.get("directions"), f"{name}.directions")


def content_segments(kind: str, data: Any) -> list[Segment]:
    """The text a reader of this record can see, with record metadata left out."""
    if not isinstance(data, dict):
        return list(_fallback(data, "(file)"))
    if kind == "item":
        return list(item_segments(data))
    if kind == "stimulus":
        return list(stimulus_segments(data))
    if kind == "frq":
        return list(frq_segments(data))
    if kind == "manifest":
        return list(manifest_segments(data))
    return list(_fallback(data, "(file)"))
