"""Command line for `apcy blueprint bc ...`: check, conform, keys, matrix and ledger.

Exit status: 0 when every rule holds, 1 for rule violations, 2 for bad usage (an unknown command or
form, a missing directory). Diagnostics are printed in sorted order so a run is reproducible.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from apcy import bc_blueprint_constants as K
from apcy.bc_blueprint import (
    BC_DIR,
    FORM_NAMES,
    MATRIX_FILE,
    build_matrix,
    check_batch,
    check_form,
    load_batch,
    run_check,
)
from apcy.bc_conform import conform, keys_check, keys_distance, load_projection
from apcy.bc_ledger import load_hashes, run_ledger_check
from apcy.rulelib import Violation

KEY_RULES = (
    "key grid",
    "key count",
    "run length",
    "run count",
    "periodic pattern",
    "option order",
    "answer check",
)
USAGE = "usage: apcy blueprint bc {check|conform|keys|matrix|ledger} ..."


class UsageError(Exception):
    """Bad usage: exit status 2."""


def _report(command: str, problems: list[str], ok_detail: str) -> int:
    for problem in sorted(set(problems)):
        print(problem, file=sys.stderr)
    if problems:
        print(f"{command}: {len(set(problems))} problem(s)", file=sys.stderr)
        return 1
    print(f"{command}: ok{ok_detail}")
    return 0


def _parser(command: str) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog=f"apcy blueprint bc {command}")
    parser.add_argument(
        "--root", default=str(BC_DIR), help="directory with strands.yaml and bc-N.yaml"
    )
    return parser


def _root(name: str) -> Path:
    root = Path(name)
    if not root.is_dir():
        raise UsageError(f"{root}: not a directory")
    return root


def _forms(text: str | None) -> tuple[str, ...]:
    if text is None:
        return FORM_NAMES
    names = tuple(part.strip() for part in text.split(",") if part.strip())
    bad = [n for n in names if not re.fullmatch(K.FORM_ID_PATTERN, n)]
    if not names or bad or len(set(names)) != len(names):
        raise UsageError(
            f"--forms: expected a list of distinct forms from bc-1 to bc-5, got {text!r}"
        )
    return names


def check_command(argv: list[str]) -> int:
    parser = _parser("check")
    parser.add_argument(
        "--forms",
        help="forms to check, comma separated (default bc-1,bc-2,bc-3,bc-4,bc-5: the whole batch)",
    )
    arguments = parser.parse_args(argv)
    root = _root(arguments.root)
    problems, notices, count = run_check(root, _forms(arguments.forms))
    for notice in notices:
        print(f"notice: {notice}")
    return _report("apcy blueprint bc check", problems, f" ({count} form(s))")


def conform_command(argv: list[str]) -> int:
    parser = _parser("conform")
    parser.add_argument("projections", nargs="+", help="synthetic projection files")
    parser.add_argument("--complete", action="store_true", help="every slot must have an item")
    arguments = parser.parse_args(argv)
    root = _root(arguments.root)
    batch = load_batch(root, FORM_NAMES)
    problems = [str(v) for v in batch.problems if v.rule not in ("form ids",)]
    count = 0
    for name in arguments.projections:
        projection, errors = load_projection(Path(name))
        problems += [str(v) for v in errors]
        if projection is None:
            continue
        form = batch.forms.get(projection["form"])
        if form is None:
            problems.append(
                str(
                    Violation(
                        "conform form",
                        name,
                        projection["form"],
                        "a form of the blueprint directory",
                    )
                )
            )
            continue
        violations, warnings = conform(projection, form, arguments.complete)
        problems += [str(v) for v in violations]
        for warning in warnings:
            print(f"warning: {warning}")
        count += 1
    return _report("apcy blueprint bc conform", problems, f" ({count} projection(s))")


def keys_command(argv: list[str]) -> int:
    parser = _parser("keys")
    parser.add_argument("projections", nargs="*", help="synthetic projection files (optional)")
    parser.add_argument(
        "--forms", help="forms whose planned keys are checked when no projection is given"
    )
    parser.add_argument("--complete", action="store_true", help="every key must be drafted")
    arguments = parser.parse_args(argv)
    root = _root(arguments.root)
    if not arguments.projections:
        wanted = _forms(arguments.forms)
        batch = load_batch(root, wanted)
        problems = [str(v) for v in batch.problems]
        if batch.strands:
            for form in batch.forms.values():
                problems += [str(v) for v in check_form(form, batch.strands) if v.rule in KEY_RULES]
            problems += [
                str(v)
                for v in check_batch(list(batch.forms.values()), batch.strands, False)
                if v.rule == "cross-form key distance"
            ]
        return _report("apcy blueprint bc keys", problems, f" ({len(batch.forms)} form(s) planned)")
    batch = load_batch(root, FORM_NAMES)
    problems = [str(v) for v in batch.problems if v.rule != "form ids"]
    loaded = []
    for name in arguments.projections:
        projection, errors = load_projection(Path(name))
        problems += [str(v) for v in errors]
        if projection is None:
            continue
        form = batch.forms.get(projection["form"])
        if form is None:
            problems.append(
                str(
                    Violation(
                        "conform form",
                        name,
                        projection["form"],
                        "a form of the blueprint directory",
                    )
                )
            )
            continue
        violations, warnings = keys_check(projection, form, arguments.complete)
        problems += [str(v) for v in violations]
        for warning in warnings:
            print(f"warning: {warning}")
        loaded.append(projection)
    if arguments.complete:
        problems += [str(v) for v in keys_distance(loaded, batch.forms)]
    return _report("apcy blueprint bc keys", problems, f" ({len(loaded)} projection(s))")


def matrix_command(argv: list[str]) -> int:
    parser = _parser("matrix")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help=f"write {MATRIX_FILE}")
    mode.add_argument(
        "--check", action="store_true", help=f"fail if {MATRIX_FILE} drifts (default)"
    )
    arguments = parser.parse_args(argv)
    root = _root(arguments.root)
    batch = load_batch(root, FORM_NAMES)
    problems = [str(v) for v in batch.problems]
    if problems or len(batch.forms) != K.FORMS:
        problems.append(
            str(
                Violation(
                    "form ids",
                    str(root),
                    f"{len(batch.forms)} forms",
                    f"all {K.FORMS} forms, so the matrix is never written from a partial batch",
                )
            )
        )
        return _report("apcy blueprint bc matrix", problems, "")
    text = build_matrix(list(batch.forms.values()), batch.strands)
    path = root / MATRIX_FILE
    if arguments.write:
        path.write_text(text, encoding="utf-8")
        print(f"apcy blueprint bc matrix: wrote {path}")
        return 0
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        return _report(
            "apcy blueprint bc matrix",
            [
                str(
                    Violation(
                        "frq matrix", str(path), "absent or different", "generated from the forms"
                    )
                )
            ],
            "",
        )
    return _report("apcy blueprint bc matrix", [], f" ({len(batch.forms)} form(s))")


def ledger_command(argv: list[str]) -> int:
    parser = _parser("ledger")
    parser.add_argument("ledgers", nargs="+", help="reviews/calculus-bc/<form>/checks.yaml files")
    parser.add_argument("--hashes", help="YAML map of item id (or <item>/<part>) to current hash")
    arguments = parser.parse_args(argv)
    root = _root(arguments.root)
    hashes: dict[str, str] | None = None
    if arguments.hashes:
        path = Path(arguments.hashes)
        if not path.is_file():
            raise UsageError(f"{path}: not a file")
        try:
            hashes = load_hashes(path)
        except ValueError as error:
            raise UsageError(f"--hashes: {error}") from error
    problems: list[str] = []
    rows = 0
    for name in arguments.ledgers:
        found, count = run_ledger_check(Path(name), root, hashes)
        problems += found
        rows += count
    if hashes is None:
        print("notice: no --hashes given: item hashes are not compared with current content")
    return _report("apcy blueprint bc ledger", problems, f" ({rows} row(s))")


COMMANDS = {
    "check": check_command,
    "conform": conform_command,
    "keys": keys_command,
    "matrix": matrix_command,
    "ledger": ledger_command,
}


def bc_main(argv: list[str]) -> int:
    if not argv or argv[0] not in COMMANDS:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        return COMMANDS[argv[0]](argv[1:])
    except UsageError as error:
        print(f"apcy blueprint bc {argv[0]}: {error}", file=sys.stderr)
        return 2
