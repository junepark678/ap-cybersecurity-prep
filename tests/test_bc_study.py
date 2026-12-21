import shutil
from pathlib import Path

import pytest
from apcy.bc_study import ROOT, load_collection, main
from apcy.pdf.study import destination, documents
from apcy.study import _slug


def test_unit_9_is_a_complete_slice(capsys):
    collection = load_collection()
    assert len(collection.index) == 74
    assert {s["unit"] for s in collection.index.values()} == set(range(1, 11))
    assert collection.covered == 8
    assert set(collection.lessons) == {9}
    assert set(collection.lessons[9]) == {
        strand_id for strand_id, strand in collection.index.items() if strand["unit"] == 9
    }
    assert main(["check"]) == 0
    assert main(["check", "--complete"]) == 1
    assert "Units pending: 1, 2, 3, 4, 5, 6, 7, 8, 10" in capsys.readouterr().out


def test_print_composition_keeps_answers_in_their_own_document():
    collection = load_collection()
    books = documents(collection.root, collection.books, keep_sections=True)
    practice = Path("practice/unit-9.md")
    answers = Path("answers/unit-9.md")
    assert collection.books["unit-9-practice"] == (practice,)
    assert collection.books["unit-9-answers"] == (answers,)
    assert ("unit-9-answers", destination(answers)) in books["unit-9-practice"].links
    for strand_id in collection.lessons[9]:
        slug = _slug(collection.index[strand_id]["label"])
        assert ("unit-9-practice", destination(practice, slug)) in books["unit-9"].links
        assert destination(answers, slug) in books["unit-9-answers"].anchors
    worksheet = (collection.root / practice).read_text(encoding="utf-8")
    assert "average vertical velocity" not in worksheet
    assert "average vertical velocity" in (collection.root / answers).read_text(encoding="utf-8")


@pytest.fixture
def study_copy(tmp_path):
    return shutil.copytree(ROOT, tmp_path / "bc")


@pytest.mark.parametrize(
    ("path", "old", "new", "error"),
    [
        ("guides/unit-9.md", "## Slopes of polar curves", "## Polar stuff", "missing headings"),
        ("guides/unit-9.md", "### Why it works", "### Detail", "expected headings"),
        (
            "guides/unit-9.md", "#slopes-of-polar-curves", "#derivatives-of-parametric-curves",
            "matching practice prompt",
        ),
        (
            "practice/unit-9.md", "## Slopes of polar curves",
            "### Answer\n\nSome answer text.\n\n## Slopes of polar curves", "unexpected subheading",
        ),
        (
            "answers/unit-9.md", "## Slopes of polar curves", "## Polar slopes",
            "same strand headings",
        ),
        ("checklist.md", "8 of 74", "74 of 74", "checklist.md is stale"),
        ("plan.md", "checklist.md", "checklist.md#absent", "missing destination"),
        ("plan.md", "checklist.md", "https://example.invalid", "unknown print target"),
        (
            "plan.md", "## How to use", "[Key](answers/unit-9.md)\n\n## How to use",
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
    link = after[after.index("[Practice"):]
    guide.write_text(before + "### Error check\n\n" + link, encoding="utf-8")
    with pytest.raises(ValueError, match="Error check: add content"):
        load_collection(study_copy).check()


def test_contract_requires_image_alt_text(study_copy):
    guide = study_copy / "guides/unit-9.md"
    body = guide.read_text(encoding="utf-8")
    start, end = body.index("![") + 2, body.index("](../assets/")
    guide.write_text(body[:start] + body[end:], encoding="utf-8")
    with pytest.raises(ValueError, match="diagram needs alternative text"):
        load_collection(study_copy).check()


def test_inventory_scales_to_all_units(study_copy, monkeypatch):
    # Structure-only fixtures fill the omitted units. The published guide still covers Unit 9.
    collection = load_collection(study_copy)
    for unit in sorted(set(range(1, 11)) - collection.lessons.keys()):
        labels = [s["label"] for s in collection.index.values() if s["unit"] == unit]
        guide = (
            f"# Guide\n\n[Reference](../reference/unit-{unit}.md)\n\n"
            "## Prerequisites\n\nFixture prerequisite.\n"
        )
        worksheet = f"# Worksheet\n\n[Answer key](../answers/unit-{unit}.md)\n"
        answers = "# Answer key\n"
        for label in labels:
            guide += (
                f"\n## {label}\n\nFixture concept.\n\n"
                "### Worked example\n\nFixture example.\n\n"
                "### Why it works\n\nFixture justification.\n\n"
                "### Error check\n\nFixture check.\n\n"
                f"[Practice](../practice/unit-{unit}.md#{_slug(label)})\n"
            )
            worksheet += f"\n## {label}\n\nFixture question.\n"
            answers += f"\n## {label}\n\nFixture solution.\n"
        for role, body in (
            ("guides", guide), ("practice", worksheet), ("answers", answers),
            ("reference", "# Reference\n\nFixture reference.\n"),
        ):
            (study_copy / role / f"unit-{unit}.md").write_text(body, encoding="utf-8")

    full = load_collection(study_copy)
    monkeypatch.setattr("apcy.bc_study.load_collection", lambda: full)
    assert main(["write-checklist"]) == 0
    assert main(["check", "--complete"]) == 0
    assert full.covered == 74
    assert len(full.books) == 42
    assert full.checklist().count("- [ ]") == 74
    assert "(Shared AB and BC)" in full.checklist()
    assert "(BC-only)" in full.checklist()
