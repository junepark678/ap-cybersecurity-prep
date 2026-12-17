"""Validation and execution tools for study guides."""

from __future__ import annotations

import argparse
import difflib
import getpass
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ALLOWED_COMMANDS = {
    "chmod",
    "ls",
    "stat",
    "sha256sum",
    "shasum",
    "openssl",
    "printf",
    "cat",
    "mkdir",
    "touch",
}
FENCE = re.compile(r"^(`{3,}|~{3,})([^\n]*)\n(.*?)^\1\s*$", re.M | re.S)
TAG = re.compile(r"\[coverage:\s*([^\]]+)\]")


def framework_ids(root: Path) -> tuple[set[str], set[str]]:
    """Read LO/EK identifiers from the clean framework index."""
    los: set[str] = set()
    eks: set[str] = set()
    for path in (root / "specs/framework").rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".md", ".yaml", ".yml", ".json"}:
            continue
        text = path.read_text(encoding="utf-8")
        los.update(re.findall(r"\bLO\s*[-:]?\s*([A-Za-z0-9.-]+)", text, re.I))
        eks.update(re.findall(r"\bEK\s*[-:]?\s*([A-Za-z0-9.-]+)", text, re.I))
    return {f"LO-{value}" for value in los}, {f"EK-{value}" for value in eks}


def guide_files(path: Path) -> list[Path]:
    if path.is_file():
        return [path]
    return sorted(item for item in path.rglob("*.md") if item.name.lower() != "readme.md")


def validate_guide(path: Path, known_los: set[str], known_eks: set[str]) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")

    def relative(item: str) -> str:
        return f"{path}: {item}"

    if not text.startswith("---\n"):
        return [relative("missing YAML front matter")]
    ending = text.find("\n---\n", 4)
    if ending < 0:
        return [relative("unterminated YAML front matter")]
    try:
        metadata = yaml.safe_load(text[4:ending])
    except yaml.YAMLError as exc:
        return [relative(f"invalid YAML front matter: {exc}")]
    if (
        not isinstance(metadata, dict)
        or not isinstance(metadata.get("unit"), (str, int))
        or not isinstance(metadata.get("title"), str)
        or not isinstance(metadata.get("topics"), list)
    ):
        errors.append(relative("front matter requires unit, title, and topics[]"))
    body = text[ending + 5 :]
    if re.search(r"<[^>]+>", body):
        errors.append(relative("raw HTML is not allowed"))
    if re.search(r"^#{1,6}\s", body, re.M):
        headings = list(re.finditer(r"^(#{1,6})\s+(.+)$", body, re.M))
        levels = [len(match.group(1)) for match in headings]
        if levels and any(current > previous + 1 for previous, current in zip(levels, levels[1:])):
            errors.append(relative("heading levels skip a level"))
        if any(not TAG.search(match.group(2)) for match in headings):
            errors.append(relative("every section heading needs a coverage tag"))
    for match in re.finditer(r"!?\[[^\]]*\]\(([^)]+)\)", body):
        target = match.group(1).split("#", 1)[0]
        if (
            target
            and not re.match(r"^[a-z][a-z0-9+.-]*://", target, re.I)
            and not target.startswith("mailto:")
        ):
            if not (path.parent / target).exists():
                errors.append(relative(f"broken link or image: {target}"))
    for match in TAG.finditer(body):
        ids = [value.strip() for value in re.split(r"[,;]", match.group(1)) if value.strip()]
        for value in ids:
            if value not in known_los and value not in known_eks:
                errors.append(relative(f"unknown coverage id: {value}"))
    runnable = [m for m in FENCE.finditer(body) if "runnable" in m.group(2).split()]
    outputs = [m for m in FENCE.finditer(body) if "expected-output" in m.group(2).split()]
    if len(runnable) != len(outputs):
        errors.append(relative("every runnable block needs one expected-output block"))
    return errors


def run_examples(path: Path) -> list[str]:
    errors: list[str] = []
    for guide in guide_files(path):
        text = guide.read_text(encoding="utf-8")
        blocks = [m for m in FENCE.finditer(text) if "runnable" in m.group(2).split()]
        outputs = [m for m in FENCE.finditer(text) if "expected-output" in m.group(2).split()]
        if len(blocks) != len(outputs):
            errors.append(f"{guide}: runnable/output block count differs")
            continue
        for index, (block, expected) in enumerate(zip(blocks, outputs), 1):
            with tempfile.TemporaryDirectory(prefix="apcy-example-") as directory:
                actual = ""
                try:
                    for line in block.group(3).splitlines():
                        if not line.strip():
                            continue
                        argv = shlex.split(line)
                        if (
                            not argv
                            or argv[0] not in ALLOWED_COMMANDS
                            or any(c in line for c in "|&;<>`$")
                        ):
                            raise ValueError(f"command is outside the allow-list: {line}")
                        result = subprocess.run(
                            argv,
                            cwd=directory,
                            capture_output=True,
                            text=True,
                            timeout=5,
                            env={"PATH": os.environ.get("PATH", "")},
                        )
                        actual += result.stdout
                        if result.returncode:
                            raise ValueError(
                                result.stderr.strip() or f"exit status {result.returncode}"
                            )
                except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
                    errors.append(f"{guide}: runnable block {index}: {exc}")
                    continue
                want = normalize_output(expected.group(3))
                actual = normalize_output(actual)
                if actual.rstrip("\n") != want.rstrip("\n"):
                    diff = "\n".join(
                        difflib.unified_diff(
                            want.splitlines(),
                            actual.splitlines(),
                            fromfile="expected",
                            tofile="actual",
                            lineterm="",
                        )
                    )
                    errors.append(f"{guide}: runnable block {index} output mismatch\n{diff}")
    return errors


def normalize_output(output: str) -> str:
    """Normalize common date stamps and the current account name."""
    output = re.sub(r"\b\d{4}-\d{2}-\d{2}(?:[T ][0-9:.+-]+Z?)?\b", "<date>", output)
    output = re.sub(
        r"\b[A-Z][a-z]{2}\s+[A-Z][a-z]{2}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2}\s+\d{4}\b",
        "<date>",
        output,
    )
    owner = getpass.getuser()
    if owner:
        output = re.sub(rf"\b{re.escape(owner)}\b", "<owner>", output)
    return output


def coverage(path: Path, root: Path, require_full: bool) -> tuple[str, list[str]]:
    known_los, known_eks = framework_ids(root)
    mapped: dict[str, list[str]] = {key: [] for key in known_los | known_eks}
    units: dict[str, list[str]] = {}
    for guide in guide_files(path):
        text = guide.read_text(encoding="utf-8")
        fm = re.match(r"---\n(.*?)\n---\n", text, re.S)
        try:
            metadata = yaml.safe_load(fm.group(1)) if fm else {}
        except yaml.YAMLError:
            metadata = {}
        unit = str(metadata.get("unit", "unknown")) if isinstance(metadata, dict) else "unknown"
        for heading in re.finditer(r"^(#{1,6})\s+(.+)$", text, re.M):
            section = f"{guide.as_posix()} — {heading.group(2).strip()}"
            tag = TAG.search(heading.group(2))
            if tag:
                for identifier in re.split(r"[,;]", tag.group(1)):
                    key = identifier.strip()
                    if key in mapped:
                        mapped[key].append(section)
                        units.setdefault(unit, []).append(f"{key}: {section}")
    uncovered = sorted(key for key, sections in mapped.items() if not sections)
    lines = ["# Study coverage", "", "## Per unit", ""]
    for unit in sorted(units):
        lines.extend(
            [f"### Unit {unit}", "", *[f"- {entry}" for entry in sorted(set(units[unit]))], ""]
        )
    for key in sorted(mapped):
        lines.append(f"- {key}: {', '.join(mapped[key]) or 'uncovered'}")
    problems = (
        [f"uncovered framework ids: {', '.join(uncovered)}"] if require_full and uncovered else []
    )
    return "\n".join(lines) + "\n", problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="apcy study")
    sub = parser.add_subparsers(dest="action", required=True)
    lint = sub.add_parser("lint")
    lint.add_argument("path", nargs="?", default="study/guides")
    cov = sub.add_parser("coverage")
    cov.add_argument("path", nargs="?", default="study/guides")
    cov.add_argument("--require-full", action="store_true")
    cov.add_argument("--root", default=".")
    run = sub.add_parser("run-examples")
    run.add_argument("path", nargs="?", default="study/guides")
    args = parser.parse_args(argv)
    errors: list[str] = []
    if args.action == "lint":
        los, eks = framework_ids(Path.cwd())
        for guide in guide_files(Path(args.path)):
            errors.extend(validate_guide(guide, los, eks))
    elif args.action == "coverage":
        report, errors = coverage(Path(args.path), Path(args.root), args.require_full)
        output = Path(args.root) / "build/coverage.md"
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(report, encoding="utf-8")
        print(f"Wrote {output}")
    else:
        errors = run_examples(Path(args.path))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"study {args.action} passed")
    return 0
