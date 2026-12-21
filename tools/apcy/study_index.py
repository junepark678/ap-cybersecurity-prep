"""Generate the study entry page, objective checklist, glossary and eight-week plan."""

from __future__ import annotations

import re
import tempfile
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote

from apcy import council
from apcy.blueprint_constants import EXAMS
from apcy.drill_bank import SHEETS
from apcy.framework_constants import LOS_PER_UNIT, TOPICS_PER_UNIT, UNITS
from apcy.study import TAG, guide_files, parse_guide, split_ids
from apcy.yamlio import LoadError, guide_stat, load_yaml, read_guide_text


@dataclass
class Unit:
    number: int
    title: str
    periods: int
    rows: list[str]

    @property
    def link(self) -> str:
        return f"[Unit {self.number} · {self.title}](guides/unit-{self.number}.md)"


def _exam_links(root: Path) -> tuple[dict[str, list[str]], list[str]]:
    """Only link canonical questions whose current source passed the entire council gate."""
    links = defaultdict(list)
    pending = []
    for number in range(1, EXAMS + 1):
        exam = f"exam-{number}"
        directory = root / "exams" / exam
        # Without a source manifest the council can evaluate an archived build alone.
        # That must never authorize links to unvalidated files in this directory.
        has_source = (directory / "manifest.yaml").is_file()
        try:
            released = has_source and council.status(root, exam)["cleared"] is True
        except (council.CouncilError, OSError):
            released = False
        if not released:
            pending.append(f"Mock Exam {number} — not yet released")
            continue

        for path in sorted((directory / "items").glob("q*.yaml")):
            item = load_yaml(path)
            links[item["lo"]].append(
                f"[Exam {number} Q{item['number']}](../exams/{exam}/items/{path.name})"
            )
        for part in load_yaml(directory / "frq.yaml")["parts"]:
            label = part["part"] + (f"({part['sub']})" if part["sub"] else "")
            for code in part["lo"]:
                links[code].append(f"[Exam {number} FRQ {label}](../exams/{exam}/frq.yaml)")
    return links, pending


def _sections(path: Path) -> dict[str, str]:
    """Prefer the first detailed lesson to the topic overview. Ignore the unit title."""
    sections = {}
    guide = parse_guide(path)
    if guide.front_matter_error:
        raise ValueError(f"{path}: {guide.front_matter_error.message}")
    for heading in sorted(guide.headings, key=lambda h: -h.level):
        if heading.level > 1:
            for tag in TAG.finditer(heading.text):
                for code in split_ids(tag[1]):
                    sections.setdefault(code, heading.slug)
    return sections


def _unit(root: Path, number: int, links: dict[str, list[str]]) -> Unit:
    path = root / f"specs/framework/unit-{number}.yaml"
    data = load_yaml(path)
    unit = data["unit"]
    periods = unit["suggested_periods"]
    if str(unit["id"]) != str(number) or type(periods) is not int or periods < 1:
        raise ValueError(f"{path}: invalid unit id or suggested_periods")
    guide = f"guides/unit-{number}.md"
    sections = _sections(root / "study" / guide)
    rows = []
    if len(data["topics"]) != TOPICS_PER_UNIT[number - 1]:
        raise ValueError(f"{path}: wrong topic count")
    for index, topic in enumerate(data["topics"], 1):
        topic_id = f"{number}.{index}"
        if topic["id"] != topic_id:
            raise ValueError(f"{path}: expected topic {topic_id}")
        worksheet = f"drills/unit-{number}/topic-{topic_id}/{SHEETS[0]}"
        sheet = root / "study" / worksheet
        lines = read_guide_text(sheet).splitlines()
        if lines[:1] != [f"# Topic {topic_id} practice"] or "## Question 1" not in lines:
            raise ValueError(f"{sheet}: missing or invalid worksheet, run apcy study drills")
        for letter, objective in enumerate(topic["learning_objectives"]):
            code = f"{topic_id}.{chr(ord('A') + letter)}"
            if objective["id"] != code:
                raise ValueError(f"{path}: expected objective {code}")
            slug = sections.get(f"LO-{code}")
            if not slug:
                raise ValueError(f"{guide}: missing section for LO-{code}")
            text = objective["paraphrase"]
            if not isinstance(text, str) or not text.strip():
                raise ValueError(f"{path}: missing paraphrase for LO-{code}")
            targets = [
                f"[Guide]({guide}#{slug})",
                f"[Topic {topic_id} drills]({worksheet})",
                *links.get(code, []),
            ]
            rows.append(f"- [ ] LO-{code} {' '.join(text.splitlines())} " + " · ".join(targets))
    if len(rows) != LOS_PER_UNIT[number - 1]:
        raise ValueError(f"{path}: wrong objective count")
    return Unit(number, unit["title"], periods, rows)


def _checklist(units: list[Unit], pending: list[str]) -> str:
    lines = [
        "# Learning objective checklist",
        "",
        "Keep a personal copy. Tick a box when you can explain the idea and solve a "
        "related drill without notes.",
        "",
        "## Mock exams",
        "",
    ]
    if len(pending) < EXAMS:
        lines.extend(
            [
                "Open question links after taking a mock exam. The records include answers.",
                "",
            ]
        )
    if pending:
        lines.extend(f"- {status}" for status in pending)
        lines.append("")
    for unit in units:
        lines.extend([f"## Unit {unit.number} · {unit.title}", "", *unit.rows, ""])
    return "\n".join(lines)


def _plan(units: list[Unit], study: Path) -> str:
    ordered = sorted(units, key=lambda unit: unit.periods)
    lines = [
        "# Eight-week study plan",
        "",
        "Work from shorter units to longer ones. Use the suggested class periods as relative "
        "weights when dividing your study time.",
        "",
        "## First pass",
        "",
        "Read the guides, then try each topic worksheet from the [checklist](checklist.md). "
        "Look up unfamiliar terms in the [glossary](glossary.md).",
        "",
    ]
    for week, group in enumerate((ordered[:2], ordered[2:4], ordered[4:]), 1):
        focus = " and ".join(f"{u.link} ({u.periods} periods)" for u in group)
        lines.append(f"- **Week {week}** — {focus}")
    lines.extend(
        [
            "",
            "## Timed practice",
            "",
            "Take each exam before opening the answers. For every miss, explain the error "
            "and retry a drill on that topic. If an exam is still unreleased, use that time "
            "to revisit unchecked objectives.",
            "",
        ]
    )
    for exam, unit in enumerate(ordered, 1):
        lines.append(f"- **Week {exam + 3}** — Mock Exam {exam}. Review {unit.link}.")
    lines.extend(["", "## Reference sheets", ""])
    references = guide_files(study / "reference", missing_ok=True)
    if not references:
        raise ValueError("study/reference: missing reference sheets")
    for path in references:
        label = path.stem.replace("-", " ").capitalize()
        lines.append(f"- [{label}]({quote(path.relative_to(study).as_posix())})")
    return "\n".join(lines) + "\n"


def _sheet_order(path: Path) -> tuple[bool, Path, str, bool]:
    # Put topic practice first. Pair each numbered worksheet with its answers.
    stem = path.stem.removesuffix("-answers")
    if path.name == SHEETS[1]:
        stem = Path(SHEETS[0]).stem
    return "generated" in path.parts, path.parent, stem, path.stem != stem


def _entry(study: Path, units: list[Unit]) -> str:
    pages = {
        "plan.md": "Eight-week study plan",
        "checklist.md": "Learning objective checklist",
        "glossary.md": "Glossary",
        "README.md": "Study index (this page)",
    }
    lines = ["# Study materials", "", "Start with the plan and keep a copy of the checklist.", ""]
    files = set()
    for path in study.rglob("*"):
        if path.suffix == ".md" and path.name.lower() != "readme.md":
            guide_stat(path)
        elif not path.is_file():
            continue
        files.add(path.relative_to(study).as_posix())
    lines.extend(f"- [{label}]({name})" for name, label in pages.items())
    lines.extend(["", "## Unit guides", "", *(f"- {unit.link}" for unit in units)])
    files.difference_update(pages)
    files.difference_update(f"guides/unit-{u.number}.md" for u in units)
    for folder, heading in (("reference", "Reference sheets"), ("drills", "Drills and answers")):
        lines.extend(["", f"## {heading}", ""])
        # Keep each worksheet ahead of its answers, and source records below the study aids.
        for path in sorted(guide_files(study / folder, missing_ok=True), key=_sheet_order):
            name = path.relative_to(study).as_posix()
            label = path.stem.replace("-", " ").capitalize()
            if folder == "drills":
                if match := re.fullmatch(r"seed-([0-9]+)-([0-9]+)(-answers)?", path.stem):
                    seed, count, answers = match.groups()
                    page = "Answers" if answers else "Worksheet"
                    label = f"Set {seed} · {page} ({count} problems)"
                label = f"{path.parent.name.replace('-', ' ').capitalize()} · {label}"
            lines.append(f"- [{label}]({quote(name)})")
            files.remove(name)
    lines.extend(["", "## Supporting files", ""])
    lines.extend(f"- [`{name}`]({quote(name)})" for name in sorted(files))
    return "\n".join(lines) + "\n"


def _publish(study: Path, changes: dict[Path, bytes]) -> None:
    """Stage all four pages first and restore the previous set on a failed replacement."""
    with tempfile.TemporaryDirectory(dir=study) as directory:
        stage = Path(directory)
        backup = stage / "previous"
        backup.mkdir()
        for path, content in changes.items():
            (stage / path.name).write_bytes(content)
            if path.exists():
                (backup / path.name).hardlink_to(path)
        published = []
        try:
            for path in changes:
                (stage / path.name).replace(path)
                published.append(path)
        except OSError:
            for path in published:
                previous = backup / path.name
                if previous.exists():
                    previous.replace(path)
                else:
                    path.unlink()
            raise


def generate_index(root: Path, check: bool = False) -> list[str]:
    """Return diagnostics without publishing partial output or writing in check mode."""
    from apcy.study_glossary import render_glossary

    study = root / "study"
    try:
        links, pending = _exam_links(root)
        units = [_unit(root, number, links) for number in range(1, UNITS + 1)]
        outputs = {
            "checklist.md": _checklist(units, pending),
            "plan.md": _plan(units, study),
            "glossary.md": render_glossary(root),
            "README.md": _entry(study, units),
        }
        changes = {}
        for name, text in outputs.items():
            path = study / name
            if path.is_symlink() or (path.exists() and not path.is_file()):
                raise ValueError(f"{path}: expected a regular file")
            content = text.encode("utf-8")
            if not path.exists() or path.read_bytes() != content:
                changes[path] = content
        if check:
            return [f"{path}: missing or stale, run apcy study index" for path in changes]
        if changes:
            _publish(study, changes)
    except (LoadError, OSError, ValueError, KeyError, TypeError) as error:
        return [f"study index: {error}"]
    return []
