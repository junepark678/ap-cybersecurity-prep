"""Plan-only normalization of equivalent symbols in SAT math spans."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from apcy import sat_items
from apcy.versioned import compile_plan
from apcy.yamlio import load_yaml


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        (
            r"Outside −² ° ± * \(x − 2² ± 3 * 4°\)",
            r"Outside −² ° ± * \(x - 2^2 \pm 3 \times{} 4^\circ\)",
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


@pytest.mark.parametrize("form", ["sat-2", "sat-3", "sat-4", "sat-5"])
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
