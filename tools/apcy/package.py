"""Content hashes and the assembly of an exam package from canonical records.

This is the reference recipe that docs/contracts.md describes, and a consistency checker:
`apcy validate` uses `build_package` to confirm that a committed package.json still matches its
records. It is not the assembler. A0.4 owns assembly (selection, ordering, writing the file) and is
expected to reuse these functions.
"""

from __future__ import annotations

import copy
import hashlib
import json
import unicodedata
from typing import Any

SCHEMA_VERSION = 1

# Fields of an item record that feed its content hash. Everything else is administrative.
ITEM_HASH_FIELDS = (
    "unit",
    "topic",
    "lo",
    "ek",
    "skill_category",
    "skill",
    "ai_support",
    "stimulus",
    "stem",
    "options",
    "key",
    "option_order",
    "judgment",
    "runner_up",
    "option_evidence",
    "misconception_tags",
    "explanation",
    "difficulty",
    "fingerprint",
    "scenario",
    "artifacts",
)
# FRQ part fields left out of the FRQ hash.
FRQ_PART_UNHASHED = ("notes", "verification")
FRQ_UNHASHED = ("schema_version", "exam")


def _nfc(value: Any) -> Any:
    if isinstance(value, str):
        return unicodedata.normalize("NFC", value)
    if isinstance(value, list):
        return [_nfc(item) for item in value]
    if isinstance(value, dict):
        return {unicodedata.normalize("NFC", key): _nfc(item) for key, item in value.items()}
    return value


def canonical_json(value: Any) -> bytes:
    """Sorted keys, UTF-8, NFC, no insignificant whitespace."""
    text = json.dumps(_nfc(value), sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return text.encode("utf-8")


def sha256_hex(value: Any) -> str:
    return hashlib.sha256(canonical_json(value)).hexdigest()


def resolve_stimulus(item: dict[str, Any], stimuli: dict[str, dict[str, Any]]) -> Any:
    """The stimulus as it enters the hash: inline blocks, or the referenced record's content."""
    slot = item.get("stimulus")
    if isinstance(slot, dict) and "ref" in slot:
        record = stimuli[slot["ref"]]
        return {"title": record["title"], "kind": record["kind"], "blocks": record["blocks"]}
    return slot


def item_hash(item: dict[str, Any], stimuli: dict[str, dict[str, Any]]) -> str:
    material = {name: item[name] for name in ITEM_HASH_FIELDS if name in item}
    material["stimulus"] = resolve_stimulus(item, stimuli)
    return sha256_hex(material)


def frq_hash(frq: dict[str, Any]) -> str:
    material = {name: value for name, value in frq.items() if name not in FRQ_UNHASHED}
    material["parts"] = [
        {name: value for name, value in part.items() if name not in FRQ_PART_UNHASHED}
        for part in frq["parts"]
    ]
    return sha256_hex(material)


def manifest_hash(manifest: dict[str, Any]) -> str:
    """The parts of the manifest a student sees or is timed by: title, minutes, directions, break.

    `exam` and `question_count` are left out: the first is the directory name, the second is
    implied by the items.
    """
    return sha256_hex(
        {
            "title": manifest["title"],
            "section1": {
                "minutes": manifest["section1"]["minutes"],
                "directions": manifest["section1"]["directions"],
            },
            "break_minutes": manifest["break_minutes"],
            "section2": {
                "minutes": manifest["section2"]["minutes"],
                "directions": manifest["section2"]["directions"],
            },
        }
    )


def exam_hash(item_hashes: list[str], frq_digest: str, manifest_digest: str) -> str:
    return sha256_hex({"items": item_hashes, "frq": frq_digest, "manifest": manifest_digest})


def build_package(
    manifest: dict[str, Any],
    items: list[dict[str, Any]],
    stimuli: dict[str, dict[str, Any]],
    frq: dict[str, Any],
) -> dict[str, Any]:
    """Assemble the exam-package object. `items` must already be ordered by number."""
    ordered = sorted(items, key=lambda item: item["number"])
    questions = []
    for item in ordered:
        slot = item["stimulus"]
        is_ref = isinstance(slot, dict) and "ref" in slot
        questions.append(
            {
                "number": item["number"],
                "id": item["id"],
                "layout": "split" if is_ref else "single",
                "stimulus": copy.deepcopy(slot),
                "stem": copy.deepcopy(item["stem"]),
                "options": copy.deepcopy(item["options"]),
            }
        )
    answer_parts = []
    for part in frq["parts"]:
        answer_parts.append(
            {
                name: copy.deepcopy(part[name])
                for name in (
                    "part",
                    "sub",
                    "points",
                    "skill",
                    "lo",
                    "evidence_rows",
                    "model_response",
                    "earn_rules",
                    "no_earn_rules",
                    "earn_examples",
                    "no_earn_examples",
                    "notes",
                )
            }
        )
    hashes = [item_hash(item, stimuli) for item in ordered]
    package = {
        "schema_version": SCHEMA_VERSION,
        "exam": manifest["exam"],
        "title": manifest["title"],
        "exam_hash": exam_hash(hashes, frq_hash(frq), manifest_hash(manifest)),
        "section1": {
            "minutes": manifest["section1"]["minutes"],
            "directions": copy.deepcopy(manifest["section1"]["directions"]),
            "stimuli": [
                {
                    name: copy.deepcopy(stimuli[key][name])
                    for name in ("id", "title", "kind", "blocks")
                }
                for key in sorted(stimuli)
            ],
            "questions": questions,
        },
        "break_minutes": manifest["break_minutes"],
        "section2": {
            "minutes": manifest["section2"]["minutes"],
            "directions": copy.deepcopy(manifest["section2"]["directions"]),
            "sources": copy.deepcopy(frq["sources"]),
            "parts": [
                {
                    name: copy.deepcopy(part[name])
                    for name in ("part", "sub", "verb", "prompt", "points")
                }
                for part in frq["parts"]
            ],
        },
        "answers": {
            "keys": [{"number": item["number"], "key": item["key"]} for item in ordered],
            "explanations": [
                {
                    "number": item["number"],
                    "explanation": copy.deepcopy(item["explanation"]),
                    "option_evidence": copy.deepcopy(item["option_evidence"]),
                }
                for item in ordered
            ],
            "alignment": [
                {
                    "number": item["number"],
                    "unit": item["unit"],
                    "topic": item["topic"],
                    "lo": item["lo"],
                    "ek": list(item["ek"]),
                    "skill_category": item["skill_category"],
                    "skill": item["skill"],
                    "difficulty": item["difficulty"],
                }
                for item in ordered
            ],
            "scoring": {
                "parts": answer_parts,
                "assessed_lo": list(frq["assessed_lo"]),
                "assessed_skills": list(frq["assessed_skills"]),
            },
        },
    }
    return package


def question_part(package: dict[str, Any]) -> dict[str, Any]:
    """The package with its answers object removed."""
    return {name: value for name, value in package.items() if name != "answers"}


def dumps_package(package: dict[str, Any]) -> str:
    """The one serialization of package.json: sorted keys, two-space indent, final newline."""
    return json.dumps(package, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
