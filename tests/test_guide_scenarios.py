"""The exam scenario gates also cover the student-facing Markdown guides."""

import shutil
from pathlib import Path

import pytest
from apcy.content_lint import check_registry, safety

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def guide(tmp_path):
    shutil.copytree(ROOT / "registry", tmp_path / "registry")
    shutil.copytree(ROOT / "schemas", tmp_path / "schemas")
    path = tmp_path / "study/guides/nested/unit-1.md"
    path.parent.mkdir(parents=True)
    return path


@pytest.mark.parametrize(
    "body",
    [
        "A packet from **8.8**.8.8 arrived.",
        "[Portal](https://outside.co/)",
        "[link][ref]\n\n[ref]: https://outside.co/",
        "![outside.co](../assets/test.svg)",
        "~~~text\nHost: outside.co\n~~~",
        "    host=outside.co",
        "Use `host=outside.co` here.",
        "---\ntitle: outside.co\n---\nText",
    ],
)
def test_guide_rejects_external_artifacts(tmp_path, guide, body, capsys):
    guide.write_text(body)
    for gate in (check_registry, safety):
        assert gate(tmp_path) == 1
        message = capsys.readouterr().err
        assert "study/guides/nested/unit-1.md" in message
        assert "line " in message
        assert "outside.co" in message or "8.8.8.8" in message


def test_guide_owns_only_study_artifacts(tmp_path, guide, capsys):
    guide.write_text("~~~text\nhost=host-a src=192.0.2.9\n~~~")
    assert safety(tmp_path) == 0
    assert check_registry(tmp_path) == 1
    message = capsys.readouterr().err
    assert "fixtures" in message and "study" in message
    assert "host-a" in message and "192.0.2.9" in message


def test_guide_accepts_registered_examples_and_local_links(tmp_path, guide):
    guide.write_text(
        "# Example [coverage: LO-1.1.A, EK-1.1.A.1]\n\n"
        "Mira Vale at Pinecross Library reads [a diagram](../assets/network.svg).\n\n"
        "~~~text\nhost=desk-01 user=mvale src=10.42.0.1\n~~~\n\n"
        "[Portal](https://pinecross.test/)"
    )
    assert check_registry(tmp_path) == safety(tmp_path) == 0
