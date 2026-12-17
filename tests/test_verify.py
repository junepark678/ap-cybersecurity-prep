import subprocess
import sys

import pytest
import yaml
from apcy.verify import verify_path
from apcy.yamlio import load_yaml
from helpers import FIXTURES, copy_fixture, edit_yaml


def run_verify(path):
    return subprocess.run(
        [sys.executable, "-m", "apcy.cli", "verify", str(path)],
        capture_output=True,
        text=True,
        check=False,
        env={"PYTHONPATH": "tools", "PATH": ""},
    )


def test_fixtures_verify_through_cli():
    result = run_verify(FIXTURES)
    assert result.returncode == 0, result.stderr
    assert "8 script-verified, 60 conceptual" in result.stdout
    assert "Conceptual items:\n" in result.stdout
    assert "  fx-mini-q01\n" in result.stdout
    assert "  fx-mini-q03\n" not in result.stdout


@pytest.mark.parametrize(
    ("defect", "message"),
    [
        ("wrong-key", "computed A but key is B"),
        ("two-matches", "not unique (matches: A, B)"),
        ("zero-matches", "not unique (matches: none)"),
        ("unknown-hook", "unknown verification hook 'unknown'"),
        ("missing-hook", "'hook' is a required property"),
    ],
)
def test_seeded_verification_errors(tmp_path, defect, message):
    root = copy_fixture(tmp_path)

    def change(item):
        if defect == "wrong-key":
            item["key"] = "B"
        elif defect == "two-matches":
            item["options"]["B"] = item["options"]["A"].copy()
        elif defect == "zero-matches":
            item["options"]["A"] = [{"type": "paragraph", "text": "8"}]
        elif defect == "unknown-hook":
            item["verification"]["hook"] = "unknown"
        else:
            del item["verification"]["hook"]

    edit_yaml(root / "items/q03.yaml", change)
    result = run_verify(root)
    assert result.returncode == 1
    assert "fx-mini-q03" in result.stderr
    assert message in result.stderr
    assert "0 script-verified, 7 conceptual" in result.stdout


def test_options_follow_printed_letters_after_reordering(tmp_path, monkeypatch):
    root = copy_fixture(tmp_path)
    from apcy.verify_hooks import HOOKS

    original = HOOKS["fixture.log-line"]

    def observed(item):
        # The serialized map will be D-C-B-A. The hook sees the displayed A-D order.
        assert [option[0]["text"] for option in item.options] == ["4", "2", "3", "1"]
        assert not hasattr(item, "key")
        return original(item)

    monkeypatch.setitem(HOOKS, "fixture.log-line", observed)

    def reorder(item):
        options = item["options"]
        options["A"], options["D"] = options["D"], options["A"]
        item["options"] = dict(reversed(list(options.items())))
        item["key"] = "D"

    edit_yaml(root / "items/q03.yaml", reorder)
    report = verify_path(root)
    assert report.errors == []
    assert report.verified == 1


def test_hook_uses_referenced_stimulus(tmp_path):
    root = copy_fixture(tmp_path)
    path = root / "items/q03.yaml"
    stimulus = root / "stimuli/fx-mini-s02.yaml"
    template = load_yaml(root / "stimuli/fx-mini-s01.yaml")

    def share(item):
        template.update(id=stimulus.stem, kind="log", blocks=item["stimulus"]["blocks"])
        stimulus.write_text(yaml.safe_dump(template, sort_keys=False), encoding="utf-8")
        item.update(stimulus={"ref": stimulus.stem}, set_id=stimulus.stem)

    edit_yaml(path, share)
    report = verify_path(root)
    assert report.errors == []
    assert report.verified == 1
    edit_yaml(stimulus, lambda s: s["blocks"][0]["rows"].reverse())
    assert verify_path(root).verified == 1
    stimulus.unlink()
    assert any(
        "fx-mini-q03" in error and "missing stimulus" in error for error in verify_path(root).errors
    )


def test_verify_rejects_directory_without_exam(tmp_path):
    result = run_verify(tmp_path)
    assert result.returncode == 1
    assert "no exam record directories found" in result.stderr
