"""`apcy verify`: run every computed item's hook and list the conceptual ones."""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from apcy import drill_bank
from apcy.schemas import schema_errors
from apcy.validate import Report, validate_drills
from apcy.verify import registry
from apcy.verify.items import OPTION_LABELS, ParsedItem, StimulusError, parse_item
from apcy.yamlio import LoadError, load_yaml

VERIFIED = "verified"
CONCEPTUAL = "conceptual"
FAILED = "failed"


@dataclass
class Outcome:
    item_id: str
    path: Path
    status: str
    message: str = ""


@dataclass
class ExamResult:
    root: Path
    outcomes: list[Outcome] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)  # records that could not be read

    def count(self, status: str) -> int:
        return sum(1 for outcome in self.outcomes if outcome.status == status)

    @property
    def failed(self) -> bool:
        return bool(self.errors) or self.count(FAILED) > 0


def check_hook(parsed: ParsedItem, name: str, key: str) -> str | None:
    """Run the named hook on the printed item. None when exactly the keyed option satisfies it;
    otherwise a message that names the item."""
    try:
        function = registry.lookup(name)
    except registry.UnknownHook as error:
        return f"{parsed.id}: {error}"
    try:
        flags = registry.normalize_result(function(parsed))
    except registry.HookResultError as error:
        return f"{parsed.id}: hook {name} is broken: {error}"
    except Exception as error:  # a hook that cannot read its item is a finding, not a crash
        return (
            f"{parsed.id}: hook {name} could not evaluate the item: {type(error).__name__}: {error}"
        )
    chosen = [label for label, flag in zip(OPTION_LABELS, flags, strict=True) if flag]
    if not chosen:
        return (
            f"{parsed.id}: no option satisfies the predicate of hook {name} "
            f"(the printed options do not contain the computed answer; key is {key})"
        )
    if len(chosen) > 1:
        return (
            f"{parsed.id}: not unique: options {', '.join(chosen)} all satisfy the predicate "
            f"of hook {name} (key is {key})"
        )
    if chosen[0] != key:
        return (
            f"{parsed.id}: key is {key} but the predicate of hook {name} selects {chosen[0]} "
            f"(wrong key letter)"
        )
    return None


def check_item(item: dict[str, Any], stimuli: dict[str, dict[str, Any]]) -> tuple[str, str]:
    """Status and message for one validated item record."""
    verification = item.get("verification")
    if not isinstance(verification, dict):
        return FAILED, f"{item['id']}: no verification block (mark it computed or none)"
    kind, name = verification.get("kind"), verification.get("hook")
    if kind not in ("computed", "none"):
        return FAILED, f"{item['id']}: verification kind {kind!r} is neither computed nor none"
    if kind == "computed" and (not isinstance(name, str) or name in ("", "none")):
        return FAILED, f"{item['id']}: marked computed but no hook is named"
    # A conceptual item runs no hook, but the printed question must still be whole: a reference
    # to a stimulus the exam does not hold is a defect whether or not a script reads the item.
    try:
        parsed = parse_item(item, stimuli)
    except StimulusError as error:
        return FAILED, str(error)
    if kind == "none":
        return CONCEPTUAL, ""
    message = check_hook(parsed, name, item["key"])
    return (VERIFIED, "") if message is None else (FAILED, message)


def _load(directory: Path, schema: str, result: ExamResult) -> list[tuple[Path, dict[str, Any]]]:
    loaded = []
    for path in sorted(directory.glob("*.yaml")):
        try:
            data = load_yaml(path)
        except LoadError as error:
            where = f"{error.path}:{error.line}" if error.line else error.path
            result.errors.append(f"{where}: (file): {error.message}")
            continue
        problems = schema_errors(schema, data)
        if problems:
            result.errors.extend(f"{path}: {where}: {message}" for where, message in problems)
            continue
        loaded.append((path, data))
    return loaded


def _check_manifest(
    root: Path, items: list[dict[str, Any]], result: ExamResult, *, partial: bool
) -> None:
    """Only an explicit draft run may omit the manifest or leave questions open."""
    path = root / "manifest.yaml"
    numbers = sorted(item["number"] for item in items)
    repeated = sorted({n for n in numbers if numbers.count(n) > 1})
    if partial and not path.exists():
        if repeated:
            result.errors.append(f"{root}: (exam): repeated {', '.join(map(str, repeated))}")
        if not items and not result.errors:
            result.errors.append(f"{root}: (exam): no question records in items/ (empty exam)")
        return
    try:
        manifest = load_yaml(path)
    except LoadError as error:
        where = f"{error.path}:{error.line}" if error.line else error.path
        result.errors.append(f"{where}: (file): {error.message}")
        return
    problems = schema_errors("exam-manifest", manifest)
    if problems:
        result.errors.extend(f"{path}: {where}: {message}" for where, message in problems)
        return
    if result.errors:  # unreadable records already explain a short count
        return
    expected = manifest["section1"]["question_count"]
    if not items:
        result.errors.append(f"{root}: (exam): no question records in items/ (empty exam)")
        return
    if not partial and len(items) != expected:
        result.errors.append(
            f"{path}: section1.question_count: manifest says {expected} question(s) but "
            f"{len(items)} item record(s) were read"
        )
    missing = [] if partial else sorted(set(range(1, expected + 1)) - set(numbers))
    extra = sorted(set(numbers) - set(range(1, expected + 1)))
    if missing or extra or repeated:
        detail = [
            f"{label} {', '.join(map(str, values))}"
            for label, values in (
                ("missing", missing),
                ("outside 1-N", extra),
                ("repeated", repeated),
            )
            if values
        ]
        result.errors.append(
            f"{root}: (exam): item numbers are not 1 to {expected}: {'; '.join(detail)}"
        )


def verify_exam(root: Path, *, partial: bool = False) -> ExamResult:
    result = ExamResult(root)
    stimuli = {data["id"]: data for _, data in _load(root / "stimuli", "stimulus", result)}
    loaded = _load(root / "items", "item", result)
    for path, item in loaded:
        if item["bank"] != "exam":
            result.errors.append(f"{path}: bank: exam records must use bank: exam")
            continue
        status, message = check_item(item, stimuli)
        result.outcomes.append(Outcome(item["id"], path, status, message))
    result.outcomes.sort(key=lambda outcome: outcome.item_id)
    _check_manifest(root, [item for _, item in loaded], result, partial=partial)
    return result


def find_exams(path: Path) -> list[Path]:
    if (path / "manifest.yaml").is_file():
        return [path]
    return sorted(candidate.parent for candidate in path.rglob("manifest.yaml"))


def main(argv: list[str], *, partial: bool = False) -> int:
    if not argv:
        print("usage: apcy verify <path> [<path> ...]", file=sys.stderr)
        return 2
    results: list[ExamResult] = []
    for argument in argv:
        path = Path(argument)
        if partial:
            results.append(verify_exam(path, partial=True))
            continue
        if drill_bank.bank_root(path) is not None:
            report = Report()
            topics = validate_drills(path, report)
            if report.errors:
                results.append(ExamResult(path, errors=report.errors))
            for topic, items in topics.items():
                result = ExamResult(topic)
                for source, item in items.items():
                    result.outcomes.append(Outcome(item["id"], source, *check_item(item, {})))
                results.append(result)
            continue
        found = find_exams(path) if path.is_dir() else []
        if not found:
            print(
                f"{path}: (file): no exam directory (a folder holding manifest.yaml)",
                file=sys.stderr,
            )
            return 1
        results.extend(verify_exam(root) for root in found)
    problems = 0
    for result in results:
        for error in result.errors:
            print(error, file=sys.stderr)
            problems += 1
        for outcome in result.outcomes:
            if outcome.status == FAILED:
                print(f"{outcome.path}: verification: {outcome.message}", file=sys.stderr)
                problems += 1
    verified = sum(result.count(VERIFIED) for result in results)
    conceptual = sum(result.count(CONCEPTUAL) for result in results)
    failed = sum(result.count(FAILED) for result in results)
    if problems:
        print(
            f"apcy verify: {problems} problem(s); {verified} script-verified, "
            f"{conceptual} conceptual, {failed} failed",
            file=sys.stderr,
        )
    else:
        print(f"apcy verify: ok ({verified} script-verified, {conceptual} conceptual)")
        for result in results:
            print(
                f"  {result.root}: {result.count(VERIFIED)} script-verified, "
                f"{result.count(CONCEPTUAL)} conceptual"
            )
    # The conceptual items are listed whether or not verification passed: a failing run still
    # shows which items no script covers.
    for result in results:
        names = [o.item_id for o in result.outcomes if o.status == CONCEPTUAL]
        if names:
            print(f"conceptual in {result.root.name} (not script-verified): {_ranges(names)}")
    return 1 if problems else 0


def _ranges(item_ids: list[str]) -> str:
    """`fx-a-q01, fx-a-q02, fx-a-q03, fx-a-q07` -> `q01-q03, q07` (ids are `<exam>-qNN`)."""
    numbers = sorted(int(item_id.rsplit("-q", 1)[1]) for item_id in item_ids)
    runs: list[list[int]] = []
    for number in numbers:
        if runs and number == runs[-1][1] + 1:
            runs[-1][1] = number
        else:
            runs.append([number, number])
    return ", ".join(
        f"q{a:02d}" if a == b else f"q{a:02d}-q{b:02d}" if b - a > 1 else f"q{a:02d}, q{b:02d}"
        for a, b in runs
    )
