"""Generated hands-on drills (`apcy drills`).

`apcy drills generate --kind <k> --seed <n> --count <m>` writes one worksheet and its separate
answer page. `apcy drills build` regenerates the committed sets under `study/drills/generated/`
and `apcy drills build --check` proves they are reproducible, paired and within the gates.
Subcommands live in `SUBCOMMANDS`, so later drill families add an entry instead of reshaping
the parser.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable
from pathlib import Path

from apcy.drills.core import Kind, Stats, answer_page, generate, worksheet
from apcy.drills.crypto import Keyspace, KeyStep
from apcy.drills.gate import gate_errors
from apcy.drills.net import FirewallTrace, RuleSwap
from apcy.drills.perms import ChmodApply, FileAccess, PermOctalToString, PermStringToOctal
from apcy.drills.pool import DEFAULT, Pool
from apcy.drills.requests import RequestClass
from apcy.drills.signin import FailedLogins

GENERATED = Path("study/drills/generated")
SETS = 10
PER_SET = 12
KIND_CLASSES = (
    PermStringToOctal,
    PermOctalToString,
    ChmodApply,
    FileAccess,
    FirewallTrace,
    RuleSwap,
    FailedLogins,
    RequestClass,
    KeyStep,
    Keyspace,
)


def kinds(pool: Pool = DEFAULT) -> dict[str, Kind]:
    found = [cls(pool) for cls in KIND_CLASSES]
    return {kind.name: kind for kind in found}


def set_name(number: int) -> str:
    return f"set-{number:02d}"


def render(
    kind: Kind, seed: int, count: int, stem: str, label: str, stats: Stats | None = None
) -> dict[str, str]:
    """The worksheet `<stem>.md` and its answer page `<stem>-answers.md`."""
    problems = generate(kind, seed, count, stats)
    sheet, answers = f"{stem}.md", f"{stem}-answers.md"
    # The two pages sit side by side, so each links to the other by its bare file name.
    return {
        sheet: worksheet(kind, seed, problems, Path(answers).name, label),
        answers: answer_page(kind, seed, problems, Path(sheet).name, label),
    }


def index_page(catalog: dict[str, Kind]) -> str:
    lines = [
        "# Generated drill sets",
        "",
        f"{SETS} worksheets of {PER_SET} problems per kind, each with a separate answer page. "
        "Set `NN` uses seed `NN`. Regenerate with `uv run apcy drills build`; "
        "`uv run apcy drills build --check` proves the files match. "
        "The [drill guide](../../../docs/study/drills.md) explains how to generate fresh sets.",
        "",
        "| Kind | What it drills | Sets |",
        "| --- | --- | --- |",
    ]
    for name, kind in catalog.items():
        links = ", ".join(
            f"[{number:02d}]({name}/{set_name(number)}.md)" for number in range(1, SETS + 1)
        )
        lines.append(f"| `{name}` | {kind.title} | {links} |")
    return "\n".join(lines) + "\n"


def committed(catalog: dict[str, Kind] | None = None) -> dict[str, str]:
    """Every file under `study/drills/generated/`, relative to that directory."""
    catalog = catalog or kinds()
    files = {"README.md": index_page(catalog)}
    for name, kind in catalog.items():
        for number in range(1, SETS + 1):
            stem = f"{name}/{set_name(number)}"
            files.update(render(kind, number, PER_SET, stem, f"set {number:02d}"))
    return files


def pairing_errors(paths: list[str]) -> list[str]:
    """Each worksheet has its answer page and each answer page its worksheet."""
    present = set(paths)
    errors = []
    for path in sorted(present):
        if not path.endswith(".md") or path.endswith("README.md"):
            continue
        if path.endswith("-answers.md"):
            if path.removesuffix("-answers.md") + ".md" not in present:
                errors.append(f"{path}: answer page has no worksheet")
        elif path.removesuffix(".md") + "-answers.md" not in present:
            errors.append(f"{path}: worksheet has no answer page")
    return errors


def build(root: Path, check: bool) -> int:
    target = root / GENERATED
    expected = committed()
    errors = gate_errors({str(GENERATED / k): v for k, v in expected.items()}, root)
    errors += pairing_errors(list(expected))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    if not check:
        for relative, text in expected.items():
            path = target / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        stale = [
            path
            for path in target.rglob("*")
            if path.is_file() and path.relative_to(target).as_posix() not in expected
        ]
        for path in stale:
            path.unlink()
        print(f"wrote {len(expected)} files under {GENERATED}")
        return 0
    on_disk = (
        {p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file()}
        if target.is_dir()
        else set()
    )
    problems = pairing_errors(sorted(on_disk))
    for relative in sorted(set(expected) - on_disk):
        problems.append(f"{GENERATED / relative}: missing; run `apcy drills build`")
    for relative in sorted(on_disk - set(expected)):
        problems.append(f"{GENERATED / relative}: not produced by the generator")
    for relative in sorted(set(expected) & on_disk):
        if (target / relative).read_text(encoding="utf-8") != expected[relative]:
            problems.append(f"{GENERATED / relative}: differs from a fresh build")
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    sheets = sum(1 for name in expected if name.endswith(".md") and "-answers" not in name) - 1
    print(
        f"drills build check passed: {sheets} worksheets of {PER_SET} problems, each with its "
        f"answer page, reproduce exactly and pass the study namespace and safety gates"
    )
    return 0


def _generate(args: argparse.Namespace) -> int:
    catalog = kinds()
    kind = catalog[args.kind]
    stats = Stats()
    files = render(
        kind, args.seed, args.count, f"{kind.name}-seed-{args.seed}", f"seed {args.seed}", stats
    )
    errors = gate_errors({str(args.out / k): v for k, v in files.items()}, args.root)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    args.out.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (args.out / name).write_text(text, encoding="utf-8")
        print(args.out / name)
    print(
        f"{args.count} problems, {stats.rejected} degenerate or repeated draws rejected",
        file=sys.stderr,
    )
    return 0


def _kinds(args: argparse.Namespace) -> int:
    for name, kind in kinds().items():
        print(f"{name}\t{kind.title}")
    return 0


def _build(args: argparse.Namespace) -> int:
    return build(args.root, args.check)


def _configure_generate(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--kind", required=True, choices=list(kinds()))
    parser.add_argument("--seed", required=True, type=int)
    parser.add_argument("--count", type=int, default=PER_SET)
    parser.add_argument("--out", type=Path, default=Path("build/drills"))


def _configure_build(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--check", action="store_true", help="compare with a fresh build, write nothing"
    )


SUBCOMMANDS: dict[
    str, tuple[str, Callable[[argparse.ArgumentParser], None], Callable[..., int]]
] = {
    "kinds": ("list the procedural drill kinds", lambda parser: None, _kinds),
    "generate": ("write one worksheet and its answer page", _configure_generate, _generate),
    "build": ("regenerate or check the committed sets", _configure_build, _build),
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="apcy drills")
    parser.add_argument("--root", type=Path, default=Path("."), help="repository root")
    sub = parser.add_subparsers(dest="action", required=True)
    for name, (help_text, configure, _) in SUBCOMMANDS.items():
        configure(sub.add_parser(name, help=help_text))
    args = parser.parse_args(argv)
    if getattr(args, "out", None) is not None and not args.out.is_absolute():
        args.out = args.root / args.out
    return SUBCOMMANDS[args.action][2](args)
