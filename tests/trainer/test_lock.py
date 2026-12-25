"""`lock.json` refuses silent changes and removals."""

from __future__ import annotations

import json
import shutil
import subprocess

from apcy.trainer.load import load
from apcy.trainer.lock import shipped_lock
from conftest import ROOT, Tree, make_item, paragraph

SKILL = "sat-m-a-01"


def rows(*ids: str, revs: object = "all", void: bool = False) -> dict:
    return {
        "schema_version": 1,
        "withdrawn": [{"id": i, "revs": revs, "reason": "unclear", "void": void} for i in ids],
    }


def locked_tree(tree: Tree) -> list[dict]:
    items = [make_item(SKILL), make_item(SKILL, 2)]
    tree.items(SKILL, items)
    tree.finish(SKILL)
    assert tree.problems(SKILL) == []
    return items


def test_a_changed_item_with_the_same_rev_fails_and_cannot_be_locked(tree: Tree) -> None:
    items = locked_tree(tree)
    before = (tree.directory(SKILL) / "lock.json").read_text()
    items[0]["stem"] = paragraph("A different question about the ledger.")
    tree.items(SKILL, items)
    message = f"{SKILL}-s01: the passage, stem, answer or explanation changed; raise rev above 1"
    assert any(message in line for line in tree.problems(SKILL))
    assert any(message in line for line in tree.lock(SKILL))
    assert (tree.directory(SKILL) / "lock.json").read_text() == before


def test_a_raised_rev_passes_with_a_fresh_lock(tree: Tree) -> None:
    items = locked_tree(tree)
    items[0]["stem"] = paragraph("A different question about the ledger.")
    items[0]["rev"] = 2
    tree.items(SKILL, items)
    assert any("out of date (s01)" in line for line in tree.problems(SKILL))
    tree.finish(SKILL)
    assert tree.problems(SKILL) == []


def test_difficulty_may_be_relabelled_without_a_new_rev(tree: Tree) -> None:
    items = locked_tree(tree)
    items[0]["difficulty"] = "hard"
    tree.items(SKILL, items)
    assert tree.problems(SKILL) == []


def test_a_removed_id_needs_a_withdrawn_row(tree: Tree) -> None:
    items = locked_tree(tree)
    tree.items(SKILL, items[:1])
    assert any(
        f"{SKILL}-s02: removed without a row in trainer/withdrawn.yaml" in line
        for line in tree.problems(SKILL)
    )
    assert tree.lock(SKILL) != []
    (tree.root / "trainer/withdrawn.yaml").write_text(json.dumps(rows(f"{SKILL}-s02")))
    assert tree.lock(SKILL) == []
    assert tree.problems(SKILL) == []
    # A withdrawn id cannot come back under the same revision.
    tree.items(SKILL, items)
    assert any("rev 1 is withdrawn" in line for line in tree.problems(SKILL))


def test_an_edited_drill_takes_the_next_rev_when_locked_again(tree: Tree) -> None:
    topic = "study/drills/unit-1/topic-1.1"
    shutil.copytree(ROOT / topic, tree.root / topic)
    assert tree.lock("cy-1-1") == []
    path = tree.root / topic / "items/q01.yaml"
    path.write_text(path.read_text().replace("Which ", "Then which ", 1))
    bank, _ = load(tree.root)
    assert [item.data["rev"] for item in bank.skills["cy-1-1"].items][:2] == [2, 1]
    assert any("entries are missing or out of date (d01)" in line for line in tree.problems())
    assert tree.lock("cy-1-1") == []
    bank, _ = load(tree.root)
    assert [item.data["rev"] for item in bank.skills["cy-1-1"].items][:2] == [2, 1]


def git(tree: Tree, *arguments: str) -> None:
    settings = ["user.name=Writer", "user.email=writer@example.test", "commit.gpgsign=false"]
    settings.append("core.hooksPath=/dev/null")
    options = [word for setting in settings for word in ("-c", setting)]
    subprocess.run(["git", "-C", tree.root, *options, *arguments], check=True, capture_output=True)


def repository(tree: Tree) -> None:
    git(tree, "init", "-q", "-b", "main")
    git(tree, "add", "trainer")
    git(tree, "commit", "-q", "-m", "Skills")


def test_an_id_that_is_not_on_main_may_change_or_go(tree: Tree) -> None:
    repository(tree)
    items = locked_tree(tree)
    items[0]["stem"] = paragraph("A different question about the ledger.")
    tree.items(SKILL, items[:1])
    hint = f"`uv run apcy trainer lock {SKILL}` accepts it"
    assert any(hint in line for line in tree.problems(SKILL))
    assert tree.lock(SKILL) == []
    locked = json.loads((tree.directory(SKILL) / "lock.json").read_text())["items"]
    assert list(locked) == [f"{SKILL}-s01"] and locked[f"{SKILL}-s01"]["rev"] == 1


def test_an_id_on_main_is_held_even_without_the_lock_file(tree: Tree) -> None:
    repository(tree)
    items = locked_tree(tree)
    git(tree, "add", "trainer")
    git(tree, "commit", "-q", "-m", "Ship")
    (tree.directory(SKILL) / "lock.json").unlink()
    items[0]["stem"] = paragraph("A different question about the ledger.")
    tree.items(SKILL, items[:1])
    refused = tree.lock(SKILL)
    assert any(f"{SKILL}-s01: the passage, stem" in line for line in refused)
    assert any(f"{SKILL}-s02: removed without a row" in line for line in refused)
    assert any("or merge main, if it was added there (run `git fetch`" in line for line in refused)
    assert not (tree.directory(SKILL) / "lock.json").exists()


def test_origin_main_decides_when_there_is_a_remote(tree: Tree) -> None:
    repository(tree)
    items = locked_tree(tree)
    git(tree, "remote", "add", "origin", "https://example.test/content.git")
    bank, _ = load(tree.root)
    assert shipped_lock(tree.root, bank.skills[SKILL]) is None  # origin/main is not there
    items[0]["stem"] = paragraph("A different question about the ledger.")
    tree.items(SKILL, items)
    assert any("raise rev above 1" in line for line in tree.lock(SKILL))
    git(tree, "update-ref", "refs/remotes/origin/main", "main")
    assert tree.lock(SKILL) == []
