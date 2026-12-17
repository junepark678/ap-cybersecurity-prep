"""Generate the fixture blueprints under blueprints/fixtures/.

Run `uv run python tests/blueprint_fixture_gen.py --write` after changing a rule value in
tools/apcy/blueprint_constants.py. A test keeps the committed files equal to this output.

The fixture batch is two exams, `fx-exam-1` (standard FRQ split) and `fx-exam-4` (another split),
planned over a small fixture index of 40 LOs. Every value is invented; the ids follow the
framework's id patterns but need not exist in specs/framework/.
"""

from __future__ import annotations

import random
import sys
from pathlib import Path
from typing import Any

import yaml
from apcy import blueprint_constants as K
from apcy.keyrules import grid_violations

OUT = Path("blueprints/fixtures")
VOCAB = Path("blueprints/vocab.yaml")

# LOs per topic, by unit; three EKs per LO.
LOS_PER_TOPIC = {
    "1": [1, 1, 1, 1, 1],
    "2": [2, 2, 2, 1],
    "3": [2, 2, 1, 2, 2],
    "4": [2, 2, 2, 2],
    "5": [2, 2, 2, 2, 2, 1],
}
EKS_PER_LO = 3

EXAMS: dict[str, dict[str, Any]] = {
    "fx-exam-1": {
        "units": {"1": 6, "2": 10, "3": 14, "4": 14, "5": 16},
        "skills": {
            "1.A": 6,
            "1.B": 5,
            "1.C": 5,
            "1.D": 4,
            "2.A": 5,
            "2.B": 5,
            "2.C": 5,
            "2.D": 5,
            "3.A": 6,
            "3.B": 4,
            "3.C": 5,
            "3.D": 5,
        },
        "ai": ["output-review"] * 3 + ["prompt-design"],
        "sets": [  # (first question, size, stimulus type)
            (16, 3, "log"),
            (24, 4, "config-table"),
            (33, 3, "message-document"),
            (42, 4, "log"),
            (51, 3, "command-output"),
        ],
        "mix": {
            "log": 13,
            "config-table": 10,
            "message-document": 8,
            "command-output": 5,
            "figure": 4,
            "stem-only": 20,
        },
        "difficulty": {"easy": 15, "medium": 30, "hard": 15},
        "hard_per_quarter": [4, 4, 4, 3],
        "orders": {"natural-numeric": 6, "alpha": 3},
    },
    "fx-exam-4": {
        "units": {"1": 5, "2": 10, "3": 15, "4": 14, "5": 16},
        "skills": {
            "1.A": 5,
            "1.B": 4,
            "1.C": 5,
            "1.D": 4,
            "2.A": 6,
            "2.B": 5,
            "2.C": 6,
            "2.D": 5,
            "3.A": 5,
            "3.B": 5,
            "3.C": 5,
            "3.D": 5,
        },
        "ai": ["output-review"] * 4 + ["prompt-design"],
        "sets": [
            (15, 3, "figure"),
            (22, 3, "log"),
            (30, 3, "config-table"),
            (39, 3, "message-document"),
            (47, 3, "command-output"),
        ],
        "mix": {
            "log": 12,
            "config-table": 11,
            "message-document": 8,
            "command-output": 6,
            "figure": 3,
            "stem-only": 20,
        },
        "difficulty": {"easy": 14, "medium": 32, "hard": 14},
        "hard_per_quarter": [3, 4, 4, 3],
        "orders": {"natural-numeric": 5, "alpha": 4},
    },
}

FRQS: dict[str, dict[str, Any]] = {
    "fx-exam-1": {
        "device": "school-web-server",
        "sources": ["log", "table", "excerpt", "scenario", "figure"],
        "parts": [  # part, sub, verb, skill, lo, source refs
            ("A", None, "Identify", "3.D", "3.3.A", ["S1"]),
            ("B", "i", "Explain", "3.D", "3.4.B", ["S1", "S2"]),
            ("B", "ii", "Describe", "2.C", "3.4.A", ["S2"]),
            ("C", None, "Determine", "2.B", "4.1.A", ["S3"]),
            ("D", None, "Explain", "3.B", "4.2.A", ["S4"]),
            ("E", None, "Write", "2.D", "4.3.A", ["S5"]),
        ],
        "points_split": [2, 2, 3, 3, 4],
    },
    "fx-exam-4": {
        "device": "retail-database-host",
        "sources": ["log", "table", "message", "excerpt", "scenario", "figure"],
        "parts": [
            ("A", None, "Describe", "2.A", "5.1.A", ["S3"]),
            ("B", "i", "Identify", "3.B", "5.2.A", ["S1"]),
            ("B", "ii", "Explain", "3.D", "5.2.B", ["S1", "S6"]),
            ("C", None, "Write", "2.D", "5.3.A", ["S2"]),
            ("D", None, "Determine", "3.D", "5.4.A", ["S5"]),
            ("E", None, "Explain", "2.C", "5.5.A", ["S4", "S6"]),
        ],
        "points_split": [3, 3, 2, 4, 2],
    },
}


def fixture_index() -> dict[str, Any]:
    units = []
    for unit, counts in LOS_PER_TOPIC.items():
        topics = []
        for topic_number, count in enumerate(counts, start=1):
            los = []
            for letter in range(count):
                lo = f"{unit}.{topic_number}.{chr(ord('A') + letter)}"
                eks = [{"id": f"{lo}.{n}"} for n in range(1, EKS_PER_LO + 1)]
                los.append({"id": lo, "essential_knowledge": eks})
            topics.append({"id": f"{unit}.{topic_number}", "learning_objectives": los})
        units.append({"id": unit, "topics": topics})
    skills = [
        {"id": f"{category}.{letter}"} for category in range(1, 5) for letter in K.SKILL_LETTERS
    ]
    return {"schema_version": 1, "units": units, "skills": skills}


def _vocab() -> dict[str, list[str]]:
    data = yaml.safe_load(VOCAB.read_text(encoding="utf-8"))
    return {name: data[name] for name in ("task_shape", "evidence_kind", "direction")}


def _lo_pool(unit: str) -> list[tuple[str, str]]:
    pool = []
    for topic_number, count in enumerate(LOS_PER_TOPIC[unit], start=1):
        for letter in range(count):
            pool.append(
                (f"{unit}.{topic_number}", f"{unit}.{topic_number}.{chr(ord('A') + letter)}")
            )
    return pool


class _Retry(Exception):
    """The random allocation left no topic big enough for a set; draw again."""


def _plan_exam(name: str, config: dict[str, Any], rng: random.Random) -> list[dict[str, Any]]:
    """Slots without keys, fingerprints and EKs."""
    # LO entries per unit: every LO once, the extra questions on random LOs (at most twice each).
    entries: dict[str, list[tuple[str, str]]] = {}
    for unit, total in config["units"].items():
        pool = _lo_pool(unit)
        chosen = list(pool)
        extras = rng.sample(pool, total - len(pool))
        entries[unit] = chosen + extras
    by_topic: dict[str, list[str]] = {}
    for unit_entries in entries.values():
        for topic, lo in unit_entries:
            by_topic.setdefault(topic, []).append(lo)

    placed: dict[int, tuple[str, str, str | None]] = {}  # number -> (topic, lo, set id)
    set_ids: list[str] = []
    for index, (first, size, _) in enumerate(config["sets"], start=1):
        set_id = f"{name}-s{index:02d}"
        set_ids.append(set_id)
        topics = sorted(t for t, los in by_topic.items() if len(los) >= size)
        if not topics:
            raise _Retry
        topic = topics[rng.randrange(len(topics))]
        los = by_topic[topic]
        rng.shuffle(los)
        for offset in range(size):
            placed[first + offset] = (topic, los.pop(), set_id)
    loose = [(topic, lo) for topic, los in sorted(by_topic.items()) for lo in los]
    rng.shuffle(loose)
    free_numbers = [n for n in range(1, K.QUESTIONS + 1) if n not in placed]
    for number, (topic, lo) in zip(free_numbers, loose, strict=True):
        placed[number] = (topic, lo, None)

    labels = [skill for skill, count in config["skills"].items() for _ in range(count)]
    rng.shuffle(labels)

    stimulus: dict[int, str] = {}
    left = dict(config["mix"])
    for first, size, kind in config["sets"]:
        for offset in range(size):
            stimulus[first + offset] = kind
        left[kind] -= size
    rest = [kind for kind, count in left.items() for _ in range(count)]
    rng.shuffle(rest)
    for number, kind in zip(free_numbers, rest, strict=True):
        stimulus[number] = kind

    # AI-support questions have an exhibit: the stimulus is the AI tool's output.
    backed = [n for n in range(1, K.QUESTIONS + 1) if stimulus[n] != K.STEM_ONLY]
    ai = dict(zip(rng.sample(backed, len(config["ai"])), config["ai"], strict=True))

    difficulty: dict[int, str] = {}
    size = K.DIFFICULTY_QUARTER
    for quarter, hard in enumerate(config["hard_per_quarter"]):
        low = max(quarter * size + 1, K.DIFFICULTY_EARLY + 1)
        for number in rng.sample(range(low, (quarter + 1) * size + 1), hard):
            difficulty[number] = "hard"
    others = [n for n in range(1, K.QUESTIONS + 1) if n not in difficulty]
    rng.shuffle(others)
    for number in others[: config["difficulty"]["easy"]]:
        difficulty[number] = "easy"
    for number in others[config["difficulty"]["easy"] :]:
        difficulty[number] = "medium"

    orders = {n: "free" for n in range(1, K.QUESTIONS + 1)}
    numbers = rng.sample(range(1, K.QUESTIONS + 1), sum(config["orders"].values()))
    cursor = 0
    for order, count in config["orders"].items():
        for number in numbers[cursor : cursor + count]:
            orders[number] = order
        cursor += count

    slots = []
    standalone = 0
    for number in range(1, K.QUESTIONS + 1):
        topic, lo, set_id = placed[number]
        if set_id is None:
            cluster = K.CLUSTERS_STANDALONE[standalone % len(K.CLUSTERS_STANDALONE)]
            standalone += 1
        else:
            cluster = K.CLUSTERS_IN_SETS[set_ids.index(set_id) % len(K.CLUSTERS_IN_SETS)]
        slots.append(
            {
                "number": number,
                "unit": topic.split(".")[0],
                "topic": topic,
                "lo": lo,
                "ek": [],
                "skill": labels[number - 1],
                "ai_support": ai.get(number, "none"),
                "stimulus_type": stimulus[number],
                "set_id": set_id,
                "difficulty": difficulty[number],
                "option_order": orders[number],
                "planned_key": "",
                "fingerprint": {},
                "calibration_anchor": "none",
                "cluster": cluster,
            }
        )
    return slots


def _plan_keys(slots: list[dict[str, Any]], rng: random.Random, other: list[str | None] | None):
    set_of = {s["number"]: s["set_id"] for s in slots}
    letters = list(K.OPTION_LETTERS * K.KEYS_PER_LETTER)
    while True:
        rng.shuffle(letters)
        grid = list(letters)
        if grid_violations("fixture", grid, set_of, complete=True):
            continue
        if other is not None and sum(a != b for a, b in zip(grid, other, strict=True)) < (
            K.KEY_GRID_MIN_DISTANCE + 3
        ):
            continue
        return grid


def _fingerprints(batch: dict[str, list[dict[str, Any]]], rng: random.Random) -> None:
    vocab = _vocab()
    uses: dict[str, list[dict[str, str]]] = {}
    counts: dict[str, int] = {}
    for name, slots in batch.items():
        for slot in slots:
            lo = slot["lo"]
            previous = uses.setdefault(lo, [])
            while True:
                fingerprint = {
                    "task_shape": rng.choice(vocab["task_shape"]),
                    "concept": f"c-{lo.replace('.', '-').lower()}-{len(previous) + 1}",
                    "evidence_kind": rng.choice(vocab["evidence_kind"]),
                    "direction": rng.choice(vocab["direction"]),
                }
                if all(
                    sum(fingerprint[f] != other[f] for f in K.FINGERPRINT_DISTANCE_FIELDS)
                    >= K.FINGERPRINT_MIN_DIFFERENCES
                    for other in previous
                ):
                    break
            previous.append(fingerprint)
            slot["fingerprint"] = fingerprint
            used = counts.get(lo, 0)
            eks = sorted({f"{lo}.{(used + k) % EKS_PER_LO + 1}" for k in range(2)})
            slot["ek"] = eks
            counts[lo] = used + 1


def _frq(name: str, rng: random.Random) -> dict[str, Any]:
    plan = FRQS[name]
    vocab = _vocab()
    parts = []
    for part, sub, verb, skill, lo, refs in plan["parts"]:
        parts.append(
            {
                "part": part,
                "sub": sub,
                "verb": verb,
                "skill": skill,
                "lo": [lo],
                "source_refs": refs,
                "fingerprint": {
                    "task_shape": rng.choice(vocab["task_shape"]),
                    "concept": f"frq-{name}-{part.lower()}{sub or ''}",
                    "evidence_kind": rng.choice(vocab["evidence_kind"]),
                    "direction": rng.choice(vocab["direction"]),
                },
            }
        )
    return {
        "device": plan["device"],
        "sources": [{"kind": kind} for kind in plan["sources"]],
        "parts": parts,
        "points_split": plan["points_split"],
    }


def build() -> dict[str, dict[str, Any]]:
    """The fixture index document and the two blueprints, by file stem."""
    rng = random.Random("apcy-blueprint-fixtures-1")
    batch = {}
    for name, config in EXAMS.items():
        while name not in batch:
            try:
                batch[name] = _plan_exam(name, config, rng)
            except _Retry:
                continue
    grids: list[list[str | None]] = []
    for slots in batch.values():
        grid = _plan_keys(slots, rng, grids[0] if grids else None)
        grids.append(grid)
        for slot, key in zip(slots, grid, strict=True):
            slot["planned_key"] = key
    _fingerprints(batch, rng)
    documents: dict[str, dict[str, Any]] = {"index": fixture_index()}
    for name, slots in batch.items():
        split = [sum(1 for s in slots if int(s["skill"][0]) == c) for c in K.SKILL_CATEGORIES]
        documents[name] = {
            "schema_version": 1,
            "exam": name,
            "skill_split": split,
            "slots": slots,
            "frq": _frq(name, rng),
        }
    return documents


def render(name: str, document: dict[str, Any]) -> str:
    if name == "index":
        header = (
            "# Fixture framework index for the blueprint fixtures: ids only, invented for tests.\n"
            "# Same nesting as specs/framework/unit-N.yaml, gathered under `units`.\n"
        )
        return header + yaml.safe_dump(document, sort_keys=False, default_flow_style=None)
    lines = [
        f"# Fixture blueprint {name} (generated by tests/blueprint_fixture_gen.py; do not edit).",
        "schema_version: 1",
        f"exam: {name}",
        f"skill_split: {document['skill_split']}",
        "slots:",
    ]
    for slot in document["slots"]:
        flow = yaml.safe_dump(slot, sort_keys=False, default_flow_style=True, width=10**6)
        lines.append(f"  - {flow.strip()}")
    frq = yaml.safe_dump({"frq": document["frq"]}, sort_keys=False, default_flow_style=None)
    return "\n".join(lines) + "\n" + frq


def main(argv: list[str]) -> int:
    documents = build()
    for name, document in documents.items():
        path = OUT / f"{name}.yaml" if name != "index" else OUT / "index.yaml"
        text = render(name, document)
        if "--write" in argv:
            OUT.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            print(f"wrote {path}")
        elif not path.exists() or path.read_text(encoding="utf-8") != text:
            print(f"{path}: differs from the generator output", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
