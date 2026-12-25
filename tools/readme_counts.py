"""Refresh the root README inventory, or check it without writing with --check."""

import argparse
import json
import re
import sys
from collections.abc import Callable
from pathlib import Path

from apcy.release import FORMS
from apcy.yamlio import LoadError, load_yaml

START = "<!-- readme-counts:start -->"
END = "<!-- readme-counts:end -->"
TRAINER_START = "<!-- trainer-counts:start -->"
TRAINER_END = "<!-- trainer-counts:end -->"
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


def trainer_inventory(root: Path) -> str:
    """The Trainer's questions and sheets, for the released programs only.

    A skill's lock.json lists exactly what its content gives (`apcy trainer check` sees to that),
    so the templates need not be run here.
    """
    named = re.search(
        r"^export const RELEASE_PROGRAMS = \[(.*?)\];",
        (root / RELEASE).read_text(encoding="utf-8"),
        re.M,
    )
    if not named:
        raise ValueError(f"no RELEASE_PROGRAMS in {RELEASE}")
    withdrawn = load_yaml(root / "trainer/withdrawn.yaml")["withdrawn"]
    lines = [
        "| Program | Questions written one by one | Questions made from templates | Focus sheets |",
        "| --- | ---: | ---: | ---: |",
    ]
    for program in re.findall(r"'([^']+)'", named[1]):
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
                variant = re.fullmatch(rf"{re.escape(skill.name)}-(.+)-\d{{3}}", row["id"])
                if variant and (family := lock["templates"].get(variant[1])):
                    generated -= row["revs"] == "all" or family["version"] in row["revs"]
        lines.append(f"| {PROGRAMS[program]} | {written} | {generated} | {sheets} |")
    return "\n".join(lines)


def _fill(text: str, start: str, end: str, table: Callable[[Path], str], root: Path) -> str:
    before, _, rest = text.partition(start)
    _, found, after = rest.partition(end)
    if not found or text.count(start) != 1 or text.count(end) != 1:
        raise ValueError("expected one ordered pair of README count markers")
    return f"{before}{start}\n\n{table(root)}\n\n{end}{after}"


def refresh(root: Path, *, check: bool) -> int:
    path = root / "README.md"
    original = path.read_text(encoding="utf-8")
    updated = _fill(original, START, END, inventory, root)
    if (root / RELEASE).exists():
        updated = _fill(updated, TRAINER_START, TRAINER_END, trainer_inventory, root)
    if updated == original:
        return 0
    if check:
        print("Stale README counts. Run uv run python tools/readme_counts.py", file=sys.stderr)
        return 1
    path.write_text(updated, encoding="utf-8")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if the inventory is stale")
    args = parser.parse_args()
    try:
        sys.exit(refresh(Path(__file__).resolve().parents[1], check=args.check))
    except (OSError, ValueError, LoadError, KeyError, TypeError) as exc:
        parser.error(str(exc))
