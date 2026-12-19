"""Exercise the hosted observer with synthetic GitHub responses and no credentials."""

from pathlib import Path
from unittest.mock import Mock

import pytest
import yaml


def test_core_jobs_check_out_the_reported_commit():
    jobs = yaml.safe_load(Path(".github/workflows/ci.yml").read_text())["jobs"]
    # On pull_request, github.sha can include a base-only fix missing from the head.
    ref = "${{ github.event.pull_request.head.sha || github.sha }}"
    for name in ("content", "guard"):
        steps = jobs[name]["steps"]
        checkout, = [s for s in steps if s.get("uses", "").startswith("actions/checkout@")]
        assert checkout["with"]["ref"] == ref
        assert checkout["with"]["persist-credentials"] is False
    upload = jobs["content"]["steps"][-1]
    assert upload["with"]["name"] == "content-checks-" + ref


@pytest.fixture
def observer():
    workflow = yaml.safe_load(Path(".github/workflows/verify-core.yml").read_text())
    (step,) = workflow["jobs"]["publish"]["steps"]
    namespace = {"__name__": "test"}
    exec(step["run"], namespace)

    head = {"sha": "abc", "repo": {"id": 1}}
    base = {"sha": "def", "ref": "main", "repo": {"id": 1}}
    run = dict(
        id=42,
        run_attempt=2,
        event="pull_request",
        status="completed",
        conclusion="failure",
        name="Core CI",
        path=".github/workflows/ci.yml",
        workflow_id=7,
        head_repository={"id": 1},
        head_sha="abc",
        html_url="https://github.com/a/b/actions/runs/42",
        pull_requests=[dict(number=3, head=head, base=base)],
    )
    event = {"repository": {"id": 1}, "workflow_run": run}
    jobs = [
        dict(
            name=name,
            run_id=42,
            run_attempt=2,
            head_sha="abc",
            status="completed",
            conclusion="success",
        )
        for name in ("content", "guard")
    ]
    page = dict(jobs=jobs, total_count=2)
    responses = {
        "actions/workflows/ci.yml": {"id": 7},
        "actions/runs/42/attempts/2/jobs?per_page=100": page,
        "actions/runs/42": dict(run_attempt=2, status="completed"),
        "pulls/3": dict(state="open", head=head.copy(), base=base.copy()),
        **{
            f"contents/.github/workflows/ci.yml?ref={ref}": {"sha": "trusted"}
            for ref in ("abc", "def", "default")
        },
    }

    def observe():
        writes = Mock()

        def request(path, **fields):
            return writes(path, **fields) if fields else responses[path]

        namespace["publish"](event, request, "default")
        return writes.call_args_list

    return observe, run, jobs, responses


def test_both_statuses_target_pr_head_and_link_attempt(observer):
    observe, run, _, _ = observer
    calls = observe()
    assert [call.kwargs["context"] for call in calls] == ["verified-content", "verified-guard"]
    for call in calls:
        assert call.args == ("statuses/abc",)
        assert call.kwargs["state"] == "success"
        assert call.kwargs["target_url"] == run["html_url"] + "/attempts/2"
        assert "GitHub Actions" in call.kwargs["description"]


@pytest.mark.parametrize(
    "change",
    [{"conclusion": result} for result in ("failure", "skipped", "cancelled", "neutral", None)]
    + [
        {"name": "content-copy"},
        {"run_id": 43},
        {"run_attempt": 1},
        {"head_sha": "old"},
        {"status": "in_progress"},
    ],
)
def test_only_successful_matching_job_publishes(observer, change):
    observe, _, jobs, _ = observer
    jobs[0].update(change)
    (call,) = observe()
    assert call.kwargs["context"] == "verified-guard"


@pytest.mark.parametrize(
    "change",
    [
        {"event": "push"},
        {"status": "queued"},
        {"name": "Other"},
        {"path": "other.yml"},
        {"workflow_id": 8},
        {"head_repository": {"id": 2}},
        {"head_sha": "old"},
        {"pull_requests": []},
        {"pull_requests": [{}, {}]},
    ],
)
def test_reject_untrusted_run(observer, change):
    observe, run, _, _ = observer
    run.update(change)
    assert not observe()


@pytest.mark.parametrize(
    ("endpoint", "change"),
    [
        ("actions/runs/42", {"run_attempt": 3}),
        ("actions/runs/42/attempts/2/jobs?per_page=100", {"total_count": 101}),
        ("pulls/3", {"state": "closed"}),
        ("pulls/3", {"head": {"sha": "new"}}),
        ("pulls/3", {"head": {"sha": "abc", "repo": {"id": 2}}}),
        ("contents/.github/workflows/ci.yml?ref=abc", {"sha": "modified"}),
        ("contents/.github/workflows/ci.yml?ref=def", {"sha": "modified"}),
    ],
)
def test_reject_stale_or_incomplete_evidence(observer, endpoint, change):
    observe, _, _, responses = observer
    responses[endpoint].update(change)
    assert not observe()


def test_duplicate_job_cannot_verify(observer):
    observe, _, jobs, _ = observer
    jobs[1]["name"] = "content"
    assert not observe()
