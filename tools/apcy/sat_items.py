"""Source records of SAT practice items: check, hash, project and compile them.

An item is one YAML record under `items/sat/<form>/<slot id>.yaml` (schema `sat-item`), with its
figure spec and generated SVG in `figures/` beside it. One record format and one set of commands
cover both sections. The record is the authored source of truth; everything else is derived:

* `check_form` judges the records against the frozen blueprint slots and against the rules that read
  the prose (passage length, quotes found in the passage, every distractor named, the clue screen),
  and for Math reuses the Calculus BC machinery (`bc_items`: params, bindings, task, notation,
  option relations) and the BC figure generator (`bc_figures`, through `sat_figures`);
* `item_hash` is the hash the author-side ledger rows carry;
* `authored` is the `sat-authored` projection that `apcy blueprint sat conform` reads;
* `plan_source` writes the schema-v2 authoring directory that `apcy compile-plan` compiles.

The conventions and their reasons are in docs/drafting/sat-authoring.md.
"""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from fractions import Fraction
from pathlib import Path
from typing import Any

from apcy import bc_calc_expr as expr
from apcy import bc_items as bc
from apcy import sat_blueprint_constants as K
from apcy import sat_clues, sat_figures
from apcy.blueprint import schema_violations
from apcy.mathtex import MathProblem, split_math
from apcy.package import canonical_json
from apcy.rulelib import Violation
from apcy.versioned import enterable_numeric_key, numeric_key_value
from apcy.yamlio import LoadError, load_yaml

ITEMS_DIR = Path("items/sat")
REGISTRY_PATH = Path("registry/scenarios.yaml")
PROFILE_PATH = Path("profiles/sat/1.json")
REVISION = 1
LETTERS = ("A", "B", "C", "D")
BLANK = "______"
SUBJECT = {"rw": "reading-writing", "math": "math"}
# The conventions of a data-display or coordinate-graph slot: which figure kinds realise it.
GRAPHIC_KINDS = {
    "coordinate-graph": ("function-graph",),
    "data-display": ("bar-graph", "line-graph", "scatterplot"),
    "bar-graph": ("bar-graph",),
    "figure": ("geometry",),
    "line-graph": ("line-graph",),
}
DIRECTIONS = {
    "rw": [
        "Reading and Writing has two modules. Each module has 27 questions and 32 minutes of its "
        "own.",
        "Read the passage and the question, then choose the best answer. Each question stands on "
        "its own.",
        "You can move between the questions of this module, mark any for review and change your "
        "answers until its time ends. Once a module ends you cannot return to it.",
    ],
    "math": [
        "Math has two modules. Each module has 22 questions and 35 minutes of its own.",
        "A reference sheet and a scientific or graphing calculator are permitted in Math.",
        "For a multiple-choice question, choose the one best answer. For a numeric response, enter "
        "an integer, decimal or fraction (not a mixed number, comma or percent sign) "
        "within five characters, or six if it begins with a minus sign. Count the minus sign, "
        "decimal point and fraction slash. For a long decimal, enter as many digits as fit, "
        "truncated or rounded. Equivalent values earn credit.",
        "You can move between the questions of this module, mark any for review and change your "
        "answers until its time ends. Once a module ends you cannot return to it.",
    ],
}
CITED = re.compile(r"\bChoices?\s+((?:[A-D](?:,\s+(?:and\s+)?|\s+and\s+)?)+)")
UNRESOLVED_PARAMETER = re.compile(r"<<[A-Za-z_][A-Za-z0-9_]*>>")


# -- reading ------------------------------------------------------------------------------------


def load_item(path: Path) -> tuple[dict[str, Any] | None, list[Violation]]:
    """Read one item record and check its shape (rule `item schema`)."""
    try:
        data = load_yaml(path)
    except LoadError as error:
        return None, [Violation("item schema", str(path), "unreadable", str(error))]
    found = [
        Violation("item schema", v.where, v.measured, v.limit, v.note)
        for v in schema_violations(path, "sat-item", data)
    ]
    return (None if found else data), found


def form_dir(root: Path, form: str) -> Path:
    return root / form


def item_files(root: Path, form: str) -> list[Path]:
    directory = form_dir(root, form)
    return sorted(directory.glob("*.yaml")) if directory.is_dir() else []


def load_form_items(root: Path, form: str) -> tuple[dict[str, dict[str, Any]], list[Violation]]:
    items: dict[str, dict[str, Any]] = {}
    found: list[Violation] = []
    for path in item_files(root, form):
        data, problems = load_item(path)
        found += problems
        if data is None:
            continue
        if path.stem != data["id"]:
            found.append(Violation("item file name", str(path), data["id"], f"id {path.stem}"))
            continue
        items[data["id"]] = data
    return items, found


def reservations(record: dict[str, Any]) -> dict[str, tuple[dict[str, Any], dict[str, Any]]]:
    """slot id -> (module, slot) of a blueprint record."""
    return {slot["id"]: (m, slot) for m in record["modules"] for slot in m["slots"]}


def section_of(item: dict[str, Any]) -> str:
    return K.MODULE_SECTION[item["slot"]["module"]]


# -- the text of an item ------------------------------------------------------------------------


def passage_lines(item: dict[str, Any]) -> list[str]:
    """The running text of a passage in reading order, without labels and without the table."""
    passage = item.get("passage")
    if passage is None:
        return []
    if passage["kind"] == "text":
        return list(passage.get("paragraphs", []))
    if passage["kind"] == "paired-text":
        return [line for text in passage.get("texts", []) for line in text["paragraphs"]]
    return [passage.get("lead", ""), *passage.get("notes", [])]


def collapse(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def passage_length(item: dict[str, Any]) -> int:
    """NFC code points after trimming and collapsing white space; the texts of a pair and the lines
    of a notes list are joined with one space; labels, the table, alt text, stem and options do not
    count (rules for later stages, R8)."""
    return len(collapse(" ".join(passage_lines(item))))


def table_cells(item: dict[str, Any]) -> list[str]:
    table = (item.get("passage") or {}).get("table")
    if table is None:
        return []
    return [*table["columns"], *[cell for row in table["rows"] for cell in row]]


def search_text(item: dict[str, Any]) -> str:
    """Everything a quote of `support` may come from: the passage and the table cells."""
    return collapse(" ".join([*passage_lines(item), *table_cells(item)]))


def stem_text(item: dict[str, Any]) -> str:
    parts = []
    for block in item["stem"]:
        if block["type"] == "paragraph":
            parts.append(block["text"])
        elif block["type"] in ("math-inline", "math-display"):
            parts.append(f"\\({block['tex']}\\)")
    return collapse(" ".join(parts))


def rationale_text(item: dict[str, Any]) -> str:
    parts = []
    for block in item["rationale"]:
        parts.append(block["text"] if block["type"] == "paragraph" else f"\\[{block['tex']}\\]")
    return "\n\n".join(parts)


def table_alt(table: dict[str, Any]) -> str:
    """The alt text of a passage table, read from its cells: every row, headers first."""
    head = ", ".join(table["columns"][1:])
    rows = [f"{row[0]}: {', '.join(row[1:])}" for row in table["rows"]]
    return f"Table with the columns {table['columns'][0]} and then {head}. " + "; ".join(rows) + "."


def math_table_alt(table: dict[str, Any]) -> str:
    """Describe every Math table row with its first header and named column values."""
    columns = [bc.plain_option(value) for value in table["columns"]]
    rows = []
    for row in table["rows"]:
        cells = [bc.plain_option(value) for value in row]
        rows.append(
            f"{columns[0]} {cells[0]}, "
            + ", ".join(f"{name} {value}" for name, value in zip(columns[1:], cells[1:]))
        )
    return ". ".join(rows) + "."


def item_strings(item: dict[str, Any]) -> list[tuple[str, str]]:
    """Every content string of an item with its path, for the notation and minus checks."""
    strings = [(f"passage[{i}]", t) for i, t in enumerate(passage_lines(item))]
    for index, block in enumerate(item["stem"]):
        if block["type"] == "paragraph":
            strings.append((f"stem[{index}]", block["text"]))
        elif block["type"] == "table":
            strings += [(f"stem[{index}].columns[{i}]", c) for i, c in enumerate(block["columns"])]
            for r, row in enumerate(block["rows"]):
                strings += [(f"stem[{index}].rows[{r}][{c}]", cell) for c, cell in enumerate(row)]
    for letter, text in item.get("options", {}).items():
        strings.append((f"options.{letter}", text))
    for index, block in enumerate(item["rationale"]):
        if block["type"] == "paragraph":
            strings.append((f"rationale[{index}]", block["text"]))
    return strings


def _payload_strings(value: Any, path: str) -> list[tuple[str, str]]:
    """Text visible to a student or used as an answer, with its item-relative path."""
    if isinstance(value, str):
        return [(path, value)]
    if isinstance(value, list):
        return [
            entry
            for index, child in enumerate(value)
            for entry in _payload_strings(child, f"{path}[{index}]")
        ]
    if isinstance(value, dict):
        return [
            entry
            for name, child in value.items()
            for entry in _payload_strings(child, f"{path}.{name}")
        ]
    return []


def _unresolved_parameter_rules(item: dict[str, Any]) -> list[Violation]:
    """Reject template markers in authored content while allowing bindings and comparisons."""
    fields = (
        "passage",
        "stem",
        "rationale",
        "options",
        "key",
        "support",
        "calculator_path",
        "figure",
    )
    found = []
    for field in fields:
        for path, text in _payload_strings(item.get(field), field):
            for marker in UNRESOLVED_PARAMETER.findall(text):
                found.append(
                    Violation(
                        "item unresolved parameter",
                        f"{item['id']} {path}",
                        marker,
                        "resolved student and answer text",
                    )
                )
    return found


# -- the rules of one item ----------------------------------------------------------------------


def check_item(
    item: dict[str, Any],
    module: dict[str, Any] | None,
    slot: dict[str, Any] | None,
    base: Path,
) -> list[Violation]:
    """The rules of one item against its blueprint slot (None: the id names no slot)."""
    where = item["id"]
    if slot is None or module is None:
        return [Violation("item slot", where, "no slot", "a slot id of the form")]
    found = _slot_rules(item, module, slot)
    found += _unresolved_parameter_rules(item)
    section = K.MODULE_SECTION[module["id"]]
    found += _answer_rules(item, slot)
    found += _rationale_rules(item, slot)
    found += _notation_rules(item)
    if section == "rw":
        found += _passage_rules(item, slot)
        found += _support_rules(item, slot)
        found += _figure_rules(item, slot, base)
        found += _absent(item, ("params", "bindings", "task", "skeleton", "calculator_path"), "rw")
    else:
        found += _absent(item, ("passage", "support"), "math")
        found += _math_rules(item, slot, base)
        found += _figure_rules(item, slot, base)
        found += _calculator_rules(item, slot)
    return found


def _absent(item: dict[str, Any], names: tuple[str, ...], section: str) -> list[Violation]:
    return [
        Violation("item fields", item["id"], f"`{name}` on a {section} item", f"no `{name}` here")
        for name in names
        if name in item
    ]


def _slot_rules(
    item: dict[str, Any], module: dict[str, Any], slot: dict[str, Any]
) -> list[Violation]:
    where = item["id"]
    found: list[Violation] = []
    echo = item["slot"]
    if item["revision"] != REVISION:
        found.append(
            Violation("item slot", where, f"revision {item['revision']}", f"revision {REVISION}")
        )
    for name in ("number", "domain", "skill", "difficulty", "pretest", "format"):
        if echo[name] != slot[name]:
            found.append(
                Violation(f"item slot ({name})", where, str(echo[name]), str(slot[name]), "slot")
            )
    if echo["module"] != module["id"]:
        found.append(Violation("item slot (module)", where, echo["module"], module["id"], "slot"))
    for part in ("kind", "graphic"):
        if echo["stimulus"][part] != slot["stimulus"][part]:
            found.append(
                Violation(
                    f"item slot (stimulus {part})",
                    where,
                    echo["stimulus"][part],
                    slot["stimulus"][part],
                    "slot",
                )
            )
    if echo["seconds"] != slot["seconds"]:
        found.append(
            Violation(
                "item slot (seconds)", where, str(echo["seconds"]), str(slot["seconds"]), "slot"
            )
        )
    extra = "subject_area" if module["section"] == "rw" else "calculator_use"
    other = "calculator_use" if module["section"] == "rw" else "subject_area"
    if echo.get(extra) != slot[extra]:
        found.append(
            Violation(f"item slot ({extra})", where, str(echo.get(extra)), str(slot[extra]), "slot")
        )
    if other in echo:
        found.append(
            Violation("item slot", where, f"{other} on a {module['section']} item", f"{extra} only")
        )
    return found


def _answer_rules(item: dict[str, Any], slot: dict[str, Any]) -> list[Violation]:
    where = item["id"]
    found: list[Violation] = []
    key, distractors = item["key"], item["distractors"]
    if slot["format"] == "choice-4":
        options = item.get("options")
        if options is None or not isinstance(key, str):
            return [
                Violation(
                    "item key",
                    where,
                    "no options or a numeric key",
                    "four options and a letter key for a choice-4 slot",
                )
            ]
        texts = [sat_clues.plain(options[letter]).casefold() for letter in LETTERS]
        if len(set(texts)) != 4:
            found.append(
                Violation(
                    "item options", where, "two options read the same", "four distinct options"
                )
            )
        named = [d.get("option") for d in distractors]
        wanted = sorted(letter for letter in LETTERS if letter != key)
        if sorted(n for n in named if n) != wanted or len(named) != 3:
            found.append(
                Violation(
                    "item distractors",
                    where,
                    "notes for " + ",".join(sorted(n for n in named if n)),
                    "one named error for each of " + ",".join(wanted),
                )
            )
    else:
        if "options" in item or not isinstance(key, list):
            return [
                Violation(
                    "item key",
                    where,
                    "options or a letter key",
                    "an spr item has a list of exact keys and no options",
                )
            ]
        for text in key:
            value = numeric_key_value(text)
            if value is None or not enterable_numeric_key(text):
                found.append(
                    Violation(
                        "item key",
                        where,
                        f"{text!r}",
                        "an exact integer, decimal or fraction a student can type (magnitude below "
                        "100000)",
                    )
                )
        values = [numeric_key_value(t) for t in key if numeric_key_value(t) is not None]
        if len(set(values)) != len(values):
            found.append(Violation("item key", where, "two keys with one value", "distinct values"))
        wrong = [d.get("value") for d in distractors]
        if any(v is None for v in wrong) or len(distractors) < 2:
            found.append(
                Violation(
                    "item distractors",
                    where,
                    "an spr item needs 2 to 4 wrong values",
                    "a `value` for each",
                )
            )
        else:
            wrong_values = [numeric_key_value(v) for v in wrong]
            if (
                None in wrong_values
                or len(set(wrong_values)) != len(wrong_values)
                or set(wrong_values) & set(values)
            ):
                found.append(
                    Violation(
                        "item distractors",
                        where,
                        "a wrong value that is repeated, not a number or equal to a key",
                        "distinct values that are not keys",
                    )
                )
    errors = [d["error"] for d in distractors]
    if len(set(errors)) != len(errors):
        found.append(
            Violation(
                "item distractors",
                where,
                "a repeated error name",
                "a different named error for each",
            )
        )
    return found


def _rationale_rules(item: dict[str, Any], slot: dict[str, Any]) -> list[Violation]:
    """A unique-answer rationale: it opens with the keyed choice and names every distractor."""
    where = item["id"]
    if slot["format"] != "choice-4" or not isinstance(item["key"], str):
        return []
    text = rationale_text(item)
    first = item["rationale"][0].get("text", "")
    found: list[Violation] = []
    if not first.startswith(f"Choice {item['key']} "):
        found.append(
            Violation(
                "item rationale",
                where,
                "does not open with the keyed choice",
                f"a first paragraph that starts `Choice {item['key']} `",
            )
        )
    cited = {letter for group in CITED.findall(text) for letter in re.findall(r"[A-D]", group)}
    missing = sorted(set(LETTERS) - cited)
    if missing:
        found.append(
            Violation(
                "item rationale",
                where,
                "does not name " + ", ".join(missing),
                "every choice named, the key and each distractor",
            )
        )
    return found


def _notation_rules(item: dict[str, Any]) -> list[Violation]:
    found: list[Violation] = []
    for path, text in item_strings(item):
        for problem in bc.math_problems(text):
            found.append(
                Violation("item math", f"{item['id']} {path}", problem, "ADR 0005 notation")
            )
        outside = bc.FORMULA_SPAN.sub(" ", text)
        if not path.startswith("options.") and bc.BARE_MINUS.search(outside):
            found.append(
                Violation(
                    "item minus",
                    f"{item['id']} {path}",
                    "an ASCII hyphen before a digit outside a formula",
                    "a minus sign written with U+2212 or inside \\( \\)",
                )
            )
    for name in ("stem", "rationale"):
        for index, block in enumerate(item[name]):
            if block["type"] in ("math-inline", "math-display"):
                for problem in bc._formula_problems(block["tex"]):
                    found.append(
                        Violation(
                            "item math",
                            f"{item['id']} {name}[{index}].tex",
                            problem,
                            "ADR 0005 notation",
                        )
                    )
    return found


# -- Reading and Writing ------------------------------------------------------------------------


def _passage_rules(item: dict[str, Any], slot: dict[str, Any]) -> list[Violation]:
    where = item["id"]
    passage = item.get("passage")
    if passage is None:
        return [
            Violation("item passage", where, "no passage", "a passage of the slot's stimulus kind")
        ]
    found: list[Violation] = []
    kind = slot["stimulus"]["kind"]
    if passage["kind"] != kind:
        found.append(
            Violation("item passage", where, f"a {passage['kind']} passage", f"a {kind} passage")
        )
        return found
    shape = {"text": ("paragraphs",), "paired-text": ("texts",), "notes": ("lead", "notes")}[kind]
    for name in ("paragraphs", "texts", "lead", "notes"):
        if (name in passage) != (name in shape):
            found.append(
                Violation(
                    "item passage",
                    where,
                    f"`{name}` {'present' if name in passage else 'absent'} in a {kind} passage",
                    f"{', '.join(shape)} only",
                )
            )
    if found:
        return found
    low, high = K.STIMULUS_CODE_POINTS
    length = passage_length(item)
    if not low <= length <= high:
        found.append(
            Violation("item passage", where, f"{length} code points", f"{low} to {high} (R8)")
        )
    if kind == "paired-text":
        labels = [t["label"] for t in passage["texts"]]
        if labels != ["Text 1", "Text 2"]:
            found.append(Violation("item passage", where, f"labels {labels}", "Text 1 then Text 2"))
        for text in passage["texts"]:
            size = len(collapse(" ".join(text["paragraphs"])))
            if size < 60:
                found.append(
                    Violation(
                        "item passage",
                        where,
                        f"{text['label']} has {size} code points",
                        "at least 60 each",
                    )
                )
    if kind == "notes":
        if not passage["lead"].rstrip().endswith(":"):
            found.append(
                Violation(
                    "item passage",
                    where,
                    "the lead-in does not end with a colon",
                    "a lead-in that introduces the notes",
                )
            )
        for index, note in enumerate(passage["notes"], 1):
            if "\n" in note or len(note) < 20:
                found.append(
                    Violation(
                        "item passage",
                        f"{where} note {index}",
                        "a note under 20 characters or with a line break",
                        "one line of at least 20 characters",
                    )
                )
    blanks = sum(line.count(BLANK) for line in passage_lines(item))
    text = stem_text(item)
    wants_blank = "completes the text" in text
    if blanks != (1 if wants_blank else 0) or any(
        BLANK + "_" in line for line in passage_lines(item)
    ):
        found.append(
            Violation(
                "item passage",
                where,
                f"{blanks} blank(s)",
                "exactly one blank (six underscores) when the stem asks which choice completes the "
                "text, otherwise none",
            )
        )
    found += _blank_rules(item)
    if len(item["stem"]) != 1 or item["stem"][0]["type"] != "paragraph":
        found.append(
            Violation(
                "item stem", where, "a stem that is not one paragraph", "one question paragraph"
            )
        )
    elif len(text) > 300:
        found.append(Violation("item stem", where, f"{len(text)} code points", "at most 300"))
    return found


def _word(text: str, last: bool) -> str:
    words = re.findall(r"[\w'\u2019]+", text.lower())
    return (words[-1] if last else words[0]) if words else ""


def _blank_rules(item: dict[str, Any]) -> list[Violation]:
    """The words of the options follow the blank: when the word before the blank is the word an
    option starts with, the compiled sentence repeats it ("cloth cloth; however")."""
    options = item.get("options")
    if not options:
        return []
    found: list[Violation] = []
    for line in passage_lines(item):
        if BLANK not in line:
            continue
        before = _word(line.split(BLANK, 1)[0], last=True)
        for letter, option in sorted(options.items()):
            if before and before == _word(bc.plain_option(option), last=False):
                found.append(
                    Violation(
                        "item blank",
                        f"{item['id']} option {letter}",
                        f"an option that starts with {before!r}, the word before the blank",
                        "options that continue the sentence without repeating the word before "
                        "the blank",
                    )
                )
    return found


def _support_rules(item: dict[str, Any], slot: dict[str, Any]) -> list[Violation]:
    """A unique-answer rationale rests on words that exist: each quote is found verbatim in the
    passage or table, a conventions item names its convention, a notes item names its notes."""
    where = item["id"]
    support = item.get("support")
    domain = slot["domain"]
    if support is None:
        return [
            Violation(
                "item support",
                where,
                "no `support`",
                "quotes (or a convention for RW-S) that justify the key",
            )
        ]
    found: list[Violation] = []
    if domain == "RW-S":
        if "convention" not in support:
            found.append(
                Violation(
                    "item support",
                    where,
                    "no `convention`",
                    "the named convention a Standard English item tests",
                )
            )
    else:
        haystack = search_text(item)
        quotes = support.get("quotes", [])
        if slot["stimulus"]["kind"] != "notes" and not quotes:
            found.append(
                Violation(
                    "item support",
                    where,
                    "no `quotes`",
                    "at least one quote of the passage or table",
                )
            )
        for quote in quotes:
            if collapse(quote) not in haystack:
                found.append(
                    Violation(
                        "item support",
                        where,
                        f"quote {quote[:40]!r} is not in the passage or table",
                        "each quote verbatim",
                    )
                )
    if slot["stimulus"]["kind"] == "notes":
        notes = support.get("notes", [])
        count = len((item.get("passage") or {}).get("notes", []))
        if len(notes) < 2 or any(n > count for n in notes) or len(set(notes)) != len(notes):
            found.append(
                Violation(
                    "item support",
                    where,
                    f"notes {notes}",
                    f"two or more distinct note numbers from 1 to {count}",
                )
            )
    return found


def _figure_rules(item: dict[str, Any], slot: dict[str, Any], base: Path) -> list[Violation]:
    where = item["id"]
    graphic = slot["stimulus"]["graphic"]
    section = K.MODULE_SECTION[slot["id"].split("-", 2)[2].rsplit("-q", 1)[0]]
    found: list[Violation] = []
    figure = item.get("figure")
    markers = sum(1 for block in item["stem"] if block["type"] == "figure")
    table_in_passage = "table" in (item.get("passage") or {})
    table_in_stem = any(block["type"] == "table" for block in item["stem"])
    if section == "rw":
        if markers:
            found.append(
                Violation(
                    "item figure",
                    where,
                    "a figure marker in a Reading and Writing stem",
                    "a figure follows the passage text and has no marker",
                )
            )
        if graphic == "table":
            if not table_in_passage or figure is not None:
                found.append(
                    Violation(
                        "item figure",
                        where,
                        "no table in the passage, or a figure record",
                        "one table in the passage",
                    )
                )
            else:
                table = item["passage"]["table"]
                if table["alt"] != table_alt(table):
                    found.append(
                        Violation(
                            "item figure",
                            f"{where} passage.table.alt",
                            f"text that differs from the table: {table['alt'][:60]!r}",
                            f"the text generated from the cells: {table_alt(table)}",
                        )
                    )
            return found
        if graphic == "none":
            if table_in_passage or figure is not None:
                found.append(Violation("item figure", where, "a graphic", "none for this slot"))
            return found
    else:
        if graphic == "none":
            if figure is not None or markers or table_in_stem:
                found.append(Violation("item figure", where, "a graphic", "none for this slot"))
            return found
        if graphic == "data-display" and figure is None and table_in_stem and not markers:
            return bc.stem_table_rules(item, describe=math_table_alt)
        if figure is None or markers != 1:
            return [
                Violation(
                    "item figure",
                    where,
                    f"{markers} figure marker(s), figure record "
                    f"{'present' if figure else 'absent'}",
                    f"one figure marker and a figure record for a {graphic} slot",
                )
            ]
    if figure is None:
        return [
            Violation(
                "item figure", where, "no figure record", f"a figure record for a {graphic} slot"
            )
        ]
    spec_path, svg_path = base / figure["spec"], base / figure["svg"]
    if (
        figure["spec"] != f"figures/{item['id']}.fig.yaml"
        or figure["svg"] != f"figures/{item['id']}.svg"
    ):
        found.append(
            Violation(
                "item figure",
                where,
                f"files {figure['spec']}, {figure['svg']}",
                f"figures/{item['id']}.fig.yaml and .svg: a figure is never shared between items",
            )
        )
    try:
        spec = sat_figures.load_spec(spec_path)
    except sat_figures.FigureError as error:
        return found + [
            Violation("item figure", f"{where} {spec_path.name}", line, "a valid figure spec")
            for line in str(error).splitlines()
        ]
    except bc.bc_figures.FigureError as error:
        return found + [
            Violation("item figure", f"{where} {spec_path.name}", line, "a valid figure spec")
            for line in str(error).splitlines()
        ]
    if spec["kind"] not in GRAPHIC_KINDS.get(graphic, ()):
        found.append(
            Violation(
                "item figure",
                where,
                f"a {spec['kind']}",
                f"one of {', '.join(GRAPHIC_KINDS.get(graphic, ()))}",
            )
        )
    if spec["id"] != item["id"]:
        found.append(
            Violation("item figure", where, f"spec id {spec['id']}", f"spec id {item['id']}")
        )
    found += [
        Violation("item figure", f"{where} {svg_path.name}", line, "a figure drawn to its spec")
        for line in sat_figures.check_files(spec_path, svg_path)
    ]
    try:
        texts = [
            ("alt", sat_figures.describe_alt(spec)),
            ("long_description", sat_figures.describe_long(spec)),
        ]
    except sat_figures.FigureError as error:
        return found + [
            Violation("item figure", f"{where} {spec_path.name}", line, "a describable figure")
            for line in str(error).splitlines()
        ]
    for name, text in texts:
        if figure[name] != text:
            found.append(
                Violation(
                    "item figure",
                    f"{where} {name}",
                    f"text that differs from the figure spec: {figure[name][:60]!r}",
                    f"the text generated from the spec: {text}",
                )
            )
    found += _disclosure_rules(item, spec)
    return found


def key_texts(item: dict[str, Any]) -> list[str]:
    """What the key says, as plain text: the keyed option, or each accepted response."""
    if "options" in item:
        return [bc.plain_option(item["options"][item["key"]])]
    return list(item["key"])


def _squash(text: str) -> str:
    return re.sub(r"\s+", "", text.replace("\u2212", "-")).lower()


def _numbers(text: str) -> set[str]:
    return set(re.findall(r"(?<![\d.])-?\d+(?:\.\d+)?", text.replace("\u2212", "-")))


def _disclosure_rules(item: dict[str, Any], spec: dict[str, Any]) -> list[Violation]:
    """The accessible text of a figure says what the figure shows, never the answer: it must not
    contain the keyed expression, and a keyed number it contains must be one the spec itself
    displays (a value read off the figure, not one worked out from it or taken from the spec's
    metadata)."""
    figure = item["figure"]
    text = f"{figure['alt']} {figure['long_description']}"
    drawn = sat_figures.visible_numbers(spec)
    found: list[Violation] = []
    for key in key_texts(item):
        shown = _squash(key)
        if _numbers(key) == {shown} or re.fullmatch(r"-?\d+(?:\.\d+)?|-?\d+/\d+", shown):
            leaked = [n for n in _numbers(key) if n in _numbers(text) and n not in drawn]
            if leaked:
                found.append(
                    Violation(
                        "item figure",
                        f"{item['id']} accessible text",
                        f"the keyed value {key} appears in the alt text or long description",
                        "a description of the figure, not a value worked out from it",
                    )
                )
        elif len(shown) >= 4 and shown.removeprefix("f(x)=") in _squash(text):
            found.append(
                Violation(
                    "item figure",
                    f"{item['id']} accessible text",
                    f"the keyed expression {key} appears in the alt text or long description",
                    "a description of the figure, not the answer",
                )
            )
    return found


# -- Math ---------------------------------------------------------------------------------------


def _math_rules(item: dict[str, Any], slot: dict[str, Any], base: Path) -> list[Violation]:
    where = item["id"]
    found: list[Violation] = []
    if (
        "skeleton" not in item
        or "params" not in item
        or "bindings" not in item
        or "task" not in item
    ):
        return [
            Violation(
                "item fields",
                where,
                "a Math item without skeleton, params, bindings or task",
                "all four",
            )
        ]
    if re.search(r"\d", item["skeleton"]):
        found.append(
            Violation("item skeleton", where, "a digit in the skeleton", "constants removed")
        )
    found += bc.param_problems(item, base, sat_figures.figure_input_map)
    if slot["format"] == "choice-4":
        values = bc.option_numbers({"options": item["options"], "id": where})
        if values is not None:
            found += bc._dependent_option_rules({"options": item["options"], "id": where})
            ordered = [values[letter] for letter in LETTERS]
            if ordered != sorted(ordered):
                found.append(
                    Violation(
                        "item options",
                        where,
                        "numeric options out of order",
                        "increasing order, so position carries no information",
                    )
                )
            places = {bc._decimals(bc.plain_option(item["options"][letter])) for letter in LETTERS}
            if len(places) > 1:
                found.append(
                    Violation(
                        "item options",
                        where,
                        "numeric options with different decimal places",
                        "one count of places",
                    )
                )
    return found


def _calculator_rules(item: dict[str, Any], slot: dict[str, Any]) -> list[Violation]:
    where = item["id"]
    use = slot["calculator_use"]
    path = item.get("calculator_path")
    if use == "none":
        return (
            [
                Violation(
                    "item calculator", where, "a calculator path", "none on a calculator-free slot"
                )
            ]
            if path
            else []
        )
    if not path:
        return [
            Violation("item calculator", where, "no calculator path", f"a path for a `{use}` slot")
        ]
    found: list[Violation] = []
    for index, step in enumerate(path, 1):
        if step["op"] == "plot" and use not in ("graph", "fit"):
            found.append(
                Violation(
                    "item calculator",
                    f"{where} step {index}",
                    "a plot on an arithmetic slot",
                    "evaluate only",
                )
            )
        for problem in expr.problems(step["expr"]):
            found.append(
                Violation(
                    "item calculator", f"{where} step {index}", problem, "an ADR 0004 expression"
                )
            )
    return found


# -- the batch ----------------------------------------------------------------------------------


def registry_rules(items: list[dict[str, Any]], registry: Path) -> list[Violation]:
    """Every invented place, work, data set and person is registered under the form's namespace,
    appears in its item's text, and belongs to one item only."""
    try:
        namespaces = load_yaml(registry)["namespaces"]
    except (LoadError, KeyError, TypeError):
        return [Violation("item registry", str(registry), "unreadable", "a scenario registry")]
    found: list[Violation] = []
    owner: dict[tuple[str, str], str] = {}
    for item in items:
        pool = namespaces.get(item["form"])
        if pool is None:
            found.append(Violation("item registry", item["id"], f"no namespace {item['form']}", ""))
            continue
        registered = item["provenance"].get("registered", {})
        text = collapse(
            " ".join(
                [*passage_lines(item), *table_cells(item), stem_text(item), rationale_text(item)]
            )
        ).casefold()
        for category in ("settings", "objects", "people"):
            known = {collapse(n).casefold() for n in pool.get(category, [])}
            for name in registered.get(category, []):
                key = collapse(name).casefold()
                if key not in known:
                    found.append(
                        Violation(
                            "item registry",
                            f"{item['id']} {category}",
                            f"{name!r} is not registered in {item['form']}",
                            f"an entry of {item['form']}.{category} in {registry}",
                        )
                    )
                if key not in text:
                    found.append(
                        Violation(
                            "item registry",
                            f"{item['id']} {category}",
                            f"{name!r} is registered but not used by the item",
                            "only names the item uses",
                        )
                    )
                if owner.setdefault((category, key), item["id"]) != item["id"]:
                    found.append(
                        Violation(
                            "item registry",
                            f"{item['id']} {category}",
                            f"{name!r} is also used by {owner[(category, key)]}",
                            "one item for each registered name",
                        )
                    )
    return found


def skeleton_rules(items: list[dict[str, Any]]) -> list[Violation]:
    seen: dict[str, str] = {}
    found = []
    for item in items:
        if "skeleton" not in item:
            continue
        key = " ".join(item["skeleton"].lower().split())
        if key in seen and seen[key] != item["id"]:
            found.append(
                Violation(
                    "item skeleton",
                    item["id"],
                    f"the skeleton of {seen[key]}",
                    "a skeleton of its own",
                )
            )
        seen.setdefault(key, item["id"])
    return found


def clue_rules(items: list[dict[str, Any]]) -> list[Violation]:
    found: list[Violation] = []
    for item in items:
        if item["slot"]["format"] != "choice-4" or not isinstance(item["key"], str):
            continue
        numeric = bc.option_numbers({"options": item["options"], "id": item["id"]}) is not None
        if numeric:
            continue
        found += sat_clues.clue_problems(
            item["id"],
            item["options"],
            item["key"],
            stem_text(item),
            " ".join(passage_lines(item)),
            item["slot"]["domain"],
        )
    return found


def key_rules(
    record: dict[str, Any], items: dict[str, dict[str, Any]]
) -> tuple[list[Violation], list[str]]:
    """Key position of every module whose choice slots are all drafted (a notice for the others)."""
    found: list[Violation] = []
    notices: list[str] = []
    for module in record["modules"]:
        choices = [s["id"] for s in module["slots"] if s["format"] == "choice-4"]
        drafted = [items[i]["key"] for i in choices if i in items]
        if len(drafted) == len(choices):
            found += sat_clues.key_balance_problems(
                f"{record['form']}/{module['id']}", drafted, module["section"]
            )
        else:
            notices.append(
                f"{record['form']}/{module['id']}: key position not checked, {len(drafted)} of "
                f"{len(choices)} choice items drafted"
            )
    return found, notices


def authored(record: dict[str, Any], items: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """The `sat-authored` projection `apcy blueprint sat conform` reads, derived from the
    records."""
    rows = []
    for item in sorted(
        items.values(), key=lambda i: (K.MODULE_IDS.index(i["slot"]["module"]), i["slot"]["number"])
    ):
        slot = item["slot"]
        row: dict[str, Any] = {
            "id": item["id"],
            "module": slot["module"],
            "number": slot["number"],
            "domain": slot["domain"],
            "skill": slot["skill"],
            "difficulty": slot["difficulty"],
            "kind": "choice" if slot["format"] == "choice-4" else "numeric",
            "pretest": slot["pretest"],
            "stimulus": dict(slot["stimulus"]),
            "est_seconds": slot["seconds"],
        }
        for name in ("subject_area", "calculator_use"):
            if name in slot:
                row[name] = slot[name]
        rows.append(row)
    return {"schema_version": 1, "form": record["form"], "items": rows}


def check_form(
    record: dict[str, Any],
    items: dict[str, dict[str, Any]],
    base: Path,
    registry: Path | None = REGISTRY_PATH,
) -> list[Violation]:
    """Every rule over the item records of a form against its blueprint record."""
    slots = reservations(record)
    found: list[Violation] = []
    for item in items.values():
        module, slot = slots.get(item["id"], (None, None))
        if item["form"] != record["form"]:
            found.append(
                Violation("item slot", item["id"], f"form {item['form']}", f"form {record['form']}")
            )
        if item["revision"] != record["blueprint_version"]:
            found.append(
                Violation(
                    "item slot",
                    item["id"],
                    f"revision {item['revision']}",
                    f"blueprint_version {record['blueprint_version']}",
                )
            )
        found += check_item(item, module, slot, base)
    listed = list(items.values())
    found += skeleton_rules(listed)
    found += clue_rules(listed)
    if registry is not None:
        found += registry_rules(listed, registry)
    keys, _ = key_rules(record, items)
    return found + keys


# -- hashing ------------------------------------------------------------------------------------


def figure_bytes_sha256(item: dict[str, Any], base: Path) -> str | None:
    figure = item.get("figure")
    return (
        None if figure is None else hashlib.sha256((base / figure["svg"]).read_bytes()).hexdigest()
    )


def item_hash(item: dict[str, Any], base: Path) -> str:
    """SHA-256 of the canonical JSON of what a student sees and what the key rests on: passage,
    stem, figure bytes with their alt text and description, options, key, rationale, the support
    quotes and the calculator path. The slot echo, provenance, fingerprint, distractor notes and
    the params, bindings and skeleton are annotations and leave the hash alone."""
    figure = item.get("figure")
    content = {
        "passage": item.get("passage"),
        "stem": item["stem"],
        "figure": None
        if figure is None
        else {
            "svg_sha256": figure_bytes_sha256(item, base),
            "alt": figure["alt"],
            "long_description": figure["long_description"],
        },
        "options": item.get("options"),
        "key": item["key"],
        "rationale": item["rationale"],
        "support": item.get("support"),
        "calculator_path": item.get("calculator_path"),
    }
    return hashlib.sha256(canonical_json(content)).hexdigest()


def hashes(items: dict[str, dict[str, Any]], base: Path) -> dict[str, str]:
    return {item_id: item_hash(item, base) for item_id, item in sorted(items.items())}


# -- the v2 package source ----------------------------------------------------------------------


def passage_blocks(item: dict[str, Any], base: Path) -> list[dict[str, Any]]:
    """The v2 `passage` of a Reading and Writing item (#373): a paired text is paragraphs labelled
    `Text 1` and `Text 2`; notes are a lead-in paragraph and one bulleted paragraph each (the v2
    vocabulary has no list block); a table block or the figure block of a figure follows."""
    passage = item["passage"]
    blocks: list[dict[str, Any]] = []
    if passage["kind"] == "text":
        blocks += [{"type": "paragraph", "text": p} for p in passage["paragraphs"]]
    elif passage["kind"] == "paired-text":
        for text in passage["texts"]:
            blocks.append({"type": "paragraph", "text": text["label"]})
            blocks += [{"type": "paragraph", "text": p} for p in text["paragraphs"]]
    else:
        blocks.append({"type": "paragraph", "text": passage["lead"]})
        blocks += [{"type": "paragraph", "text": "• " + n} for n in passage["notes"]]
    if "table" in passage:
        table = passage["table"]
        blocks.append(
            {
                "type": "table",
                "columns": list(table["columns"]),
                "rows": [list(r) for r in table["rows"]],
                "alt": table["alt"],
            }
        )
    if "figure" in item:
        blocks.append(figure_block(item, base))
    return blocks


def figure_block(item: dict[str, Any], base: Path) -> dict[str, Any]:
    """The v2 figure block of an item's figure (ADR 0008): the SVG's file name and digest and its
    two generated texts, the same block `bc items plan` writes."""
    figure = item["figure"]
    return {
        "type": "figure",
        "src": figure["svg"],
        "sha256": figure_bytes_sha256(item, base),
        "alt": figure["alt"],
        "long_description": figure["long_description"],
    }


def stem_blocks(item: dict[str, Any], base: Path) -> list[dict[str, Any]]:
    blocks = []
    for block in item["stem"]:
        if block["type"] == "figure":
            blocks.append(figure_block(item, base))
        else:
            blocks.append(dict(block))
    return blocks


_PLAN_MATH_CHARS = str.maketrans(
    {"−": "-", "²": "^2", "°": r"^{\circ}", "±": r"\pm{}", "*": r"\times{}"}
)
_PLAN_TEXT_LITERAL = re.compile(r"(\\text\s*\{[^{}]*\})")
_PLAN_NUMERIC_CUBE_ROOT = re.compile(r"∛([0-9]+(?:\.[0-9]+)?)(?!\w|[.,][0-9])")


def _project_plain_math(text: str) -> str:
    """Render numeric cube roots with supported inline math in exported prose."""
    return _PLAN_NUMERIC_CUBE_ROOT.sub(r"\\(\\sqrt[3]{\1}\\)", text)


def _project_math_formula(tex: str) -> str:
    """Map equivalent operator spellings without translating literal text in a formula."""
    parts = _PLAN_TEXT_LITERAL.split(tex)
    parts[::2] = [part.translate(_PLAN_MATH_CHARS) for part in parts[::2]]
    return "".join(parts)


def _project_math_text(text: str) -> str:
    """Preserve prose, delimiters and any malformed spans for the compiler's diagnostics."""
    spans = split_math(text)
    if isinstance(spans, MathProblem):
        return text
    if not spans:
        return _project_plain_math(text)
    pieces = []
    previous = 0
    for _, tex, start in spans:
        pieces.append(_project_plain_math(text[previous : start]))
        pieces.append(text[start : start + 2])
        pieces.append(_project_math_formula(tex))
        previous = start + 2 + len(tex)
    return "".join(pieces) + _project_plain_math(text[previous:])


def _project_plan_value(value: Any) -> Any:
    """Translate math only on export. Sealed student packets use the original blocks."""
    if isinstance(value, str):
        return _project_math_text(value)
    if isinstance(value, list):
        return [_project_plan_value(child) for child in value]
    if isinstance(value, dict):
        if value.get("type") in ("math-inline", "math-display"):
            return {**value, "tex": _project_math_formula(value["tex"])}
        return {name: _project_plan_value(child) for name, child in value.items()}
    return value


def write_json(path: Path, value: Any) -> None:
    path.write_text(
        json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def route_thresholds(profile_path: Path = PROFILE_PATH) -> dict[str, int]:
    """The route thresholds of the `sat/1` profile (#371): they live there and nowhere in the
    records or the blueprint."""
    profile = json.loads(profile_path.read_text(encoding="utf-8"))
    return {source: rule["threshold"] for source, rule in profile["route_rules"].items()}


def _placeholder(
    slot: dict[str, Any], section: str
) -> tuple[dict[str, Any], dict[str, Any] | None]:
    """A labelled stand-in for an undrafted slot, for `plan_source(scaffold=True)` only."""
    paragraph = {
        "type": "paragraph",
        "text": f"Placeholder for {slot['id']}; not a drafted question.",
    }
    entry: dict[str, Any] = {
        "id": slot["id"],
        "kind": "choice" if slot["format"] == "choice-4" else "numeric",
        "number": slot["number"],
        "subject": SUBJECT[section],
        "domain": slot["domain"],
        "skill": slot["skill"],
        "stem": [paragraph],
    }
    if slot["pretest"]:
        entry["pretest"] = True
    if slot["format"] == "choice-4":
        entry["options"] = ["Placeholder A", "Placeholder B", "Placeholder C", "Placeholder D"]
        key: Any = "A"
    else:
        key = "1"
    return entry, (None if slot["pretest"] else {"key": key, "rationale": "Placeholder."})


def plan_source(
    record: dict[str, Any],
    items: dict[str, dict[str, Any]],
    base: Path,
    out: Path,
    *,
    complete: bool,
    profile_path: Path = PROFILE_PATH,
    scaffold: bool = False,
) -> Path:
    """Write the schema-v2 authoring directory and return it.

    `scaffold=True` (with `complete=True`) fills every undrafted slot with a labelled placeholder
    so a partly drafted form still compiles as a whole; it is a build check, never a form to ship.

    `complete=True` writes the whole form the blueprint plans: six modules, the two routes and the
    break, with the route thresholds read from the profile; it needs every slot drafted. Otherwise
    only the modules that hold a drafted item are written, in blueprint order, as plain module
    slots; that partial source is for inspection and does not compile alone, because the profile
    requires the routes (a route needs both its alternatives and every item). Only
    `complete=True, scaffold=True` yields a source that compiles while slots are undrafted.
    A figure is carried as the v2 figure block (ADR 0008), as `bc items plan` writes it: the SVG
    is copied to `figures/` and the block holds its digest, alt text and long description.
    """
    slots = reservations(record)
    if complete and not scaffold:
        missing = sorted(set(slots) - set(items))
        if missing:
            raise ValueError(f"{len(missing)} slots have no item, first {missing[0]}")
    out.mkdir(parents=True, exist_ok=True)
    (out / "keys").mkdir(exist_ok=True)
    thresholds = route_thresholds(profile_path)
    modules = []
    for module in record["modules"]:
        chosen = sorted(
            (i for i in items.values() if i["slot"]["module"] == module["id"]),
            key=lambda i: i["slot"]["number"],
        )
        if not chosen and not scaffold:
            continue
        entries, keys = [], {}
        drafted = {i["id"]: i for i in chosen}
        for slot_row in module["slots"] if scaffold else ():
            if slot_row["id"] not in drafted:
                entry, key = _placeholder(slot_row, module["section"])
                entries.append(entry)
                if key is not None:
                    keys[slot_row["id"]] = key
        for item in chosen:
            slot = item["slot"]
            entry: dict[str, Any] = {
                "id": item["id"],
                "kind": "choice" if slot["format"] == "choice-4" else "numeric",
                "number": slot["number"],
                "subject": SUBJECT[module["section"]],
                "domain": slot["domain"],
                "skill": slot["skill"],
                "stem": stem_blocks(item, base),
            }
            if slot["pretest"]:
                entry["pretest"] = True
            if "passage" in item:
                entry["passage"] = passage_blocks(item, base)
            if slot["format"] == "choice-4":
                entry["options"] = [item["options"][letter] for letter in LETTERS]
                key: Any = item["key"]
            else:
                key = item["key"][0] if len(item["key"]) == 1 else list(item["key"])
            entries.append(_project_plan_value(entry))
            if not slot["pretest"]:
                # A pretest question is presented and not scored: the package carries no key for
                # it (the compiler's `keys.mismatch` rule), while the record keeps its key and
                # rationale for review.
                keys[item["id"]] = {
                    "key": key,
                    "rationale": _project_math_text(rationale_text(item)),
                }
            if "figure" in item:
                target = out / item["figure"]["svg"]
                target.parent.mkdir(exist_ok=True)
                target.write_bytes((base / item["figure"]["svg"]).read_bytes())
        tools = module["tools"]
        entries.sort(key=lambda e: e["number"])
        modules.append(
            {
                "id": module["id"],
                "minutes": module["minutes"],
                "directions": DIRECTIONS[module["section"]],
                "review": module["review"],
                "includes": list(module["includes"]),
                "tools": tools,
                "items": entries,
            }
        )
        write_json(out / "keys" / f"{module['id']}.json", keys)
    if complete:
        plan_slots: list[dict[str, Any]] = []
        for entry in record["plan"]:
            if entry["type"] == "route":
                rule = {
                    "kind": entry["rule"]["kind"],
                    "v": entry["rule"]["v"],
                    "threshold": thresholds[entry["source"]],
                }
                plan_slots.append(
                    {
                        "type": "route",
                        "source": entry["source"],
                        "lower": entry["lower"],
                        "upper": entry["upper"],
                        "rule": rule,
                    }
                )
            else:
                plan_slots.append(dict(entry))
    else:
        plan_slots = [{"type": "module", "module": m["id"]} for m in modules]
    plan = {
        "schema_version": 2,
        "program": K.PROGRAM,
        "edition": K.EDITION,
        "form": record["form"],
        "profile": "sat/1",
        "title": f"Reading, Writing and Math Practice, form {record['form'][4:]}"
        + ("" if complete else " (drafted items only)"),
        "slots": plan_slots,
        "modules": modules,
    }
    write_json(out / "plan.json", plan)
    return out


def fractions_of(item: dict[str, Any]) -> list[Fraction]:
    """The exact values of an spr key."""
    return [v for v in (numeric_key_value(t) for t in item["key"]) if v is not None]
