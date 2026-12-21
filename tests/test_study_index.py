"""Index generation in a temporary repository with real guides and isolated drill sheets."""

from __future__ import annotations

import re
import shutil
from pathlib import Path
from urllib.parse import unquote

import pytest
import yaml
from apcy import council
from apcy.assemble import main as compile_exam
from apcy.study import coverage, parse_guide
from apcy.study import main as study_main
from apcy.study_index import generate_index
from apcy.yamlio import load_yaml
from helpers import FIXTURES, edit_yaml

PAGES = ("checklist.md", "plan.md", "glossary.md", "README.md")


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    study = tmp_path / "study"
    shutil.copytree("specs/framework", tmp_path / "specs/framework")
    shutil.copytree("study/guides", study / "guides")
    (study / "reference").mkdir()
    for path in Path("study/reference").glob("*.md"):
        (study / "reference" / path.name).touch()
    for path in sorted((tmp_path / "specs/framework").glob("unit-*.yaml")):
        for topic in load_yaml(path)["topics"]:
            code = topic["id"]
            folder = study / "drills" / path.stem / f"topic-{code}"
            folder.mkdir(parents=True)
            (folder / "worksheet.md").write_text(f"# Topic {code} practice\n\n## Question 1\n")
            (folder / "answers.md").touch()

    return tmp_path


def _snapshot(root: Path) -> dict[Path, tuple[bytes, int]]:
    return {
        path: (path.read_bytes(), path.stat().st_mtime_ns)
        for path in root.rglob("*")
        if path.is_file()
    }


def test_real_guide_sections_and_same_topic_worksheets_for_all_objectives(repo: Path) -> None:
    study = repo / "study"
    assert coverage(study / "guides", repo, require_full=True)[1] == []
    assert generate_index(repo) == []
    expected = {
        obj["id"]: obj["paraphrase"]
        for path in sorted((repo / "specs/framework").glob("unit-*.yaml"))
        for topic in load_yaml(path)["topics"]
        for obj in topic["learning_objectives"]
    }
    guides = {
        f"guides/{path.name}": {h.slug: h for h in parse_guide(path).headings}
        for path in (study / "guides").glob("unit-*.md")
    }
    checklist = (study / "checklist.md").read_text()
    rows = [line for line in checklist.splitlines() if line.startswith("- [ ] ")]
    assert len(rows) == len(expected) == 79
    sheets = set()
    for row, (code, text) in zip(rows, expected.items(), strict=True):
        assert row.startswith(f"- [ ] LO-{code} {text} ")
        section, worksheet = re.findall(r"\]\(([^)]+)\)", row)
        guide, slug = section.split("#")
        assert guide == f"guides/unit-{code[0]}.md"
        heading = guides[guide][slug]
        assert heading.level >= 3 and f"LO-{code}" in heading.text
        topic = code.rsplit(".", 1)[0]
        assert worksheet == f"drills/unit-{code[0]}/topic-{topic}/worksheet.md"
        assert (study / worksheet).is_file()
        sheets.add(worksheet)
    assert len(sheets) == 24
    assert "../exams/" not in checklist
    assert checklist.count("not yet released") == 5
    assert (study / "glossary.md").read_bytes() == Path("study/glossary.md").read_bytes()


def test_eight_weeks_follow_framework_periods_and_link_every_reference(repo: Path) -> None:
    edit_yaml(
        repo / "specs/framework/unit-1.yaml",
        lambda data: data["unit"].update(suggested_periods=27),
    )
    assert generate_index(repo) == []
    plan = repo / "study/plan.md"
    text = plan.read_text()
    weeks = re.findall(r"^- \*\*Week (\d+)\*\* (.*)$", text, flags=re.M)
    assert [int(number) for number, _ in weeks] == list(range(1, 9))
    assert re.findall(r"unit-(\d).md\) \((\d+) periods\)", text) == [
        ("2", "21"),
        ("4", "23"),
        ("3", "26"),
        ("1", "27"),
        ("5", "30"),
    ]
    assert [(week, re.findall("Mock Exam ([0-9]+)", line)) for week, line in weeks] == [
        (str(n), [] if n < 4 else [str(n - 3)]) for n in range(1, 9)
    ]
    destinations = parse_guide(plan).destinations
    assert all((plan.parent / link).is_file() for link in destinations)
    assert {link for link in destinations if link.startswith("reference/")} == {
        f"reference/{p.name}"
        for p in (plan.parent / "reference").glob("*.md")
        if p.name != "README.md"
    }


def test_inventory_lists_each_file_once_even_before_first_generation(repo: Path) -> None:
    study = repo / "study"
    for name in (
        "assets/a diagram.svg",
        "drills/generated/topic#1.md",
        "drills/generated/keyspace/seed-01-12-answers.md",
        "drills/generated/keyspace/seed-01-12.md",
        "drills/generated/keyspace/seed-02-12.md",
        "drills/unit-1/topic-1.1/items/q01.yaml",
    ):
        path = study / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
    assert generate_index(repo) == []
    readme = study / "README.md"
    files = sorted(p.relative_to(study).as_posix() for p in study.rglob("*") if p.is_file())
    assert sorted(map(unquote, parse_guide(readme).destinations)) == files
    lines = [line for line in readme.read_text().splitlines() if line.startswith("- ")]
    assert len(lines) == len(files)
    assert all(line.count("](") == 1 for line in lines)
    assert readme.read_text().index("Topic 1.1 · Worksheet") < readme.read_text().index(
        "Topic 1.1 · Answers"
    )
    content = readme.read_text()
    assert (
        content.index("Topic 1.1 · Answers")
        < content.index("Keyspace · Set 01 · Worksheet (12 problems)")
        < content.index("Keyspace · Set 01 · Answers (12 problems)")
        < content.index("Keyspace · Set 02 · Worksheet (12 problems)")
    )
    (study / "new.md").touch()
    errors = generate_index(repo, check=True)
    assert len(errors) == 1 and "README.md" in errors[0]


def test_check_is_read_only_for_missing_stale_and_current_pages(repo: Path) -> None:
    study = repo / "study"
    for state in ("missing", "stale", "current"):
        if state == "stale":
            for name in PAGES:
                path = study / name
                path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
        before = _snapshot(repo)
        errors = generate_index(repo, check=True)
        assert _snapshot(repo) == before
        if state == "current":
            assert errors == []
        else:
            assert len(errors) == 4
            assert all(any(name in error for error in errors) for name in PAGES)
            assert generate_index(repo) == []


def test_glossary_conflict_leaves_existing_pages_untouched(repo: Path) -> None:
    assert generate_index(repo) == []
    assert generate_index(repo, check=True) == []
    path = repo / "study/guides/unit-3.md"
    text = path.read_text()
    seeded = text.replace("A **firewall** filters traffic.", "A **firewall** blocks traffic.", 1)
    assert seeded != text
    path.write_text(seeded)
    before = _snapshot(repo)
    for check in (False, True):
        assert "conflicting definitions" in generate_index(repo, check)[0]
        assert _snapshot(repo) == before


@pytest.mark.parametrize("problem", ["missing", "wrong topic", "empty", "section", "objective"])
def test_bad_input_cannot_publish_partial_pages(repo: Path, problem: str) -> None:
    worksheet = repo / "study/drills/unit-5/topic-5.6/worksheet.md"
    if problem == "missing":
        worksheet.unlink()
    elif problem == "wrong topic":
        worksheet.write_text("# Topic 5.5 practice\n\n## Question 1\n")
    elif problem == "empty":
        worksheet.write_text("# Topic 5.6 practice\n")
    elif problem == "section":
        guide = repo / "study/guides/unit-1.md"
        guide.write_text(guide.read_text().replace("LO-1.1.A", "LO-1.1.B"))
    else:
        edit_yaml(
            repo / "specs/framework/unit-1.yaml",
            lambda data: data["topics"][0]["learning_objectives"].pop(),
        )
    before = _snapshot(repo)
    errors = generate_index(repo)
    assert errors
    assert _snapshot(repo) == before


def test_failed_replacement_restores_existing_files_and_removes_new_ones(repo: Path, monkeypatch):
    study = repo / "study"
    (study / "checklist.md").write_text("previous\n")
    before = _snapshot(repo)
    replace = Path.replace

    def fail_third(path, target):
        if target == study / "glossary.md":
            raise OSError("cannot publish glossary")
        return replace(path, target)

    monkeypatch.setattr(Path, "replace", fail_third)
    assert "cannot publish glossary" in generate_index(repo)[0]
    assert _snapshot(repo) == before


@pytest.mark.parametrize("check", [False, True])
def test_study_index_reports_guide_constructor_line_and_exit(
    repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], check: bool
) -> None:
    path = repo / "study/guides/unit-1.md"
    path.write_text(
        "---\nprobe: !!timestamp bad\n---\n# Guide [coverage: LO-1.1.A]\n", encoding="utf-8"
    )
    monkeypatch.chdir(repo)
    args = ["index"] + (["--check"] if check else [])
    assert study_main(args) == 1
    diagnostic = capsys.readouterr().err
    assert f"{path}:2: YAML error:" in diagnostic
    assert "Traceback" not in diagnostic


def test_study_index_reports_missing_guide_as_os_error(
    repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    path = repo / "study/guides/unit-1.md"
    path.unlink()
    monkeypatch.chdir(repo)
    assert study_main(["index", "--check"]) == 1
    diagnostic = capsys.readouterr().err
    assert str(path) in diagnostic and "No such file or directory" in diagnostic
    assert "invalid UTF-8" not in diagnostic


def _compile_fixture(root: Path, exam: str) -> Path:
    source = root / "exams" / exam
    shutil.copytree(FIXTURES / "fx-mini", source, ignore=shutil.ignore_patterns("package.json"))
    for path in list(source.rglob("*.yaml")):
        path.write_text(path.read_text().replace("fx-mini", exam))
        path.rename(path.with_name(path.name.replace("fx-mini", exam)))
    assert compile_exam([str(source), "-o", str(root / "build" / exam)]) == 0
    return source


def _approve(root: Path, exam: str, stages: tuple[str, ...]) -> None:
    build = council.load_build(root, exam)
    folder = root / "reviews" / exam
    folder.mkdir(parents=True, exist_ok=True)
    rounds = []
    for stage in stages:
        report = folder / f"{stage}.md"
        report.touch()
        rounds.append(
            {
                "stage": stage,
                "date": "2026-12-17",
                "reviewer_model": "fixture",
                "exam_hash": build.exam_hash,
                "report": report.relative_to(root).as_posix(),
                "findings": [],
                "scores": dict.fromkeys(council.SCORE_KEYS, 100),
                "covered_items": [
                    {"id": item, "hash": digest, "full_solve": True}
                    for item, digest in build.items.items()
                ],
            }
        )
    (folder / "ledger.yaml").write_text(yaml.safe_dump({"exam": exam, "rounds": rounds}))


def test_only_fully_cleared_current_exam_exposes_questions(repo: Path) -> None:
    source = _compile_fixture(repo, "exam-1")
    _approve(repo, "exam-1", council.STAGES)
    _compile_fixture(repo, "exam-2")
    _approve(repo, "exam-2", council.STAGES[:-1])
    assert council.status(repo, "exam-1")["cleared"]
    assert not council.status(repo, "exam-2")["cleared"]
    assert generate_index(repo) == []
    checklist = repo / "study/checklist.md"
    text = checklist.read_text()
    assert text.count("not yet released") == 4 and "Mock Exam 2 — not yet released" in text
    assert "../exams/exam-2/" not in text
    row = next(line for line in text.splitlines() if line.startswith("- [ ] LO-1.1.A "))
    assert "[Exam 1 Q1](../exams/exam-1/items/q01.yaml)" in row
    assert "[Exam 1 Q7](../exams/exam-1/items/q07.yaml)" in row
    assert "[Exam 1 FRQ A](../exams/exam-1/frq.yaml)" in row
    assert "Exam 1 Q2" not in row
    links = [link for link in parse_guide(checklist).destinations if link.startswith("../")]
    assert len(links) == 10 and all((checklist.parent / link).is_file() for link in links)

    edit_yaml(
        source / "items/q01.yaml",
        lambda data: data.update(stem=[{"type": "paragraph", "text": "Changed fixture question."}]),
    )
    assert "checklist.md" in generate_index(repo, check=True)[0]
    assert checklist.read_text() == text
    for state in ("stale build", "stale approvals", "missing manifest"):
        if state == "stale approvals":
            assert compile_exam([str(source), "-o", str(repo / "build/exam-1")]) == 0
            assert not council.status(repo, "exam-1")["cleared"]
        elif state == "missing manifest":
            _approve(repo, "exam-1", council.STAGES)
            (source / "manifest.yaml").unlink()
            assert council.status(repo, "exam-1")["cleared"]  # archived build only
        assert generate_index(repo) == []
        text = checklist.read_text()
        assert "../exams/" not in text and text.count("not yet released") == 5


def test_index_command(repo: Path, monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    from apcy.study import main

    monkeypatch.chdir(repo)
    assert main(["index", "--check"]) == 1
    assert "missing or stale" in capsys.readouterr().err
    assert not (repo / "study/checklist.md").exists()
    assert main(["index"]) == 0
    assert main(["index", "--check"]) == 0
    plan = repo / "study/plan.md"
    plan.write_text("stale")
    assert main(["index", "--check"]) == 1
    assert "plan.md" in capsys.readouterr().err
    assert plan.read_text() == "stale"
