"""Rules on drafted exams: `apcy blueprint conform` and `apcy keys check`.

Both read `exams/<exam>/items/q*.yaml` (and `stimuli/*.yaml` for shared stimuli) and judge them
against the exam's blueprint. They read only the fields they need and leave schema validation to
`apcy validate`.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from decimal import Decimal
from itertools import groupby
from pathlib import Path
from typing import Any

from apcy import blueprint_constants as K
from apcy.keyrules import distance_violations, grid_violations, make_grid
from apcy.rulelib import Violation, span
from apcy.verify.helpers.capacity import COMPACT_COSTS
from apcy.verify.helpers.firewall import make_packet
from apcy.yamlio import LoadError, load_yaml

NATURAL_ORDER_HINT = (
    "the options are in natural order, so change the distractor values or request a slot change; "
    "do not reorder the options"
)

# -- reading an exam -------------------------------------------------------------------------------


@dataclass
class DraftedExam:
    path: Path
    items: dict[int, dict[str, Any]] = field(default_factory=dict)
    stimuli: dict[str, dict[str, Any]] = field(default_factory=dict)
    problems: list[str] = field(default_factory=list)

    @property
    def name(self) -> str:
        return self.path.name


def load_drafted(path: Path) -> DraftedExam:
    exam = DraftedExam(path)
    for file in sorted((path / "items").glob("q*.yaml")):
        try:
            item = load_yaml(file)
        except LoadError as error:
            exam.problems.append(str(error))
            continue
        number = item.get("number") if isinstance(item, dict) else None
        if not isinstance(number, int) or isinstance(number, bool):
            exam.problems.append(f"{file}: number: expected an integer question number")
        elif number in exam.items:
            exam.problems.append(f"{file}: number: question {number} appears twice")
        else:
            exam.items[number] = item
    for file in sorted((path / "stimuli").glob("*.yaml")):
        try:
            stimulus = load_yaml(file)
        except LoadError as error:
            exam.problems.append(str(error))
            continue
        if isinstance(stimulus, dict) and isinstance(stimulus.get("id"), str):
            exam.stimuli[stimulus["id"]] = stimulus
    return exam


def item_label(exam: DraftedExam, number: int) -> str:
    item = exam.items.get(number, {})
    return str(item.get("id", f"{exam.name} question {number}"))


# -- text and words --------------------------------------------------------------------------------


def inline_text(value: Any) -> str:
    """Plain text of an inline value: a string, or a list of strings and em/code runs."""
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return "".join(inline_text(part) for part in value.values())
    if isinstance(value, list):
        return "".join(inline_text(part) for part in value)
    return ""


def block_text(block: Any) -> str:
    """The words a student reads in one block."""
    if not isinstance(block, dict):
        return ""
    kind = block.get("type")
    parts: list[str] = []
    if kind in ("paragraph", "code"):
        parts.append(inline_text(block.get("text")))
    elif kind == "list":
        parts += [inline_text(entry) for entry in block.get("items", [])]
    elif kind == "log":
        parts += [
            inline_text(row.get("text")) for row in block.get("rows", []) if isinstance(row, dict)
        ]
    elif kind == "table":
        parts += [inline_text(cell) for cell in block.get("columns", [])]
        parts += [inline_text(cell) for row in block.get("rows", []) for cell in row]
    elif kind == "figure":
        parts.append(inline_text(block.get("alt")))
    elif kind == "message":
        for header in block.get("headers", []):
            if isinstance(header, dict):
                parts += [inline_text(header.get("name")), inline_text(header.get("value"))]
        parts.append(blocks_text(block.get("body")))
    elif kind == "excerpt":
        parts += [inline_text(block.get("title")), blocks_text(block.get("body"))]
    if kind in ("log", "table", "figure"):
        parts.append(inline_text(block.get("caption")))
    return " ".join(part for part in parts if part)


def blocks_text(blocks: Any) -> str:
    if not isinstance(blocks, list):
        return ""
    return " ".join(text for text in (block_text(block) for block in blocks) if text)


def word_count(text: str) -> int:
    return len(text.split())


# -- stimulus type ---------------------------------------------------------------------------------


def stimulus_blocks(item: dict[str, Any], exam: DraftedExam) -> list[Any] | None:
    """The blocks of an item's stimulus, resolved; None when a reference does not resolve."""
    stimulus = item.get("stimulus")
    if not isinstance(stimulus, dict):
        return []
    if "ref" in stimulus:
        record = exam.stimuli.get(stimulus["ref"])
        return record.get("blocks", []) if record else None
    return stimulus.get("blocks", [])


def derive_stimulus_type(item: dict[str, Any], exam: DraftedExam) -> str | None:
    """The blueprint stimulus type of a drafted item; None when its shared stimulus is missing.

    The exhibit blocks decide, in this order: a figure, a log, a table, a terminal block
    (command-output), a code block (config-table), a message or excerpt (message-document). A
    stimulus of prose only is message-document when shared by a set and stem-only when inline; an
    item with no stimulus is stem-only.
    """
    blocks = stimulus_blocks(item, exam)
    if blocks is None:
        return None
    kinds = {block.get("type") for block in blocks if isinstance(block, dict)}
    terminal = any(
        isinstance(b, dict) and b.get("type") == "code" and b.get("variant") == "terminal"
        for b in blocks
    )
    if "figure" in kinds:
        return "figure"
    if "log" in kinds:
        return "log"
    if "table" in kinds:
        return "config-table"
    if terminal:
        return "command-output"
    if "code" in kinds:
        return "config-table"
    if kinds & {"message", "excerpt"}:
        return "message-document"
    shared = isinstance(item.get("stimulus"), dict) and "ref" in item["stimulus"]
    return "message-document" if blocks and shared else K.STEM_ONLY


# -- reading load and timing -----------------------------------------------------------------------


def reading_load(exam: DraftedExam) -> int:
    """Words in stems, options and stimuli of Section I; a shared stimulus is counted once."""
    total = 0
    counted: set[str] = set()
    for number in sorted(exam.items):
        item = exam.items[number]
        total += word_count(blocks_text(item.get("stem")))
        options = item.get("options")
        if isinstance(options, dict):
            total += sum(
                word_count(blocks_text(options.get(letter))) for letter in K.OPTION_LETTERS
            )
        stimulus = item.get("stimulus")
        if isinstance(stimulus, dict) and "ref" in stimulus:
            if stimulus["ref"] in counted:
                continue
            counted.add(stimulus["ref"])
        total += word_count(blocks_text(stimulus_blocks(item, exam) or []))
    return total


def timing_seconds(exam: DraftedExam) -> int:
    return sum(
        item["est_seconds"]
        for item in exam.items.values()
        if isinstance(item.get("est_seconds"), int)
    )


def reading_mean_violations(loads: dict[str, int]) -> list[Violation]:
    if len(loads) < 2:
        return []
    mean = sum(loads.values()) / len(loads)
    found: list[Violation] = []
    for name, words in loads.items():
        if abs(words - mean) * 100 > K.READING_MEAN_TOLERANCE_PERCENT * mean:
            found.append(
                Violation(
                    "reading load mean",
                    name,
                    f"{words} words against a mean of {mean:.0f}",
                    f"within {K.READING_MEAN_TOLERANCE_PERCENT}% of the mean",
                )
            )
    return found


# -- natural option order --------------------------------------------------------------------------

_NUMBER = re.compile(r"[-+]?(?:\d[\d,]*(?:\.\d+)*|\.\d+)")
_GROUPED = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?")
_PLAIN = re.compile(r"\d+(?:\.\d+)?|\.\d+")
_UNIT = re.compile(r"\s*([A-Za-z%]+)")


def parse_option_number(text: str) -> tuple[tuple[Decimal, ...] | None, str, str]:
    """Read the one number of an option as (value, unit, problem).

    An option holds exactly one number: plain (`443`, `.9`, `0.5`), with thousands groups of three
    (`1,024`), or a dotted address or version (`10.0.0.1`, compared part by part). The unit is the
    word that follows it (`bytes`, `%`), if any. Anything else is ambiguous and gets a problem
    text: no number, several numbers, a comma that is not a thousands group, or a sign.
    """
    tokens = list(_NUMBER.finditer(text))
    if not tokens:
        return None, "", "has no number"
    if len(tokens) > 1:
        return None, "", f"has {len(tokens)} numbers"
    match = tokens[0]
    token = match.group(0)
    if token[0] in "+-":
        return None, "", f"has a signed number {token!r}"
    if "," in token and not _GROUPED.fullmatch(token):
        return None, "", f"has the ambiguous number {token!r}"
    token = token.replace(",", "")
    if token.count(".") > 1:
        value = tuple(Decimal(part) for part in token.split("."))
    elif _PLAIN.fullmatch(token):
        value = (Decimal(token),)
    else:
        return None, "", f"has the ambiguous number {match.group(0)!r}"
    after = _UNIT.match(text[match.end() :])
    return value, (after.group(1) if after else ""), ""


def numeric_value(text: str) -> tuple[Decimal, ...] | None:
    return parse_option_number(text)[0]


_CLOCK = r"(?:[01][0-9]|2[0-3]):[0-5][0-9]"
_POSITIVE = r"[1-9][0-9]*"
_FILE = r"[a-z][a-z0-9-]*\.[a-z]+"
_DOLLARS = r"\$(0|[1-9][0-9]*|[1-9][0-9]{0,2}(?:,[0-9]{3})+)"


def _clock_minutes(clock: str) -> Decimal:
    return Decimal(int(clock[:2]) * 60 + int(clock[3:]))


def _numeric_order_value(text: str) -> tuple[tuple[Decimal, ...] | None, str, str]:
    """Read the sort value and the fields that must agree across all four options."""
    # Recognize the frame first so missing fields cannot turn a packet or pair into one number.
    if re.match(r"(?:Inbound|Outbound)\s+(?:TCP|UDP|ICMP|\S+\s+(?:port|from))\b", text, re.I):
        match = re.fullmatch(
            r"(Inbound|Outbound) (TCP|UDP) port (0|[1-9][0-9]{0,4}) from ([0-9.]+) to ([0-9.]+)",
            text,
        )
        if not match:
            return None, "", "has an invalid IPv4 packet"
        try:
            packet = make_packet(*match.groups())
        except ValueError as error:
            return None, "", f"has an invalid IPv4 packet ({error})"
        # Use the shared fields as the unit, so only the source participates in the ordering.
        unit = f"{packet.direction} {packet.protocol} port {packet.port} to {packet.destination}"
        return (Decimal(int(packet.source)),), unit, ""

    if re.match(r"Sample \S+ from\b", text):
        match = re.fullmatch(rf"Sample ({_POSITIVE}) from ({_CLOCK})", text)
        if not match:
            return None, "", "has an invalid sample number or time"
        return (Decimal(match[1]), _clock_minutes(match[2])), "sample/time", ""

    if re.match(r"After \S+ and by\b", text):
        match = re.fullmatch(
            rf"After ({_CLOCK}) and by ({_CLOCK}) — "
            rf"(?:approved update to|possible tampering with) {_FILE}",
            text,
        )
        if not match:
            return None, "", "has an invalid interval or interpretation"
        start, end = map(_clock_minutes, match.groups())
        if start >= end:
            return None, "", "has an empty or reversed interval"
        return (start, end), "start/end", ""

    if re.match(r"The \S+ report is\b", text):
        match = re.fullmatch(
            rf"The ({_CLOCK}) report is ({_POSITIVE}) (minutes?) (?:early|late)\.", text
        )
        if not match or (match[2] == "1") != (match[3] == "minute"):
            return None, "", "has an invalid report time or minute count"
        return (_clock_minutes(match[1]), Decimal(match[2])), "report time/minutes", ""

    # Only the parenthesized pairs get their labels from the stem. Do not mix the two forms.
    if text.startswith("($") or re.match(r"\(\s*,\s*\$", text):
        match = COMPACT_COSTS.fullmatch(text)
        if not match:
            return None, "", "has an invalid cost comparison"
        return tuple(Decimal(s[1:].replace(",", "")) for s in match.groups()), "(local/plan)", ""
    elif re.match(r"Coverage costs \S+ with local checks alone and\b", text):
        match = re.fullmatch(
            rf"Coverage costs {_DOLLARS} with local checks alone and {_DOLLARS} with the plan\.",
            text,
        )
        unit = "local/plan"
    else:
        return parse_option_number(text)
    if not match:
        return None, "", "has an invalid cost comparison"
    amounts = tuple(Decimal(amount.replace(",", "")) for amount in match.groups())
    return amounts, unit, ""


def option_texts(item: dict[str, Any]) -> dict[str, str]:
    options = item.get("options") if isinstance(item.get("options"), dict) else {}
    return {letter: blocks_text(options.get(letter)).strip() for letter in K.OPTION_LETTERS}


_BARE_NUMBER = re.compile(r"[-+]?(?:\d[\d,]*(?:\.\d+)*|\.\d+)(?:\s*[A-Za-z%]+)?")


def all_numeric(item: dict[str, Any]) -> bool:
    """True when every option is only a number, optionally followed by a unit."""
    texts = option_texts(item)
    return all(_BARE_NUMBER.fullmatch(text) for text in texts.values())


def natural_order_violations(where: str, item: dict[str, Any], order: str) -> list[Violation]:
    texts = option_texts(item)
    shown = ", ".join(f"{letter}={text!r}" for letter, text in texts.items())
    if order != "natural-numeric" and all_numeric(item):
        return [
            Violation(
                "natural order",
                where,
                shown,
                "natural-numeric for options that are all numbers",
                f"the slot says {order}; request a slot change to natural-numeric",
            )
        ]
    if order == "natural-numeric":
        parsed = {letter: _numeric_order_value(text) for letter, text in texts.items()}
        problems = [f"option {letter} {p[2]}" for letter, p in parsed.items() if p[2]]
        if problems:
            return [
                Violation(
                    "natural order",
                    where,
                    "; ".join(problems),
                    "one unambiguous number, supported pair or complete IPv4 packet per option",
                )
            ]
        units = {p[1] for p in parsed.values()}
        if len(units) > 1:
            return [
                Violation(
                    "natural order",
                    where,
                    f"mixed units {sorted(units)}",
                    "one unit across the options or packets differing only in source address",
                )
            ]
        ordered = [parsed[letter][0] for letter in K.OPTION_LETTERS]
        if any(a >= b for a, b in zip(ordered, ordered[1:], strict=False)):
            return [
                Violation(
                    "natural order",
                    where,
                    shown,
                    "numbers ascending from A to D",
                    "put the options in ascending order, then check the key against planned_key",
                )
            ]
    elif order == "alpha":
        ordered_text = [texts[letter].casefold() for letter in K.OPTION_LETTERS]
        if any(a >= b for a, b in zip(ordered_text, ordered_text[1:], strict=False)):
            return [
                Violation(
                    "natural order",
                    where,
                    shown,
                    "terms in alphabetical order from A to D",
                    "put the options in alphabetical order, then check the key against planned_key",
                )
            ]
    return []


# -- conform ---------------------------------------------------------------------------------------


def _slots_by_number(bp: dict[str, Any]) -> dict[int, dict[str, Any]]:
    return {slot["number"]: slot for slot in bp["slots"]}


def conform(
    exam: DraftedExam, bp: dict[str, Any], complete: bool
) -> tuple[list[Violation], list[str]]:
    """Slot-by-slot conformance of a drafted exam. Returns (violations, warnings)."""
    found: list[Violation] = []
    warnings: list[str] = []
    slots = _slots_by_number(bp)
    for number in sorted(exam.items):
        item = exam.items[number]
        label = item_label(exam, number)
        slot = slots.get(number)
        if slot is None:
            found.append(
                Violation(
                    "slot match (slot)", label, f"question {number}", "a slot in the blueprint"
                )
            )
            continue
        derived = derive_stimulus_type(item, exam)
        if derived is None:
            ref = item["stimulus"]["ref"]
            found.append(
                Violation(
                    "slot match (stimulus_type)", label, f"stimulus {ref} not found", "a stimulus"
                )
            )
        compared = {
            field_name: item.get(field_name)
            for field_name in ("unit", "topic", "lo", "skill", "ai_support", "set_id", "difficulty")
        }
        compared["stimulus_type"] = derived
        compared["option_order"] = item.get("option_order")
        compared["ek"] = sorted(item["ek"]) if isinstance(item.get("ek"), list) else item.get("ek")
        compared["key"] = item.get("key")
        for name, measured in compared.items():
            if name == "stimulus_type" and derived is None:
                continue
            if name == "key":
                limit, source = slot["planned_key"], "planned_key"
            elif name == "option_order":
                limit, source = K.ITEM_OPTION_ORDER[slot["option_order"]], "option_order"
            elif name == "ek":
                limit, source = sorted(slot["ek"]), "ek"
            else:
                limit, source = slot[name], name
            if measured != limit:
                note = ""
                if name == "key" and slot["option_order"] in K.NATURAL_ORDERS:
                    note = NATURAL_ORDER_HINT
                elif name == "option_order":
                    note = f"the slot plans {slot['option_order']}"
                found.append(
                    Violation(
                        f"slot match ({name})",
                        label,
                        repr(measured),
                        f"{limit!r} (slot {number} {source})",
                        note,
                    )
                )
        if slot["option_order"] != "natural-numeric" and all_numeric(item):
            found += natural_order_violations(label, item, slot["option_order"])
    empty = sorted(set(slots) - set(exam.items))
    if complete:
        for number in empty:
            found.append(
                Violation("slots filled", f"{bp['exam']} slot {number}", "no item", "an item")
            )
    elif empty:
        warnings.append(f"{bp['exam']}: {len(empty)} of {len(slots)} slots have no item yet")
    seconds = timing_seconds(exam)
    if seconds > K.TIMING_BUDGET_SECONDS:
        found.append(
            Violation(
                "timing budget",
                exam.name,
                f"{seconds} seconds",
                f"at most {K.TIMING_BUDGET_SECONDS}",
            )
        )
    words = reading_load(exam)
    low, high = K.READING_WORDS_RANGE
    if words > high or (complete and words < low):
        found.append(Violation("reading load", exam.name, f"{words} words", span(low, high)))
    return found, warnings


# -- keys ------------------------------------------------------------------------------------------

_BEST = re.compile(r"\bbest\b", re.IGNORECASE)
_KEY_RUN_WARNING_MIN = 5


def _best_in_stem(stem: Any) -> bool:
    if not isinstance(stem, list):
        return False
    for block in stem:
        if isinstance(block, dict) and block.get("type") == "figure":
            # Match the PDF caption fallback without counting hidden alt text.
            text = inline_text(block.get("caption", block.get("alt")))
        else:
            text = block_text(block)
        if _BEST.search(text):
            return True
    return False


def _key_run_warnings(exam: DraftedExam, keys: dict[int, str]) -> list[str]:
    """Find maximal runs within each subsequence, merging only identical question lists."""
    numbers = sorted(keys)
    try:
        best = [n for n in numbers if _best_in_stem(exam.items[n].get("stem"))]
    except TypeError:
        # A malformed block (e.g. null table rows) belongs to schema validation.
        # Skip the entire stem sequence so we don't join runs across an unreadable item.
        best = []
    groups = {
        '"best" stems': best,
        "judgment items": [n for n in numbers if exam.items[n].get("judgment") is True],
    }
    hits: dict[tuple[int, ...], list[str]] = {}
    for group, members in groups.items():
        for _, run in groupby(members, key=keys.__getitem__):
            questions = tuple(run)
            if len(questions) >= _KEY_RUN_WARNING_MIN:
                hits.setdefault(questions, []).append(group)

    warnings = []
    for questions, labels in sorted(hits.items()):
        key = keys[questions[0]]
        ids = ", ".join(item_label(exam, n) for n in questions)
        warnings.append(
            f"{exam.name}: {len(questions)} consecutive {key} keys in {' and '.join(labels)}: {ids}"
        )
    return warnings


def keys_check(
    exams: list[tuple[DraftedExam, dict[str, Any]]], complete: bool
) -> tuple[list[Violation], list[str]]:
    found: list[Violation] = []
    warnings: list[str] = []
    grids = []
    for exam, bp in exams:
        slots = _slots_by_number(bp)
        keys: dict[int, str] = {}
        for number in sorted(exam.items):
            item = exam.items[number]
            label = item_label(exam, number)
            slot = slots.get(number)
            if slot is None:
                found.append(
                    Violation(
                        "slot match (slot)", label, f"question {number}", "a slot in the blueprint"
                    )
                )
                continue
            key = item.get("key")
            if key not in tuple(K.OPTION_LETTERS):
                found.append(Violation("key letter", label, repr(key), "one of A, B, C, D"))
                continue
            keys[number] = key
            if key != slot["planned_key"]:
                note = NATURAL_ORDER_HINT if slot["option_order"] in K.NATURAL_ORDERS else ""
                found.append(
                    Violation(
                        "planned key",
                        label,
                        key,
                        f"{slot['planned_key']} (slot {number} planned_key)",
                        note,
                    )
                )
            found += natural_order_violations(label, item, slot["option_order"])
        grid = make_grid(keys)
        grids.append(grid)
        # Sets come from every planned slot, so a question not drafted yet stays a gap.
        found += grid_violations(
            exam.name, grid, {n: slot["set_id"] for n, slot in slots.items()}, complete
        )
        missing = K.QUESTIONS - len(keys)
        if complete and missing:
            found.append(
                Violation("slots filled", exam.name, f"{len(keys)} keys", f"{K.QUESTIONS} keys")
            )
        elif missing:
            warnings.append(
                f"{exam.name}: {len(keys)} of {K.QUESTIONS} keys drafted; key counts not checked"
            )
        elif None not in grid and not exam.problems:
            # Even in draft mode a full form has no gaps that could split a filtered run.
            warnings += _key_run_warnings(exam, keys)
    if complete:
        found += distance_violations([exam.name for exam, _ in exams], grids)
    return found, warnings
