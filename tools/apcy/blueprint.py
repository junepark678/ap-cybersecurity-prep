"""Blueprint rules.

`apcy blueprint check` runs `check_exam` on each blueprint and `check_batch` across them.
The rule values are in blueprint_constants.py; the written rules are in
docs/drafting/blueprint-rules.md. Every violation names its rule, the measured value and the limit.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from itertools import combinations
from pathlib import Path
from typing import Any

from apcy import blueprint_constants as K
from apcy.framework import _children, _text
from apcy.keyrules import Grid, distance_violations, grid_violations, make_grid
from apcy.rulelib import Violation, check_range, span
from apcy.schemas import _leaf, format_path, validator
from apcy.yamlio import LoadError, load_yaml

FRAMEWORK_DIR = Path("specs/framework")
FIXTURE_INDEX = Path("blueprints/fixtures/index.yaml")
VOCAB_PATH = Path("blueprints/vocab.yaml")
BLUEPRINT_DIR = Path("blueprints")


# -- the framework index (ids only) ---------------------------------------------------------------


@dataclass
class Index:
    """Learning-objective and essential-knowledge ids with their parents."""

    source: str
    topic_unit: dict[str, str] = field(default_factory=dict)
    lo_topic: dict[str, str] = field(default_factory=dict)
    ek_lo: dict[str, str] = field(default_factory=dict)
    skills: set[str] = field(default_factory=set)


def _read_skills(data: Any, index: Index) -> None:
    for skill in _children(data if isinstance(data, dict) else {}, "skills"):
        skill_id = _text(skill.get("id"))
        if skill_id is not None:
            index.skills.add(skill_id)


def _read_unit(data: Any, index: Index) -> None:
    top = data if isinstance(data, dict) else {}
    unit = top["unit"] if isinstance(top.get("unit"), dict) else top
    unit_id = _text(unit.get("id"))
    for topic in _children(top, "topics") or _children(unit, "topics"):
        topic_id = _text(topic.get("id"))
        if topic_id is None or unit_id is None:
            continue
        index.topic_unit[topic_id] = unit_id
        for lo in _children(topic, "learning_objectives", "los"):
            lo_id = _text(lo.get("id"))
            if lo_id is None:
                continue
            index.lo_topic[lo_id] = topic_id
            for ek in _children(lo, "essential_knowledge", "eks"):
                ek_id = _text(ek.get("id"))
                if ek_id is not None:
                    index.ek_lo[ek_id] = lo_id


def read_index(path: Path) -> Index:
    """Read a directory of unit-N.yaml files (specs/framework) or one file with a `units` list."""
    index = Index(source=str(path))
    if path.is_dir():
        for number in range(1, K.EXAMS + 1):
            unit_file = path / f"unit-{number}.yaml"
            if unit_file.exists():
                _read_unit(load_yaml(unit_file), index)
        if (path / "skills.yaml").exists():
            _read_skills(load_yaml(path / "skills.yaml"), index)
    else:
        data = load_yaml(path)
        for unit in _children(data if isinstance(data, dict) else {}, "units"):
            _read_unit(unit, index)
        _read_skills(data, index)
    return index


def valid_skill(index: Index, skill: str) -> bool:
    """A skill id of the index; without skill ids in the index, any category 1-4 and letter A-D."""
    if index.skills:
        return skill in index.skills
    return len(skill) == 3 and skill[0] in "1234" and skill[2] in K.SKILL_LETTERS


def default_index_path() -> Path:
    """The framework index when all five unit files exist, otherwise the fixture index."""
    if all((FRAMEWORK_DIR / f"unit-{n}.yaml").exists() for n in range(1, 6)):
        return FRAMEWORK_DIR
    return FIXTURE_INDEX


# -- loading ---------------------------------------------------------------------------------------


_UNEXPECTED = re.compile(r"\((.*?) (?:was|were) unexpected\)")


def _shorten(value: Any) -> str:
    text = repr(value)
    return text if len(text) <= 60 else text[:57] + "..."


def schema_violations(path: Path, name: str, data: Any) -> list[Violation]:
    """Schema failures as rule diagnostics: the rule `schema`, the measured value and the limit."""
    if isinstance(data, dict) and "schema_version" in data and data["schema_version"] != 1:
        return [
            Violation("schema", f"{path} schema_version", _shorten(data["schema_version"]), "1")
        ]
    found: list[Violation] = []
    for error in validator(name).iter_errors(data):
        leaf = _leaf(error) if error.validator in ("anyOf", "oneOf") else error
        where = f"{path} {format_path(list(leaf.absolute_path) or list(error.absolute_path))}"
        kind = leaf.validator
        if kind == "required":
            instance = leaf.instance if isinstance(leaf.instance, dict) else {}
            for field_name in leaf.validator_value:
                if field_name not in instance:
                    found.append(
                        Violation("schema", f"{where}.{field_name}", "absent", "a required field")
                    )
            continue
        if kind == "additionalProperties":
            match = _UNEXPECTED.search(leaf.message)
            extra = match.group(1) if match else _shorten(leaf.instance)
            found.append(
                Violation("schema", where, f"unknown field {extra}", "documented fields only")
            )
            continue
        limit = f"{kind} {_shorten(leaf.validator_value)}"
        found.append(Violation("schema", where, _shorten(leaf.instance), limit))
    found.sort(key=str)
    return list(dict.fromkeys(found))


def load_vocab(path: Path) -> tuple[dict[str, list[str]] | None, list[str]]:
    try:
        data = load_yaml(path)
    except LoadError as error:
        return None, [str(error)]
    problems = schema_violations(path, "blueprint-vocab", data)
    errors = [str(v) for v in problems]
    if problems:
        return None, errors
    if set(data["stimulus_type"]) != set(K.STIMULUS_TYPES):
        errors.append(
            str(
                Violation(
                    "vocabulary",
                    f"{path} stimulus_type",
                    str(sorted(data["stimulus_type"])),
                    f"the stimulus mix types {sorted(K.STIMULUS_TYPES)}",
                )
            )
        )
    return data, errors


def load_blueprint(path: Path) -> tuple[dict[str, Any] | None, list[str]]:
    try:
        data = load_yaml(path)
    except LoadError as error:
        return None, [str(error)]
    problems = [str(v) for v in schema_violations(path, "blueprint", data)]
    return (None if problems else data), problems


def blueprint_files(paths: list[Path]) -> list[Path]:
    found: list[Path] = []
    for path in paths:
        found += sorted(path.glob("*exam-*.yaml")) if path.is_dir() else [path]
    return found


# -- helpers ---------------------------------------------------------------------------------------


def exam_number(exam: str) -> int | None:
    """The number of `exam-N` or `fx-exam-N` (N from 1 to 5), otherwise None."""
    match = re.fullmatch(K.EXAM_ID_PATTERN, exam)
    return int(match.group(1)) if match else None


def membership_violations(names: list[str], expected: int) -> list[Violation]:
    """Exam ids of a batch: valid, unique, one namespace, and no more than `expected`."""
    found: list[Violation] = []
    fx = K.FIXTURE_PREFIX
    ids = f"exam-1 to exam-{K.EXAMS} (fixtures: {fx}exam-1 to {fx}exam-{K.EXAMS})"
    for name in names:
        if exam_number(name) is None:
            found.append(Violation("exam ids", name, name, ids))
    for name, count in sorted(Counter(names).items()):
        if count > 1:
            found.append(Violation("exam ids", name, f"{count} blueprints", "one per exam id"))
    namespaces = {name.startswith(K.FIXTURE_PREFIX) for name in names}
    if len(namespaces) > 1:
        found.append(
            Violation("exam ids", "batch", "fixture and real exam ids together", "one namespace")
        )
    if expected > K.EXAMS:
        found.append(Violation("exam ids", "batch", f"--exams {expected}", f"at most {K.EXAMS}"))
    if len(names) > expected:
        found.append(
            Violation("exam ids", "batch", f"{len(names)} blueprints", f"at most {expected}")
        )
    if expected == K.EXAMS and len(set(names)) == expected:
        numbers = sorted(n for n in map(exam_number, names) if n is not None)
        if numbers != list(range(1, K.EXAMS + 1)):
            found.append(
                Violation("exam ids", "batch", f"numbers {numbers}", f"numbers 1 to {K.EXAMS}")
            )
    return found


def _skill_category(slot: dict[str, Any]) -> int:
    return int(slot["skill"][0])


def _sets(slots: list[dict[str, Any]]) -> dict[str, list[int]]:
    found: dict[str, list[int]] = {}
    for slot in slots:
        if slot["set_id"] is not None:
            found.setdefault(slot["set_id"], []).append(slot["number"])
    return {set_id: sorted(numbers) for set_id, numbers in found.items()}


def set_layout(slots: list[dict[str, Any]]) -> tuple[tuple[int, int], ...]:
    return tuple(sorted((min(n), max(n)) for n in _sets(slots).values()))


def skill_split(slots: list[dict[str, Any]]) -> tuple[int, ...]:
    counts = Counter(_skill_category(slot) for slot in slots)
    return tuple(counts[category] for category in K.SKILL_CATEGORIES)


def planned_grid(slots: list[dict[str, Any]]) -> Grid:
    return make_grid({slot["number"]: slot["planned_key"] for slot in slots})


def mean_difficulty(slots: list[dict[str, Any]]) -> float:
    return sum(K.DIFFICULTY_INDEX[slot["difficulty"]] for slot in slots) / len(slots)


def _target_range(target: int, tolerance: int) -> tuple[int, int]:
    return target - tolerance, target + tolerance


# -- one exam --------------------------------------------------------------------------------------


def check_exam(
    bp: dict[str, Any], index: Index, vocab: dict[str, list[str]] | None = None
) -> list[Violation]:
    """Every per-exam rule for one blueprint that has passed the schema."""
    exam = bp["exam"]
    slots: list[dict[str, Any]] = bp["slots"]
    found: list[Violation] = []
    if exam_number(exam) is None:
        found += membership_violations([exam], K.EXAMS)

    numbers = sorted(slot["number"] for slot in slots)
    if numbers != list(range(1, K.QUESTIONS + 1)):
        found.append(
            Violation(
                "slot numbers",
                exam,
                f"{len(slots)} slots numbered {_brief(numbers)}",
                f"{K.QUESTIONS} slots numbered 1 to {K.QUESTIONS}, each once",
            )
        )

    found += _index_rules(exam, slots, index)
    found += _unit_and_topic_rules(exam, slots, index)
    found += _skill_rules(exam, bp, slots)

    ai_count = sum(
        1 for slot in slots if slot["ai_support"] != "none" and slot["stimulus_type"] != K.STEM_ONLY
    )
    found += check_range("AI-support count", exam, ai_count, *K.AI_SUPPORT_RANGE)

    found += _set_rules(exam, slots)
    found += _stimulus_rules(exam, slots)
    found += grid_violations(
        exam, planned_grid(slots), {s["number"]: s["set_id"] for s in slots}, complete=True
    )
    found += _difficulty_rules(exam, slots)
    found += _cluster_rules(exam, slots)
    if vocab is not None:
        found += _vocabulary_rules(exam, slots, bp["frq"], vocab)
    found += check_frq(exam, bp["frq"], index)
    return found


def _brief(numbers: list[int]) -> str:
    return str(numbers) if len(numbers) <= 12 else f"{numbers[:6]} ... {numbers[-3:]}"


def _index_rules(exam: str, slots: list[dict[str, Any]], index: Index) -> list[Violation]:
    found: list[Violation] = []
    for slot in slots:
        where = f"{exam} slot {slot['number']}"
        lo, topic = slot["lo"], slot["topic"]
        if lo not in index.lo_topic:
            found.append(Violation("index", where, f"LO {lo}", f"an LO of {index.source}"))
        elif index.lo_topic[lo] != topic:
            found.append(
                Violation(
                    "index", where, f"topic {topic} for LO {lo}", f"topic {index.lo_topic[lo]}"
                )
            )
        if topic in index.topic_unit and index.topic_unit[topic] != slot["unit"]:
            found.append(
                Violation(
                    "index",
                    where,
                    f"unit {slot['unit']} for topic {topic}",
                    f"unit {index.topic_unit[topic]}",
                )
            )
        elif topic not in index.topic_unit:
            found.append(Violation("index", where, f"topic {topic}", f"a topic of {index.source}"))
        for ek in slot["ek"]:
            if index.ek_lo.get(ek) != lo:
                found.append(Violation("index", where, f"EK {ek}", f"an EK under LO {lo}"))
        if not valid_skill(index, slot["skill"]):
            found.append(
                Violation("index", where, f"skill {slot['skill']}", f"a skill of {index.source}")
            )
    return found


def _unit_and_topic_rules(exam: str, slots: list[dict[str, Any]], index: Index) -> list[Violation]:
    found: list[Violation] = []
    units = Counter(slot["unit"] for slot in slots)
    for unit, (low, high) in K.UNIT_RANGES.items():
        found += check_range(
            "unit range",
            f"{exam} unit {unit}",
            units[unit],
            low,
            high,
            f"target {K.UNIT_TARGETS[unit]}",
        )
    topics = Counter(slot["topic"] for slot in slots)
    for topic in sorted(index.topic_unit, key=_id_key):
        found += check_range(
            "topic coverage", f"{exam} topic {topic}", topics[topic], *K.TOPIC_QUESTIONS
        )
    for lo, count in sorted(Counter(slot["lo"] for slot in slots).items()):
        if count > K.LO_MAX_PER_EXAM:
            found.append(
                Violation("LO cap", f"{exam} LO {lo}", str(count), f"at most {K.LO_MAX_PER_EXAM}")
            )
    return found


def _id_key(identifier: str) -> list[Any]:
    return [int(part) if part.isdigit() else part for part in identifier.split(".")]


def _skill_rules(exam: str, bp: dict[str, Any], slots: list[dict[str, Any]]) -> list[Violation]:
    found: list[Violation] = []
    categories = Counter(_skill_category(slot) for slot in slots)
    for category in K.SKILL_CATEGORIES:
        found += check_range(
            "skill-category band",
            f"{exam} category {category}",
            categories[category],
            *K.SKILL_CATEGORY_RANGE,
        )
    if categories[4]:
        found.append(Violation("skill category 4", exam, f"{categories[4]} questions", "none"))
    if list(skill_split(slots)) != bp["skill_split"]:
        found.append(
            Violation(
                "skill split record",
                exam,
                f"skill_split {bp['skill_split']}",
                f"{list(skill_split(slots))}, the split the slots add up to",
            )
        )
    letters = Counter(slot["skill"] for slot in slots)
    for category in K.SKILL_CATEGORIES:
        total = categories[category]
        if not total:
            continue
        for letter in K.SKILL_LETTERS:
            skill = f"{category}.{letter}"
            count = letters[skill]
            where = f"{exam} skill {skill}"
            if skill in K.SKILL_LETTER_MINIMUMS:
                minimum = K.SKILL_LETTER_MINIMUMS[skill]
                if count < minimum:
                    found.append(
                        Violation("skill-letter floor", where, str(count), f"at least {minimum}")
                    )
            elif count * 100 < K.SKILL_LETTER_FLOOR_PERCENT * total:
                found.append(
                    Violation(
                        "skill-letter floor",
                        where,
                        f"{count} of {total} ({100 * count / total:.1f}%)",
                        f"at least {K.SKILL_LETTER_FLOOR_PERCENT}% of the category",
                    )
                )
    return found


def _set_rules(exam: str, slots: list[dict[str, Any]]) -> list[Violation]:
    found: list[Violation] = []
    sets = _sets(slots)
    if len(sets) != K.SET_COUNT:
        found.append(Violation("set count", exam, str(len(sets)), f"exactly {K.SET_COUNT}"))
    in_sets = sum(len(numbers) for numbers in sets.values())
    found += check_range("questions in sets", exam, in_sets, *K.SET_QUESTION_RANGE)
    types: dict[str, set[str]] = {}
    for slot in slots:
        if slot["set_id"] is not None:
            types.setdefault(slot["set_id"], set()).add(slot["stimulus_type"])
    low, high = K.SET_POSITION_RANGE
    for set_id, numbers in sorted(sets.items()):
        where = f"{exam} set {set_id}"
        found += check_range("set size", where, len(numbers), *K.SET_SIZE_RANGE)
        if numbers != list(range(numbers[0], numbers[-1] + 1)):
            found.append(Violation("set consecutive", where, f"questions {numbers}", "consecutive"))
        if numbers[0] < low or numbers[-1] > high:
            found.append(
                Violation(
                    "set position",
                    where,
                    f"questions {numbers[0]} to {numbers[-1]}",
                    span(low, high),
                )
            )
        if not re.fullmatch(rf"{re.escape(exam)}-s[0-9]{{2}}", set_id):
            found.append(Violation("set id", where, set_id, f"{exam}-sNN"))
        kinds = sorted(types[set_id])
        if len(kinds) != 1 or kinds[0] == K.STEM_ONLY:
            found.append(
                Violation(
                    "set stimulus", where, f"types {kinds}", f"one type other than {K.STEM_ONLY}"
                )
            )
    return found


def _stimulus_rules(exam: str, slots: list[dict[str, Any]]) -> list[Violation]:
    found: list[Violation] = []
    counts = Counter(slot["stimulus_type"] for slot in slots)
    for stimulus, target in K.STIMULUS_MIX.items():
        found += check_range(
            "stimulus mix",
            f"{exam} {stimulus}",
            counts[stimulus],
            *_target_range(target, K.STIMULUS_MIX_TOLERANCE),
            f"target {target}",
        )
    return found


def _difficulty_rules(exam: str, slots: list[dict[str, Any]]) -> list[Violation]:
    found: list[Violation] = []
    levels = Counter(slot["difficulty"] for slot in slots)
    for level, target in K.DIFFICULTY_SPLIT.items():
        found += check_range(
            "difficulty split",
            f"{exam} {level}",
            levels[level],
            *_target_range(target, K.DIFFICULTY_TOLERANCE),
            f"target {target}",
        )
    early = [
        s["number"]
        for s in slots
        if s["number"] <= K.DIFFICULTY_EARLY and s["difficulty"] == "hard"
    ]
    if early:
        found.append(
            Violation(
                "early difficulty",
                exam,
                f"hard questions {early} among the first {K.DIFFICULTY_EARLY}",
                "none",
            )
        )
    size = K.DIFFICULTY_QUARTER
    for quarter in range(K.QUESTIONS // size):
        hard = sum(
            1
            for s in slots
            if quarter * size < s["number"] <= (quarter + 1) * size and s["difficulty"] == "hard"
        )
        found += check_range(
            "difficulty quarters",
            f"{exam} questions {quarter * size + 1} to {(quarter + 1) * size}",
            hard,
            *K.DIFFICULTY_QUARTER_HARD,
            "hard questions in the quarter",
        )
    return found


def _cluster_rules(exam: str, slots: list[dict[str, Any]]) -> list[Violation]:
    found: list[Violation] = []
    for slot in slots:
        in_set = slot["set_id"] is not None
        kind = "set" if in_set else "standalone"
        allowed = K.CLUSTERS_IN_SETS if in_set else K.CLUSTERS_STANDALONE
        if slot["cluster"] not in allowed:
            found.append(
                Violation(
                    "cluster",
                    f"{exam} slot {slot['number']}",
                    slot["cluster"],
                    f"one of {', '.join(allowed)} for a {kind} question",
                )
            )
    return found


def _vocabulary_rules(
    exam: str, slots: list[dict[str, Any]], frq: dict[str, Any], vocab: dict[str, list[str]]
) -> list[Violation]:
    found: list[Violation] = []

    def fingerprint_values(where: str, fingerprint: dict[str, str]) -> None:
        for name in ("task_shape", "evidence_kind", "direction"):
            if fingerprint[name] not in vocab[name]:
                found.append(
                    Violation(
                        "vocabulary",
                        f"{where} {name}",
                        fingerprint[name],
                        f"one of {name} in vocab.yaml",
                    )
                )

    for slot in slots:
        where = f"{exam} slot {slot['number']}"
        if slot["stimulus_type"] not in vocab["stimulus_type"]:
            found.append(
                Violation(
                    "vocabulary",
                    f"{where} stimulus_type",
                    slot["stimulus_type"],
                    "one of stimulus_type in vocab.yaml",
                )
            )
        fingerprint_values(where, slot["fingerprint"])
    for part in frq["parts"]:
        fingerprint_values(f"{exam} FRQ part {_part_name(part)}", part["fingerprint"])
    return found


# -- Section II ------------------------------------------------------------------------------------


def _part_name(part: dict[str, Any]) -> str:
    return f"{part['part']}({part['sub']})" if part["sub"] else part["part"]


def mapping_signature(frq: dict[str, Any]) -> tuple[tuple[str, ...], ...]:
    """For each part letter A to E, the sorted source kinds its parts refer to."""
    kinds = {f"S{n}": source["kind"] for n, source in enumerate(frq["sources"], start=1)}
    signature = []
    for letter in K.FRQ_PARTS:
        used = {
            kinds[ref]
            for part in frq["parts"]
            if part["part"] == letter
            for ref in part["source_refs"]
            if ref in kinds
        }
        signature.append(tuple(sorted(used)))
    return tuple(signature)


def check_frq(exam: str, frq: dict[str, Any], index: Index) -> list[Violation]:
    found: list[Violation] = []
    where = f"{exam} FRQ"
    sources, parts = frq["sources"], frq["parts"]
    found += check_range("FRQ sources", where, len(sources), *K.FRQ_SOURCE_RANGE)

    letters = [part["part"] for part in parts]
    if sorted(set(letters)) != list(K.FRQ_PARTS) or letters != sorted(letters):
        found.append(
            Violation("FRQ parts", where, "".join(letters), f"letters {K.FRQ_PARTS}, in order")
        )
    for letter in K.FRQ_PARTS:
        subs = [part["sub"] for part in parts if part["part"] == letter]
        if len(subs) > 1 and (None in subs or len(set(subs)) != len(subs)):
            found.append(
                Violation(
                    "FRQ parts", f"{where} part {letter}", f"sub-parts {subs}", "distinct i to vi"
                )
            )

    reference_count = len(sources)
    for part in parts:
        name = f"{where} part {_part_name(part)}"
        if part["verb"] not in K.FRQ_VERBS:
            found.append(
                Violation("FRQ verb", name, part["verb"], f"one of {', '.join(K.FRQ_VERBS)}")
            )
        if not valid_skill(index, part["skill"]):
            found.append(Violation("FRQ skill", name, part["skill"], f"a skill of {index.source}"))
        elif int(part["skill"][0]) not in K.FRQ_SKILL_CATEGORIES:
            found.append(
                Violation(
                    "FRQ skill",
                    name,
                    part["skill"],
                    f"skill categories {', '.join(map(str, K.FRQ_SKILL_CATEGORIES))} only",
                )
            )
        for lo in part["lo"]:
            if lo not in index.lo_topic:
                found.append(Violation("index", name, f"LO {lo}", f"an LO of {index.source}"))
        for ref in part["source_refs"]:
            if not 1 <= int(ref[1:]) <= reference_count:
                found.append(Violation("FRQ source refs", name, ref, f"S1 to S{reference_count}"))
    if not any(part["verb"] == K.FRQ_WRITE_VERB for part in parts):
        found.append(
            Violation("FRQ write", where, "no Write part", f"at least one {K.FRQ_WRITE_VERB} part")
        )
    if not any(len(set(part["source_refs"])) >= 2 for part in parts):
        found.append(
            Violation(
                "FRQ source pairing",
                where,
                "no part reads two sources",
                "at least one part reading two sources",
            )
        )

    split = frq["points_split"]
    if len(split) != len(K.FRQ_PARTS):
        found.append(
            Violation(
                "FRQ points",
                where,
                f"{len(split)} entries",
                f"{len(K.FRQ_PARTS)}, one per part A to E",
            )
        )
    for letter, points in zip(K.FRQ_PARTS, split, strict=False):
        found += check_range("FRQ points", f"{where} part {letter}", points, *K.FRQ_PART_POINTS)
    if sum(split) != K.FRQ_POINTS_TOTAL:
        found.append(
            Violation("FRQ points", where, f"total {sum(split)}", f"total {K.FRQ_POINTS_TOTAL}")
        )
    standard = list(K.FRQ_STANDARD_SPLIT)
    number = exam_number(exam)
    if number in K.FRQ_STANDARD_EXAMS and split != standard:
        found.append(Violation("FRQ split", where, str(split), f"the standard split {standard}"))
    if number in K.FRQ_VARIED_EXAMS and split == standard:
        found.append(Violation("FRQ split", where, str(split), f"a split other than {standard}"))
    return found


# -- the batch -------------------------------------------------------------------------------------


def check_batch(
    exams: list[dict[str, Any]], index: Index, expected: int = K.EXAMS
) -> list[Violation]:
    """Rules across blueprints. Rules that need the whole batch run when `expected` exams exist."""
    found: list[Violation] = []
    names = [bp["exam"] for bp in exams]
    member_problems = membership_violations(names, expected)
    found += member_problems
    complete = len(exams) == expected and not member_problems
    all_slots = [(bp["exam"], slot) for bp in exams for slot in bp["slots"]]

    for first, second in combinations(exams, 2):
        pair = f"{first['exam']} and {second['exam']}"
        if skill_split(first["slots"]) == skill_split(second["slots"]):
            found.append(
                Violation(
                    "skill split distinct",
                    pair,
                    f"both {list(skill_split(first['slots']))}",
                    "different splits",
                )
            )
        if set_layout(first["slots"]) == set_layout(second["slots"]):
            found.append(
                Violation(
                    "set layout",
                    pair,
                    f"both place sets at {list(set_layout(first['slots']))}",
                    "different set positions",
                )
            )
    found += distance_violations(names, [planned_grid(bp["slots"]) for bp in exams])

    batch_mean = sum(K.DIFFICULTY_INDEX[s["difficulty"]] for _, s in all_slots) / max(
        len(all_slots), 1
    )
    for bp in exams:
        mean = mean_difficulty(bp["slots"])
        if abs(mean - batch_mean) > K.DIFFICULTY_MEAN_TOLERANCE + 1e-9:
            found.append(
                Violation(
                    "mean difficulty",
                    bp["exam"],
                    f"{mean:.3f} against batch mean {batch_mean:.3f}",
                    f"within {K.DIFFICULTY_MEAN_TOLERANCE}",
                )
            )

    found += _fingerprint_distance(all_slots)
    found += _cluster_totals(all_slots, complete and expected == K.EXAMS)
    found += _frq_batch(exams)
    if complete:
        found += _coverage(all_slots, index)
    return found


def _fingerprint_distance(all_slots: list[tuple[str, dict[str, Any]]]) -> list[Violation]:
    found: list[Violation] = []
    by_lo: dict[str, list[tuple[str, dict[str, Any]]]] = {}
    for exam, slot in all_slots:
        by_lo.setdefault(slot["lo"], []).append((exam, slot))
    for lo, uses in sorted(by_lo.items()):
        for (exam_a, a), (exam_b, b) in combinations(uses, 2):
            differing = sum(
                1
                for name in K.FINGERPRINT_DISTANCE_FIELDS
                if a["fingerprint"][name] != b["fingerprint"][name]
            )
            if differing < K.FINGERPRINT_MIN_DIFFERENCES:
                found.append(
                    Violation(
                        "same-LO fingerprint distance",
                        f"LO {lo}: {exam_a} q{a['number']} and {exam_b} q{b['number']}",
                        f"{differing} of {len(K.FINGERPRINT_DISTANCE_FIELDS)} fields differ",
                        f"at least {K.FINGERPRINT_MIN_DIFFERENCES}",
                    )
                )
    return found


def _cluster_totals(
    all_slots: list[tuple[str, dict[str, Any]]], full_batch: bool
) -> list[Violation]:
    found: list[Violation] = []
    for cluster, count in sorted(Counter(slot["cluster"] for _, slot in all_slots).items()):
        if count > K.CLUSTER_SLOT_CAP:
            found.append(
                Violation(
                    "cluster cap", f"cluster {cluster}", str(count), f"at most {K.CLUSTER_SLOT_CAP}"
                )
            )
    if full_batch:
        total = len(all_slots)
        in_sets = sum(1 for _, slot in all_slots if slot["set_id"] is not None)
        wanted = K.BATCH_STANDALONE_SLOTS + K.BATCH_SET_SLOTS
        if total != wanted:
            found.append(
                Violation("batch slot totals", "batch", f"{total} slots", f"exactly {wanted}")
            )
        if in_sets != K.BATCH_SET_SLOTS:
            found.append(
                Violation(
                    "batch slot totals",
                    "batch",
                    f"{in_sets} set slots",
                    f"exactly {K.BATCH_SET_SLOTS}",
                )
            )
        if total - in_sets != K.BATCH_STANDALONE_SLOTS:
            found.append(
                Violation(
                    "batch slot totals",
                    "batch",
                    f"{total - in_sets} standalone slots",
                    f"exactly {K.BATCH_STANDALONE_SLOTS}",
                )
            )
    return found


def _coverage(all_slots: list[tuple[str, dict[str, Any]]], index: Index) -> list[Violation]:
    found: list[Violation] = []
    uses = Counter(slot["lo"] for _, slot in all_slots)
    for lo in sorted(index.lo_topic, key=_id_key):
        if uses[lo] < K.LO_BATCH_MINIMUM:
            found.append(
                Violation(
                    "batch LO coverage", f"LO {lo}", str(uses[lo]), f"at least {K.LO_BATCH_MINIMUM}"
                )
            )
    planned = {ek for _, slot in all_slots for ek in slot["ek"]} & set(index.ek_lo)
    total = len(index.ek_lo)
    needed = -(-total * K.EK_COVERAGE_PERCENT // 100)
    if len(planned) < needed:
        found.append(
            Violation(
                "EK coverage",
                "batch",
                f"{len(planned)} of {total} EK ids planned",
                f"at least {needed} ({K.EK_COVERAGE_PERCENT}%)",
            )
        )
    return found


def _frq_batch(exams: list[dict[str, Any]]) -> list[Violation]:
    found: list[Violation] = []
    by_name = {bp["exam"]: bp["frq"] for bp in exams}
    for (a, frq_a), (b, frq_b) in combinations(by_name.items(), 2):
        pair = f"{a} and {b}"
        if frq_a["device"] == frq_b["device"]:
            found.append(
                Violation("FRQ device", pair, f"both use {frq_a['device']}", "different devices")
            )
        shared = sorted(
            {p["fingerprint"]["concept"] for p in frq_a["parts"]}
            & {p["fingerprint"]["concept"] for p in frq_b["parts"]}
        )
        if shared:
            found.append(
                Violation("FRQ concept", pair, f"shared {shared}", "no concept in two FRQs")
            )
    by_number = {exam_number(name): name for name in by_name}
    signatures = {name: mapping_signature(frq) for name, frq in by_name.items()}
    for varied in K.FRQ_VARIED_EXAMS:
        for other in (*K.FRQ_STANDARD_EXAMS, *K.FRQ_VARIED_EXAMS):
            if (
                other in by_number
                and varied in by_number
                and (other in K.FRQ_STANDARD_EXAMS or other > varied)
                and signatures[by_number[other]] == signatures[by_number[varied]]
            ):
                found.append(
                    Violation(
                        "FRQ source mapping",
                        f"{by_number[other]} and {by_number[varied]}",
                        f"both map {list(signatures[by_number[varied]])}",
                        "a different mapping of source kinds to parts",
                    )
                )
    for first, second in combinations(K.FRQ_VARIED_EXAMS, 2):
        if first in by_number and second in by_number:
            split_a = by_name[by_number[first]]["points_split"]
            split_b = by_name[by_number[second]]["points_split"]
            if split_a == split_b:
                found.append(
                    Violation(
                        "FRQ split",
                        f"{by_number[first]} and {by_number[second]}",
                        f"both {split_a}",
                        "different splits",
                    )
                )
    return found


# -- running the check -----------------------------------------------------------------------------


def run_check(
    paths: list[Path], index_path: Path | None, vocab_path: Path, expected: int
) -> tuple[list[str], list[str], int]:
    """Return (problems, notices, number of blueprints checked)."""
    problems: list[str] = []
    notices: list[str] = []
    vocab, vocab_errors = (
        load_vocab(vocab_path) if vocab_path.exists() else (None, [f"{vocab_path}: not found"])
    )
    problems += vocab_errors
    index_path = index_path or default_index_path()
    try:
        index = read_index(index_path)
    except (LoadError, OSError) as error:
        return [*problems, str(error)], notices, 0
    notices.append(f"index: {index_path}")

    loaded: list[dict[str, Any]] = []
    for path in blueprint_files(paths):
        data, errors = load_blueprint(path)
        problems += errors
        if data is None:
            continue
        if path.stem != data["exam"]:
            problems.append(
                str(Violation("file name", str(path), f"exam {data['exam']}", f"exam {path.stem}"))
            )
        loaded.append(data)
        problems += [str(v) for v in check_exam(data, index, vocab)]
    if not loaded:
        notices.append("no blueprints found: nothing to check")
    else:
        problems += [str(v) for v in check_batch(loaded, index, expected)]
        if len(loaded) != expected:
            notices.append(
                f"{len(loaded)} of {expected} blueprints: batch coverage and totals not checked"
            )
    return problems, notices, len(loaded)
