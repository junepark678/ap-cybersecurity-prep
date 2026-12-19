"""Print Section I counts and hashes, or refresh one assembled exam README."""

import argparse
import json
from collections import Counter
from pathlib import Path

import pytest
from apcy.assemble import _artifacts
from apcy.drafted import derive_stimulus_type, load_drafted, reading_load, timing_seconds
from apcy.release import FORMS
from helpers import copy_fixture, edit_yaml

EXAMS = Path(__file__).resolve().parents[1] / "exams"
HEADING = "## Section I counts and record hashes\n\n"
REPRODUCE = "\n\n## Reproduce "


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


def refresh(root: Path, *, check: bool) -> bool:
    """Return whether the README is current. Never write in check mode."""
    path = root / "README.md"
    original = path.read_text(encoding="utf-8")
    before, _, rest = original.partition(HEADING)
    current, end, after = rest.partition(REPRODUCE)
    if (
        original.count(HEADING) != 1
        or original.count(REPRODUCE) != 1
        or not end
        or "\n## " in current
    ):
        raise ValueError(f"{path}: expected adjacent statistics and reproduction sections")
    expected = statistics(root)
    if current == expected:
        return True
    if check:
        return False
    path.write_text(before + HEADING + expected + end + after, encoding="utf-8")
    return True


@pytest.mark.parametrize("name", [n for n in FORMS if (EXAMS / n / "manifest.yaml").is_file()])
def test_statistics_match_source(name):
    assert refresh(EXAMS / name, check=True), (
        f"Run uv run python tests/test_exam_readme.py --write {name}"
    )


def test_refresh_detects_count_and_hash_drift(tmp_path):
    root = copy_fixture(tmp_path)
    path = root / "README.md"
    intro = "# Example\n\n" + HEADING
    outro = REPRODUCE + "the example\n\nKeep these instructions.\n"
    path.write_text(intro + "pending" + outro, encoding="utf-8")
    assert refresh(root, check=False)
    original = path.read_text(encoding="utf-8")
    assert original == intro + statistics(root) + outro
    assert refresh(root, check=True)
    for field in ("| Answer |", "| Exam | `", "| Manifest | `", "| FRQ | `"):
        stale = original.replace(field, field + "0")
        path.write_text(stale, encoding="utf-8")
        assert not refresh(root, check=True)
        assert path.read_text(encoding="utf-8") == stale
        assert refresh(root, check=False)
        assert path.read_text(encoding="utf-8") == original
    # A directions edit changes hashes without affecting Section I counts.
    edit_yaml(
        root / "manifest.yaml",
        lambda m: m["section1"]["directions"][0].update(text="Revised directions."),
    )
    assert not refresh(root, check=True)
    assert refresh(root, check=False)
    updated = path.read_text(encoding="utf-8")
    assert updated.split("| Record |")[0] == original.split("| Record |")[0]
    assert updated != original
    edit_yaml(
        root / "items/q01.yaml", lambda item: item.update(est_seconds=item["est_seconds"] + 1)
    )
    assert not refresh(root, check=True)
    assert refresh(root, check=False)
    assert refresh(root, check=True)


def test_refresh_rejects_ambiguous_sections(tmp_path):
    path = tmp_path / "README.md"
    for text in (HEADING, REPRODUCE + HEADING, HEADING * 2 + REPRODUCE, HEADING + REPRODUCE * 2):
        path.write_text(text, encoding="utf-8")
        with pytest.raises(ValueError, match="adjacent"):
            refresh(tmp_path, check=False)
        assert path.read_text(encoding="utf-8") == text


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("exam", nargs="?", choices=FORMS)
    parser.add_argument("--write", action="store_true", help="refresh the statistics in place")
    args = parser.parse_args()
    if args.write:
        if not args.exam:
            parser.error("--write requires an exam name")
        refresh(EXAMS / args.exam, check=False)
    else:
        print(statistics(EXAMS / (args.exam or "exam-1")))
