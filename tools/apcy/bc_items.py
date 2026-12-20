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
import json
import re
from decimal import Decimal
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
# parser (`apcy compile-plan`, once #436 lands) can judge it.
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
OPTION_ID_ORDER = tuple(K.OPTION_LETTERS)


# -- reading ----------------------------------------------------------------------------------


def load_item(path: Path) -> tuple[dict[str, Any] | None, list[Violation]]:
    """Read one item record and check its shape (rule `item schema`)."""
    try:
        data = load_yaml(path)
    except LoadError as error:
        return None, [Violation("item schema", str(path), "unreadable", str(error))]
    found = [
        Violation("item schema", v.where, v.measured, v.limit, v.note)
        for v in schema_violations(path, "bc-item", data)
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
    parser: `apcy compile-plan` is the authority once the math contract (#436) is merged.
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
    found += _figure_rules(item, slot, base)
    found += _calculator_rules(item, slot)
    found += _scenario_rules(item, slot)
    return found


def _option_rules(item: dict[str, Any], slot: dict[str, Any]) -> list[Violation]:
    where = item["id"]
    found: list[Violation] = []
    options = item["options"]
    texts = [options[letter].strip() for letter in OPTION_ID_ORDER]
    if len(set(texts)) != 4:
        found.append(Violation("item options", where, "a repeated option", "four distinct options"))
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
    if spec["id"] != item["id"]:
        found.append(
            Violation("item figure", where, f"spec id {spec['id']}", f"spec id {item['id']}")
        )
    found += [
        Violation("item figure", f"{where} {svg_path.name}", line, "a figure drawn to its spec")
        for line in bc_figures.check_files(spec_path, svg_path)
    ]
    if spec["kind"] == "slope-field" and figure["long_description"] != (
        bc_figures.describe_slope_field(spec)
    ):
        found.append(
            Violation(
                "item figure",
                f"{where} long_description",
                "text that differs from the field",
                "the text `bc_figures.describe_slope_field` generates from the spec",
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


def check_form(form: Form, items: dict[str, dict[str, Any]], base: Path) -> list[Violation]:
    """Every rule over the item records of a form, including `conform` and `keys` over the
    projection derived from them."""
    slots = {slot["id"]: slot for slot in form["slots"]}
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
        found += check_item(item, slots.get(item["id"]), base)
    found += scenario_rules(list(items.values()))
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
    return {item_id: item_hash(item, base) for item_id, item in sorted(items.items())}


# -- projection and the v2 package source -----------------------------------------------------


def projection(form: Form, items: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """The `bc-projection` of the drafted items, read from the records (not from the blueprint)."""
    rows = []
    for item in sorted(items.values(), key=lambda i: i["slot"]["number"]):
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
                "options": [{"id": letter, "text": item["options"][letter]} for letter in "ABCD"],
            }
        )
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


def plan_source(form: Form, items: dict[str, dict[str, Any]], base: Path, out: Path) -> Path:
    """Write the schema-v2 authoring directory of the drafted items and return it.

    The v2 vocabulary has no figure block yet, so a figure is carried as a paragraph holding its
    alt text, and its SVG is copied to `figures/` beside `plan.json` where a figure block will
    point when one exists. Only the modules that hold a drafted item are written.
    """
    out.mkdir(parents=True, exist_ok=True)
    (out / "keys").mkdir(exist_ok=True)
    modules = []
    for module in K.MCQ_MODULES:
        chosen = sorted(
            (i for i in items.values() if i["slot"]["module"] == module),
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
                    stem.append({"type": "paragraph", "text": "Figure. " + item["figure"]["alt"]})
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
    plan = {
        "schema_version": 2,
        "program": K.PROGRAM,
        "edition": K.EDITION,
        "form": form["form"],
        "profile": "calculus-bc/1",
        "title": f"Calculus BC practice form {form['form'][3:]} (drafted items only)",
        "slots": [{"type": "module", "module": m["id"]} for m in modules],
        "modules": modules,
    }
    (out / "plan.json").write_text(
        json.dumps(plan, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return out
