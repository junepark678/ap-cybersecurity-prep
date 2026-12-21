"""Validation and deterministic compilation for schema-v2 exam plans."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import sys
import tempfile
import unicodedata
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Any, Iterator

from jsonschema.exceptions import ValidationError

from apcy import svg_safe
from apcy.mathtex import MathProblem, check_math_text, check_tex
from apcy.package import sha256_hex
from apcy.schemas import validator
from apcy.yamlio import LoadError, load_json, load_json_text, load_yaml

ROOT = Path(__file__).resolve().parents[2]
ASSET_KINDS = ("questions", "answers", "route-keys")
SCRIPT_PREFIX = "(function(r){r["
SCRIPT_SUFFIX = ");})(self.APCY_DATA=self.APCY_DATA||{});\n"
# One accepted value of a numeric key (#372): an optional leading minus, then a fraction of whole
# numbers, a decimal with a digit after the point, or a whole number, in ASCII digits. The app's
# grader reads the same grammar (`app/src/contracts/numeric-entry.ts`); its whole part must fit
# the five-character entry limit.
NUMERIC_KEY = re.compile(r"-?(?:[0-9]+/[0-9]+|[0-9]*\.[0-9]+|[0-9]+)")
NUMERIC_ENTRY_LIMIT = 5
NUMERIC_KEY_BOUND = 10**NUMERIC_ENTRY_LIMIT
SUMMARY_FIELDS = ("id", "kind", "pretest", "subject", "domain", "skill")
# Block lists an item shows: the stem, and an optional passage beside it (#373).
BLOCK_FIELDS = ("stem", "passage")
# The plain-text fields of a figure block (ADR 0008 section 1): the long description alone may
# hold paragraphs, split by a line feed. A math delimiter is refused in all of them.
FIGURE_TEXTS = ("alt", "long_description", "caption")
MATH_DELIMITER = re.compile(r"\\[()\[\]]")
# Example responses and verdicts use the same whitespace as String.trim() in the loader.
EXAMPLE_WHITESPACE = (
    "\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a"
    "\u2028\u2029\u202f\u205f\u3000\ufeff"
)

Diagnostic = tuple[str, str, str]


def numeric_key_value(text: str) -> Fraction | None:
    """The exact value of one accepted numeric key, or None when it is not a key numeral."""
    if not NUMERIC_KEY.fullmatch(text):
        return None
    # Decimal reads digit strings of any length exactly; int() would refuse very long ones.
    numerator, _, denominator = text.partition("/")
    bottom = Fraction(Decimal(denominator or "1"))
    return None if bottom == 0 else Fraction(Decimal(numerator)) / bottom


def enterable_numeric_key(text: str) -> bool:
    """A key value some entry can earn: an exact numeral whose whole part fits in five digits."""
    value = numeric_key_value(text)
    return value is not None and abs(value) < NUMERIC_KEY_BOUND


def _matches_numeric_value(entry: Fraction, leading_zero: bool | None, key: Fraction) -> bool:
    if entry == key:
        return True
    whole = abs(key.numerator) // key.denominator
    if whole >= NUMERIC_KEY_BOUND:
        return False
    whole_digits = len(str(whole)) if whole else 0
    max_places = max(0, NUMERIC_ENTRY_LIMIT - whole_digits - 1)
    # A reduced fraction fits exactly as a decimal if it terminates within the available places.
    if 10**max_places % key.denominator == 0:
        return False

    # Below one, a decimal with a leading zero has one less place than a bare decimal.
    # Integer and fraction entries can match either approximation.
    if whole or leading_zero is False:
        places = (max_places,)
    elif leading_zero is True:
        places = (max_places - 1,)
    else:
        places = (max_places, max_places - 1)
    for digits in places:
        scale = 10**digits
        cut, remainder = divmod(abs(key.numerator) * scale, key.denominator)
        rounded = cut + (2 * remainder >= key.denominator)
        scaled_entry = entry * (-scale if key < 0 else scale)
        if scaled_entry in (cut, rounded):
            return True
    return False


def numeric_entry_matches(text: str, keys: list[str]) -> bool:
    """Match a strict SAT entry as graded by app/src/contracts/numeric-entry.ts."""
    if len(text) > NUMERIC_ENTRY_LIMIT + text.startswith("-"):
        return False
    entry = numeric_key_value(text)
    if entry is None:
        return False
    whole, point, _ = text.removeprefix("-").partition(".")
    leading_zero = bool(whole) if point and not whole.strip("0") else None
    return any(
        (key := numeric_key_value(text_key)) is not None
        and _matches_numeric_value(entry, leading_zero, key)
        for text_key in keys
    )


def _shape(name: str, value: Any) -> list[Diagnostic]:
    schema = validator(name)

    def locate(error: ValidationError) -> Iterator[Diagnostic]:
        if error.validator == "anyOf":
            matching = [
                index
                for index, branch in enumerate(error.validator_value)
                if isinstance(branch.get("type"), str)
                and schema.is_type(error.instance, branch["type"])
            ]
            if len(matching) == 1:
                for child in error.context:
                    if child.schema_path[0] == matching[0]:
                        yield from locate(child)
                return
        # For discriminated unions, report the selected branch's field errors.
        if error.validator == "oneOf" and isinstance(error.instance, dict):
            for index, branch in enumerate(error.validator_value):
                tag = branch.get("properties", {}).get("type", {})
                if "type" in error.instance and (
                    ("const" in tag and error.instance["type"] == tag["const"])
                    or error.instance["type"] in tag.get("enum", ())
                ):
                    for child in error.context:
                        if child.schema_path[0] == index:
                            yield from locate(child)
                    return
            if isinstance(error.instance.get("type"), str):
                yield "schema.invalid", _pointer([*error.absolute_path, "type"]), error.message
                return
        if error.validator == "additionalProperties" and not error.schema.get("patternProperties"):
            for key in error.instance.keys() - error.schema.get("properties", {}).keys():
                yield "schema.invalid", _pointer([*error.absolute_path, key]), "unexpected property"
            return
        yield "schema.invalid", _pointer(error.absolute_path), error.message

    return sorted(diagnostic for error in schema.iter_errors(value) for diagnostic in locate(error))


def _pointer(parts: Any) -> str:
    return "$" + "".join(f"/{str(part).replace('~', '~0').replace('/', '~1')}" for part in parts)


def _safe_text(value: str) -> str:
    return value.encode("utf-8", errors="backslashreplace").decode("utf-8")


def _safe_diagnostics(errors: list[Diagnostic]) -> list[Diagnostic]:
    return [tuple(_safe_text(part) for part in error) for error in errors]


def _collect(value: Any, errors: list[Diagnostic], root: str = "$") -> list[Diagnostic]:
    unicode_errors = _unicode_errors(value, root)
    malformed = {path for _, path, _ in unicode_errors}

    def inside_malformed(path: str) -> bool:
        while path:
            if path in malformed:
                return True
            path = path.rpartition("/")[0]
        return False

    return sorted(
        set(unicode_errors + [error for error in errors if not inside_malformed(error[1])])
    )


def _unicode_errors(value: Any, path: str = "$") -> list[Diagnostic]:
    """Find strings that cannot be encoded as valid UTF-8, retaining their location."""
    errors = []
    if isinstance(value, str):
        try:
            value.encode("utf-8")
        except UnicodeEncodeError:
            errors.append(("unicode.invalid", path, "string contains an unpaired surrogate"))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            errors.extend(_unicode_errors(item, f"{path}/{index}"))
    elif isinstance(value, dict):
        for key, item in value.items():
            if isinstance(key, str):
                try:
                    key.encode("utf-8")
                except UnicodeEncodeError:
                    errors.append(
                        (
                            "unicode.invalid",
                            f"{path}/{str(key).replace('~', '~0').replace('/', '~1')}",
                            "field name contains an unpaired surrogate",
                        )
                    )
            escaped = str(key).replace("~", "~0").replace("/", "~1")
            errors.extend(_unicode_errors(item, f"{path}/{escaped}"))
    return errors


def _object(value: Any) -> dict:
    return value if isinstance(value, dict) else {}


def _array(value: Any) -> list:
    return value if isinstance(value, list) else []


def _text(value: Any) -> bool:
    return isinstance(value, str) and not _unicode_errors(value)


def _profile(plan: dict, errors: list[Diagnostic]) -> dict | None:
    name = plan.get("profile")
    if not isinstance(name, str) or not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*/[1-9][0-9]*$", name):
        return None
    path = (ROOT / "profiles" / name).with_suffix(".json")
    try:
        profile = load_json(path)
    except LoadError as error:
        errors.append(("profile.invalid", "$/profile", str(error)))
        return None
    checks = _shape("versioned-profile", profile)
    if isinstance(profile, dict) and "id" in profile and profile["id"] != name:
        checks.append(("profile.invalid", "$/id", f"profile ID disagrees with {name}"))
    if isinstance(profile, dict):
        checks.extend(_category_errors(profile.get("domains")))
        if name == "calculus-ab/1" and profile.get("calculus_strand_scope") != "ab":
            checks.append(
                ("profile.invalid", "$/calculus_strand_scope", "Calculus AB requires AB scope")
            )
    diagnostics = _collect(profile, checks)
    errors.extend(
        (code, "profile" + location[1:], message) for code, location, message in diagnostics
    )
    # Keep readable fields available for independent checks. The diagnostics
    # still prevent this profile from being compiled into a package.
    return _integer_values(profile) if isinstance(profile, dict) else None


def _category_errors(domains: Any) -> list[Diagnostic]:
    """Domain IDs, and skill IDs across every domain, name one category each (#373)."""
    errors: list[Diagnostic] = []
    seen: set[str] = set()
    skills: set[str] = set()
    for index, raw_domain in enumerate(_array(domains)):
        domain = _object(raw_domain)
        did = domain.get("id")
        if _text(did):
            if did in seen:
                errors.append(
                    ("profile.invalid", f"$/domains/{index}/id", "domain IDs must be unique")
                )
            seen.add(did)
        for number, raw_skill in enumerate(_array(domain.get("skills"))):
            sid = _object(raw_skill).get("id")
            if _text(sid):
                if sid in skills:
                    errors.append(
                        (
                            "profile.invalid",
                            f"$/domains/{index}/skills/{number}/id",
                            "skill IDs must be unique",
                        )
                    )
                skills.add(sid)
    return errors


def _categories(profile: dict) -> dict[str, set[str]] | None:
    """Each profile domain ID with its skill IDs, or None when the profile cannot say (#373).

    A readable profile without `domains` defines none, so any item domain is unknown to it.
    """
    if not profile:
        return None
    domains = profile.get("domains", [])
    if not isinstance(domains, list):
        return None
    return {
        domain["id"]: {
            skill["id"]
            for skill in _array(domain.get("skills"))
            if isinstance(skill, dict) and _text(skill.get("id"))
        }
        for domain in domains
        if isinstance(domain, dict) and _text(domain.get("id"))
    }


def _item_blocks(item: dict, item_path: str) -> Iterator[tuple[str, dict]]:
    """Each block an item shows, with its JSON pointer path: the stem, the passage beside it
    (#373), then each written part's stem (#360)."""
    lists = [(f"{item_path}/{field}", item.get(field)) for field in BLOCK_FIELDS]
    for index, part in enumerate(_array(item.get("parts"))):
        lists.append((f"{item_path}/parts/{index}/stem", _object(part).get("stem")))
    for list_path, blocks in lists:
        for index, raw_block in enumerate(_array(blocks)):
            yield f"{list_path}/{index}", _object(raw_block)


def _math_fields(item: dict, item_path: str) -> list[tuple[str, MathProblem | None]]:
    """Every formula-bearing string of an item with its diagnostic path (ADR 0005 section 3)."""
    found = []

    def text(path: str, value: Any) -> None:
        if isinstance(value, str):
            found.append((path, check_math_text(value)))

    for path, block in _item_blocks(item, item_path):
        kind = block.get("type")
        if kind == "paragraph":
            text(f"{path}/text", block.get("text"))
        elif kind in ("math-inline", "math-display") and isinstance(block.get("tex"), str):
            found.append((f"{path}/tex", check_tex(block["tex"])))
        elif kind == "table":
            for column, cell in enumerate(_array(block.get("columns"))):
                text(f"{path}/columns/{column}", cell)
            for row_index, row in enumerate(_array(block.get("rows"))):
                for column, cell in enumerate(_array(row)):
                    text(f"{path}/rows/{row_index}/{column}", cell)
        elif kind == "diagram":
            nodes = _array(_object(block.get("data")).get("nodes"))
            for node_index, node in enumerate(nodes):
                text(f"{path}/data/nodes/{node_index}/label", _object(node).get("label"))
    for index, option in enumerate(_array(item.get("options"))):
        text(f"{item_path}/options/{index}", option)
    return found


def _math_message(problem: MathProblem) -> str:
    return f"{problem.detail} at offset {problem.at}"


def _scorable(item: dict) -> bool:
    return item.get("kind") in ("choice", "numeric") and not item.get("pretest", False)


def _check_plan(plan: Any, *, pin_routes: bool = False) -> tuple[list[Diagnostic], dict | None]:
    errors = _shape("versioned-plan", plan)
    profile = _profile(_object(plan), errors)
    errors.extend(_validate_semantics(_object(plan), profile))
    rules = _object(profile).get("route_rules")
    if pin_routes and isinstance(rules, dict):
        errors.extend(_route_profile_errors(_object(plan), rules))
    return _collect(plan, errors), profile


def validate_plan(plan: Any) -> list[Diagnostic]:
    """Return stable (code, path, message) diagnostics; an empty list means valid."""
    errors, _ = _check_plan(plan)
    return _safe_diagnostics(errors)


def _route_sections_differ(first: dict, second: dict) -> bool:
    minutes = (first.get("minutes"), second.get("minutes"))
    if all(isinstance(value, (int, float)) and not isinstance(value, bool) for value in minutes):
        if minutes[0] != minutes[1]:
            return True
    first_items, second_items = first.get("items"), second.get("items")
    if isinstance(first_items, list) and isinstance(second_items, list):
        if len(first_items) != len(second_items):
            return True
    first_tools, second_tools = _object(first.get("tools")), _object(second.get("tools"))
    references = (first_tools.get("reference"), second_tools.get("reference"))
    if all(isinstance(value, bool) for value in references) and references[0] != references[1]:
        return True
    first_calc = _object(first_tools.get("calculator"))
    second_calc = _object(second_tools.get("calculator"))
    return any(
        _text(first_calc.get(field))
        and _text(second_calc.get(field))
        and first_calc[field] != second_calc[field]
        for field in ("mode", "onEnter")
    )


def _ab_strands() -> dict[str, int]:
    registry = load_yaml(ROOT / "blueprints/calculus-bc/strands.yaml")
    return {row["id"]: row["unit"] for row in registry["strands"] if row["scope"] == "ab"}


def _validate_semantics(plan: dict, profile: dict | None) -> list[Diagnostic]:
    errors: list[Diagnostic] = []

    def report(code: str, path: str, message: str) -> None:
        errors.append((code, path, message))

    profile = _object(profile)
    profile_id = profile.get("id")
    program = plan.get("program")
    for course in ("calculus-ab", "calculus-bc"):
        if (program == course) != (profile_id == f"{course}/1"):
            report(
                "profile.program",
                "$/program",
                f"{course}/1 must be paired with program {course}",
            )
            break
    max_items = profile.get("max_form_items")
    option_count = profile.get("option_count")
    subjects = profile.get("subjects")
    profile_policies = _object(profile.get("policies"))
    route_scorable = profile.get("route_scorable")
    categories = _categories(profile)
    allowed_strands = _ab_strands() if profile.get("calculus_strand_scope") == "ab" else None

    module_rows = _array(plan.get("modules"))
    modules = {}
    for index, module in enumerate(module_rows):
        mid = _object(module).get("id")
        if not _text(mid):
            continue
        if mid in modules:
            report("module.duplicate-id", f"$/modules/{index}/id", "module IDs must be unique")
        modules[mid] = (index, module)
    form = plan.get("form")
    if isinstance(form, str) and re.fullmatch(r"exam-[0-9]+", form):
        report("form.reserved", "$/form", "exam-N IDs are reserved for legacy packages")
    if (
        type(max_items) is int
        and max_items >= 1
        and sum(len(_array(_object(m).get("items"))) for m in module_rows) > max_items
    ):
        report("profile.form-size", "$/modules", "form exceeds profile item limit")

    positions: dict[str, int] = {}
    alternatives = set()
    slots = _array(plan.get("slots"))
    references_usable = isinstance(plan.get("slots"), list)
    for index, raw_slot in enumerate(slots):
        slot = _object(raw_slot)
        kind = slot.get("type")
        fields = ("module",) if kind == "module" else ("lower", "upper") if kind == "route" else ()
        if kind not in ("module", "route", "break"):
            references_usable = False
        for field in fields:
            name = slot.get(field)
            path = f"$/slots/{index}/{field}"
            if not _text(name):
                references_usable = False
                continue
            if kind == "route":
                alternatives.add(name)
            if name not in modules and isinstance(plan.get("modules"), list):
                report("module.unknown", path, f"unknown module {name}")
            if name in positions:
                report("module.duplicate", path, "module must be used exactly once")
            positions[name] = index

    seen_items = set()
    for index, raw_module in enumerate(module_rows):
        module = _object(raw_module)
        mid = module.get("id")
        path = f"$/modules/{index}"
        if _text(mid) and references_usable and mid not in positions:
            report("module.orphan", f"{path}/id", "module must be used exactly once")
        for number, included in enumerate(_array(module.get("includes"))):
            if _text(included) and (
                included in alternatives
                or (
                    references_usable
                    and _text(mid)
                    and (
                        included not in modules
                        or positions.get(included, len(slots)) >= positions.get(mid, -1)
                    )
                )
            ):
                report(
                    "module.includes",
                    f"{path}/includes/{number}",
                    f"includes must name an earlier fixed module: {included}",
                )
        for number, line in enumerate(_array(module.get("directions"))):
            problem = check_math_text(line) if isinstance(line, str) else None
            if problem is not None:
                report(problem.code, f"{path}/directions/{number}", _math_message(problem))
        tools = _object(module.get("tools"))
        calculator = _object(tools.get("calculator"))
        if profile_policies:
            policies = (
                ("review", module.get("review"), "review"),
                ("calculator", calculator.get("mode"), "tools/calculator/mode"),
                ("onEnter", calculator.get("onEnter"), "tools/calculator/onEnter"),
                ("reference", tools.get("reference"), "tools/reference"),
            )
            for field, value, location in policies:
                permitted = profile_policies.get(field)
                if (
                    isinstance(permitted, list)
                    and isinstance(value, (str, bool))
                    and value not in permitted
                ):
                    report(
                        "profile.policy",
                        f"{path}/{location}",
                        "policy is not permitted by the profile",
                    )
        # A handwritten question's number heads its response booklet pages, "Question N (x)"
        # (#360), so two in one module must not share it. Modules may repeat numbers.
        paper_numbers: set[int] = set()
        for number, raw_item in enumerate(_array(module.get("items"))):
            item = _object(raw_item)
            iid = item.get("id")
            item_path = f"{path}/items/{number}"
            shown = item.get("number")
            if item.get("kind") == "paper" and type(shown) is int:
                if shown in paper_numbers:
                    report(
                        "item.number",
                        f"{item_path}/number",
                        f"another handwritten question in this module is numbered {shown}",
                    )
                paper_numbers.add(shown)
            if isinstance(iid, str):
                if (
                    _text(form)
                    and _text(mid)
                    and not re.fullmatch(rf"{re.escape(form)}-{re.escape(mid)}-q[0-9]{{2,3}}", iid)
                ):
                    report("item.id", f"{item_path}/id", "item ID must be <form>-<module>-qNN")
                if iid in seen_items:
                    report("item.duplicate", f"{item_path}/id", "item used more than once")
                seen_items.add(iid)
            options = item.get("options", [])
            if (
                type(option_count) is int
                and 2 <= option_count <= 26
                and item.get("kind") == "choice"
                and isinstance(options, list)
                and len(options) != option_count
            ):
                report(
                    "profile.option-count",
                    f"{item_path}/options",
                    "option count differs from profile",
                )
            subject = item.get("subject")
            if isinstance(subjects, list) and isinstance(subject, str) and subject not in subjects:
                report(
                    "profile.subject",
                    f"{item_path}/subject",
                    "subject is not defined by the profile",
                )
            if allowed_strands is not None:
                strand = item.get("strand")
                if not isinstance(strand, str) or strand not in allowed_strands:
                    report(
                        "profile.strand",
                        f"{item_path}/strand",
                        "strand is outside the profile's certified scope",
                    )
            _check_category(item, item_path, categories, report)
            _check_parts(item, item_path, report)
            for field, problem in _math_fields(item, item_path):
                if problem is not None:
                    report(problem.code, field, _math_message(problem))
            _check_diagrams(item, item_path, report)
            _check_figure_texts(item, item_path, report)

    for index, raw_slot in enumerate(slots):
        slot = _object(raw_slot)
        if slot.get("type") != "route":
            continue
        path = f"$/slots/{index}"
        name = slot.get("source")
        if _text(name):
            previous = _object(slots[index - 1]) if index else {}
            if name not in modules and isinstance(plan.get("modules"), list):
                report("module.unknown", f"{path}/source", "unknown route source module")
            if (
                not index
                or (
                    previous.get("type") == "module"
                    and _text(previous.get("module"))
                    and previous["module"] != name
                )
                or previous.get("type") in ("break", "route")
            ):
                report(
                    "route.adjacency",
                    f"{path}/source",
                    "route must immediately follow its source module",
                )
            if name in modules:
                source_index, source = modules[name]
                items = [_object(item) for item in _array(source.get("items"))]
                if any(item.get("kind") in ("typed", "paper") for item in items):
                    report(
                        "route.source-kind",
                        f"$/modules/{source_index}/items",
                        "route source cannot contain typed or paper items",
                    )
                if isinstance(source.get("items"), list):
                    # Count usable items and bound the contribution of unusable items.
                    known_items = [
                        item
                        for item in items
                        if item.get("pretest") is True
                        or item.get("kind") in ("typed", "paper")
                        or (
                            item.get("kind") in ("choice", "numeric")
                            and isinstance(item.get("pretest", False), bool)
                        )
                    ]
                    minimum = sum(map(_scorable, known_items))
                    maximum = minimum + len(items) - len(known_items)
                    if isinstance(route_scorable, dict):
                        expected_count = route_scorable.get(name)
                        if name not in route_scorable or (
                            type(expected_count) is int
                            and expected_count >= 1
                            and not minimum <= expected_count <= maximum
                        ):
                            report(
                                "route.scorable",
                                f"{path}/source",
                                "source scorable count differs from profile",
                            )
                else:
                    maximum = None
                threshold = _object(slot.get("rule")).get("threshold")
                if isinstance(threshold, (int, float)) and not isinstance(threshold, bool):
                    if threshold < 1 or (maximum is not None and threshold > maximum):
                        report(
                            "route.threshold",
                            f"{path}/rule/threshold",
                            "threshold exceeds source scorable count or is below one",
                        )
        lower, upper = slot.get("lower"), slot.get("upper")
        if _text(lower) and _text(upper) and lower in modules and upper in modules:
            first, second = modules[lower][1], modules[upper][1]
            if _route_sections_differ(first, second):
                report(
                    "route.alternatives",
                    path,
                    "alternatives must match in minutes, item count and tools",
                )
    return errors


def _route_profile_errors(plan: dict, rules: dict) -> list[Diagnostic]:
    errors: list[Diagnostic] = []
    message = "plan routes must match profile rules"
    slots = plan.get("slots")
    routes = {}
    complete = isinstance(slots, list)
    for index, value in enumerate(_array(slots)):
        slot = _object(value)
        source = slot.get("source")
        if slot.get("type") == "route" and _text(source):
            routes[source] = (index, slot.get("rule"))
        elif slot.get("type") not in ("module", "break"):
            complete = False
    for source, (index, rule) in routes.items():
        path = f"$/slots/{index}"
        if source not in rules:
            errors.append(("route.profile", f"{path}/source", message))
        elif isinstance(expected := rules[source], dict):
            if not isinstance(rule, dict):
                errors.append(("route.profile", f"{path}/rule", message))
                continue
            for field in rule.keys() | expected.keys():
                value = expected.get(field)
                if not _text(field) or (isinstance(value, str) and not _text(value)):
                    continue
                if field not in rule or field not in expected or rule[field] != value:
                    errors.append(("route.profile", path + _pointer(["rule", field])[1:], message))
    if complete:
        for source in rules.keys() - routes.keys():
            if _text(source):
                errors.append(
                    ("route.profile", "$/slots", f"{message}: missing route from {source}")
                )
    return errors


def _check_category(
    item: dict, item_path: str, categories: dict[str, set[str]] | None, report
) -> None:
    """An item's domain is one the profile defines, and its skill belongs to that domain (#373)."""
    if categories is None:
        return
    domain, skill = item.get("domain"), item.get("skill")
    if _text(domain) and domain not in categories:
        report("profile.domain", f"{item_path}/domain", "domain is not defined by the profile")
    if not _text(skill):
        return
    if "domain" not in item:
        report("profile.skill", f"{item_path}/skill", "skill needs the item's domain")
    elif _text(domain) and domain in categories and skill not in categories[domain]:
        report("profile.skill", f"{item_path}/skill", "skill is not defined for the domain")


def _check_parts(item: dict, item_path: str, report) -> None:
    """Written parts (#360): only on paper items, lettered a, b, c and on in order, so a part's
    letter is its identity."""
    if "parts" not in item:
        return
    if item.get("kind") != "paper":
        report("item.parts", f"{item_path}/parts", "only paper items have written parts")
    for index, part in enumerate(_array(item.get("parts"))):
        letter = _object(part).get("part")
        if isinstance(letter, str) and index < 26 and letter != chr(ord("a") + index):
            report(
                "item.parts",
                f"{item_path}/parts/{index}/part",
                f"part {index + 1} must be lettered {chr(ord('a') + index)}",
            )


def _check_diagrams(item: dict, item_path: str, report) -> None:
    for block_path, block in _item_blocks(item, item_path):
        if block.get("type") != "diagram":
            continue
        path = f"{block_path}/data"
        data = _object(block.get("data"))
        nodes = _array(data.get("nodes"))
        node_ids = set()
        for number, node in enumerate(nodes):
            nid = _object(node).get("id")
            if isinstance(nid, str):
                if nid in node_ids:
                    report(
                        "diagram.duplicate-node",
                        f"{path}/nodes/{number}/id",
                        "node IDs must be unique",
                    )
                node_ids.add(nid)
        if not isinstance(data.get("nodes"), list):
            continue
        for edge_index, raw_edge in enumerate(_array(data.get("edges"))):
            edge = _object(raw_edge)
            for endpoint in ("from", "to"):
                name = edge.get(endpoint)
                if isinstance(name, str) and name not in node_ids:
                    report(
                        "diagram.unknown-node",
                        f"{path}/edges/{edge_index}/{endpoint}",
                        f"unknown node {name}",
                    )


def _figure_blocks(item: dict, item_path: str) -> Iterator[tuple[str, dict]]:
    """Every figure block of an item, with its pointer path: in the stem, the passage (#373)
    and each written part's stem."""
    for path, block in _item_blocks(item, item_path):
        if block.get("type") == "figure":
            yield path, block


def figure_text_problem(field: str, value: str) -> str | None:
    """Why a figure's alt text, long description or caption is not plain text, or None."""
    if MATH_DELIMITER.search(value):
        return "holds a math delimiter; figure text is plain text"
    lines = value.split("\n") if field == "long_description" else [value]
    for line in lines:
        if not line.strip():
            return "is blank" if len(lines) == 1 else "has a blank paragraph"
        if any(unicodedata.category(char) == "Cc" for char in line):
            return "holds a control character" + (
                "" if field == "long_description" else " or a line break"
            )
    return None


def _check_figure_texts(item: dict, item_path: str, report) -> None:
    """ADR 0008 section 1: the alt text, long description and caption are plain text."""
    name = item.get("id") if _text(item.get("id")) else "?"
    for block_path, block in _figure_blocks(item, item_path):
        for field in FIGURE_TEXTS:
            value = block.get(field)
            if not _text(value):
                continue
            problem = figure_text_problem(field, value)
            if problem is not None:
                report("figure.text", f"{block_path}/{field}", f"item {name}: {field} {problem}")


def _figure_files(source: Path, plan: Any) -> tuple[list[Diagnostic], dict[str, bytes]]:
    """ADR 0008 section 2: read each referenced file once, verify its digest, then validate it.

    Every module and branch is checked, hidden alternatives included. A file whose bytes do not
    match the block's digest is not validated for that block. Returns the diagnostics and the
    checked bytes by `src`: the exact bytes that were read, validated, packaged and printed.
    """
    errors: list[Diagnostic] = []
    # Per file, from its one read: its bytes and their digest, or the problem that stopped the read.
    files: dict[str, tuple[bytes, str] | svg_safe.FigureProblem] = {}
    # Per file, once its digest has matched a block: the content problem, or None.
    contents: dict[str, svg_safe.FigureProblem | None] = {}
    checked: dict[str, bytes] = {}
    for index, raw_module in enumerate(_array(_object(plan).get("modules"))):
        for number, raw_item in enumerate(_array(_object(raw_module).get("items"))):
            item = _object(raw_item)
            where = f"item {item.get('id') if _text(item.get('id')) else '?'}"
            for block_path, block in _figure_blocks(item, f"$/modules/{index}/items/{number}"):
                src, digest = block.get("src"), block.get("sha256")
                if not (_text(src) and svg_safe.SRC.fullmatch(src) and _text(digest)):
                    continue  # the schema reports the block
                if src not in files:
                    try:
                        data = svg_safe.read_figure(source, src)
                    except svg_safe.FigureProblem as problem:
                        files[src] = problem
                    else:
                        files[src] = (data, hashlib.sha256(data).hexdigest())
                read = files[src]
                if isinstance(read, svg_safe.FigureProblem):
                    errors.append((read.code, f"{block_path}/src", f"{where}: {read.detail}"))
                    continue
                data, actual = read
                if actual != digest:
                    errors.append(
                        (
                            "figure.digest",
                            f"{block_path}/sha256",
                            f"{where}: {src} has SHA-256 {actual}, the block names {digest}",
                        )
                    )
                    continue
                if src not in contents:
                    try:
                        svg_safe.check_svg(data, src)
                        contents[src] = None
                    except svg_safe.FigureProblem as problem:
                        contents[src] = problem
                problem = contents[src]
                if problem is not None:
                    errors.append((problem.code, f"{block_path}/src", f"{where}: {problem.detail}"))
                else:
                    checked[src] = data
    return errors, checked


def _require_valid(errors: list[Diagnostic]) -> None:
    if errors:
        raise ValueError("\n".join(f"{code} {path}: {message}" for code, path, message in errors))


def _integer_values(value: Any) -> Any:
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, list):
        return [_integer_values(item) for item in value]
    if isinstance(value, dict):
        return {key: _integer_values(item) for key, item in value.items()}
    return value


def _feedback_errors(
    scoring: dict, item: dict | None, path: str, *, ab_only: bool,
) -> list[Diagnostic]:
    feedback = _object(scoring.get("feedback"))
    if feedback.get("version") != 1:
        return []  # the schema checks the version
    errors: list[Diagnostic] = []
    parts = [_object(part) for part in _array(feedback.get("parts"))]
    if item is not None:
        letters = [_object(part).get("part") for part in _array(item.get("parts"))]
        if (
            item.get("kind") != "paper" or item.get("pretest") is True
            or not letters or letters != [part.get("part") for part in parts]
        ):
            errors.append(("rubric.feedback-parts", f"{path}/parts", "must match the paper parts"))

    criteria = [_object(criterion) for criterion in _array(scoring.get("criteria"))]
    points = [criterion.get("points") for criterion in criteria]
    feedback_ids = []
    allowed_units = set(_ab_strands().values()) if ab_only else None
    for index, part in enumerate(parts):
        part_path = f"{path}/parts/{index}"
        unit = part.get("unit")
        if allowed_units is not None and (type(unit) is not int or unit not in allowed_units):
            errors.append((
                "profile.unit", f"{part_path}/unit", "feedback unit outside the AB scope"
            ))
        groups: list[str] = []
        for number, raw_criterion in enumerate(_array(part.get("criteria"))):
            criterion = _object(raw_criterion)
            feedback_ids.append(criterion.get("id"))
            group = criterion.get("skill_group")
            if isinstance(group, str) and group not in groups:
                groups.append(group)

            examples = _object(criterion.get("examples"))
            example_path = f"{part_path}/criteria/{number}/examples"
            responses = []
            for kind, prefix in (("earning", "Earned:"), ("not_earning", "Not earned:")):
                example = _object(examples.get(kind))
                response, verdict = example.get("response"), example.get("verdict")
                if isinstance(response, str):
                    responses.append(response.strip(EXAMPLE_WHITESPACE))
                if isinstance(verdict, str) and (
                    not verdict.startswith(prefix)
                    or not verdict[len(prefix):].strip(EXAMPLE_WHITESPACE)
                ):
                    errors.append((
                        "rubric.feedback-verdict", f"{example_path}/{kind}/verdict",
                        f"must start with {prefix!r} and give the reason",
                    ))
                for field, value in (("response", response), ("verdict", verdict)):
                    problem = check_math_text(value) if isinstance(value, str) else None
                    if problem is not None:
                        errors.append((
                            problem.code, f"{example_path}/{kind}/{field}", _math_message(problem)
                        ))
            if len(responses) == 2 and (not all(responses) or responses[0] == responses[1]):
                errors.append((
                    "rubric.feedback-examples", example_path, "must give two distinct responses"
                ))
        if part.get("skill_groups") != groups:
            errors.append((
                "rubric.feedback-skills", f"{part_path}/skill_groups",
                "must match the distinct criterion skill groups in order",
            ))
    if not criteria or feedback_ids != [criterion.get("id") for criterion in criteria]:
        errors.append((
            "rubric.feedback-criteria", f"{path}/parts", "must cover each rubric criterion in order"
        ))
    if (
        criteria and all(isinstance(point, (int, float)) for point in points)
        and sum(points) != scoring.get("points")
    ):
        errors.append((
            "rubric.feedback-points", path, "criterion points must add up to the rubric points"
        ))
    return errors


def _answer_errors(
    answers: Any, module: dict | None, profile: dict | None, root: str
) -> list[Diagnostic]:
    errors = [
        (code, root + path.removeprefix("$/items"), message)
        for code, path, message in _shape("versioned-answers", {"items": answers})
    ]
    items = module.get("items") if module else None
    expected = {
        item["id"]: item
        for item in _array(items)
        if isinstance(item, dict) and _text(item.get("id"))
    }
    for iid, raw_answer in _object(answers).items():
        path = root + _pointer([iid])[1:]
        if isinstance(items, list) and iid not in expected:
            errors.append(("keys.mismatch", path, "answer names an unknown item"))
        answer = _object(raw_answer)
        scoring = _object(answer.get("scoring"))
        criteria = scoring.get("criteria")
        seen = set()
        for index, raw_criterion in enumerate(_array(criteria)):
            cid = _object(raw_criterion).get("id")
            if isinstance(cid, str):
                if cid in seen:
                    errors.append(
                        (
                            "rubric.duplicate-criterion",
                            f"{path}/scoring/criteria/{index}/id",
                            "criterion IDs must be unique",
                        )
                    )
                seen.add(cid)
        errors.extend(_feedback_errors(
            scoring, expected.get(iid), f"{path}/scoring/feedback",
            ab_only=_object(profile).get("calculus_strand_scope") == "ab",
        ))
        texts = [(f"{path}/rationale", answer.get("rationale"))] + [
            (f"{path}/scoring/criteria/{index}/text", _object(criterion).get("text"))
            for index, criterion in enumerate(_array(criteria))
        ]
        for field, text in texts:
            problem = check_math_text(text) if isinstance(text, str) else None
            if problem is not None:
                errors.append((problem.code, field, _math_message(problem)))

    option_count = _object(profile).get("option_count")
    choice_keys = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    if type(option_count) is int and 2 <= option_count <= len(choice_keys):
        choice_keys = choice_keys[:option_count]
    if isinstance(answers, dict):
        for iid, item in expected.items():
            answer = answers.get(iid, {})
            if not isinstance(answer, dict) or not isinstance(item.get("pretest", False), bool):
                continue
            key = answer.get("key")
            path = root + _pointer([iid, "key"])[1:]
            kind = item.get("kind")
            if _scorable(item):
                message = "missing or invalid key"
                if "key" not in answer:
                    errors.append(("keys.mismatch", path, message))
                elif kind == "choice":
                    if not isinstance(key, str) or len(key) != 1 or key not in choice_keys:
                        errors.append(("keys.mismatch", path, message))
                elif isinstance(key, (str, list)):
                    forms = [key] if isinstance(key, str) else key
                    for index, form in enumerate(forms):
                        if isinstance(form, str) and not enterable_numeric_key(form):
                            location = f"{path}/{index}" if isinstance(key, list) else path
                            errors.append(("keys.mismatch", location, message))
            elif kind in ("choice", "numeric", "typed", "paper") and "key" in answer:
                errors.append(("keys.mismatch", path, "item does not accept a key"))
    return _collect(answers, errors, root)


def package_from_plan(source: Path) -> tuple[dict, dict]:
    """Resolve canonical authoring records into a validated manifest and assets."""
    manifest, assets, _ = package_with_figures(source)
    return manifest, assets


def package_with_figures(source: Path) -> tuple[dict, dict, dict[str, bytes]]:
    """The validated manifest and assets, and the checked bytes of every figure by `src`.

    The figure check (ADR 0008 section 2, `svg_safe`) reads each referenced file once; packaging
    and print use these bytes and never read the file again.
    """
    load_failures: list[LoadError] = []
    errors: list[Diagnostic] = []

    def load_document(path: Path, location: str) -> tuple[bool, Any]:
        try:
            return True, load_json(path)
        except LoadError as error:
            load_failures.append(
                LoadError(
                    error.path,
                    f"document.invalid {location}: {error.message}",
                    error.line,
                    kind=error.kind,
                )
            )
            errors.append(("document.invalid", location, str(error)))
            return False, None

    loaded, plan = load_document(source / "plan.json", "$")
    profile = None
    if loaded:
        plan_errors, profile = _check_plan(plan, pin_routes=True)
        errors.extend(plan_errors)
    module_rows = _object(plan).get("modules")
    modules = {
        module["id"]: module
        for module in _array(module_rows)
        if isinstance(module, dict) and _text(module.get("id"))
    }
    keys = source / "keys"
    paths = {path.stem: path for path in keys.glob("*.json")}
    module_answers = {}
    for mid in sorted(modules.keys() | paths.keys()):
        root = "keys." + _pointer([mid])[2:]
        module = modules.get(mid)
        if module is None and isinstance(module_rows, list):
            errors.append(("keys.mismatch", root, "unknown module"))
        loaded, answers = load_document(paths[mid], root) if mid in paths else (True, {})
        if loaded:
            errors.extend(_answer_errors(answers, module, profile, root))
            module_answers[mid] = answers
    figure_errors, figures = _figure_files(source, plan)
    errors.extend(figure_errors)
    if len(errors) == 1 and load_failures:
        raise load_failures[0]
    _require_valid(sorted(set(errors)))

    plan = _integer_values(plan)
    metadata = {**plan, "modules": []}
    assets: dict[str, dict] = {kind: {} for kind in ASSET_KINDS}
    for module in plan["modules"]:
        mid = module["id"]
        summaries = [
            {
                **{key: item[key] for key in SUMMARY_FIELDS if key in item},
                # The manifest names an item's written parts by letter (#360), so a saved attempt's
                # per-part completion can be checked before its questions load.
                **({"parts": [part["part"] for part in item["parts"]]} if "parts" in item else {}),
                # It marks an item with a passage (#373), so a saved attempt's passage highlights
                # (ADR 0007) can be checked before its questions load.
                **({"passage": True} if "passage" in item else {}),
            }
            for item in module["items"]
        ]
        metadata["modules"].append({**module, "items": summaries})
        assets["questions"][mid] = {"items": module["items"]}
        assets["answers"][mid] = {"items": _integer_values(module_answers[mid])}
    for slot in plan["slots"]:
        if slot["type"] == "route":
            mid = slot["source"]
            keys = {
                iid: answer["key"]
                for iid, answer in assets["answers"][mid]["items"].items()
                if "key" in answer
            }
            assets["route-keys"][mid] = {"rule": slot["rule"], "keys": keys}
    # Each figure block carries its file's digest, so the question assets, and with them the
    # plan hash, already cover the bytes (ADR 0008 section 3); the recipe is unchanged.
    semantic = {"plan": metadata, "profile": profile, "assets": assets}
    manifest = {
        "plan": metadata,
        "profile": profile,
        "plan_hash": sha256_hex(semantic),
        "asset_hashes": {
            kind: {mid: sha256_hex(payload) for mid, payload in modules.items()}
            for kind, modules in assets.items()
        },
    }
    # The exact file inventory for packaging, staging and print, covered by the manifest hash.
    # A plan with no figure has no field, so its manifest is the one it had before figures.
    if figures:
        manifest["figures"] = {
            src: hashlib.sha256(data).hexdigest() for src, data in sorted(figures.items())
        }
    return {**manifest, "manifest_hash": sha256_hex(manifest)}, assets, figures


def _script(path: Path, key: str, kind: str, manifest: dict, payload: dict) -> None:
    plan = manifest["plan"]
    identity = "/".join(plan[field] for field in ("program", "edition", "form"))
    envelope = {
        "format": 1,
        "schema_version": 2,
        "kind": kind,
        "exam_id": identity,
        "exam_hash": manifest["plan_hash"],
        "payload": payload,
    }
    data = json.dumps(envelope, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    path.write_text(
        f"{SCRIPT_PREFIX}{json.dumps(f'{identity}/{key}')}]=JSON.parse({json.dumps(data)}{SCRIPT_SUFFIX}",
        encoding="utf-8",
    )


def _decode_script(script: str, path: Path) -> tuple[Any, Any]:
    """Read the compiler's JSON registration without evaluating JavaScript."""
    if not script.startswith(SCRIPT_PREFIX) or not script.endswith(SCRIPT_SUFFIX):
        raise ValueError(f"{path}: expected a compiled v2 script")
    key, separator, data = script[len(SCRIPT_PREFIX) : -len(SCRIPT_SUFFIX)].partition(
        "]=JSON.parse("
    )
    if not separator:
        raise ValueError(f"{path}: expected a compiled v2 registration")
    raw = load_json_text(data, path)
    if not isinstance(raw, str):
        raise ValueError(f"{path}: expected an encoded envelope")
    return load_json_text(key, path), load_json_text(raw, path)


def _compiled_files(manifest: dict) -> set[Path]:
    return {Path("plan.js"), *map(Path, manifest.get("figures", {}))} | {
        Path(kind, f"{mid}.js")
        for kind, modules in manifest["asset_hashes"].items()
        for mid in modules
    }


def load_compiled_package(directory: Path) -> tuple[dict, dict]:
    """Read the manifest and separate assets written by `compile_plan`, including their hashes."""

    def read_script(relative: Path) -> tuple[Any, dict, dict]:
        path = directory / relative
        if not stat.S_ISREG(path.lstat().st_mode):
            raise ValueError(f"{path}: expected a regular file")
        key, envelope = _decode_script(path.read_text(encoding="utf-8"), path)
        if not isinstance(envelope, dict) or not isinstance(envelope.get("payload"), dict):
            raise ValueError(f"{path}: expected a v2 envelope with an object payload")
        return key, envelope, _integer_values(envelope["payload"])

    def check_shape(relative: Path, name: str, payload: dict) -> None:
        errors = _collect(payload, _shape(name, payload))
        if errors:
            _require_valid(
                _safe_diagnostics(
                    [
                        (code, f"{relative}{location[1:]}", detail)
                        for code, location, detail in errors
                    ]
                )
            )

    def check_envelope(relative: Path, key: Any, envelope: dict, kind: str) -> None:
        location = relative.with_suffix("").as_posix()
        metadata = {name: value for name, value in envelope.items() if name != "payload"}
        expected = {
            "format": 1,
            "schema_version": 2,
            "kind": kind,
            "exam_id": exam_id,
            "exam_hash": manifest["plan_hash"],
        }
        if (
            key != f"{exam_id}/{location}"
            or metadata != expected
            or isinstance(metadata.get("format"), bool)
        ):
            raise ValueError(f"{relative}: registration or envelope disagrees with the plan")

    plan_path = Path("plan.js")
    key, envelope, manifest = read_script(plan_path)
    check_shape(plan_path, "versioned-manifest", manifest)
    plan = manifest["plan"]
    exam_id = "/".join(plan[field] for field in ("program", "edition", "form"))
    check_envelope(plan_path, key, envelope, "plan")
    manifest_body = {name: value for name, value in manifest.items() if name != "manifest_hash"}
    if sha256_hex(manifest_body) != manifest["manifest_hash"]:
        raise ValueError("plan.js: manifest hash disagrees with its contents")

    modules = {module["id"] for module in plan["modules"]}
    sources = {slot["source"] for slot in plan["slots"] if slot["type"] == "route"}
    for kind, inventory in manifest["asset_hashes"].items():
        if set(inventory) != (sources if kind == "route-keys" else modules):
            raise ValueError(f"plan.js: {kind} asset inventory disagrees with the plan")
    files = _compiled_files(manifest)
    dirs = {Path(kind) for kind in ASSET_KINDS}
    if manifest.get("figures"):
        dirs.add(Path("figures"))
    present = {path.relative_to(directory): path.lstat().st_mode for path in directory.rglob("*")}
    for relative in sorted(files | dirs | present.keys()):
        mode = present.get(relative, 0)
        if relative in files and stat.S_ISREG(mode):
            continue
        if relative in dirs and stat.S_ISDIR(mode):
            continue
        raise ValueError(f"{relative}: missing, unexpected or invalid compiled package entry")

    assets: dict[str, dict] = {kind: {} for kind in ASSET_KINDS}
    for kind, inventory in manifest["asset_hashes"].items():
        for mid, digest in inventory.items():
            relative = Path(kind, f"{mid}.js")
            key, envelope, payload = read_script(relative)
            check_envelope(relative, key, envelope, kind)
            check_shape(relative, f"versioned-{kind}", payload)
            if sha256_hex(payload) != digest:
                raise ValueError(f"{relative}: asset hash disagrees with the manifest")
            assets[kind][mid] = payload
    semantic = {"plan": plan, "profile": manifest["profile"], "assets": assets}
    if sha256_hex(semantic) != manifest["plan_hash"]:
        raise ValueError("plan.js: plan hash disagrees with the plan, profile and assets")
    for src, digest in manifest.get("figures", {}).items():
        if hashlib.sha256((directory / src).read_bytes()).hexdigest() != digest:
            raise ValueError(f"{src}: figure hash disagrees with the manifest")
    return manifest, assets


def _owned_output(output: Path) -> bool:
    """Only replace an empty directory or the exact script inventory of a prior package."""
    if output.is_symlink() or not output.is_dir():
        return False
    if not any(output.iterdir()):
        return True
    try:
        manifest_path = output / "plan.js"
        if not stat.S_ISREG(manifest_path.lstat().st_mode):
            return False
        # Verify the opened descriptor too, in case the path changed after lstat.
        fd = os.open(manifest_path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, encoding="utf-8") as file:
            if not stat.S_ISREG(os.fstat(file.fileno()).st_mode):
                return False
            script = file.read()
        _, envelope = _decode_script(script, manifest_path)
        manifest = envelope["payload"]
        if _shape("versioned-manifest", manifest):
            return False
    except (OSError, LoadError, ValueError, KeyError, TypeError):
        return False
    found = {entry.relative_to(output): entry for entry in output.rglob("*")}
    expected_files = _compiled_files(manifest)
    expected_dirs = {Path(kind) for kind in ASSET_KINDS}
    if manifest.get("figures"):
        expected_dirs.add(Path("figures"))
    actual_files = {path for path, entry in found.items() if entry.is_file()}
    actual_dirs = {path for path, entry in found.items() if entry.is_dir()}
    return (
        actual_files == expected_files
        and actual_dirs <= expected_dirs
        and all(
            not entry.is_symlink()
            and (
                (entry.is_file() and relative in expected_files)
                or (entry.is_dir() and relative in expected_dirs)
            )
            for relative, entry in found.items()
        )
    )


def compile_plan(source: Path, output: Path) -> str:
    source = source.resolve()
    output = output.absolute()
    destination = output.resolve()
    if source == destination or destination in source.parents:
        raise ValueError("output cannot be the authoring directory or an ancestor")
    manifest, assets, figures = package_with_figures(source)

    output.parent.mkdir(parents=True, exist_ok=True)
    lock = output.parent / f".{output.name}.apcy-lock"
    lock.mkdir()
    staging = None
    try:
        staging = Path(tempfile.mkdtemp(prefix=".apcy-plan-", dir=output.parent))
        new = staging / "new"
        new.mkdir()
        _script(new / "plan.js", "plan", "plan", manifest, manifest)
        for kind, modules in assets.items():
            (new / kind).mkdir()
            for mid, payload in modules.items():
                _script(new / kind / f"{mid}.js", f"{kind}/{mid}", kind, manifest, payload)
        if figures:
            # The checked bytes, as read: compile never repairs or reserializes a figure.
            (new / "figures").mkdir()
            for src, data in figures.items():
                (new / src).write_bytes(data)
        backup = staging / "previous"
        if output.exists() or output.is_symlink():
            if not _owned_output(output):
                raise ValueError("output contains files outside a prior compiled package")
            output.rename(backup)
        try:
            new.rename(output)
        except OSError:
            if backup.exists():
                backup.rename(output)
            raise
        if backup.exists():
            shutil.rmtree(backup)
    finally:
        # Leave the backup recoverable if restoring it also failed.
        if staging is not None and not (staging / "previous").exists():
            shutil.rmtree(staging)
        lock.rmdir()
    return manifest["plan_hash"]


def compile_plan_command(plan_dir: Path, output: Path) -> int:
    try:
        digest = compile_plan(plan_dir, output)
    except (OSError, ValueError, LoadError) as error:
        safe = _safe_text(str(error))
        encoding = sys.stdout.encoding or "utf-8"
        print(safe.encode(encoding, errors="backslashreplace").decode(encoding))
        return 1
    print(digest)
    return 0


def compile_main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="apcy compile-plan")
    parser.add_argument("plan_dir", type=Path)
    parser.add_argument("-o", "--output", type=Path, required=True)
    args = parser.parse_args(argv)
    return compile_plan_command(args.plan_dir, args.output)
