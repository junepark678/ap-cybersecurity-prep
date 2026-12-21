"""Build the BC study checklist and check the standalone Markdown and print collection."""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

from apcy.bc_blueprint import BC_DIR, STRANDS_FILE, Strands, load_strands
from apcy.pdf import render
from apcy.pdf.report import ERRORS
from apcy.pdf.study import destination, documents
from apcy.study import _slug
from apcy.study_sections import links, page, require_body, split_sections
from apcy.svg_safe import check_svg
from apcy.yamlio import read_guide_text

ROOT = Path("study-bc")
PLAN = Path("plan.md")
CHECKLIST = Path("checklist.md")
ROLES = {"guides": "", "practice": "-practice", "answers": "-answers", "reference": "-reference"}
UNIT_FILE = re.compile(r"unit-([1-9]|10)\.md")
PREREQUISITES = "Prerequisites"
EXAMPLE_HEADINGS = ("Worked example", "Why it works", "Error check")
SCOPE = {"ab": "Shared AB and BC", "bc-only": "BC-only"}


def unit_page(role: str, unit: int) -> Path:
    return Path(role, f"unit-{unit}.md")


@dataclass
class Collection:
    root: Path
    index: Strands
    lessons: dict[int, list[str]]

    @property
    def covered(self) -> int:
        return sum(map(len, self.lessons.values()))

    @property
    def books(self) -> dict[str, tuple[Path, ...]]:
        books = {"plan": (PLAN,), "checklist": (CHECKLIST,)}
        for unit in self.lessons:
            for role, suffix in ROLES.items():
                books[f"unit-{unit}{suffix}"] = (unit_page(role, unit),)
        return books

    def checklist(self) -> str:
        units = {}
        for strand in self.index.values():
            units.setdefault(strand["unit"], []).append(strand)
        lines = [
            "# Calculus BC study checklist", "", "[Study plan](plan.md)", "",
            f"Guides and practice cover **{self.covered} of {len(self.index)} strands**.",
            "Tick a box after you can solve the practice and justify your setup on your own.",
            "", "| Unit | Strands covered | Study materials |",
            "| --- | ---: | --- |",
        ]
        for unit, strands in sorted(units.items()):
            done = len(self.lessons.get(unit, []))
            materials = "Pending"
            if done:
                materials = (
                    f"[Guide](guides/unit-{unit}.md) · "
                    f"[Reference](reference/unit-{unit}.md) · "
                    f"[Worksheet](practice/unit-{unit}.md)"
                )
            lines.append(f"| {unit} | {done} of {len(strands)} | {materials} |")
        for unit, strand_ids in self.lessons.items():
            lines.extend(["", f"## Unit {unit}", ""])
            for strand_id in strand_ids:
                strand = self.index[strand_id]
                label = strand["label"]
                anchor = _slug(label)
                scope = SCOPE[strand["scope"]]
                lines.append(
                    f"- [ ] [{label}](guides/unit-{unit}.md#{anchor}) ({scope}) · "
                    f"[Practice](practice/unit-{unit}.md#{anchor})"
                )
        return "\n".join(lines) + "\n"

    def check(self) -> None:
        if read_guide_text(self.root / CHECKLIST) != self.checklist():
            raise ValueError("checklist.md is stale; run apcy study-bc write-checklist")
        page(self.root, PLAN)

        # Compose exactly the documents we print. This checks supported math and resolves every
        # link against the complete local inventory, including destination fragments.
        docs = documents(self.root, self.books, keep_sections=True)
        if ("checklist", destination(CHECKLIST)) not in docs["plan"].links:
            raise ValueError("plan.md must link to checklist.md")
        for name, doc in docs.items():
            for target, _ in doc.links:
                if target.endswith("-answers") and target.replace("-answers", "-practice") != name:
                    raise ValueError(f"{name}: answer keys are linked only from their worksheet")
        for source in sorted({src for doc in docs.values() for src in doc.figures}):
            figure = self.root / source
            if not figure.resolve().is_relative_to(self.root.resolve()):
                raise ValueError(f"{source}: figure leaves the collection")
            check_svg(figure.read_bytes(), source)


def check_unit(root: Path, unit: int, labels: dict[str, str]) -> list[str]:
    guide, practice, answers, reference = (unit_page(role, unit) for role in ROLES)
    intro, lessons = split_sections(page(root, guide), "h2", guide)
    expected = {PREREQUISITES, *labels}
    if lessons.keys() != expected or next(iter(lessons)) != PREREQUISITES:
        raise ValueError(
            f"{guide}: start with {PREREQUISITES}; "
            f"missing headings {sorted(expected - lessons.keys())}, "
            f"unexpected headings {sorted(lessons.keys() - expected)}"
        )
    require_body(lessons.pop(PREREQUISITES), f"{guide} prerequisites")
    if f"../{reference.as_posix()}" not in links(intro):
        raise ValueError(f"{guide}: link the unit reference before the lessons")

    for label, nodes in lessons.items():
        where = f"{guide} / {label}"
        intro, parts = split_sections(nodes, "h3", guide)
        require_body(intro, where)
        if tuple(parts) != EXAMPLE_HEADINGS:
            raise ValueError(f"{where}: expected headings {', '.join(EXAMPLE_HEADINGS)}")
        for part, body in parts.items():
            require_body(body, f"{where} / {part}")
        if f"../{practice.as_posix()}#{_slug(label)}" not in links(nodes):
            raise ValueError(f"{where}: link the matching practice prompt")

    for source in (practice, answers):
        intro, sections = split_sections(page(root, source), "h2", source)
        if list(sections) != list(lessons):
            raise ValueError(f"{source}: use the same strand headings and order as {guide}")
        if source == practice and f"../{answers.as_posix()}" not in links(intro):
            raise ValueError(f"{practice}: link the separate answer key before the prompts")
        for label, body in sections.items():
            if any(node.type == "heading" for node in body):
                raise ValueError(f"{source} / {label}: unexpected subheading")
            require_body(body, f"{source} / {label}")

    require_body(page(root, reference), str(reference))
    return [labels[label] for label in lessons]


def load_collection(root: Path = ROOT, strands_file: Path = BC_DIR / STRANDS_FILE) -> Collection:
    strands, errors = load_strands(strands_file)
    if errors or strands is None:
        raise ValueError("\n".join(map(str, errors)))
    unit_labels: dict[int, dict[str, str]] = {}
    for strand_id, strand in strands.items():
        labels = unit_labels.setdefault(strand["unit"], {})
        if strand["label"] in labels:
            raise ValueError(f"{strands_file}: duplicate label in unit {strand['unit']}")
        labels[strand["label"]] = strand_id

    units = {
        int(match[1])
        for role in ROLES
        for path in (root / role).glob("unit-*.md")
        if (match := UNIT_FILE.fullmatch(path.name))
    }
    if not units:
        raise ValueError(f"{root}: expected at least one complete unit")
    lessons = {unit: check_unit(root, unit, unit_labels[unit]) for unit in sorted(units)}
    return Collection(root, strands, lessons)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="apcy study-bc")
    commands = parser.add_subparsers(dest="action", required=True)
    check = commands.add_parser("check", help="check coverage, offline links and print sources")
    check.add_argument("--complete", action="store_true", help="require all blueprint strands")
    commands.add_parser("write-checklist", help="regenerate the checklist from the strand index")
    pdf = commands.add_parser("render", help="build or check the printable PDFs")
    pdf.add_argument("-o", "--output", required=True, type=Path)
    pdf.add_argument("--paper", choices=("a4", "letter"), default="a4")
    pdf.add_argument("--check", action="store_true", help="inspect existing output")
    args = parser.parse_args(argv)
    try:
        collection = load_collection()
        if args.action == "write-checklist":
            (collection.root / CHECKLIST).write_text(collection.checklist(), encoding="utf-8")
            return 0
        collection.check()
        total = len(collection.index)
        pending = sorted({s["unit"] for s in collection.index.values()} - collection.lessons.keys())
        print(f"BC study coverage: {collection.covered}/{total} strands")
        if pending:
            print(f"Units pending: {', '.join(map(str, pending))}")
        if args.action == "check":
            return int(args.complete and bool(pending))
        return render(
            collection.root, args.output, args.paper, args.check, study_sources=collection.books,
        )
    except ERRORS as error:
        print(f"BC study: {error}", file=sys.stderr)
        return 1
