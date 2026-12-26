"""Refresh the counts in README.md and the Trainer guide, or check them with --check."""

import argparse
import json
import os
import re
import sys
from pathlib import Path

from apcy.release import FORMS
from apcy.yamlio import LoadError, load_yaml

START = "<!-- readme-counts:start -->"
END = "<!-- readme-counts:end -->"
TRAINER_START = "<!-- trainer-counts:start -->"
TRAINER_END = "<!-- trainer-counts:end -->"
PREFIXES_START = "<!-- trainer-prefixes:start -->"
PREFIXES_END = "<!-- trainer-prefixes:end -->"
GUIDE = "docs/trainer.md"
# The programs a release of the Trainer holds are named in one place, which the app build reads too.
RELEASE = "app/scripts/trainer-packs.mjs"
PROGRAMS = {
    "cy": "Cybersecurity",
    "sat-rw": "SAT Reading and Writing",
    "sat-math": "SAT Math",
    "bc": "Calculus BC",
}


def inventory(root: Path) -> str:
    exams = root / "exams"
    study = root / "study"
    forms = [exams / name for name in FORMS]
    catalogue = load_yaml(exams / "released.yaml")["exams"]
    if (
        not isinstance(catalogue, list)
        or any(name not in FORMS for name in catalogue)
        or len(set(catalogue)) != len(catalogue)
    ):
        raise ValueError("invalid release catalogue")

    def count(folder: Path, pattern: str) -> int:
        return sum(path.is_file() for path in folder.glob(pattern))

    items = sum(count(form, "items/q[0-9][0-9].yaml") for form in forms)
    frqs = sum((form / "frq.yaml").is_file() for form in forms)
    manifests = sum((form / "manifest.yaml").is_file() for form in forms)
    guides = count(study, "guides/unit-[0-9]*.md")
    drill_items = count(study, "drills/unit-*/topic-*/items/q[0-9][0-9].yaml")
    topics = count(study, "drills/unit-*/topic-*/worksheet.md")
    generated = sum(
        sheet.is_file()
        for sheet in study.glob("drills/generated/*/*.md")
        if re.fullmatch(r"seed-\d+-\d+\.md", sheet.name)
    )
    return f"""| Material | Count |
| --- | ---: |
| Unit guides | {guides} |
| Topic drill items | {drill_items} |
| Drill worksheets ({topics} topic + {generated} generated) | {topics + generated} |
| Multiple-choice exam items | {items} |
| Free-response questions (FRQs) | {frqs} |
| Exam forms with a print manifest | {manifests} |
| Forms in the release catalogue | {len(catalogue)} |"""


def released_programs(root: Path) -> list[str]:
    named = re.search(
        r"^export const RELEASE_PROGRAMS = \[(.*?)\];",
        (root / RELEASE).read_text(encoding="utf-8"),
        re.M,
    )
    if not named:
        raise ValueError(f"no RELEASE_PROGRAMS in {RELEASE}")
    return re.findall(r"'([^']+)'", named[1])


def trainer_prefixes(root: Path) -> str:
    """The guide's sentence on which skill ids a pack can name."""
    skills = json.loads((root / "trainer/skills.json").read_text(encoding="utf-8"))["skills"]
    prefixes = []
    for program in released_programs(root):
        shared = os.path.commonprefix([row["id"] for row in skills if row["program"] == program])
        prefixes.append(f"`{shared[: shared.rfind('-') + 1]}`")
    listed = " or ".join(filter(None, [", ".join(prefixes[:-1]), prefixes[-1]]))
    return f"In this release they start with {listed}."


def trainer_inventory(root: Path) -> str:
    """The Trainer's questions and sheets, for the released programs only.

    A skill's lock.json lists exactly what its content gives (`apcy trainer check` sees to that),
    so the templates need not be run here.
    """
    withdrawn = load_yaml(root / "trainer/withdrawn.yaml")["withdrawn"]
    lines = [
        "| Program | Questions written one by one | Questions made from templates | Focus sheets |",
        "| --- | ---: | ---: | ---: |",
    ]
    for program in released_programs(root):
        written = generated = sheets = 0
        for skill in sorted((root / "trainer/content" / program).iterdir()):
            sheets += (skill / "sheet.yaml").is_file()
            if not (skill / "lock.json").is_file():
                continue
            lock = json.loads((skill / "lock.json").read_text(encoding="utf-8"))
            revs = {name: row["rev"] for name, row in lock["items"].items()}
            written += len(revs)
            generated += sum(row["count"] for row in lock["templates"].values())
            for row in withdrawn:
                if row["id"] in revs:
                    written -= row["revs"] == "all" or revs[row["id"]] in row["revs"]
                    continue
                variant = re.fullmatch(
                    rf"{re.escape(skill.name)}-(t\d{{1,2}})[emh]-\d{{3}}", row["id"]
                )
                if variant and (family := lock["templates"].get(variant[1])):
                    generated -= row["revs"] == "all" or family["version"] in row["revs"]
        lines.append(f"| {PROGRAMS[program]} | {written} | {generated} | {sheets} |")
    return "\n".join(lines)


def _fill(text: str, start: str, end: str, content: str, gap: str = "\n\n") -> str:
    before, _, rest = text.partition(start)
    _, found, after = rest.partition(end)
    if not found or text.count(start) != 1 or text.count(end) != 1:
        raise ValueError(f"expected one ordered pair of count markers: {start}")
    return f"{before}{start}{gap}{content}{gap}{end}{after}"


def refresh(root: Path, *, check: bool) -> int:
    readme = root / "README.md"
    original = readme.read_text(encoding="utf-8")
    # The markers are tried first, so that a broken pair is reported before anything is counted.
    _fill(original, START, END, "")
    updated = _fill(original, START, END, inventory(root))
    changes = [(readme, original, updated)]
    if (root / RELEASE).exists():
        updated = _fill(updated, TRAINER_START, TRAINER_END, trainer_inventory(root))
        changes = [(readme, original, updated)]
        guide = root / GUIDE
        text = guide.read_text(encoding="utf-8")
        sentence = trainer_prefixes(root)
        changes.append((guide, text, _fill(text, PREFIXES_START, PREFIXES_END, sentence, gap="")))
    stale = [(path, new) for path, old, new in changes if old != new]
    if stale and check:
        names = ", ".join(path.relative_to(root).as_posix() for path, _ in stale)
        print(f"Stale counts in {names}. Run uv run python tools/readme_counts.py", file=sys.stderr)
        return 1
    for path, new in stale:
        path.write_text(new, encoding="utf-8")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if the inventory is stale")
    args = parser.parse_args()
    try:
        sys.exit(refresh(Path(__file__).resolve().parents[1], check=args.check))
    except (OSError, ValueError, LoadError, KeyError, TypeError) as exc:
        parser.error(str(exc))
