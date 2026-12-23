"""Plan-only normalization of equivalent symbols in SAT math spans."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from apcy import mathtex, sat_items
from apcy.versioned import compile_plan
from apcy.yamlio import load_yaml


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        (
            r"Outside −² ° ± * \(x − 2² ± 3 * 4°\)",
            r"Outside −² ° ± * \(x - 2^2 \pm{} 3 \times{} 4^{\circ}\)",
        ),
        (r"\[x² * 2\] prose", r"\[x^2 \times{} 2\] prose"),
    ],
)
def test_math_text_rewrites_only_delimited_math(source: str, expected: str) -> None:
    assert sat_items._project_math_text(source) == expected


def test_explicit_formula_projection_preserves_existing_tex() -> None:
    assert sat_items._project_math_formula(r"\frac{−x}{2} + \sqrt{y²}") == (
        r"\frac{-x}{2} + \sqrt{y^2}"
    )


def test_plain_numeric_cube_root_projects_to_supported_inline_math() -> None:
    assert sat_items._project_math_text("Solving x³ = 729 gives x = ∛729 = 9.") == (
        r"Solving x³ = 729 gives x = \(\sqrt[3]{729}\) = 9."
    )
    assert sat_items._project_math_text(r"\(∛729\)") == r"\(∛729\)"


def test_cube_root_keeps_the_full_radicand_and_malformed_spans() -> None:
    project = sat_items._project_math_text
    assert project("∛0.125.") == r"\(\sqrt[3]{0.125}\)."
    assert project("∛1,728 and ∛3x") == "∛1,728 and ∛3x"
    assert project(r"\(a + ∛729") == r"\(a + ∛729"


def test_projection_preserves_literals_and_sealed_blocks() -> None:
    raw = r"\text{± 2° * −²} + a±b"
    item = {"stem": [{"type": "math-inline", "tex": raw}]}
    blocks = sat_items.stem_blocks(item, Path("."))
    projected = sat_items._project_plan_value(blocks)
    assert projected[0]["tex"] == r"\text{± 2° * −²} + a\pm{}b"
    assert mathtex.check_tex(projected[0]["tex"]) is None
    assert sat_items.stem_blocks(item, Path("."))[0]["tex"] == raw


@pytest.mark.parametrize("text", [r"\(x²", r"\(x²+\unknown{y}\)", r"\[x−2\)"])
def test_projection_does_not_hide_malformed_math(text: str) -> None:
    assert mathtex.check_math_text(sat_items._project_math_text(text)) is not None


@pytest.mark.parametrize("form", ["sat-1", "sat-2", "sat-3", "sat-4", "sat-5"])
def test_complete_form_plan_compiles_after_projection(form: str, tmp_path: Path) -> None:
    root = Path("items/sat")
    record = load_yaml(Path("blueprints/sat") / f"{form}.yaml")
    items, problems = sat_items.load_form_items(root, form)
    assert problems == []
    source = sat_items.plan_source(record, items, root / form, tmp_path / "source", complete=True)
    digest = compile_plan(source, tmp_path / "compiled")
    assert len(digest) == 64
    projected = json.loads((source / "plan.json").read_text(encoding="utf-8"))
    assert len(projected["modules"]) == 6
