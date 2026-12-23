"""Offline regressions for the desktop source snapshot and evidence checks."""

from __future__ import annotations

import hashlib
import re
import shlex
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DESKTOP_SCRIPT = REPO_ROOT / "tools" / "desktop-linux.sh"
WATCHED_DIRS = ("items", "reviews", "study-bc", "tools/apcy")


def shell_function(name: str) -> str:
    source = DESKTOP_SCRIPT.read_text(encoding="utf-8")
    start = re.search(rf"(?m)^{re.escape(name)}\(\) \{{\n", source)
    assert start is not None, f"could not find {name}() in desktop-linux.sh"
    following = re.search(r"(?m)^\w+\(\) \{\n", source[start.end() :])
    end = start.end() + following.start() if following else len(source)
    return source[start.start() : end]


def git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(cwd), *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def fixture_repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q")
    git(root, "config", "user.name", "Desktop test")
    git(root, "config", "user.email", "desktop-test@example.invalid")
    (root / "app/scripts/desktop-alpine").mkdir(parents=True)
    (root / "app/scripts/desktop-alpine/apk.lock").write_text("fixture lock\n")
    for directory in WATCHED_DIRS:
        target = root / directory
        target.mkdir(parents=True, exist_ok=True)
        (target / "tracked.txt").write_text("original\n")
    git(root, "add", ".")
    git(root, "commit", "-qm", "fixture baseline")
    git(root, "config", "status.showUntrackedFiles", "no")
    return root


def run_function(root: Path, function: str, *, extra: str = "") -> subprocess.CompletedProcess[str]:
    cache = root.parent / "cache"
    cache.mkdir(exist_ok=True)
    script = f"""set -euo pipefail
ROOT={shlex.quote(str(root))}
CACHE={shlex.quote(str(cache))}
HERE="$ROOT/app/scripts/desktop-alpine"
INPUTS_SHA=fixture
{function}
{extra}
"""
    return subprocess.run(["bash", "-c", script], capture_output=True, text=True)


def test_export_source_records_all_changes_when_untracked_status_is_hidden(
    tmp_path: Path,
) -> None:
    root = fixture_repo(tmp_path)
    expected: set[str] = set()
    for directory in WATCHED_DIRS:
        tracked = f"{directory}/tracked.txt"
        (root / tracked).write_text("modified\n")
        expected.add(f" M {tracked}")
        untracked = f"{directory}/new-file.txt"
        (root / untracked).write_text("new\n")
        expected.add(f"?? {untracked}")

    result = run_function(
        root,
        shell_function("export_source"),
        extra="export_source",
    )

    assert result.returncode == 0, result.stderr
    changed = (root.parent / "cache/src/CHANGED").read_text().splitlines()
    assert set(changed) == expected
    revision = (root.parent / "cache/src/REVISION").read_text().strip()
    assert revision == git(root, "rev-parse", "HEAD")


def test_step_evidence_rejects_changes_hidden_by_status_configuration(tmp_path: Path) -> None:
    root = fixture_repo(tmp_path)
    for directory in WATCHED_DIRS:
        (root / directory / "tracked.txt").write_text("modified\n")
        (root / directory / "untracked.txt").write_text("new\n")
    result = run_function(
        root,
        shell_function("step_evidence"),
        extra="APCY_DESKTOP_MATRIX=/tmp/matrix\nstep_evidence destination",
    )

    assert result.returncode != 0
    assert "release evidence requires the clean reviewed checkout" in result.stderr


def test_step_evidence_calls_evidence_tool_for_clean_checkout(tmp_path: Path) -> None:
    root = fixture_repo(tmp_path)
    marker = tmp_path / "evidence-called"
    node = tmp_path / "node"
    node.write_text(
        f"#!/bin/sh\nprintf '%s\\n' \"$@\" > {shlex.quote(str(marker))}\n"
    )
    node.chmod(0o755)

    result = run_function(
        root,
        shell_function("step_evidence"),
        extra=(
            f"NODE_BIN={shlex.quote(str(node))}\n"
            "APCY_DESKTOP_MATRIX=/tmp/matrix\nstep_evidence destination"
        ),
    )

    assert result.returncode == 0, result.stderr
    assert marker.read_text().splitlines() == [
        str(root / "app/scripts/desktop-alpine/release-evidence.mjs"),
        str(root.parent / "cache"),
        "/tmp/matrix/fedora45-release",
        "destination",
        git(root, "rev-parse", "HEAD"),
        hashlib.sha256(b"fixture lock\n").hexdigest(),
        "fixture",
    ]
