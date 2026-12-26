"""CLI and deterministic Markdown publication for procedural study drills."""

import argparse
import sys
from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory

from apcy.content_lint import broken_text, check_registry, safety
from apcy.drills.crypto import CRYPTO
from apcy.drills.files import FILES
from apcy.drills.model import Solution
from apcy.drills.network import NETWORK
from apcy.drills.records import RECORDS, inert_errors

KINDS = {**FILES, **NETWORK, **RECORDS, **CRYPTO}
GENERATED = Path("study/drills/generated")
SETS = 10
COUNT = 12


def pages(kind: str, seed: int, count: int) -> dict[Path, bytes]:
    return render(kind, seed, KINDS[kind].problems(seed, count))


def render(kind: str, seed: int, problems: list[tuple[str, Solution]]) -> dict[Path, bytes]:
    drill = KINDS[kind]
    count = len(problems)
    stem = Path(kind) / f"seed-{seed:02}-{count}"
    sheet = stem.with_suffix(".md")
    key = stem.with_name(stem.name + "-answers.md")
    label = f"Seed {seed} · {count} problem{'s' if count != 1 else ''}"
    tasks = [f"# {drill.title}", label, drill.instructions]
    answers = [f"# {drill.title} — answers", f"{label} · [Worksheet]({sheet.name})"]
    for n, (text, solution) in enumerate(problems, 1):
        if drill.table:
            tasks.append(f"## Problem {n}\n\n{text}")
        elif "\n" in text:
            tasks.append(f"## Problem {n}\n\n~~~text\n{text}\n~~~")
        else:
            tasks.append(f"{n}. `{text}`")
        answers.append(f"{n}. **`{solution.answer}`** · {solution.reason}")
    tasks.append(f"[Check your answers]({key.name})")
    return {
        path: ("\n\n".join(blocks) + "\n").encode("utf-8")
        for path, blocks in ((sheet, tasks), (key, answers))
    }


def collection() -> dict[Path, bytes]:
    """Take the first ten seeds per kind with no repeated prompt across worksheets."""
    result = {}
    for kind, drill in KINDS.items():
        seen: set[str] = set()
        for seed in range(1, 1001):
            problems = drill.problems(seed, COUNT)
            prompts = {solution.identity or text for text, solution in problems}
            if not seen.isdisjoint(prompts):
                continue
            seen.update(prompts)
            result.update(render(kind, seed, problems))
            if len(seen) == SETS * COUNT:
                break
        else:
            raise ValueError(f"could not find {SETS} disjoint worksheets for {kind}")
    return result


@cache
def collection_paths() -> tuple[Path, ...]:
    """The paths of the collection's pages. Making them draws every worksheet, so once is enough."""
    return tuple(collection())


def validate_targets(root: Path, expected: dict[Path, bytes]) -> None:
    for page in expected:
        if page.is_absolute() or ".." in page.parts:
            raise ValueError(f"unsafe page path: {page}")
        target = root / page
        for parent in target.parents:
            if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
                raise ValueError(f"unsafe output directory: {parent}")
        if target.is_symlink() or (target.exists() and not target.is_file()):
            raise ValueError(f"unsafe output file: {target}")


def write_pages(root: Path, expected: dict[Path, bytes]) -> None:
    """Stage the entire batch before replacing any existing page."""
    validate_targets(root, expected)
    root.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=root) as name:
        stage = Path(name)
        backup = stage / "previous"
        for page, data in expected.items():
            target = root / page
            target.parent.mkdir(parents=True, exist_ok=True)
            (stage / page).parent.mkdir(parents=True, exist_ok=True)
            (stage / page).write_bytes(data)
            if target.exists():
                (backup / page).parent.mkdir(parents=True, exist_ok=True)
                (backup / page).hardlink_to(target)
        published = []
        try:
            for page in expected:
                (stage / page).replace(root / page)
                published.append(page)
        except OSError:
            for page in reversed(published):
                if (backup / page).exists():
                    (backup / page).replace(root / page)
                else:
                    (root / page).unlink()
            raise


def publish(root: Path, expected: dict[Path, bytes], *, check: bool, complete: bool) -> int:
    validate_targets(root, expected)
    if check:
        differences = [
            path
            for path, data in expected.items()
            if not (root / path).is_file() or (root / path).read_bytes() != data
        ]
        if complete:
            differences.extend(
                path.relative_to(root)
                for path in root.rglob("*")
                if path.is_file() and path.relative_to(root) not in expected
            )
        if differences:
            for path in sorted(differences):
                print(f"{root / path}: missing, changed or unexpected", file=sys.stderr)
            return 1
    # Use the same Markdown parser and gates even for fresh sets outside study/.
    for path, data in expected.items():
        text = data.decode("utf-8")
        issues = broken_text(text) + inert_errors(text)
        if issues:
            print(f"{path}: {', '.join(issues)}", file=sys.stderr)
            return 1
    with TemporaryDirectory() as name:
        stage = Path(name)
        write_pages(stage, expected)
        if check_registry(study_only=stage) or safety(study_only=stage):
            return 1
    if not check:
        write_pages(root, expected)
    action = "Verified" if check else "Wrote"
    if len(expected) == 2:
        for path in expected:
            print(f"{action} {root / path}")
    else:
        print(f"{action} {len(expected) // 2} worksheet and answer pairs in {root}")
    return 0


def generate(args: argparse.Namespace) -> int:
    complete = args.all or (args.check and args.kind is None)
    try:
        if complete:
            if args.seed is not None or args.count is not None:
                raise ValueError("choose --kind to specify --seed or --count")
            expected = collection()
            root = args.output or GENERATED
        else:
            if args.kind is None or args.seed is None:
                raise ValueError("give --kind and --seed, or use --all for the collection")
            if args.seed < 0:
                raise ValueError("seed must be nonnegative")
            count = COUNT if args.count is None else args.count
            expected = pages(args.kind, args.seed, count)
            root = args.output or Path("build/drills")
        return publish(root, expected, check=args.check, complete=complete)
    except (ValueError, OSError) as exc:
        print(f"drills generate: {exc}", file=sys.stderr)
        return 1


def configure(parser: argparse.ArgumentParser) -> None:
    commands = parser.add_subparsers(dest="drill_command", required=True)
    generator = commands.add_parser("generate", help="make a worksheet and a separate answer page")
    selection = generator.add_mutually_exclusive_group()
    selection.add_argument("--kind", choices=KINDS)
    selection.add_argument("--all", action="store_true", help="rebuild the committed collection")
    generator.add_argument("--seed", type=int)
    generator.add_argument("--count", type=int, help=f"problems per worksheet (default {COUNT})")
    generator.add_argument("-o", "--output", type=Path, help="output directory")
    generator.add_argument(
        "--check",
        action="store_true",
        help="compare bytes without writing (defaults to the collection)",
    )
    generator.set_defaults(drill_main=generate)
