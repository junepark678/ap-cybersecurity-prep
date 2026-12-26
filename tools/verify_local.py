"""Run Core CI locally for a trusted commit. See docs/local-verification.md."""

import argparse
import contextlib
import fcntl
import hashlib
import os
import re
import shlex
import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import quote

REPO = "repos/junepark678/ap-cybersecurity-prep"
JOBS = {
    "content": ("make setup", "make -k check"),
    "guard": ("uv sync --locked", "uv run apcy guard"),
}
KEPT_DAYS = 14  # a proved template that no run has read for this long goes
KEPT_BYTES = 1 << 30


def run(*args, **kwargs):
    print("+", shlex.join(args), flush=True)
    result = subprocess.run(args, **kwargs)
    print(f"exit {result.returncode}", flush=True)
    return result


def output(*args):
    result = run(*args, stdout=subprocess.PIPE, text=True)
    result.check_returncode()
    return result.stdout.strip()


def read_object(git, oid, kind):
    """Read one raw object from cat-file --batch and check its type and Git ID."""
    git.stdin.write(f"{oid}\n".encode())
    git.stdin.flush()
    header = git.stdout.readline().split()
    if len(header) != 3 or header[:2] != [oid.encode(), kind.encode()]:
        raise ValueError(f"Expected {kind} {oid}, got {header!r}")
    data = git.stdout.read(int(header[2]))
    digest = hashlib.sha1(f"{kind} {len(data)}\0".encode())
    digest.update(data)
    if git.stdout.read(1) != b"\n" or digest.hexdigest() != oid:
        raise ValueError(f"Invalid {kind} {oid}")
    return data


def write_tree(git, oid, directory):
    """Use raw tree entries because ls-tree normalizes nonstandard file modes."""
    tree = read_object(git, oid, "tree")
    directory.mkdir()
    directory.chmod(0o755)
    names = set()
    offset = 0
    while offset < len(tree):
        # Each entry is mode SP name NUL followed by a 20-byte SHA-1 object ID.
        end = tree.index(b"\0", offset)
        mode, name = tree[offset:end].split(b" ", 1)
        offset = end + 21
        child = tree[end + 1 : offset].hex()
        if offset > len(tree) or name.lower() in (b"", b".", b"..", b".git") or b"/" in name:
            raise ValueError(f"Invalid tree entry {name!r} in {oid}")
        names.add(name)
        path = directory / os.fsdecode(name)
        if mode == b"40000":
            write_tree(git, child, path)
        elif mode in (b"100644", b"100755"):
            data = read_object(git, child, "blob")
            with path.open("xb") as target:
                target.write(data)
            path.chmod(int(mode, 8) & 0o777)
            if path.lstat().st_mode != int(mode, 8) or path.read_bytes() != data:
                raise ValueError(f"File differs from commit: {path}")
        else:
            raise ValueError(f"Unsupported Git mode {mode!r} for {path}")
    if set(os.listdir(os.fsencode(directory))) != names:
        raise ValueError(f"Directory entries differ from commit: {directory}")


def materialize(sha, root):
    if os.name != "posix":
        raise ValueError("Local verification requires POSIX paths and permissions")
    cmd = ("git", "--no-replace-objects", "cat-file", "--batch")
    print("+", shlex.join(cmd), flush=True)
    with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as git:
        commit = read_object(git, sha, "commit")
        tree = commit.partition(b"\n")[0]
        if not re.fullmatch(rb"tree [0-9a-f]{40}", tree):
            raise ValueError(f"Invalid tree in commit {sha}")
        write_tree(git, tree[5:].decode(), root)
        git.stdin.close()
        status = git.wait()
        print(f"exit {status}", flush=True)
        if status:
            raise subprocess.CalledProcessError(status, cmd)


def locked(path, flags=fcntl.LOCK_EX):
    """Open ``path`` and lock it until it is closed."""
    lock = path.open("a")
    try:
        fcntl.flock(lock, flags)
    except BaseException:
        lock.close()
        raise
    return lock


@contextlib.contextmanager
def slot(count):
    """Start once fewer than ``count`` other verifications of this user are running."""
    directory = Path.home() / ".cache" / "apcy-verify"
    directory.mkdir(parents=True, exist_ok=True)
    waiting = False
    while True:
        # One run at a time counts the others and adds itself.
        with locked(directory / "admission.lock"):
            running = 0
            for path in directory.glob("run-*.lock"):
                try:
                    with locked(path, fcntl.LOCK_EX | fcntl.LOCK_NB):
                        path.unlink(missing_ok=True)
                except BlockingIOError:
                    running += 1
            if running < count:
                handle, name = tempfile.mkstemp(prefix="run-", suffix=".lock", dir=directory)
                fcntl.flock(handle, fcntl.LOCK_EX)
                break
        if not waiting:
            print("Waiting for a free verification slot", flush=True)
            waiting = True
        time.sleep(1)
    try:
        yield
    finally:
        os.close(handle)


def kept_templates():
    """The place, outside the throwaway trees, where proved templates stay from run to run, pruned
    of what is old and of what is more than it may hold. See apcy.trainer.template."""
    directory = Path.home() / ".cache" / "apcy-verify" / "templates"
    directory.mkdir(parents=True, exist_ok=True)
    found = []
    for path in (*directory.glob("*.proof"), *directory.glob("*.tmp")):
        with contextlib.suppress(FileNotFoundError):  # another run removed it
            stat = path.stat()
            days = 1 if path.suffix == ".tmp" else KEPT_DAYS  # a day-old part was left behind
            if time.time() - stat.st_mtime > days * 86400:
                path.unlink()
            else:
                found.append((stat.st_mtime, stat.st_size, path))
    total = 0
    for _, size, path in sorted(found, reverse=True):
        total += size
        if total > KEPT_BYTES:
            path.unlink(missing_ok=True)
    return directory


def check(sha, commands, shared=None, timings=None, kept=None):
    """Run ``commands`` in a fresh tree of ``sha``; jobs given ``shared`` use one environment, and
    jobs given ``kept`` take from it what was proved before."""
    with tempfile.TemporaryDirectory() as directory:
        home = Path(directory)
        root = home / "repo"
        materialize(sha, root)

        env = {"PATH": os.environ["PATH"], "HOME": directory, "TMPDIR": directory}
        if "PYTEST_WORKERS" in os.environ:
            env["PYTEST_WORKERS"] = os.environ["PYTEST_WORKERS"]
        if shared:
            env["UV_PROJECT_ENVIRONMENT"] = str(shared / "venv")
            env["UV_CACHE_DIR"] = str(shared / "uv-cache")
        if kept:
            env["APCY_TEMPLATE_CACHE"] = str(kept)
        for command in commands:
            if command == "make -k check":
                env["PYTEST_ADDOPTS"] = "--junitxml=junit.xml"
                print("export PYTEST_ADDOPTS=--junitxml=junit.xml", flush=True)
            started = time.monotonic()
            result = run(*command.split(), cwd=root, env=env, stdin=subprocess.DEVNULL)
            if timings is not None:
                timings.append((time.monotonic() - started, command))
                report = root / "junit.xml"
                if command == "make -k check" and report.is_file():
                    suite = ET.parse(report).find("testsuite")
                    timings.append((float(suite.get("time")), "pytest, part of make -k check"))
            if result.returncode:
                return False
        return True


def publish(sha, branch, jobs):
    api = ("gh", "api", "--hostname", "github.com")
    ref = f"{REPO}/git/ref/heads/{quote(branch, safe='/')}"
    for job in jobs:
        tip = output(*api, ref, "--jq", ".object.sha")
        if tip != sha:
            raise SystemExit(f"Remote branch {branch} is at {tip!r}, expected {sha}")
        run(
            *api,
            "--method",
            "POST",
            f"{REPO}/statuses/{sha}",
            "-f",
            "state=success",
            "-f",
            f"context=verified-{job}",
            "-f",
            f"description=Local verification passed for {sha}",
            "--silent",
        ).check_returncode()


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("commit", nargs="?", default="HEAD")
    parser.add_argument("--job", choices=JOBS, help="verify only this job (default: both)")
    parser.add_argument(
        "--slots",
        type=int,
        default=2,
        help="start once fewer than this many others are running (default: 2)",
    )
    parser.add_argument(
        "--cold",
        action="store_true",
        help="prove every question template again: take and keep nothing from earlier runs",
    )
    parser.add_argument("--publish", action="store_true")
    parser.add_argument("--branch", help="current GitHub branch name, required for publication")
    args = parser.parse_args()
    if args.slots < 1:
        parser.error("--slots must be at least 1")
    if args.publish:
        if not args.branch:
            parser.error("--publish requires --branch")
        run("git", "check-ref-format", f"refs/heads/{args.branch}").check_returncode()

    sha = output(
        "git",
        "--no-replace-objects",
        "rev-parse",
        "--verify",
        "--end-of-options",
        args.commit + "^{commit}",
    )
    if not re.fullmatch("[0-9a-f]{40}", sha):
        parser.error("expected a full commit SHA")
    print(f"Verifying {sha}", flush=True)
    passed = True
    jobs = (args.job,) if args.job else tuple(JOBS)
    with slot(args.slots), tempfile.TemporaryDirectory() as shared:
        kept = None if args.cold else kept_templates()
        print(f"Proved templates of earlier runs: {kept or 'not used (--cold)'}", flush=True)
        for job in jobs:
            timings = []
            ok = check(sha, JOBS[job], Path(shared), timings, kept)
            print(f"Seconds for {job}:")
            for seconds, step in timings:
                print(f"{seconds:8.1f}  {step}")
            print(f"{sha} verified-{job}: {'success' if ok else 'failure'}", flush=True)
            passed &= ok
    if not passed:
        raise SystemExit("Verification failed, no statuses published")
    if args.publish:
        publish(sha, args.branch, jobs)
    else:
        print("Dry run, no statuses published")


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError, ValueError) as error:
        raise SystemExit(str(error)) from error
