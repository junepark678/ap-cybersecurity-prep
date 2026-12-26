"""Seeded faults, the sheet and balance rules, and the near-duplicate rule."""

from __future__ import annotations

import copy
import hashlib
import re
import sys
from collections.abc import Callable, Iterator
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from apcy import bc_figures
from apcy.content_lint import check_registry, safety
from apcy.dupes import trainer as similar
from apcy.trainer import template, templates
from apcy.trainer.check import _shape, check
from apcy.trainer.load import Report
from apcy.yamlio import load_yaml
from conftest import ROOT, Tree, make_item, paragraph, words

SAT = "sat-m-a-01"
SVG = (
    b'<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10" viewBox="0 0 10 10">'
    b'<path d="M0 0L9 9"/></svg>'
)


def two_correct(item: dict) -> None:
    item["answer"]["options"][1]["correct"] = True


def letter_feedback(item: dict) -> None:
    item["answer"]["options"][1]["feedback"] = "Option A is the one that fits."


def missing_feedback(item: dict) -> None:
    del item["answer"]["options"][2]["feedback"]


def bad_tex(item: dict) -> None:
    item["stem"] = paragraph(r"Simplify \(\href{x}{y}\) for this ledger.")


def real_domain(item: dict) -> None:
    item["stem"] = paragraph("A clerk opens https://portal.google.com/ledger. What follows?")


def foreign_id(item: dict) -> None:
    item["id"] = "sat-m-a-02-s01"


def unknown_trap(item: dict) -> None:
    item["answer"]["options"][1]["trap"] = "no-such-trap"


def all_of_the_above(item: dict) -> None:
    item["answer"]["options"][3]["content"] = paragraph("All of the above")


@pytest.mark.parametrize(
    ("fault", "expected"),
    [
        (two_correct, "exactly one option must be correct"),
        (letter_feedback, "option"),
        (missing_feedback, "'feedback' is a required property"),
        (bad_tex, "TeX outside the subset"),
        (real_domain, "domain is outside reserved domains"),
        (foreign_id, f"an id in {SAT} looks like"),
        (unknown_trap, "is not on this skill's sheet"),
        (all_of_the_above, "above"),
    ],
)
def test_a_seeded_fault_is_reported_with_its_file_and_item(
    tree: Tree, fault: Callable[[dict], None], expected: str
) -> None:
    item = make_item(SAT)
    tree.items(SAT, [item, make_item(SAT, 2)])
    tree.finish(SAT)
    assert tree.problems(SAT) == []
    fault(item)
    tree.items(SAT, [item, make_item(SAT, 2)])
    found = [line for line in tree.problems(SAT) if expected in line]
    assert found, tree.problems(SAT)
    assert any("items.yaml" in line and item["id"] in line for line in found), found


def test_every_problem_is_listed_at_once(tree: Tree) -> None:
    first, second = make_item(SAT), make_item(SAT, 2)
    two_correct(first)
    letter_feedback(second)
    tree.items(SAT, [first, second])
    text = "\n".join(tree.problems(SAT))
    assert f"{SAT}-s01" in text and f"{SAT}-s02" in text
    assert "not in lock.json" not in text and "entries are missing" in text
    assert "no blind solve" in text


def test_unknown_skill_and_learning_objective(tree: Tree) -> None:
    tree.items("sat-m-a-99", [make_item("sat-m-a-99")])
    item = make_item("cy-1-1")
    item["tags"] = {"lo": ["9.9.Z"], "code": "4.A"}
    tree.items("cy-1-1", [item])
    text = "\n".join(tree.problems())
    assert "trainer/content/sat-math/sat-m-a-99: unknown skill" in text
    assert "cy-1-1-s01: tags.lo: unknown learning objective '9.9.Z'" in text
    assert "not an assessed skill code" in text


HONEST = (
    "The orchard sent its apple harvest down a tributary of the Amazon.",
    "Priests at the oracle wore a chevron pattern, the colour of a Bing cherry.",
    "NASA named the probe after Clara, Lucia and Vera.",
    "Gardeners grow Aloe vera near the door.",
)


def test_honest_prose_passes_in_reading_and_math(
    tree: Tree, capsys: pytest.CaptureFixture[str]
) -> None:
    skill = "sat-rw-i-01"
    items = [make_item(skill, n, passage=paragraph(text)) for n, text in enumerate(HONEST, 1)]
    tree.items(skill, items)
    tree.finish(skill)
    assert tree.problems(skill) == []
    assert safety(tree.root) == 0 and check_registry(tree.root) == 0, capsys.readouterr().err


@pytest.mark.parametrize(
    ("skill", "text", "word"),
    [
        ("sat-rw-i-01", "A clerk at Google wrote the note.", "Google"),
        ("sat-rw-i-01", "The files sit on Amazon Web Services.", "Amazon Web Services"),
        ("sat-rw-i-01", "Read more at apple.com today.", "apple.com"),
        ("sat-rw-i-01", "Then Tomas Bell closed the gate.", "Tomas Bell"),
        ("cy-1-1", "An apple harvest was logged.", "apple"),
        ("cy-1-1", "Clara opened the message.", "Clara"),
    ],
)
def test_real_companies_full_names_and_cyber_text_are_still_held(
    tree: Tree, capsys: pytest.CaptureFixture[str], skill: str, text: str, word: str
) -> None:
    tree.items(skill, [make_item(skill, stem=paragraph(text))])
    tree.finish(skill)
    assert any(word in line for line in tree.problems(skill))
    failed = safety(tree.root) + check_registry(tree.root)
    assert failed and word in capsys.readouterr().err


def test_a_unit_may_show_common_accounts_logs_and_look_alike_domains(
    tree: Tree, capsys: pytest.CaptureFixture[str]
) -> None:
    lines = [
        {"type": "paragraph", "text": "The message links to rnossgate.test, not mossgate.test."},
        {
            "type": "code",
            "text": "user=root file=access.log\nuser=admin file=auth.log\n"
            "mail from prize-claim.example",
        },
    ]
    tree.items("cy-1-1", [make_item("cy-1-1", stem=lines)])
    tree.finish("cy-1-1")
    assert tree.problems("cy-1-1") == []
    assert safety(tree.root) == 0 and check_registry(tree.root) == 0, capsys.readouterr().err


def test_the_mock_cache_depends_on_the_whole_comparison(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "trainer.py").write_text("measure = 1")
    (tmp_path / "minhash.py").write_text("SHINGLE_WORDS = 5")
    monkeypatch.setattr(similar, "__file__", str(tmp_path / "trainer.py"))
    before = similar._cache_key(tmp_path, tmp_path / "registry.yaml")
    (tmp_path / "minhash.py").write_text("SHINGLE_WORDS = 4")
    assert similar._cache_key(tmp_path, tmp_path / "registry.yaml") != before


def test_a_check_of_one_skill_prints_only_what_concerns_it(tree: Tree) -> None:
    tree.items("cy-1-1", [make_item("cy-1-1")])
    tree.items("cy-1-2", [])
    (tree.directory("cy-1-2") / "items.yaml").write_text("items: [")
    tree.template("cy/broken.py", 'SKILL = "cy-1-3"\nraise RuntimeError("broken")\n')
    _, report = check(tree.root, ["cy-1-1"])
    assert not [line for line in report.problems if "cy-1-2" in line or "broken" in line]
    note = "1 problem in other skills not shown; `uv run apcy trainer check` lists them"
    assert note in report.warnings
    for targets in (["cy-1-3"], None):
        _, report = check(tree.root, targets)
        assert any("broken" in line for line in report.problems), report.problems


def numeric(accept: str, **changes: Any) -> dict[str, Any]:
    answer = {"kind": "numeric", "accept": [accept], "tolerance": None, "entry": "plain"}
    return {**answer, "unit": None, "near": [], **changes}


@pytest.mark.parametrize(
    ("answer", "message"),
    [
        (numeric("3", entry="sat", tolerance="0.001"), "SAT entry rules ignore a tolerance"),
        (numeric("1/3"), "1/3 has no exact decimal form"),
        (numeric("8/3", tolerance="0"), "8/3 has no exact decimal form"),
        (numeric("2/3", tolerance="0.0001"), "give a tolerance of at least 0.001"),
        (numeric("1/3", tolerance="0.001"), None),
        (numeric("3/8"), None),
        (numeric("1/3", entry="sat"), None),
    ],
)
def test_a_numeric_key_must_be_typeable(tree: Tree, answer: dict, message: str | None) -> None:
    tree.items(SAT, [make_item(SAT, answer=answer)])
    tree.finish(SAT)
    problems = tree.problems(SAT)
    assert any(message in p for p in problems) if message else problems == []


@pytest.mark.parametrize(
    ("solved", "key", "passes"),
    [
        (0.7999999999785955, "4/5", True),
        (1e-12, "0", True),
        (0.799999, "4/5", False),
        (Fraction(7999999999785955, 10**16), "4/5", False),
        ("0.7999999999785955", "4/5", False),
    ],
)
def test_a_machine_check_may_round_only_in_floats(
    tree: Tree, monkeypatch: pytest.MonkeyPatch, solved: object, key: str, passes: bool
) -> None:
    module = SimpleNamespace(CHECKS={"s01": lambda question: solved})
    monkeypatch.setitem(sys.modules, "apcy.trainer.templates.probe", module)
    check_field = {"kind": "machine", "hook": "probe:s01"}
    tree.items(SAT, [make_item(SAT, answer=numeric(key), check=check_field)])
    tree.finish(SAT)
    problems = tree.problems(SAT)
    assert problems == [] if passes else any("machine check 'probe:s01'" in p for p in problems)


def figure(**changes: Any) -> dict[str, Any]:
    block = {
        "type": "figure",
        "src": "figures/line.svg",
        "sha256": hashlib.sha256(SVG).hexdigest(),
        "alt": "A rising line.",
        "long_description": "A line rises from the lower left corner to the upper right corner.",
    }
    return {**block, **changes}


def test_a_figure_needs_its_file_digest_and_long_description(tree: Tree) -> None:
    item = make_item(SAT, passage=[figure()])
    tree.items(SAT, [item])
    (tree.directory(SAT) / "figures").mkdir()
    (tree.directory(SAT) / "figures/line.svg").write_bytes(SVG)
    tree.finish(SAT)
    assert tree.problems(SAT) == []
    del item["passage"][0]["long_description"]
    tree.items(SAT, [item])
    assert any(
        f"{SAT}-s01" in line and "'long_description' is a required property" in line
        for line in tree.problems(SAT)
    )
    item["passage"] = [figure(sha256="0" * 64)]
    tree.items(SAT, [item])
    assert any("is not the digest of" in line for line in tree.problems(SAT))


def test_a_description_may_not_call_a_curve_by_its_id(tree: Tree) -> None:
    curves = [
        {"id": "f", "expr": "x", "domain": [0, 4]},
        {"id": "lower", "expr": "x-2", "domain": [0, 4]},
    ]
    spec = {
        "schema_version": 1,
        "id": "graph",
        "kind": "function-graph",
        "title": "Two lines",
        "window": {"x": [0, 4], "y": [-3, 5]},
        "grid": {"step": 1},
        "curves": curves,
    }
    directory = tree.directory(SAT) / "figures"

    def found(**written: str) -> list[str]:
        svg = bc_figures.render(spec).encode()
        block = figure(
            src="figures/graph.svg",
            sha256=hashlib.sha256(svg).hexdigest(),
            alt=bc_figures.describe_alt(spec),
            long_description=bc_figures.describe_long(spec),
        )
        tree.items(SAT, [make_item(SAT, passage=[{**block, **written}])])
        directory.mkdir(exist_ok=True)
        (directory / "graph.svg").write_bytes(svg)
        tree.write(SAT, "figures/graph.yaml", spec)
        return [line for line in tree.problems(SAT) if "calls a curve" in line]

    lines = found()
    assert len(lines) == 2 and all("'lower'" in line for line in lines)  # `f` is a name
    assert found(alt="Two rising lines.", long_description="One line lies above the other.") == []
    curves[1]["label"] = {"text": "lower line", "x": 3, "y": 0}
    assert found() == []


def test_a_cyber_figure_needs_alt_text_and_no_long_description(tree: Tree) -> None:
    block = figure()
    del block["long_description"]
    item = make_item("cy-1-1", passage=[block])
    tree.items("cy-1-1", [item])
    (tree.directory("cy-1-1") / "figures").mkdir()
    (tree.directory("cy-1-1") / "figures/line.svg").write_bytes(SVG)
    tree.finish("cy-1-1")
    assert tree.problems("cy-1-1") == []
    block["alt"] = ""
    tree.items("cy-1-1", [item])
    assert any("cy-1-1-s01: passage[0].alt" in line for line in tree.problems("cy-1-1"))


def test_a_redrawn_cyber_figure_loses_its_lock_and_blind_solve(tree: Tree) -> None:
    block = figure()
    del block["long_description"]
    item = make_item("cy-1-1", passage=[block])
    tree.items("cy-1-1", [item])
    (tree.directory("cy-1-1") / "figures").mkdir()
    drawing = tree.directory("cy-1-1") / "figures/line.svg"
    drawing.write_bytes(SVG)
    tree.finish("cy-1-1")
    redrawn = SVG.replace(b"10", b"11")
    assert redrawn != SVG
    drawing.write_bytes(redrawn)
    assert any("is not the digest of" in line for line in tree.problems("cy-1-1"))
    block["sha256"] = hashlib.sha256(redrawn).hexdigest()
    tree.items("cy-1-1", [item])
    problems = tree.problems("cy-1-1")
    assert any("no blind solve" in line for line in problems)
    assert any("explanation changed; raise rev above 1" in line for line in problems)
    del block["sha256"]
    tree.items("cy-1-1", [item])
    assert any("'sha256' is a required property" in line for line in tree.problems("cy-1-1"))


@pytest.mark.parametrize(
    "sentence",
    [
        "The answer is B.",
        "The correct answer is C, since it keeps the verb.",
        "Answer: C",
        "The key is B.",
        "B is the answer.",
        "A and C both leave a splice.",
        "(b) drops the comma.",
        "Unlike A, this keeps the verb.",
        "The second option runs the clauses together.",
        "The answer is A.",
        "The key is option (d).",
        "Both B and D add a comma.",
        "B is wrong because it drops the subject.",
        "Choice B repeats the noun.",
    ],
)
def test_a_reference_to_an_option_fails(tree: Tree, sentence: str) -> None:
    item = make_item(SAT)
    item["answer"]["options"][1]["feedback"] = sentence
    tree.items(SAT, [item])
    tree.finish(SAT)
    # The schema names the plainest forms itself, so either message will do.
    assert any(
        f"{SAT}-s01: answer.options[1].feedback:" in p and "option" in p and "letter" in p
        for p in tree.problems(SAT)
    )


@pytest.mark.parametrize(
    "sentence",
    [
        "B drops the comma.",
        "Only B keeps the parallel form.",
        "Eliminate D.",
        "The answer must be B.",
        "The correct choice, B, keeps the verb.",
        "(a) drops the comma.",
        "The first choice keeps the verb.",
    ],
)
@pytest.mark.parametrize("field", ["answer.options[1].feedback", "explanation[0].text"])
def test_a_lone_capital_names_an_option(tree: Tree, field: str, sentence: str) -> None:
    item = make_item(SAT)
    if field.startswith("explanation"):
        item["explanation"] = paragraph(sentence)
    else:
        item["answer"]["options"][1]["feedback"] = sentence
    tree.items(SAT, [item])
    assert any(f"{SAT}-s01: {field}:" in p and "by letter" in p for p in tree.problems(SAT))


@pytest.mark.parametrize(
    "sentence",
    [
        "P(A) counts everyone surveyed.",
        "A comma is needed here.",
        "The key is a comma after the clause.",
        "The answer is A = 12 square units.",
        "The clerk has the option a manager gave them.",
        "Choose the answer a reader would expect.",
        "Her first choice was biology.",
        "That was the writer's last choice.",
        "It is the first choice of most readers.",
        "Use two facts: (a) the slope is 2 and (b) the line passes through zero.",
        "Two facts help. (a) The slope is 2. (b) The line is straight.",
        "The water was 20 °C in Washington, D.C. that day.",
        r"Add \(B + C\) first, so that C = 2 and f(B) agree.",
    ],
)
def test_ordinary_sentences_are_not_letter_references(tree: Tree, sentence: str) -> None:
    tree.items(SAT, [make_item(SAT, explanation=paragraph(sentence))])
    assert not any("by letter" in line for line in tree.problems(SAT))


@pytest.mark.parametrize(
    ("stem", "sentence"),
    [
        ("Events A and B are independent.", "A and B are independent, so multiply."),
        (r"The events \(A\) and \(B\) are independent.", "A and B are independent, so multiply."),
        ("For which p does the series D converge?", "D is correct only if the series converges."),
        ("The team has a Plan B.", "Plan B is the best option."),
        ("The study gave Vitamin D to half of them.", "Vitamin D is the key."),
        ("The set A and the point B lie on one line.", "Point B is where the line crosses."),
        ("The label lists vitamin C.", "Vitamin C is listed, and the rest is not."),
    ],
)
def test_a_letter_the_question_uses_is_free(tree: Tree, stem: str, sentence: str) -> None:
    item = make_item(SAT, stem=paragraph(stem), explanation=paragraph(sentence))
    item["answer"]["options"][1]["feedback"] = sentence
    tree.items(SAT, [item])
    assert not any("by letter" in line for line in tree.problems(SAT))


def test_the_constant_c_of_an_antiderivative_is_not_an_option(tree: Tree) -> None:
    skill = "bc-u1-ivt"
    item = make_item(skill, explanation=paragraph("The constant C vanishes on differentiating."))
    for option, power in zip(item["answer"]["options"], (2, 3, 4, 5), strict=True):
        option["content"] = paragraph(rf"\(x^{power} + C\)")
    item["answer"]["options"][1]["feedback"] = "Keep C, and check the exponent."
    tree.items(skill, [item])
    assert not any("by letter" in line for line in tree.problems(skill))
    item["explanation"] = paragraph("B drops the constant.")
    tree.items(skill, [item])
    assert any("by letter" in line for line in tree.problems(skill))


def test_code_and_numeric_questions_carry_no_letter_rules(tree: Tree) -> None:
    run = [{"type": "paragraph", "text": ["Set ", {"code": "B"}, " to the total."]}]
    item = make_item(SAT, explanation=[{"type": "code", "text": "x = B"}, *run])
    typed = make_item(SAT, 2, answer=numeric("3"), explanation=paragraph("Eliminate D."))
    tree.items(SAT, [item, typed])
    assert not any("by letter" in line for line in tree.problems(SAT))


def sheet(**changes: Any) -> dict[str, Any]:
    value = {
        "schema_version": 1,
        "skill": SAT,
        "rev": 1,
        "title": "Linear equations",
        "minutes": 5,
        "key_idea": paragraph("Undo each operation in turn."),
        "worked": [
            {
                "prompt": paragraph("Solve the equation."),
                "steps": [{"do": paragraph("Subtract first."), "why": "It isolates the term."}],
                "answer": paragraph("The value follows."),
            }
        ],
        "traps": [
            {"id": "sign", "wrong": "Keep the sign.", "right": "Change the sign."},
            {"id": "order", "wrong": "Divide first.", "right": "Subtract first."},
        ],
        "checks": [f"{SAT}-s01", f"{SAT}-s02"],
        "see_also": [],
    }
    return {**value, **changes}


def test_sheet_checks_word_limit_and_traps(tree: Tree) -> None:
    item = make_item(SAT)
    item["answer"]["options"][1]["trap"] = "sign"
    tree.items(SAT, [item, make_item(SAT, 2)])
    tree.write(SAT, "sheet.yaml", sheet())
    tree.finish(SAT)
    assert tree.problems(SAT) == []
    tree.write(
        SAT,
        "sheet.yaml",
        sheet(checks=[f"{SAT}-s01", f"{SAT}-s09"], key_idea=paragraph(words("long", 121))),
    )
    text = "\n".join(tree.problems(SAT))
    assert f"sheet.yaml: checks: {SAT}-s09 is not a hand-written item" in text
    assert "key_idea: 121 words (limit 120)" in text


def test_a_worked_example_gives_each_choice_its_own_paragraph(tree: Tree) -> None:
    tree.items(SAT, [make_item(SAT), make_item(SAT, 2)])
    value = sheet()
    example = value["worked"][0]
    example["prompt"] = paragraph("Is 3 / 4 of it due on 3/4/2026 and/or later? 1 / 2 / 3")
    tree.write(SAT, "sheet.yaml", value)
    tree.finish(SAT)
    assert tree.problems(SAT) == []
    example["prompt"] += paragraph("Which word fits? calm / quiet / still")
    tree.write(SAT, "sheet.yaml", value)
    (problem,) = tree.problems(SAT)
    assert "worked[0].prompt[1]: give each choice its own paragraph" in problem


def test_more_worked_examples_are_held_to_the_rules_for_the_first_ones(tree: Tree) -> None:
    tree.items(SAT, [make_item(SAT), make_item(SAT, 2)])
    value = sheet()
    example = {"level": "hard", **copy.deepcopy(value["worked"][0])}
    value["more"] = [example]
    tree.write(SAT, "sheet.yaml", value)
    tree.finish(SAT)
    assert tree.problems(SAT) == []
    figure = {"type": "figure", "src": "figures/none.svg", "alt": "A line.", "sha256": "0" * 64}
    for part, block, message in (
        ("prompt", paragraph("Which word fits? calm / quiet / still"), "its own paragraph"),
        ("answer", [{**figure, "long_description": "A line rises."}], "none.svg does not exist"),
        ("answer", [{"type": "math-display", "tex": "\\foo"}], "TeX outside the subset"),
        ("answer", paragraph("College Board"), "prohibited app mark"),
        ("level", "harder", "is not one of"),
    ):
        tree.write(SAT, "sheet.yaml", {**value, "more": [{**example, part: block}]})
        problems = tree.problems(SAT)
        assert any(message in line and "more" in line for line in problems), problems


def test_reading_and_writing_balance_and_repeats(tree: Tree) -> None:
    skill = "sat-rw-i-01"
    items = []
    for number in range(1, 21):
        sentence = f"Mira Tanaka studied {words(str(number), 25)}."
        item = make_item(skill, number, passage=paragraph(sentence))
        item["answer"]["options"][0]["content"] = paragraph(words(f"long{number}", 12))
        items.append(item)
    items[1]["passage"] = copy.deepcopy(items[0]["passage"])
    tree.items(skill, items)
    _, report = check(tree.root, [skill])
    text = "\n".join(report.problems)
    assert "are easy" not in text
    assert any("easy 0, medium 20, hard 0 so far" in line for line in report.warnings)
    assert "the key is the longest option in 20 of 20 items (limit 35%)" in text
    assert f"near-duplicate of {skill}-s0" in text
    assert any("name 'Mira Tanaka' appears" in line for line in report.warnings)


@pytest.mark.parametrize(
    ("easy", "medium", "hard", "short"),
    [
        (30, 30, 60, None),
        (30, 30, 75, None),
        (29, 31, 60, "only 29 items are easy"),
        (15, 15, 60, None),  # on its way from the earlier target of 60
    ],
)
def test_a_skill_at_its_target_holds_a_quarter_of_it_at_each_level(
    tree: Tree, easy: int, medium: int, hard: int, short: str | None
) -> None:
    skill = "sat-rw-i-01"
    levels = ["easy"] * easy + ["medium"] * medium + ["hard"] * hard
    tree.items(skill, [make_item(skill, n, difficulty=d) for n, d in enumerate(levels, 1)])
    found = [line for line in check(tree.root, [skill])[1].problems if "items are" in line]
    assert [short in line for line in found] == [True] if short else found == []


def test_words_in_context_has_a_target_of_its_own(tree: Tree) -> None:
    skill = "sat-rw-c-01"
    levels = ["easy"] * 37 + ["medium"] * 38 + ["hard"] * 75
    items = [make_item(skill, n, difficulty=d) for n, d in enumerate(levels, 1)]
    for count, found in ((149, False), (150, True)):
        tree.items(skill, items[:count])
        problems = "\n".join(check(tree.root, [skill])[1].problems)
        message = "only 37 items are easy; a skill with 150 or more needs at least 38 of each"
        assert (message in problems) is found


# -- the near-duplicate rule, against the real mock sources --------------------------------------

MOCKS = {
    "exams": ("exams/exam-1/items", "cy-1-1"),
    "calculus-bc": ("items/calculus-bc/bc-1", "bc-u3-chain"),
    "sat": ("items/sat/sat-1", SAT),
}


@pytest.fixture(scope="module")
def mocked(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Tree]:
    """A synthetic bank compared with the repository's own mock sources."""
    tree = Tree(tmp_path_factory.mktemp("mocked"))
    (tree.root / "exams").symlink_to(ROOT / "exams")
    (tree.root / "items").symlink_to(ROOT / "items")
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(templates, "ROOT", tree.root / "templates")
        yield tree


def renumber(value: Any) -> Any:
    """The same value with every digit of its text changed; block types are left alone."""
    if isinstance(value, str):
        return re.sub(r"\d", lambda digit: str((int(digit[0]) + 3) % 10), value)
    if isinstance(value, list):
        return [renumber(entry) for entry in value]
    if not isinstance(value, dict):
        return value
    return {k: v if k == "type" else renumber(v) for k, v in value.items()}


def as_blocks(value: Any) -> list[dict[str, Any]]:
    """A mock stem or option (text or blocks) as renumbered blocks."""
    return paragraph(renumber(value)) if isinstance(value, str) else renumber(value)


def text_of(value: Any) -> str:
    """The strings of a mock passage mapping, as one string."""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return " ".join(filter(None, map(text_of, value)))
    if isinstance(value, dict):
        return " ".join(
            filter(None, (text_of(v) for k, v in value.items() if k not in ("type", "kind")))
        )
    return ""


def copied_item(directory: str, skill: str) -> tuple[str, dict[str, Any]]:
    """The first multiple-choice mock of a source that is long enough, with other numbers."""
    for path in sorted((ROOT / directory).glob("*.yaml")):
        mock = load_yaml(path)
        options = mock.get("options")
        # A shared stimulus or a figure beside the stem would have to be copied too.
        if not options or "ref" in (mock.get("stimulus") or {}) or mock.get("figure"):
            continue
        item = make_item(skill)
        item["stem"] = as_blocks(mock["stem"])
        if mock.get("passage"):  # the SAT records keep their passage as a mapping of texts
            item["passage"] = paragraph(renumber(text_of(mock["passage"])))
        elif mock.get("stimulus"):
            item["passage"] = renumber(mock["stimulus"]["blocks"])
        values = list(options.values()) if isinstance(options, dict) else options
        for option, value in zip(item["answer"]["options"], values, strict=True):
            option["content"] = as_blocks(value)
        if len(similar.item_text(item, None).views["full"].masked) >= 40:
            return mock["id"], item
    raise AssertionError(f"no mock in {directory}")


@pytest.mark.parametrize("source", list(MOCKS))
def test_a_renumbered_mock_question_fails(mocked: Tree, source: str) -> None:
    directory, skill = MOCKS[source]
    mock_id, item = copied_item(directory, skill)
    mocked.items(skill, [item])
    _, report = check(mocked.root, [skill])
    assert any(
        item["id"] in line and f"near-duplicate of mock {source} {mock_id}" in line
        for line in report.problems
    ), [line for line in report.problems if "near-duplicate" in line]
    assert any(line.startswith(f"highest against {source}:") for line in report.warnings)


# One question in every variant, with a case number that sets the variants apart.
COPIED = """
from apcy.trainer.template import Choices, Draft, Option, Template, paragraph

SKILL = {skill!r}
PASSAGE, STEM, OPTIONS = {passage!r}, {stem!r}, {options!r}


def draw(rng, level):
    options = tuple(
        Option(content, "Read the question again.", number == 0)
        for number, content in enumerate(OPTIONS)
    )
    case = paragraph(f"Case {{rng.randint(1, 10**6)}}.")
    return Draft([*STEM, case], Choices(options), [paragraph("See the question.")], PASSAGE)


def solve(q):
    return [ident for ident, content in q.options if list(content) == OPTIONS[0]]


TEMPLATES = [
    Template("t1", 1, ("easy",), draw, solve, author="sonnet-5.6", lo=("1.1.A",), code="2.A")
]
"""


def test_variants_are_compared_with_the_mocks_and_not_each_other(mocked: Tree) -> None:
    directory, skill = MOCKS["exams"]
    mock_id, item = copied_item(directory, skill)
    mocked.template(
        "cy/copied.py",
        COPIED.format(
            skill=skill,
            passage=item["passage"],
            stem=item["stem"],
            options=[option["content"] for option in item["answer"]["options"]],
        ),
    )
    (mocked.directory(skill) / "items.yaml").unlink(missing_ok=True)
    try:
        _, report = check(mocked.root, [skill])
    finally:
        (mocked.root / "templates/cy/copied.py").unlink()
    near = [line for line in report.problems if "near-duplicate" in line]
    assert all(f"of mock exams {mock_id}" in line for line in near), near
    assert len({re.search(rf"{skill}-t1e-\d{{3}}", line)[0] for line in near}) == template.COUNT


GENERIC = [
    (r"Find \(\frac{dy}{dx}\) if \(y=\sin(3x)\).", [r"\(3\cos(3x)\)", r"\(\cos(3x)\)", "0", "1"]),
    (r"What is \(\lim_{x\to 2}\frac{x^2-4}{x-2}\)?", ["4", "0", "2", "The limit does not exist."]),
    (r"Evaluate \(\int_0^2 3x^2\,dx\).", ["8", "4", "12", "24"]),
    (r"If \(f(x)=x^3-5x\), what is \(f'(2)\)?", ["7", "-2", "12", "2"]),
    (r"What is the derivative of \(\ln(5x)\)?", [r"\(\frac{1}{x}\)", r"\(\frac{5}{x}\)", "5", "1"]),
]


def test_short_generic_calculus_stems_pass(mocked: Tree) -> None:
    skill = "bc-u3-chain"
    items = []
    for number, (stem, options) in enumerate(GENERIC, 1):
        item = make_item(skill, number, stem=paragraph(stem))
        for option, value in zip(item["answer"]["options"], options, strict=True):
            option["content"] = paragraph(value)
        items.append(item)
    # The same generic stem with other numbers is not a copy of its neighbour either.
    items.append(copy.deepcopy(items[2]))
    items[-1]["id"] = f"{skill}-s06"
    items[-1]["stem"] = paragraph(r"Evaluate \(\int_0^3 2x^2\,dx\).")
    mocked.items(skill, items)
    assert not [line for line in mocked.problems(skill) if "near-duplicate" in line]


@pytest.mark.parametrize(("longest_of_forty", "refused"), [(18, False), (19, True)])
def test_a_template_whose_key_shows_by_its_shape_is_refused(longest_of_forty, refused) -> None:
    def variant(number: int) -> SimpleNamespace:
        key = "a" * (9 if number <= longest_of_forty else 3)
        options = [
            {"correct": text == key, "content": paragraph(text)}
            for text in (key, "b" * 2, "c" * 5, "d" * 6)
        ]
        data = {"difficulty": "easy", "answer": {"kind": "choice", "options": options}}
        return SimpleNamespace(id=f"bc-u3-chain-t1e-{number:03d}", data=data)

    items = [variant(number) for number in range(1, 41)]
    report = Report()
    _shape(SimpleNamespace(path="x", of=lambda origin: items), report)
    found = "\n".join(map(str, report.problems))
    assert ("picking the longest finds 19.0 of 40 keys (limit 18.2)" in found) is refused
    assert "shortest" not in found


def test_a_row_changed_since_the_last_check_is_checked_again(mocked: Tree) -> None:
    directory, skill = MOCKS["exams"]
    mock_id, copy = copied_item(directory, skill)
    item = make_item(skill)

    def problems() -> list[str]:
        mocked.items(skill, [item])
        return check(mocked.root, [skill])[1].problems

    assert not [line for line in problems() if "near-duplicate" in line]
    assert (mocked.root / similar.TEXTS / "bank.json").is_file()
    item.update(copy, id=item["id"])  # the same row, now with a mock's question
    assert any(f"near-duplicate of mock exams {mock_id}" in line for line in problems())
    item["surprise"] = 1
    assert any("surprise" in line for line in problems())
