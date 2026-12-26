"""Fast checks for the front page. The full command runs live under tools/."""

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from apcy.release import FORMS
from apcy.release_final import _notices
from apcy.study import _link_errors, parse_guide
from apcy.yamlio import load_yaml
from readme_counts import END, RELEASE, START, TRAINER_END, TRAINER_START, refresh
from verify_readme_commands import COMMANDS

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
SCRIPT = ROOT / "tools/readme_counts.py"


def test_links_and_command_examples():
    guide = parse_guide(README)
    assert not guide.errors
    assert not _link_errors(guide)
    assert "docs/clean-room/protocol.md" in guide.destinations
    assert "NOTICE.md" in guide.destinations
    assert [(block.info, block.content) for block in guide.fences] == [
        ("bash", script) for script in COMMANDS.values()
    ]


def test_current_inventory_and_availability():
    subprocess.run([sys.executable, SCRIPT, "--check"], cwd=ROOT, check=True)
    assert load_yaml(ROOT / "exams/released.yaml")["exams"] == list(FORMS)
    exams = ROOT / "exams"
    manifests = {p.parent.name for p in exams.glob("exam-*/manifest.yaml")}
    layouts = {p.parent.name for p in exams.glob("exam-*/layout.yaml")}
    assert manifests == layouts == set(FORMS)
    if (ROOT / "app/src-tauri").exists():
        assert "no desktop installer or desktop shell" not in README.read_text(encoding="utf-8")


def test_generate_and_reject_stale_counts(tmp_path):
    script = tmp_path / "tools/readme_counts.py"
    script.parent.mkdir()
    shutil.copyfile(SCRIPT, script)
    readme = tmp_path / "README.md"
    readme.write_text(f"Intro\n{START}\n{END}\nOutro\n", encoding="utf-8")
    for name in (
        "exams/exam-1/items/q01.yaml",
        "exams/exam-1/manifest.yaml",
        "exams/exam-2/items/q02.yaml",  # A draft without a manifest still counts.
        "exams/exam-2/frq.yaml",
        "exams/fixtures/fx-full/items/q01.yaml",
        "exams/fixtures/fx-full/frq.yaml",
        "study/guides/README.md",
        "study/guides/unit-1.md",
        "study/drills/unit-1/topic-1.1/items/q01.yaml",
        "study/drills/unit-1/topic-1.1/worksheet.md",
        "study/drills/unit-1/topic-1.1/answers.md",
        "study/drills/generated/example/seed-158-12.md",
        "study/drills/generated/example/seed-158-12-answers.md",
    ):
        path = tmp_path / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.touch()
    (tmp_path / "exams/released.yaml").write_text("exams: [exam-1]\n", encoding="utf-8")

    def run(*args):
        return subprocess.run([sys.executable, script, *args], cwd=tmp_path).returncode

    assert run() == 0
    generated = readme.read_text(encoding="utf-8")
    assert generated.startswith(f"Intro\n{START}\n")
    assert generated.endswith(f"{END}\nOutro\n")
    assert "| Unit guides | 1 |" in generated
    assert "| Topic drill items | 1 |" in generated
    assert "| Drill worksheets (1 topic + 1 generated) | 2 |" in generated
    assert "| Multiple-choice exam items | 2 |" in generated
    assert "| Free-response questions (FRQs) | 1 |" in generated
    assert "| Exam forms with a print manifest | 1 |" in generated
    assert "| Forms in the release catalogue | 1 |" in generated
    assert run("--check") == 0
    (tmp_path / "study/drills/unit-1/topic-1.1/items/q02.yaml").touch()
    assert run("--check") == 1
    assert readme.read_text(encoding="utf-8") == generated
    assert run() == 0
    assert "| Topic drill items | 2 |" in readme.read_text(encoding="utf-8")
    assert run("--check") == 0
    (tmp_path / "exams/exam-1/items/q03.yaml").touch()
    assert run("--check") == 1
    assert run() == 0
    assert "| Multiple-choice exam items | 3 |" in readme.read_text(encoding="utf-8")
    assert run("--check") == 0


def test_trainer_counts_hold_released_programs_only(tmp_path):
    # Without this file the tool leaves the Trainer table alone.
    assert (ROOT / RELEASE).is_file()
    script = tmp_path / "tools/readme_counts.py"
    script.parent.mkdir()
    shutil.copyfile(SCRIPT, script)
    lock = {
        "items": {"cy-1-1-d01": {"rev": 1}, "cy-1-1-s01": {"rev": 2}, "cy-1-1-s02": {"rev": 1}},
        "templates": {"ports": {"count": 4, "version": 2}},
    }
    skills = [
        {"id": "cy-1-1", "program": "cy"},
        {"id": "cy-5-6", "program": "cy"},
        {"id": "bc-u1-ivt", "program": "bc"},
        {"id": "bc-u10-lagrange", "program": "bc"},
    ]
    withdrawn = """withdrawn:
- {id: cy-1-1-s01, revs: [2]}
- {id: cy-1-1-s02, revs: [2]}
- {id: cy-1-1-ports-003, revs: all}
"""
    for name, content in (
        (RELEASE, "export const RELEASE_PROGRAMS = ['cy'];\n"),
        ("trainer/withdrawn.yaml", withdrawn),
        ("trainer/skills.json", json.dumps({"skills": skills})),
        ("docs/trainer.md", "Ids. <!-- trainer-prefixes:start --><!-- trainer-prefixes:end -->\n"),
        ("trainer/content/cy/cy-1-1/lock.json", json.dumps(lock)),
        ("trainer/content/cy/cy-1-1/sheet.yaml", ""),
        ("trainer/content/bc/bc-1-1/sheet.yaml", ""),  # not released, so not counted
        ("README.md", f"{START}\n{END}\n{TRAINER_START}\n{TRAINER_END}\n"),
        ("exams/released.yaml", "exams: []\n"),
    ):
        path = tmp_path / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(content, encoding="utf-8")

    def run(*args):
        return subprocess.run([sys.executable, script, *args], cwd=tmp_path).returncode

    assert run() == 0
    table = (tmp_path / "README.md").read_text(encoding="utf-8").split(TRAINER_START)[1]
    assert "| Cybersecurity | 2 | 3 | 1 |" in table
    assert "Calculus" not in table
    guide = tmp_path / "docs/trainer.md"
    assert "In this release they start with `cy-`." in guide.read_text(encoding="utf-8")
    assert run("--check") == 0
    (tmp_path / RELEASE).write_text(
        "export const RELEASE_PROGRAMS = ['cy', 'bc'];\n", encoding="utf-8"
    )
    assert run("--check") == 1
    assert run() == 0
    assert "| Calculus BC | 0 | 0 | 1 |" in (tmp_path / "README.md").read_text(encoding="utf-8")
    assert "start with `cy-` or `bc-`." in guide.read_text(encoding="utf-8")


@pytest.mark.parametrize("markers", ["", END + START, START + END + END, START + START + END])
def test_ambiguous_markers_never_overwrite_prose(tmp_path, markers):
    path = tmp_path / "README.md"
    path.write_text(markers, encoding="utf-8")
    with pytest.raises(ValueError, match="markers"):
        refresh(tmp_path, check=False)
    assert path.read_text(encoding="utf-8") == markers


def test_limitations_and_platform_help():
    text = " ".join(README.read_text(encoding="utf-8").split())
    limitations = text.split("## Limitations ")[1].split(" ## ")[0]
    for phrase in (
        "runs only on Linux x86-64",
        "small published sample",
        "assumptions (R6)",
        "Unit weights",
        "no official cut scores",
        "undocumented",
        "Skip Break",
        "end a section early",
        "answer data ships in the static files",
    ):
        assert phrase in limitations
    headings = [h.text for h in parse_guide(README).headings]
    for topic in ("Linux", "AppImage", "DMA-BUF"):
        assert any(topic in heading for heading in headings)
    assert "uses CPU painting by default" in text
    assert "PRACTICE_EXAM_RENDERER=gl" in text


def test_project_notices_and_no_root_licence():
    # Apply the final release rule to visible Markdown and root filenames.
    _notices(ROOT)
    text = README.read_text(encoding="utf-8")
    assert "All rights reserved." in text
    assert "not affiliated with or endorsed by College Board." in text
    assert text.casefold().count("college board") == 1
    assert not re.search(r"score prediction|predicts? your score|legally cleared", text, re.I)
