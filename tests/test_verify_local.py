import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "tools/verify_local.py"
PUBLISH = ("--publish", "--branch", "fix/example")


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PATH", f"{tmp_path}:{os.environ['PATH']}")
    monkeypatch.setenv("GH_TOKEN", "publisher-only")
    monkeypatch.setenv("GITHUB_TOKEN", "publisher-only")
    monkeypatch.setenv("HOME", str(tmp_path))
    subprocess.run(["git", "init", "-q"], check=True)
    Path("marker").write_text("clean")
    subprocess.run(["git", "add", "marker"], check=True)
    subprocess.run(
        ["git", "-c", "user.name=test", "-c", "user.email=test@example.org", "commit", "-qm", "a"],
        check=True,
    )
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    Path("marker").write_text("dirty")
    Path("tip").write_text(sha)
    for tool in ("make", "uv", "gh"):
        path = tmp_path / tool
        path.write_text("""#!/bin/sh
set -eu
dir=$(dirname "$0")
if [ "$(basename "$0")" = gh ]; then
    test "$GH_TOKEN" = publisher-only
    echo "$*" >> "$dir/api"
    case "$*" in
        *--method*) test ! -f "$dir/reject" ;;
        *) cat "$dir/tip"; if [ -f "$dir/move" ]; then echo moved > "$dir/tip"; fi ;;
    esac
    exit
fi
test -z "${GH_TOKEN-}${GITHUB_TOKEN-}"
test "$HOME" != "$dir"
test ! -e .git
test "$(cat marker)" = clean
echo "$*" >> "$dir/log"
case "$*" in
    setup|sync*) touch installed ;;
    *) test -f installed; echo changed > marker ;;
esac
if [ "$*" = "-k check" ]; then
    test "$PYTEST_ADDOPTS" = --junitxml=junit.xml
fi
test ! -f "$dir/$*"
""")
        path.chmod(0o755)
    return sha


def verify(*args):
    return subprocess.run([sys.executable, SCRIPT, *args], text=True, capture_output=True)


def test_default_is_offline_and_isolated(repo):
    result = verify()
    assert result.returncode == 0, result
    assert repo in result.stdout
    assert Path("log").read_text().splitlines() == [
        "setup",
        "-k check",
        "sync --locked",
        "run apcy guard",
    ]
    assert not Path("api").exists()


@pytest.mark.parametrize("failure", ["setup", "-k check", "sync --locked", "run apcy guard"])
def test_failure_never_publishes(repo, failure):
    Path(failure).touch()
    assert verify(*PUBLISH).returncode
    assert "sync --locked" in Path("log").read_text()
    assert not Path("api").exists()


def test_publish_requires_current_branch(repo):
    assert verify("--publish").returncode
    assert verify("missing", *PUBLISH).returncode
    assert not Path("api").exists()
    Path("tip").write_text("stale")
    assert verify(*PUBLISH).returncode
    assert "POST" not in Path("api").read_text()


def test_branch_moves_between_posts(repo):
    Path("move").touch()
    assert verify(*PUBLISH).returncode
    assert Path("api").read_text().count("POST") == 1


@pytest.mark.parametrize("reject", [True, False])
def test_publish_exact_commit(repo, reject):
    Path("tip").write_text(repo)
    if reject:
        Path("reject").touch()
    result = verify(repo, *PUBLISH)
    assert bool(result.returncode) == reject
    calls = Path("api").read_text().splitlines()
    contexts = ["verified-content"] if reject else ["verified-content", "verified-guard"]
    assert len(calls) == 2 * len(contexts)
    for i, context in enumerate(contexts):
        assert "/git/ref/heads/fix/example " in calls[2 * i]
        post = calls[2 * i + 1]
        assert f"POST repos/junepark678/ap-cybersecurity-prep/statuses/{repo} " in post
        assert f"state=success -f context={context} -f description=Local" in post
