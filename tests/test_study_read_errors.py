"""Filesystem diagnostics at the study guide entry points."""

import errno
import os
import signal
import subprocess
import sys
from pathlib import Path

import pytest
from apcy.cli import main
from apcy.study import validate_guide
from apcy.study_glossary import render_glossary
from apcy.yamlio import LoadError, LoadErrorKind, guide_stat

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def prevent_blocking_reads():
    def timeout(_signum, _frame):
        pytest.fail("guide read blocked")

    previous = signal.signal(signal.SIGALRM, timeout)
    signal.alarm(20)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)


@pytest.fixture(params=["missing", "directory", "permission", "dangling", "loop", "fifo"])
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
    elif case == "loop":
        path.symlink_to(path.name)
        code = errno.ELOOP
    elif case == "fifo":
        os.mkfifo(path)
        return path, "not a regular file", case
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


@pytest.mark.parametrize("case", ["loop", "fifo"])
@pytest.mark.parametrize("command", ["run-examples", "lint", "dupes"])
def test_explicit_special_guide_reports_os_error(tmp_path: Path, case: str, command: str) -> None:
    path = tmp_path / "unit-1.md"
    if case == "loop":
        path.symlink_to(path.name)
        diagnostic = os.strerror(errno.ELOOP)
    else:
        os.mkfifo(path)
        diagnostic = "not a regular file"

    args = ["dupes", "--cross-bank", "--guides"] if command == "dupes" else ["study", command]
    result = subprocess.run(
        [sys.executable, "-m", "apcy.cli", *args, str(path)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    assert result.returncode == 1
    assert str(path) in result.stderr
    assert diagnostic in result.stderr
    assert "Traceback" not in result.stderr


@pytest.mark.parametrize("command", ["run-examples", "dupes"])
def test_markdown_named_directory_discovers_guides(tmp_path: Path, command: str) -> None:
    directory = tmp_path / "unit-draft.md"
    directory.mkdir()
    (directory / "unit-1.md").write_text(
        "**Check yourself**\n\n1. Which log records an error?\n", encoding="utf-8"
    )
    if command == "dupes":
        args = ["dupes", "--cross-bank", str(ROOT / "exams/fixtures/fx-mini"), "--guides"]
    else:
        args = ["study", "run-examples"]
    result = subprocess.run(
        [sys.executable, "-m", "apcy.cli", *args, str(directory)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert not result.stderr
    if command == "dupes":
        assert "guide questions=1" in result.stdout
    else:
        assert "study run-examples passed" in result.stdout


def test_linked_lint_rejects_encoded_nul(tmp_path, monkeypatch, capsys):
    source = tmp_path / "source.md"
    source.write_text(
        "---\nunit: 1\ntitle: Source\ntopics: []\n---\n[Here](n%00ul.md#test)\n",
        encoding="utf-8",
    )
    monkeypatch.chdir(tmp_path)
    assert invoke_cli(monkeypatch, "study", "lint", str(source)) == 1
    errors = capsys.readouterr().err
    assert "broken link or image: n%00ul.md" in errors
    assert "\x00" not in errors
    assert "Traceback" not in errors


def test_guide_stat_classifies_nul_path(tmp_path):
    with pytest.raises(LoadError, match="embedded null") as error:
        guide_stat(tmp_path / "n\x00ul.md")
    assert error.value.kind == LoadErrorKind.OS


def test_dupes_reports_failed_guide_only_once(tmp_path, monkeypatch, capsys):
    path = tmp_path / "bad/unit-1.md"
    path.parent.mkdir()
    path.write_bytes(b"# Guide\n\xff")
    monkeypatch.chdir(tmp_path)
    assert invoke_cli(
        monkeypatch, "dupes", "--cross-bank", "--guides", str(path.parent), "--guides", str(path)
    ) == 1
    errors = capsys.readouterr().err
    assert errors.count(f"{path}:2: cannot decode UTF-8 at byte offset 8") == 1
    assert "Traceback" not in errors
