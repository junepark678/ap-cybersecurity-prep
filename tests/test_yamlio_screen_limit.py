from __future__ import annotations

import pytest
from apcy import yamlio


def _file(tmp_path, content: str):
    path = tmp_path / "screen.yaml"
    path.write_text(content, encoding="utf-8")
    return path


def test_larger_literal_input_is_only_accepted_by_explicit_screen_loader(tmp_path, monkeypatch):
    monkeypatch.setattr(yamlio, "MAX_EXPANDED_NODES", 7)
    monkeypatch.setattr(yamlio.StrictLoader, "expansion_limit", 7)
    monkeypatch.setattr(yamlio.ScreenLoader, "expansion_limit", 14)
    path = _file(tmp_path, "items: [1, 2, 3, 4, 5]\n")

    with pytest.raises(yamlio.LoadError, match="expanded node count exceeds 7"):
        yamlio.load_yaml(path)
    assert yamlio.load_screen_yaml(path) == {"items": [1, 2, 3, 4, 5]}


def test_screen_loader_rejects_oversized_literal_input_with_diagnostic(tmp_path, monkeypatch):
    monkeypatch.setattr(yamlio.ScreenLoader, "expansion_limit", 7)
    path = _file(tmp_path, "items: [1, 2, 3, 4, 5]\n")

    with pytest.raises(
        yamlio.LoadError, match=r"screen.yaml:\d+: YAML error: expanded node count exceeds 7"
    ):
        yamlio.load_screen_yaml(path)


def test_screen_aliases_keep_ordinary_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(yamlio, "MAX_EXPANDED_NODES", 7)
    monkeypatch.setattr(yamlio.StrictLoader, "expansion_limit", 7)
    monkeypatch.setattr(yamlio.ScreenLoader, "expansion_limit", 14)
    path = _file(tmp_path, "base: &base [1, 2, 3]\ncopy: *base\n")

    with pytest.raises(yamlio.LoadError, match="expanded node count exceeds 7"):
        yamlio.load_screen_yaml(path)


def test_screen_alias_cycles_and_duplicate_keys_keep_diagnostics(tmp_path):
    cycle = _file(tmp_path, "item: &item [*item]\n")
    with pytest.raises(yamlio.LoadError, match="alias depth exceeds"):
        yamlio.load_screen_yaml(cycle)

    duplicate = _file(tmp_path, "item: 1\nitem: 2\n")
    with pytest.raises(
        yamlio.LoadError, match=r"screen.yaml:\d+: YAML error: found a repeated key 'item'"
    ):
        yamlio.load_screen_yaml(duplicate)
