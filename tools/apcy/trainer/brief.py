"""`apcy trainer brief FOLDER -o FILE`: what to write next, from the sync folder's reports.

Each device writes `reports/<device>.json` (ADR 0010 section 2.9) over the answers of every device
it has synced with, so the brief is made from the one with the latest answer. It tells whoever
writes a pack the weak skills, the missed questions with their traps, and the goals. It holds a real
learner's results, so it is never written inside a git checkout.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

from apcy.schemas import schema_errors
from apcy.trainer.load import CONTENT, SKILLS, read_yaml
from apcy.yamlio import LoadError, load_json

# Conflict copies and half-written files have other names.
REPORT = re.compile(r"[0-9a-f]{16}\.json")
PROGRAMS = {
    "cy": "Cybersecurity",
    "bc": "Calculus BC",
    "sat-rw": "Reading and Writing",
    "sat-math": "SAT Math",
}


def checkout_of(path: Path) -> Path | None:
    """The git checkout that would hold the file at `path`, if any."""
    for directory in path.resolve().parents:
        if (directory / ".git").exists():
            return directory
    return None


def read_reports(folder: Path) -> tuple[list[dict[str, Any]], list[str]]:
    reports, problems = [], []
    directory = folder / "reports"
    for path in sorted(directory.glob("*.json")) if directory.is_dir() else []:
        if not REPORT.fullmatch(path.name):
            continue
        try:
            report = load_json(path)
        except LoadError as error:
            problems.append(str(error))
            continue
        errors = schema_errors("trainer-report", report)
        if errors:
            where, message = errors[0]
            problems.append(f"{path.name}: not a report: {where}: {message}")
        else:
            reports.append(report)
    return reports, problems


def level(strength: float) -> str:
    """The level the app asks of a skill at that strength (ADR 0010 section 3.9 rule 5)."""
    return "easy" if strength < 0.5 else "medium" if strength < 0.75 else "hard"


def _latest(report: dict[str, Any]) -> int:
    return max((row["last"] for row in report["skills"]), default=0)


def _traps(root: Path, program: str, skill: str) -> dict[str, dict[str, Any]]:
    path = root / CONTENT / program / skill / "sheet.yaml"
    if not path.is_file():
        return {}
    return {trap["id"]: trap for trap in read_yaml(path).get("traps", [])}


def render(root: Path, report: dict[str, Any], count: int) -> str:
    rows = {row["id"]: row for row in load_json(root / SKILLS)["skills"]}

    def title(skill: str) -> str:
        return rows[skill]["title"] if skill in rows else "a skill this repository does not have"

    goals = report["goals"]
    source = "one device report" if count == 1 else f"the latest of {count} device reports"
    lines = [
        "# Brief for new Trainer questions",
        "",
        f"From {source}. This file holds a real learner's results: keep it out of every "
        "repository, issue and message.",
        "",
        "## Goals",
        "",
    ]
    for key, name in PROGRAMS.items():
        program = goals["programs"][key]
        if program["on"]:
            exam = f", exam on {program['exam']}" if program["exam"] else ""
            lines.append(f"- {name} (`{key}`){exam}")
    lines.append(f"- A set lasts {goals['minutes']} minutes")
    if goals["stars"]:
        lines.append(f"- Starred: {', '.join(f'`{s}` {title(s)}' for s in goals['stars'])}")
    lines += ["", "## Skills, weakest first", ""]
    if report["skills"]:
        lines += [
            "| skill | title | strength | asks now | standing | answers | wrong |",
            "|---|---|---|---|---|---|---|",
        ]
        for r in sorted(report["skills"], key=lambda row: (row["strength"], row["skill"])):
            strength = r["strength"]
            lines.append(
                f"| `{r['skill']}` | {title(r['skill'])} | {strength:.2f} | {level(strength)} "
                f"| {r['band']} | {r['n']} | {r['misses']} |"
            )
    else:
        lines.append("Nothing has been answered yet.")
    lines += ["", "## Missed questions, latest first", ""]
    traps: dict[str, dict[str, dict[str, Any]]] = {}
    for row in report["missed"]:
        skill = row["skill"]
        line = f"- `{row['item']}` rev {row['rev']}, `{skill}` {title(skill)}"
        if row["trap"] and skill in rows:
            if skill not in traps:
                traps[skill] = _traps(root, rows[skill]["program"], skill)
            trap = traps[skill].get(row["trap"])
            line += f"\n  - trap `{row['trap']}`"
            if trap:
                line += f": {trap['wrong']} Instead: {trap['right']}"
        lines.append(line)
    if not report["missed"]:
        lines.append("None.")
    lines += [
        "",
        "## What to write",
        "",
        "New questions for the weakest skills of the programs above, and questions that set the "
        "same traps in a new situation. Put most of a skill's questions at the level it asks now. "
        "Follow `docs/trainer-packs.md`: write them in a directory outside the repository, have "
        "them solved blind, run `uv run apcy trainer pack`, and copy the pack into `packs/` of "
        "the sync folder. Do not repeat a missed question, and do not open the mock exams or "
        "their blueprints while writing.",
        "",
    ]
    return "\n".join(lines)


def run(root: Path, folder: Path, output: Path) -> int:
    if checkout := checkout_of(output):
        print(
            f"Not written: {output} is inside the git checkout {checkout}. "
            "A brief holds a learner's results; choose a place outside every checkout.",
            file=sys.stderr,
        )
        return 1
    reports, problems = read_reports(folder)
    for problem in problems:
        print(f"skipped: {problem}", file=sys.stderr)
    if not reports:
        print(
            f"No report in {folder / 'reports'}. A device writes one when it syncs the folder.",
            file=sys.stderr,
        )
        return 1
    latest = max(reports, key=_latest)
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(render(root, latest, len(reports)), encoding="utf-8")
    except OSError as error:
        print(f"Not written: {output}: {error.strerror}", file=sys.stderr)
        return 1
    print(f"Brief written to {output}")
    return 0
