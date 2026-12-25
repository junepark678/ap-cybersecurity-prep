"""Blind solves and rulings."""

from __future__ import annotations

from typing import Any

import yaml
from apcy.trainer import review
from apcy.trainer.load import load
from conftest import Tree, make_item, paragraph

SKILL = "sat-m-a-01"


def numeric_item() -> dict[str, Any]:
    return make_item(
        SKILL,
        2,
        stem=paragraph("Two thirds of a ledger page holds one entry each. What fraction is empty?"),
        answer={
            "kind": "numeric",
            "accept": ["1/3"],
            "tolerance": None,
            "entry": "sat",
            "unit": None,
            "near": [{"value": "2/3", "feedback": "That is the filled part."}],
        },
    )


def setup(tree: Tree) -> None:
    tree.items(SKILL, [make_item(SKILL), numeric_item()])
    assert tree.lock(SKILL) == []


def reviews(tree: Tree) -> list[dict]:
    return yaml.safe_load((tree.directory(SKILL) / "review.yaml").read_text())["reviews"]


def rule(tree: Tree, **ruling: str) -> None:
    rows = reviews(tree)
    for row in rows:
        if not row["agrees"]:
            row["ruling"] = ruling
    tree.write(SKILL, "review.yaml", {"schema_version": 1, "skill": SKILL, "reviews": rows})


def test_the_solve_sheet_hides_the_key_and_shuffles(tree: Tree) -> None:
    tree.items(SKILL, [make_item(SKILL, number) for number in range(1, 13)])
    bank, _ = load(tree.root)
    skill = bank.skills[SKILL]
    text = review.solve_sheet(skill)
    for hidden in ("correct", "feedback", "Compare the entry", "explanation", "first entry fits",
                   "difficulty", "tags", "author", "sonnet", "trap", "rev:"):  # fmt: skip
        assert hidden not in text, hidden
    shown = yaml.safe_load(text)["items"]
    assert len(shown) == 12
    positions = set()
    for entry, item in zip(shown, skill.items, strict=True):
        key = next(o["content"] for o in item.data["answer"]["options"] if o["correct"])
        positions.add(next(letter for letter, c in entry["options"].items() if c == key))
    assert len(positions) > 2, "the key, always authored first, is spread over A to D"
    assert review.solve_sheet(skill) == text


def test_solves_map_back_to_the_items_own_options(tree: Tree) -> None:
    setup(tree)
    assert any("no blind solve at the current hash (s01 s02)" in p for p in tree.problems(SKILL))
    assert tree.solve(SKILL) == []
    rows = reviews(tree)
    assert [(row["given"], row["agrees"], row["ruling"]) for row in rows] == [
        ("a", True, None),
        ("1/3", True, None),
    ]
    assert tree.problems(SKILL) == []


def test_a_solve_from_the_authors_model_line_does_not_count(tree: Tree) -> None:
    setup(tree)
    refused = tree.solve(SKILL, "Claude-Sonnet-5-5")
    assert any("shares the author's model line" in p for p in refused)
    assert not (tree.directory(SKILL) / "review.yaml").exists()
    assert tree.solve(SKILL) == []
    rows = reviews(tree)
    for row in rows:
        row["solver"] = "sonnet-5.5"
    tree.write(SKILL, "review.yaml", {"schema_version": 1, "skill": SKILL, "reviews": rows})
    assert any("the author's own model line (s01 s02)" in p for p in tree.problems(SKILL))


def test_a_disagreement_needs_a_ruling_from_a_third_model(tree: Tree) -> None:
    setup(tree)
    assert tree.solve(SKILL, answer=None, note="Nothing fits.") == []
    assert [row["agrees"] for row in reviews(tree)] == [False, False]
    assert sum("there is no ruling" in p for p in tree.problems(SKILL)) == 2
    rule(tree, by="opus-4", verdict="keep", why="Solvable.")
    assert any("must come from a third model line" in p for p in tree.problems(SKILL))
    rule(tree, by="fable-5.2", verdict="fix", why="Reword it.")
    assert any("ruled fix, and the item is unchanged" in p for p in tree.problems(SKILL))
    rule(tree, by="fable-5.2", verdict="keep", why="The stem states what is needed.")
    assert tree.problems(SKILL) == []


def test_another_defensible_option_is_a_disagreement(tree: Tree) -> None:
    tree.items(SKILL, [make_item(SKILL)])
    assert tree.lock(SKILL) == []
    bank, _ = load(tree.root)
    order = review.shown_order(bank.skills[SKILL].items[0].data)
    other = "ABCD"[order.index("c")]
    assert tree.solve(SKILL, also=[other], note="It also fits.") == []
    (row,) = reviews(tree)
    assert (row["given"], row["agrees"]) == ("a", False)
    assert row["note"] == "also defensible: c. It also fits."
    assert any("there is no ruling" in p for p in tree.problems(SKILL))


def test_a_changed_item_needs_a_new_solve(tree: Tree) -> None:
    setup(tree)
    assert tree.solve(SKILL) == []
    items = [make_item(SKILL, rev=2, explanation=paragraph("Reworded.")), numeric_item()]
    tree.items(SKILL, items)
    assert tree.lock(SKILL) == []
    assert any("no blind solve at the current hash (s01)" in p for p in tree.problems(SKILL))
    # An answers file made before the change is refused.
    assert any("changed since the sheet" in p for p in tree.solve(SKILL, hash="0" * 64))
