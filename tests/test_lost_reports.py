"""A failure or a worker that xdist loses must still fail the run."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

CONFTEST = Path(__file__).with_name("conftest.py")

# The failure text cannot be sent as UTF-8. The sleep lets the other worker finish first.
UNSENDABLE_FAILURE = r"""
import time


def test_title_text():
    time.sleep(3)
    assert "cyber\ud800" == "cyber"
"""

KILLED_WHILE_COLLECTING = """
import os

if os.environ.get("PYTEST_XDIST_WORKER") == "gw1":
    os.kill(os.getpid(), 9)


def test_nothing():
    pass
"""


@pytest.mark.parametrize(
    "module", [UNSENDABLE_FAILURE, KILLED_WHILE_COLLECTING], ids=["report", "collection"]
)
def test_the_run_fails(tmp_path: Path, module: str) -> None:
    shutil.copy(CONFTEST, tmp_path)
    (tmp_path / "test_case.py").write_text(module, encoding="utf-8")
    # The outer run's options and worker name must not reach this one.
    env = {key: value for key, value in os.environ.items() if not key.startswith("PYTEST_")}
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-n", "2", "-p", "no:cacheprovider"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
        timeout=300,
    )
    assert result.returncode == pytest.ExitCode.INTERNAL_ERROR, result.stdout + result.stderr
