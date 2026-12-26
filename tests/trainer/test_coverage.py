"""Counts and gaps against the targets."""

from __future__ import annotations

import json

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
        "gap: 28 items and 2 templates (or 58 items alone), sheet"
    )


def test_a_level_under_a_fifth_is_noted_and_is_not_a_gap(tree: Tree) -> None:
    levels = ["medium"] * 6 + ["hard"]
    tree.items(SKILL, [make_item(SKILL, n, difficulty=level) for n, level in enumerate(levels, 1)])
    printed = lines(tree, SKILL)
    assert printed[1] == "    under 20% of the hand-written items: easy 0 of 7, hard 1 of 7"
    assert "easy" not in printed[0].split("gap: ")[1]


def test_targets_differ_by_program(tree: Tree) -> None:
    text = "\n".join(lines(tree, "cy-1-1", "bc-u3-chain", "sat-rw-c-01", "sat-rw-i-01"))
    assert "cy-1-1: hand-written 0" in text and "gap: 48 items, sheet" in text
    assert "gap: 15 items and 1 template (or 40 items alone), sheet" in text
    assert "sat-rw-c-01: hand-written 0" in text and "gap: 150 items, sheet" in text
    assert "sat-rw-i-01: hand-written 0" in text and "gap: 120 items, sheet" in text


def test_templates_satisfy_their_share(tree: Tree, monkeypatch: pytest.MonkeyPatch) -> None:
    def variants(skill: str, only: object = None) -> list[dict]:
        return [
            {"id": f"{skill}-t{key}{level[0]}-001", "difficulty": level, "rev": 1}
            for key in (1, 2)
            for level in ("easy", "medium")
            if skill == SKILL
        ]

    monkeypatch.setattr(templates, "variants", variants)
    tree.items(SKILL, [make_item(SKILL, number) for number in range(1, 31)])
    assert lines(tree, SKILL)[0].endswith("templates 2, sheet no; gap: sheet")


def test_reading_and_writing_shows_its_balance(tree: Tree) -> None:
    skill = "sat-rw-i-01"
    tree.items(skill, [make_item(skill), make_item(skill, 2, difficulty="easy")])
    assert lines(tree, skill)[1] == (
        "    easy 50%, medium 50%, hard 0%; key is the longest option in 0%; "
        "key positions a 2 b 0 c 0 d 0"
    )


def test_a_sheet_needs_worked_examples_at_each_level(tree: Tree) -> None:
    def gap(worked: int, more: list[str]) -> str:
        sheet = {"worked": [{}] * worked, "more": [{"level": level} for level in more]}
        tree.write(SKILL, "sheet.yaml", sheet if more else {"worked": sheet["worked"]})
        return lines(tree, SKILL)[0].split("sheet ")[1]

    asks = "28 items and 2 templates (or 58 items alone)"
    tree.items(SKILL, [make_item(SKILL), make_item(SKILL, 2)])
    levels = "(1 easy, 1 medium, 2 hard"
    assert gap(2, []) == f"yes, worked examples 2; gap: {asks}, worked examples {levels})"
    assert gap(1, []).endswith(f"{levels}, 1 of any level)")
    assert gap(2, ["easy", "easy", "hard"]).endswith("worked examples (1 medium, 1 hard)")
    assert gap(1, ["easy", "medium", "hard", "hard"]).endswith("worked examples (1 of any level)")
    full = gap(2, ["easy", "medium", "hard", "hard"])
    assert full == f"yes, worked examples 6; gap: {asks}"


def test_a_skill_at_the_first_target_can_be_released_and_is_still_short(
    tree: Tree, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tree.root)
    for skill, count in (("cy-1-1", 14), (SKILL, 10), ("bc-u3-chain", 11), ("sat-rw-c-01", 60)):
        tree.write(skill, "sheet.yaml", {"worked": [{}]})
        tree.items(skill, [make_item(skill, number) for number in range(1, count)])
        assert cli.main(["coverage", skill, "--require-release"]) == 1
        lacks = capsys.readouterr().err
        assert f"{skill}: a release still needs " in lacks and "1 items" in lacks
        tree.items(skill, [make_item(skill, number) for number in range(1, count + 1)])
        assert cli.main(["coverage", skill, "--require-release"]) == 0
        assert "0 of 1 skills are at their targets" in capsys.readouterr().out
        assert cli.main(["coverage", skill, "--require-full"]) == 1
        (tree.directory(skill) / "sheet.yaml").unlink()
        capsys.readouterr()
        assert cli.main(["coverage", skill, "--require-release"]) == 1
        assert f"{skill}: a release still needs sheet" in capsys.readouterr().err


def test_require_full_fails_on_a_gap(
    tree: Tree, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tree.root)
    assert cli.main(["coverage", SKILL]) == 0
    assert cli.main(["coverage", SKILL, "--require-full"]) == 1
    assert "1 skills are below their targets" in capsys.readouterr().err


def test_withdrawn_questions_are_not_counted(tree: Tree, monkeypatch: pytest.MonkeyPatch) -> None:
    def variants(skill: str, only: object = None) -> list[dict]:
        return [
            {"id": f"{skill}-t{key}{level[0]}-001", "difficulty": level, "rev": 1}
            for key in (1, 2)
            for level in ("easy", "medium")
            if skill == SKILL
        ]

    monkeypatch.setattr(templates, "variants", variants)
    tree.items(SKILL, [make_item(SKILL, number) for number in range(1, 31)])
    gone = [f"{SKILL}-s01", f"{SKILL}-t2e-001", f"{SKILL}-t2m-001"]
    rows = [{"id": ident, "revs": "all", "reason": "mock", "void": False} for ident in gone]
    (tree.root / "trainer/withdrawn.yaml").write_text(json.dumps({"withdrawn": rows}))
    assert lines(tree, SKILL)[0] == (
        f"{SKILL}: hand-written 29 (easy 0, medium 29, hard 0), templates 1, sheet no; "
        "gap: 1 items and 1 template (or 31 items alone), sheet"
    )
