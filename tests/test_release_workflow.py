"""Exercise the optional fixture dispatch and its shell pipelines offline."""

import os
import re
import subprocess
from pathlib import Path

import pytest
from apcy.yamlio import load_yaml

WORKFLOW = load_yaml(Path(".github/workflows/release.yml"))
JOB = WORKFLOW["jobs"]["release"]
STEPS = {step["id"]: step for step in JOB["steps"] if "id" in step}


def test_read_only_dispatch_and_evidence():
    triggers = WORKFLOW["on"]
    assert set(triggers) == {"workflow_dispatch"}
    assert triggers["workflow_dispatch"] is None
    assert WORKFLOW["permissions"] == {"contents": "read"}
    assert JOB["runs-on"] == "ubuntu-24.04"
    assert JOB["env"]["MODE"] == "fixture"
    assert "permissions" not in JOB
    assert JOB["defaults"]["run"]["shell"] == "bash"  # -e -o pipefail
    assert JOB["env"]["UV_LOCKED"] == "1"
    actions = [step for step in JOB["steps"] if "uses" in step]
    assert all(re.search(r"@[a-f0-9]{40}$", step["uses"]) for step in actions)
    assert actions[0]["with"]["persist-credentials"] is False
    assert actions[1]["with"]["node-version-file"] == "app/.node-version"
    assert STEPS["scanner"]["run"] == "node --test app/scripts/release-no-python.test.mjs"
    assert "if" not in STEPS["scanner"]
    assert JOB["steps"].index(STEPS["scanner"]) < JOB["steps"].index(STEPS["check"])
    assert set(STEPS) == {"scanner", "render", "check"}
    assert STEPS["render"]["env"] == STEPS["check"]["env"]
    assert all("download-artifact@" not in step["uses"] for step in actions)

    evidence, archive = [s for s in actions if s["uses"].startswith("actions/upload-artifact@")]
    assert evidence["if"] == "always()"
    assert evidence["with"]["path"].splitlines() == [
        "${{ runner.temp }}/release-check.log",
        "${{ runner.temp }}/render-check.log",
        "${{ runner.temp }}/proofs/",
    ]
    assert archive["if"] == "success() && steps.check.outcome == 'success'"
    assert archive["with"]["path"] == "build/release.zip"
    assert archive["with"]["if-no-files-found"] == "error"


def shell_step(step, tmp_path, fail=""):
    # Simulate the explicit GitHub Actions bash shell, including its pipeline semantics.
    env = dict(os.environ, RUNNER_TEMP=str(tmp_path), MODE=JOB["env"]["MODE"], FAIL=fail,
               PROOFS=str(tmp_path / "proofs"))
    stubs = """
    docker() { echo "$*"; [[ "$FAIL" != render ]]; }
    export -f docker
    uv() { echo "$*" >&2; [[ "$4" != "$FAIL" ]]; }
    git() {
        [[ "$*" == 'status --porcelain' ]]
        if [[ "$FAIL" == changes ]]; then echo ' M README.md'; fi
    }
    """
    return subprocess.run(
        ["bash", "-eo", "pipefail", "-c", stubs + STEPS[step]["run"]],
        env=env, capture_output=True, text=True,
    )


def test_render_and_release_commands(tmp_path):
    result = shell_step("render", tmp_path)
    assert result.returncode == 0, result.stderr
    proofs = tmp_path / "proofs"
    exams = ["fx-full"]
    assert result.stdout.splitlines() == [
        "build -t apcy-pdf -f .github/pdf.Dockerfile .github",
        *[
            f"run --rm -v {Path.cwd()}:/src:ro -v {proofs}/{name}:/out/{name} "
            f"-e TARGET={'study' if name == 'study' else 'exam'} -e EXAM={name} "
            "apcy-pdf bash .github/qualify-pdf.sh"
            for name in [*exams, "study"]
        ],
    ]
    result = shell_step("check", tmp_path)
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "release-check.log").read_text().splitlines() == [
        f"run apcy release build --proofs {proofs}",
        f"run apcy release check build/release.zip --proofs {proofs}",
    ]


@pytest.mark.parametrize("failure", ["render", "build", "check", "changes"])
def test_tee_keeps_diagnostics_and_propagates_failure(tmp_path, failure):
    step = "render" if failure == "render" else "check"
    result = shell_step(step, tmp_path, failure)
    assert result.returncode != 0
    log = "render-check.log" if step == "render" else "release-check.log"
    assert (tmp_path / log).read_text() == result.stdout != ""
    if failure == "build":
        assert "release check" not in result.stdout
    if failure == "changes":
        assert "README.md" in result.stdout
