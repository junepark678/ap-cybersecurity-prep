"""Validation and execution tools for study guides.

Markdown is parsed once per guide with markdown-it-py (CommonMark). Fences, headings,
links, images, reference definitions and fragment targets all come from that token
stream, and lint, coverage and run-examples share it.
"""

from __future__ import annotations

import argparse
import difflib
import getpass
import re
import shlex
import stat
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal
from urllib.parse import unquote

from markdown_it import MarkdownIt
from markdown_it.token import Token

from apcy.content_text import CODE, Segment, scan_text
from apcy.example_grammar import validate_argv
from apcy.yamlio import (
    LoadError,
    LoadErrorKind,
    guide_stat,
    load_safe_yaml,
    load_safe_yaml_text,
    read_guide_text,
)

STUDY_PATHS = (Path("study/guides"), Path("study/reference"))
TAG = re.compile(r"\[coverage:\s*([^\]]+)\]")
_FRONT_START = re.compile(r"---[ \t]*\r?\n")
_FRONT = re.compile(r"\A---[ \t]*\r?\n(?P<body>.*?)^---[ \t]*(?:\r?\n|\Z)", re.S | re.M)
_CLOSING_FENCE = re.compile(r"^[\s>]*(?P<run>`{3,}|~{3,})[ \t]*$")
_EXTERNAL = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//)", re.I)
# Text left over by the inline parser that looks like link or image syntax means the
# reference is undefined or the destination is malformed.
_BROKEN_SYNTAX = re.compile(r"!\[|\[[^\]]*\]\[[^\]]*\]|\[[^\]]*\]\(")


@dataclass
class Fence:
    line: int
    info: str
    content: str
    closed: bool

    @property
    def classes(self) -> set[str]:
        return set(self.info.split())


@dataclass
class Heading:
    level: int
    text: str
    slug: str


@dataclass(frozen=True)
class GuideError:
    kind: LoadErrorKind | Literal["front-matter"]
    message: str


@dataclass
class Guide:
    """Everything lint, coverage and run-examples need, from one parse."""

    path: Path
    front_matter: str | None
    front_matter_error: GuideError | None
    metadata: object
    headings: list[Heading] = field(default_factory=list)
    fences: list[Fence] = field(default_factory=list)
    pairs: list[tuple[Fence, Fence]] = field(default_factory=list)
    pairing_malformed: bool = False
    has_html: bool = False
    destinations: list[str] = field(default_factory=list)
    tag_ids: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def slugs(self) -> set[str]:
        return {heading.slug for heading in self.headings}


_MD = MarkdownIt("commonmark")


def split_ids(value: str) -> list[str]:
    return [item.strip() for item in re.split(r"[,;]", value) if item.strip()]


def _slug(text: str) -> str:
    """GitHub-style heading anchor: lowercase, drop punctuation, spaces become hyphens."""
    return re.sub(r"[^\w -]", "", text.lower()).replace(" ", "-")


def _unique_slug(base: str, occurrences: dict[str, int]) -> str:
    """Disambiguate duplicate anchors exactly as github-slugger does.

    Every slug handed out is itself recorded, so a natural heading "Foo 1" (``foo-1``)
    pushes a later duplicate "Foo" on to ``foo-2`` instead of colliding.
    """
    slug = base
    while slug in occurrences:
        occurrences[base] += 1
        slug = f"{base}-{occurrences[base]}"
    occurrences[slug] = 0
    return slug


def _plain_text(inline: Token) -> str:
    parts: list[str] = []
    for child in inline.children or []:
        if child.type in {"text", "code_inline"}:
            parts.append(child.content)
        elif child.type in {"softbreak", "hardbreak"}:
            parts.append(" ")
        elif child.type == "image":
            parts.append(child.content)
    return "".join(parts)


def _text_segments(inline: Token) -> list[str]:
    """Reconstruct literal inline source between links, images and raw HTML.

    Emphasis markers are put back, so ``[**x**][missing]`` is one segment even though
    the parser splits it into several text tokens.
    """
    segments: list[str] = []
    current: list[str] = []

    def flush() -> None:
        if current:
            segments.append("".join(current))
            current.clear()

    for child in inline.children or []:
        if child.type == "text":
            current.append(child.content)
        elif child.type in {"softbreak", "hardbreak"}:
            current.append(" ")
        elif child.type in {"em_open", "em_close", "strong_open", "strong_close"}:
            current.append(child.markup)
        elif child.type == "code_inline":
            # Opaque placeholder: keeps ``[`x`][missing]`` in one segment without
            # letting brackets inside the code span shape the reference check.
            current.append("code")
        else:  # links, images and raw HTML end the literal run
            flush()
    flush()
    return segments


def _is_closed(fence: Token, lines: list[str]) -> bool:
    if not fence.map:
        return True
    start, end = fence.map
    if end - 1 <= start:
        return False
    closing = _CLOSING_FENCE.match(lines[end - 1])
    if not closing:
        return False
    run = closing.group("run")
    return run[0] == fence.markup[0] and len(run) >= len(fence.markup)


def parse_guide(path: Path) -> Guide:
    try:
        text = read_guide_text(path)
    except LoadError as exc:
        label = (
            "invalid UTF-8" if exc.kind == LoadErrorKind.DECODE else "cannot read guide"
        )
        return Guide(path, None, GuideError(exc.kind, f"{label}: {exc}"), None)
    front: str | None = None
    front_error: GuideError | None = None
    metadata: object = None
    body = text
    match = _FRONT.match(text)
    if match:
        front = match.group("body")
        body = text[match.end() :]
        try:
            metadata = load_safe_yaml_text(
                front, path, line_offset=text[: match.start("body")].count("\n")
            )
        except LoadError as exc:  # e.g. date: 2026-02-31
            front_error = GuideError(exc.kind, f"invalid YAML front matter: {exc}")
    elif _FRONT_START.match(text):
        front_error = GuideError("front-matter", "unterminated YAML front matter")
    else:
        front_error = GuideError("front-matter", "missing YAML front matter")
    guide = Guide(path, front, front_error, metadata)
    env: dict = {}
    tokens = _MD.parse(body, env)
    lines = body.splitlines()
    occurrences: dict[str, int] = {}
    fence_positions: list[tuple[int, Fence]] = []
    for index, token in enumerate(tokens):
        if token.type in {"html_block", "html_inline"}:
            guide.has_html = True
        elif token.type == "fence":
            fence = Fence(
                (token.map or [0])[0] + 1,
                token.info.strip(),
                token.content,
                _is_closed(token, lines),
            )
            guide.fences.append(fence)
            fence_positions.append((index, fence))
            if not fence.closed:
                guide.errors.append(f"unterminated code fence at line {fence.line}")
        elif token.type == "heading_open":
            inline = tokens[index + 1]
            slug = _unique_slug(_slug(_plain_text(inline)), occurrences)
            guide.headings.append(Heading(int(token.tag[1]), inline.content, slug))
        elif token.type == "inline":
            for tag in TAG.finditer(token.content):
                guide.tag_ids.extend(split_ids(tag.group(1)))
            for child in token.children or []:
                if child.type == "link_open":
                    guide.destinations.append(str(child.attrGet("href") or ""))
                elif child.type == "image":
                    guide.destinations.append(str(child.attrGet("src") or ""))
                elif child.type == "html_inline":
                    guide.has_html = True
            guide.errors.extend(
                f"undefined reference or malformed link/image: {segment.strip()}"
                for segment in _text_segments(token)
                if _BROKEN_SYNTAX.search(segment)
            )
    guide.destinations.extend(
        str(ref.get("href", "")) for ref in env.get("references", {}).values()
    )
    _pair_fences(guide, tokens, fence_positions)
    return guide


def _pair_fences(guide: Guide, tokens: list[Token], positions: list[tuple[int, Fence]]) -> None:
    """A runnable fence must be the token immediately before its expected-output fence."""
    by_index = dict(positions)
    consumed: set[int] = set()
    for index, fence in positions:
        classes = fence.classes
        if "runnable" in classes and "expected-output" in classes:
            guide.pairing_malformed = True
        elif "runnable" in classes:
            following = by_index.get(index + 1)
            if following is not None and "expected-output" in following.classes:
                guide.pairs.append((fence, following))
                consumed.add(index + 1)
            else:
                guide.pairing_malformed = True
    for index, fence in positions:
        if "expected-output" in fence.classes and index not in consumed:
            guide.pairing_malformed = True


class FrameworkError(ValueError):
    """The framework index could not be read; carries the source file name."""


def framework_ids(root: Path) -> tuple[set[str], set[str]]:
    """Read actual LO/EK record identifiers from structured framework YAML."""
    los: set[str] = set()
    eks: set[str] = set()

    def visit(value: object, collection: str = "") -> None:
        if isinstance(value, dict):
            identifier = value.get("id")
            if isinstance(identifier, str):
                if re.fullmatch(r"LO-[A-Za-z0-9.-]+", identifier):
                    los.add(identifier)
                elif re.fullmatch(r"EK-[A-Za-z0-9.-]+", identifier):
                    eks.add(identifier)
                elif collection == "learning_objectives" and re.fullmatch(
                    r"\d+\.\d+\.[A-Z]", identifier
                ):
                    los.add(f"LO-{identifier}")
                elif collection == "essential_knowledge" and re.fullmatch(
                    r"\d+\.\d+\.[A-Z]\.\d+", identifier
                ):
                    eks.add(f"EK-{identifier}")
            for name, child in value.items():
                visit(child, name)
        elif isinstance(value, list):
            for child in value:
                visit(child, collection)

    for path in sorted((root / "specs/framework").rglob("*")):
        if path.is_file() and path.suffix.lower() in {".yaml", ".yml"}:
            try:
                visit(load_safe_yaml(path))
            except LoadError as exc:
                raise FrameworkError(f"{path}: cannot read framework YAML: {exc}") from exc
    return los, eks


def _guide_children(inline: Token) -> Iterator[Token]:
    for child in inline.children or []:
        yield child
        if child.type == "image":
            yield from _guide_children(child)


def guide_artifacts(path: Path) -> Iterator[Segment]:
    """Keep code spans in their sentence so file verbs still apply across Markdown runs."""
    text = read_guide_text(path)
    front = _FRONT.match(text)
    offset = 0
    if front:
        yaml_line_offset = text[: front.start("body")].count("\n")
        offset = text[: front.end()].count("\n")
        text = text[front.end() :]
        metadata = load_safe_yaml_text(
            front.group("body"), path, line_offset=yaml_line_offset
        )
        if isinstance(metadata, dict) and isinstance(metadata.get("title"), str):
            yield Segment("line 1", metadata["title"])
    for token in _MD.parse(text):
        field = f"line {offset + (token.map or [0])[0] + 1}"
        if token.type in {"fence", "code_block"}:
            yield Segment(field, token.content, CODE)
        elif token.type == "inline":
            rendered = ""
            spans = []
            for child in _guide_children(token):
                if child.type in {"link_open", "image"}:
                    target = str(child.attrGet("href") or child.attrGet("src") or "")
                    if _EXTERNAL.match(target):
                        yield Segment(
                            field, "https:" + target if target.startswith("//") else target
                        )
                elif child.type in {"softbreak", "hardbreak"}:
                    rendered += " "
                elif child.type == "text":
                    rendered += child.content
                elif child.type == "code_inline":
                    start = len(scan_text(rendered))
                    rendered += child.content
                    spans.append((start, len(scan_text(rendered))))
            yield Segment(field, rendered, inline_code=tuple(spans))


def guide_candidates(path: Path, *, missing_ok: bool = False) -> list[Path]:
    """List candidate names without requiring discovered entries to be readable."""
    try:
        root = guide_stat(path, allow_directory=True)
    except LoadError as error:
        if missing_ok and isinstance(error.__cause__, FileNotFoundError) and not path.is_symlink():
            return []
        raise
    if not stat.S_ISDIR(root.st_mode):
        return [path]
    return sorted(item for item in path.rglob("*.md") if item.name.lower() != "readme.md")


def guide_files(
    path: Path, *, missing_ok: bool = False, errors: list[str] | None = None
) -> list[Path]:
    try:
        candidates = guide_candidates(path, missing_ok=missing_ok)
    except (LoadError, OSError) as error:
        if errors is None:
            raise
        errors.append(str(error))
        return []
    files = []
    for item in candidates:
        try:
            guide_stat(item)
        except LoadError as error:
            if errors is None:
                raise
            errors.append(str(error))
        else:
            files.append(item)
    return files


def _link_errors(guide: Guide) -> list[str]:
    errors: list[str] = []
    for raw in dict.fromkeys(guide.destinations):
        destination = raw.strip()
        if _EXTERNAL.match(destination):
            continue
        encoded_target, _, fragment = destination.partition("#")
        target = unquote(encoded_target)
        if "\x00" in target:
            errors.append(f"broken link or image: {encoded_target}")
            continue
        fragment = unquote(fragment)
        local = guide.path.parent / target if target else guide.path
        if target.startswith("/"):
            errors.append(f"link or image must be relative: {target}")
            continue
        markdown_fragment = bool(target and fragment and local.suffix.lower() == ".md")
        if target and not markdown_fragment and not local.exists():
            errors.append(f"broken link or image: {target}")
            continue
        if fragment:
            if not target:
                slugs = guide.slugs
            elif markdown_fragment:
                linked_guide = parse_guide(local)
                issue = linked_guide.front_matter_error
                if issue and issue.kind != "front-matter":
                    errors.append(f"{local}: {issue.message}")
                    continue
                slugs = linked_guide.slugs
            else:
                continue
            if fragment not in slugs:
                errors.append(f"broken fragment: {target}#{fragment}")
    return errors


def front_matter_schema_error(guide: Guide) -> str | None:
    """Shared by lint and coverage: the structural front-matter contract."""
    metadata = guide.metadata
    if (
        not isinstance(metadata, dict)
        or not isinstance(metadata.get("unit"), (str, int))
        or not isinstance(metadata.get("title"), str)
        or not isinstance(metadata.get("topics"), list)
    ):
        return "front matter requires unit, title, and topics[]"
    return None


def validate_guide(path: Path, known_los: set[str], known_eks: set[str]) -> list[str]:
    def relative(item: str) -> str:
        return f"{path}: {item}"

    guide = parse_guide(path)
    if guide.front_matter_error:
        return [relative(guide.front_matter_error.message)]
    errors: list[str] = []
    if schema_error := front_matter_schema_error(guide):
        errors.append(relative(schema_error))
    errors.extend(relative(error) for error in guide.errors)
    if guide.has_html:
        errors.append(relative("raw HTML is not allowed"))
    levels = [heading.level for heading in guide.headings]
    if any(current > previous + 1 for previous, current in zip(levels, levels[1:])):
        errors.append(relative("heading levels skip a level"))
    if any(not TAG.search(heading.text) for heading in guide.headings):
        errors.append(relative("every section heading needs a coverage tag"))
    errors.extend(relative(error) for error in _link_errors(guide))
    for value in guide.tag_ids:
        if value not in known_los and value not in known_eks:
            errors.append(relative(f"unknown coverage id: {value}"))
    if guide.pairing_malformed:
        errors.append(
            relative("every runnable block needs an immediately following expected-output block")
        )
    return errors


def _parse_block(content: str, directory: Path) -> list[list[str]]:
    """Validate every command in a block against the closed grammar before any runs."""
    commands: list[list[str]] = []
    for line in content.splitlines():
        if line.strip():
            argv = shlex.split(line)
            validate_argv(argv, directory)
            commands.append(argv)
    return commands


def run_examples(path: Path, *, missing_ok: bool = False) -> list[str]:
    errors: list[str] = []
    for guide_path in guide_files(path, missing_ok=missing_ok, errors=errors):
        guide = parse_guide(guide_path)
        issue = guide.front_matter_error
        if issue and issue.kind != "front-matter":
            errors.append(f"{guide_path}: {issue.message}")
            continue
        if guide.errors or guide.pairing_malformed:
            errors.append(f"{guide_path}: malformed runnable/expected-output blocks")
            continue
        for index, (block, expected) in enumerate(guide.pairs, 1):
            with tempfile.TemporaryDirectory(prefix="apcy-example-") as directory:
                work = Path(directory)
                actual = ""
                try:
                    commands = _parse_block(block.content, work)
                    for argv in commands:
                        validate_argv(argv, work)  # re-check paths right before running
                        result = subprocess.run(
                            argv,
                            cwd=directory,
                            capture_output=True,
                            text=True,
                            errors="replace",
                            stdin=subprocess.DEVNULL,
                            timeout=5,
                            env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"},
                        )
                        actual += result.stdout
                        if result.returncode:
                            raise ValueError(
                                result.stderr.strip() or f"exit status {result.returncode}"
                            )
                except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
                    errors.append(f"{guide_path}: runnable block {index}: {exc}")
                    continue
                want = normalize_output(expected.content)
                actual = normalize_output(actual)
                if actual.rstrip("\n") != want.rstrip("\n"):
                    diff = "\n".join(
                        difflib.unified_diff(
                            want.splitlines(),
                            actual.splitlines(),
                            fromfile="expected",
                            tofile="actual",
                            lineterm="",
                        )
                    )
                    errors.append(f"{guide_path}: runnable block {index} output mismatch\n{diff}")
    return errors


def normalize_output(output: str) -> str:
    """Normalize common date stamps and the current account name."""
    output = re.sub(r"\b\d{4}-\d{2}-\d{2}(?:[T ][0-9:.+-]+Z?)?\b", "<date>", output)
    output = re.sub(
        r"\b[A-Z][a-z]{2}\s+[A-Z][a-z]{2}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2}\s+\d{4}\b", "<date>", output
    )
    owner = getpass.getuser()
    if owner:
        output = re.sub(rf"\b{re.escape(owner)}\b", "<owner>", output)
    return output


def coverage(
    path: Path, root: Path, require_full: bool, *, missing_ok: bool = False
) -> tuple[str, list[str]]:
    try:
        known_los, known_eks = framework_ids(root)
    except FrameworkError as exc:
        return "# Study coverage\n\nFramework index could not be read.\n", [str(exc)]
    mapped: dict[str, list[str]] = {key: [] for key in known_los | known_eks}
    units: dict[str, list[str]] = {}
    problems: list[str] = []
    for guide_path in guide_files(path, missing_ok=missing_ok, errors=problems):
        guide = parse_guide(guide_path)
        if guide.front_matter_error:
            problems.append(f"{guide_path}: {guide.front_matter_error.message}")
        elif schema_error := front_matter_schema_error(guide):
            problems.append(f"{guide_path}: {schema_error}")
        metadata = guide.metadata
        unit = str(metadata.get("unit", "unknown")) if isinstance(metadata, dict) else "unknown"
        for heading in guide.headings:
            section = f"{guide_path.as_posix()} — {heading.text.strip()}"
            for tag in TAG.finditer(heading.text):
                for key in split_ids(tag.group(1)):
                    if key in mapped:
                        mapped[key].append(section)
                        units.setdefault(unit, []).append(f"{key}: {section}")
    uncovered = sorted(key for key, sections in mapped.items() if not sections)
    lines = ["# Study coverage", "", "## Per unit", ""]
    for unit in sorted(units):
        lines.extend(
            [f"### Unit {unit}", "", *[f"- {entry}" for entry in sorted(set(units[unit]))], ""]
        )
    for key in sorted(mapped):
        lines.append(f"- {key}: {', '.join(mapped[key]) or 'uncovered'}")
    if require_full:
        if not mapped:
            problems.append("framework index has no LO or EK ids; nothing to cover")
        elif uncovered:
            problems.append(f"uncovered framework ids: {', '.join(uncovered)}")
    return "\n".join(lines) + "\n", problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="apcy study")
    sub = parser.add_subparsers(dest="action", required=True)
    lint = sub.add_parser("lint")
    lint.add_argument("path", nargs="?")
    cov = sub.add_parser("coverage")
    cov.add_argument("path", nargs="?")
    cov.add_argument("--require-full", action="store_true")
    cov.add_argument("--root", default=".")
    run = sub.add_parser("run-examples")
    run.add_argument("path", nargs="?")
    drills = sub.add_parser("drills", help="generate worksheets and answers per topic")
    drills.add_argument("--check", action="store_true", help="check without writing")
    index = sub.add_parser("index", help="generate the study checklist, plan, glossary and index")
    index.add_argument("--check", action="store_true", help="check without writing")
    args = parser.parse_args(argv)
    if args.action == "index":
        from apcy.study_index import generate_index

        problems = generate_index(Path.cwd(), check=args.check)
        if problems:
            print("\n".join(problems), file=sys.stderr)
            return 1
        print("study index passed")
        return 0
    if args.action == "drills":
        from apcy.drill_sheets import generate

        return generate(args.check)
    errors: list[str] = []
    paths = (Path(args.path),) if args.path else STUDY_PATHS
    if args.action == "lint":
        try:
            los, eks = framework_ids(Path.cwd())
        except FrameworkError as exc:
            los, eks = set(), set()
            errors.append(str(exc))
        for path in paths:
            for guide in guide_files(path, missing_ok=args.path is None, errors=errors):
                errors.extend(validate_guide(guide, los, eks))
    elif args.action == "coverage":
        report, errors = coverage(
            Path(args.path or STUDY_PATHS[0]),
            Path(args.root),
            args.require_full,
            missing_ok=args.path is None,
        )
        output = Path(args.root) / "build/coverage.md"
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(report, encoding="utf-8")
        print(f"Wrote {output}")
    else:
        for path in paths:
            errors.extend(run_examples(path, missing_ok=args.path is None))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"study {args.action} passed")
    return 0
