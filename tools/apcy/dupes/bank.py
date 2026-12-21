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

from apcy import drill_bank
from apcy.dupes.normalize import RegistryMasks, block_lines, normalize, signed_tokens, tokens
from apcy.package import resolve_stimulus
from apcy.validate import part_label
from apcy.yamlio import LoadError, load_yaml

FINGERPRINT_PARTS = ("task_shape", "concept", "evidence_kind", "direction")
OPTION_LETTERS = ("A", "B", "C", "D")
SECTION = "<opt>"


@dataclass
class Unit:
    id: str
    kind: str  # "item", "frq-part" or "question"
    exam: str
    bank: str  # "exam", "drill" or "guide"
    path: str
    lo: tuple[str, ...]
    fingerprint: dict[str, str] | None
    group: str | None  # units of one group share their stimulus or sources by construction
    context: list[str]  # normalized stimulus (or cited FRQ sources), one line per block line
    body: list[str]  # normalized stem (or prompt) lines
    options: list[str]  # normalized option texts, sorted
    options_light: list[
        str
    ]  # lower-cased option texts, signs kept, sorted (when masking collapses)
    # The leak search reads these four with numbers, addresses and ports left as written.
    key_text: str = ""  # normalized text of the keyed option
    explanation: str = ""  # normalized explanation
    own_text: str = ""  # normalized text of the unit itself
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
        """The sorted tuple of all four normalized options, kept with their multiplicity.

        When all four options collapse to the same placeholder (such as `<n>`), masking
        has erased what tells the options apart, so the lower-cased raw texts are compared instead.
        A sign does not make a placeholder another one: `-<n>, -<n>, <n>, <n>` is a set of numbers
        too, and is not evidence that two questions share their options.
        A mixed set keeps its placeholders (two addresses and two phrases): re-addressing it or
        reordering it does not make it a new set.
        """
        if not self.options:
            return None
        unsigned = {option.lstrip("-\u2212+ ") for option in self.options}
        if len(unsigned) == 1 and placeholder_only(next(iter(unsigned))):
            return ("raw", *self.options_light)
        return ("norm", *self.options)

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

    @property
    def guide_count(self) -> int:
        return sum(unit.bank == "guide" for unit in self.units)

    @property
    def exam_count(self) -> int:
        return sum(unit.bank == "exam" for unit in self.units)


def padded(text: str) -> str:
    return f" {' '.join(tokens(text))} "


def placeholder_only(text: str) -> bool:
    """True when normalized text holds no word besides placeholders (or nothing at all)."""
    return all(word.startswith("<") for word in tokens(text))


def _option_lines(value: Any) -> list[str]:
    """An option is a list of blocks (the exam records) or plain text (the Calculus BC records)."""
    return [value] if isinstance(value, str) else block_lines(value)


def _figure_lines(data: dict[str, Any]) -> list[str]:
    """What a student with the figure reads besides the stem: its alt text and long description
    (the Calculus BC records keep both beside the stem; the exam records have no such field)."""
    figure = data.get("figure")
    if not isinstance(figure, dict):
        return []
    return [text for key in ("alt", "long_description") if isinstance(text := figure.get(key), str)]


def _graph_option_descriptions(data: dict[str, Any]) -> dict[str, str] | None:
    """Read lettered graph descriptions for BC graph-choice options, when complete and valid."""
    slot, figure = data.get("slot"), data.get("figure")
    if (
        not isinstance(slot, dict)
        or slot.get("figure") != "option-graphs"
        or not isinstance(figure, dict)
    ):
        return None
    description = figure.get("long_description")
    if not isinstance(description, str):
        return None
    matches = list(re.finditer(r"(?m)(?:^|\s)([A-D]):\s*", description))
    if len(matches) != len(OPTION_LETTERS) or {match.group(1) for match in matches} != set(
        OPTION_LETTERS
    ):
        return None
    result = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(description)
        text = description[match.end() : end].strip()
        if not text:
            return None
        result[match.group(1)] = text
    return result


def _passage_lines(data: dict[str, Any]) -> list[str]:
    """The text a student reads before the stem in an SAT record (`passage`): the paragraphs of a
    text, the labelled texts of a pair, the lead and notes of a notes passage, and a table's cells
    and alt text. The exam and Calculus BC records have no such field."""
    passage = data.get("passage")
    if not isinstance(passage, dict):
        return []
    lines: list[str] = []
    for key in ("paragraphs", "notes"):
        value = passage.get(key)
        if isinstance(value, list):
            lines += [text for text in value if isinstance(text, str)]
    if isinstance(passage.get("lead"), str):
        lines.append(passage["lead"])
    for text in passage.get("texts") or []:
        if isinstance(text, dict):
            lines += [p for p in text.get("paragraphs") or [] if isinstance(p, str)]
    table = passage.get("table")
    if isinstance(table, dict):
        columns = table.get("columns")
        rows = table.get("rows")
        lines += [" ".join(map(str, columns))] if isinstance(columns, list) else []
        lines += [" ".join(map(str, row)) for row in rows or [] if isinstance(row, list)]
        if isinstance(table.get("alt"), str):
            lines.append(table["alt"])
    return lines


def _norm_lines(
    lines: list[str], masks: RegistryMasks | None, literal_numbers: bool = False
) -> list[str]:
    result = [normalize(line, masks, literal_numbers=literal_numbers) for line in lines]
    return [line for line in result if tokens(line)]


def _fingerprint(value: Any) -> dict[str, str] | None:
    if isinstance(value, dict) and all(isinstance(value.get(p), str) for p in FINGERPRINT_PARTS):
        return {part: value[part] for part in FINGERPRINT_PARTS}
    return None


def _is_bc_frq(data: dict[str, Any]) -> bool:
    """A Calculus BC free-response record: a shared `stem` and lettered `parts` that each carry a
    `rubric` (the exam FRQ records have `parts` and `sources` and no `stem`)."""
    parts = data.get("parts")
    return (
        "stem" in data
        and isinstance(parts, list)
        and bool(parts)
        and all(isinstance(p, dict) and "rubric" in p for p in parts)
    )


def _classify(data: Any) -> str | None:
    if not isinstance(data, dict):
        return None
    if "stem" in data and "options" in data:
        return "item"
    if "stem" in data and isinstance(data.get("key"), list) and isinstance(data.get("slot"), dict):
        return "item"  # an SAT student-produced response record: a stem and a key, no options
    if _is_bc_frq(data):
        return "bc-frq"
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
        if root.parts[-2:] == drill_bank.ROOT.parts and path.is_relative_to(root / "generated"):
            continue
        found.append(path)
    return found


def load_bank(
    exam_roots: list[Path],
    drill_roots: list[Path],
    masks: RegistryMasks | None,
    skip_fixtures: bool,
) -> Bank:
    bank = Bank()
    items: list[tuple[Path, dict[str, Any], str]] = []
    frqs: list[tuple[Path, dict[str, Any], str]] = []
    bc_frqs: list[tuple[Path, dict[str, Any], str]] = []
    stimuli: dict[str, dict[str, dict[str, Any]]] = {}  # exam -> stimulus id -> record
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
                elif kind == "bc-frq":
                    bc_frqs.append((path, data, default_bank))
                elif kind == "stimulus":
                    stimuli.setdefault(str(data.get("exam")), {})[str(data["id"])] = data
    seen: dict[str, str] = {}

    def add(unit: Unit) -> None:
        if unit.id in seen:
            bank.errors.append(f"{unit.path}: id {unit.id} already used in {seen[unit.id]}")
            return
        seen[unit.id] = unit.path
        bank.units.append(unit)

    for path, data, default_bank in items:
        unit = _item_unit(path, data, default_bank, stimuli, masks, bank.errors)
        if unit is not None:
            add(unit)
    for path, data, default_bank in frqs:
        for unit in _frq_units(path, data, default_bank, masks, bank):
            add(unit)
    for path, data, default_bank in bc_frqs:
        for unit in _bc_frq_units(path, data, default_bank, masks, bank.errors):
            add(unit)
    bank.units.sort(key=lambda unit: unit.id)
    return bank


def _stimulus_lines(resolved: Any) -> list[str]:
    """Title and blocks of a resolved stimulus (a referenced record or an inline slot)."""
    if not isinstance(resolved, dict):
        return []
    title = resolved.get("title")
    return [title if isinstance(title, str) else "", *block_lines(resolved.get("blocks"))]


def _item_unit(
    path: Path,
    data: dict[str, Any],
    default_bank: str,
    stimuli: dict[str, dict[str, dict[str, Any]]],
    masks: RegistryMasks | None,
    errors: list[str],
) -> Unit | None:
    item_id = data.get("id")
    options = data.get("options")
    if isinstance(options, dict) and not options:
        options = None
    if options is None and isinstance(data.get("key"), list) and isinstance(data.get("slot"), dict):
        options = {}  # an SAT student-produced response record has a key list and no options
    if not isinstance(item_id, str) or not isinstance(options, dict):
        errors.append(f"{path}: not a usable item record (needs `id`, `stem` and `options`)")
        return None
    # The exam records name their pack `exam` and their worked answer `explanation`; the Calculus
    # BC records name the form `form` and the answer `solution`.
    exam = str(data.get("exam", data.get("form", "")))
    slot = data.get("stimulus")
    group: str | None = None
    stimulus_id: str | None = None
    known = stimuli.get(exam, {})
    if isinstance(slot, dict) and "ref" in slot:
        ref = slot["ref"]
        if not isinstance(ref, str) or ref not in known:
            errors.append(f"{path}: stimulus {ref} not found in the scanned directories")
            return None
        group = f"{exam}:{ref}"
        stimulus_id = ref
    graph_descriptions = _graph_option_descriptions(data)
    context_raw = [
        *_stimulus_lines(resolve_stimulus(data, known)),
        *_passage_lines(data),
        *(
            [text for text in _figure_lines(data) if text != data["figure"].get("long_description")]
            if graph_descriptions is not None
            else _figure_lines(data)
        ),
    ]
    letters = [letter for letter in OPTION_LETTERS if letter in options] or sorted(options)
    raw_options = {letter: " ".join(_option_lines(options[letter])) for letter in letters}
    if graph_descriptions is not None:
        raw_options = {
            letter: graph_descriptions[letter]
            if isinstance(value, str) and re.fullmatch(r"\s*Graph\s+[A-D]\s*", value, re.IGNORECASE)
            else " ".join(_option_lines(options[letter]))
            for letter, value in options.items()
            if letter in letters
        }
    stem_lines = block_lines(data.get("stem"))
    worked = data.get("explanation", data.get("solution", data.get("rationale")))
    explanation_lines = block_lines(worked)
    context = _norm_lines(context_raw, masks)
    body = _norm_lines(stem_lines, masks)
    normalized = {letter: normalize(text, masks) for letter, text in raw_options.items()}
    key = data.get("key")
    # What the leak search reads: the same text with every number left as written.
    lit_context = _norm_lines(context_raw, masks, True)
    lit_body = _norm_lines(stem_lines, masks, True)
    lit_options = {
        letter: normalize(text, masks, literal_numbers=True) for letter, text in raw_options.items()
    }
    fields = {"stem": padded(" ".join(lit_body))}
    for letter in letters:
        fields[f"option {letter}"] = padded(lit_options[letter])
    if lit_context:
        fields["stimulus"] = padded(" ".join(lit_context))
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
        options_light=sorted(" ".join(signed_tokens(text)) for text in raw_options.values()),
        key_text=lit_options.get(key, "") if isinstance(key, str) else "",
        explanation=" ".join(_norm_lines(explanation_lines, masks, True)),
        fields=fields,
        stimulus_id=stimulus_id,
    )
    unit.own_text = " ".join([" ".join(lit_context), " ".join(lit_body), *lit_options.values()])
    return unit


def _frq_units(
    path: Path,
    data: dict[str, Any],
    default_bank: str,
    masks: RegistryMasks | None,
    bank: Bank,
) -> list[Unit]:
    exam = str(data.get("exam", ""))
    sources: dict[str, list[str]] = {}
    fields = bank.frq_fields.setdefault(exam, {})
    for source in data.get("sources") or []:
        if not isinstance(source, dict):
            continue
        source_id = str(source.get("id", ""))
        raw = [str(source.get("title", "")), *block_lines(source.get("blocks"))]
        sources[source_id] = _norm_lines(raw, masks)
        fields[f"FRQ source {source_id}"] = padded(" ".join(_norm_lines(raw, masks, True)))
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
        prompt = [str(part.get("verb", "")), *block_lines(part.get("prompt"))]
        body = _norm_lines(prompt, masks)
        label = part_label(part)  # "A", "B.ii": the label the exam itself uses
        fields[f"FRQ prompt {label}"] = padded(" ".join(_norm_lines(prompt, masks, True)))
        lo = part.get("lo")
        unit = Unit(
            id=f"{exam}-frq-{label}",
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


def _bc_frq_units(
    path: Path,
    data: dict[str, Any],
    default_bank: str,
    masks: RegistryMasks | None,
    errors: list[str],
) -> list[Unit]:
    """One unit for each part of a Calculus BC free-response question (`<id>/<part>`).

    The shared stem and the figure's alt text and long description are the part's context, the
    part's own stem is its body, the reference answer is its key and the worked solution its
    explanation, so the near-duplicate screen and the leak search read a written part as they read
    a multiple-choice item. The parts of one question form a group (they share a stimulus).
    """
    question = data.get("id")
    if not isinstance(question, str):
        errors.append(f"{path}: a free-response record needs an `id`")
        return []
    exam = str(data.get("form", ""))
    context_raw = [*block_lines(data.get("stem")), *_figure_lines(data)]
    context = _norm_lines(context_raw, masks)
    lit_context = _norm_lines(context_raw, masks, True)
    units = []
    for part in data["parts"]:
        letter = part.get("part")
        if not isinstance(letter, str):
            errors.append(f"{path}: a free-response part is missing its `part` letter")
            continue
        stem_lines = block_lines(part.get("stem"))
        body = _norm_lines(stem_lines, masks)
        lit_body = _norm_lines(stem_lines, masks, True)
        answer = part.get("answer")
        answer_text = answer.get("text", "") if isinstance(answer, dict) else ""
        fields = {"prompt": padded(" ".join(lit_body))}
        if lit_context:
            fields["stimulus"] = padded(" ".join(lit_context))
        unit = Unit(
            id=f"{question}/{letter}",
            kind="frq-part",
            exam=exam,
            bank=default_bank,
            path=str(path),
            lo=(),
            fingerprint=None,
            group=f"{exam}:{question}",
            context=context,
            body=body,
            options=[],
            options_light=[],
            key_text=normalize(str(answer_text), masks, literal_numbers=True),
            explanation=" ".join(_norm_lines(block_lines(part.get("solution")), masks, True)),
            fields=fields,
        )
        unit.own_text = " ".join([" ".join(lit_context), " ".join(lit_body)])
        units.append(unit)
    return units
