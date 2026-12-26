"""Blind solves and rulings."""

from __future__ import annotations

import json
from typing import Any

import pytest
import yaml
from apcy.trainer import cli, review, templates
from apcy.trainer.load import Report, load
from conftest import ROOT, Tree, make_item, paragraph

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
    unsolved = "no blind solve of the current question and key (s01 s02)"
    assert any(unsolved in problem for problem in tree.problems(SKILL))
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
    assert any("other than the author's (s01 s02)" in p for p in tree.problems(SKILL))


def test_a_disagreement_needs_a_ruling_from_a_third_model(tree: Tree) -> None:
    setup(tree)
    assert tree.solve(SKILL, answer=None, note="Nothing fits.") == []
    assert [row["agrees"] for row in reviews(tree)] == [False, False]
    assert sum("there is no ruling" in p for p in tree.problems(SKILL)) == 2
    rule(tree, by="opus-4", verdict="keep", why="Solvable.")
    assert any("must come from a third model line" in p for p in tree.problems(SKILL))
    rule(tree, by="fable-5.2", verdict="fix", why="Reword it.")
    unchanged = "ruled fix, and the question and key are unchanged"
    assert any(unchanged in problem for problem in tree.problems(SKILL))
    rule(tree, by="fable-5.2", verdict="keep", why="The stem states what is needed.")
    assert tree.problems(SKILL) == []
    # The line that now owns the item cannot rule on it either.
    tree.items(SKILL, [make_item(SKILL, origin={"kind": "authored", "author": "fable-5.2"})])
    assert any("must come from a third model line" in p for p in tree.problems(SKILL))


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


def answers(tree: Tree, *entries: dict[str, Any], solver: str = "opus-5.5") -> list[str]:
    path = tree.root / "answers.yaml"
    document = {"schema_version": 1, "skill": SKILL, "solver": solver, "answers": list(entries)}
    path.write_text(yaml.safe_dump(document, allow_unicode=True), encoding="utf-8")
    bank, _ = load(tree.root)
    return review.record_solve(bank, path).problems


def sheet(tree: Tree) -> dict[str, dict[str, Any]]:
    bank, _ = load(tree.root)
    return {e["item"]: e for e in yaml.safe_load(review.solve_sheet(bank.skills[SKILL]))["items"]}


def letter(tree: Tree, option: str, number: int = 1) -> str:
    """The letter the sheet shows for an option id."""
    bank, _ = load(tree.root)
    item = bank.skills[SKILL].items[number - 1]
    return "ABCD"[review.shown_order(item.data).index(option)]


@pytest.mark.parametrize(
    ("name", "line"),
    [
        ("sonnet-5.5", "sonnet"),
        ("claude-sonnet-5-6", "sonnet"),
        ("Claude Code (Sonnet 5.6)", "sonnet"),
        ("Claude Opus 5.6", "opus"),
        ("gpt-6.3-astra", "astra"),
        ("GPT-6.3", None),
        ("Claude Code", None),
        ("sonnet checked by opus", None),
    ],
)
def test_a_name_shows_exactly_one_model_line(name: str, line: str | None) -> None:
    assert review.model_line(name) == line


def test_a_solver_that_names_no_line_or_the_authors_is_refused(tree: Tree) -> None:
    setup(tree)
    assert any("shares the author's" in p for p in tree.solve(SKILL, "Claude Code (Sonnet 5.6)"))
    assert any("must name exactly one of sonnet" in p for p in tree.solve(SKILL, "GPT-6.3"))
    assert not (tree.directory(SKILL) / "review.yaml").exists()
    item = make_item(SKILL, origin={"kind": "authored", "author": "GPT-6.3"})
    tree.items(SKILL, [item])
    assert any("origin.author 'GPT-6.3' must name exactly" in p for p in tree.problems(SKILL))


def test_a_row_is_never_replaced(tree: Tree) -> None:
    setup(tree)
    entry = {"item": f"{SKILL}-s01", "hash": sheet(tree)[f"{SKILL}-s01"]["hash"]}
    wrong = {**entry, "answer": letter(tree, "b"), "note": "The second entry."}
    assert answers(tree, wrong) == []
    rule(tree, by="fable-5.2", verdict="keep", why="The stem is clear.")
    before = (tree.directory(SKILL) / "review.yaml").read_text()
    assert answers(tree, wrong) == []  # the same answer again adds nothing
    assert answers(tree, {**wrong, "note": "Put another way."}) == []
    refused = answers(tree, {**entry, "answer": letter(tree, "a")}, solver="claude-opus-5-5")
    assert any("a row is never replaced" in p for p in refused)
    assert (tree.directory(SKILL) / "review.yaml").read_text() == before


def test_typed_forms_and_a_bad_hash_costs_only_its_own_answer(tree: Tree) -> None:
    negative = numeric_item()
    negative["answer"].update(accept=["-1/3"], near=[])
    tree.items(SKILL, [make_item(SKILL), negative])
    assert tree.lock(SKILL) == []
    shown = sheet(tree)
    assert {len(entry["hash"]) for entry in shown.values()} == {12}
    first, second = shown[f"{SKILL}-s01"], shown[f"{SKILL}-s02"]
    typed = {"item": second["item"], "hash": second["hash"], "answer": "\u22121/3"}
    refused = answers(tree, {"item": first["item"], "hash": "000000000000", "answer": "a"}, typed)
    assert len(refused) == 1 and f"{SKILL}-s01: hash '000000000000' is not" in refused[0]
    assert [(row["item"], row["given"], row["agrees"]) for row in reviews(tree)] == [
        (f"{SKILL}-s02", "-1/3", True)
    ]
    lower = letter(tree, "a").lower()
    assert answers(tree, {"item": first["item"], "hash": first["hash"], "answer": lower}) == []
    assert tree.problems(SKILL) == []


def test_correcting_feedback_costs_no_new_solve_and_a_new_key_does(tree: Tree) -> None:
    setup(tree)
    assert tree.solve(SKILL) == []
    item = make_item(SKILL, rev=2, explanation=paragraph("Reworded."))
    item["answer"]["options"][1]["feedback"] = "Compare the whole entry."
    tree.items(SKILL, [item, numeric_item()])
    assert tree.lock(SKILL) == []
    assert tree.problems(SKILL) == []

    before = sheet_hash_of(tree)
    item["rev"] = 3
    for option in item["answer"]["options"]:
        option["correct"] = option["id"] == "b"
    tree.items(SKILL, [item, numeric_item()])
    assert tree.lock(SKILL) == []
    assert any("question and key (s01)" in p for p in tree.problems(SKILL))
    assert sheet_hash_of(tree) == before, "the sheet's hash does not tell the key"


def sheet_hash_of(tree: Tree) -> str:
    bank, _ = load(tree.root)
    return review.sheet_hash(bank.skills[SKILL].items[0].data)


def test_an_answer_to_a_question_that_has_changed_is_refused(tree: Tree) -> None:
    setup(tree)
    old = sheet(tree)[f"{SKILL}-s01"]["hash"]
    changed = make_item(SKILL, stem=paragraph("Which row of the ledger is filled in?"))
    tree.items(SKILL, [changed, numeric_item()])
    refused = answers(tree, {"item": f"{SKILL}-s01", "hash": old, "answer": "A"})
    assert any("is not this question's" in p for p in refused)


def test_a_review_problem_points_into_review_yaml(tree: Tree) -> None:
    setup(tree)
    assert tree.solve(SKILL, answer=None, note="Nothing fits.") == []
    text = (tree.directory(SKILL) / "review.yaml").read_text().splitlines()
    wanted = [n for n, line in enumerate(text, 1) if "item: " in line]
    found = [p for p in tree.problems(SKILL) if "there is no ruling" in p]
    assert [int(p.split("review.yaml:")[1].split(":")[0]) for p in found] == wanted


def test_an_item_with_three_options_gets_a_message_and_no_sheet(
    tree: Tree, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    item = make_item(SKILL)
    del item["answer"]["options"][3]
    tree.items(SKILL, [item])
    monkeypatch.chdir(tree.root)
    assert cli.main(["solve-sheet", SKILL]) == 1
    assert "no solve sheet: fix the" in capsys.readouterr().err
    entry = {"item": f"{SKILL}-s01", "hash": "0" * 12, "answer": "A"}
    assert answers(tree, entry)


READING = "sat-rw-e-01"
TABLE = ROOT / "trainer/question-lines.yaml"
OLD_LEAD = "While researching a topic, a student has taken these notes:"
NEW_LEAD = "A student has made these notes for a piece of writing:"
OLD_ASK = (
    "The student wants to compare two ledgers. Which choice most effectively uses information "
    "from the notes to accomplish this goal?"
)
NEW_ASK = (
    "The student wants to compare two ledgers. Which version best draws on the notes to achieve "
    "this goal?"
)


def noted(lead: str, ask: str, **changes: Any) -> dict[str, Any]:
    passage = [*paragraph(lead), *paragraph("• The older ledger lists each sale by date.")]
    return make_item(READING, passage=passage, stem=paragraph(ask), **changes)


def solved_in_the_old_words(tree: Tree, table: str | None = None) -> None:
    tree.items(READING, [noted(OLD_LEAD, OLD_ASK)])
    assert tree.lock(READING) == []
    assert tree.solve(READING) == []
    (tree.root / "trainer/question-lines.yaml").write_text(
        TABLE.read_text(encoding="utf-8") if table is None else table, encoding="utf-8"
    )


def unsolved(tree: Tree) -> bool:
    bank, _ = load(tree.root)
    report = Report()
    review.check_review(bank.skills[READING], report)
    return any("no blind solve" in problem for problem in report.problems)


def test_a_solve_carries_over_to_the_new_lines(tree: Tree) -> None:
    solved_in_the_old_words(tree)
    tree.items(READING, [noted(NEW_LEAD, NEW_ASK, rev=2)])
    assert not unsolved(tree)
    assert tree.lock(READING) == []
    assert tree.problems(READING) == []
    bank, _ = load(tree.root)
    assert yaml.safe_load(review.solve_sheet(bank.skills[READING]))["items"] == []
    (tree.root / "trainer/question-lines.yaml").unlink()
    assert unsolved(tree)


@pytest.mark.parametrize("changed", ["passage", "option", "key", "goal", "word"])
def test_a_solve_does_not_carry_over_when_anything_else_changed(tree: Tree, changed: str) -> None:
    solved_in_the_old_words(tree)
    ask = {
        "goal": NEW_ASK.replace("two ledgers", "two pages"),
        "word": NEW_ASK.replace("best draws", "best builds"),
    }.get(changed, NEW_ASK)
    item = noted(NEW_LEAD, ask, rev=2)
    if changed == "passage":
        item["passage"][1]["text"] += " The newer one does not."
    options = item["answer"]["options"]
    if changed == "option":
        options[1]["content"] = paragraph("Another entry.")
    if changed == "key":
        options[0]["correct"], options[1]["correct"] = False, True
    tree.items(READING, [item])
    assert unsolved(tree)


def test_the_table_is_only_for_the_program_it_names(tree: Tree) -> None:
    table = TABLE.read_text(encoding="utf-8").replace("program: sat-rw", "program: sat-math")
    solved_in_the_old_words(tree, table)
    tree.items(READING, [noted(NEW_LEAD, NEW_ASK, rev=2)])
    assert unsolved(tree)


@pytest.mark.parametrize(
    "rows",
    [
        [("Does {x} show {y}?", "Is {y} shown by {x}?")],
        [("Does {x} hold?", "Does it hold?")],
    ],
)
def test_a_table_that_could_be_read_two_ways_is_refused(
    tree: Tree, rows: list[tuple[str, str]]
) -> None:
    table = {
        "schema_version": 1,
        "program": "sat-rw",
        "stem": [{"old": old, "new": new} for old, new in rows],
        "notes_lead": [{"old": OLD_LEAD, "new": NEW_LEAD}],
    }
    solved_in_the_old_words(tree, yaml.safe_dump(table))
    tree.items(READING, [noted(NEW_LEAD, OLD_ASK, rev=2)])
    bank, _ = load(tree.root)
    report = Report()
    review.check_review(bank.skills[READING], report)
    assert report.problems[0].startswith("trainer/question-lines.yaml: ")
    assert unsolved(tree), "a refused table carries nothing over"


def test_listed_words_may_not_begin_one_another(tree: Tree) -> None:
    path = tree.root / "lines.yaml"
    row = {"old": "Read {x} {y}?", "new": "See {x} {y}?", "words": {"x": ["a", "a b"]}}
    table = {"schema_version": 1, "program": "sat-rw", "stem": [row], "notes_lead": []}
    path.write_text(yaml.safe_dump(table), encoding="utf-8")
    with pytest.raises(ValueError, match="begins or ends another"):
        review.read_lines(path)


def test_a_withdrawn_variant_is_not_asked_and_the_next_one_stands_in(
    tree: Tree, monkeypatch: pytest.MonkeyPatch
) -> None:
    def variants(skill: str, only: object = None) -> list[dict]:
        stem = paragraph("What is the value of x?")
        return [
            {"id": f"{skill}-t1m-{number:03d}", "rev": 1, "difficulty": "medium", "stem": stem}
            for number in (1, 2, 3)
            if skill == SKILL
        ]

    def sample() -> list[str]:
        bank, _ = load(tree.root)
        return [item.id for item in review.chosen_variants(bank.skills[SKILL])]

    def withdraw(*ids: str) -> None:
        rows = [{"id": ident, "revs": "all", "reason": "mock", "void": False} for ident in ids]
        (tree.root / "trainer/withdrawn.yaml").write_text(json.dumps({"withdrawn": rows}))

    monkeypatch.setattr(templates, "variants", variants)
    tree.items(SKILL, [make_item(SKILL)])
    (first,) = sample()
    withdraw(first)
    (second,) = sample()
    assert second != first
    withdraw(first, second)
    assert sample() not in ([first], [second])
    withdraw(*(f"{SKILL}-t1m-{number:03d}" for number in (1, 2, 3)))
    assert sample() == []
