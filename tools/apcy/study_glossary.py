"""Build ``study/glossary.md`` from the key-terms lists in the five unit study guides.

A key-terms list starts at a paragraph that is entirely bold and begins with "Key terms"
(``**Key terms**``, ``**Key terms for lists**``). It runs to the next heading or the next
paragraph that is entirely bold (``**Worked example · …**``, ``**Check yourself**``). Inside
that span only list items and table cells are read; prose paragraphs such as
``**Course rule.** …`` explain the terms but are not part of the list.

Each list item or table cell is split into sentences. Every bold span and every inline code
span in a sentence is a key term, and the sentence is its definition, quoted as written.
A bullet that defines several terms therefore yields several entries. Two shapes are not
terms: a bold run-in label that ends in punctuation (``**Likely.**``) and a sentence that is
nothing but bold text. A table cell that is only a bold term (``**Avoid**``) labels its row
and takes the first sentence of the next cell in that row as its definition.

A term written ``long form (ABBR)`` or ``long (ABBR) tail`` also answers to ``long form`` and
``ABBR`` (``long tail``, ``ABBR tail`` and bare ``ABBR``). Those aliases count for coverage
and are listed as cross-references. A separately defined abbreviation must agree with its
expanded entry.

Terms are compared case-insensitively. A term listed more than once must carry the same
definition every time; otherwise rendering fails and names every differing definition.
The one exception is a name reached only as an abbreviation of other terms and never
defined on its own: ``MAC`` abbreviates both ``Mandatory access control (MAC)`` and
``media access control (MAC) address``. When those terms spell the abbreviation out
differently, its row lists each meaning with that meaning's own guide links, and each
meaning's entry names the others.
Rendering also fails unless every ``terms`` entry of ``specs/framework/unit-N.yaml`` is a
term or alias in the key-terms lists of ``study/guides/unit-N.md``.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

from markdown_it import MarkdownIt
from markdown_it.token import Token

from apcy.study import _FRONT, TAG, _plain_text, _slug, _unique_slug
from apcy.yamlio import LoadError, LoadErrorKind, load_safe_yaml, read_guide_text

GUIDES = Path("study/guides")
FRAMEWORK = Path("specs/framework")
OUTPUT = Path("study/glossary.md")

_MD = MarkdownIt("commonmark").enable("table")
_LABEL = re.compile(r"\*\*Key terms\b[^*]*\*\*")
_ALL_BOLD = re.compile(r"\*\*[^*]+\*\*")
_CODE = re.compile(r"(`+)(.+?)\1", re.S)
# A sentence ends at . ! or ? (optionally followed by a closing quote or bracket) when the
# next sentence starts with a capital, a digit, emphasis, code or an opening bracket/quote.
_BOUNDARY = re.compile(r"(?<=[.!?])[\"”’)]*\s+(?=[A-Z0-9*`(“\"'])")
_RUN_IN = re.compile(r"[.:;!?]$")
_PAREN = re.compile(r"^(?P<head>.+?)\s*\((?P<abbr>[^()]+)\)(?P<tail>.*)$")
_UNIT_FILE = re.compile(r"unit-(\d+)\.ya?ml")
_TOPIC = re.compile(r"^(\d+\.\d+)\b")


@dataclass(frozen=True)
class Location:
    unit: str
    guide: str  # path relative to study/, e.g. guides/unit-1.md
    slug: str
    label: str
    line: int


@dataclass
class Occurrence:
    term: str  # display Markdown for the term (bold text or a code span)
    text: str  # plain text of the term
    definition: str
    location: Location
    sentence_start: bool


@dataclass
class Entry:
    key: str
    occurrences: list[Occurrence] = field(default_factory=list)


def normalize(text: str) -> str:
    """Comparison key for terms: case-folded, single spaces, straight apostrophes."""
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return " ".join(text.split()).casefold()


def _squash(text: str) -> str:
    return " ".join(text.split())


def plain_text(source: str) -> str:
    """What a reader sees: emphasis markers dropped, code spans kept, spaces squashed."""
    tokens = _MD.parseInline(_squash(source))
    parts: list[str] = []
    for child in (tokens[0].children or []) if tokens else []:
        if child.type == "text":
            parts.append(child.content)
        elif child.type == "code_inline":
            parts.append(f"`{child.content}`")
        elif child.type in {"softbreak", "hardbreak"}:
            parts.append(" ")
    return _squash("".join(parts))


def split_sentences(source: str) -> list[str]:
    """Split inline Markdown into sentences without breaking inside code spans."""
    source = _squash(source)
    masked = _CODE.sub(
        lambda match: match.group(1) + "x" * len(match.group(2)) + match.group(1), source
    )
    sentences: list[str] = []
    start = 0
    for match in _BOUNDARY.finditer(masked):
        sentences.append(source[start : match.start()].strip())
        start = match.end()
    sentences.append(source[start:].strip())
    return [sentence for sentence in sentences if sentence]


def _inline_terms(sentence: str) -> tuple[list[tuple[str, str]], bool]:
    """Return (display, plain) for each term in a sentence, and whether it is all bold.

    Bold spans and code spans outside bold are terms. Bold run-in labels ending in
    punctuation are not.
    """
    tokens = _MD.parseInline(sentence)
    children = tokens[0].children or [] if tokens else []
    terms: list[tuple[str, str]] = []
    depth = 0
    plain: list[str] = []
    other_text = False
    for child in children:
        if child.type == "strong_open":
            if depth == 0:
                plain = []
            depth += 1
        elif child.type == "strong_close":
            depth -= 1
            if depth == 0:
                text = _squash("".join(plain))
                if text and not _RUN_IN.search(text):
                    terms.append((f"**{text}**", text))
        elif depth:
            if child.type in {"text", "code_inline"}:
                plain.append(child.content)
            elif child.type in {"softbreak", "hardbreak"}:
                plain.append(" ")
        elif child.type == "code_inline":
            other_text = True
            terms.append((f"`{child.content}`", child.content))
        elif child.type in {"link_open", "image", "html_inline"}:
            raise ValueError(f"key-terms entries may not contain links, images or HTML: {sentence}")
        elif child.type == "text" and child.content.strip():
            other_text = True
        elif child.type in {"em_open", "em_close", "softbreak", "hardbreak", "text"}:
            continue
        else:
            other_text = True
    return terms, not other_text


def _entries_in(source: str) -> Iterator[tuple[str, str, str, bool]]:
    """Yield (display, plain, definition, at sentence start) for each term in a block."""
    for sentence in split_sentences(source):
        terms, all_bold = _inline_terms(sentence)
        if all_bold:
            continue  # a heading-like label, not a definition
        for display, plain in terms:
            yield display, plain, sentence, sentence.startswith(display)


@dataclass
class _Section:
    unit: str
    guide: str
    slug: str
    label: str


def _heading_label(text: str) -> str:
    return _squash(TAG.sub("", text))


def _blocks(path: Path, unit: str) -> Iterator[tuple[_Section, int, list[list[str]], bool]]:
    """Yield the inline sources inside each key-terms list of one guide.

    Each item is (section, line, rows, is_table). A list contributes one row per
    paragraph; a table contributes one row per table row, one string per cell.
    """
    text = read_guide_text(path)
    front = _FRONT.match(text)
    offset = text[: front.end()].count("\n") if front else 0
    body = text[front.end() :] if front else text
    tokens = _MD.parse(body)
    occurrences: dict[str, int] = {}
    section: _Section | None = None
    topic = ""
    active: tuple[_Section, int] | None = None
    index = 0
    while index < len(tokens):
        token = tokens[index]
        if token.type == "heading_open":
            inline = tokens[index + 1]
            slug = _unique_slug(_slug(_plain_text(inline)), occurrences)
            label = _heading_label(inline.content)
            if token.tag == "h2" and (match := _TOPIC.match(label)):
                topic = match.group(1)
            prefix = f"{topic} · " if token.tag != "h2" and topic else ""
            section = _Section(unit, f"guides/{path.name}", slug, f"Unit {unit}, {prefix}{label}")
            active = None
            index += 3
            continue
        if token.level == 0 and token.type == "paragraph_open":
            content = tokens[index + 1].content.strip()
            if _ALL_BOLD.fullmatch(content):
                active = None
                if _LABEL.fullmatch(content):
                    if section is None:
                        raise ValueError(f"{path}: key-terms list before any heading")
                    active = (section, offset + (token.map or [0])[0] + 1)
        if active and token.level == 0 and token.type in {"bullet_list_open", "ordered_list_open"}:
            end = _close(tokens, index)
            rows = [[child.content] for child in tokens[index:end] if child.type == "inline"]
            yield active[0], active[1], rows, False
            index = end
            continue
        if active and token.level == 0 and token.type == "table_open":
            end = _close(tokens, index)
            rows: list[list[str]] = []
            for child in tokens[index:end]:
                if child.type == "tr_open":
                    rows.append([])
                elif child.type == "inline" and rows:
                    rows[-1].append(child.content)
            yield active[0], active[1], rows, True
            index = end
            continue
        index += 1


def _close(tokens: list[Token], start: int) -> int:
    """Index just past the token that closes the block opened at ``start``."""
    opener = tokens[start]
    closing = opener.type.replace("_open", "_close")
    depth = 0
    for index in range(start, len(tokens)):
        if tokens[index].type == opener.type:
            depth += 1
        elif tokens[index].type == closing:
            depth -= 1
            if depth == 0:
                return index + 1
    raise ValueError(f"unclosed {opener.type}")


def guide_occurrences(path: Path, unit: str) -> list[Occurrence]:
    """Every key term in one guide's key-terms lists, in document order."""
    found: list[Occurrence] = []
    lists: dict[int, int] = {}
    for section, line, rows, is_table in _blocks(path, unit):
        lists.setdefault(line, 0)
        location = Location(section.unit, section.guide, section.slug, section.label, line)
        for row in rows:
            for column, cell in enumerate(row):
                sentences = split_sentences(cell)
                terms, all_bold = _inline_terms(cell) if len(sentences) == 1 else ([], False)
                if is_table and all_bold and terms:
                    following = next((other for other in row[column + 1 :] if other.strip()), "")
                    if not following:
                        raise ValueError(f"{path}:{line}: row label {cell} has no definition")
                    definition = split_sentences(following)[0]
                    for display, plain in terms:
                        found.append(Occurrence(display, plain, definition, location, False))
                        lists[line] += 1
                    continue
                for display, plain, definition, start in _entries_in(cell):
                    found.append(Occurrence(display, plain, definition, location, start))
                    lists[line] += 1
    for line, count in lists.items():
        if not count:
            raise ValueError(f"{path}:{line}: key-terms list has no terms")
    if not lists:
        raise ValueError(f"{path}: no key-terms lists")
    return found


def _alias_parts(occurrence: Occurrence) -> tuple[set[str], set[str]]:
    """(spelled-out names, abbreviated names) of a bold ``long (ABBR) tail`` term."""
    term = occurrence.text
    match = _PAREN.match(term) if occurrence.term.startswith("**") else None
    if not match:
        return set(), set()
    head, abbr, tail = match.group("head"), match.group("abbr"), match.group("tail")
    long_names = {_squash(head + tail)}
    short_names = {_squash(abbr + tail)}
    if tail.strip():
        short_names.add(_squash(abbr))

    def keep(names: set[str]) -> set[str]:
        return {name for name in names if name and normalize(name) != normalize(term)}

    return keep(long_names), keep(short_names)


def aliases(occurrence: Occurrence) -> set[str]:
    """Other names a bold term written with a parenthesized abbreviation answers to."""
    long_names, short_names = _alias_parts(occurrence)
    return long_names | short_names


def abbreviations(occurrence: Occurrence) -> set[str]:
    """The abbreviated aliases of a term: ``ABBR tail`` and, with a tail, bare ``ABBR``."""
    return _alias_parts(occurrence)[1]


def expansion(occurrence: Occurrence) -> str:
    """Comparison key for what a parenthesized abbreviation stands for ("" if none)."""
    match = _PAREN.match(occurrence.text) if occurrence.term.startswith("**") else None
    return normalize(match.group("head")) if match else ""


def _shared_abbreviation(name: str, occurrences: list[Occurrence], entries: dict) -> bool:
    """True when ``name`` is reached only as the abbreviation of other terms.

    Such a name is never defined on its own, so the terms it abbreviates may carry
    different definitions: ``MAC`` abbreviates both mandatory access control and a media
    access control address. Each of those terms is still checked under its own name, and a
    name that is also defined directly, or that is a spelled-out alias, stays strict.
    """
    if name in entries:
        return False
    return all(name in {normalize(a) for a in abbreviations(o)} for o in occurrences)


def framework_terms(root: Path) -> dict[str, list[str]]:
    """Unit id -> the terms its framework file lists, in order of first appearance."""
    units: dict[str, list[str]] = {}
    for path in sorted((root / FRAMEWORK).glob("unit-*.y*ml")):
        match = _UNIT_FILE.fullmatch(path.name)
        if not match:
            continue
        data = load_safe_yaml(path)
        terms: list[str] = []

        def visit(value: object) -> None:
            if isinstance(value, dict):
                listed = value.get("terms")
                if isinstance(listed, list):
                    for term in listed:
                        if not isinstance(term, str):
                            raise ValueError(f"{path}: terms must be strings: {term!r}")
                        if term not in terms:
                            terms.append(term)
                for child in value.values():
                    visit(child)
            elif isinstance(value, list):
                for child in value:
                    visit(child)

        visit(data)
        units[str(int(match.group(1)))] = terms
    if not units:
        raise ValueError(f"{root / FRAMEWORK}: no unit framework files")
    return units


def collect(root: Path) -> tuple[dict[str, Entry], dict[str, list[str]]]:
    """Read every guide, check coverage and conflicts, and return entries by key."""
    units = framework_terms(root)
    entries: dict[str, Entry] = {}
    problems: list[str] = []
    for unit in sorted(units, key=int):
        path = root / GUIDES / f"unit-{unit}.md"
        try:
            found = guide_occurrences(path, unit)
        except LoadError as error:
            if error.kind != LoadErrorKind.OS:
                raise
            if isinstance(error.__cause__, FileNotFoundError):
                problems.append(f"{path}: missing study guide for unit {unit}: {error}")
            else:
                problems.append(str(error))
            continue
        names = set()
        for occurrence in found:
            key = normalize(occurrence.text)
            entries.setdefault(key, Entry(key)).occurrences.append(occurrence)
            names.add(key)
            names.update(normalize(alias) for alias in aliases(occurrence))
        missing = [term for term in units[unit] if normalize(term) not in names]
        if missing:
            problems.append(
                f"{path}: framework terms missing from key-terms lists: {', '.join(missing)}"
            )
    by_name: dict[str, list[Occurrence]] = {}
    for key, entry in entries.items():
        for occurrence in entry.occurrences:
            for name in {key, *(normalize(alias) for alias in aliases(occurrence))}:
                by_name.setdefault(name, []).append(occurrence)
    for key in sorted(by_name):
        definitions: dict[str, list[Occurrence]] = {}
        for occurrence in by_name[key]:
            definitions.setdefault(plain_text(occurrence.definition), []).append(occurrence)
        if len(definitions) > 1 and not _shared_abbreviation(key, by_name[key], entries):
            lines = [f"conflicting definitions for {key!r}:"]
            for where in definitions.values():
                definition = _squash(where[0].definition)
                places = ", ".join(
                    f"{root / GUIDES / Path(item.location.guide).name}:{item.location.line}"
                    for item in where
                )
                lines.append(f"  {places}: {definition}")
            problems.append("\n".join(lines))
    if problems:
        raise ValueError("\n".join(problems))
    return entries, units


def _display(entry: Entry, framework: dict[str, str]) -> str:
    """Spell a term as the framework does, else as written away from a sentence start."""
    first = entry.occurrences[0]
    if first.term.startswith("`"):
        return first.term
    if entry.key in framework:
        return f"**{framework[entry.key]}**"
    for occurrence in entry.occurrences:
        if not occurrence.sentence_start:
            return occurrence.term
    return first.term


def unwrap(name: str) -> str:
    """The term inside its display markers: ``**term**`` or a code span."""
    if len(name) > 4 and name.startswith("**") and name.endswith("**"):
        return name[2:-2]
    match = _CODE.fullmatch(name)
    return match.group(2) if match else name


def group(name: str) -> str:
    """The glossary section a displayed term belongs to."""
    first = unwrap(name)[:1]
    return first.upper() if first.isascii() and first.isalpha() else "Symbols and numbers"


def sort_key(name: str) -> tuple[bool, str, str]:
    """Letters A–Z after a leading symbols-and-numbers group; case-insensitive."""
    return (group(name) != "Symbols and numbers", normalize(unwrap(name)), name)


def _guide_links(entries: list[Entry]) -> str:
    locations = dict.fromkeys(item.location for entry in entries for item in entry.occurrences)
    return "; ".join(
        dict.fromkeys(f"[{loc.label}]({loc.guide}#{loc.slug})" for loc in locations)
    )


def render_glossary(root: Path) -> str:
    """Render the glossary for the repository at ``root``.

    Raises ValueError when a term carries different definitions, when a framework term is
    missing from its unit guide's key-terms lists, or when a guide is missing.
    """
    entries, units = collect(root)
    framework = {normalize(term): term for terms in units.values() for term in terms}
    lines_by_name: list[tuple[str, str]] = []
    alias_targets: dict[str, set[str]] = {}
    alias_names: dict[str, str] = {}
    displays: dict[str, str] = {}
    for key, entry in entries.items():
        displays[key] = _display(entry, framework)
        for occurrence in entry.occurrences:
            for alias in aliases(occurrence):
                alias_key = normalize(alias)
                alias_targets.setdefault(alias_key, set()).add(key)
                alias_names.setdefault(alias_key, framework.get(alias_key, alias))
    meanings = {
        alias_key: sorted(targets, key=lambda target: sort_key(displays[target]))
        for alias_key, targets in alias_targets.items()
        if alias_key not in entries
        and len({expansion(entries[target].occurrences[0]) for target in targets}) > 1
    }
    for key, entry in entries.items():
        definition = _squash(entry.occurrences[0].definition)
        links = _guide_links([entry])
        line = f"- {displays[key]}: {definition} ({links})"
        for alias_key, targets in sorted(meanings.items()):
            if key in targets:
                others = ", ".join(displays[target] for target in targets if target != key)
                line += f" **{alias_names[alias_key]}** can also mean {others}."
        own_aliases = {
            normalize(alias) for occurrence in entry.occurrences for alias in aliases(occurrence)
        }
        related = sorted(
            {target for target in alias_targets.get(key, set()) if target != key}
            | {alias for alias in own_aliases if alias in entries},
            key=lambda target: sort_key(displays[target]),
        )
        if related:
            line += " See also " + ", ".join(displays[target] for target in related) + "."
        lines_by_name.append((displays[key], line))
    for alias_key, targets in alias_targets.items():
        if alias_key in entries:
            continue
        name = f"**{alias_names[alias_key]}**"
        if alias_key in meanings:
            each = "; ".join(
                f"{displays[target]} ({_guide_links([entries[target]])})"
                for target in meanings[alias_key]
            )
            line = f"- {name}: stands for more than one term. See {each}."
            lines_by_name.append((name, line))
            continue
        ordered = sorted(targets, key=lambda t: sort_key(displays[t]))
        see = ", ".join(displays[target] for target in ordered)
        links = _guide_links([entries[target] for target in ordered])
        lines_by_name.append((name, f"- {name}: see {see}. ({links})"))
    lines_by_name.sort(key=lambda item: sort_key(item[0]))
    guides = ", ".join(f"[Unit {unit}](guides/unit-{unit}.md)" for unit in sorted(units, key=int))
    output = [
        "# Glossary",
        "",
        "Every key term from the key-terms lists in the unit study guides "
        f"({guides}), in alphabetical order. Each definition is quoted from the guide, "
        "and each link leads back to the section that lists the term. "
        "A term shown with an abbreviation in parentheses is also listed under the "
        "abbreviation and under its spelled-out form. An abbreviation that stands for "
        "more than one term lists each meaning with links to the sections that teach it.",
        "",
        "This file is generated from the guides. Edit the guides, not this file.",
    ]
    current = None
    for name, line in lines_by_name:
        if group(name) != current:
            current = group(name)
            output.extend(["", f"## {current}", ""])
        output.append(line)
    return "\n".join(output) + "\n"
