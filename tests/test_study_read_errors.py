"""Filesystem diagnostics at the study guide entry points."""

import errno
import os
import sys
from pathlib import Path

import pytest
from apcy.cli import main
from apcy.study import validate_guide
from apcy.study_glossary import render_glossary


@pytest.fixture(params=["missing", "directory", "permission", "dangling"])
def unreadable_guide(tmp_path: Path, request: pytest.FixtureRequest) -> tuple[Path, str, str]:
    path = tmp_path / "study/guides/unit-1.md"
    path.parent.mkdir(parents=True)
    case = request.param
    code = errno.ENOENT
    if case == "directory":
        path.mkdir()
        code = errno.EISDIR
    elif case == "permission":
        if os.geteuid() == 0:
            pytest.skip("root can read a mode-000 file")
        path.write_text("# Test\n", encoding="utf-8")
        path.chmod(0)
        code = errno.EACCES
        request.addfinalizer(lambda: path.chmod(0o644))
    elif case == "dangling":
        path.symlink_to("absent.md")
    return path, os.strerror(code), case


def invoke_cli(monkeypatch: pytest.MonkeyPatch, *args: str) -> int:
    monkeypatch.setattr(sys, "argv", ["apcy", *args])
    with pytest.raises(SystemExit) as exit_info:
        main()
    return exit_info.value.code


@pytest.mark.parametrize(
    "action", ["lint", "coverage", "run-examples", "index", "index-check", "linked-lint"]
)
def test_study_cli_reports_guide_os_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    unreadable_guide: tuple[Path, str, str],
    action: str,
) -> None:
    path, diagnostic, case = unreadable_guide
    monkeypatch.chdir(tmp_path)
    if action == "linked-lint":
        source = tmp_path / "source.md"
        source.write_text(
            "---\nunit: 1\ntitle: Source\ntopics: []\n---\n[Target](study/guides/unit-1.md#test)\n",
            encoding="utf-8",
        )
        args = ["lint", str(source)]
    elif action.startswith("index"):
        framework = tmp_path / "specs/framework"
        framework.mkdir(parents=True)
        (framework / "unit-1.yaml").write_text(
            "unit: {id: 1, suggested_periods: 1}\n", encoding="utf-8"
        )
        args = ["index", "--check"] if action == "index-check" else ["index"]
    else:
        # A directory scan exercises the original R17 path. An absent entry
        # can only be passed explicitly.
        args = [action, str(path if case == "missing" else path.parent)]
    assert invoke_cli(monkeypatch, "study", *args) == 1
    errors = capsys.readouterr().err
    assert str(path) in errors
    assert diagnostic in errors
    assert "broken fragment" not in errors
    assert "Traceback" not in errors


def test_validate_guide_reports_os_error(unreadable_guide: tuple[Path, str, str]) -> None:
    path, diagnostic, _ = unreadable_guide
    errors = validate_guide(path, set(), set())
    assert len(errors) == 1
    assert str(path) in errors[0]
    assert diagnostic in errors[0]


def test_glossary_reports_guide_os_error(
    tmp_path: Path, unreadable_guide: tuple[Path, str, str]
) -> None:
    path, diagnostic, _ = unreadable_guide
    framework = tmp_path / "specs/framework"
    framework.mkdir(parents=True)
    (framework / "unit-1.yaml").write_text("terms: []\n", encoding="utf-8")
    with pytest.raises(ValueError, match=diagnostic) as error:
        render_glossary(tmp_path)
    assert str(path) in str(error.value)


def test_dupes_reports_guide_os_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    unreadable_guide: tuple[Path, str, str],
) -> None:
    path, diagnostic, case = unreadable_guide
    monkeypatch.chdir(tmp_path)
    target = path if case == "missing" else path.parent
    assert invoke_cli(monkeypatch, "dupes", "--cross-bank", "--guides", str(target)) == 1
    errors = capsys.readouterr().err
    assert str(path) in errors
    assert diagnostic in errors


def test_pdf_study_reports_guide_os_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    unreadable_guide: tuple[Path, str, str],
) -> None:
    path, diagnostic, _ = unreadable_guide
    study = path.parent.parent
    for name in ("plan", "checklist", "glossary"):
        (study / f"{name}.md").write_text(f"# {name}\n", encoding="utf-8")
    assert invoke_cli(monkeypatch, "render", str(study), "-o", str(tmp_path / "pdf")) == 1
    captured = capsys.readouterr()
    assert str(path) in captured.out + captured.err
    assert diagnostic in captured.out + captured.err
