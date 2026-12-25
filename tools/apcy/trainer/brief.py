"""`apcy trainer brief FOLDER -o FILE`: what to write next, from the sync folder's reports.

Each device writes `reports/<device>.json` (ADR 0010 section 2.9). The brief joins them for whoever
writes a pack: the weak skills, the missed questions with their traps, and the goals. It holds a
real learner's results, so it is never written inside a git checkout.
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


def _latest(report: dict[str, Any]) -> int:
    return max((row["last"] for row in report["skills"]), default=0)


def join(reports: list[dict[str, Any]]) -> dict[str, Any]:
    """Devices that sync say nearly the same. For each skill and question the latest word counts."""
    skills: dict[str, dict[str, Any]] = {}
    missed: dict[str, dict[str, Any]] = {}
    for report in reports:
        for row in report["skills"]:
            if row["skill"] not in skills or row["last"] > skills[row["skill"]]["last"]:
                skills[row["skill"]] = row
        for row in report["missed"]:
            if row["item"] not in missed or row["t"] > missed[row["item"]]["t"]:
                missed[row["item"]] = row
    return {
        "goals": max(reports, key=_latest)["goals"],
        "skills": sorted(skills.values(), key=lambda row: (row["strength"], row["skill"])),
        "missed": sorted(missed.values(), key=lambda row: (-row["t"], row["item"])),
    }


def _traps(root: Path, program: str, skill: str) -> dict[str, dict[str, Any]]:
    path = root / CONTENT / program / skill / "sheet.yaml"
    if not path.is_file():
        return {}
    return {trap["id"]: trap for trap in read_yaml(path).get("traps", [])}


def render(root: Path, joined: dict[str, Any], count: int) -> str:
    rows = {row["id"]: row for row in load_json(root / SKILLS)["skills"]}

    def title(skill: str) -> str:
        return rows[skill]["title"] if skill in rows else "a skill this repository does not have"

    goals = joined["goals"]
    lines = [
        "# Brief for new Trainer questions",
        "",
        f"From {count} device report{'s' if count > 1 else ''}. This file holds a real learner's "
        "results: keep it out of every repository, issue and message.",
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
    if joined["skills"]:
        lines += [
            "| skill | title | strength | standing | answers | wrong |",
            "|---|---|---|---|---|---|",
        ]
        lines += [
            f"| `{r['skill']}` | {title(r['skill'])} | {r['strength']:.2f} | {r['band']} "
            f"| {r['n']} | {r['misses']} |"
            for r in joined["skills"]
        ]
    else:
        lines.append("Nothing has been answered yet.")
    lines += ["", "## Missed questions, latest first", ""]
    traps: dict[str, dict[str, dict[str, Any]]] = {}
    for row in joined["missed"]:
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
    if not joined["missed"]:
        lines.append("None.")
    lines += [
        "",
        "## What to write",
        "",
        "New questions for the weakest skills of the programs above, and questions that set the "
        "same traps in a new situation. Follow `docs/trainer-packs.md`: write them in a directory "
        "outside the repository, have them solved blind, run `uv run apcy trainer pack`, and copy "
        "the pack into `packs/` of the sync folder. Do not repeat a missed question, and do not "
        "open the mock exams or their blueprints while writing.",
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
    output.write_text(render(root, join(reports), len(reports)), encoding="utf-8")
    print(f"Brief written to {output}")
    return 0
