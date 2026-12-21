import json
import shutil
from pathlib import Path

import pytest
from apcy.sat_study import PROFILE as PROFILE_PATH
from apcy.sat_study import check_collection, main
from apcy.study import _slug


@pytest.fixture
def collection(tmp_path):
    profile_path = tmp_path / "profile.json"
    shutil.copyfile(PROFILE_PATH, profile_path)
    domains = json.loads(profile_path.read_text())["domains"]
    root = tmp_path / "study-sat"
    for role in ("guides", "practice", "answers", "sets"):
        (root / role).mkdir(parents=True)
    rows = []
    for domain in domains:
        slug = domain["id"].lower()
        rows.append(
            f"| {domain['label']} | [Guide](guides/{slug}.md) "
            f"| [Worksheet](practice/{slug}.md) |"
        )
        for role in ("guides", "practice", "answers"):
            links = ["[Collection](../plan.md)"]
            if role == "guides":
                links.append(f"[Practice](../practice/{slug}.md)")
            if role == "practice":
                links.append(f"[Answers](../answers/{slug}.md)")
            sections = []
            for skill in domain["skills"]:
                title = f"{skill['id']} {skill['label']}"
                if role == "guides":
                    sections.extend([
                        f"## {title}", "", "Skill explanation.", "",
                        "### Worked example", "", "Worked example body.", "",
                        "### Error check", "", "Error check body.", "",
                        f"[Practice](../practice/{slug}.md#{_slug(title)})", "",
                    ])
                else:
                    sections.extend([f"## {title}", "", "Original practice content.", ""])
            body = f"# {domain['label']}\n\n{' · '.join(links)}\n\n" + "\n".join(sections)
            (root / role / f"{slug}.md").write_text(body)
    (root / "plan.md").write_text("# SAT study\n\n" + "\n".join(rows) + "\n")
    plan = root / "plan.md"
    sets = ("mixed", "mixed-two", "graphing", "regression", "reference")
    plan.write_text(plan.read_text() + "".join(f"\n[{name}](sets/{name}.md)\n" for name in sets))
    (root / "sets/README.md").write_text("# Sets\n\n[Mixed](mixed.md)\n")
    for name in sets:
        (root / "sets" / f"{name}.md").write_text(
            f"# {name.title()}\n\n## Tasks\n\n### Task 1\n\nOriginal prompt.\n\n"
            f"[Open the worked key.](../answers/{name}.md)\n"
        )
        (root / "answers" / f"{name}.md").write_text(
            f"# {name.title()} key\n\n## Task 1\n\nWorked reasoning.\n"
        )
    return root, profile_path


def test_complete_profile_collection_is_covered(collection):
    root, profile = collection
    books, covered = check_collection(root, profile)
    assert covered == 30
    assert len(books) == 35


def test_sets_index_is_excluded_from_render_manifest(collection):
    root, profile = collection
    books, _ = check_collection(root, profile)
    assert "set-mixed" in books
    assert "set-answers-mixed" in books
    assert all(Path("sets/README.md") not in paths for paths in books.values())


def test_rejects_missing_skill_and_wrong_order(collection):
    root, profile = collection
    path = root / "guides/m-pda.md"
    body = path.read_text()
    body = body.replace("## M-PDA-02 Percentages", "## M-PDA-99 Percentages")
    path.write_text(body)
    with pytest.raises(ValueError, match="expected profile skill headings in order"):
        check_collection(root, profile)


def test_rejects_missing_guide_link(collection):
    root, profile = collection
    readme = root / "plan.md"
    readme.write_text(readme.read_text().replace("[Guide](guides/rw-c.md)", "Guide pending"))
    with pytest.raises(ValueError, match="link all eight guides"):
        check_collection(root, profile)


def test_rejects_answers_linked_from_guide(collection):
    root, profile = collection
    guide = root / "guides/rw-i.md"
    body = guide.read_text().replace(
        "[Practice]", "[Answers](../answers/rw-i.md) · [Practice]"
    )
    guide.write_text(body)
    with pytest.raises(ValueError, match="only practice may link answers"):
        check_collection(root, profile)


def test_rejects_empty_guide_section(collection):
    root, profile = collection
    guide = root / "guides/rw-c.md"
    guide.write_text(guide.read_text().replace("Worked example body.", "", 1))
    with pytest.raises(ValueError, match="Worked example: add content"):
        check_collection(root, profile)


def test_rejects_missing_skill_practice_link(collection):
    root, profile = collection
    guide = root / "guides/rw-c.md"
    body = guide.read_text()
    start = body.index("../practice/rw-c.md#")
    guide.write_text(body[:start] + "../practice/rw-c.md" + body[body.index(")", start):])
    with pytest.raises(ValueError, match="link the matching practice prompt"):
        check_collection(root, profile)


def test_rejects_answer_link_from_plan(collection):
    root, profile = collection
    plan = root / "plan.md"
    plan.write_text(plan.read_text() + "\n[Answers](answers/rw-c.md)\n")
    with pytest.raises(ValueError, match="answer keys are linked only from practice"):
        check_collection(root, profile)


def test_cli_complete_flag_uses_checked_collection(collection, monkeypatch, capsys):
    root, profile = collection
    monkeypatch.setattr("apcy.sat_study.ROOT", root)
    monkeypatch.setattr("apcy.sat_study.PROFILE", profile)
    assert main(["check", "--complete"]) == 0
    assert "30/30 skills" in capsys.readouterr().out


def test_complete_flag_requires_every_set_and_key(collection, monkeypatch, capsys):
    root, profile = collection
    monkeypatch.setattr("apcy.sat_study.ROOT", root)
    monkeypatch.setattr("apcy.sat_study.PROFILE", profile)
    for name in ("graphing", "mixed-two", "reference"):
        plan = root / "plan.md"
        plan.write_text(plan.read_text().replace(f"[{name}](sets/{name}.md)", ""))
        (root / "sets" / f"{name}.md").unlink()
        (root / "answers" / f"{name}.md").unlink()
    assert main(["check", "--complete"]) == 1
    assert "requires all five sets and worked keys" in capsys.readouterr().err


def test_rejects_a_link_to_the_wrong_skill(collection):
    root, profile = collection
    guide = root / "guides/rw-c.md"
    body = guide.read_text()
    targets = [line for line in body.splitlines() if "(../practice/rw-c.md#" in line]
    guide.write_text(body.replace(targets[0], targets[1]))
    with pytest.raises(ValueError, match="link the matching practice prompt"):
        check_collection(root, profile)


def test_rejects_set_link_to_another_worked_key(collection):
    root, profile = collection
    path = root / "sets/mixed.md"
    path.write_text(path.read_text().replace("answers/mixed.md", "answers/regression.md"))
    with pytest.raises(ValueError, match="link only its matching worked key"):
        check_collection(root, profile)


def test_rejects_worked_answer_heading_in_set(collection):
    root, profile = collection
    path = root / "sets/mixed.md"
    path.write_text(path.read_text().replace("### Task 1", "### Worked answer"))
    with pytest.raises(ValueError, match="worked-answer headings belong"):
        check_collection(root, profile)


@pytest.mark.parametrize("placement", ["intro", "inside", "end"])
def test_rejects_worked_answer_inside_practice(collection, placement):
    root, profile = collection
    sheet = root / "practice/m-a.md"
    text = sheet.read_text()
    offsets = {"intro": text.index("## "), "inside": text.index("## M-A-02"), "end": len(text)}
    offset = offsets[placement]
    solution = "\n### Worked answer\n\nThe solution is 4.\n\n"
    sheet.write_text(text[:offset] + solution + text[offset:])
    with pytest.raises(ValueError, match="unexpected subheading on practice page"):
        check_collection(root, profile)

@pytest.mark.parametrize("href", ["../answers/mixed.md", "../answers/./mixed.md"])
def test_rejects_early_duplicate_key_link(collection, href):
    root, profile = collection
    sheet = root / "sets/mixed.md"
    sheet.write_text(sheet.read_text().replace("Original prompt.", f"[Peek]({href})"))
    with pytest.raises(ValueError, match="link only its matching worked key once"):
        check_collection(root, profile)


def test_requires_plan_link_for_each_set(collection):
    root, profile = collection
    plan = root / "plan.md"
    plan.write_text(plan.read_text().replace("[graphing](sets/graphing.md)", ""))
    with pytest.raises(ValueError, match="link all registered sets"):
        check_collection(root, profile)


def test_rejects_set_key_link_from_another_key(collection):
    root, profile = collection
    key = root / "answers/mixed.md"
    key.write_text(key.read_text() + "\n[Other](graphing.md)\n")
    with pytest.raises(ValueError, match="only from its matching worksheet"):
        check_collection(root, profile)


@pytest.mark.parametrize("title", ["# Mixed", "## Tasks", "### Task 1"])
def test_rejects_key_link_hidden_in_heading(collection, title):
    root, profile = collection
    sheet = root / "sets/mixed.md"
    sheet.write_text(sheet.read_text().replace(title, title + " [Key](../answers/mixed.md)"))
    with pytest.raises(ValueError, match="outside headings"):
        check_collection(root, profile)


@pytest.mark.parametrize("role", ["sets", "answers"])
def test_rejects_navigation_only_task(collection, role):
    root, profile = collection
    path = root / role / "mixed.md"
    target = "../answers/mixed.md" if role == "sets" else "../sets/mixed.md"
    path.write_text(f"# Mixed\n\n## Tasks\n\n[Next]({target})\n")
    with pytest.raises(ValueError, match="add content"):
        check_collection(root, profile)


def test_rejects_empty_set_key(collection):
    root, profile = collection
    (root / "answers/mixed.md").write_text("# Mixed key\n")
    with pytest.raises(ValueError, match="add task sections"):
        check_collection(root, profile)


def test_accepts_equation_only_work_in_set_key(collection):
    root, profile = collection
    key = root / "answers/reference.md"
    key.write_text(key.read_text().replace(
        "Worked reasoning.", r"\(A=\frac{1}{2}bh=\frac{1}{2}(12)(5)=30\)"
    ))
    check_collection(root, profile)
