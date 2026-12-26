import os
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest
import verify_local
from verify_local import check, kept_templates, materialize, slot

SCRIPT = Path(__file__).resolve().parents[1] / "tools/verify_local.py"
PUBLISH = ("--publish", "--branch", "fix/example")


def git(*args, data=None):
    return subprocess.check_output(["git", *args], input=data).decode().strip()


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PATH", f"{tmp_path}:{os.environ['PATH']}")
    monkeypatch.setenv("GH_TOKEN", "publisher-only")
    monkeypatch.setenv("GITHUB_TOKEN", "publisher-only")
    monkeypatch.setenv("HOME", str(tmp_path))
    # `make test PYTEST_WORKERS=1` exports the variable to this run.
    monkeypatch.delenv("PYTEST_WORKERS", raising=False)
    git("init", "-q")
    git("config", "user.name", "test")
    git("config", "user.email", "test@example.org")
    Path("marker").write_text("clean")
    git("add", "marker")
    git("commit", "-qm", "a")
    sha = git("rev-parse", "HEAD")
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
        *git/ref/heads/other*) cat "$dir/tip-other" ;;
        *) cat "$dir/tip"; if [ -f "$dir/move" ]; then echo moved > "$dir/tip"; fi ;;
    esac
    exit
fi
echo "$*" >> "$dir/log"
test -z "${GH_TOKEN-}${GITHUB_TOKEN-}"
test "$HOME" != "$dir"
echo "$UV_PROJECT_ENVIRONMENT $UV_CACHE_DIR" >> "$dir/environments"
echo "$* ${APCY_TEMPLATE_CACHE-none}" >> "$dir/kept"
test ! -e .git
test "$(cat marker)" = clean
case "$*" in
    setup|sync*) touch installed ;;
    *) test -f installed; echo changed > marker ;;
esac
if [ "$*" = "-k check" ]; then
    test "$PYTEST_ADDOPTS" = --junitxml=junit.xml
    echo '<testsuites><testsuite time="12.5"/></testsuites>' > junit.xml
    echo "${PYTEST_WORKERS-default}" >> "$dir/workers"
    # Hold the job until the test lets it finish.
    if [ -f "$dir/hold" ]; then
        touch "$dir/started-$PPID"
        while [ -f "$dir/hold" ]; do sleep 0.05; done
    fi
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
    environments = set(Path("environments").read_text().splitlines())
    assert len(environments) == 1 and Path("workers").read_text() == "default\n"
    assert "    12.5  pytest, part of make -k check" in result.stdout


def test_proved_templates_stay_outside_the_trees_unless_the_run_is_cold(repo, tmp_path):
    place = str(tmp_path / ".cache/apcy-verify/templates")
    assert verify("--job", "content").returncode == 0
    assert Path("kept").read_text().splitlines() == [f"setup {place}", f"-k check {place}"]
    Path("kept").unlink()
    assert verify("--job", "content", "--cold").returncode == 0
    assert Path("kept").read_text().splitlines() == ["setup none", "-k check none"]


def test_old_and_surplus_proofs_are_removed(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    directory = kept_templates()
    ages = {"old.proof": 15, "new.proof": 1, "older.proof": 2, "left.tmp": 2, "writing.tmp": 0}
    for name, days in ages.items():
        (directory / name).write_bytes(b"x" * 10)
        then = time.time() - days * 86400 - 60
        os.utime(directory / name, (then, then))
    kept_templates()
    left = {p.name for p in directory.iterdir()}
    assert left == {"new.proof", "older.proof", "writing.tmp"}
    monkeypatch.setattr(verify_local, "KEPT_BYTES", 25)
    kept_templates()
    assert sorted(p.name for p in directory.iterdir()) == ["new.proof", "writing.tmp"]


def test_the_worker_count_reaches_the_content_job(repo, monkeypatch):
    monkeypatch.setenv("PYTEST_WORKERS", "1")
    assert verify("--job", "content").returncode == 0
    assert Path("workers").read_text() == "1\n"


def start(sha, branch, *args):
    command = [sys.executable, SCRIPT, sha, "--job", "content", "--publish", "--branch", branch]
    return subprocess.Popen([*command, *args], stdout=subprocess.PIPE, text=True)


def wait_for(condition):
    for _ in range(600):
        if condition():
            return
        time.sleep(0.05)
    raise AssertionError("timed out")


@pytest.mark.parametrize("slots", [1, 2])
def test_two_commits_verify_side_by_side_up_to_the_slot_count(repo, slots):
    Path("tip").write_text(repo)
    Path("marker").write_text("clean")
    git("commit", "--allow-empty", "-qm", "b")
    other = git("rev-parse", "HEAD")
    Path("tip-other").write_text(other)
    Path("hold").touch()
    first = start(repo, "fix/example", "--slots", str(slots))
    wait_for(lambda: list(Path().glob("started-*")))
    second = start(other, "other", "--slots", str(slots))
    if slots == 2:
        wait_for(lambda: len(list(Path().glob("started-*"))) == 2)
    else:
        assert second.stdout is not None
        wait_for(lambda: "Waiting for a free" in second.stdout.readline())
        assert len(list(Path().glob("started-*"))) == 1
    Path("hold").unlink()
    assert first.communicate(timeout=60) and second.communicate(timeout=60)
    assert (first.returncode, second.returncode) == (0, 0)
    posts = [line for line in Path("api").read_text().splitlines() if "--method POST" in line]
    assert sorted(line.split("/statuses/")[1].split()[0] for line in posts) == sorted([repo, other])


def test_a_run_counts_every_other_run_whatever_slots_it_asked_for(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    first, second = slot(2), slot(2)
    first.__enter__()
    second.__enter__()
    first.__exit__(None, None, None)
    started = threading.Event()

    def third():
        with slot(1):
            started.set()

    thread = threading.Thread(target=third, daemon=True)
    thread.start()
    assert not started.wait(2)
    second.__exit__(None, None, None)
    assert started.wait(30)
    thread.join()


@pytest.mark.parametrize("attributes", [".gitattributes", ".git/info/attributes"])
def test_attributes_cannot_hide_guard_inputs_or_change_blob_bytes(repo, attributes, capfd):
    files = {
        "guard.py": (SCRIPT.parent / "apcy/guard.py").read_bytes(),
        "sample.png": b"\x00\xff",
        "tokens": b"$Format:%H$\n$Id$\n",
        "nested/run": b"#!/bin/sh\n",
        "nested/space \t\nempty": b"",
    }
    Path("nested").mkdir()
    for name, data in files.items():
        Path(name).write_bytes(data)
    git("add", *files)
    git("update-index", "--chmod=+x", "nested/run")
    git("config", "filter.rewrite.smudge", "sed s/clean/changed/")
    rules = b"sample.png export-ignore\ntokens export-subst ident eol=crlf\nmarker filter=rewrite\n"
    Path(attributes).write_bytes(rules)
    if attributes == ".gitattributes":
        git("add", attributes)
        files[attributes] = rules
    git("commit", "-qm", "test attributes")

    sha = git("rev-parse", "HEAD")
    assert not check(sha, ("python3 guard.py",))
    assert "raster image outside allowed assets: sample.png" in capfd.readouterr().err

    root = Path("snapshot")
    materialize(sha, root)
    files["marker"] = b"clean"
    assert {str(p.relative_to(root)) for p in root.rglob("*")} == {*files, "nested"}
    for name, data in files.items():
        assert (root / name).read_bytes() == data
        assert (root / name).stat().st_mode == (0o100755 if name == "nested/run" else 0o100644)


def test_replaced_blob_is_ignored(repo):
    replacement = git("hash-object", "-w", "--stdin", data=b"changed")
    git("replace", git("rev-parse", "HEAD:marker"), replacement)
    result = verify()
    assert result.returncode == 0, result


@pytest.mark.parametrize(
    ("entry", "object_name"),
    [
        (b"120000 link", "HEAD:marker"),
        (b"160000 module", "HEAD"),
        (b"100664 marker", "HEAD:marker"),
        (b"100644 wrong-type", "HEAD^{tree}"),
        (b"100644 ../outside", "HEAD:marker"),
        (b"40000 .git", "HEAD^{tree}"),
    ],
)
def test_unsupported_tree_stops_before_jobs_or_publication(repo, entry, object_name):
    raw = entry + b"\0" + bytes.fromhex(git("rev-parse", object_name))
    tree = git("hash-object", "--literally", "-w", "-t", "tree", "--stdin", data=raw)
    sha = git("commit-tree", tree, "-m", "unsupported")
    Path("tip").write_text(sha)
    result = verify(sha, *PUBLISH)
    assert result.returncode
    assert not Path("log").exists()
    assert not Path("api").exists()


@pytest.mark.parametrize(
    ("job", "commands"),
    [("content", ["setup", "-k check"]), ("guard", ["sync --locked", "run apcy guard"])],
)
def test_single_job_publishes_only_its_own_success(repo, job, commands):
    result = verify("--job", job, *PUBLISH)
    assert result.returncode == 0, result
    assert Path("log").read_text().splitlines() == commands
    read, post = Path("api").read_text().splitlines()
    assert "/git/ref/heads/fix/example " in read
    assert f"/statuses/{repo} " in post
    assert f"state=success -f context=verified-{job} " in post


@pytest.mark.parametrize("job", ["content", "guard"])
def test_single_job_failure_never_publishes(repo, job):
    Path("-k check" if job == "content" else "run apcy guard").touch()
    assert verify("--job", job, *PUBLISH).returncode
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
