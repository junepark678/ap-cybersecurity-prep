"""Counts and gaps against the targets."""

from __future__ import annotations

import pytest
from apcy.trainer import cli, coverage, templates
from apcy.trainer.load import load
from conftest import Tree, make_item

SKILL = "sat-m-a-01"


def lines(tree: Tree, *ids: str) -> list[str]:
    bank, _ = load(tree.root)
    return coverage.report(bank, [bank.skills[skill] for skill in ids])[0]


def test_counts_by_level_and_the_gap(tree: Tree) -> None:
    tree.items(SKILL, [make_item(SKILL), make_item(SKILL, 2, difficulty="hard")])
    first = lines(tree, SKILL)[0]
    assert first == (
        f"{SKILL}: hand-written 2 (easy 0, medium 1, hard 1), templates 0, sheet no; "
        "gap: 3 items and 2 templates (or 8 items alone), sheet"
    )


def test_a_level_under_a_fifth_is_noted_and_is_not_a_gap(tree: Tree) -> None:
    levels = ["medium"] * 6 + ["hard"]
    tree.items(SKILL, [make_item(SKILL, n, difficulty=level) for n, level in enumerate(levels, 1)])
    printed = lines(tree, SKILL)
    assert printed[1] == "    under 20% of the hand-written items: easy 0 of 7, hard 1 of 7"
    assert "easy" not in printed[0].split("gap: ")[1]


def test_targets_differ_by_program(tree: Tree) -> None:
    text = "\n".join(lines(tree, "cy-1-1", "bc-u3-chain", "sat-rw-c-01", "sat-rw-i-01"))
    assert "cy-1-1: hand-written 0" in text and "gap: 14 items, sheet" in text
    assert "gap: 3 items and 1 template (or 11 items alone), sheet" in text
    assert text.count("gap: 60 items, sheet") == 2  # Words in Context too


def test_templates_satisfy_their_share(tree: Tree, monkeypatch: pytest.MonkeyPatch) -> None:
    def variants(skill: str, only: object = None) -> list[dict]:
        return [
            {"id": f"{skill}-t{key}{level[0]}-001", "difficulty": level, "rev": 1}
            for key in (1, 2)
            for level in ("easy", "medium")
            if skill == SKILL
        ]

    monkeypatch.setattr(templates, "variants", variants)
    tree.items(SKILL, [make_item(SKILL, number) for number in range(1, 6)])
    assert lines(tree, SKILL)[0].endswith("templates 2, sheet no; gap: sheet")


def test_reading_and_writing_shows_its_balance(tree: Tree) -> None:
    skill = "sat-rw-i-01"
    tree.items(skill, [make_item(skill), make_item(skill, 2, difficulty="easy")])
    assert lines(tree, skill)[1] == (
        "    easy 50%, medium 50%, hard 0%; key is the longest option in 0%; "
        "key positions a 2 b 0 c 0 d 0"
    )


def test_require_full_fails_on_a_gap(
    tree: Tree, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tree.root)
    assert cli.main(["coverage", SKILL]) == 0
    assert cli.main(["coverage", SKILL, "--require-full"]) == 1
    assert "1 skills are below their targets" in capsys.readouterr().err
