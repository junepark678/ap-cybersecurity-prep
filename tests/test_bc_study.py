import shutil
from pathlib import Path

import pytest
from apcy.bc_study import ROOT, load_collection, main
from apcy.pdf.study import destination, documents
from apcy.study import _slug


def test_complete_collection_covers_all_74_strands(capsys):
    collection = load_collection()
    assert len(collection.index) == 74
    assert {s["unit"] for s in collection.index.values()} == set(range(1, 11))
    assert collection.covered == 74
    assert set(collection.lessons) == set(range(1, 11))
    assert {strand_id for ids in collection.lessons.values() for strand_id in ids} == set(
        collection.index
    )
    assert main(["check"]) == 0
    assert main(["check", "--complete"]) == 0
    assert "74/74 strands" in capsys.readouterr().out


def test_each_calculator_lab_has_a_plan_link_paper_route_and_matching_worked_key():
    plan = (ROOT / "plan.md").read_text()
    for unit in range(1, 11):
        practice = Path(f"practice/unit-{unit}.md")
        worksheet = (ROOT / practice).read_text()
        answers = (ROOT / f"answers/unit-{unit}.md").read_text()
        marker = "**Calculator lab — "
        before, lab = worksheet.split(marker)
        section = before.rsplit("\n## ", 1)[1].splitlines()[0]
        assert f"({practice.as_posix()}#{_slug(section)})" in plan
        task = lab.split("\n## ", 1)[0]
        assert "```text\n" in task and "**Paper route.**" in task
        key_before, solution = answers.split(marker)
        assert key_before.rsplit("\n## ", 1)[1].splitlines()[0] == section
        title, _, work = solution.split("\n## ", 1)[0].partition("\n")
        assert title == task.splitlines()[0] and work.strip()


def test_print_composition_keeps_answers_in_their_own_document():
    collection = load_collection()
    books = documents(collection.root, collection.books, keep_sections=True)
    for unit, strand_ids in collection.lessons.items():
        practice = Path(f"practice/unit-{unit}.md")
        answers = Path(f"answers/unit-{unit}.md")
        assert collection.books[f"unit-{unit}-practice"] == (practice,)
        assert collection.books[f"unit-{unit}-answers"] == (answers,)
        assert (f"unit-{unit}-answers", destination(answers)) in books[
            f"unit-{unit}-practice"
        ].links
        for strand_id in strand_ids:
            slug = _slug(collection.index[strand_id]["label"])
            assert (f"unit-{unit}-practice", destination(practice, slug)) in books[
                f"unit-{unit}"
            ].links
            assert destination(answers, slug) in books[f"unit-{unit}-answers"].anchors


@pytest.fixture
def study_copy(tmp_path):
    return shutil.copytree(ROOT, tmp_path / "bc")


@pytest.mark.parametrize(
    ("path", "old", "new", "error"),
    [
        ("guides/unit-9.md", "## Slopes of polar curves", "## Polar stuff", "missing headings"),
        ("guides/unit-9.md", "### Why it works", "### Detail", "expected headings"),
        (
            "guides/unit-9.md",
            "#slopes-of-polar-curves",
            "#derivatives-of-parametric-curves",
            "matching practice prompt",
        ),
        (
            "practice/unit-9.md",
            "## Slopes of polar curves",
            "### Answer\n\nSome answer text.\n\n## Slopes of polar curves",
            "unexpected subheading",
        ),
        (
            "answers/unit-9.md",
            "## Slopes of polar curves",
            "## Polar slopes",
            "same strand headings",
        ),
        ("checklist.md", "74 of 74", "8 of 74", "checklist.md is stale"),
        ("plan.md", "checklist.md", "checklist.md#absent", "missing destination"),
        ("plan.md", "checklist.md", "https://example.invalid", "unknown print target"),
        (
            "plan.md",
            "## Suggested sequence",
            "[Key](answers/unit-9.md)\n\n## Suggested sequence",
            "answer keys are linked only",
        ),
        ("reference/unit-9.md", r"\sqrt", r"\unknowncommand", "math.unsupported"),
    ],
)
def test_contract_rejects_broken_material(study_copy, path, old, new, error):
    source = study_copy / path
    body = source.read_text(encoding="utf-8")
    assert old in body
    source.write_text(body.replace(old, new, 1), encoding="utf-8")
    with pytest.raises(ValueError, match=error):
        load_collection(study_copy).check()


def test_practice_link_cannot_replace_error_check(study_copy):
    guide = study_copy / "guides/unit-9.md"
    body = guide.read_text(encoding="utf-8")
    before, after = body.split("### Error check", 1)
    link = after[after.index("[Practice") :]
    guide.write_text(before + "### Error check\n\n" + link, encoding="utf-8")
    with pytest.raises(ValueError, match="Error check: add content"):
        load_collection(study_copy).check()


def test_contract_rejects_tex_command_left_in_prose(study_copy):
    guide = study_copy / "guides/unit-1.md"
    body = guide.read_text(encoding="utf-8")
    body = body.replace("Factor polynomial expressions", r"Factor expressions with \le", 1)
    guide.write_text(body, encoding="utf-8")
    with pytest.raises(ValueError, match="math command in prose"):
        load_collection(study_copy).check()


def test_contract_requires_image_alt_text(study_copy):
    guide = study_copy / "guides/unit-9.md"
    body = guide.read_text(encoding="utf-8")
    start, end = body.index("![") + 2, body.index("](../assets/")
    guide.write_text(body[:start] + body[end:], encoding="utf-8")
    with pytest.raises(ValueError, match="diagram needs alternative text"):
        load_collection(study_copy).check()


def test_full_inventory_regenerates_the_checked_in_checklist(study_copy, monkeypatch):
    before = (study_copy / "checklist.md").read_bytes()
    full = load_collection(study_copy)
    monkeypatch.setattr("apcy.bc_study.load_collection", lambda: full)
    assert main(["write-checklist"]) == 0
    assert main(["check", "--complete"]) == 0
    assert (study_copy / "checklist.md").read_bytes() == before
    assert full.covered == 74
    assert len(full.books) == 42
    assert full.checklist().count("- [ ]") == 74
    assert "(Shared AB and BC)" in full.checklist()
    assert "(BC-only)" in full.checklist()
