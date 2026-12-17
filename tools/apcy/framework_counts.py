"""Validate framework index files against the schema and check their counts.

Run as ``python -m apcy.framework_counts`` to print a counts table; the exit
status is non-zero when any check fails.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

SCHEMA_PATH = Path("schemas/framework.schema.json")
SPEC_DIR = Path("specs/framework")

# Expected shape: unit -> (LO count, EK count, per-topic LO counts, per-topic EK counts).
EXPECTED: dict[str, tuple[int, int, list[int], list[int]]] = {
    "1": (13, 40, [3, 3, 3, 2, 2], [8, 7, 8, 10, 7]),
    "2": (15, 76, [7, 3, 2, 3], [40, 15, 10, 11]),
    "3": (16, 68, [3, 2, 2, 4, 5], [17, 8, 7, 13, 23]),
}


def load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def schema_errors(data: dict, schema: dict) -> list[str]:
    validator = Draft202012Validator(schema)
    return [
        f"{'/'.join(str(p) for p in e.absolute_path) or '<root>'}: {e.message}"
        for e in sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path))
    ]


def structure_errors(data: dict) -> list[str]:
    """Check id consistency and gap-free numbering."""
    errors: list[str] = []
    unit_id = data["unit"]["id"]
    for t_index, topic in enumerate(data["topics"], start=1):
        if topic["id"] != f"{unit_id}.{t_index}":
            errors.append(f"topic {topic['id']} out of sequence")
        for l_index, lo in enumerate(topic["learning_objectives"]):
            if lo["id"] != f"{topic['id']}.{chr(ord('A') + l_index)}":
                errors.append(f"LO {lo['id']} out of sequence in topic {topic['id']}")
            for e_index, ek in enumerate(lo["essential_knowledge"], start=1):
                if ek["id"] != f"{lo['id']}.{e_index}":
                    errors.append(f"EK {ek['id']} out of sequence in LO {lo['id']}")
    known = {data["unit"]["id"], *(t["id"] for t in data["topics"])}
    for topic in data["topics"]:
        for lo in topic["learning_objectives"]:
            known.add(lo["id"])
            known.update(ek["id"] for ek in lo["essential_knowledge"])
    for point in data["open_points"]:
        for ref in point["ids"]:
            if ref not in known and not re.fullmatch(r"[1-5]\.[1-9]\.[A-Z](\.[1-9][0-9]?)?", ref):
                errors.append(f"open point references unknown id {ref}")
    return errors


def counts(data: dict) -> tuple[int, int, list[int], list[int], int]:
    topics = data["topics"]
    lo_per_topic = [len(t["learning_objectives"]) for t in topics]
    ek_per_topic = [
        sum(len(lo["essential_knowledge"]) for lo in t["learning_objectives"]) for t in topics
    ]
    command_total = sum(
        len(ek["commands"])
        for t in topics
        for lo in t["learning_objectives"]
        for ek in lo["essential_knowledge"]
    )
    return sum(lo_per_topic), sum(ek_per_topic), lo_per_topic, ek_per_topic, command_total


def check_unit(path: Path, schema: dict) -> tuple[list[str], tuple | None]:
    data = load(path)
    errors = schema_errors(data, schema)
    if errors:
        return errors, None
    errors.extend(structure_errors(data))
    unit_id = data["unit"]["id"]
    actual = counts(data)
    expected = EXPECTED[unit_id]
    for label, got, want in (
        ("LO count", actual[0], expected[0]),
        ("EK count", actual[1], expected[1]),
        ("LOs per topic", actual[2], expected[2]),
        ("EKs per topic", actual[3], expected[3]),
    ):
        if got != want:
            errors.append(f"unit {unit_id} {label}: got {got}, expected {want}")
    return errors, actual


def main() -> int:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    failed = False
    total_commands = 0
    print("unit  LOs  EKs  LOs/topic        EKs/topic              commands")
    for unit_id in sorted(EXPECTED):
        path = SPEC_DIR / f"unit-{unit_id}.yaml"
        errors, actual = check_unit(path, schema)
        if actual:
            los, eks, lo_t, ek_t, cmds = actual
            total_commands += cmds
            print(f"{unit_id:<5} {los:<4} {eks:<4} {str(lo_t):<16} {str(ek_t):<22} {cmds}")
        for error in errors:
            failed = True
            print(f"FAIL {path}: {error}", file=sys.stderr)
    print(f"commands found in units 1-3: {total_commands}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
