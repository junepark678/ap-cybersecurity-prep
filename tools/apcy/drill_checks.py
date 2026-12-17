"""Topic drill checks against the certified framework, plans and exam bank."""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Iterator
from hashlib import sha256
from pathlib import Path
from typing import Any

from apcy import blueprint
from apcy.blueprint_constants import EXAMS
from apcy.calibration import concept_matches
from apcy.content_artifacts import harvest
from apcy.content_lint import load_lexicon, load_registry
from apcy.content_text import all_strings, inline, item_segments, scan_text
from apcy.drill_bank import Topics
from apcy.dupes.bank import FINGERPRINT_PARTS
from apcy.dupes.checks import FINGERPRINT_FAIL_AT
from apcy.package import canonical_json
from apcy.validate import part_label
from apcy.yamlio import load_any, load_yaml


def check_plans(topics: Topics, errors: list[str]) -> None:
    index = blueprint.read_index(blueprint.FRAMEWORK_DIR)
    calibration = load_yaml(Path("specs/calibration.yaml"))
    samples = {sample["id"]: sample["lo"] for sample in calibration["sample_mcq"]}
    planned = defaultdict(list)
    for number in range(1, EXAMS + 1):
        path = blueprint.BLUEPRINT_DIR / f"exam-{number}.yaml"
        form, problems = blueprint.load_blueprint(path)
        if problems:
            errors.extend(problems)
            continue
        for slot in form["slots"]:
            planned[slot["lo"]].append((f"{path} slot {slot['number']}", slot["fingerprint"]))
        for part in form["frq"]["parts"]:
            for lo in part["lo"]:
                planned[lo].append((f"{path} FRQ {part_label(part)}", part["fingerprint"]))

    for items in topics.values():
        for path, item in items.items():
            lo = item["lo"]
            if index.lo_topic.get(lo) != item["topic"]:
                errors.append(f"{path}: lo: unknown framework objective {lo}")
            for ek in item["ek"]:
                if index.ek_lo.get(ek) != lo:
                    errors.append(f"{path}: ek: unknown framework fact {ek} for {lo}")
            if item["skill"] not in index.skills:
                errors.append(f"{path}: skill: unknown framework skill {item['skill']}")
            fp = item["fingerprint"]
            for label, other in planned[lo]:
                same = [key for key in FINGERPRINT_PARTS if fp[key] == other[key]]
                if len(same) >= FINGERPRINT_FAIL_AT:
                    errors.append(
                        f"{path}: fingerprint matches {label} on {lo} in {', '.join(same)}"
                    )
            # Follow the plans' conservative exclusion: changing the exhibit or
            # direction alone cannot clear a sample's shape and LO or concept.
            for avoided in calibration["avoid"]["mcq"]:
                if fp["task_shape"] == avoided["shape"] and (
                    lo == samples[avoided["id"]] or concept_matches(avoided, fp["concept"])
                ):
                    errors.append(f"{path}: fingerprint matches avoid.mcq {avoided['id']}")


def _artifacts(value: Any) -> Iterator[bytes]:
    """Identical exhibits can be reused without copying a name or address."""
    if isinstance(value, list):
        for child in value:
            yield from _artifacts(child)
    elif isinstance(value, dict):
        if value.get("type") in ("log", "table", "code", "message", "excerpt", "figure"):
            yield canonical_json(value)
        for child in value.values():
            yield from _artifacts(child)


def _inline_texts(value: Any) -> Iterator[str]:
    """Find inline arrays even inside a compiled question, rubric or table cell."""
    if isinstance(value, list):
        for child in value:
            yield from _inline_texts(child)
    elif isinstance(value, dict):
        for name, child in value.items():
            if isinstance(child, list):
                if name in ("text", "caption"):
                    yield inline(child)
                elif name in ("items", "columns", "earn_examples", "no_earn_examples"):
                    yield from (inline(cell) for cell in child if isinstance(cell, list))
                elif name == "rows" and value.get("type") == "table":
                    for row in child:
                        if isinstance(row, list):
                            yield from (inline(cell) for cell in row if isinstance(cell, list))
            yield from _inline_texts(child)


def check_isolation(topics: Topics, errors: list[str]) -> None:
    """Check names and actual drill artifacts even in packages or non-record files."""
    registry = load_registry(Path("."), errors)
    if registry is None:
        return
    lexicon = load_lexicon(Path("."), registry)
    markers = set()
    exhibits = {}
    figures = {}
    for topic, items in topics.items():
        for figure in (topic / "figures").glob("*.svg"):
            markers.add(figure.name)
            figures[sha256(figure.read_bytes()).digest()] = figure
        for source, item in items.items():
            exhibits.update((artifact, source) for artifact in _artifacts(item))
            markers.update((item["id"], item["scenario"]))
            for segment in item_segments(item):
                for artifact in harvest(segment.text, segment.ctx, lexicon, segment.file_field):
                    if artifact.key:
                        markers.add(artifact.key)
    for category, entries in registry.values["study"].items():
        if category != "address_blocks":
            markers.update(entries)
    pattern = re.compile(
        r"(?<![\w-])(?:" + "|".join(map(re.escape, sorted(markers))) + r")(?![\w-])", re.I
    )
    paths = sorted(Path("exams").rglob("*")) + sorted(Path("build").glob("*/package.json"))
    for path in paths:
        if not path.is_file():
            continue
        if figures and path.suffix.lower() == ".svg":
            if source := figures.get(sha256(path.read_bytes()).digest()):
                errors.append(f"{path}: repeats a drill figure from {source}")
        text = f"{path}\n" + path.read_text(encoding="utf-8", errors="replace")
        if path.suffix in (".yaml", ".json"):
            record = load_any(path)
            if isinstance(record, dict) and record.get("bank") == "drill":
                errors.append(f"{path}: drill record inside exam bank")
            for artifact in _artifacts(record):
                if artifact in exhibits:
                    errors.append(f"{path}: repeats an artifact from {exhibits[artifact]}")
            text += "\n" + "\n".join(value for _, value in all_strings(record))
            text += "\n" + "\n".join(_inline_texts(record))
        if hit := pattern.search(scan_text(text)):
            errors.append(f"{path}: drill identifier or study artifact in exam: {hit[0]!r}")
