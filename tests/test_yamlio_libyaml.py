"""libyaml must give the data and diagnostics of PyYAML's own parser."""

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
            # PyYAML takes half a minute to read the SAT screen.
            if path == ROOT / "reviews/sat/batch/screen.yaml":
                continue
            text = path.read_text(encoding="utf-8")
            assert outcome(text, yamlio.StrictLoader) == pure_outcome(
                monkeypatch, text, yamlio.StrictLoader
            ), path
            checked += 1
    assert checked > 1000
