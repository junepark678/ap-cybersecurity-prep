"""Run with PROOFS set as in docs/release-check.md and
`uv run pytest -s tools/verify_readme_commands.py` from the repository root.

Kept outside the default pytest suite because make check runs that suite.
The fast README test compares the fences to these fixed scripts. Never
execute shell text extracted from Markdown.
"""

import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
COMMANDS = {
    "check": """make setup
make check
""",
    "print": """out=$(mktemp -d)
echo "$out"
uv run apcy compile exams/exam-1 -o "$out/exam-1"
uv run apcy compile exams/exam-1 -o "$out/exam-1" --check
uv run apcy render exams/exam-1 -o "$out/pdf"
uv run apcy render exams/exam-1 -o "$out/pdf" --check
""",
    "fixture": """out=$(mktemp -d)
echo "$out"
uv run apcy release build --proofs "$PROOFS" --output "$out/release"
uv run apcy release check "$out/release.zip" --proofs "$PROOFS"
""",
}


@pytest.mark.parametrize("example", COMMANDS)
def test_readme_commands(example, tmp_path):
    if example == "fixture":
        assert os.environ.get("PROOFS"), "Set PROOFS to the fixture proof root"
    subprocess.run(
        ["bash", "-eu", "-c", COMMANDS[example]],
        cwd=ROOT,
        env={**os.environ, "TMPDIR": str(tmp_path)},
        check=True,
    )
