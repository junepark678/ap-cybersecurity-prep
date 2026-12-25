"""`apcy trainer pack DIR -o FILE`: gate new questions and write them as a dropped pack.

DIR holds `content/<program>/<skill>/items.yaml` and, once solved, `review.yaml`, laid out like
trainer/. Ids are `x-<pack>-001`, where `<pack>` is the output file's name. The gates are those of
`apcy trainer check` for hand-written questions, the blind solve and the comparison with the mocks
and the built-in bank among them, plus what a dropped pack may not be (ADR 0010 sections 2.9 and
3.5). There is no lock: a pack is replaced whole. FILE is written only when every gate passes.
"""

from __future__ import annotations

import json
import os
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

from apcy import blocks
from apcy.dupes import trainer as similar
from apcy.schemas import format_path
from apcy.trainer import check, review
from apcy.trainer.load import Bank, Report, Skill, load

GATES = ("files", "pack", "schema", "content", "text", "blind solves", "balance", "duplicates")
NAME = re.compile(r"([a-z0-9]{1,24})\.json")
MOST_ITEMS = 500
MOST_BYTES = 1_000_000


def _traps(root: Path, skill: Skill) -> set[str]:
    """The traps of the built-in sheet: a pack brings none of its own."""
    bank, _ = load(root, targets=[skill.id])
    sheet = bank.skills[skill.id].sheet
    rows = sheet.get("traps") if isinstance(sheet, dict) else None
    return {str(row.get("id")) for row in rows or [] if isinstance(row, dict)}


def _shape_of_pack(skill: Skill, report: Report) -> None:
    """What the trainer schema allows in the bank and a dropped pack may not hold."""
    for name, value in (("sheet.yaml", skill.sheet), ("lock.json", skill.lock)):
        if value is not None:
            report.add(f"{skill.path}/{name}", "a pack holds questions only")
    for item in skill.items:
        for field, value in check.block_lists(item.data):
            for here, block in blocks.iter_blocks(value, field):
                if block.get("type") == "figure":
                    report.add(item.path, f"{here}: a pack cannot hold figures", item.id, item.line)
                elif block.get("type") == "diagram" and not _diagram_holds(block.get("data")):
                    message = f"{here}: a step of the diagram is missing or named twice"
                    report.add(item.path, message, item.id, item.line)


def _diagram_holds(data: Any) -> bool:
    try:
        nodes = [node["id"] for node in data["nodes"]]
        ends = {edge[end] for edge in data["edges"] for end in ("from", "to")}
    except (KeyError, TypeError):
        return True  # the schema names it
    return len(set(nodes)) == len(nodes) and ends <= set(nodes)


def _check_skill(
    rules: check.Rules,
    bank: Bank,
    skill: Skill,
    pack: str,
    reports: dict[str, Report],
    seen: set[str],
) -> None:
    by_position = check._file_schema(skill, reports["schema"]) if skill.document else {}
    traps = _traps(rules.root, skill)
    for position, item in enumerate(skill.items):
        schema = by_position.get(position, [])
        for field, message in schema:
            reports["schema"].add(item.path, f"{field}: {message}", item.id, item.line)
        if item.id in seen:
            reports["content"].add(item.path, "id: is used by two items", item.id, item.line)
        seen.add(item.id)
        try:
            found = list(check._item_rules(rules, skill, item, traps, pack))
            if skill.program == "cy":
                found += check._cyber_words(rules, item.data)
        except (KeyError, TypeError, AttributeError, ValueError):
            if not schema:
                raise
            found = []  # the schema problems already say what is malformed
        for field, message in found:
            reports["content"].add(item.path, f"{field}: {message}", item.id, item.line)
        segments = check.item_segments(item.data)
        reports["text"].problems += check._text_rules(rules, skill, segments, item.path)
    review.check_review(skill, reports["blind solves"])
    check._balance(bank, skill, reports["balance"])


def _duplicates(root: Path, skills: list[Skill], report: Report) -> None:
    """Against the mocks, the built-in hand-written and drill items, and the pack itself."""
    mine = {item.id: item for skill in skills for item in skill.items}
    if not mine:
        return
    built_in, _ = load(root, targets=[skills[0].id])
    others = [
        (item.data, item.origin)
        for skill in built_in.skills.values()
        for item in skill.items
        if item.origin != "template" and item.id not in mine
    ]
    ours = [(item.data, item.origin) for item in mine.values()]
    result = similar.compare(root, others + ours, set(mine))
    report.problems.extend(result.errors)
    for match in result.failing:
        item = mine[match.item]
        other = match.other if match.source == "trainer" else f"mock {match.source} {match.other}"
        message = f"near-duplicate of {other} ({match.view} score {match.score:.2f})"
        report.add(item.path, message, item.id, item.line)


def _once(reports: dict[str, Report]) -> dict[str, Report]:
    """Two checks can see one fault."""
    for report in reports.values():
        report.problems = list(dict.fromkeys(report.problems))
    return reports


def gate(root: Path, source: Path, output: Path) -> tuple[dict[str, Report], str | None]:
    """A report for each gate, and the pack's text when all of them pass."""
    reports = {name: Report() for name in GATES}
    named = NAME.fullmatch(output.name)
    if not named:
        reports["pack"].add(
            output.name, "the app reads only names of 1 to 24 small letters and digits, then .json"
        )
    name = named[1] if named else "pack"
    bank, loaded = load(root, source)
    reports["files"].problems += loaded.problems
    skills = [skill for skill in bank.skills.values() if skill.items or skill.sheet is not None]
    count = sum(len(skill.items) for skill in skills)
    if not count:
        reports["files"].add(source.as_posix(), "no content/<program>/<skill>/items.yaml to pack")
        return reports, None
    if count > MOST_ITEMS:
        reports["pack"].add(source.as_posix(), f"{count} questions; a pack holds {MOST_ITEMS}")
        return reports, None
    rules = check.Rules(root)
    reports["text"].problems += rules.errors
    seen: set[str] = set()
    for skill in skills:
        _shape_of_pack(skill, reports["pack"])
        _check_skill(rules, bank, skill, name, reports, seen)
    document = {
        "format": 1,
        "id": name,
        "items": [{"skill": skill.id, **item.data} for skill in skills for item in skill.items],
        "sheets": [],
    }
    # The rest reads inside the questions, which only a well-formed pack allows.
    if reports["schema"].problems:
        return _once(reports), None
    reports["schema"].problems += [
        f"{name}.json: {format_path(where)}: {message}"
        for where, message in check.schema_problems("trainer-pack", document)
    ]
    _duplicates(root, skills, reports["duplicates"])
    text = json.dumps(document, ensure_ascii=True, separators=(",", ":"), allow_nan=False) + "\n"
    if len(text) > MOST_BYTES:
        reports["pack"].add(f"{name}.json", f"{len(text)} bytes; a pack holds {MOST_BYTES}")
    _once(reports)
    return reports, None if any(r.problems for r in reports.values()) else text


def run(root: Path, source: Path, output: Path) -> int:
    reports, text = gate(root, source, output)
    failed = [name for name, report in reports.items() if report.problems]
    for name in failed:
        for problem in reports[name].problems:
            print(f"{name}: {problem}", file=sys.stderr)
    if text is None:
        print(f"Gates failed: {', '.join(failed)}. No pack was written.", file=sys.stderr)
        if "blind solves" in failed:
            print(
                f"For the solves: `uv run apcy trainer solve-sheet SKILL --source {source}`, then "
                f"`uv run apcy trainer record-solve --source {source} ANSWERS`.",
                file=sys.stderr,
            )
        return 1
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        # Renamed into place, so that a synced folder never holds half of it.
        with tempfile.NamedTemporaryFile(
            "w", dir=output.parent, prefix=".", suffix=".tmp", delete=False, encoding="ascii"
        ) as out:
            out.write(text)
        os.replace(out.name, output)
        os.chmod(output, 0o644)
    except OSError as error:
        print(f"Not written: {output}: {error.strerror}", file=sys.stderr)
        return 1
    print(f"Pack written to {output}: {len(json.loads(text)['items'])} questions")
    return 0
