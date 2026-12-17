"""Verify canonical MCQ records against their registered content predicates."""

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from apcy.package import resolve_stimulus
from apcy.schemas import schema_errors
from apcy.validate import _find_targets
from apcy.verify_hooks import HOOKS, PrintedItem
from apcy.yamlio import LoadError, load_yaml


@dataclass
class VerificationReport:
    verified: int = 0
    conceptual: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    def read(self, path: Path, schema: str) -> dict[str, Any] | None:
        try:
            data = load_yaml(path)
        except LoadError as error:
            self.errors.append(str(error))
            return None
        problems = schema_errors(schema, data)
        label = data.get("id") if isinstance(data, dict) else None
        where = f"{path} ({label})" if label else str(path)
        self.errors.extend(f"{where}: {name}: {error}" for name, error in problems)
        return None if problems else data


def _matching_letters(item: dict[str, Any], stimuli: dict[str, dict[str, Any]]) -> list[str]:
    name = item["verification"]["hook"]
    hook = HOOKS.get(name)
    if hook is None:
        raise ValueError(f"unknown verification hook {name!r}")
    slot = item["stimulus"]
    if isinstance(slot, dict) and "ref" in slot and slot["ref"] not in stimuli:
        raise ValueError(f"missing stimulus {slot['ref']!r}")
    stimulus = resolve_stimulus(item, stimuli)
    letters = tuple(sorted(item["options"]))
    printed = PrintedItem(
        item["stem"],
        [] if stimulus is None else stimulus["blocks"],
        tuple(item["options"][letter] for letter in letters),
    )
    results = tuple(hook(printed))
    if len(results) != len(letters) or any(type(result) is not bool for result in results):
        raise ValueError(f"hook {name!r} must return one boolean per printed option")
    return [letter for letter, result in zip(letters, results, strict=True) if result]


def verify_path(path: Path) -> VerificationReport:
    report = VerificationReport()
    exams, _ = _find_targets(path)
    if not exams:
        report.errors.append(f"{path}: no exam record directories found")
    for exam in exams:
        manifest = report.read(exam / "manifest.yaml", "exam-manifest")
        item_paths = sorted((exam / "items").glob("*.yaml"))
        if manifest is not None and len(item_paths) != manifest["section1"]["question_count"]:
            report.errors.append(f"{exam}: MCQ record count does not match manifest")
        stimuli = {}
        for source in sorted((exam / "stimuli").glob("*.yaml")):
            record = report.read(source, "stimulus")
            if record is not None:
                stimuli[record["id"]] = record
        for item_path in item_paths:
            item = report.read(item_path, "item")
            if item is None:
                continue
            label = item["id"]
            if item["verification"]["kind"] == "none":
                report.conceptual.append(label)
                continue
            try:
                matches = _matching_letters(item, stimuli)
                if len(matches) != 1:
                    options = ", ".join(matches) or "none"
                    raise ValueError(f"correct option is not unique (matches: {options})")
                if matches[0] != item["key"]:
                    raise ValueError(f"computed {matches[0]} but key is {item['key']}")
            except (ValueError, KeyError, TypeError, re.error) as error:
                report.errors.append(f"{item_path} ({label}): {error}")
            else:
                report.verified += 1
    return report


def main(path: str) -> int:
    report = verify_path(Path(path))
    for error in report.errors:
        print(error, file=sys.stderr)
    print(f"apcy verify: {report.verified} script-verified, {len(report.conceptual)} conceptual")
    if report.conceptual:
        print("Conceptual items:")
        for label in report.conceptual:
            print(f"  {label}")
    return int(bool(report.errors))
