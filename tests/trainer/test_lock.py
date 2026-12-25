"""`lock.json` refuses silent changes and removals."""

from __future__ import annotations

import json
import shutil

from apcy.trainer.load import load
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
