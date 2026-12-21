"""Tests for the descriptive BC numeric overlap screen."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import bc_number_screen as screen


def test_normalization_and_exact_numbers() -> None:
    assert screen.normalize(r"− 2, one, \dfrac{3}{4}, \frac12") == "-2, 1, (3)/(4), (1)/(2)"
    assert screen.numbers(r"− 2 and \dfrac{3}{4}") == {
        Fraction(-2),
        Fraction(3, 4),
        Fraction(3),
        Fraction(4),
    }


def test_matches_include_both_directions_and_exclude_self(monkeypatch) -> None:
    rows = {
        "bc-1-mcq-a-q01": {"form": 1, "answer": "−4", "text": "Prior prompt uses 4"},
        "bc-2-mcq-a-q01": {"form": 2, "answer": "4", "text": "Target prompt"},
        "bc-2-mcq-a-q02": {"form": 2, "answer": "9", "text": "Contains 4"},
    }
    monkeypatch.setattr(screen, "item_rows", lambda: rows)

    assert screen.matches(2) == [
        ("bc-1-mcq-a-q01", "bc-2-mcq-a-q02", "4"),
        ("bc-2-mcq-a-q01", "bc-1-mcq-a-q01", "4"),
        ("bc-2-mcq-a-q01", "bc-2-mcq-a-q02", "4"),
    ]


def test_student_description_includes_stem_alt_long_description_and_svg_labels() -> None:
    item = screen.load_yaml(Path("items/calculus-bc/bc-2/bc-2-mcq-a-q06.yaml"))
    figure = item.get("figure") or {}
    assert "graphs" in screen.block_text(item["stem"])
    if figure.get("svg"):
        labels = screen.visible_svg_text(Path("items/calculus-bc/bc-2") / figure["svg"])
        assert labels
        row = screen.item_rows([2])[item["id"]]
        assert labels in row["text"]
    assert figure.get("alt") is None or figure["alt"] in screen.item_rows([2])[item["id"]]["text"]
    assert (
        figure.get("long_description") is None
        or figure["long_description"] in screen.item_rows([2])[item["id"]]["text"]
    )


def test_screen_is_descriptive_and_does_not_write_files(tmp_path, monkeypatch, capsys) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(screen, "matches", lambda _form: [("source", "prompt", "2")])
    assert screen.main(["bc-2"]) == 0
    assert capsys.readouterr().out == "source\tprompt\t2\n"
    assert list(tmp_path.iterdir()) == []
    assert "prompt for human review" in screen.__doc__
