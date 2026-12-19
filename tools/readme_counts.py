"""Refresh the root README inventory, or check it without writing with --check."""

import argparse
import re
import sys
from pathlib import Path

from apcy.release import FORMS
from apcy.yamlio import LoadError, load_yaml

START = "<!-- readme-counts:start -->"
END = "<!-- readme-counts:end -->"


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


def refresh(root: Path, *, check: bool) -> int:
    path = root / "README.md"
    original = path.read_text(encoding="utf-8")
    before, _, rest = original.partition(START)
    _, end, after = rest.partition(END)
    if not end or original.count(START) != 1 or original.count(END) != 1:
        raise ValueError("expected one ordered pair of README count markers")
    updated = f"{before}{START}\n\n{inventory(root)}\n\n{END}{after}"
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
