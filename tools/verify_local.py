"""Run Core CI locally for a trusted commit. See docs/local-verification.md."""

import argparse
import os
import re
import shlex
import subprocess
import tarfile
import tempfile
from pathlib import Path
from urllib.parse import quote

REPO = "repos/junepark678/ap-cybersecurity-prep"
JOBS = {
    "verified-content": ("make setup", "make -k check"),
    "verified-guard": ("uv sync --locked", "uv run apcy guard"),
}


def run(*args, **kwargs):
    print("+", shlex.join(args), flush=True)
    result = subprocess.run(args, **kwargs)
    print(f"exit {result.returncode}", flush=True)
    return result


def output(*args):
    result = run(*args, stdout=subprocess.PIPE, text=True)
    result.check_returncode()
    return result.stdout.strip()


def check(sha, commands):
    with tempfile.TemporaryDirectory() as directory:
        home = Path(directory)
        root = home / "repo"
        archive = home / "source.tar"
        run("git", "--no-replace-objects", "archive", "-o", str(archive), sha).check_returncode()
        with tarfile.open(archive) as source:
            source.extractall(root, filter="data")

        env = {"PATH": os.environ["PATH"], "HOME": directory, "TMPDIR": directory}
        for command in commands:
            if command == "make -k check":
                env["PYTEST_ADDOPTS"] = "--junitxml=junit.xml"
                print("export PYTEST_ADDOPTS=--junitxml=junit.xml", flush=True)
            if run(*command.split(), cwd=root, env=env, stdin=subprocess.DEVNULL).returncode:
                return False
        return True


def publish(sha, branch):
    api = ("gh", "api", "--hostname", "github.com")
    ref = f"{REPO}/git/ref/heads/{quote(branch, safe='/')}"
    for context in JOBS:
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
            f"context={context}",
            "-f",
            f"description=Local verification passed for {sha}",
            "--silent",
        ).check_returncode()


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("commit", nargs="?", default="HEAD")
    parser.add_argument("--publish", action="store_true")
    parser.add_argument("--branch", help="current GitHub branch name, required for publication")
    args = parser.parse_args()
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
    for context, commands in JOBS.items():
        ok = check(sha, commands)
        print(f"{sha} {context}: {'success' if ok else 'failure'}", flush=True)
        passed &= ok
    if not passed:
        raise SystemExit("Verification failed, no statuses published")
    if args.publish:
        publish(sha, args.branch)
    else:
        print("Dry run, no statuses published")


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError, tarfile.TarError) as error:
        raise SystemExit(str(error)) from error
