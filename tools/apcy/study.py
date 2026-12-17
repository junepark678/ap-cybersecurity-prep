"""Validation and execution tools for study guides."""

from __future__ import annotations

import argparse
import difflib
import getpass
import re
import shlex
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

import yaml

TAG = re.compile(r"\[coverage:\s*([^\]]+)\]")


@dataclass
class Fence:
    start: int
    end: int
    marker: str
    length: int
    info: str
    content: str


def parse_markdown(text: str) -> tuple[str, list[Fence], list[str]]:
    """Return prose (front matter and fence bodies omitted), parsed fences and errors."""
    body = text
    if body.startswith("---\n"):
        end = body.find("\n---\n", 4)
        if end >= 0:
            body = body[end + 5 :]
    lines = body.splitlines(keepends=True)
    fences: list[Fence] = []
    errors: list[str] = []
    prose: list[str] = []
    active: tuple[int, str, int, str, list[str]] | None = None
    offset = 0
    for line in lines:
        match = re.match(r"^ {0,3}(`{3,}|~{3,})(.*?)(?:\r?\n)?$", line)
        if active is None:
            if match:
                marker = match.group(1)[0]
                info = match.group(2).strip()
                if marker == "`" and "`" in info:
                    errors.append("malformed code fence info string")
                    prose.append(line)
                else:
                    active = (offset, marker, len(match.group(1)), info, [])
                    prose.append("\n")
            else:
                prose.append(line)
        else:
            start, marker, length, info, content = active
            close = re.match(r"^ {0,3}(?P<run>`+|~+)[ \t]*(?:\r?\n)?$", line)
            if close and close.group("run")[0] == marker and len(close.group("run")) >= length:
                fences.append(
                    Fence(start, offset + len(line), marker, length, info, "".join(content))
                )
                active = None
                prose.append("\n")
            else:
                content.append(line)
                prose.append("\n")
        offset += len(line)
    if active is not None:
        _, _, _, info, _ = active
        if {"runnable", "expected-output"} & set(info.split()):
            errors.append("unterminated runnable or expected-output fence")
    return "".join(prose), fences, errors


def framework_ids(root: Path) -> tuple[set[str], set[str]]:
    """Read actual LO/EK record identifiers from structured framework YAML."""
    los: set[str] = set()
    eks: set[str] = set()

    def visit(value: object) -> None:
        if isinstance(value, dict):
            identifier = value.get("id")
            if isinstance(identifier, str):
                if re.fullmatch(r"LO-[A-Za-z0-9.-]+", identifier):
                    los.add(identifier)
                elif re.fullmatch(r"EK-[A-Za-z0-9.-]+", identifier):
                    eks.add(identifier)
            for child in value.values():
                visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)

    for path in (root / "specs/framework").rglob("*"):
        if path.is_file() and path.suffix.lower() in {".yaml", ".yml"}:
            try:
                visit(yaml.safe_load(path.read_text(encoding="utf-8")))
            except yaml.YAMLError:
                continue
    return los, eks


def guide_files(path: Path) -> list[Path]:
    if path.is_file():
        return [path]
    return sorted(item for item in path.rglob("*.md") if item.name.lower() != "readme.md")


def _heading_slug(value: str) -> str:
    value = re.sub(r"\[([^]]+)\]\([^)]*\)", r"\1", value)
    value = re.sub(r"<[^>]+>", "", value).lower()
    value = re.sub(r"[^\w -]", "", value)
    return re.sub(r"\s+", "-", value.strip())


def _link_errors(path: Path, prose: str) -> list[str]:
    errors: list[str] = []
    definitions = {}
    for match in re.finditer(r"^ {0,3}\[([^]]+)\]:\s*(?:<([^>]+)>|(\S+))", prose, re.M):
        definitions[match.group(1).strip().lower()] = match.group(2) or match.group(3)
    targets = []
    inline = re.compile(r"!?\[[^]]*\]\((?:<([^>]+)>|([^\s)]+))(?:\s+[^)]*)?\)")
    targets.extend(m.group(1) or m.group(2) for m in inline.finditer(prose))
    refs = re.compile(r"!?\[([^]]*)\](?:\[([^]]*)\])?")
    for match in refs.finditer(prose):
        label = (match.group(2) or match.group(1)).strip().lower()
        if label in definitions:
            targets.append(definitions[label])
    slugs = {
        _heading_slug(m.group(1))
        for m in re.finditer(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$", prose, re.M)
    }
    for destination in targets:
        destination = destination.strip()
        target, _, fragment = destination.partition("#")
        local_path = path.parent / target if target else path
        if target and not re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I):
            if not local_path.exists():
                errors.append(f"broken link or image: {target}")
        if fragment and not re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I):
            fragment_slugs = slugs
            if target and local_path.suffix.lower() == ".md" and local_path.is_file():
                target_prose, _, _ = parse_markdown(local_path.read_text(encoding="utf-8"))
                fragment_slugs = {
                    _heading_slug(match.group(1))
                    for match in re.finditer(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$", target_prose, re.M)
                }
            if _heading_slug(fragment) not in fragment_slugs:
                errors.append(f"broken fragment: #{fragment}")
    return errors


def _pairs(fences: list[Fence]) -> tuple[list[tuple[Fence, Fence]], bool]:
    pairs: list[tuple[Fence, Fence]] = []
    malformed = False
    index = 0
    while index < len(fences):
        fence = fences[index]
        classes = set(fence.info.split())
        if "runnable" in classes:
            if index + 1 >= len(fences) or "expected-output" not in set(
                fences[index + 1].info.split()
            ):
                malformed = True
                index += 1
            else:
                pairs.append((fence, fences[index + 1]))
                index += 2
        elif "expected-output" in classes:
            malformed = True
            index += 1
        else:
            index += 1
    return pairs, malformed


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
    prose, fences, parse_errors = parse_markdown(text)
    errors.extend(relative(error) for error in parse_errors)
    if re.search(r"<[^>]+>", prose):
        errors.append(relative("raw HTML is not allowed"))
    headings = list(re.finditer(r"^ {0,3}(#{1,6})\s+(.+)$", prose, re.M))
    levels = [len(match.group(1)) for match in headings]
    if levels and any(current > previous + 1 for previous, current in zip(levels, levels[1:])):
        errors.append(relative("heading levels skip a level"))
    if any(not TAG.search(match.group(2)) for match in headings):
        errors.append(relative("every section heading needs a coverage tag"))
    errors.extend(relative(error) for error in _link_errors(path, prose))
    for match in TAG.finditer(prose):
        ids = [value.strip() for value in re.split(r"[,;]", match.group(1)) if value.strip()]
        for value in ids:
            if value not in known_los and value not in known_eks:
                errors.append(relative(f"unknown coverage id: {value}"))
    pairs, malformed = _pairs(fences)
    if malformed:
        errors.append(
            relative("every runnable block needs an immediately following expected-output block")
        )
    return errors


def _safe_argv(argv: list[str], directory: Path) -> None:
    if not argv or argv[0] not in {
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
    }:
        raise ValueError("command is outside the allow-list")
    if any(re.search(r"[|&;<>`$\n\r]", arg) for arg in argv):
        raise ValueError("unsafe shell syntax in command")
    cmd, args = argv[0], argv[1:]
    if cmd == "openssl":
        if len(args) != 3 or args[:2] != ["dgst", "-sha256"]:
            raise ValueError("only openssl dgst -sha256 <file> is allowed")
        paths = args[2:]
    elif cmd in {"sha256sum", "cat", "stat", "touch", "mkdir", "ls"}:
        paths = [arg for arg in args if not arg.startswith("-")]
        allowed_flags = {"ls": {"-l", "-a", "-la", "-al"}, "stat": {"-c", "%a"}, "sha256sum": set()}
        if any(arg.startswith("-") and arg not in allowed_flags.get(cmd, set()) for arg in args):
            raise ValueError(f"unsupported {cmd} option")
        if cmd == "stat" and (
            args != ["-c", "%a", *args[2:]] or not args or args[0:2] != ["-c", "%a"]
        ):
            raise ValueError("only stat -c %a <file> is allowed")
    elif cmd == "shasum":
        if len(args) < 3 or args[:2] != ["-a", "256"]:
            raise ValueError("only shasum -a 256 <file> is allowed")
        paths = args[2:]
    elif cmd == "chmod":
        if len(args) != 2 or not re.fullmatch(r"(?:[0-7]{3,4}|[ugo]+[+-][rwx]+)", args[0]):
            raise ValueError("chmod requires a mode and one relative file")
        paths = args[1:]
    elif cmd == "printf":
        if (
            not args
            or len(args[0]) > 200
            or re.search(r"%(?![sd%])", args[0])
            or any(len(arg) > 1000 for arg in args[1:])
        ):
            raise ValueError("unsupported printf format")
        paths = []
    else:
        paths = []
    for value in paths:
        path = Path(value)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError("file access must stay inside the temporary directory")
        resolved = (directory / path).resolve()
        if not resolved.is_relative_to(directory.resolve()):
            raise ValueError("file access must stay inside the temporary directory")


def run_examples(path: Path) -> list[str]:
    errors: list[str] = []
    for guide in guide_files(path):
        text = guide.read_text(encoding="utf-8")
        _, fences, parse_errors = parse_markdown(text)
        pairs, malformed = _pairs(fences)
        if parse_errors or malformed:
            errors.append(f"{guide}: malformed runnable/expected-output blocks")
            continue
        for index, (block, expected) in enumerate(pairs, 1):
            with tempfile.TemporaryDirectory(prefix="apcy-example-") as directory:
                actual = ""
                try:
                    commands = []
                    for line in block.content.splitlines():
                        if line.strip():
                            argv = shlex.split(line)
                            _safe_argv(argv, Path(directory))
                            commands.append(argv)
                    for argv in commands:
                        result = subprocess.run(
                            argv,
                            cwd=directory,
                            capture_output=True,
                            text=True,
                            timeout=5,
                            env={"PATH": "/usr/bin:/bin"},
                        )
                        actual += result.stdout
                        if result.returncode:
                            raise ValueError(
                                result.stderr.strip() or f"exit status {result.returncode}"
                            )
                except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
                    errors.append(f"{guide}: runnable block {index}: {exc}")
                    continue
                want = normalize_output(expected.content)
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
        r"\b[A-Z][a-z]{2}\s+[A-Z][a-z]{2}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2}\s+\d{4}\b", "<date>", output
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
        prose, _, _ = parse_markdown(text)
        fm = re.match(r"---\n(.*?)\n---\n", text, re.S)
        try:
            metadata = yaml.safe_load(fm.group(1)) if fm else {}
        except yaml.YAMLError:
            metadata = {}
        unit = str(metadata.get("unit", "unknown")) if isinstance(metadata, dict) else "unknown"
        for heading in re.finditer(r"^ {0,3}(#{1,6})\s+(.+)$", prose, re.M):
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
