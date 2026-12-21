"""Source records of Calculus BC free-response questions: check, hash, project and package them.

A free-response question is one YAML record `items/calculus-bc/<form>/<frq id>.yaml` (schema
`bc-frq`) that extends the multiple-choice record of `bc_items`: the same stem blocks, figure,
params, bindings and calculator path, carried once for the question (the shared stem and figure) and
once for each lettered part (the part's own stem), plus the parts' answers, worked solutions,
rubric criteria and response space. Everything else is derived from it, as for a multiple-choice
item:

* `check_frq` judges the record against its free-response plan in the frozen blueprint, the
  notation, the calculator syntax and the figure (it reuses the multiple-choice rules, one scope at
  a time);
* `part_hash` gives the content hash of each part, which the ledger rows (one per part) carry;
* `projection_row` gives the free-response item of the `bc-projection` that `bc conform` and
  `bc keys` read;
* `plan_modules` writes the schema-v2 `paper` items with `parts` (ADR 0006) and the answers records
  whose `scoring.criteria` are the rubric (`apcy compile-plan` compiles them).

The conventions and their reasons are in docs/drafting/calculus-bc-authoring.md, "Free response".
"""

from __future__ import annotations

import hashlib
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any

from apcy import bc_blueprint_constants as K
from apcy import bc_items as bi
from apcy.package import canonical_json
from apcy.rulelib import Violation
from apcy.yamlio import LoadError, load_yaml

QUESTION_FIELDS = (
    "number",
    "module",
    "scope",
    "theme",
    "archetype",
    "setting",
    "representations",
    "figure",
    "practice_points",
)
PART_FIELDS = ("strand", "answer_form", "check", "method_named", "seconds")
# One booklet page holds about 25 handwritten lines (ADR 0006: one page for each part). A worked
# solution whose blocks are one to two lines each fits in 12 blocks of at most 1500 characters.
SOLUTION_BLOCKS_PER_PAGE = 12
SOLUTION_CHARS_PER_PAGE = 1500
EXAMPLE_PREFIX = {"earning": "Earned", "not_earning": "Not earned"}
PART_REFERENCE = re.compile(
    r"\b(?:parts?\s*\(?[a-d]\)?|previous part|earlier part|preceding part|"
    r"your (?:answer|value|result)s? (?:to|from|in) (?:part|question|\(?[a-d]\)(?!\w)))",
    re.IGNORECASE,
)
OTHER_QUESTION = re.compile(
    r"\b(?:question\s*(?:\d|one|two|three|four|five|six)\b|bc-\d-frq|bc-\d-mcq)", re.IGNORECASE
)
DECIMAL_3 = re.compile(r"^-?\d+\.\d{3}$")


def is_frq(item: dict[str, Any]) -> bool:
    return "parts" in item


def strand_unit(strand: str) -> int:
    return int(strand.split("-", 1)[0][1:])


# -- scopes: the shared stem and each part's stem are checked like a multiple-choice stem ----


def shared_scope(item: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": item["id"],
        "stem": item["stem"],
        "bindings": item["bindings"],
        "options": {},
        "solution": [],
    }


def part_scope(item: dict[str, Any], part: dict[str, Any]) -> dict[str, Any]:
    scope: dict[str, Any] = {
        "id": f"{item['id']}/{part['part']}",
        "stem": part["stem"],
        "bindings": part.get("bindings", []),
        "task": part["task"],
        "options": {},
        "solution": part["solution"],
    }
    if "calculator_path" in part:
        scope["calculator_path"] = part["calculator_path"]
    return scope


def question_params(item: dict[str, Any]) -> dict[str, Fraction]:
    return {name: Fraction(str(value)) for name, value in item["params"].items()}


def part_params(part: dict[str, Any]) -> dict[str, Fraction]:
    return {name: Fraction(str(value)) for name, value in part.get("params", {}).items()}


def visible_params(item: dict[str, Any], part: dict[str, Any]) -> dict[str, Fraction]:
    """The params a part's stem may write: the question's and its own."""
    return {**question_params(item), **part_params(part)}


def all_params(item: dict[str, Any]) -> dict[str, Fraction]:
    values = question_params(item)
    for part in item["parts"]:
        values.update(part_params(part))
    return values


# -- the plan echo -------------------------------------------------------------------------------


def _echo_rules(item: dict[str, Any], plan: dict[str, Any]) -> list[Violation]:
    where = item["id"]
    found: list[Violation] = []
    echo = item["slot"]
    for name in QUESTION_FIELDS:
        if echo[name] != plan[name]:
            found.append(Violation(f"item slot ({name})", where, str(echo[name]), str(plan[name])))
    have = [p["part"] for p in item["parts"]]
    want = [p["part"] for p in plan["parts"]]
    if have != want:
        found.append(Violation("item slot (parts)", where, str(have), str(want)))
        return found
    for part, wanted in zip(item["parts"], plan["parts"], strict=True):
        at = f"{where}/{part['part']}"
        for name in PART_FIELDS:
            if part["slot"][name] != wanted[name]:
                found.append(
                    Violation(
                        f"item slot ({name})",
                        at,
                        str(part["slot"][name]),
                        str(wanted[name]),
                        "slot",
                    )
                )
        for name in ("class", "ops", "features"):
            default: Any = None if name == "class" else []
            have_value = part["slot"]["calculator"].get(name, default)
            want_value = wanted["calculator"].get(name, default)
            if have_value != want_value:
                found.append(
                    Violation(
                        f"item slot (calculator {name})", at, str(have_value), str(want_value)
                    )
                )
        tag_unit = strand_unit(wanted["strand"])
        groups = list(dict.fromkeys(p["skill_group"] for p in wanted["points"]))
        if part["tags"]["unit"] != tag_unit:
            found.append(
                Violation("frq tags", at, f"unit {part['tags']['unit']}", f"unit {tag_unit}")
            )
        if part["tags"]["skill_groups"] != groups:
            found.append(
                Violation("frq tags", at, str(part["tags"]["skill_groups"]), f"skills {groups}")
            )
        have_points = [(c["id"], c["skill_group"], c["kind"]) for c in part["rubric"]]
        want_points = [(p["id"], p["skill_group"], p["kind"]) for p in wanted["points"]]
        if have_points != want_points:
            found.append(
                Violation(
                    "frq rubric",
                    at,
                    f"criteria {have_points}",
                    f"one criterion for each blueprint point {want_points}",
                    "ids, skill groups and kinds equal the plan",
                )
            )
    return found


# -- numbers, bindings, tasks --------------------------------------------------------------------


def _scope_numbers(
    scope: dict[str, Any],
    visible: dict[str, Fraction],
    figure: dict[str, str] | None,
) -> list[Violation]:
    """Every number of the scope's stem (and the figure's mathematics) is a visible param, and the
    bindings give each its role (the multiple-choice rules, `item params` and `item binding`)."""
    where = scope["id"]
    wanted = {abs(v) for v in visible.values()}
    in_stem = bi.numeric_tokens(bi.stem_texts(scope))
    in_figure = bi.numeric_tokens(list(figure.values())) if figure else set()
    found: list[Violation] = []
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
    for problem in bi.binding_problems(scope, visible, figure):
        if problem.measured == "a param no binding uses":
            continue  # judged once for the whole question (`_param_use`)
        found.append(problem)
    return found


def _param_use(item: dict[str, Any]) -> list[Violation]:
    """Each param has a place: it is written in the stem or figure of its own scope and used by a
    binding of the question or of a part. A name belongs to one scope only."""
    found: list[Violation] = []
    where = item["id"]
    names: dict[str, str] = {}
    for scope, params in [("the question", question_params(item))] + [
        (f"part {p['part']}", part_params(p)) for p in item["parts"]
    ]:
        for name in params:
            if name in names:
                found.append(
                    Violation(
                        "item params",
                        f"{where} {name}",
                        f"a param of {names[name]} and of {scope}",
                        "a name used by one scope only",
                    )
                )
            names[name] = scope
    used: set[str] = set()
    texts = [b["text"] for b in item["bindings"]]
    for part in item["parts"]:
        texts += [b["text"] for b in part.get("bindings", [])]
    for text in texts:
        used.update(bi.PLACEHOLDER.findall(text))
    for name in sorted(set(names) - used):
        found.append(
            Violation("item binding", f"{where} {name}", "a param no binding uses", "a binding")
        )
    return found


def _figure_map(item: dict[str, Any], base: Path) -> dict[str, str] | None:
    if "figure" not in item:
        return None
    try:
        return bi.figure_input_map(load_yaml(base / item["figure"]["spec"]))
    except (LoadError, KeyError, TypeError):
        return None  # the figure rules report an unreadable spec


def param_problems(item: dict[str, Any], base: Path) -> list[Violation]:
    """The numeric inputs of a free-response question are its params and its parts' params and
    nothing else (decision D3, #336, applied to each scope: the shared stem with the figure, then
    each part's stem). Part bindings address the part's own stem; the figure and the shared stem
    are bound by the question's bindings."""
    found: list[Violation] = []
    try:
        shared = question_params(item)
        parts = {p["part"]: part_params(p) for p in item["parts"]}
    except (ValueError, ZeroDivisionError):
        return [Violation("item params", item["id"], "a param that is not a number", "numbers")]
    figure = _figure_map(item, base)
    found += _scope_numbers(shared_scope(item), shared, figure)
    for part in item["parts"]:
        scope = part_scope(item, part)
        visible = {**shared, **parts[part["part"]]}
        found += _scope_numbers(scope, visible, None)
        found += bi.task_problems(scope)
    for params, scope in [(shared, shared_scope(item))] + [
        (parts[p["part"]], part_scope(item, p)) for p in item["parts"]
    ]:
        written = bi.numeric_tokens(bi.stem_texts(scope))
        if scope["id"] == item["id"] and figure:
            written |= bi.numeric_tokens(list(figure.values()))
        for name, value in sorted(params.items()):
            if abs(value) not in written:
                found.append(
                    Violation(
                        "item params",
                        f"{scope['id']} {name}",
                        f"{float(value):g} is written in neither the stem nor the figure",
                        "a param that the stem or the figure of its scope writes",
                    )
                )
    return found + _param_use(item)


# -- text rules ----------------------------------------------------------------------------------


def rubric_strings(item: dict[str, Any]) -> list[tuple[str, str]]:
    """The content strings of a question that no scope holds, with their paths: the answers,
    method summaries, rubric criteria with their examples and the response-space note. Stems and
    worked solutions are checked through their scopes."""
    found: list[tuple[str, str]] = []
    for i, part in enumerate(item["parts"]):
        at = f"parts[{i}]."
        found.append((at + "answer.text", part["answer"]["text"]))
        for k, method in enumerate(part["methods"]):
            found.append((f"{at}methods[{k}].summary", method["summary"]))
        for k, crit in enumerate(part["rubric"]):
            base = f"{at}rubric[{k}]."
            for name in ("earns", "not_earned", "setup", "units"):
                if name in crit:
                    found.append((base + name, crit[name]))
            for kind, example in crit["examples"].items():
                found.append((f"{base}examples.{kind}.response", example["response"]))
                found.append((f"{base}examples.{kind}.verdict", example["verdict"]))
        found.append((at + "space.fits", part["space"]["fits"]))
    return found


def _text_rules(item: dict[str, Any]) -> list[Violation]:
    found: list[Violation] = []
    where = item["id"]
    scopes = [shared_scope(item)] + [part_scope(item, p) for p in item["parts"]]
    for scope in scopes:
        found += bi._notation_rules(scope)  # noqa: SLF001 - one rule set for both record kinds
        found += bi._table_rules(scope)  # noqa: SLF001
        found += bi._minus_rules(scope)  # noqa: SLF001
    for path, text in rubric_strings(item):
        for problem in bi.math_problems(text):
            found.append(Violation("item math", f"{where} {path}", problem, "ADR 0005 notation"))
        outside = bi.FORMULA_SPAN.sub(" ", text)
        if bi.BARE_MINUS.search(outside):
            found.append(
                Violation(
                    "item minus",
                    f"{where} {path}",
                    "an ASCII hyphen before a digit outside a formula",
                    "a minus sign written with U+2212 or inside \\( \\)",
                )
            )
    return found


def _independence_rules(item: dict[str, Any]) -> list[Violation]:
    """A part never needs an earlier part, and a question never needs another question (the
    modules stand alone: nothing in frq-b relies on frq-a and nothing in frq-a on frq-b)."""
    found: list[Violation] = []
    for scope in [shared_scope(item)] + [part_scope(item, p) for p in item["parts"]]:
        for _, text in bi.stem_units(scope):
            if PART_REFERENCE.search(text):
                found.append(
                    Violation(
                        "frq part dependence",
                        scope["id"],
                        f"a reference to another part: {text[:50]!r}",
                        "a stem that stands alone: restate what a part needs",
                    )
                )
            if OTHER_QUESTION.search(text):
                found.append(
                    Violation(
                        "frq question dependence",
                        scope["id"],
                        f"a reference to another question: {text[:50]!r}",
                        "no question refers to another",
                    )
                )
    return found


# -- rubric --------------------------------------------------------------------------------------


def _rubric_rules(
    item: dict[str, Any], part: dict[str, Any], plan: dict[str, Any]
) -> list[Violation]:
    where = f"{item['id']}/{part['part']}"
    found: list[Violation] = []
    names = [m["name"] for m in part["methods"]]
    if len(set(names)) != len(names):
        found.append(Violation("frq rubric", where, "a repeated method name", "distinct methods"))
    credited: set[str] = set()
    ids = [c["id"] for c in part["rubric"]]
    by_id = {c["id"]: c for c in part["rubric"]}
    decimal = plan["answer_form"] == K.DECIMAL_FORM
    uses_setup = bool(set(plan["calculator"]["ops"]) & set(K.FRQ_SETUP_OPS))
    for position, crit in enumerate(part["rubric"]):
        at = f"{where} point {crit['id']}"
        unknown = [m for m in crit["methods"] if m not in names]
        if unknown:
            found.append(
                Violation("frq rubric", at, f"methods {unknown}", f"methods of the part: {names}")
            )
        credited.update(crit["methods"])
        for kind, prefix in EXAMPLE_PREFIX.items():
            verdict = crit["examples"][kind]["verdict"]
            if not verdict.startswith(prefix + ":"):
                found.append(
                    Violation(
                        "frq example",
                        f"{at} {kind}",
                        f"verdict {verdict[:40]!r}",
                        f"a one-line verdict that begins {prefix!r} and a colon",
                        "each criterion is judged Earned or Not earned",
                    )
                )
        responses = [e["response"].strip() for e in crit["examples"].values()]
        if responses[0] == responses[1]:
            found.append(
                Violation(
                    "frq example",
                    at,
                    "the same response twice",
                    "an earning and a non-earning response",
                )
            )
        if crit["kind"] == "setup" and "setup" not in crit:
            found.append(
                Violation(
                    "frq rubric", at, "no `setup`", "the setup a setup point requires, in words"
                )
            )
        if crit["kind"] == "units" and "units" not in crit:
            found.append(
                Violation("frq rubric", at, "no `units`", "the units a units point requires")
            )
        wants_rounding = decimal and crit["kind"] == "answer"
        if wants_rounding != ("rounding" in crit):
            found.append(
                Violation(
                    "frq rubric",
                    at,
                    "`rounding` is absent" if wants_rounding else "`rounding` is present",
                    "`rounding` on the answer point of a decimal-3 part and nowhere else",
                    "BC-A4: three places, rounded or truncated accepted; premature rounding noted",
                )
            )
        if wants_rounding and "rounding" in crit:
            accepted = crit["rounding"]["accepted"]
            if part["answer"].get("value") != accepted[0]:
                found.append(
                    Violation(
                        "frq rubric",
                        at,
                        f"accepted {accepted}",
                        f"the answer's value {part['answer'].get('value')!r} first",
                    )
                )
            premature = crit["rounding"]["premature"]
            if premature in accepted:
                found.append(
                    Violation(
                        "frq rubric",
                        at,
                        f"premature {premature} is accepted",
                        "a value not accepted",
                    )
                )
            texts = {kind: e["response"].replace("−", "-") for kind, e in crit["examples"].items()}
            if not any(a in texts["earning"] for a in accepted):
                found.append(
                    Violation(
                        "frq example",
                        f"{at} earning",
                        "no accepted value in the earning response",
                        f"one of {accepted}",
                    )
                )
            if any(a in texts["not_earning"] for a in accepted):
                found.append(
                    Violation(
                        "frq example",
                        f"{at} not_earning",
                        "an accepted value in the non-earning response",
                        "a response that does not state an accepted value",
                    )
                )
        dep = crit.get("depends")
        if dep is not None:
            if dep["on"] not in ids[:position]:
                found.append(
                    Violation(
                        "frq depends",
                        at,
                        f"depends on {dep['on']}",
                        f"an earlier point of the part: {ids[:position]}",
                        "no part depends on another part",
                    )
                )
            elif (
                dep["rule"] == "requires"
                and by_id[dep["on"]].get("depends", {}).get("rule") == "requires"
            ):
                found.append(
                    Violation(
                        "frq depends",
                        at,
                        f"requires {dep['on']}, which itself requires another point",
                        "a requirement one link long",
                    )
                )
    if uses_setup:
        setups = [c["id"] for c in part["rubric"] if c["kind"] == "setup"]
        for crit in part["rubric"]:
            if crit["kind"] != "answer":
                continue
            dep = crit.get("depends") or {}
            if dep.get("rule") != "requires" or dep.get("on") not in setups:
                found.append(
                    Violation(
                        "frq depends",
                        f"{where} point {crit['id']}",
                        "an answer point that does not require the setup point",
                        "a written answer from a calculator shows the setup and the value",
                        "bc-tech.md:34-37: the answer point requires the setup point",
                    )
                )
    for name in sorted(set(names) - credited):
        found.append(
            Violation("frq rubric", where, f"method {name} earns no point", "every method credited")
        )
    return found


def _answer_rules(
    item: dict[str, Any], part: dict[str, Any], plan: dict[str, Any]
) -> list[Violation]:
    where = f"{item['id']}/{part['part']}"
    answer = part["answer"]
    form, check = plan["answer_form"], plan["check"]
    found: list[Violation] = []
    needs_value = check in ("numeric", "exact") and form != "interval"
    answer_points = [c["id"] for c in part["rubric"] if c["kind"] == "answer"]
    if "value" in answer and "values" in answer:
        found.append(Violation("frq answer", where, "`value` and `values`", "one of them"))
    elif "values" in answer:
        if sorted(answer["values"]) != sorted(answer_points):
            found.append(
                Violation(
                    "frq answer",
                    where,
                    f"values for {sorted(answer['values'])}",
                    f"one value for each answer point: {answer_points}",
                )
            )
    elif needs_value and "value" not in answer:
        found.append(
            Violation("frq answer", where, "no `value`", f"a value for a {check} {form} part")
        )
    if form == "interval":
        if "interval" not in answer:
            found.append(Violation("frq answer", where, "no `interval`", "the two end points"))
        elif Fraction(answer["interval"][0]) >= Fraction(answer["interval"][1]):
            found.append(
                Violation("frq answer", where, str(answer["interval"]), "end points in order")
            )
    if form == K.DECIMAL_FORM and "value" in answer and not DECIMAL_3.fullmatch(answer["value"]):
        found.append(
            Violation("frq answer", where, answer["value"], "a number with 3 decimal places")
        )
    if check == "editorial" and ("value" in answer or "values" in answer or "interval" in answer):
        found.append(Violation("frq answer", where, "a machine value", "none: an editorial answer"))
    space = part["space"]
    blocks = part["solution"]
    chars = sum(len(b.get("text", b.get("tex", ""))) for b in blocks)
    if len(blocks) > SOLUTION_BLOCKS_PER_PAGE or chars > SOLUTION_CHARS_PER_PAGE:
        found.append(
            Violation(
                "frq space",
                where,
                f"{len(blocks)} blocks, {chars} characters for {space['pages']} page",
                f"at most {SOLUTION_BLOCKS_PER_PAGE} blocks and "
                f"{SOLUTION_CHARS_PER_PAGE} characters",
                "ADR 0006: one page for each part; the worked solution must fit it",
            )
        )
    return found


# -- the question --------------------------------------------------------------------------------


def check_frq(item: dict[str, Any], plan: dict[str, Any] | None, base: Path) -> list[Violation]:
    """The rules of one free-response question against its plan (None: the id names no plan)."""
    where = item["id"]
    if plan is None:
        return [Violation("item slot", where, "no slot", "a free-response id of the form")]
    found = _echo_rules(item, plan)
    if [p["part"] for p in item["parts"]] != [p["part"] for p in plan["parts"]]:
        return found
    found += bi._figure_rules(item, plan, base)  # noqa: SLF001
    for part in item["parts"]:
        if any(block["type"] == "figure" for block in part["stem"]):
            found.append(
                Violation(
                    "item figure",
                    f"{where}/{part['part']}",
                    "a figure marker",
                    "the shared stem only",
                )
            )
    found += param_problems(item, base)
    found += _text_rules(item)
    found += _independence_rules(item)
    has = "scenario" in item
    if plan["setting"] == "applied" and not has:
        found.append(Violation("item scenario", where, "no scenario", "a setting and its objects"))
    if plan["setting"] == "none" and has:
        found.append(
            Violation("item scenario", where, "a scenario", "none for a context-free question")
        )
    for part, wanted in zip(item["parts"], plan["parts"], strict=True):
        scope = part_scope(item, part)
        found += bi._calculator_rules(scope, {"calculator": wanted["calculator"]})  # noqa: SLF001
        found += _rubric_rules(item, part, wanted)
        found += _answer_rules(item, part, wanted)
    return found


def skeleton_units(items: list[dict[str, Any]]) -> list[dict[str, str]]:
    """The skeleton of every multiple-choice item and every free-response part, by id."""
    units: list[dict[str, str]] = []
    for item in items:
        if is_frq(item):
            units += [
                {"id": f"{item['id']}/{p['part']}", "skeleton": p["skeleton"]}
                for p in item["parts"]
            ]
        else:
            units.append({"id": item["id"], "skeleton": item["skeleton"]})
    return units


# -- hashing -------------------------------------------------------------------------------------


def part_hash(item: dict[str, Any], part: dict[str, Any], base: Path) -> str:
    """SHA-256 of the canonical JSON of what a student reads and what the part's key and rubric
    rest on: the shared stem and the figure (SVG digest, alt text, long description), the part's
    stem, answer, worked solution, methods, calculator path and rubric (the criteria with their
    examples). The slot echo, the tags, the response space, the skeleton, the params and bindings
    and the scenario are annotations and leave the hash alone."""
    figure = item.get("figure")
    content = {
        "stem": item["stem"],
        "figure": None
        if figure is None
        else {
            "svg_sha256": bi.figure_bytes_sha256(item, base),
            "alt": figure["alt"],
            "long_description": figure["long_description"],
        },
        "part": part["part"],
        "part_stem": part["stem"],
        "answer": part["answer"],
        "solution": {
            "blocks": part["solution"],
            "methods": part["methods"],
            "calculator_path": part.get("calculator_path"),
        },
        "rubric": part["rubric"],
    }
    return hashlib.sha256(canonical_json(content)).hexdigest()


def hashes(item: dict[str, Any], base: Path) -> dict[str, str]:
    return {f"{item['id']}/{p['part']}": part_hash(item, p, base) for p in item["parts"]}


# -- projection ----------------------------------------------------------------------------------


def projection_row(item: dict[str, Any]) -> dict[str, Any]:
    """The free-response item of the `bc-projection`, read from the record's own echo (never from
    the blueprint): the planning fields, then each part with its calculator, answer form, check,
    seconds, reference answer and points (id, skill group, kind)."""
    slot = item["slot"]
    parts = []
    for part in item["parts"]:
        calc = part["slot"]["calculator"]
        calculator = {"class": calc["class"], "ops": list(calc["ops"])}
        if "features" in calc:
            calculator["features"] = list(calc["features"])
        parts.append(
            {
                "part": part["part"],
                "strand": part["slot"]["strand"],
                "calculator": calculator,
                "answer_form": part["slot"]["answer_form"],
                "check": part["slot"]["check"],
                "method_named": part["slot"]["method_named"],
                "seconds": part["slot"]["seconds"],
                "reference": part["answer"]["text"],
                "points": [
                    {"id": c["id"], "skill_group": c["skill_group"], "kind": c["kind"]}
                    for c in part["rubric"]
                ],
            }
        )
    return {
        "id": item["id"],
        "number": slot["number"],
        "module": slot["module"],
        "scope": slot["scope"],
        "theme": slot["theme"],
        "archetype": slot["archetype"],
        "setting": slot["setting"],
        "representations": list(slot["representations"]),
        "figure": slot["figure"],
        "practice_points": list(slot["practice_points"]),
        "parts": parts,
    }


# -- the v2 package source -----------------------------------------------------------------------


def criterion_text(crit: dict[str, Any]) -> str:
    """The text of a rubric criterion in the answers record: what earns the point, what does not,
    and the setup, units, rounding and dependency the point carries. The examples stay in the
    source record until the package has a field for them (#362)."""
    text = [crit["earns"].rstrip()]
    text.append("Not earned: " + crit["not_earned"].rstrip())
    if "setup" in crit:
        text.append("Setup: " + crit["setup"].rstrip())
    if "units" in crit:
        text.append(f"Units: {crit['units']}.")
    if "rounding" in crit:
        accepted = " or ".join(crit["rounding"]["accepted"])
        line = (
            f"Accepted: {accepted}, or a longer decimal that agrees with it in those three places."
        )
        premature = crit["rounding"]["premature"]
        if premature is not None:
            line += (
                f" Rounding intermediate values to three places gives {premature}, "
                "which is not earned."
            )
        text.append(line)
    dep = crit.get("depends")
    if dep is not None:
        if dep["rule"] == "requires":
            text.append(f"Point {dep['on']} must be earned.")
        else:
            text.append(
                f"Judged against the student's own work for point {dep['on']}, "
                "even if that work is wrong."
            )
    return " ".join(text)


def rationale_text(item: dict[str, Any]) -> str:
    parts = []
    for part in item["parts"]:
        parts.append(f"({part['part']})\n{bi.solution_text({'solution': part['solution']})}")
    return "\n\n".join(parts)


def plan_item(item: dict[str, Any]) -> dict[str, Any]:
    stem = []
    for block in item["stem"]:
        if block["type"] == "figure":
            stem.append({"type": "paragraph", "text": "Figure. " + item["figure"]["alt"]})
        else:
            stem.append(dict(block))
    return {
        "id": item["id"],
        "kind": "paper",
        "number": item["slot"]["number"],
        "stem": stem,
        "options": [],
        "response": "paper",
        "parts": [{"part": p["part"], "stem": [dict(b) for b in p["stem"]]} for p in item["parts"]],
    }


def plan_key(item: dict[str, Any]) -> dict[str, Any]:
    criteria = [
        {"id": c["id"], "text": criterion_text(c), "points": 1}
        for part in item["parts"]
        for c in part["rubric"]
    ]
    return {
        "rationale": rationale_text(item),
        "scoring": {"points": sum(c["points"] for c in criteria), "criteria": criteria},
    }


def plan_module(
    module: str, chosen: list[dict[str, Any]], base: Path, out: Path
) -> dict[str, Any] | None:
    """The schema-v2 module record of the drafted free-response questions of `module` (None when
    there are none); writes `keys/<module>.json` and the figure files beside `plan.json`."""
    if not chosen:
        return None
    keys: dict[str, Any] = {}
    entries = []
    for item in chosen:
        entries.append(plan_item(item))
        keys[item["id"]] = plan_key(item)
        if "figure" in item:
            target = out / item["figure"]["svg"]
            target.parent.mkdir(exist_ok=True)
            target.write_bytes((base / item["figure"]["svg"]).read_bytes())
    spec = K.MODULES[module]
    directions = [
        "Write the answer to each part by hand in the response booklet, on the page for that "
        "question and part."
    ]
    if spec["calculator"] == "graphing":
        directions.append("A graphing calculator is available for this part.")
    (out / "keys" / f"{module}.json").write_text(
        json.dumps(keys, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return {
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
