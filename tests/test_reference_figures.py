"""The reference sheet's figures (#377): our own drawings in app/src/assets/own/reference pass the
closed figure subset of ADR 0008, so the app draws nothing an item figure could not hold."""

from __future__ import annotations

from pathlib import Path

import pytest
from apcy import svg_safe

REFERENCE = Path("app/src/assets/own/reference")
FIGURES = sorted(REFERENCE.glob("*.svg"))


def test_the_sheet_has_its_figures() -> None:
    assert [path.stem for path in FIGURES] == [
        "circle",
        "cone",
        "cylinder",
        "full-turn",
        "pyramid",
        "rectangle",
        "rectangular-prism",
        "right-triangle",
        "sphere",
        "triangle-30-60-90",
        "triangle-45-45-90",
        "triangle-angles",
        "triangle",
    ]


@pytest.mark.parametrize("path", FIGURES, ids=lambda path: path.name)
def test_each_figure_passes_the_figure_allowlist(path: Path) -> None:
    drawing = svg_safe.check_svg(path.read_bytes(), path.name)
    assert drawing.width > 0 and drawing.height > 0
