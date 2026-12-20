"""The compiler's closed TeX subset agrees with the app on the shared corpus (#342, ADR 0005)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from apcy.mathtex import check_math_text, check_tex, split_math
from apcy.versioned import compile_plan, validate_plan

ROOT = Path(__file__).resolve().parents[1]
CORPUS = json.loads((ROOT / "app/src/content/math-corpus.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("case", CORPUS["accept"], ids=[case["name"] for case in CORPUS["accept"]])
def test_accepts_the_subset(case: dict) -> None:
    assert check_tex(case["tex"]) is None


@pytest.mark.parametrize("case", CORPUS["reject"], ids=[case["name"] for case in CORPUS["reject"]])
def test_rejects_outside_the_subset(case: dict) -> None:
    problem = check_tex(case["tex"])
    assert problem is not None
    assert problem.code == case["code"]
    # Offsets are UTF-16 units into the formula, the same in the app.
    if "at" in case:
        assert problem.at == case["at"]


@pytest.mark.parametrize("case", CORPUS["text"], ids=[case["name"] for case in CORPUS["text"]])
def test_content_strings(case: dict) -> None:
    problem = check_math_text(case["text"])
    if case["code"] is None:
        assert problem is None
        split = split_math(case["text"])
        assert not isinstance(split, Exception)
        assert len(split) == case["formulas"]
    else:
        assert problem is not None
        assert problem.code == case["code"]
        if "at" in case:
            assert problem.at == case["at"]


def test_required_notation_is_covered() -> None:
    """Fractions, radicals, matrices, limits, series, piecewise functions and integrals (#342)."""
    corpus = " ".join(case["tex"] for case in CORPUS["accept"])
    for command in (
        "\\frac",
        "\\sqrt",
        "\\begin{pmatrix}",
        "\\lim",
        "\\sum",
        "\\begin{cases}",
        "\\int",
    ):
        assert command in corpus


def test_positions_count_utf16_units_like_the_app() -> None:
    problem = check_math_text("\U0001d400 \\(\\color{x}\\)")
    assert problem is not None
    assert (problem.code, problem.at) == ("math.unsupported", 5)


# The compiler refuses unsupported notation in every formula-bearing field (#342).
MATH_FORM = ROOT / "exams/fixtures/fx-math"
INVALID = ROOT / "tests/fixtures/plans/invalid"


def _payload(path: Path) -> dict:
    script = path.read_text(encoding="utf-8")
    raw = script.split("]=JSON.parse(", 1)[1].removesuffix(
        ");})(self.APCY_DATA=self.APCY_DATA||{});\n"
    )
    return json.loads(json.loads(raw))["payload"]


def test_fx_math_compiles_deterministically_with_its_formulas(tmp_path: Path) -> None:
    assert validate_plan(json.loads((MATH_FORM / "plan.json").read_text(encoding="utf-8"))) == []
    first, second = tmp_path / "first", tmp_path / "second"
    assert compile_plan(MATH_FORM, first) == compile_plan(MATH_FORM, second)
    manifest = _payload(first / "plan.js")
    assert "\\(\\sqrt{2}\\)" in manifest["plan"]["modules"][0]["directions"][0]
    questions = _payload(first / "questions/m1.js")["items"]
    stems = json.dumps(questions)
    for command in ("\\frac", "\\sqrt", "pmatrix", "\\lim", "\\sum", "cases", "\\int"):
        assert command in stems
    # Explanations and rubric criteria stay in the answers assets only.
    assert "common denominator" not in (first / "questions/m1.js").read_text(encoding="utf-8")
    assert (
        "common denominator"
        in _payload(first / "answers/m1.js")["items"]["fx-math-m1-q01"]["rationale"]
    )


@pytest.mark.parametrize(
    ("fixture", "message"),
    [
        ("math-explanation", r"math\.unsupported keys\.m1/fx-math-m1-q01/rationale: \\color"),
        (
            "math-rubric",
            r"math\.unsupported keys\.m2/fx-math-m2-q01/scoring/criteria/0/text: environment align",
        ),
    ],
)
def test_answer_formulas_are_checked_and_leave_no_package(
    fixture: str, message: str, tmp_path: Path
) -> None:
    output = tmp_path / "output"
    with pytest.raises(ValueError, match=message):
        compile_plan(INVALID / fixture, output)
    assert not output.exists()


def test_plan_diagnostics_name_the_field(tmp_path: Path) -> None:
    plan = json.loads((MATH_FORM / "plan.json").read_text(encoding="utf-8"))
    plan["modules"][0]["items"][7]["stem"][1]["rows"][0][1] = "\\(\\href{x}{y}\\)"
    plan["modules"][1]["directions"][0] = "Use \\[ x"
    assert validate_plan(plan) == [
        ("math.delimiter", "$/modules/1/directions/0", "\\[ is not closed at offset 4"),
        ("math.unsupported", "$/modules/0/items/7/stem/1/rows/0/1", "\\href at offset 2"),
    ]


def test_malformed_unicode_is_a_diagnostic_not_a_crash() -> None:
    """A lone surrogate is one unicode.invalid for its string, formula or not (#342 R9, #438).

    The formula's own math.syntax is folded into it; valid astral text still counts as two
    UTF-16 units, so the '#' after the emoji sits at offset 9.
    """
    plan = json.loads((MATH_FORM / "plan.json").read_text(encoding="utf-8"))
    plan["modules"][0]["items"][0]["stem"][0]["text"] = "Lone \\(\\text{a\ud800}\\) here"
    plan["modules"][0]["items"][1]["stem"][1]["tex"] = "\\text{\U0001f60a}#"
    plan["modules"][0]["items"][2]["options"][0] = "Prose only \ud800, outside any formula"
    surrogate = "string contains an unpaired surrogate"
    assert validate_plan(plan) == [
        ("math.unsupported", "$/modules/0/items/1/stem/1/tex", "'#' at offset 9"),
        ("unicode.invalid", "$/modules/0/items/0/stem/0/text", surrogate),
        ("unicode.invalid", "$/modules/0/items/2/options/0", surrogate),
    ]
    # The math checker still locates the half character for callers without that guard.
    problem = check_math_text("Lone \\(\\text{a\ud800}\\) here")
    assert problem is not None
    assert (problem.code, problem.at) == ("math.syntax", 14)
