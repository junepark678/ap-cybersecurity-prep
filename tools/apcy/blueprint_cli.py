"""Command line for `apcy blueprint check`, `conform`, `sat ...` and `apcy keys check`."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from apcy import blueprint_constants as K
from apcy.bc_cli import bc_main
from apcy.blueprint import BLUEPRINT_DIR, VOCAB_PATH, load_blueprint, run_check
from apcy.drafted import (
    DraftedExam,
    conform,
    keys_check,
    load_drafted,
    reading_load,
    reading_mean_violations,
)
from apcy.rulelib import Violation
from apcy.sat_cli import sat_main


def _report(command: str, problems: list[str], ok_detail: str) -> int:
    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        print(f"{command}: {len(problems)} problem(s)", file=sys.stderr)
        return 1
    print(f"{command}: ok{ok_detail}")
    return 0


def _drafted_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("exam_dirs", nargs="+", help="exam directories (exams/exam-1 ...)")
    parser.add_argument(
        "--blueprints", default=str(BLUEPRINT_DIR), help="directory of exam-N.yaml blueprints"
    )
    parser.add_argument("--blueprint", help="blueprint file, when one exam directory is given")
    parser.add_argument(
        "--complete",
        action="store_true",
        help="every slot must have an item and every key count holds",
    )


def _load_pairs(arguments: argparse.Namespace) -> tuple[list[tuple[DraftedExam, Any]], list[str]]:
    problems: list[str] = []
    pairs: list[tuple[DraftedExam, Any]] = []
    if arguments.blueprint and len(arguments.exam_dirs) != 1:
        return [], ["--blueprint names one file, so pass one exam directory"]
    for name in arguments.exam_dirs:
        path = Path(name)
        blueprint_path = (
            Path(arguments.blueprint)
            if arguments.blueprint
            else Path(arguments.blueprints) / f"{path.name}.yaml"
        )
        if not path.is_dir():
            problems.append(f"{path}: not an exam directory")
            continue
        if not blueprint_path.exists():
            problems.append(f"{blueprint_path}: blueprint not found for {path}")
            continue
        blueprint, errors = load_blueprint(blueprint_path)
        problems += errors
        exam = load_drafted(path)
        problems += exam.problems
        if blueprint is not None:
            pairs.append((exam, blueprint))
    return pairs, problems


def check_command(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="apcy blueprint check")
    parser.add_argument(
        "paths", nargs="*", help="blueprint files or directories (default: blueprints)"
    )
    parser.add_argument("--index", help="framework index directory or fixture index file")
    parser.add_argument("--vocab", default=str(VOCAB_PATH), help="vocabulary file")
    parser.add_argument(
        "--exams", type=int, default=K.EXAMS, help="blueprints in a complete batch (default 5)"
    )
    arguments = parser.parse_args(argv)
    paths = [Path(p) for p in arguments.paths] or [BLUEPRINT_DIR]
    index = Path(arguments.index) if arguments.index else None
    problems, notices, count = run_check(paths, index, Path(arguments.vocab), arguments.exams)
    for notice in notices:
        print(f"notice: {notice}")
    return _report("apcy blueprint check", problems, f" ({count} blueprint(s))")


def conform_command(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="apcy blueprint conform")
    _drafted_args(parser)
    parser.add_argument(
        "--exams", type=int, default=K.EXAMS, help="exams in a full batch (default 5)"
    )
    arguments = parser.parse_args(argv)
    pairs, problems = _load_pairs(arguments)
    if len(pairs) > arguments.exams:
        problems.append(
            str(Violation("exam ids", "batch", f"{len(pairs)} exams", f"at most {arguments.exams}"))
        )
    loads: dict[str, int] = {}
    for exam, blueprint in pairs:
        violations, warnings = conform(exam, blueprint, arguments.complete)
        problems += [str(v) for v in violations]
        for warning in warnings:
            print(f"warning: {warning}")
        loads[exam.name] = reading_load(exam)
    if arguments.complete and len(pairs) == arguments.exams:
        problems += [str(v) for v in reading_mean_violations(loads)]
    elif arguments.complete and len(pairs) < arguments.exams:
        print(f"notice: {len(pairs)} of {arguments.exams} exams: reading-load mean not checked")
    return _report("apcy blueprint conform", problems, f" ({len(pairs)} exam(s))")


def keys_command(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="apcy keys")
    sub = parser.add_subparsers(dest="action", required=True)
    _drafted_args(sub.add_parser("check", help="check the answer keys of drafted exams"))
    arguments = parser.parse_args(argv)
    pairs, problems = _load_pairs(arguments)
    violations: list[Violation]
    violations, warnings = keys_check(pairs, arguments.complete)
    problems += [str(v) for v in violations]
    for warning in warnings:
        print(f"warning: {warning}")
    return _report("apcy keys check", problems, f" ({len(pairs)} exam(s))")


def blueprint_main(argv: list[str]) -> int:
    if argv and argv[0] == "bc":
        return bc_main(argv[1:])
    if argv and argv[0] == "sat":
        return sat_main(argv[1:])
    if not argv or argv[0] not in ("check", "conform"):
        print("usage: apcy blueprint {check|conform|bc|sat} ...", file=sys.stderr)
        return 2
    return (check_command if argv[0] == "check" else conform_command)(argv[1:])
