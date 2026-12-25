"""libyaml must give the data and diagnostics of PyYAML's own parser, and screens are cached."""

from pathlib import Path

import pytest
from apcy import yamlio

pytestmark = pytest.mark.skipif(
    not yamlio._C_PARSER_LOADERS, reason="PyYAML was built without libyaml"
)
ROOT = Path(__file__).resolve().parents[1]
LOADERS = (yamlio.StrictLoader, yamlio.DiagnosticLoader)


def outcome(text, loader):
    try:
        return repr(yamlio._load_yaml_text(text, "x.yaml", loader, 0))
    except yamlio.LoadError as error:
        return (error.kind, error.line, str(error))


def pure_outcome(monkeypatch, text, loader):
    with monkeypatch.context() as patch:
        patch.setattr(yamlio, "_C_PARSER_LOADERS", {})
        return outcome(text, loader)


# Text libyaml reads differently, and ordinary text around the strict rules and limits.
CASES = [
    "a:\t1\n",
    "1\t",
    "a: !\n",
    "a: ! 12\n",
    "a: !!str 12\n",
    "{a: s?t}\n",
    "[l?g]\n",
    "a: |#\n  b\n",
    "a: >-# note\n  b\n",
    ">\n\ufeff",
    "a: 1\n\ufeff b: 2\n",
    "%YAML 1.1\n---\na: 1\n",
    "a: 1\x85b: 2\n",
    "a: 1\u2028b: 2\n",
    "a: 1\r\nb: 2\r\n",
    "a: \x7f\n",
    "a: \x00\n",
    "a: no\nb: on\nc: 012\nd: 2.10\ne: 12:30\nf: 2026-12-25\ng: true\nh: -5\n",
    "a: &a [1]\nb: *a\n",
    "&a [*a]\n",
    "a: *missing\n",
    "a: &a 1\nb: &a 2\n",
    "base: &base {k: 1}\nitem: {<<: *base}\n",
    "a: 1\na: 2\n",
    "[1]: 2\n",
    "a: 1\n---\nb: 2\n",
    "a: [1\n",
    'a: "\\q"\n',
    "a: " + "[" * 60 + "]" * 60 + "\n",
    "[" * 5000 + "]" * 5000,
]


@pytest.mark.parametrize("loader", LOADERS)
@pytest.mark.parametrize("text", CASES)
def test_same_data_or_same_diagnostic_as_pyyaml(monkeypatch, text, loader):
    assert outcome(text, loader) == pure_outcome(monkeypatch, text, loader)


def test_every_repository_yaml_file_loads_as_pyyaml_loads_it(monkeypatch):
    checked = 0
    for pattern in ("*.yaml", "*.yml"):
        for path in ROOT.rglob(pattern):
            if {".venv", "node_modules", "build", "target"} & set(path.relative_to(ROOT).parts):
                continue
            text = path.read_text(encoding="utf-8")
            # The large screen is compared below, without the node cap of the ordinary loader.
            if len(text) >= yamlio.CACHED_SCREEN_CHARS:
                continue
            assert outcome(text, yamlio.StrictLoader) == pure_outcome(
                monkeypatch, text, yamlio.StrictLoader
            ), path
            checked += 1
    assert checked > 1000


def test_the_large_screen_loads_as_pyyaml_loads_it(monkeypatch):
    text = (ROOT / "reviews/sat/batch/screen.yaml").read_text(encoding="utf-8")
    loaded, data = yamlio._load_with_c_parser(text, yamlio.ScreenLoader)
    assert loaded
    assert repr(data) == pure_outcome(monkeypatch, text, yamlio.ScreenLoader)


def test_a_cached_screen_is_parsed_once_and_never_hides_a_change(tmp_path, monkeypatch):
    monkeypatch.setattr(yamlio, "screen_cache", tmp_path)
    monkeypatch.setattr(yamlio, "CACHED_SCREEN_CHARS", 1)
    parses = []
    original = yamlio._load_yaml_text
    monkeypatch.setattr(
        yamlio, "_load_yaml_text", lambda *args: parses.append(args) or original(*args)
    )
    screen = tmp_path / "screen.yaml"
    screen.write_text("items: [1, 2]\n", encoding="utf-8")
    first = yamlio.load_screen_yaml(screen)
    first["items"].append(3)
    assert yamlio.load_screen_yaml(screen) == {"items": [1, 2]}
    assert len(parses) == 1
    screen.write_text("items: [1, 9]\n", encoding="utf-8")
    assert yamlio.load_screen_yaml(screen) == {"items": [1, 9]}
    assert len(parses) == 2
    screen.write_text("items: [1]\nitems: [2]\n", encoding="utf-8")
    for _ in range(2):
        with pytest.raises(yamlio.LoadError, match="repeated key"):
            yamlio.load_screen_yaml(screen)
