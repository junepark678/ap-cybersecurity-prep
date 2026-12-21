"""Source records of Calculus BC multiple-choice items: check, hash, project and package them.

An item is one YAML record under `items/calculus-bc/<form>/<id>.yaml` (schema `bc-item`) with its
figure spec and generated SVG in `figures/` beside it. The record is the authored source of truth.
Everything else is derived from it:

* `check_form` judges the records against the frozen blueprint, the notation and the calculator
  syntax, and runs the figure check;
* `item_hash` gives the content hash the ledger rows carry (stem, figure bytes, options, key and
  solution);
* `projection` gives the `bc-projection` that `apcy blueprint bc conform` and `bc keys` read;
* `plan_source` writes the schema-v2 authoring directory (`plan.json`, `keys/*.json`, the figure
  files) that `apcy compile-plan` compiles.

The conventions and their reasons are in docs/drafting/calculus-bc-authoring.md.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import re
from collections.abc import Callable
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Any

from apcy import bc_blueprint_constants as K
from apcy import bc_calc_expr as expr
from apcy import bc_figures
from apcy.bc_blueprint import Form
from apcy.bc_conform import conform, keys_check, option_value
from apcy.blueprint import schema_violations
from apcy.package import canonical_json
from apcy.rulelib import Violation
from apcy.yamlio import LoadError, load_yaml

ITEMS_DIR = Path("items/calculus-bc")
REGISTRY_PATH = Path("registry/scenarios.yaml")
SLOT_FIELDS = (
    "number",
    "module",
    "unit",
    "strand",
    "skill_group",
    "representation",
    "figure",
    "family",
    "context",
    "answer_form",
    "check",
    "difficulty",
    "seconds",
    "option_order",
    "planned_key",
)
# The part of ADR 0005 that BC items use. A command outside it is refused here, before the real
# parser (`apcy compile-plan`) can judge it.
MATH_COMMANDS = frozenset(
    "frac dfrac tfrac sqrt left right sum int prod lim text mathrm langle rangle lvert rvert "
    "sin cos tan sec csc cot arcsin arccos arctan sinh cosh tanh ln log exp max min "
    "alpha beta gamma delta epsilon theta lambda mu sigma phi omega pi Delta Sigma Omega "
    "infty le leq ge geq ne neq lt gt cdot times pm div to rightarrow approx ldots cdots dots "
    "quad qquad".split()
)
MATH_SYMBOL_COMMANDS = frozenset(",:; {}|")
MATH_LIMIT = 4000
DECIMAL_OPTION = re.compile(r"^-?\d+\.\d{3}$")
NUMERIC_FORMS = (K.DECIMAL_FORM, "exact-number")
NUMBER_TOKEN = re.compile(r"(?<![A-Za-z0-9.])(?:\d+(?:\.\d+)?|\.\d+)")
FORMULA_SPAN = re.compile(r"\\\(.*?\\\)|\\\[.*?\\\]", re.DOTALL)
BARE_MINUS = re.compile(r"(?<![\w.)\]])-(?=\d)")
OPTION_ID_ORDER = tuple(K.OPTION_LETTERS)


# -- reading ----------------------------------------------------------------------------------


def load_item(path: Path) -> tuple[dict[str, Any] | None, list[Violation]]:
    """Read one item record and check its shape (rule `item schema`)."""
    try:
        data = load_yaml(path)
    except LoadError as error:
        return None, [Violation("item schema", str(path), "unreadable", str(error))]
    free_response = isinstance(data, dict) and "-frq-" in str(data.get("id", ""))
    found = [
        Violation("item schema", v.where, v.measured, v.limit, v.note)
        for v in schema_violations(path, "bc-frq" if free_response else "bc-item", data)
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
        if data["id"] in items:
            found.append(Violation("item file name", str(path), "repeated id", "one record per id"))
            continue
        items[data["id"]] = data
    return items, found


# -- notation preflight -----------------------------------------------------------------------


def _formula_problems(body: str) -> list[str]:
    found: list[str] = []
    if len(body) > MATH_LIMIT:
        found.append(f"a formula of {len(body)} characters (limit {MATH_LIMIT})")
    depth = 0
    for char in body:
        depth += {"{": 1, "}": -1}.get(char, 0)
        if depth < 0:
            found.append("a closing brace with no opening brace")
            break
    if depth > 0:
        found.append("a brace is not closed")
    for match in re.finditer(r"\\([A-Za-z]+|.)", body):
        name = match.group(1)
        if name.isalpha():
            if name not in MATH_COMMANDS and name not in ("begin", "end"):
                found.append(f"\\{name} is outside the notation BC items use (ADR 0005)")
        elif name not in MATH_SYMBOL_COMMANDS:
            found.append(f"\\{name} is not a spacing or fence command of ADR 0005")
    if len(re.findall(r"\\left\b", body)) != len(re.findall(r"\\right\b", body)):
        found.append("\\left and \\right do not pair")
    if re.search(r"\\(?:begin|end)\b", body):
        found.append("environments are not used in BC items")
    return found


def math_problems(text: str) -> list[str]:
    """Why a content string breaks the notation of ADR 0005 (empty when it holds).

    Inline formulas sit between `\\(` and `\\)`, display formulas between `\\[` and `\\]`; outside
    them a backslash followed by a letter is a command that was meant to be in a formula, and a
    dollar sign is not a delimiter. This is a preflight of the subset BC items use, not the
    parser: `apcy compile-plan` is the authority.
    """
    found: list[str] = []
    if "$" in text:
        found.append("a dollar sign (formulas use \\( \\) and \\[ \\])")
    position = 0
    open_at: tuple[str, int] | None = None
    for match in re.finditer(r"\\([()\[\]])", text):
        symbol = match.group(1)
        if symbol in "([":
            if open_at is not None:
                return [*found, "a formula opens inside another formula"]
            outside = text[position : match.start()]
            if re.search(r"\\[A-Za-z]", outside):
                found.append("a command outside \\( \\): " + outside.strip()[:30])
            open_at = (symbol, match.end())
            continue
        want = {")": "(", "]": "["}[symbol]
        if open_at is None or open_at[0] != want:
            return [*found, f"\\{symbol} closes nothing"]
        found += _formula_problems(text[open_at[1] : match.start()])
        open_at = None
        position = match.end()
    if open_at is not None:
        found.append("a formula is not closed")
    elif re.search(r"\\[A-Za-z]", text[position:]):
        found.append("a command outside \\( \\): " + text[position:].strip()[:30])
    return found


def item_strings(item: dict[str, Any]) -> list[tuple[str, str]]:
    """Every content string of an item with its path, for the notation check."""
    strings: list[tuple[str, str]] = []
    for index, block in enumerate(item["stem"]):
        if block["type"] == "paragraph":
            strings.append((f"stem[{index}]", block["text"]))
        elif block["type"] == "table":
            strings += [(f"stem[{index}].columns[{i}]", c) for i, c in enumerate(block["columns"])]
            for r, row in enumerate(block["rows"]):
                strings += [(f"stem[{index}].rows[{r}][{c}]", cell) for c, cell in enumerate(row)]
    for letter, text in item["options"].items():
        strings.append((f"options.{letter}", text))
    for index, block in enumerate(item["solution"]):
        if block["type"] == "paragraph":
            strings.append((f"solution[{index}]", block["text"]))
    return strings


def tex_blocks(item: dict[str, Any]) -> list[tuple[str, str]]:
    """The bare formulas of `math-inline` and `math-display` blocks."""
    found = []
    for name in ("stem", "solution"):
        for index, block in enumerate(item[name]):
            if block["type"] in ("math-inline", "math-display"):
                found.append((f"{name}[{index}].tex", block["tex"]))
    return found


# -- checking ---------------------------------------------------------------------------------


def _plain(text: str) -> str:
    return re.sub(r"\\[()\[\]]", "", text).strip()


def plain_option(text: str) -> str:
    """The number a numeric option states: one pair of math delimiters and a typographic minus
    (U+2212) are taken off, so `\\(-3\\)` reads `-3`."""
    stripped = text.strip()
    if stripped.startswith("\\(") and stripped.endswith("\\)"):
        stripped = stripped[2:-2].strip()
    return stripped.replace("\u2212", "-")


def check_item(item: dict[str, Any], slot: dict[str, Any] | None, base: Path) -> list[Violation]:
    """The rules of one item against its blueprint slot (None: the id names no slot)."""
    where = item["id"]
    found: list[Violation] = []
    if slot is None:
        return [Violation("item slot", where, "no slot", "a slot id of the form")]
    echo = item["slot"]
    for name in SLOT_FIELDS:
        if echo[name] != slot[name]:
            found.append(
                Violation(f"item slot ({name})", where, str(echo[name]), str(slot[name]), "slot")
            )
    for name in ("class", "ops", "features"):
        have = echo["calculator"].get(name, [] if name != "class" else None)
        want = slot["calculator"].get(name, [] if name != "class" else None)
        if have != want:
            found.append(Violation(f"item slot (calculator {name})", where, str(have), str(want)))
    for name in ("task_shape", "given", "concept"):
        if echo["fingerprint"][name] != slot["fingerprint"][name]:
            found.append(
                Violation(
                    f"item slot (fingerprint {name})",
                    where,
                    echo["fingerprint"][name],
                    slot["fingerprint"][name],
                )
            )
    if item["key"] != slot["planned_key"]:
        found.append(
            Violation("item key", where, item["key"], f"planned key {slot['planned_key']}")
        )
    found += _option_rules(item, slot)
    found += _distractor_rules(item)
    found += _notation_rules(item)
    found += _unresolved_placeholder_rules(item)
    found += _minus_rules(item)
    found += param_problems(item, base)
    found += _figure_rules(item, slot, base)
    found += _figure_disclosure(item)
    found += stem_table_rules(item)
    found += _calculator_rules(item, slot)
    found += _scenario_rules(item, slot)
    return found


def _unresolved_placeholder_rules(item: dict[str, Any]) -> list[Violation]:
    """Reject literal authoring placeholders in content, preserving binding templates."""
    found: list[Violation] = []
    pattern = re.compile(r"<<[a-z][a-z0-9_]*>>")

    def visit(value: Any, path: str) -> None:
        if isinstance(value, dict):
            for key, child in value.items():
                if key == "bindings":
                    continue
                visit(child, f"{path}.{key}" if path else str(key))
        elif isinstance(value, list):
            for index, child in enumerate(value):
                visit(child, f"{path}[{index}]")
        elif isinstance(value, str):
            match = pattern.search(value)
            if match:
                found.append(
                    Violation(
                        "item placeholder",
                        f"{item['id']} {path}",
                        match.group(),
                        "a resolved value outside authoring bindings",
                    )
                )

    visit(item, "")
    return found


def _option_rules(item: dict[str, Any], slot: dict[str, Any]) -> list[Violation]:
    where = item["id"]
    found: list[Violation] = []
    options = item["options"]
    texts = [options[letter].strip() for letter in OPTION_ID_ORDER]
    if len(set(texts)) != 4:
        found.append(Violation("item options", where, "a repeated option", "four distinct options"))
    if slot["answer_form"] in NUMERIC_FORMS:
        for letter, text in zip(OPTION_ID_ORDER, texts, strict=True):
            if not (text.startswith("\\(") and text.endswith("\\)")):
                found.append(
                    Violation(
                        "item options",
                        f"{where} {letter}",
                        text,
                        "a number inside \\( \\), so a minus sign is typeset as one",
                    )
                )
        found += _dependent_option_rules(item)
        texts = [plain_option(text) for text in texts]
    if slot["answer_form"] == K.DECIMAL_FORM:
        for letter, text in zip(OPTION_ID_ORDER, texts, strict=True):
            if not DECIMAL_OPTION.fullmatch(text):
                found.append(
                    Violation(
                        "decimal options",
                        f"{where} {letter}",
                        text,
                        "a number with 3 decimal places",
                    )
                )
        values = [option_value(text) for text in texts]
        if all(v is not None for v in values):
            key = abs(values[OPTION_ID_ORDER.index(item["key"])])
            for i in range(4):
                for j in range(i + 1, 4):
                    gap = abs(values[i] - values[j])
                    need = max(Decimal("0.01"), Decimal("0.005") * Decimal(float(key)))
                    if Decimal(float(gap)) < need:
                        found.append(
                            Violation(
                                "decimal options",
                                f"{where} {OPTION_ID_ORDER[i]},{OPTION_ID_ORDER[j]}",
                                f"differ by {float(gap):g}",
                                f"at least {float(need):g} (0.01 and 0.5% of the key)",
                            )
                        )
    if slot["answer_form"] in ("statement", "expression", "equation"):
        lengths = {letter: len(_plain(options[letter])) for letter in OPTION_ID_ORDER}
        key_length = lengths[item["key"]]
        others = sorted(n for letter, n in lengths.items() if letter != item["key"])
        median = others[1]
        if (key_length > others[-1] or key_length < others[0]) and abs(key_length - median) > (
            0.4 * median
        ):
            found.append(
                Violation(
                    "option length",
                    where,
                    f"the key has {key_length} characters, the others {others}",
                    "a key that is not the one option of a different length",
                    "misleading clue: the key must not stand out by length",
                )
            )
    return found


def option_numbers(item: dict[str, Any]) -> dict[str, Fraction] | None:
    """The value of each option of a numeric item, or None when one is not a plain number."""
    values: dict[str, Fraction] = {}
    for letter in OPTION_ID_ORDER:
        value = option_value(plain_option(item["options"][letter]))
        if value is None:
            return None
        values[letter] = value
    return values


def _decimals(text: str) -> int:
    return len(text.split(".")[1]) if "." in text else 0


def _dependent_option_rules(item: dict[str, Any]) -> list[Violation]:
    """No option is the sum, difference, half or double of another option or of two others, within
    the precision the options are written to (decision log #336, review finding on b-q11): such a
    set lets a solver find the key from the options' arithmetic alone."""
    values = option_numbers(item)
    if values is None:
        return []
    places = max(_decimals(plain_option(t)) for t in item["options"].values())
    unit = Fraction(1, 10**places)
    # "Within display precision": half a unit of the last written place for a half or a double
    # (one rounded value), a whole unit for a sum or a difference (two rounded values).
    half_slack = unit / 2 if places else Fraction(0)
    slack = unit if places else Fraction(0)
    found: list[Violation] = []
    for letter, value in values.items():
        others = {k: v for k, v in values.items() if k != letter}
        for first, other in others.items():
            if abs(value - 2 * other) <= half_slack:
                found.append(_dependent(item, letter, f"double of {first}"))
            if abs(value - other / 2) <= half_slack:
                found.append(_dependent(item, letter, f"half of {first}"))
        for (a, x), (b, y) in itertools.combinations(others.items(), 2):
            if abs(value - (x + y)) <= slack:
                found.append(_dependent(item, letter, f"the sum of {a} and {b}"))
            if abs(value - abs(x - y)) <= slack:
                found.append(_dependent(item, letter, f"the difference of {a} and {b}"))
    return found


def _dependent(item: dict[str, Any], letter: str, relation: str) -> Violation:
    return Violation(
        "option relation",
        f"{item['id']} {letter}",
        f"option {letter} is {relation}",
        "options not derivable from each other",
        "misleading clue: replace one with a named error that is not a sum, difference, half or "
        "double",
    )


def _distractor_rules(item: dict[str, Any]) -> list[Violation]:
    where = item["id"]
    named = [d["option"] for d in item["distractors"]]
    wanted = sorted(letter for letter in OPTION_ID_ORDER if letter != item["key"])
    found: list[Violation] = []
    if sorted(named) != wanted:
        found.append(
            Violation(
                "item distractors",
                where,
                "notes for " + ",".join(sorted(named)),
                "one named error for each of " + ",".join(wanted),
            )
        )
    errors = [d["error"] for d in item["distractors"]]
    if len(set(errors)) != len(errors):
        found.append(
            Violation("item distractors", where, "a repeated error name", "three different errors")
        )
    return found


def _notation_rules(item: dict[str, Any]) -> list[Violation]:
    found: list[Violation] = []
    for path, text in item_strings(item):
        for problem in math_problems(text):
            found.append(
                Violation("item math", f"{item['id']} {path}", problem, "ADR 0005 notation")
            )
    for path, tex in tex_blocks(item):
        for problem in _formula_problems(tex):
            found.append(
                Violation("item math", f"{item['id']} {path}", problem, "ADR 0005 notation")
            )
    return found


def _minus_rules(item: dict[str, Any]) -> list[Violation]:
    """A negative number outside a formula is written with U+2212 or inside \\( \\), never with
    an ASCII hyphen (a table cell `-3` is read as a hyphen, not a minus)."""
    found = []
    for path, text in item_strings(item):
        if path.startswith("options."):
            continue
        outside = FORMULA_SPAN.sub(" ", text)
        if BARE_MINUS.search(outside):
            found.append(
                Violation(
                    "item minus",
                    f"{item['id']} {path}",
                    "an ASCII hyphen before a digit outside a formula",
                    "a minus sign written with U+2212 or inside \\( \\)",
                )
            )
    return found


def stem_texts(item: dict[str, Any]) -> list[str]:
    """Everything a student reads in the stem that can carry a number: paragraphs, formulas and
    table cells (the alt text of a table and the figure marker carry none)."""
    texts: list[str] = []
    for block in item["stem"]:
        kind = block["type"]
        if kind == "paragraph":
            texts.append(block["text"])
        elif kind in ("math-inline", "math-display"):
            texts.append(block["tex"])
        elif kind == "table":
            texts += list(block["columns"])
            texts += [cell for row in block["rows"] for cell in row]
    return texts


def numeric_tokens(texts: list[str]) -> set[Fraction]:
    """The absolute value of every number written in the texts (`-3`, `\u22123` and `3` agree)."""
    return {Fraction(token) for text in texts for token in NUMBER_TOKEN.findall(text)}


def param_values(item: dict[str, Any]) -> dict[str, Fraction]:
    return {name: Fraction(str(value)) for name, value in item["params"].items()}


def figure_input_map(spec: dict[str, Any]) -> dict[str, str]:
    """The strings of a figure spec that carry its mathematics, by label: curve, field and polar
    expressions (`curves.<id>.expr`, `field.expr`, `polar.expr`), data vertices
    (`curves.<id>.data.<vertex>.<coordinate>`), the polar interval
    (`polar.theta.0`, `polar.theta.1`), the parametric coordinate expressions and domain,
    the axis of revolution (`axis.x`, `axis.y`), the bounds
    of a shaded region (`region.from`, `region.to`), option graph expressions (`graphs.<letter>`),
    diagram connections (`segments.<id>.from`, `segments.<id>.to`) and written labels. Drawing
    extents and label positions are layout inputs."""
    out: dict[str, str] = {}
    for curve in spec.get("curves", []):
        if "expr" in curve:
            out[f"curves.{curve['id']}.expr"] = str(curve["expr"])
        for index, point in enumerate(curve.get("data", [])):
            for axis, coordinate in enumerate(point):
                out[f"curves.{curve['id']}.data.{index}.{axis}"] = str(coordinate)
        if "label" in curve:
            out[f"curves.{curve['id']}.label"] = str(curve["label"]["text"])
    if "field" in spec:
        out["field.expr"] = str(spec["field"]["expr"])
    if "polar" in spec:
        out["polar.expr"] = str(spec["polar"]["expr"])
        for index, value in enumerate(spec["polar"]["theta"]):
            out[f"polar.theta.{index}"] = str(value)
        if "label" in spec["polar"]:
            out["polar.label"] = str(spec["polar"]["label"]["text"])
    if "parametric" in spec:
        path = spec["parametric"]
        for axis in ("x", "y"):
            out[f"parametric.{axis}"] = path[axis]
        for index, value in enumerate(path["domain"]):
            out[f"parametric.domain.{index}"] = str(value)
    for name in ("x", "y"):
        if name in (spec.get("axis") or {}):
            out[f"axis.{name}"] = str(spec["axis"][name])
    if "label" in (spec.get("axis") or {}):
        out["axis.label"] = str(spec["axis"]["label"])
    if "region" in spec:
        out["region.from"] = str(spec["region"]["from"])
        out["region.to"] = str(spec["region"]["to"])
    for letter, expression in spec.get("graphs", {}).items():
        out[f"graphs.{letter.lower()}"] = expression
    for name, segment in spec.get("segments", {}).items():
        for end in ("from", "to"):
            out[f"segments.{name}.{end}"] = segment[end]
        if "label" in segment:
            out[f"segments.{name}.label"] = segment["label"]["text"]
    return out


def figure_inputs(spec: dict[str, Any]) -> list[str]:
    return list(figure_input_map(spec).values())


PLACEHOLDER = re.compile(r"<<([a-z][a-z0-9_]*)>>")


def number_text(value: Fraction) -> str:
    """A param as the stem writes it: an integer, or a decimal without trailing zeros."""
    if value.denominator == 1:
        return str(value.numerator)
    text = f"{float(value):.10f}".rstrip("0")
    if Fraction(text) != value:
        raise ValueError(f"{value} has no finite decimal form")
    return text


def render_binding(template: str, values: dict[str, Fraction]) -> str:
    """The template with each `<<name>>` replaced by the param's canonical written form."""
    return PLACEHOLDER.sub(lambda m: number_text(values[m.group(1)]), template)


def _unit(text: str) -> str:
    """Whitespace collapsed and U+2212 read as a minus, so a folded line and a typographic minus
    match the template."""
    return " ".join(text.replace("\u2212", "-").split())


def stem_units(item: dict[str, Any]) -> list[tuple[str, str]]:
    """The stem as (address, text) units a binding is matched in: each paragraph or math block (its
    block index, math wrapped in its delimiters) and each table cell (`<block>.columns.<i>` and
    `<block>.rows.<row>.<column>`)."""
    units: list[tuple[str, str]] = []
    for b, block in enumerate(item["stem"]):
        kind = block["type"]
        if kind == "paragraph":
            units.append((str(b), _unit(block["text"])))
        elif kind == "math-inline":
            units.append((str(b), _unit(f"\\({block['tex']}\\)")))
        elif kind == "math-display":
            units.append((str(b), _unit(f"\\[{block['tex']}\\]")))
        elif kind == "table":
            units += [(f"{b}.columns.{i}", _unit(t)) for i, t in enumerate(block["columns"])]
            for r, row in enumerate(block["rows"]):
                units += [(f"{b}.rows.{r}.{c}", _unit(t)) for c, t in enumerate(row)]
    return units


def _matches(unit: str, wanted: str) -> list[tuple[int, int]]:
    """Where `wanted` stands in the unit: a template that begins with a math delimiter must equal a
    whole formula (so `y = -2 - 2` is not `y = -2`); any other text is found as a phrase that
    begins at the start of the unit, after a space or after `(`, and ends at the end of the unit
    or before one of `.,;:?!)` (before a space too, when the template itself ends in one of
    those), so `7 feet per second.` is not found in `7 feet per second squared.`."""
    if not wanted:
        return []
    if wanted.startswith(("\\(", "\\[")):
        return [(m.start(), m.end()) for m in FORMULA_SPAN.finditer(unit) if m.group(0) == wanted]
    closers = ".,;:?!)" + (" " if wanted[-1] in ".,;:?!)" else "")
    found, start = [], unit.find(wanted)
    while start >= 0:
        end = start + len(wanted)
        if (start == 0 or unit[start - 1] in " (") and (end == len(unit) or unit[end] in closers):
            found.append((start, end))
        start = unit.find(wanted, start + 1)
    return found


def binding_problems(
    item: dict[str, Any], values: dict[str, Fraction], figure: dict[str, str] | None
) -> list[Violation]:
    """Each param has a place (decision D3, #336; the J1 and J2 findings of the second round).

    A binding is a template with `<<name>>` for the number. In the stem it must be a complete
    formula (a template that starts with `\\(` or `\\[`) or a phrase, in the unit `at` names (a
    table cell is `<block>.rows.<row>.<column>`) or anywhere if there is no `at`; in the figure it
    must be the whole input named by `at`; in the calculator path it must be a whole expression.
    Then every
    number of the stem lies inside a matched binding, every cell of a table is bound whole, every
    figure input and label has a binding of its own name, and every param is used by a binding: a
    role swap (two params with other values), a changed level, bound, axis, unit or direction,
    a relocated equation, or an extra term in a formula fails here.
    """
    where = item["id"]
    found: list[Violation] = []
    units = [
        (
            address,
            PLACEHOLDER.sub(
                lambda match: number_text(values[match.group(1)])
                if match.group(1) in values
                else match.group(0),
                unit,
            ),
        )
        for address, unit in stem_units(item)
    ]
    covered: list[list[tuple[int, int]]] = [[] for _ in units]
    figure_ok: set[str] = set()
    used: set[str] = set()
    expressions: set[str] = set()
    for step in item.get("calculator_path", []):
        expressions.update(str(e) for e in [step.get("expr"), *step.get("exprs", [])] if e)
    for index, binding in enumerate(item["bindings"]):
        label = f"{where} binding {index + 1}"
        names = PLACEHOLDER.findall(binding["text"])
        unknown = [n for n in names if n not in values]
        if unknown:
            found.append(
                Violation("item binding", label, f"no param {', '.join(unknown)}", "a known param")
            )
            continue
        used.update(names)
        try:
            wanted = _unit(render_binding(binding["text"], values))
        except ValueError as error:
            found.append(Violation("item binding", label, str(error), "a finite decimal"))
            continue
        if not wanted:
            found.append(
                Violation("item binding", label, "a blank template", "text to match whole")
            )
            continue
        kind = binding["in"]
        if kind == "stem":
            at = binding.get("at")
            hits = [
                (u, _matches(unit, wanted) if at in (None, address) else [])
                for u, (address, unit) in enumerate(units)
            ]
            if not any(spans for _, spans in hits):
                where_ = "the stem" if at is None else f"stem unit {at}"
                found.append(
                    Violation(
                        "item binding",
                        label,
                        f"{wanted!r} is not written in {where_}",
                        "the formula or phrase the params give, whole",
                    )
                )
            for u, spans in hits:
                covered[u] += spans
        elif kind == "figure":
            at = binding.get("at", "")
            have = None if figure is None or at not in figure else _unit(figure[at])
            if have != wanted:
                found.append(
                    Violation(
                        "item binding",
                        label,
                        f"figure input {at!r} is {have!r}, the params give {wanted!r}",
                        "the whole input",
                    )
                )
            else:
                figure_ok.add(at)
        elif wanted not in expressions:
            found.append(
                Violation(
                    "item binding",
                    label,
                    f"{wanted!r} is not an expression of the calculator path",
                    "a whole expression of the path",
                )
            )
    for u, (_, unit) in enumerate(units):
        for token in NUMBER_TOKEN.finditer(unit):
            if not any(a <= token.start() and token.end() <= b for a, b in covered[u]):
                found.append(
                    Violation(
                        "item binding",
                        where,
                        f"{token.group(0)} in the stem ({unit[:40]!r}) is in no binding",
                        "every number of the stem written by a binding",
                    )
                )
    for u, (address, unit) in enumerate(units):
        if ".columns." in address or ".rows." in address:
            if (0, len(unit)) not in covered[u]:
                found.append(
                    Violation(
                        "item binding",
                        f"{where} {address}",
                        f"table cell {unit!r} is not written whole by a binding",
                        "every cell of a table bound whole, headers included",
                    )
                )
    for at, text in (figure or {}).items():
        if at not in figure_ok:
            found.append(
                Violation(
                    "item binding",
                    where,
                    f"figure input {at} ({text!r}) is in no binding",
                    "every figure input and label bound by its name",
                )
            )
    for name in sorted(set(values) - used):
        found.append(
            Violation("item binding", f"{where} {name}", "a param no binding uses", "a binding")
        )
    return found


def task_problems(item: dict[str, Any]) -> list[Violation]:
    """The operation the question asks for is one literal phrase of the stem (`task`), found whole
    (phrase boundaries as in `_matches`). A changed task word ("maximum" to "minimum", "dy/dx" to
    "dx/dy", "converge" to "converge absolutely") fails here; the machine check of the item
    asserts the same phrase as a constant, so a change of both fails there."""
    task = _unit(item["task"])
    if not task:
        return [Violation("item task", item["id"], "a blank task", "the task phrase of the stem")]
    values = param_values(item) if "params" in item else {}
    printed_units = [
        _unit(
            PLACEHOLDER.sub(
                lambda match: number_text(values[match.group(1)])
                if match.group(1) in values
                else match.group(0),
                unit,
            )
        )
        for _, unit in stem_units(item)
    ]
    if any(task in unit for unit in printed_units):
        return []
    return [
        Violation(
            "item task",
            item["id"],
            f"{task!r} is not a phrase of the stem",
            "the task phrase written whole in the stem",
        )
    ]


def param_problems(
    item: dict[str, Any],
    base: Path,
    figure_inputs_of: Callable[[dict[str, Any]], dict[str, str]] | None = None,
) -> list[Violation]:
    """The numeric inputs of an item are its `params` and nothing else (decision D3, #336).

    Written form: a number is written in decimal, without a plus sign or trailing zeros, and a
    negative number is matched by its absolute value (`-3`, `\\(-3\\)` and U+2212 are `3`).
    Every number in the stem and in the figure's expressions must be a param, and every param must
    be written in the stem or the figure. So a changed coefficient, in the stem or in a param,
    fails here, and the machine checks read their inputs from the same map. `bindings` then fix
    the role of each number (see `binding_problems`).

    `figure_inputs_of` maps a figure spec to its inputs (default `figure_input_map`): a caller with
    figure kinds of its own (the SAT data displays) passes its own map, so this module knows no
    other generator.
    """
    where = item["id"]
    try:
        values = param_values(item)
    except (ValueError, ZeroDivisionError):
        return [Violation("item params", where, "a param that is not a number", "numbers")]
    wanted = {abs(v) for v in values.values()}
    in_stem = numeric_tokens(stem_texts(item))
    in_figure: set[Fraction] = set()
    figure: dict[str, str] | None = None
    if "figure" in item:
        spec_path = base / item["figure"]["spec"]
        try:
            figure = (figure_inputs_of or figure_input_map)(load_yaml(spec_path))
            in_figure = numeric_tokens(list(figure.values()))
        except (LoadError, KeyError, TypeError):
            return []  # the figure rules report an unreadable spec
    found = []
    for number in sorted(in_stem | in_figure):
        if number not in wanted:
            source = "the stem" if number in in_stem else "the figure"
            found.append(
                Violation(
                    "item params",
                    where,
                    f"{float(number):g} is written in {source} and is no param",
                    "every number of the stem and the figure in `params`",
                )
            )
    for name, value in sorted(values.items()):
        if abs(value) not in in_stem | in_figure:
            found.append(
                Violation(
                    "item params",
                    f"{where} {name}",
                    f"{float(value):g} is written in neither the stem nor the figure",
                    "a param that the stem or the figure writes",
                )
            )
    return found + binding_problems(item, values, figure) + task_problems(item)


def skeleton_rules(items: list[dict[str, Any]]) -> list[Violation]:
    """No two questions share a solution skeleton: the cross-item screen reads them (a skeleton
    is one sentence naming the structure of the solution with every constant removed)."""
    from apcy import bc_frq

    seen: dict[str, str] = {}
    found = []
    for unit in bc_frq.skeleton_units(items):
        key = " ".join(unit["skeleton"].lower().split())
        if key in seen and seen[key] != unit["id"]:
            found.append(
                Violation(
                    "item skeleton",
                    unit["id"],
                    f"the skeleton of {seen[key]}",
                    "a skeleton of its own",
                )
            )
        seen.setdefault(key, unit["id"])
        if re.search(r"\d", unit["skeleton"]):
            found.append(
                Violation(
                    "item skeleton", unit["id"], "a digit in the skeleton", "constants removed"
                )
            )
    return found


def registry_rules(items: list[dict[str, Any]], registry: Path) -> list[Violation]:
    """Every applied setting, object and named person is registered under the form's namespace
    (`bc-N` in registry/scenarios.yaml); the registry itself keeps one owner for each."""
    try:
        namespaces = load_yaml(registry)["namespaces"]
    except (LoadError, KeyError, TypeError):
        return [Violation("item registry", str(registry), "unreadable", "a scenario registry")]
    found = []
    for item in items:
        scenario = item.get("scenario")
        if scenario is None:
            continue
        namespace = item["form"]
        pool = namespaces.get(namespace)
        if pool is None:
            found.append(Violation("item registry", item["id"], f"no namespace {namespace}", ""))
            continue
        wanted = (
            ("settings", [scenario["setting"]]),
            ("objects", scenario["objects"]),
            ("people", scenario.get("people", [])),
        )
        for category, names in wanted:
            known = {" ".join(n.casefold().split()) for n in pool.get(category, [])}
            for name in names:
                if " ".join(name.casefold().split()) not in known:
                    found.append(
                        Violation(
                            "item registry",
                            f"{item['id']} {category}",
                            f"{name!r} is not registered in {namespace}",
                            f"an entry of {namespace}.{category} in {registry}",
                        )
                    )
    return found


def _figure_rules(item: dict[str, Any], slot: dict[str, Any], base: Path) -> list[Violation]:
    where = item["id"]
    found: list[Violation] = []
    markers = sum(1 for block in item["stem"] if block["type"] == "figure")
    figure = item.get("figure")
    if slot["figure"] == "none":
        if figure is not None or markers:
            found.append(Violation("item figure", where, "a figure", "none for this slot"))
        return found
    if figure is None or markers != 1:
        return [
            Violation(
                "item figure",
                where,
                f"{markers} figure marker(s), figure record {'present' if figure else 'absent'}",
                f"one figure marker and a figure record for a {slot['figure']} slot",
            )
        ]
    spec_path, svg_path = base / figure["spec"], base / figure["svg"]
    stem = figure["spec"].split("/")[-1].removesuffix(".fig.yaml")
    if stem != item["id"] or figure["svg"] != f"figures/{item['id']}.svg":
        found.append(
            Violation(
                "item figure",
                where,
                f"files {figure['spec']}, {figure['svg']}",
                f"figures/{item['id']}.fig.yaml and .svg: a figure is never shared between items",
            )
        )
    try:
        spec = bc_figures.load_spec(spec_path)
    except bc_figures.FigureError as error:
        return found + [
            Violation("item figure", f"{where} {spec_path.name}", line, "a valid figure spec")
            for line in str(error).splitlines()
        ]
    if spec["kind"] != slot["figure"]:
        found.append(Violation("item figure", where, f"a {spec['kind']}", f"a {slot['figure']}"))
    if spec["kind"] == "option-graphs":
        for letter in bc_figures.GRAPH_LETTERS:
            if item["options"][letter] != f"Graph {letter}":
                found.append(
                    Violation(
                        "item figure",
                        f"{where} option {letter}",
                        item["options"][letter],
                        f"Graph {letter}",
                    )
                )
    if spec["id"] != item["id"]:
        found.append(
            Violation("item figure", where, f"spec id {spec['id']}", f"spec id {item['id']}")
        )
    found += [
        Violation("item figure", f"{where} {svg_path.name}", line, "a figure drawn to its spec")
        for line in bc_figures.check_files(spec_path, svg_path)
    ]
    for field, text in (
        ("alt", bc_figures.describe_alt(spec)),
        ("long_description", bc_figures.describe_long(spec)),
    ):
        if figure[field] != text:
            found.append(
                Violation(
                    "item figure",
                    f"{where} {field}",
                    f"text that differs from the figure spec: {figure[field][:60]!r}",
                    f"the text `bc_figures` generates from the spec: {text}",
                )
            )
    return found


def _figure_expression(text: str) -> str:
    """Put common TeX and plain-text figure notation into the same form."""
    text = _plain(text).replace("−", "-")
    text = re.sub(r"\\frac\s*\{([^{}]+)\}\s*\{([^{}]+)\}", r"\1/\2", text)
    text = re.sub(r"\\(?:cdot|left|right)\b", "", text)
    return "".join(text.split())


def _figure_disclosure(item: dict[str, Any]) -> list[Violation]:
    """Check answer statements in figure text, leaving coordinates for the student to read."""
    figure = item.get("figure")
    if figure is None:
        return []
    answer = _plain(item["options"][item["key"]]).replace("−", "-")
    texts = {field: figure[field] for field in ("alt", "long_description")}
    if re.fullmatch(r"-?\d+(?:\.\d+)?", answer):
        # Ignore coordinates and numbers used as terms. After whitespace, a single
        # letter can be a variable, while prose such as "3 and touches" still counts.
        pattern = (
            rf"(?:\b(?:at|is|are|equals|of)\s+|[=≈]\s*){re.escape(answer)}"
            r"(?!\w|\.\d|\s*(?:[+\-*/^·]|[^\W\d_]\b))"
        )
        matches = [
            field
            for field, text in texts.items()
            if re.search(pattern, _plain(text).replace("−", "-"), re.IGNORECASE)
        ]
    else:
        normalized = _figure_expression(answer)
        if len(normalized) < 2 or re.fullmatch(r"\\[A-Za-z]+", normalized):
            return []
        matches = [field for field, text in texts.items() if normalized in _figure_expression(text)]
    return [
        Violation(
            "item figure disclosure",
            f"{item['id']} {field}",
            f"the key `{answer}` is stated",
            "a description that leaves the answer for the student to infer",
        )
        for field in matches
    ]


def table_alt(block: dict[str, Any]) -> str:
    """The alt text of a table, read from its cells: every row, headers first."""

    def cell(text: str) -> str:
        plain = re.sub(
            r"\\[dt]?frac\s*\{\s*([+-]?\d+)\s*\}\s*\{\s*(\d+)\s*\}",
            r"\1/\2",
            plain_option(text),
        )
        return "\u2212" + plain[1:] if plain.startswith("-") else plain

    head = [cell(c) for c in block["columns"]]
    rows = [[cell(c) for c in row] for row in block["rows"]]
    number = re.compile(r"[+-]?(?:\d+(?:/\d+)?|(?:\d*\.\d+))")
    if rows and all(number.fullmatch(row[0].replace("−", "-")) for row in rows):
        named = [
            ", ".join(f"{header} = {value}" for header, value in zip(head, row, strict=True))
            for row in rows
        ]
        return "Table of values. " + "; ".join(named) + "."
    lines = [f"{line[0]} = {', '.join(line[1:])}" for line in [head, *rows]]
    return "Table of values. " + "; ".join(lines) + "."


def stem_table_rules(
    item: dict[str, Any], *, describe: Callable[[dict[str, Any]], str] = table_alt,
) -> list[Violation]:
    """Check dimensions before generating each BC or SAT Math table description."""
    found = []
    for index, block in enumerate(item["stem"]):
        if block["type"] != "table":
            continue
        where = f"{item['id']} stem[{index}]"
        width = len(block["columns"])
        errors = [
            Violation(
                "item figure",
                f"{where}.rows[{i}]",
                f"{len(row)} cells",
                f"{width} cells matching the table columns",
            )
            for i, row in enumerate(block["rows"])
            if len(row) != width
        ]
        if errors:
            found.extend(errors)
            continue
        expected = describe(block)
        if block["alt"] != expected:
            found.append(
                Violation(
                    "item figure",
                    f"{where}.alt",
                    f"text that differs from the table: {block['alt'][:60]!r}",
                    f"the text generated from the cells: {expected}",
                )
            )
    return found


def _is_number(text: str) -> bool:
    try:
        expr.parse(text)
    except expr.ExprError:
        return False
    return not re.search(r"(?<![A-Za-z])x(?![A-Za-z])", text)


def _calculator_rules(item: dict[str, Any], slot: dict[str, Any]) -> list[Violation]:
    where = item["id"]
    path = item.get("calculator_path")
    active = slot["calculator"]["class"] == "active"
    if not active:
        if path is not None:
            return [
                Violation(
                    "item calculator",
                    where,
                    "a calculator path",
                    "none off a calculator-active slot",
                )
            ]
        return []
    if path is None:
        return [Violation("item calculator", where, "no calculator path", "the ordered operations")]
    found: list[Violation] = []
    ops = [step["op"] for step in path]
    if ops != slot["calculator"]["ops"]:
        found.append(
            Violation("item calculator", where, ",".join(ops), ",".join(slot["calculator"]["ops"]))
        )
    for index, step in enumerate(path, start=1):
        at = f"{where} step {index} ({step['op']})"
        for key in ("expr",):
            if key in step:
                found += [
                    Violation("item calculator", at, problem, "an ADR 0004 expression in x")
                    for problem in expr.problems(step[key])
                ]
        for text in step.get("exprs", []):
            found += [
                Violation("item calculator", at, problem, "an ADR 0004 expression in x")
                for problem in expr.problems(text)
            ]
        found += _step_shape(at, step)
        for key in ("from", "to", "at"):
            if key in step and not _is_number(step[key]):
                found.append(Violation("item calculator", at, f"{key} {step[key]!r}", "a number"))
        for text in step.get("interval", []):
            if not _is_number(text):
                found.append(Violation("item calculator", at, f"interval {text!r}", "numbers"))
    return found


NEEDS = {
    "evaluate": (("expr",), ("at",)),
    "plot": (("expr",), ()),
    "table": (("expr",), ()),
    "root": (("expr", "interval"), ()),
    "extremum": (("expr", "interval"), ()),
    "derivative": (("expr", "at"), ()),
    "integral": (("expr", "from", "to"), ()),
    "intersect": (("exprs", "interval"), ()),
}


def _step_shape(at: str, step: dict[str, Any]) -> list[Violation]:
    required, optional = NEEDS[step["op"]]
    allowed = set(required) | set(optional) | {"op", "reads"}
    found = [
        Violation(
            "item calculator", at, f"missing {key}", f"{step['op']} needs {', '.join(required)}"
        )
        for key in required
        if key not in step
    ]
    found += [
        Violation(
            "item calculator", at, f"unexpected {key}", f"{step['op']} takes {sorted(allowed)}"
        )
        for key in step
        if key not in allowed
    ]
    return found


def _scenario_rules(item: dict[str, Any], slot: dict[str, Any]) -> list[Violation]:
    where = item["id"]
    has = "scenario" in item
    if slot["context"] == "applied" and not has:
        return [Violation("item scenario", where, "no scenario", "a setting and its objects")]
    if slot["context"] == "none" and has:
        return [Violation("item scenario", where, "a scenario", "none for a context-free slot")]
    return []


def scenario_rules(items: list[dict[str, Any]]) -> list[Violation]:
    """No setting or object is shared between the items of the batch (BC-A18)."""
    seen: dict[str, str] = {}
    found: list[Violation] = []
    for item in items:
        scenario = item.get("scenario")
        if scenario is None:
            continue
        for name in (scenario["setting"], *scenario["objects"]):
            key = name.strip().lower()
            if key in seen and seen[key] != item["id"]:
                found.append(
                    Violation(
                        "scenario unique",
                        item["id"],
                        f"{name!r} is also used by {seen[key]}",
                        "settings and objects used once",
                    )
                )
            seen.setdefault(key, item["id"])
    return found


def check_form(
    form: Form,
    items: dict[str, dict[str, Any]],
    base: Path,
    registry: Path | None = REGISTRY_PATH,
    other_items: list[dict[str, Any]] | None = None,
) -> list[Violation]:
    """Every rule over the item records of a form, including `conform` and `keys` over the
    projection derived from them, the registry (`registry` is None to skip it) and the skeletons
    of the other forms' items (`other_items`)."""
    from apcy import bc_frq

    slots = {slot["id"]: slot for slot in form["slots"]}
    questions = {question["id"]: question for question in form["frq"]}
    found: list[Violation] = []
    for item in items.values():
        if item["form"] != form["form"] or item["revision"] != K.REVISION:
            found.append(
                Violation(
                    "item schema",
                    item["id"],
                    f"form {item['form']}, revision {item['revision']}",
                    f"form {form['form']}, revision {K.REVISION}",
                )
            )
        if bc_frq.is_frq(item):
            found += bc_frq.check_frq(item, questions.get(item["id"]), base)
            found += _unresolved_placeholder_rules(item)
        else:
            found += check_item(item, slots.get(item["id"]), base)
    found += scenario_rules(list(items.values()))
    found += skeleton_rules([*items.values(), *(other_items or [])])
    if registry is not None:
        found += registry_rules(list(items.values()), registry)
    if items:
        projected = projection(form, items)
        violations, _ = conform(projected, form, False)
        found += violations
        violations, _ = keys_check(projected, form, False)
        found += violations
    return found


# -- hashing ----------------------------------------------------------------------------------


def figure_bytes_sha256(item: dict[str, Any], base: Path) -> str | None:
    figure = item.get("figure")
    if figure is None:
        return None
    return hashlib.sha256((base / figure["svg"]).read_bytes()).hexdigest()


def item_hash(item: dict[str, Any], base: Path) -> str:
    """SHA-256 of the canonical JSON of what a student sees and what the key rests on.

    Stem, figure bytes (the SVG's own digest, with its alt text and long description), options,
    key and solution (the worked solution, the methods and the calculator path). The slot echo,
    the distractor notes and the scenario record are annotations and leave the hash alone.
    """
    figure = item.get("figure")
    content = {
        "stem": item["stem"],
        "figure": None
        if figure is None
        else {
            "svg_sha256": figure_bytes_sha256(item, base),
            "alt": figure["alt"],
            "long_description": figure["long_description"],
        },
        "options": item["options"],
        "key": item["key"],
        "solution": {
            "blocks": item["solution"],
            "methods": item["methods"],
            "calculator_path": item.get("calculator_path"),
        },
    }
    return hashlib.sha256(canonical_json(content)).hexdigest()


def hashes(items: dict[str, dict[str, Any]], base: Path) -> dict[str, str]:
    """The hash of each multiple-choice item by id and of each part by `<id>/<part>`."""
    from apcy import bc_frq

    out: dict[str, str] = {}
    for item_id, item in sorted(items.items()):
        if bc_frq.is_frq(item):
            out.update(bc_frq.hashes(item, base))
        else:
            out[item_id] = item_hash(item, base)
    return dict(sorted(out.items()))


# -- projection and the v2 package source -----------------------------------------------------


def projection(form: Form, items: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """The `bc-projection` of the drafted items, read from the records (not from the blueprint)."""
    from apcy import bc_frq

    rows = []
    mcq = [i for i in items.values() if not bc_frq.is_frq(i)]
    for item in sorted(mcq, key=lambda i: i["slot"]["number"]):
        slot = item["slot"]
        calculator = {"class": slot["calculator"]["class"], "ops": list(slot["calculator"]["ops"])}
        if "features" in slot["calculator"]:
            calculator["features"] = list(slot["calculator"]["features"])
        rows.append(
            {
                "id": item["id"],
                "number": slot["number"],
                "module": slot["module"],
                "unit": slot["unit"],
                "strand": slot["strand"],
                "skill_group": slot["skill_group"],
                "representation": slot["representation"],
                "figure": slot["figure"],
                "family": slot["family"],
                "context": slot["context"],
                "calculator": calculator,
                "answer_form": slot["answer_form"],
                "check": slot["check"],
                "difficulty": slot["difficulty"],
                "option_order": slot["option_order"],
                "key": item["key"],
                "options": [
                    {
                        "id": letter,
                        "text": plain_option(item["options"][letter])
                        if slot["answer_form"] in NUMERIC_FORMS
                        else item["options"][letter],
                    }
                    for letter in "ABCD"
                ],
            }
        )
    free = [i for i in items.values() if bc_frq.is_frq(i)]
    rows += [bc_frq.projection_row(i) for i in sorted(free, key=lambda i: i["slot"]["number"])]
    return {
        "schema_version": 1,
        "revision": K.REVISION,
        "program": K.PROGRAM,
        "edition": K.EDITION,
        "form": form["form"],
        "items": rows,
    }


def solution_text(item: dict[str, Any]) -> str:
    parts = []
    for block in item["solution"]:
        parts.append(block["text"] if block["type"] == "paragraph" else f"\\[{block['tex']}\\]")
    return "\n\n".join(parts)


def _plan_slots(modules: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The plan's slots: each drafted module in order, and the skippable practice break after the
    module the profile names (#336) when a module follows it (a break that ends the plan is no
    break)."""
    slots: list[dict[str, Any]] = []
    for index, module in enumerate(modules):
        slots.append({"type": "module", "module": module["id"]})
        if module["id"] == K.BREAK_AFTER and index + 1 < len(modules):
            slots.append(
                {"type": "break", "minutes": K.BREAK_MINUTES, "skippable": K.BREAK_SKIPPABLE}
            )
    return slots


def plan_figure(item: dict[str, Any], base: Path) -> dict[str, str]:
    """The v2 figure block of an item's figure: the same file, its digest and its two texts."""
    figure = item["figure"]
    return {
        "type": "figure",
        "src": figure["svg"],
        "sha256": figure_bytes_sha256(item, base),
        "alt": figure["alt"],
        "long_description": figure["long_description"],
    }


def plan_source(form: Form, items: dict[str, dict[str, Any]], base: Path, out: Path) -> Path:
    """Write the schema-v2 authoring directory of the drafted items and return it.

    The figure marker of a stem becomes a v2 figure block in place (ADR 0008): the record's own
    file name and digest (`figure_bytes_sha256`), with its generated alt text and long
    description, and the SVG is copied byte for byte to `figures/` beside `plan.json`, where the
    block points. Only the modules that hold a drafted item are written.
    """
    from apcy import bc_frq

    out.mkdir(parents=True, exist_ok=True)
    (out / "keys").mkdir(exist_ok=True)
    modules = []
    for module in K.MCQ_MODULES:
        chosen = sorted(
            (i for i in items.values() if not bc_frq.is_frq(i) and i["slot"]["module"] == module),
            key=lambda i: i["slot"]["number"],
        )
        if not chosen:
            continue
        keys: dict[str, Any] = {}
        entries = []
        for item in chosen:
            stem = []
            for block in item["stem"]:
                if block["type"] == "figure":
                    stem.append(plan_figure(item, base))
                else:
                    stem.append(dict(block))
            entries.append(
                {
                    "id": item["id"],
                    "kind": "choice",
                    "number": item["slot"]["number"],
                    "stem": stem,
                    "options": [item["options"][letter] for letter in "ABCD"],
                }
            )
            keys[item["id"]] = {"key": item["key"], "rationale": solution_text(item)}
            if "figure" in item:
                target = out / item["figure"]["svg"]
                target.parent.mkdir(exist_ok=True)
                target.write_bytes((base / item["figure"]["svg"]).read_bytes())
        spec = K.MODULES[module]
        directions = ["Select the one best answer to each question."]
        if spec["calculator"] == "graphing":
            directions.append("A graphing calculator is available for this part.")
        modules.append(
            {
                "id": module,
                "minutes": spec["minutes"],
                "directions": directions,
                "review": "module",
                "includes": [],
                "tools": {
                    "calculator": {
                        "mode": "graphing" if spec["calculator"] == "graphing" else "off",
                        "onEnter": "clear",
                    },
                    "reference": False,
                },
                "items": entries,
            }
        )
        (out / "keys" / f"{module}.json").write_text(
            json.dumps(keys, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    for module in K.FRQ_MODULES:
        chosen = sorted(
            (i for i in items.values() if bc_frq.is_frq(i) and i["slot"]["module"] == module),
            key=lambda i: i["slot"]["number"],
        )
        record = bc_frq.plan_module(module, chosen, base, out)
        if record is not None:
            modules.append(record)
    expected_mcq = {slot["id"] for slot in form["slots"]}
    complete = expected_mcq <= set(items) and len(items) == len(expected_mcq) + K.FRQ_COUNT
    plan = {
        "schema_version": 2,
        "program": K.PROGRAM,
        "edition": K.EDITION,
        "form": form["form"],
        "profile": "calculus-bc/1",
        "title": f"Calculus BC practice form {form['form'][3:]}"
        + ("" if complete else " (drafted items only)"),
        "slots": _plan_slots(modules),
        "modules": modules,
    }
    (out / "plan.json").write_text(
        json.dumps(plan, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return out
