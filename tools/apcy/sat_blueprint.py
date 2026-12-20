"""SAT form blueprints: the generator and the validator.

``build_form`` expands the allocation of docs/drafting/sat-blueprint-rules.md into the record of one
form (the five committed manifests, blueprints/sat/sat-N.yaml, are exactly this output).
``check_form`` and ``check_batch`` are the validator. The validator does not call the generator:
it recounts every invariant from the record it is given, so a hand edit that the generator would
never produce is caught by the rule it breaks.

Every rule value is in sat_blueprint_constants.py. Diagnostics print as
``<where>: <rule>: measured <value>, limit <limit>`` in a deterministic order.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import Any

from apcy import sat_blueprint_constants as K
from apcy.blueprint import schema_violations
from apcy.rulelib import Violation
from apcy.yamlio import LoadError, load_yaml

REPO = Path(__file__).resolve().parents[2]
BLUEPRINT_DIR = REPO / K.BLUEPRINT_SUBDIR

# The order in which diagnostics are grouped. Within a rule they are sorted by location.
RULE_ORDER = (
    "load",
    "schema",
    "form id",
    "spec pin",
    "plan shape",
    "route alternative",
    "module use",
    "module shape",
    "break",
    "module size",
    "module minutes",
    "module tools",
    "alternative match",
    "slot ids",
    "taxonomy",
    "format",
    "stimulus",
    "pretest count",
    "pretest position",
    "scorable record",
    "totals record",
    "mix record",
    "path enumeration",
    "path coverage",
    "routing mix",
    "routing scored mix",
    "branch mix",
    "branch gap",
    "twin slot",
    "twin difficulty",
    "order",
    "module domain",
    "path count",
    "path domain",
    "path skill",
    "path SPR",
    "SPR pretest",
    "path equality",
    "SPR eligibility",
    "calculator use",
    "graphic count",
    "subject area",
    "timing",
    "form ids",
    "batch totals",
    "form distinct",
    "form parity",
    "routing coverage",
    "conform id",
    "conform annotation",
    "conform kind",
    "conform scoring",
    "conform timing",
    "conform policy",
    "conform count",
    "evidence rounds",
    "evidence hash",
    "evidence slots",
    "evidence paths",
    "evidence content",
    "evidence files",
    "finding carry",
    "finding reference",
    "checks join",
    "screen integrity",
)


def sort_violations(violations: list[Violation]) -> list[Violation]:
    """Deterministic order: by rule group, then location, then values."""

    def key(item: Violation) -> tuple[int, str, str, str]:
        rank = RULE_ORDER.index(item.rule) if item.rule in RULE_ORDER else len(RULE_ORDER)
        return (rank, item.where, item.measured, item.limit)

    return sorted(dict.fromkeys(violations), key=key)


# =================================================================================================
# Generator
# =================================================================================================


def _domain(skill: str) -> str:
    return skill.rsplit("-", 1)[0]


def _rw_counts(form: int, module: str) -> dict[str, int]:
    counts = dict(K.RW_BASE[module])
    for skill, change in K.RW_DELTA[form].get(module, {}).items():
        counts[skill] += change
    return counts


def _math_counts(form: int, module: str) -> dict[str, list[int]]:
    table = {domain: list(values) for domain, values in K.M_BASE[module].items()}
    for domain, values in K.M_FORM[form].get(module, {}).items():
        table[domain] = list(values)
    return table


def _ranked(groups: list[tuple[str, list[str]]]) -> list[tuple[Fraction, int, int, str]]:
    """Rank key of every slot: slot j of a group of n has key (2j - 1) / 2n."""
    rows: list[tuple[Fraction, int, int, str]] = []
    for group_index, (_label, skills) in enumerate(groups):
        count = len(skills)
        for j, skill in enumerate(skills, start=1):
            rows.append((Fraction(2 * j - 1, 2 * count), group_index, j, skill))
    return rows


def _bands(
    rows: list[tuple[Fraction, int, int, str]], order: list[int], mix: tuple[int, int, int]
) -> list[str]:
    """Band per module position: sort by rank key; the first e are easy, the next m medium."""
    by_rank = sorted(range(len(rows)), key=lambda index: rows[index][:3])
    cuts = [K.BANDS[0]] * mix[0] + [K.BANDS[1]] * mix[1] + [K.BANDS[2]] * mix[2]
    band_of = {index: cuts[rank] for rank, index in enumerate(by_rank)}
    return [band_of[index] for index in order]


def _rw_module(form: int, base: str, variants: list[str]) -> dict[str, list[dict[str, Any]]]:
    counts = _rw_counts(form, base)
    rows = _ranked([(skill, [skill] * counts[skill]) for skill in K.RW_ORDER])
    order = list(range(len(rows)))
    skills = [rows[index][3] for index in order]
    total = len(skills)
    nth: dict[int, int] = {}
    seen: dict[str, int] = {}
    for index, skill in enumerate(skills):
        seen[skill] = seen.get(skill, 0) + 1
        nth[index] = seen[skill]
    graphic_pool = [index for index, skill in enumerate(skills) if skill == K.RW_GRAPHIC_SKILL]
    graphic_slots = graphic_pool[-min(2, max(1, len(graphic_pool) - 1)) :]
    start = (form - 1) + (0 if base == "r1" else 2)
    graphic = {
        index: K.RW_GRAPHICS[(start + k) % len(K.RW_GRAPHICS)]
        for k, index in enumerate(graphic_slots)
    }
    literature = {("RW-C-01", 2), ("RW-C-02", 1), ("RW-I-01", 1), ("RW-I-02", 1)}
    area: dict[int, str] = {}
    turn = (form - 1) + (0 if base == "r1" else 1)
    for index, skill in enumerate(skills):
        if (skill, nth[index]) in literature:
            area[index] = "literature"
            continue
        choice = K.ROTATING_AREAS[turn % len(K.ROTATING_AREAS)]
        turn += 1
        area[index] = "science" if (index in graphic and choice == "humanities") else choice
    pair = K.RW_PRETEST_DOMAINS[form]
    if base == "r2":
        pair = tuple(domain for domain in K.RW_DOMAINS if domain not in pair)
    unscored: set[int] = set()
    for domain in pair:
        candidates = [
            index
            for index, skill in enumerate(skills)
            if _domain(skill) == domain and index not in (0, total - 1)
        ]
        unscored.add(candidates[(2 * form) % len(candidates)])
    out: dict[str, list[dict[str, Any]]] = {}
    for name in variants:
        level = _bands(rows, order, K.MODULE_MIX[name])
        slots = []
        for index, skill in enumerate(skills):
            kind = (
                "paired-text"
                if skill == K.RW_PAIRED_SKILL
                else "notes"
                if skill == K.RW_NOTES_SKILL
                else "text"
            )
            seconds = K.RW_SECONDS[skill] + (K.RW_GRAPHIC_SECONDS if index in graphic else 0)
            seconds += K.RW_BAND_SECONDS[level[index]]
            slots.append(
                {
                    "id": f"sat-{form}-{name}-q{index + 1:02d}",
                    "number": index + 1,
                    "domain": _domain(skill),
                    "skill": skill,
                    "difficulty": level[index],
                    "pretest": index in unscored,
                    "format": "choice-4",
                    "stimulus": {"kind": kind, "graphic": graphic.get(index, "none")},
                    "subject_area": area[index],
                    "seconds": seconds,
                }
            )
        out[name] = slots
    return out


def _math_module(form: int, base: str, variants: list[str]) -> dict[str, list[dict[str, Any]]]:
    table = _math_counts(form, base)
    rot = form - 1
    groups: list[tuple[str, list[str]]] = []
    for domain in K.MATH_DOMAINS[rot % 4 :] + K.MATH_DOMAINS[: rot % 4]:
        values = table[domain]
        if domain in ("M-A", "M-AM"):
            remaining = {f"{domain}-{k + 1:02d}": count for k, count in enumerate(values)}
        else:
            remaining = {f"{domain}-{k:02d}": 1 for k in values}
        names = list(remaining)
        names = names[rot % len(names) :] + names[: rot % len(names)]
        skills_in_domain: list[str] = []
        while any(remaining.values()):
            for skill in names:
                if remaining[skill]:
                    remaining[skill] -= 1
                    skills_in_domain.append(skill)
        groups.append((domain, skills_in_domain))
    rows = _ranked(groups)
    order = sorted(range(len(rows)), key=lambda index: rows[index][:3])
    skills = [rows[index][3] for index in order]
    total = len(skills)

    def of(domain: str) -> list[int]:
        return [index for index, skill in enumerate(skills) if _domain(skill) == domain]

    def first(skill: str) -> list[int]:
        return [index for index, value in enumerate(skills) if value == skill][:1]

    geometry, algebra, advanced = of("M-GT"), of("M-A"), of("M-AM")
    graphic = {index: "figure" for index in geometry[0:1] + geometry[2:3]}
    for index in first("M-A-02") + first("M-AM-01"):
        graphic[index] = "coordinate-graph"
    for index, skill in enumerate(skills):
        if skill in K.DATA_DISPLAY_SKILLS:
            graphic[index] = "data-display"
    applied = set(of("M-PDA")) | set(algebra[1:2] + algebra[3:4] + advanced[1:2])
    if base == "m2":
        applied |= set(geometry[0:1])
    am02 = [index for index, skill in enumerate(skills) if skill == "M-AM-02"]
    calculator: dict[int, str] = {}
    for index, skill in enumerate(skills):
        if skill == K.FIT_SKILL:
            calculator[index] = "fit"
        elif skill == "M-AM-03" or (am02 and index == am02[-1]):
            calculator[index] = "graph"
        elif skill in K.ARITHMETIC_SKILLS:
            calculator[index] = "arithmetic"
        else:
            calculator[index] = "none"
    want = dict(K.M1_SPR_BY_DOMAIN) if base == "m1" else {"M-A": 2, "M-AM": 2}
    if base == "m2":
        want["M-PDA" if form % 2 else "M-GT"] = 1
    spr: set[int] = set()
    for domain, count in want.items():
        eligible = [index for index in of(domain) if skills[index] not in K.SPR_INELIGIBLE]
        length = len(eligible)
        spr |= {eligible[((2 * t + 1) * length) // (2 * count)] for t in range(count)}
    pair = K.M_PRETEST_DOMAINS[form]
    if base == "m2":
        pair = tuple(domain for domain in K.MATH_DOMAINS if domain not in pair)
    unscored: set[int] = set()
    for position, domain in enumerate(pair):
        need_spr = base == "m1" and position == 0
        candidates = [
            index
            for index in of(domain)
            if (index in spr) == need_spr and index not in (0, total - 1)
        ]
        unscored.add(candidates[((1 if need_spr else 2) * form) % len(candidates)])
    out: dict[str, list[dict[str, Any]]] = {}
    for name in variants:
        level = _bands(rows, order, K.MODULE_MIX[name])
        slots = []
        for index, skill in enumerate(skills):
            slots.append(
                {
                    "id": f"sat-{form}-{name}-q{index + 1:02d}",
                    "number": index + 1,
                    "domain": _domain(skill),
                    "skill": skill,
                    "difficulty": level[index],
                    "pretest": index in unscored,
                    "format": "spr" if index in spr else "choice-4",
                    "stimulus": {
                        "kind": "context" if index in applied else "none",
                        "graphic": graphic.get(index, "none"),
                    },
                    "calculator_use": calculator[index],
                    "seconds": K.MATH_SECONDS[level[index]]
                    + (K.MATH_SPR_SECONDS if index in spr else 0),
                }
            )
        out[name] = slots
    return out


def form_slots(form: int) -> dict[str, list[dict[str, Any]]]:
    """The slots of the six modules of form `form` (1 to 5), by module id."""
    if form not in range(1, K.FORMS + 1):
        raise ValueError(f"form must be 1 to {K.FORMS}, not {form}")
    modules: dict[str, list[dict[str, Any]]] = {}
    modules.update(_rw_module(form, "r1", ["r1"]))
    modules.update(_rw_module(form, "r2", ["r2-lower", "r2-upper"]))
    modules.update(_math_module(form, "m1", ["m1"]))
    modules.update(_math_module(form, "m2", ["m2-lower", "m2-upper"]))
    return modules


def slot_digest(record_or_slots: dict[str, Any]) -> str:
    """SHA-256 of ``{module id: [slot, ...]}`` as sorted-key compact JSON.

    Accepts either a blueprint record (its ``modules`` list is turned into that mapping) or the
    mapping itself. Spec of the freeze: the digest the reference generator printed for each form.
    """
    if "modules" in record_or_slots:
        mapping = {module["id"]: module["slots"] for module in record_or_slots["modules"]}
    else:
        mapping = record_or_slots
    text = json.dumps(mapping, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def _mix(slots: list[dict[str, Any]]) -> list[int]:
    return [sum(1 for slot in slots if slot["difficulty"] == band) for band in K.BANDS]


def build_form(form: int) -> dict[str, Any]:
    """The full blueprint record of form `form` (1 to 5), ready to write as YAML."""
    by_module = form_slots(form)
    modules = []
    for module_id in K.MODULE_IDS:
        section = K.MODULE_SECTION[module_id]
        slots = by_module[module_id]
        tools = {
            "calculator": dict(K.SECTION_TOOLS[section]["calculator"]),
            "reference": K.SECTION_TOOLS[section]["reference"],
        }
        modules.append(
            {
                "id": module_id,
                "section": section,
                "stage": K.MODULE_STAGE[module_id],
                "branch": K.MODULE_BRANCH[module_id],
                "minutes": K.SECTION_MINUTES[section],
                "review": K.MODULE_REVIEW,
                "includes": [],
                "tools": tools,
                "mix": _mix(slots),
                "slots": slots,
            }
        )
    plan: list[dict[str, Any]] = []
    for source, lower, upper in K.ROUTES:
        plan.append({"type": "module", "module": source})
        plan.append(
            {
                "type": "route",
                "source": source,
                "lower": lower,
                "upper": upper,
                "rule": dict(K.ROUTE_RULE),
                "scorable": K.SECTION_SCORABLE[K.MODULE_SECTION[source]],
            }
        )
        if source == "r1":
            plan.append({"type": "break", "minutes": K.BREAK_MINUTES, "skippable": True})
    paths = [{"id": path_id, "modules": modules_of} for path_id, modules_of in derive_paths(plan)]
    return {
        "schema_version": K.RECORD_SCHEMA_VERSION,
        "blueprint_version": 1,
        "program": K.PROGRAM,
        "edition": K.EDITION,
        "form": f"sat-{form}",
        "spec": [{"file": name, "blob": blob} for name, blob in K.SPEC_PINS],
        "plan": plan,
        "modules": modules,
        "paths": paths,
        "totals": {
            "authored": K.FORM_ITEMS,
            "rw": K.RW_ITEMS,
            "math": K.MATH_ITEMS,
            "pretest": K.FORM_PRETEST,
            "path_presented": K.PATH_PRESENTED,
            "path_scored": K.PATH_SCORED,
            "path_minutes": K.PATH_MINUTES,
        },
    }


def generate_all() -> dict[str, dict[str, Any]]:
    """The five blueprint records, keyed by form id."""
    return {f"sat-{n}": build_form(n) for n in range(1, K.FORMS + 1)}


# -- YAML output -------------------------------------------------------------------------------

_PLAIN = re.compile(r"^[A-Za-z][A-Za-z0-9_./-]*$")
_NUMBER_LIKE = re.compile(r"^[0-9a-fA-FeE.+-]+$")
_RESERVED = {"true", "false", "null", "off", "on", "yes", "no", "y", "n", "~"}


def _scalar(value: Any) -> str:
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, int):
        return str(value)
    text = str(value)
    if _PLAIN.match(text) and text.lower() not in _RESERVED and not _NUMBER_LIKE.match(text):
        return text
    return json.dumps(text, ensure_ascii=False)


def _flow(value: Any) -> str:
    if isinstance(value, dict):
        return "{" + ", ".join(f"{key}: {_flow(item)}" for key, item in value.items()) + "}"
    if isinstance(value, list):
        return "[" + ", ".join(_flow(item) for item in value) + "]"
    return _scalar(value)


def dump_yaml(record: dict[str, Any]) -> str:
    """The canonical YAML text of a blueprint record: block at the top, one flow line per slot."""
    lines: list[str] = []
    for key, value in record.items():
        if key == "modules":
            lines.append("modules:")
            for module in value:
                first = True
                for name, item in module.items():
                    prefix = "  - " if first else "    "
                    first = False
                    if name == "slots":
                        lines.append(f"{prefix}slots:")
                        lines.extend(f"      - {_flow(slot)}" for slot in item)
                    else:
                        lines.append(f"{prefix}{name}: {_flow(item)}")
        elif isinstance(value, list):
            lines.append(f"{key}:")
            lines.extend(f"  - {_flow(item)}" for item in value)
        else:
            lines.append(f"{key}: {_flow(value)}")
    return "\n".join(lines) + "\n"


def write_forms(directory: Path) -> list[Path]:
    """Write sat-1.yaml to sat-5.yaml into `directory` (created if absent)."""
    directory.mkdir(parents=True, exist_ok=True)
    written = []
    for name, record in generate_all().items():
        path = directory / f"{name}.yaml"
        path.write_text(dump_yaml(record), encoding="utf-8")
        written.append(path)
    return written


# =================================================================================================
# Validator
# =================================================================================================


def derive_paths(plan: list[dict[str, Any]]) -> list[tuple[str, list[str]]]:
    """Walk the plan: a module is visited by every path so far, a route splits each path in two.

    Path ids are the branch letters taken so far (``l`` or ``u``), lower first, so the four paths
    come out as ll, lu, ul, uu.
    """
    walks: list[tuple[str, list[str]]] = [("", [])]
    for entry in plan:
        if entry["type"] == "module":
            walks = [(label, [*visited, entry["module"]]) for label, visited in walks]
        elif entry["type"] == "route":
            walks = [
                (label + letter, [*visited, entry[side]])
                for label, visited in walks
                for letter, side in (("l", "lower"), ("u", "upper"))
            ]
    return walks


def git_blob_id(content: bytes) -> str:
    """The git object id of a file's bytes."""
    return hashlib.sha1(b"blob %d\0" % len(content) + content).hexdigest()  # noqa: S324


def _mean(slots: list[dict[str, Any]]) -> Fraction:
    if not slots:
        return Fraction(0)
    return Fraction(sum(K.BAND_INDEX[slot["difficulty"]] for slot in slots), len(slots))


def _decimal(value: Fraction) -> str:
    return f"{float(value):.3f}"


def _scored(slots: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [slot for slot in slots if not slot["pretest"]]


class _FormCheck:
    """Collects the violations of one blueprint record that already passed the schema."""

    def __init__(self, data: dict[str, Any], stem: str | None, spec_root: Path | None) -> None:
        self.data = data
        self.name: str = data["form"]
        self.stem = stem
        self.spec_root = spec_root
        self.out: list[Violation] = []
        self.modules: dict[str, dict[str, Any]] = {}
        for module in data["modules"]:
            self.modules.setdefault(module["id"], module)
        self.paths = derive_paths(data["plan"])

    # -- plumbing ------------------------------------------------------------------------------

    def add(self, rule: str, where: str, measured: Any, limit: Any, note: str = "") -> None:
        self.out.append(Violation(rule, where, str(measured), str(limit), note))

    def at(self, module: str | None = None, position: int | None = None) -> str:
        where = self.name
        if module is not None:
            where += f"/{module}"
        if position is not None:
            where += f"/q{position:02d}"
        return where

    def template(self) -> list[tuple[str, dict[str, Any]]]:
        return [(mid, self.modules[mid]) for mid in K.MODULE_IDS if mid in self.modules]

    @staticmethod
    def fits(module_id: str, module: dict[str, Any]) -> bool:
        """Whether a module declares the section its id belongs to.

        The schema picks the slot shape by the declared section, the rules pick the section by the
        module id. When the two disagree the module shape is reported and the checks that read
        section-specific slot fields are skipped, because those fields may not exist.
        """
        return module["section"] == K.MODULE_SECTION[module_id]

    def path_slots(self, module_ids: list[str]) -> list[dict[str, Any]]:
        return [
            slot for mid in module_ids if mid in self.modules for slot in self.modules[mid]["slots"]
        ]

    # -- identity ------------------------------------------------------------------------------

    def identity(self) -> None:
        data = self.data
        if not re.match(K.FORM_ID_PATTERN, self.name):
            self.add("form id", self.name, self.name, f"sat-1 to sat-{K.FORMS}")
        elif self.stem is not None and self.stem != self.name:
            self.add("form id", self.name, f"form {self.name}", f"equal to file name {self.stem}")
        if data["edition"] != K.EDITION:
            self.add("form id", self.name, f"edition {data['edition']!r}", f"edition {K.EDITION!r}")
        pins = {(entry["file"], entry["blob"]) for entry in data["spec"]}
        if pins != set(K.SPEC_PINS) or len(data["spec"]) != len(K.SPEC_PINS):
            self.add(
                "spec pin",
                f"{self.name}/spec",
                f"{len(data['spec'])} pin(s) differ from the certified ids",
                "the certified object ids of docs/clean-room/wall-log.md",
            )
        if self.spec_root is not None:
            for file, blob in K.SPEC_PINS:
                path = self.spec_root / file
                if not path.is_file():
                    self.add("spec pin", f"{self.name}/spec", f"{file} absent", "present")
                    continue
                actual = git_blob_id(path.read_bytes())
                if actual != blob:
                    self.add(
                        "spec pin",
                        f"{self.name}/spec",
                        f"{file} is {actual}",
                        f"{blob} (review the blueprint against the revised file)",
                    )

    # -- plan ----------------------------------------------------------------------------------

    def plan(self) -> None:
        plan = self.data["plan"]
        kinds = [entry["type"] for entry in plan]
        if kinds != list(K.PLAN_TYPES):
            self.add("plan shape", f"{self.name}/plan", " ".join(kinds), " ".join(K.PLAN_TYPES))
        entries = [(i, e) for i, e in enumerate(plan) if e["type"] == "module"]
        for (index, entry), (source, _l, _u) in zip(entries, K.ROUTES, strict=False):
            if entry["module"] != source:
                self.add(
                    "plan shape", f"{self.name}/plan[{index}]", entry["module"], f"module {source}"
                )
        routes = [(i, e) for i, e in enumerate(plan) if e["type"] == "route"]
        for (index, entry), (source, _l, _u) in zip(routes, K.ROUTES, strict=False):
            if entry["source"] != source:
                self.add(
                    "plan shape", f"{self.name}/plan[{index}]", entry["source"], f"source {source}"
                )
        breaks = [(i, e) for i, e in enumerate(plan) if e["type"] == "break"]
        if len(breaks) != 1:
            self.add("break", f"{self.name}/plan", f"{len(breaks)} break(s)", "exactly 1")
        for index, entry in breaks:
            where = f"{self.name}/plan[{index}]"
            if entry["minutes"] != K.BREAK_MINUTES:
                self.add(
                    "break", where, f"{entry['minutes']} minutes", f"{K.BREAK_MINUTES} minutes"
                )
            if entry["skippable"] is not K.BREAK_SKIPPABLE:
                self.add("break", where, f"skippable {entry['skippable']}", "skippable true")
        self.routes(routes)
        self.module_use(plan)

    def routes(self, routes: list[tuple[int, dict[str, Any]]]) -> None:
        for index, entry in routes:
            where = f"{self.name}/plan[{index}]"
            source = self.modules.get(entry["source"])
            lower = self.modules.get(entry["lower"])
            upper = self.modules.get(entry["upper"])
            problems = []
            if source is None or source["stage"] != 1:
                problems.append(f"source {entry['source']} is not a defined stage-1 module")
            if entry["lower"] == entry["upper"]:
                problems.append("lower and upper are the same module")
            for side, module in (("lower", lower), ("upper", upper)):
                name = entry[side]
                if module is None:
                    problems.append(f"{side} {name} is not defined")
                    continue
                if module["stage"] != 2:
                    problems.append(f"{side} {name} is not a stage-2 module")
                if source is not None and module["section"] != source["section"]:
                    problems.append(f"{side} {name} is in another section than the source")
                if module["branch"] != side:
                    problems.append(f"{side} {name} has branch {module['branch']}")
            if problems:
                self.add(
                    "route alternative",
                    where,
                    "; ".join(problems),
                    "two different defined stage-2 modules of the source section, lower and upper",
                )
            if entry["rule"] != K.ROUTE_RULE:
                self.add("route alternative", where, str(entry["rule"]), str(K.ROUTE_RULE))
            if source is not None:
                derived = len(_scored(source["slots"]))
                if entry["scorable"] != derived:
                    self.add(
                        "scorable record",
                        where,
                        entry["scorable"],
                        derived,
                        f"the non-pretest slots of {entry['source']}",
                    )

    def module_use(self, plan: list[dict[str, Any]]) -> None:
        where = f"{self.name}/modules"
        order = [module["id"] for module in self.data["modules"]]
        if order != list(K.MODULE_IDS):
            self.add(
                "module use",
                where,
                "modules listed as " + " ".join(order),
                "modules listed in the order " + " ".join(K.MODULE_IDS),
            )
        counts = Counter(order)
        for module_id, count in sorted(counts.items()):
            if count > 1:
                self.add("module use", where, f"{module_id} defined {count} times", "once")
            if module_id not in K.MODULE_IDS:
                self.add(
                    "module use", where, f"unexpected module {module_id}", "the six SAT modules"
                )
        for module_id in K.MODULE_IDS:
            if module_id not in counts:
                self.add("module use", where, f"{module_id} not defined", "defined once")
        used: Counter[str] = Counter()
        for entry in plan:
            if entry["type"] == "module":
                used[entry["module"]] += 1
            elif entry["type"] == "route":
                used[entry["lower"]] += 1
                used[entry["upper"]] += 1
        for module_id in sorted(set(counts) | set(used)):
            if used[module_id] != 1:
                state = "unused" if module_id in counts and not used[module_id] else "used"
                if module_id not in counts:
                    state = "undefined but used"
                self.add(
                    "module use",
                    f"{self.name}/plan",
                    f"{module_id} {state} {used[module_id]} time(s)",
                    "used once by the plan",
                )

    # -- modules -------------------------------------------------------------------------------

    def module_rules(self) -> None:
        for module_id, module in self.template():
            section = K.MODULE_SECTION[module_id]
            where = self.at(module_id)
            actual = (module["section"], module["stage"], module["branch"])
            expected = (section, K.MODULE_STAGE[module_id], K.MODULE_BRANCH[module_id])
            if actual != expected:
                self.add(
                    "module shape", where, str(actual), str(expected), "section, stage, branch"
                )
            slots = module["slots"]
            if len(slots) != K.SECTION_SLOTS[section]:
                self.add("module size", where, len(slots), K.SECTION_SLOTS[section])
            if module["minutes"] != K.SECTION_MINUTES[section]:
                self.add("module minutes", where, module["minutes"], K.SECTION_MINUTES[section])
            self.tools(where, module, section)
            pretest = sum(1 for slot in slots if slot["pretest"])
            if pretest != K.PRETEST_PER_MODULE:
                self.add("pretest count", where, pretest, K.PRETEST_PER_MODULE)
            for position, slot in enumerate(slots, start=1):
                if slot["pretest"] and position in (1, len(slots)):
                    self.add(
                        "pretest position",
                        self.at(module_id, position),
                        f"pretest at {'first' if position == 1 else 'last'} slot",
                        "neither the first nor the last slot",
                    )
            if module["mix"] != _mix(slots):
                self.add("mix record", where, module["mix"], _mix(slots), "easy, medium, hard")

    def tools(self, where: str, module: dict[str, Any], section: str) -> None:
        expected = K.SECTION_TOOLS[section]
        calculator = module["tools"]["calculator"]
        pairs = (
            ("calculator mode", calculator["mode"], expected["calculator"]["mode"]),
            ("calculator onEnter", calculator["onEnter"], expected["calculator"]["onEnter"]),
            ("reference", module["tools"]["reference"], expected["reference"]),
            ("review", module["review"], K.MODULE_REVIEW),
            ("includes", module["includes"], []),
        )
        for field, value, limit in pairs:
            if value != limit:
                self.add("module tools", where, f"{field} {value}", f"{field} {limit}")

    def alternatives(self) -> None:
        for _source, lower_id, upper_id in K.ROUTES:
            lower, upper = self.modules.get(lower_id), self.modules.get(upper_id)
            if lower is None or upper is None:
                continue
            where = self.at(upper_id)
            if upper["minutes"] != lower["minutes"]:
                self.add(
                    "alternative match",
                    where,
                    f"{upper['minutes']} minutes",
                    f"{lower['minutes']} minutes as {lower_id}",
                )
            if len(upper["slots"]) != len(lower["slots"]):
                self.add(
                    "alternative match",
                    where,
                    f"{len(upper['slots'])} slots",
                    f"{len(lower['slots'])} slots as {lower_id}",
                )
            if upper["tools"] != lower["tools"]:
                self.add("alternative match", where, "tools differ", f"tools as {lower_id}")
            self.twins(lower_id, upper_id, lower, upper)

    def twins(
        self, lower_id: str, upper_id: str, lower: dict[str, Any], upper: dict[str, Any]
    ) -> None:
        fields = ("domain", "skill", "format", "pretest", "subject_area", "calculator_use")
        strict = 0
        pairs = list(zip(lower["slots"], upper["slots"], strict=False))
        for position, (low, high) in enumerate(pairs, start=1):
            where = self.at(upper_id, position)
            for field in fields:
                if low.get(field) != high.get(field):
                    self.add(
                        "twin slot",
                        where,
                        f"{field} {high.get(field)}",
                        f"{field} {low.get(field)} as {lower_id}",
                    )
            for part in ("kind", "graphic"):
                if low["stimulus"][part] != high["stimulus"][part]:
                    self.add(
                        "twin slot",
                        where,
                        f"stimulus {part} {high['stimulus'][part]}",
                        f"stimulus {part} {low['stimulus'][part]} as {lower_id}",
                    )
            low_index, high_index = (
                K.BAND_INDEX[low["difficulty"]],
                K.BAND_INDEX[high["difficulty"]],
            )
            if high_index < low_index:
                self.add(
                    "twin difficulty",
                    where,
                    high["difficulty"],
                    f"not below {low['difficulty']} as {lower_id}",
                )
            strict += high_index > low_index
        if pairs and strict * 100 < K.TWIN_STRICT_MIN_PERCENT * len(pairs):
            self.add(
                "twin difficulty",
                self.at(upper_id),
                f"strictly higher at {strict} of {len(pairs)} positions",
                f"at least {K.TWIN_STRICT_MIN_PERCENT}%",
            )

    # -- difficulty ----------------------------------------------------------------------------

    def difficulty(self) -> None:
        low_pct, high_pct = K.FIRST_MEAN_HUNDREDTHS
        for source, _l, _u in K.ROUTES:
            module = self.modules.get(source)
            if module is None:
                continue
            slots = module["slots"]
            where = self.at(source)
            for band in K.BANDS:
                count = sum(1 for slot in slots if slot["difficulty"] == band)
                if count * 100 < K.FIRST_BAND_MIN_PERCENT * len(slots):
                    self.add(
                        "routing mix",
                        where,
                        f"{count} {band} of {len(slots)}",
                        f"each band at least {K.FIRST_BAND_MIN_PERCENT}%",
                    )
            mean = _mean(slots)
            if not Fraction(low_pct, 100) <= mean <= Fraction(high_pct, 100):
                self.add(
                    "routing mix",
                    where,
                    _decimal(mean),
                    f"{low_pct / 100:.2f} to {high_pct / 100:.2f}",
                )
            scored = _scored(slots)
            for band in K.BANDS:
                count = sum(1 for slot in scored if slot["difficulty"] == band)
                if count < K.FIRST_SCORED_BAND_MIN:
                    self.add(
                        "routing scored mix",
                        where,
                        f"{count} scored {band}",
                        f"at least {K.FIRST_SCORED_BAND_MIN}",
                    )
        for source, lower_id, upper_id in K.ROUTES:
            self.branch_mix(lower_id, "easy", "hard")
            self.branch_mix(upper_id, "hard", "easy")
            self.branch_gap(source, lower_id, upper_id)

    def branch_mix(self, module_id: str, major: str, minor: str) -> None:
        module = self.modules.get(module_id)
        if module is None:
            return
        slots = module["slots"]
        total = len(slots)
        major_count = sum(1 for slot in slots if slot["difficulty"] == major)
        minor_count = sum(1 for slot in slots if slot["difficulty"] == minor)
        where = self.at(module_id)
        if major_count * 100 < K.BRANCH_MAJOR_MIN_PERCENT * total:
            self.add(
                "branch mix",
                where,
                f"{major_count} {major} of {total}",
                f"{major} at least {K.BRANCH_MAJOR_MIN_PERCENT}%",
            )
        if minor_count < 1 or minor_count * 100 > K.BRANCH_MINOR_MAX_PERCENT * total:
            self.add(
                "branch mix",
                where,
                f"{minor_count} {minor} of {total}",
                f"{minor} from 1 slot to {K.BRANCH_MINOR_MAX_PERCENT}%",
            )

    def branch_gap(self, source_id: str, lower_id: str, upper_id: str) -> None:
        source, lower, upper = (self.modules.get(m) for m in (source_id, lower_id, upper_id))
        if source is None or lower is None or upper is None:
            return
        floor = Fraction(*K.BRANCH_GAP_MIN)
        for label, pick in (("presented", lambda s: s), ("scored", _scored)):
            first = _mean(pick(source["slots"]))
            low = _mean(pick(lower["slots"]))
            high = _mean(pick(upper["slots"]))
            where = self.at(upper_id)
            if not low < first < high:
                self.add(
                    "branch gap",
                    where,
                    f"{label} means lower {_decimal(low)}, first {_decimal(first)}, "
                    f"upper {_decimal(high)}",
                    "lower below first below upper",
                )
            if high - low < floor:
                self.add(
                    "branch gap",
                    where,
                    f"{label} gap {_decimal(high - low)}",
                    f"upper minus lower at least {_decimal(floor)}",
                )

    # -- slots ---------------------------------------------------------------------------------

    def slot_rules(self) -> None:
        seen: dict[str, str] = {}
        for module_id, module in self.template():
            section = K.MODULE_SECTION[module_id]
            for position, slot in enumerate(module["slots"], start=1):
                where = self.at(module_id, position)
                self.slot_id(where, module_id, position, slot, seen)
                self.taxonomy(where, section, slot)
                allowed = K.RW_FORMATS if section == "rw" else K.FORMATS
                if slot["format"] not in allowed:
                    self.add("format", where, slot["format"], " or ".join(allowed))
                self.stimulus(where, section, slot)
                low, high = K.SLOT_SECONDS_RANGE
                if not low <= slot["seconds"] <= high:
                    self.add(
                        "timing", where, f"{slot['seconds']} seconds", f"{low} to {high} seconds"
                    )
                if section == "math" and self.fits(module_id, module):
                    self.math_slot(where, slot)
            self.order(module_id, section, module["slots"])
            self.module_content(module_id, section, module, fits=self.fits(module_id, module))

    def slot_id(
        self, where: str, module_id: str, position: int, slot: dict[str, Any], seen: dict[str, str]
    ) -> None:
        expected = f"{self.name}-{module_id}-q{position:02d}"
        if slot["id"] != expected:
            self.add("slot ids", where, slot["id"], expected)
        if slot["number"] != position:
            self.add("slot ids", where, f"number {slot['number']}", f"number {position}")
        if slot["id"] in seen:
            self.add(
                "slot ids", where, f"{slot['id']} repeated", f"unique (first at {seen[slot['id']]})"
            )
        seen.setdefault(slot["id"], where)

    def taxonomy(self, where: str, section: str, slot: dict[str, Any]) -> None:
        skill, domain = slot["skill"], slot["domain"]
        if skill not in K.SKILL_IDS:
            self.add("taxonomy", where, f"skill {skill}", "one of the 30 certified skill ids")
        elif _domain(skill) != domain:
            self.add(
                "taxonomy", where, f"{skill} under {domain}", f"{skill} under {_domain(skill)}"
            )
        if domain not in K.SECTION_DOMAINS[section]:
            self.add("taxonomy", where, f"domain {domain}", f"a {section} domain")
        if skill in K.SKILL_IDS and not skill.startswith("RW-") == (section == "rw"):
            self.add("taxonomy", where, f"skill {skill}", f"a {section} skill")

    def stimulus(self, where: str, section: str, slot: dict[str, Any]) -> None:
        kind, graphic = slot["stimulus"]["kind"], slot["stimulus"]["graphic"]
        skill = slot["skill"]
        if section == "rw":
            expected_kind = (
                "paired-text"
                if skill == K.RW_PAIRED_SKILL
                else "notes"
                if skill == K.RW_NOTES_SKILL
                else "text"
            )
            if kind != expected_kind:
                self.add("stimulus", where, f"kind {kind}", f"kind {expected_kind} for {skill}")
            if graphic != "none" and (skill != K.RW_GRAPHIC_SKILL or graphic not in K.RW_GRAPHICS):
                self.add(
                    "stimulus",
                    where,
                    f"graphic {graphic} on {skill}",
                    f"a table, bar or line graph, on {K.RW_GRAPHIC_SKILL} only",
                )
        else:
            if kind not in K.MATH_STIMULUS_KINDS:
                self.add("stimulus", where, f"kind {kind}", " or ".join(K.MATH_STIMULUS_KINDS))
            if graphic != "none" and graphic not in K.MATH_GRAPHICS:
                self.add("stimulus", where, f"graphic {graphic}", ", ".join(K.MATH_GRAPHICS))

    def math_slot(self, where: str, slot: dict[str, Any]) -> None:
        skill, use, fmt = slot["skill"], slot["calculator_use"], slot["format"]
        if fmt == "spr" and skill in K.SPR_INELIGIBLE:
            self.add(
                "SPR eligibility",
                where,
                f"spr on {skill}",
                f"no spr on {', '.join(K.SPR_INELIGIBLE)}",
            )
        if use == "fit" and (skill != K.FIT_SKILL or fmt != "choice-4"):
            self.add(
                "calculator use",
                where,
                f"fit on {skill} ({fmt})",
                f"fit only on {K.FIT_SKILL}, choice-4 only",
            )

    def order(self, module_id: str, section: str, slots: list[dict[str, Any]]) -> None:
        if section == "rw":
            self.rw_order(module_id, slots)
            return
        previous = None
        for position, slot in enumerate(slots, start=1):
            index = K.BAND_INDEX[slot["difficulty"]]
            if previous is not None and index < previous:
                self.add(
                    "order",
                    self.at(module_id, position),
                    f"{slot['difficulty']} after a harder slot",
                    "difficulty never decreases across the module",
                )
            previous = index
            if position > K.MATH_MAX_DOMAIN_RUN:
                run = slots[position - 1 - K.MATH_MAX_DOMAIN_RUN : position]
                if len({s["domain"] for s in run}) == 1:
                    self.add(
                        "order",
                        self.at(module_id, position),
                        f"{K.MATH_MAX_DOMAIN_RUN + 1} consecutive {slot['domain']} slots",
                        f"at most {K.MATH_MAX_DOMAIN_RUN} in a row",
                    )

    def rw_order(self, module_id: str, slots: list[dict[str, Any]]) -> None:
        closed: set[str] = set()
        last_rank = -1
        for position, slot in enumerate(slots, start=1):
            skill = slot["skill"]
            where = self.at(module_id, position)
            before = slots[position - 2]["skill"] if position > 1 else None
            if skill != before:
                if skill in closed:
                    self.add(
                        "order",
                        where,
                        f"{skill} resumes after another skill",
                        "one group per skill",
                    )
                if before is not None:
                    closed.add(before)
                if skill not in K.RW_ORDER:
                    self.add("order", where, f"skill {skill}", "a Reading and Writing skill")
                else:
                    rank = K.RW_ORDER.index(skill)
                    if rank < last_rank:
                        self.add(
                            "order", where, f"{skill} out of group order", " then ".join(K.RW_ORDER)
                        )
                    last_rank = max(last_rank, rank)
            elif K.BAND_INDEX[slot["difficulty"]] < K.BAND_INDEX[slots[position - 2]["difficulty"]]:
                self.add(
                    "order",
                    where,
                    f"{slot['difficulty']} after a harder slot of {skill}",
                    "difficulty never decreases inside a skill group",
                )

    def module_content(
        self, module_id: str, section: str, module: dict[str, Any], *, fits: bool = True
    ) -> None:
        slots = module["slots"]
        where = self.at(module_id)
        counts = Counter(slot["domain"] for slot in slots)
        expected = dict(zip(K.SECTION_DOMAINS[section], K.MODULE_DOMAINS[module_id], strict=True))
        for domain, count in expected.items():
            if counts[domain] != count:
                self.add("module domain", where, f"{counts[domain]} {domain}", f"{count} {domain}")
        if not fits:
            pass  # reported as a module shape violation; the section-specific fields are absent
        elif section == "rw":
            self.rw_content(module_id, slots)
        else:
            self.math_content(module_id, slots)
        total = sum(slot["seconds"] for slot in slots)
        low, high = K.MODULE_SECONDS_PERCENT
        budget = module["minutes"] * 60
        if not budget * low <= total * 100 <= budget * high:
            self.add(
                "timing",
                where,
                f"{total} seconds planned",
                f"{low}% to {high}% of {budget} seconds",
            )

    def rw_content(self, module_id: str, slots: list[dict[str, Any]]) -> None:
        where = self.at(module_id)
        graphics = sum(1 for slot in slots if slot["stimulus"]["graphic"] != "none")
        low, high = K.RW_GRAPHIC_RANGE
        if not low <= graphics <= high:
            self.add("graphic count", where, f"{graphics} graphic slot(s)", f"{low} to {high}")
        areas = Counter(slot["subject_area"] for slot in slots)
        low, high = K.LITERATURE_RANGE
        if not low <= areas["literature"] <= high:
            self.add("subject area", where, f"{areas['literature']} literature", f"{low} to {high}")
        for area in K.SUBJECT_AREAS:
            if areas[area] < K.AREA_MIN:
                self.add("subject area", where, f"{areas[area]} {area}", f"at least {K.AREA_MIN}")
        for position, slot in enumerate(slots, start=1):
            area = slot["subject_area"]
            if area == "literature" and slot["skill"] not in K.LITERATURE_SKILLS:
                self.add(
                    "subject area",
                    self.at(module_id, position),
                    f"literature on {slot['skill']}",
                    f"literature only on {', '.join(K.LITERATURE_SKILLS)}",
                )
            if slot["stimulus"]["graphic"] != "none" and area not in K.GRAPHIC_AREAS:
                self.add(
                    "subject area",
                    self.at(module_id, position),
                    f"{area} with a graphic",
                    " or ".join(K.GRAPHIC_AREAS),
                )

    def math_content(self, module_id: str, slots: list[dict[str, Any]]) -> None:
        where = self.at(module_id)
        graphics = {slot["stimulus"]["graphic"] for slot in slots}
        for graphic in K.MATH_GRAPHICS:
            if graphic not in graphics:
                self.add("graphic count", where, f"no {graphic} slot", f"at least one {graphic}")
        if not any(slot["calculator_use"] == "graph" for slot in slots):
            self.add("calculator use", where, "no graph slot", "at least one graph slot")
        context = sum(1 for slot in slots if slot["stimulus"]["kind"] == "context")
        if context != K.MATH_CONTEXT_PER_MODULE:
            self.add("stimulus", where, f"{context} context slots", f"{K.MATH_CONTEXT_PER_MODULE}")
        spr = sum(1 for slot in slots if slot["format"] == "spr")
        if module_id in K.SPR_PER_MODULE and spr != K.SPR_PER_MODULE[module_id]:
            self.add("path SPR", where, f"{spr} spr slots", f"{K.SPR_PER_MODULE[module_id]}")
        spr_pretest = sum(1 for slot in slots if slot["format"] == "spr" and slot["pretest"])
        wanted = K.SPR_PRETEST_PER_MODULE.get(module_id)
        if wanted is not None and spr_pretest != wanted:
            self.add(
                "SPR pretest",
                where,
                f"{spr_pretest} spr pretest slot(s)",
                f"{wanted} (one spr pretest on a path, in m1 only)",
            )

    # -- records and paths ---------------------------------------------------------------------

    def path_rules(self) -> None:
        recorded = [(entry["id"], entry["modules"]) for entry in self.data["paths"]]
        expected = [(label, visited) for label, visited in self.paths]
        if recorded != expected:
            self.add(
                "path enumeration",
                f"{self.name}/paths",
                "; ".join(f"{i} {' '.join(m)}" for i, m in recorded),
                "; ".join(f"{i} {' '.join(m)}" for i, m in expected),
                "the plan's four paths in order ll, lu, ul, uu",
            )
        self.path_table(recorded)
        signatures = []
        presented_totals, scored_totals, minute_totals = [], [], []
        for label, visited in self.paths:
            where = f"{self.name}/path {label}"
            slots = self.path_slots(visited)
            scored = _scored(slots)
            minutes = sum(self.modules[m]["minutes"] for m in visited if m in self.modules)
            presented_totals.append(len(slots))
            scored_totals.append(len(scored))
            minute_totals.append(minutes)
            self.path_counts(where, visited, slots, scored, minutes)
            signatures.append(self.path_domains(where, slots, scored))
        self.totals_record(presented_totals, scored_totals, minute_totals)
        if signatures:
            for (label, _v), signature in zip(self.paths, signatures, strict=True):
                if signature != signatures[0]:
                    self.add(
                        "path equality",
                        f"{self.name}/path {label}",
                        "domain, skill or format counts differ",
                        f"the counts of path {self.paths[0][0]}",
                    )

    def path_table(self, recorded: list[tuple[str, list[str]]]) -> None:
        """The four ordered module tuples and their coverage, against the written-out table.

        Nothing here calls ``derive_paths``: the plan's walk and the recorded paths are both
        compared to ``K.PATH_TABLE``, so a derivation that repeats a path cannot agree with itself.
        """
        table = [(label, list(modules)) for label, modules in K.PATH_TABLE]
        walked = [(label, list(visited)) for label, visited in self.paths]
        if walked != table:
            self.add(
                "path enumeration",
                f"{self.name}/plan",
                "; ".join(f"{i} {' '.join(m)}" for i, m in walked),
                "; ".join(f"{i} {' '.join(m)}" for i, m in table),
                "the plan must walk to the four fixed module tuples",
            )
        if recorded != table:
            self.add(
                "path enumeration",
                f"{self.name}/paths",
                "; ".join(f"{i} {' '.join(m)}" for i, m in recorded),
                "; ".join(f"{i} {' '.join(m)}" for i, m in table),
                "the four fixed module tuples in order ll, lu, ul, uu",
            )
        where = f"{self.name}/paths"
        visits = Counter(module for _label, modules in recorded for module in modules)
        for module_id in K.MODULE_IDS:
            if visits[module_id] != K.MODULE_COVERAGE[module_id]:
                self.add(
                    "path coverage",
                    where,
                    f"{module_id} on {visits[module_id]} path(s)",
                    f"{module_id} on {K.MODULE_COVERAGE[module_id]} path(s)",
                )
        covered: Counter[str] = Counter()
        for _label, modules in recorded:
            for module_id in modules:
                if module_id in self.modules:
                    covered.update(slot["id"] for slot in self.modules[module_id]["slots"])
        for module_id in K.MODULE_IDS:
            module = self.modules.get(module_id)
            wrong = [
                slot["id"]
                for slot in (module["slots"] if module else [])
                if covered[slot["id"]] != K.MODULE_COVERAGE[module_id]
            ]
            if wrong:
                self.add(
                    "path coverage",
                    self.at(module_id),
                    f"{len(wrong)} item id(s) off the coverage, first {wrong[0]}",
                    f"every id of {module_id} on {K.MODULE_COVERAGE[module_id]} path(s)",
                )
        if len(covered) != K.FORM_ITEMS:
            self.add("path coverage", where, f"{len(covered)} distinct item ids", f"{K.FORM_ITEMS}")
        references = sum(covered.values())
        if references != len(K.PATH_TABLE) * K.PATH_PRESENTED:
            self.add(
                "path coverage",
                where,
                f"{references} item visits",
                f"{len(K.PATH_TABLE)} paths x {K.PATH_PRESENTED} items",
            )

    def path_counts(
        self,
        where: str,
        visited: list[str],
        slots: list[dict[str, Any]],
        scored: list[dict[str, Any]],
        minutes: int,
    ) -> None:
        rw = [s for s in slots if s["domain"].startswith("RW-")]
        rw_scored = [s for s in scored if s["domain"].startswith("RW-")]
        checks = (
            ("presented", len(slots), K.PATH_PRESENTED),
            ("presented Reading and Writing", len(rw), K.PATH_RW_PRESENTED),
            ("presented Math", len(slots) - len(rw), K.PATH_MATH_PRESENTED),
            ("scored", len(scored), K.PATH_SCORED),
            ("scored Reading and Writing", len(rw_scored), K.PATH_RW_SCORED),
            ("scored Math", len(scored) - len(rw_scored), K.PATH_MATH_SCORED),
            ("pretest", len(slots) - len(scored), K.PATH_PRETEST),
            ("minutes", minutes, K.PATH_MINUTES),
        )
        for label, value, limit in checks:
            if value != limit:
                self.add("path count", where, f"{value} {label}", f"{limit} {label}")
        spr = sum(1 for s in slots if s["format"] == "spr")
        spr_scored = sum(1 for s in scored if s["format"] == "spr")
        if spr != K.PATH_SPR_PRESENTED:
            self.add("path SPR", where, f"{spr} presented spr", f"{K.PATH_SPR_PRESENTED}")
        if spr_scored != K.PATH_SPR_SCORED:
            self.add("path SPR", where, f"{spr_scored} scored spr", f"{K.PATH_SPR_SCORED}")
        skills = Counter(s["skill"] for s in slots)
        for skill in K.SKILL_IDS:
            if skills[skill] < 1:
                self.add("path skill", where, f"{skill} absent", "every skill at least once")
            elif skills[skill] > K.PATH_SKILL_MAX:
                self.add(
                    "path skill",
                    where,
                    f"{skill} {skills[skill]} times",
                    f"at most {K.PATH_SKILL_MAX}",
                )

    def path_domains(
        self, where: str, slots: list[dict[str, Any]], scored: list[dict[str, Any]]
    ) -> tuple[Any, ...]:
        presented = Counter(s["domain"] for s in slots)
        scored_counts = Counter(s["domain"] for s in scored)
        for domain in (*K.RW_DOMAINS, *K.MATH_DOMAINS):
            if presented[domain] != K.PATH_DOMAINS_PRESENTED[domain]:
                self.add(
                    "path domain",
                    where,
                    f"{presented[domain]} presented {domain}",
                    f"{K.PATH_DOMAINS_PRESENTED[domain]} presented {domain}",
                )
            if scored_counts[domain] != K.PATH_DOMAINS_SCORED[domain]:
                self.add(
                    "path domain",
                    where,
                    f"{scored_counts[domain]} scored {domain}",
                    f"{K.PATH_DOMAINS_SCORED[domain]} scored {domain}",
                )
        return (
            tuple(sorted(presented.items())),
            tuple(sorted(scored_counts.items())),
            tuple(sorted(Counter(s["skill"] for s in slots).items())),
            tuple(sorted(Counter(s["skill"] for s in scored).items())),
            tuple(sorted(Counter(s["format"] for s in slots).items())),
            tuple(sorted(Counter(s["format"] for s in scored).items())),
        )

    def totals_record(self, presented: list[int], scored: list[int], minutes: list[int]) -> None:
        template = [module for _, module in self.template()]
        slots = [slot for module in template for slot in module["slots"]]
        rw = sum(len(m["slots"]) for m in template if m["section"] == "rw")
        values = {
            "authored": len(slots),
            "rw": rw,
            "math": len(slots) - rw,
            "pretest": sum(1 for slot in slots if slot["pretest"]),
            "path_presented": presented[0] if len(set(presented)) == 1 else None,
            "path_scored": scored[0] if len(set(scored)) == 1 else None,
            "path_minutes": minutes[0] if len(set(minutes)) == 1 else None,
        }
        for field, derived in values.items():
            recorded = self.data["totals"][field]
            if derived is None:
                self.add(
                    "totals record",
                    f"{self.name}/totals",
                    f"{field} {recorded}",
                    f"{field} varies by path",
                )
            elif recorded != derived:
                self.add(
                    "totals record",
                    f"{self.name}/totals",
                    f"{field} {recorded}",
                    f"{field} {derived}",
                )

    def run(self) -> list[Violation]:
        self.identity()
        self.plan()
        self.module_rules()
        self.alternatives()
        self.difficulty()
        self.slot_rules()
        self.path_rules()
        for path_id, visited in self.paths:
            slots = self.path_slots(visited)
            if not any(s.get("calculator_use") == "fit" for s in slots):
                self.add(
                    "calculator use",
                    f"{self.name}/path {path_id}",
                    "no fit slot",
                    "at least one fit slot",
                )
        return self.out


def _schema_problems(label: str, data: Any) -> list[Violation]:
    return schema_violations(Path(label), "sat-blueprint", data)  # type: ignore[arg-type]


def check_form(
    data: Any, *, stem: str | None = None, spec_root: Path | None = REPO
) -> list[Violation]:
    """All violations of one blueprint record. `stem` is the file name without its suffix.

    With a schema failure the record cannot be walked safely, so only the schema violations
    return. `spec_root` is the repository root holding specs/sat/ for the spec pin; None skips
    the file test.
    """
    label = stem or (data.get("form") if isinstance(data, dict) else None) or "blueprint"
    problems = _schema_problems(str(label), data)
    if problems:
        return sort_violations(problems)
    return sort_violations(_FormCheck(data, stem, spec_root).run())


# -- the batch ---------------------------------------------------------------------------------


def _signature(data: dict[str, Any]) -> tuple[Any, ...]:
    """The slot signature of a form, canonical by module id (the list order does not matter)."""
    return tuple(
        sorted(
            (
                module["id"],
                tuple(
                    (s["skill"], s["difficulty"], s["pretest"], s["format"])
                    for s in module["slots"]
                ),
            )
            for module in data["modules"]
        )
    )


def _pretest_positions(data: dict[str, Any]) -> tuple[Any, ...]:
    return tuple(
        sorted(
            (module["id"], tuple(i for i, s in enumerate(module["slots"], 1) if s["pretest"]))
            for module in data["modules"]
            if module["id"] in ("r1", "r2-lower", "m1", "m2-lower")
        )
    )


def check_batch(forms: dict[str, dict[str, Any]], expected: int = K.FORMS) -> list[Violation]:
    """The rules across forms. `forms` maps form id to a record that passed the schema."""
    found: list[Violation] = []
    names = sorted(forms)
    if len(names) > expected:
        found.append(Violation("form ids", "batch", f"{len(names)} forms", f"at most {expected}"))
    if expected == K.FORMS:
        for number in range(1, K.FORMS + 1):
            if f"sat-{number}" not in forms:
                found.append(
                    Violation("form ids", "batch", f"sat-{number} absent", "sat-1 to sat-5")
                )
    for name in names:
        if not re.match(K.FORM_ID_PATTERN, name):
            found.append(Violation("form ids", name, name, f"sat-1 to sat-{K.FORMS}"))
    # Only forms whose records can be walked take part in the count rules.
    present = [forms[name] for name in names]
    if len(names) == K.FORMS and expected == K.FORMS:
        slots = [s for form in present for module in form["modules"] for s in module["slots"]]
        ids = [s["id"] for s in slots]
        rw = sum(
            1
            for module_form in present
            for m in module_form["modules"]
            if m["section"] == "rw"
            for _ in m["slots"]
        )
        counts = (
            ("slots", len(slots), K.BATCH_ITEMS),
            ("unique ids", len(set(ids)), K.BATCH_ITEMS),
            ("Reading and Writing", rw, K.BATCH_RW),
            ("Math", len(slots) - rw, K.BATCH_MATH),
            ("pretest", sum(1 for s in slots if s["pretest"]), K.BATCH_PRETEST),
            ("paths", sum(len(form["paths"]) for form in present), K.BATCH_PATHS),
        )
        for label, value, limit in counts:
            if value != limit:
                found.append(
                    Violation("batch totals", "batch", f"{value} {label}", f"{limit} {label}")
                )
    for index, first in enumerate(names):
        for second in names[index + 1 :]:
            if _signature(forms[first]) == _signature(forms[second]):
                found.append(
                    Violation(
                        "form distinct",
                        f"{first}, {second}",
                        "same slot signature",
                        "different forms",
                    )
                )
            elif _pretest_positions(forms[first]) == _pretest_positions(forms[second]):
                found.append(
                    Violation(
                        "form distinct",
                        f"{first}, {second}",
                        "same pretest positions",
                        "different positions",
                    )
                )
    if present:
        reference = {m["id"]: m["mix"] for m in present[0]["modules"]}
        for name in names[1:]:
            mixes = {m["id"]: m["mix"] for m in forms[name]["modules"]}
            if mixes != reference:
                found.append(
                    Violation(
                        "form parity", name, "module mixes differ", f"the mixes of {names[0]}"
                    )
                )
    if len(names) == K.FORMS and expected == K.FORMS:
        stage_one: Counter[str] = Counter()
        for form in present:
            skills = {s["skill"] for m in form["modules"] if m["stage"] == 1 for s in m["slots"]}
            stage_one.update(skills)
        for skill in K.SKILL_IDS:
            if stage_one[skill] < K.ROUTING_COVERAGE_FORMS:
                found.append(
                    Violation(
                        "routing coverage",
                        skill,
                        f"in a stage-1 module of {stage_one[skill]} form(s)",
                        f"at least {K.ROUTING_COVERAGE_FORMS} forms",
                    )
                )
    return sort_violations(found)


def load_form(path: Path) -> tuple[Any, list[Violation]]:
    """Strictly load one blueprint file; a parse error is reported as the rule `load`.

    A load failure and a successfully parsed null (an empty file, ``null``, ``~``, only comments)
    are different things: the first returns a violation, the second returns ``None`` data and no
    violation, and the caller must still run the schema on it.
    """
    try:
        return load_yaml(path), []
    except LoadError as error:
        return None, [Violation("load", path.stem, "unreadable", "strict YAML", str(error))]


def check_root(
    root: Path, *, spec_root: Path | None = REPO, expected: int = K.FORMS
) -> tuple[list[Violation], int]:
    """Check sat-1.yaml to sat-5.yaml in `root`. Returns (violations, number of forms read).

    Never writes. A missing or unreadable form is a violation: there is no partial success.
    """
    violations: list[Violation] = []
    good: dict[str, dict[str, Any]] = {}
    read = 0
    for number in range(1, expected + 1):
        stem = f"sat-{number}"
        path = root / f"{stem}.yaml"
        if not path.is_file():
            violations.append(Violation("form ids", stem, f"{path} absent", "one file per form"))
            continue
        data, problems = load_form(path)
        violations += problems
        if problems:
            continue
        read += 1
        found = check_form(data, stem=stem, spec_root=spec_root)
        violations += found
        if not found:
            good[stem] = data
    extras = sorted(
        p.stem
        for p in root.glob("*.yaml")
        if p.stem not in {f"sat-{n}" for n in range(1, expected + 1)}
    )
    for extra in extras:
        violations.append(
            Violation("form ids", extra, f"{extra}.yaml", f"only sat-1 to sat-{expected}")
        )
    if len(good) == expected:
        violations += check_batch(good, expected)
    return sort_violations(violations), read
