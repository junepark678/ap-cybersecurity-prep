"""Load every comparable unit (Section I item, FRQ part) from exam and drill directories.

Records are found by shape, not by directory name, so exam packs and drill packs can be laid out
differently: a mapping with `stem` and `options` is an item, one with `parts` and `sources` is an
FRQ, one with `kind`, `title` and `blocks` and an `id` is a stimulus. Schema checking is
`apcy validate`'s job; this loader only refuses what it cannot compare.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from apcy.dupes.normalize import block_lines, light, normalize, tokens
from apcy.yamlio import LoadError, load_yaml

FINGERPRINT_PARTS = ("task_shape", "concept", "evidence_kind", "direction")
OPTION_LETTERS = ("A", "B", "C", "D")
SECTION = "<opt>"


@dataclass
class Unit:
    id: str
    kind: str  # "item" or "frq-part"
    exam: str
    bank: str  # "exam" or "drill"
    path: str
    lo: tuple[str, ...]
    fingerprint: dict[str, str] | None
    group: str | None  # units of one group share their stimulus or sources by construction
    context: list[str]  # normalized stimulus (or cited FRQ sources), one line per block line
    body: list[str]  # normalized stem (or prompt) lines
    options: list[str]  # normalized option texts, sorted
    options_light: list[str]  # lower-cased option texts, sorted (used when masking collapses)
    key_text: str = ""  # normalized text of the keyed option
    explanation: str = ""  # normalized explanation
    own_text: str = ""  # padded normalized text of the unit itself
    fields: dict[str, str] = field(default_factory=dict)  # leak search targets, padded
    stimulus_id: str | None = None

    def context_words(self) -> list[str]:
        return [word for line in self.context for word in tokens(line)]

    def body_words(self) -> list[str]:
        words = [word for line in self.body for word in tokens(line)]
        for option in self.options:
            words.append(SECTION)
            words.extend(tokens(option))
        return words

    def option_key(self) -> tuple[str, ...] | None:
        if not self.options:
            return None
        if len(set(self.options)) == len(self.options):
            return ("n", *self.options)
        return ("l", *self.options_light)

    def sections(self) -> list[str]:
        """Labelled normalized lines, the material of the report's diff."""
        lines = [f"stimulus: {line}" for line in self.context]
        lines += [f"{'stem' if self.kind == 'item' else 'prompt'}: {line}" for line in self.body]
        lines += [f"option: {text}" for text in self.options]
        return lines


@dataclass
class Bank:
    units: list[Unit] = field(default_factory=list)
    frq_fields: dict[str, dict[str, str]] = field(default_factory=dict)  # exam -> field -> text
    errors: list[str] = field(default_factory=list)


def padded(text: str) -> str:
    return f" {' '.join(tokens(text))} "


def _norm_lines(lines: list[str], names: re.Pattern[str] | None) -> list[str]:
    result = [normalize(line, names) for line in lines]
    return [line for line in result if tokens(line)]


def _fingerprint(value: Any) -> dict[str, str] | None:
    if isinstance(value, dict) and all(isinstance(value.get(p), str) for p in FINGERPRINT_PARTS):
        return {part: value[part] for part in FINGERPRINT_PARTS}
    return None


def _classify(data: Any) -> str | None:
    if not isinstance(data, dict):
        return None
    if "stem" in data and "options" in data:
        return "item"
    if "parts" in data and "sources" in data:
        return "frq"
    if "blocks" in data and "kind" in data and "title" in data and "id" in data:
        return "stimulus"
    return None


def _yaml_files(root: Path, skip_fixtures: bool) -> list[Path]:
    if root.is_file():
        return [root]
    found = []
    for path in sorted(root.rglob("*.yaml")):
        if skip_fixtures and "fixtures" in path.relative_to(root).parts:
            continue
        found.append(path)
    return found


def load_bank(
    exam_roots: list[Path],
    drill_roots: list[Path],
    names: re.Pattern[str] | None,
    skip_fixtures: bool,
) -> Bank:
    bank = Bank()
    items: list[tuple[Path, dict[str, Any], str]] = []
    frqs: list[tuple[Path, dict[str, Any], str]] = []
    stimuli: dict[tuple[str, str], dict[str, Any]] = {}
    for roots, default_bank in ((exam_roots, "exam"), (drill_roots, "drill")):
        for root in roots:
            if not root.exists():
                bank.errors.append(f"{root}: no such file or directory")
                continue
            for path in _yaml_files(root, skip_fixtures):
                try:
                    data = load_yaml(path)
                except LoadError as error:
                    bank.errors.append(str(error))
                    continue
                kind = _classify(data)
                if kind == "item":
                    items.append((path, data, default_bank))
                elif kind == "frq":
                    frqs.append((path, data, default_bank))
                elif kind == "stimulus":
                    stimuli[(str(data.get("exam")), str(data["id"]))] = data
    seen: dict[str, str] = {}

    def add(unit: Unit) -> None:
        if unit.id in seen:
            bank.errors.append(f"{unit.path}: id {unit.id} already used in {seen[unit.id]}")
            return
        seen[unit.id] = unit.path
        bank.units.append(unit)

    for path, data, default_bank in items:
        unit = _item_unit(path, data, default_bank, stimuli, names, bank.errors)
        if unit is not None:
            add(unit)
    for path, data, default_bank in frqs:
        for unit in _frq_units(path, data, default_bank, names, bank):
            add(unit)
    bank.units.sort(key=lambda unit: unit.id)
    return bank


def _item_unit(
    path: Path,
    data: dict[str, Any],
    default_bank: str,
    stimuli: dict[tuple[str, str], dict[str, Any]],
    names: re.Pattern[str] | None,
    errors: list[str],
) -> Unit | None:
    item_id = data.get("id")
    options = data.get("options")
    if not isinstance(item_id, str) or not isinstance(options, dict) or not options:
        errors.append(f"{path}: not a usable item record (needs `id`, `stem` and `options`)")
        return None
    exam = str(data.get("exam", ""))
    slot = data.get("stimulus")
    context_raw: list[str] = []
    group: str | None = None
    stimulus_id: str | None = None
    if isinstance(slot, dict) and "ref" in slot:
        record = stimuli.get((exam, str(slot["ref"])))
        if record is None:
            errors.append(f"{path}: stimulus {slot['ref']} not found in the scanned directories")
            return None
        context_raw = [str(record.get("title", "")), *block_lines(record.get("blocks"))]
        group = f"{exam}:{slot['ref']}"
        stimulus_id = str(slot["ref"])
    elif isinstance(slot, dict) and "blocks" in slot:
        context_raw = block_lines(slot.get("blocks"))
    context = _norm_lines(context_raw, names)
    body = _norm_lines(block_lines(data.get("stem")), names)
    letters = [letter for letter in OPTION_LETTERS if letter in options] or sorted(options)
    raw_options = {letter: " ".join(block_lines(options[letter])) for letter in letters}
    normalized = {letter: normalize(text, names) for letter, text in raw_options.items()}
    key = data.get("key")
    fields = {"stem": padded(" ".join(body))}
    for letter in letters:
        fields[f"option {letter}"] = padded(normalized[letter])
    if context:
        fields["stimulus"] = padded(" ".join(context))
    lo = data.get("lo")
    unit = Unit(
        id=item_id,
        kind="item",
        exam=exam,
        bank=data.get("bank") if data.get("bank") in ("exam", "drill") else default_bank,
        path=str(path),
        lo=(lo,) if isinstance(lo, str) else (),
        fingerprint=_fingerprint(data.get("fingerprint")),
        group=group,
        context=context,
        body=body,
        options=sorted(normalized.values()),
        options_light=sorted(light(text) for text in raw_options.values()),
        key_text=normalized.get(key, "") if isinstance(key, str) else "",
        explanation=" ".join(_norm_lines(block_lines(data.get("explanation")), names)),
        fields=fields,
        stimulus_id=stimulus_id,
    )
    unit.own_text = " ".join([" ".join(context), " ".join(body), *normalized.values()])
    return unit


def _part_id(exam: str, part: dict[str, Any]) -> str:
    sub = part.get("sub")
    label = str(part.get("part", "")).lower()
    return f"{exam}-frq-{label}" + (f"-{sub}" if sub else "")


def _frq_units(
    path: Path,
    data: dict[str, Any],
    default_bank: str,
    names: re.Pattern[str] | None,
    bank: Bank,
) -> list[Unit]:
    exam = str(data.get("exam", ""))
    sources: dict[str, list[str]] = {}
    fields = bank.frq_fields.setdefault(exam, {})
    for source in data.get("sources") or []:
        if not isinstance(source, dict):
            continue
        source_id = str(source.get("id", ""))
        lines = _norm_lines(
            [str(source.get("title", "")), *block_lines(source.get("blocks"))], names
        )
        sources[source_id] = lines
        fields[f"FRQ source {source_id}"] = padded(" ".join(lines))
    units = []
    for part in data.get("parts") or []:
        if not isinstance(part, dict) or "part" not in part:
            bank.errors.append(f"{path}: an FRQ part is missing its `part` letter")
            continue
        cited: list[str] = []
        for row in part.get("evidence_rows") or []:
            source_id = row.get("source") if isinstance(row, dict) else None
            if isinstance(source_id, str) and source_id in sources and source_id not in cited:
                cited.append(source_id)
        context = [line for source_id in cited for line in sources[source_id]]
        body = _norm_lines([str(part.get("verb", "")), *block_lines(part.get("prompt"))], names)
        part_id = _part_id(exam, part)
        fields[f"FRQ prompt {part_id.removeprefix(exam + '-frq-')}"] = padded(" ".join(body))
        lo = part.get("lo")
        unit = Unit(
            id=part_id,
            kind="frq-part",
            exam=exam,
            bank=default_bank,
            path=str(path),
            lo=tuple(lo) if isinstance(lo, list) else (),
            fingerprint=_fingerprint(part.get("fingerprint")),
            group=f"{exam}:frq",
            context=context,
            body=body,
            options=[],
            options_light=[],
        )
        unit.own_text = " ".join([*context, *body])
        units.append(unit)
    return units
