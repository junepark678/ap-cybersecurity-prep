"""Reproduce the assembly statistics with uv run python tests/test_exam_readme.py."""

import json
from collections import Counter
from pathlib import Path

from apcy.assemble import _artifacts
from apcy.drafted import derive_stimulus_type, load_drafted, reading_load, timing_seconds

ROOT = Path(__file__).resolve().parents[1] / "exams" / "exam-1"


def statistics(root: Path) -> str:
    hashes = json.loads(_artifacts(root)["hashes.json"])
    exam = load_drafted(root)
    assert not exam.problems
    items = list(exam.items.values())
    sets = Counter(i["set_id"] for i in items if i["set_id"])
    lines = [
        f"Section I has {len(items)} questions, including {sum(sets.values())} questions "
        f"in {len(sets)} shared sets.",
        f"The reading load is {reading_load(exam):,} words. Estimated answering time is "
        f"{timing_seconds(exam):,} seconds.",
        "",
        "| Group | Count by value |",
        "| --- | --- |",
    ]
    for label, field in [
        ("Unit", "unit"),
        ("Topic", "topic"),
        ("Skill category", "skill_category"),
        ("Skill", "skill"),
        ("Stimulus", "stimulus"),
        ("Difficulty", "difficulty"),
        ("Answer", "key"),
    ]:
        counts = Counter(
            derive_stimulus_type(i, exam) if field == "stimulus" else i[field] for i in items
        )
        values = ", ".join(f"{value} ({count})" for value, count in sorted(counts.items()))
        lines.append(f"| {label} | {values} |")
    lines.extend(["", "| Record | SHA-256 |", "| --- | --- |"])
    for label, field in [("Exam", "exam_hash"), ("Manifest", "manifest_hash"), ("FRQ", "frq_hash")]:
        lines.append(f"| {label} | `{hashes[field]}` |")
    return "\n".join(lines)


def test_pilot_statistics_match_source():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert readme.split("## Section I counts and record hashes\n\n")[1].split("\n\n## ")[0] == (
        statistics(ROOT)
    )


if __name__ == "__main__":
    print(statistics(ROOT))
