"""The `apcy dupes` mathematics normaliser: Calculus BC items that differ only in constants,
letters or the way a quotient or a natural log is written are one question."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from apcy.dupes.bank import load_bank
from apcy.dupes.checks import compare
from apcy.dupes.normalize import normalize, normalize_math
from test_dupes import item, write_pack


@pytest.mark.parametrize(
    ("tex", "expected"),
    [
        ("3.5 + 12", "<n>+<n>"),  # numbers to a placeholder
        ("2x^2 - 7x + 1", "<n><v>^<n>-<n><v>+<n>"),
        ("f(t) = g(t)", "<v>(<v>)=<v>(<v>)"),  # single-letter names to a placeholder
        ("dx/dt", "dx<div>dt"),  # a two-letter name is a word, not a variable
        (r"\sin x", "sin<v>"),  # a command loses its backslash and keeps its name
        ("x ^ 2 + 3 x", "<v>^<n>+<n><v>"),  # whitespace removed
        (r"x^{2}+3x", "<v>^<n>+<n><v>"),
        (r"\int_0^3 x^2\,dx", "int_<n>^<n><v>^<n>dx"),
        (r"\sqrt{x+1}", "sqrt(<v>+<n>)"),  # a radicand keeps its extent
        (r"\sqrt{x}+1", "sqrt(<v>)+<n>"),
    ],
)
def test_a_formula_is_reduced_to_its_shape(tex: str, expected: str) -> None:
    assert normalize_math(tex) == expected


@pytest.mark.parametrize(
    "variants",
    [
        (
            r"\frac{3x+2}{x-1}",
            "(3x+2)/(x-1)",
            "(3x+2)÷(x-1)",
            r"(3x+2) \div (x-1)",
            r"\dfrac{3x + 2}{x - 1}",
        ),
        (r"\frac{3x+2}{x-1}", r"\frac{7t+9}{t-4}", "(5a+1)/(a-8)"),  # constants and letters
        (r"\ln x", r"\log_e x", "ln x", r"\log_{e} x", r"\ln t"),
        (r"\ln(x)", r"\log_e(x)", "ln(x)"),
        (r"\frac{dy}{dx}", "(dy)/(dx)", "(dy)÷(dx)"),
        (r"2 \cdot x", "2*x", r"2 \times x", "5*t"),
    ],
)
def test_forms_of_one_expression_normalise_to_one_string(variants: tuple[str, ...]) -> None:
    assert len({normalize_math(v) for v in variants}) == 1, [normalize_math(v) for v in variants]


@pytest.mark.parametrize(
    ("first", "second"),
    [
        (r"\ln x", r"\log x"),  # the common log is a different function
        (r"\frac{x+1}{x-1}", r"\frac{x-1}{x+1}"),  # a quotient is not symmetric
        (r"\frac{x+1}{x-1}", "x+1-x-1"),
        (r"\sin x", r"\cos x"),
        (r"x^2", r"x+2"),
    ],
)
def test_different_expressions_stay_different(first: str, second: str) -> None:
    assert normalize_math(first) != normalize_math(second)


def test_only_formulas_are_rewritten() -> None:
    inline = r"Find \(\frac{3x+2}{x-1}\) when the value is 5."
    other = r"Find \(\frac{7y+9}{y-4}\) when the value is 8."
    assert normalize(inline).startswith("find (<n><v>+<n>)<div>(<v>-<n>) when")
    assert normalize(inline).split(" when")[0] == normalize(other).split(" when")[0]
    # prose outside a formula keeps its words and still masks its numbers as before
    assert "the value is <n>" in normalize(inline)
    assert normalize(r"The x and y of \[x^2 + 1\]") == "the x and y of <v>^<n>+<n>"


def test_text_without_a_formula_is_read_as_before() -> None:
    assert normalize("Lock the account after 5 failed logins") == (
        "lock the account after <n> failed logins"
    )


def test_literal_numbers_keep_constants_for_the_leak_search() -> None:
    assert normalize_math("3x + 7", literal_numbers=True) == "3x+7"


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
