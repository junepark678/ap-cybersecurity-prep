"""The `apcy dupes` mathematics normaliser: Calculus BC items that differ only in constants,
letters or the way a quotient or a natural log is written are one question."""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy.dupes.bank import load_bank
from apcy.dupes.checks import compare, find_leaks
from apcy.dupes.normalize import normalize, normalize_formula
from test_dupes import item, write_pack


@pytest.mark.parametrize(
    ("tex", "expected"),
    [
        ("3.5 + 12", "<n>+<n>"),  # numbers to a placeholder
        ("2x^2 - 7x + 1", "<n><var>^<n>-<n><var>+<n>"),
        ("f(t) = g(t)", "<var><var>=<var><var>"),  # names to a placeholder; (t) is one atom
        (r"\sin x", "sin<var>"),  # a command loses its backslash and keeps its name
        ("sin x", "sin<var>"),
        ("x ^ 2 + 3 x", "<var>^<n>+<n><var>"),  # whitespace removed
        (r"x^{2}+3x", "<var>^<n>+<n><var>"),
        (r"\int_0^3 x^2\,dx", "int_<n>^<n><var>^<n><d>"),
        (r"\sqrt{x+1}", "sqrt{<var>+<n>}"),  # a radicand keeps its extent
        (r"\sqrt{x}+1", "sqrt<var>+<n>"),
    ],
)
def test_a_formula_is_reduced_to_its_shape(tex: str, expected: str) -> None:
    assert normalize_formula(tex) == expected


@pytest.mark.parametrize(
    "variants",
    [
        # a quotient: infix, \frac, \dfrac, \div, ÷ and parentheses around a single atom (Opus J1)
        (r"\frac{x}{3}", "x/3", "x÷3", r"x\div 3", r"\dfrac{x}{3}", "(x)/(3)", r"\frac x3"),
        (r"\frac{3x+2}{x-1}", "(3x+2)/(x-1)", "(3x+2)÷(x-1)", r"(3x+2) \div (x-1)"),
        (r"\frac{3x+2}{x-1}", r"\frac{7t+9}{t-4}", "(5a+1)/(a-8)"),  # constants and letters
        (r"\frac12", r"\frac{1}{2}", "1/2", r"\frac{3}{5}"),  # unbraced \frac
        # a letter beside a command is masked (Fable J1)
        (r"x\ln x", r"t\ln t", r"x \ln x", r"y\log_e y"),
        (r"3^n\sqrt{n}", r"5^k\sqrt{k}", r"2^m\sqrt{m}"),
        (r"\lim_{x\to 0}", r"\lim_{t\to 5}", r"\lim_{h \to 2}"),
        (r"\sum_{n=1}^{\infty} 2^n x", r"\sum_{k=1}^{\infty} 7^k t"),
        # differentials are one token
        (r"\int x\,dx", r"\int t\,dt", r"\int u \, d u"),
        (r"\frac{dy}{dx}", r"\frac{dv}{dt}", "dy/dx"),
        # Greek names are names
        (r"\theta + 1", r"\alpha + 5", "x+2", r"\phi+9"),
        (r"\int_0^{\pi} \sin\theta\,d\theta", r"\int_0^{\pi} \sin t\,dt"),
        # inequalities need no spaces
        ("x<y", "x < y", "a<b", "p  <  q"),
        ("x>y", "x > y", "a>b"),
        # the natural log is one function
        (r"\ln x", r"\log_e x", "ln x", r"\log_{e} x", r"\ln t", "log_e x"),
        (r"\ln(x)", r"\log_e(x)", "ln(x)", r"\ln x"),
        (r"2 \cdot x", "2*x", r"2 \times x", "5*t"),
        # whitespace beside a brace or a script mark changes nothing (second-round J3)
        (r"\frac{x}{3}", r"\frac {x}{3}", r"\frac{x} {3}", r"\frac { x } { 3 }", r"\dfrac {t} {5}"),
        (r"\frac{3x+2}{x-1}", r"\frac {3x+2} {x-1}", r"\frac{ 3x + 2 }{ x - 1 }"),
        (r"\log_e x", r"\log _e x", r"\log_ e x", r"\log_{ e } x", r"\log _{e} t", r"\ln x"),
        (r"x^{2}", r"x ^ {2}", r"x^ 2", "x^2"),
        (r"\sqrt{x+1}", r"\sqrt {x+1}", r"\sqrt{ t + 5 }"),
        # a braced base needs no space before the next letter, and a fraction takes a braced
        # group or one atom for each argument, alone (P7 of the second review of #355)
        (r"\log_{e} x", r"\log_{e}x", r"\log_e x", r"\log_{e}t", r"\ln x", r"\ln t"),
        (r"x\log_{e}x", r"x \log_{e} x", r"x\ln x"),
        (r"\frac{x}{3}", r"\frac{x}3", r"\frac x{3}", r"\frac x3", r"\frac{ x }3", "x/3"),
        (r"\frac{3x+2}{x-1}", r"\frac{3x+2}{x-1}", "(3x+2)/(x-1)"),
        (r"\frac{1}{x}", r"\frac 1x", r"\frac1{x}", r"\frac{1} x"),
        # one way to write each comparison
        (r"x \le y", r"x \leq y", r"a\leq b", r"p \le q"),
        (r"x \ge y", r"x \geq y", r"a\geq b"),
    ],
)
def test_forms_of_one_expression_normalise_to_one_string(variants: tuple[str, ...]) -> None:
    assert len({normalize_formula(v) for v in variants}) == 1, [
        normalize_formula(v) for v in variants
    ]


@pytest.mark.parametrize(
    ("first", "second"),
    [
        (r"\ln x", r"\log x"),  # the common log is a different function
        (r"\frac{x+1}{x-1}", r"\frac{x-1}{x+1}"),  # a quotient is not symmetric
        (r"\frac{x+1}{x-1}", "x+1-x-1"),
        (r"\sin x", r"\cos x"),
        (r"x^2", r"x+2"),
        (r"\sqrt{x+1}", r"\sqrt{x}+1"),
        ("x<y", "x>y"),
        (r"\frac{x}{3}", r"\frac{3}{x}"),
    ],
)
def test_different_expressions_stay_different(first: str, second: str) -> None:
    assert normalize_formula(first) != normalize_formula(second)


def test_only_formulas_are_rewritten() -> None:
    inline = r"Find \(\frac{3x+2}{x-1}\) when the value is 5."
    other = r"Find \(\frac{7y+9}{y-4}\) when the value is 8."
    assert normalize(inline) == normalize(other)
    assert normalize(inline).startswith("find (<n><var>+<n>)<div>(<var>-<n>) when")
    assert normalize(r"The x and y of \[x^2 + 1\]") == "the x and y of <var>^<n>+<n>"


def test_text_without_a_formula_is_read_as_before() -> None:
    assert normalize("Lock the account after 5 failed logins") == (
        "lock the account after <n> failed logins"
    )


def graph_item(exam: str, number: int, descriptions: dict[str, str]) -> dict[str, Any]:
    record = item(
        exam, number, "Choose the correct graph.", [f"Graph {letter}" for letter in "ABCD"]
    )
    record["options"] = {letter: f"Graph {letter}" for letter in "ABCD"}
    record["form"] = exam
    record["slot"] = {"figure": "option-graphs"}
    record["figure"] = {
        "alt": "Four coordinate graphs labeled A through D.",
        "long_description": " ".join(f"{letter}: {descriptions[letter]}" for letter in "ABCD"),
    }
    return record


def test_graph_options_compare_their_descriptions_and_distinguish_different_sets(
    tmp_path: Path,
) -> None:
    first = graph_item("bc-1", 1, dict(zip("ABCD", ["rises", "falls", "peaks", "valleys"])))
    second = graph_item("bc-2", 1, dict(zip("ABCD", ["rises", "falls", "peaks", "turns"])))
    (finding,) = scan(tmp_path, first, second)
    assert finding.options_equal is False


def test_graph_option_descriptions_find_duplicates_and_ignore_letter_order(tmp_path: Path) -> None:
    first_set = ["rises", "falls", "peaks", "valleys"]
    first = graph_item("bc-1", 1, dict(zip("ABCD", first_set)))
    duplicate = graph_item("bc-2", 1, dict(zip("ABCD", ["rises", "falls", "peaks", "valleys"])))
    reordered = graph_item("bc-3", 1, dict(zip("ABCD", ["valleys", "peaks", "falls", "rises"])))
    write_pack(tmp_path, "bc-1", [first])
    write_pack(tmp_path, "bc-2", [duplicate])
    write_pack(tmp_path, "bc-3", [reordered])
    bank = load_bank([tmp_path / f"bc-{index}" for index in range(1, 4)], [], None, False)
    findings = compare(bank.units)
    assert len(findings) == 3
    assert all(finding.options_equal for finding in findings)


def test_non_graph_choices_keep_their_original_text(tmp_path: Path) -> None:
    record = graph_item("bc-1", 1, dict(zip("ABCD", ["rises", "falls", "peaks", "valleys"])))
    record["slot"]["figure"] = "regular-figure"
    write_pack(tmp_path, "bc-1", [record])
    (unit,) = load_bank([tmp_path / "bc-1"], [], None, False).units
    assert unit.options == sorted(normalize(f"Graph {letter}") for letter in "ABCD")
    assert any("rises" in line for line in unit.context)


def test_literal_numbers_keep_constants_for_the_leak_search() -> None:
    assert normalize_formula("3x + 7", literal=True) == "3x+7"
    assert "3x+7" in normalize(r"The key is \(3x + 7\).", literal_numbers=True)


def math_item(exam: str, number: int, stem: str, options: list[str]) -> dict[str, Any]:
    """An item whose fingerprint differs from every other, so only the text can collide."""
    return item(exam, number, stem, options, fingerprint=(f"s{exam}", f"c{exam}", f"k{exam}", exam))


def scan(tmp_path: Path, first: dict[str, Any], second: dict[str, Any]) -> list[Any]:
    write_pack(tmp_path, "exam-1", [first])
    write_pack(tmp_path, "exam-2", [second])
    bank = load_bank([tmp_path / "exam-1", tmp_path / "exam-2"], [], None, False)
    assert bank.errors == []
    return compare(bank.units)


def test_two_questions_differing_in_constants_letters_and_quotient_style_collide(
    tmp_path: Path,
) -> None:
    first = math_item(
        "exam-1",
        1,
        r"What is the derivative of \(f(x) = \frac{3x+2}{x-1}\) at the point where \(x = 4\)?",
        [r"\(\ln x\)", r"\(\frac{1}{x}\)", r"\(x^2\)", r"\(2x\)"],
    )
    second = math_item(
        "exam-2",
        1,
        r"What is the derivative of \(g(t) = (7t+9)\div(t-5)\) at the point where \(t = 6\)?",
        [r"\(\log_e t\)", r"\(\frac{1}{t}\)", r"\(t^2\)", r"\(2t\)"],
    )
    (finding,) = scan(tmp_path, first, second)
    assert finding.score == 1.0


def test_two_questions_about_different_functions_do_not_collide(tmp_path: Path) -> None:
    first = math_item(
        "exam-1",
        1,
        r"What is the derivative of \(f(x) = \sin x\) at \(x = 4\)?",
        [r"\(\cos x\)", r"\(-\cos x\)", r"\(\sin x\)", r"\(-\sin x\)"],
    )
    second = math_item(
        "exam-2",
        1,
        r"Find the area of the region enclosed by \(r = 2 + 3\cos\theta\) for \(0 \le \theta\).",
        ["4", "8", "12", "16"],
    )
    assert scan(tmp_path, first, second) == []


# -- the Calculus BC records (Astra J7): `form` and `solution`, not `exam` and `explanation` ------

BC_ITEMS = Path("items/calculus-bc/bc-1")


def bc_bank(root: Path = BC_ITEMS) -> Any:
    bank = load_bank([root], [], None, False)
    assert bank.errors == []
    return bank


def test_the_loader_reads_every_bc_field_of_the_drafted_records() -> None:
    bank = bc_bank()
    sources = {
        path.stem: yaml.safe_load(path.read_text(encoding="utf-8"))
        for path in BC_ITEMS.glob("*.yaml")
    }
    questions = {name for name in sources if "-frq-" in name}
    items = [unit for unit in bank.units if unit.kind == "item"]
    assert sorted(unit.id for unit in items) == sorted(set(sources) - questions)
    parts = [unit for unit in bank.units if unit.kind == "frq-part"]
    assert len(parts) == sum(len(sources[name]["parts"]) for name in questions)
    for unit in items:
        assert unit.exam == "bc-1", unit.id
        assert unit.body and len(unit.options) == 4, unit.id
        assert unit.explanation, f"{unit.id} was loaded without its solution"
        assert unit.key_text, unit.id
    with_figure = {unit.id: unit for unit in items if unit.context}
    drawn = {
        name for name, source in sources.items() if name not in questions and "figure" in source
    }
    assert set(with_figure) == drawn
    # The alt text and the long description both reach the comparison and the leak search.
    q07 = with_figure["bc-1-mcq-a-q07"]
    assert " short segment of equal length " in q07.fields["stimulus"]  # the alt text
    assert " rising to the right " in q07.fields["stimulus"]  # the long description


def test_the_loader_reads_each_part_of_a_bc_free_response_question() -> None:
    """A free-response record is one unit for each part (`<id>/<part>`): the shared stem and the
    figure text are its context, the part stem its body, the reference answer its key and the
    worked solution its explanation; the parts of one question form a group."""
    parts = [unit for unit in bc_bank().units if unit.kind == "frq-part"]
    assert [unit.id for unit in parts] == [
        f"{question}/{letter}"
        for question, letters in (
            ("bc-1-frq-a-q01", "abcd"),
            ("bc-1-frq-a-q02", "abcd"),
            ("bc-1-frq-b-q01", "abcd"),
            ("bc-1-frq-b-q02", "abcd"),
            ("bc-1-frq-b-q03", "abcd"),
            ("bc-1-frq-b-q04", "abc"),
        )
        for letter in letters
    ]
    for unit in parts:
        assert unit.exam == "bc-1" and unit.body and not unit.options, unit.id
        assert unit.explanation and unit.key_text and unit.context, unit.id
    assert {unit.group for unit in parts} == {
        f"bc-1:bc-1-frq-{name}" for name in ("a-q01", "a-q02", "b-q01", "b-q02", "b-q03", "b-q04")
    }
    figure = [unit for unit in parts if unit.id.startswith("bc-1-frq-b-q01")]
    assert all(" falls from " in unit.fields["stimulus"] for unit in figure)
    assert not any(" crosses " in unit.fields["stimulus"] for unit in figure)


# The leak candidates of the committed bc-1 items that were read and found harmless: the key text of
# a pilot item is a short run of numbers ("2 1" from [-2, 1), "2 2" from 2.2), and the same digits
# follow each other by chance in a stem, an option or a figure of another item. A candidate that is
# not listed here is new and must be read: it is either a leak to fix or one more entry here.
ADJUDICATED_LEAK_CANDIDATES = {
    ("bc-1-mcq-a-q18", "bc-1-mcq-a-q12", "stimulus", "2 1"),
    ("bc-1-mcq-a-q18", "bc-1-mcq-a-q26", "option A", "2 1"),
    ("bc-1-mcq-a-q18", "bc-1-mcq-a-q26", "option B", "2 1"),
    ("bc-1-mcq-a-q18", "bc-1-mcq-a-q26", "option C", "2 1"),
    ("bc-1-mcq-a-q18", "bc-1-mcq-a-q28", "stem", "2 1"),
    ("bc-1-mcq-a-q23", "bc-1-mcq-a-q01", "option A", "2 2"),
    ("bc-1-mcq-a-q23", "bc-1-mcq-a-q01", "option B", "2 2"),
    ("bc-1-mcq-a-q23", "bc-1-mcq-a-q01", "option D", "2 2"),
    # The same key, 2.2, read as `2 2`, against `(-2, 2)` in the long description of the
    # free-response figure, once for each of its four parts: unrelated quantities.
    *(("bc-1-mcq-a-q23", f"bc-1-frq-b-q01/{part}", "stimulus", "2 2") for part in "abcd"),
    # Generic series notation in the explanations of bc-1-frq-b-q04 (a, b and c): the words of
    # the general term `... x^(2n+1) / (2n+1)` against option D of bc-1-mcq-a-q24 (a different
    # function's series, with a factorial) and the sum header `sum_{n=0}^{infty} (-1)^n` against
    # options A, B and D of bc-1-mcq-a-q28 (a Taylor series about x = 2). Neither reveals a value
    # of q04: coincident notation only.
    *(
        ("bc-1-frq-b-q04/" + part, "bc-1-mcq-a-q24", "option D", "nx 2n 1 <div> 2n 1")
        for part in "abc"
    ),
    *(
        ("bc-1-frq-b-q04/b", "bc-1-mcq-a-q28", f"option {option}", "sum_ n 0 infty 1 n")
        for option in "ABD"
    ),
}


def test_the_leak_candidates_of_the_committed_items_are_exactly_the_adjudicated_ones() -> None:
    found = {(x.source, x.target, x.where, x.phrase) for x in find_leaks(bc_bank())}
    assert found == ADJUDICATED_LEAK_CANDIDATES


def test_an_explanation_that_reaches_another_bc_stem_is_reported(tmp_path: Path) -> None:
    root = tmp_path / "bc-1"
    shutil.copytree(BC_ITEMS, root)
    before = find_leaks(bc_bank(root))  # short numeric key texts match digit runs by chance
    # The solution of q18 states a distinctive run of words; put it in the stem of q23.
    q18 = yaml.safe_load((root / "bc-1-mcq-a-q18.yaml").read_text(encoding="utf-8"))
    q23_path = root / "bc-1-mcq-a-q23.yaml"
    q23 = yaml.safe_load(q23_path.read_text(encoding="utf-8"))
    leaked = q18["solution"][1]["text"]
    q23["stem"][0]["text"] += " " + leaked
    q23_path.write_text(yaml.safe_dump(q23, sort_keys=False, width=100), encoding="utf-8")
    leaks = [x for x in find_leaks(bc_bank(root)) if x not in before]
    assert leaks, "an explanation copied into another stem was not found"
    assert {(x.exam, x.source, x.what, x.target, x.where) for x in leaks} >= {
        ("bc-1", "bc-1-mcq-a-q18", "explanation", "bc-1-mcq-a-q23", "stem")
    }


def test_the_pilot_records_have_no_duplicate_pair() -> None:
    assert compare(bc_bank().units) == []


def test_a_derivative_duplicate_with_added_spaces_is_found(tmp_path: Path) -> None:
    """Second-round J3: the same question typed with spaces beside the braces and the script marks
    scored 0.366 and was not reported. It is the same question again, so it scores 1.0."""
    first = math_item(
        "exam-1",
        1,
        r"For \(f(x) = \frac{3x+2}{x-1} + \log_e x\) with \(1 \le x \le 4\), what is "
        r"\(f'(2)\)?",
        [r"\(\frac{1}{x}\)", r"\(\log_e x\)", r"\(x^{2}\)", r"\(\frac{x}{3}\)"],
    )
    second = math_item(
        "exam-2",
        1,
        r"For \(g(t) = \frac {7t+9} {t-4} + \log _e t\) with \(1 \leq t \leq 4\), what is "
        r"\(g'(2)\)?",
        [r"\(\frac {1} {t}\)", r"\(\log _e t\)", r"\(t ^ {2}\)", r"\(\frac{t} {3}\)"],
    )
    (finding,) = scan(tmp_path, first, second)
    assert finding.score == 1.0


def test_a_duplicate_with_a_tight_log_base_and_mixed_fractions_is_found(tmp_path: Path) -> None:
    """P7: `\\log_{e}x` and `\\frac{x}3` differ from the spaced forms only in typing, and the
    respaced derivative fixture scored 0.455 when the base was followed by a letter."""
    first = math_item(
        "exam-1",
        1,
        r"For \(f(x) = \frac{3x+2}{x-1} + \log_e x\) with \(1 \le x \le 4\), what is \(f'(2)\)?",
        [r"\(\frac{1}{x}\)", r"\(\log_e x\)", r"\(x^{2}\)", r"\(\frac{x}{3}\)"],
    )
    second = math_item(
        "exam-2",
        1,
        r"For \(g(t) = \frac{7t+9}{t-4} + \log_{e}t\) with \(1 \leq t \leq 4\), what is "
        r"\(g'(2)\)?",
        [r"\(\frac 1t\)", r"\(\log_{e}t\)", r"\(t^{2}\)", r"\(\frac{t}3\)"],
    )
    (finding,) = scan(tmp_path, first, second)
    assert finding.score == 1.0


def test_form_three_reviewed_coordinate_and_summation_matches() -> None:
    # 5.0 for the absolute value integral matches a midpoint graph's (5, 0)
    # and the digits across (0.5, 0.25) on the shared particle path.
    hits = find_leaks(bc_bank(BC_ITEMS.parent / "bc-3"))
    expected = {
        ("bc-3-mcq-a-q23", target, "stimulus", "5 0")
        for target in ["bc-3-mcq-a-q05", *(f"bc-3-frq-a-q02/{part}" for part in "abcd")]
    }
    # Summation notation shared with a p-series gives neither A26's
    # comparison exponent nor its limiting ratio.
    expected.add(("bc-3-frq-b-q04/c", "bc-3-mcq-a-q26", "stem", "sum_ n 1 infty 1 <div>"))
    assert {(hit.source, hit.target, hit.where, hit.phrase) for hit in hits} == expected


def test_form_four_reviewed_coordinate_and_derivative_matches() -> None:
    hits = find_leaks(bc_bank(BC_ITEMS.parent / "bc-4"))
    assert {(hit.source, hit.target, hit.where, hit.phrase) for hit in hits} == {
        ("bc-4-mcq-a-q17", "bc-4-mcq-b-q13", "stimulus", "4 4"),
        ("bc-4-mcq-b-q11", "bc-4-mcq-a-q16", "option A", "f 0 0 and f 0"),
        ("bc-4-mcq-b-q11", "bc-4-mcq-a-q16", "option B", "f 0 0 and f 0"),
    }


def test_form_five_reviewed_interval_and_decimal_matches() -> None:
    hits = find_leaks(bc_bank(BC_ITEMS.parent / "bc-5"))
    # Tokenization drops signs and punctuation, conflating interval endpoints
    # with decimals. None of these contexts supplies the keyed calculation.
    targets = {
        ("a-q02", "3 5"): {"option B": ["mcq-a-q21"]},
        ("a-q10", "1 2"): {
            "stem": ["mcq-a-q06", "mcq-a-q19", "mcq-a-q24", "mcq-b-q03", "mcq-b-q07", "mcq-b-q11"],
            "stimulus": ["mcq-a-q08", "mcq-a-q25"],
            "option B": ["mcq-a-q18"],
            "option D": ["mcq-a-q18"],
        },
        ("a-q26", "2 5"): {
            "prompt": ["frq-b-q01/c"],
            "stimulus": [
                *(f"frq-a-q01/{part}" for part in "abcd"),
                "mcq-a-q08",
                "mcq-b-q06",
                "mcq-b-q10",
            ],
            "stem": ["mcq-a-q08", "mcq-b-q03", "mcq-b-q06"],
            "option B": ["mcq-a-q10"],
            "option C": ["mcq-a-q10"],
        },
    }
    assert {(hit.source, hit.target, hit.where, hit.phrase) for hit in hits} == {
        (f"bc-5-mcq-{source}", f"bc-5-{target}", where, phrase)
        for (source, phrase), locations in targets.items()
        for where, ids in locations.items()
        for target in ids
    }
