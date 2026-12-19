"""Exercise the dispatch, shell pipelines and Desktop trust boundary offline."""

import json
import os
import re
import subprocess
from pathlib import Path
from unittest.mock import Mock, call

import pytest
from apcy.yamlio import load_yaml

WORKFLOW = load_yaml(Path(".github/workflows/release.yml"))
JOB = WORKFLOW["jobs"]["release"]
STEPS = {step["id"]: step for step in JOB["steps"] if "id" in step}
SHA = "a" * 40
CANDIDATES = {f"exam-{n}": str(n) * 64 for n in range(1, 6)}


def test_read_only_dispatch_and_evidence():
    triggers = WORKFLOW["on"]
    assert set(triggers) == {"workflow_dispatch"}
    inputs = triggers["workflow_dispatch"]["inputs"]
    assert set(inputs) == {"mode", "desktop_run_id"}
    assert inputs["mode"]["default"] == "fixture"
    assert inputs["mode"]["options"] == ["fixture", "final"]
    assert WORKFLOW["permissions"] == {"actions": "read", "contents": "read"}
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
    assert STEPS["desktop"]["if"] == "inputs.mode == 'final'"
    assert STEPS["desktop"]["env"]["APCY_SWEEP_CANDIDATES"] == "${{ vars.APCY_SWEEP_CANDIDATES }}"
    assert "vars.APCY_SWEEP_CANDIDATES" in STEPS["check"]["env"]["APCY_SWEEP_CANDIDATES"]
    assert STEPS["render"]["env"]["PROOFS"] == STEPS["check"]["env"]["PROOFS"]
    assert STEPS["desktop"]["env"]["DESKTOP"] == STEPS["check"]["env"]["DESKTOP"]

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


@pytest.fixture
def dispatch(tmp_path, monkeypatch):
    event = tmp_path / "event.json"
    event.write_text(json.dumps({"repository": {"id": 1, "default_branch": "main", "fork": False}}))
    env = {
        "GITHUB_REPOSITORY": "owner/repo",
        "GITHUB_REF": "refs/heads/main",
        "GITHUB_SHA": SHA,
        "GITHUB_EVENT_PATH": str(event),
        "APCY_SWEEP_CANDIDATES": json.dumps(CANDIDATES),
        "DESKTOP_RUN_ID": "23",
        "DESKTOP": str(tmp_path / "desktop"),
    }
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    run = dict(
        id=23, workflow_id=7, path=".github/workflows/desktop.yml", event="push",
        repository={"id": 1}, head_repository={"id": 1}, head_branch="main", head_sha=SHA,
        status="completed", conclusion="success", run_attempt=1,
    )
    latest = run.copy()
    responses = iter([{"id": 7}, run, latest])
    api = Mock(side_effect=lambda args: json.dumps(next(responses)))
    download = Mock()
    monkeypatch.setattr(subprocess, "check_output", api)
    monkeypatch.setattr(subprocess, "run", download)

    def execute():
        exec(STEPS["desktop"]["run"], {})

    return execute, run, latest, api, download


@pytest.mark.parametrize("event", ["push", "workflow_dispatch"])
def test_exact_desktop_artifacts_only(dispatch, tmp_path, event):
    execute, run, latest, api, download = dispatch
    run["event"] = latest["event"] = event
    execute()
    assert api.call_args_list == [
        call(["gh", "api", f"repos/owner/repo/actions/{path}"])
        for path in ("workflows/desktop.yml", "runs/23", "runs/23")
    ]
    names = [f"desktop-{SHA}-{p}" for p in ("Linux-x86_64", "macOS-universal", "Windows-x86_64")]
    assert download.call_args_list == [
        call(
            ["gh", "run", "download", "23", "--repo", "owner/repo",
             "--name", name, "--dir", tmp_path / "desktop" / name],
            check=True,
        )
        for name in names
    ]


@pytest.mark.parametrize("change", [
    {"id": 24}, {"workflow_id": 8}, {"path": ".github/workflows/other.yml"},
    {"event": "pull_request"}, {"event": "pull_request_target"}, {"repository": {"id": 2}},
    {"head_repository": None}, {"head_repository": {"id": 2}}, {"head_branch": "feature"},
    {"head_sha": "b" * 40}, {"status": "in_progress"}, {"conclusion": "failure"},
])
def test_reject_untrusted_run_before_download(dispatch, change):
    execute, run, _, _, download = dispatch
    run.update(change)
    with pytest.raises(SystemExit):
        execute()
    download.assert_not_called()


def test_reject_rerun_during_download(dispatch):
    execute, _, latest, _, _ = dispatch
    latest["run_attempt"] += 1
    with pytest.raises(SystemExit, match="changed"):
        execute()


def test_missing_desktop_artifact_stops_download(dispatch):
    execute, _, _, _, download = dispatch
    download.side_effect = subprocess.CalledProcessError(1, "gh")
    with pytest.raises(subprocess.CalledProcessError):
        execute()
    download.assert_called_once()


def test_no_final_dispatch_on_fork(dispatch):
    execute, _, _, api, _ = dispatch
    event = Path(os.environ["GITHUB_EVENT_PATH"])
    event.write_text(json.dumps({"repository": {"id": 1, "default_branch": "main", "fork": True}}))
    with pytest.raises(SystemExit):
        execute()
    api.assert_not_called()


@pytest.mark.parametrize(("key", "value"), [
    ("GITHUB_REF", "refs/tags/main"),
    ("DESKTOP_RUN_ID", ""),
    ("DESKTOP_RUN_ID", "23/../24"),
    ("APCY_SWEEP_CANDIDATES", ""),
    ("APCY_SWEEP_CANDIDATES", "{}"),
    ("APCY_SWEEP_CANDIDATES", "bad JSON"),
    ("APCY_SWEEP_CANDIDATES", json.dumps({**CANDIDATES, "exam-1": "2" * 64})),
    ("APCY_SWEEP_CANDIDATES", '{"exam-1":"0",' + json.dumps(CANDIDATES)[1:]),
])
def test_invalid_final_inputs_stop_before_api(dispatch, monkeypatch, key, value):
    execute, _, _, api, _ = dispatch
    monkeypatch.setenv(key, value)
    with pytest.raises(SystemExit):
        execute()
    api.assert_not_called()


def shell_step(step, tmp_path, mode, fail=""):
    # Simulate the explicit GitHub Actions bash shell, including its pipeline semantics.
    env = dict(os.environ, RUNNER_TEMP=str(tmp_path), MODE=mode, FAIL=fail,
               PROOFS=str(tmp_path / "proofs"), DESKTOP=str(tmp_path / "desktop"))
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


@pytest.mark.parametrize("mode", ["fixture", "final"])
def test_render_and_release_commands(tmp_path, mode):
    result = shell_step("render", tmp_path, mode)
    assert result.returncode == 0, result.stderr
    proofs = tmp_path / "proofs"
    exams = ["fx-full"] if mode == "fixture" else [f"exam-{n}" for n in range(1, 6)]
    assert result.stdout.splitlines() == [
        "build -t apcy-pdf -f .github/pdf.Dockerfile .github",
        *[
            f"run --rm -v {Path.cwd()}:/src:ro -v {proofs}/{name}:/out/{name} "
            f"-e TARGET={'study' if name == 'study' else 'exam'} -e EXAM={name} "
            "apcy-pdf bash .github/qualify-pdf.sh"
            for name in [*exams, "study"]
        ],
    ]
    result = shell_step("check", tmp_path, mode)
    assert result.returncode == 0, result.stderr
    final = " --final" if mode == "final" else ""
    desktop = f" --desktop {tmp_path}/desktop" if mode == "final" else ""
    assert (tmp_path / "release-check.log").read_text().splitlines() == [
        f"run apcy release build --proofs {proofs}{final}{desktop}",
        f"run apcy release check build/release.zip --proofs {proofs}{final}",
    ]


@pytest.mark.parametrize("failure", ["render", "build", "check", "changes"])
def test_tee_keeps_diagnostics_and_propagates_failure(tmp_path, failure):
    step = "render" if failure == "render" else "check"
    result = shell_step(step, tmp_path, "fixture", failure)
    assert result.returncode != 0
    log = "render-check.log" if step == "render" else "release-check.log"
    assert (tmp_path / log).read_text() == result.stdout != ""
    if failure == "build":
        assert "release check" not in result.stdout
    if failure == "changes":
        assert "README.md" in result.stdout
