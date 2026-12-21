"""Command line for `apcy blueprint bc ...`: check, conform, keys, matrix, ledger, ledger-init.

Exit status: 0 when every rule holds, 1 for rule violations, 2 for bad usage (an unknown command or
form, a missing directory). Diagnostics are printed in sorted order so a run is reproducible.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

from apcy import bc_blueprint_constants as K
from apcy import bc_frq
from apcy.bc_blueprint import (
    BC_DIR,
    FORM_NAMES,
    MATRIX_FILE,
    Batch,
    Form,
    build_matrix,
    check_batch,
    check_form,
    completeness_violations,
    file_sha256,
    load_batch,
    load_form,
    matrix_violations,
    run_check,
)
from apcy.bc_conform import conform, keys_check, keys_distance, load_projection
from apcy.bc_ledger import load_hashes, run_ledger_check, skeleton_ledger
from apcy.rulelib import Violation

KEY_RULES = (
    "slot numbers",
    "key grid",
    "key count",
    "run length",
    "run count",
    "periodic pattern",
    "option order",
    "answer check",
)
USAGE = (
    "usage: apcy blueprint bc "
    "{check|conform|keys|matrix|ledger|ledger-init|items|packet|seal|score-init|import-solves} ..."
)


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


def _root(name: str | Path) -> Path:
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


def _load_projections(
    names: list[str], batch: Batch, problems: list[str]
) -> list[tuple[str, dict[str, Any], Form]]:
    """Load every projection file, track item identities across all of them and drop a repeated
    item (reporting it) so that no later step aggregates the same question twice."""
    seen: dict[str, str] = {}
    loaded: list[tuple[str, dict[str, Any], Form]] = []
    for name in names:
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
        kept = []
        for item in projection["items"]:
            first = seen.get(item["id"])
            if first is not None:
                problems.append(
                    str(
                        Violation(
                            "projection",
                            item["id"],
                            f"repeated in {first} and {name}",
                            "one item per id across all projection files",
                        )
                    )
                )
                continue
            seen[item["id"]] = name
            kept.append(item)
        loaded.append((name, {**projection, "items": kept}, form))
    return loaded


def conform_command(argv: list[str]) -> int:
    parser = _parser("conform")
    parser.add_argument("projections", nargs="+", help="synthetic projection files")
    parser.add_argument("--complete", action="store_true", help="every slot must have an item")
    arguments = parser.parse_args(argv)
    root = _root(arguments.root)
    batch = load_batch(root, FORM_NAMES)
    problems = [str(v) for v in batch.problems if v.rule not in ("form ids",)]
    loaded = _load_projections(arguments.projections, batch, problems)
    for _, projection, form in loaded:
        violations, warnings = conform(projection, form, arguments.complete)
        problems += [str(v) for v in violations]
        for warning in warnings:
            print(f"warning: {warning}")
    return _report("apcy blueprint bc conform", problems, f" ({len(loaded)} projection(s))")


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
                if v.rule in ("cross-form key distance", "slot numbers")
            ]
        return _report("apcy blueprint bc keys", problems, f" ({len(batch.forms)} form(s) planned)")
    batch = load_batch(root, FORM_NAMES)
    problems = [str(v) for v in batch.problems if v.rule != "form ids"]
    loaded = _load_projections(arguments.projections, batch, problems)
    for _, projection, form in loaded:
        violations, warnings = keys_check(projection, form, arguments.complete)
        problems += [str(v) for v in violations]
        for warning in warnings:
            print(f"warning: {warning}")
    if arguments.complete:
        problems += [str(v) for v in keys_distance([p for _, p, _ in loaded], batch.forms)]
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
    forms = list(batch.forms.values())
    incomplete = completeness_violations(forms, batch.strands)
    if incomplete:
        return _report("apcy blueprint bc matrix", [str(v) for v in incomplete], "")
    path = root / MATRIX_FILE
    if arguments.write:
        try:
            path.write_text(build_matrix(forms, batch.strands), encoding="utf-8")
        except OSError as error:
            raise UsageError(f"{path}: cannot write: {error.strerror or error}") from error
        print(f"apcy blueprint bc matrix: wrote {path}")
        return 0
    return _report(
        "apcy blueprint bc matrix",
        [str(v) for v in matrix_violations(path, forms, batch.strands)],
        f" ({len(batch.forms)} form(s))",
    )


def ledger_command(argv: list[str]) -> int:
    parser = _parser("ledger")
    parser.add_argument("ledgers", nargs="+", help="reviews/calculus-bc/<form>/checks.yaml files")
    parser.add_argument("--hashes", help="YAML map of item id (or <item>/<part>) to current hash")
    parser.add_argument(
        "--complete",
        action="store_true",
        help="no slot may still be planned or drafted (the completion gate)",
    )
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
        found, count = run_ledger_check(Path(name), root, hashes, arguments.complete)
        problems += found
        rows += count
    if hashes is None:
        print("notice: no --hashes given: item hashes are not compared with current content")
    return _report("apcy blueprint bc ledger", problems, f" ({rows} row(s))")


def ledger_init_command(argv: list[str]) -> int:
    """Print the skeleton of the check ledger of a form (inventory and hashes, no check yet)."""
    parser = _parser("ledger-init")
    parser.add_argument("form", help="bc-1 to bc-5")
    parser.add_argument("--protocol", choices=K.PROTOCOLS, default=K.PROTOCOL)
    arguments = parser.parse_args(argv)
    root = _root(arguments.root)
    if not re.fullmatch(K.FORM_ID_PATTERN, arguments.form):
        raise UsageError(f"form: expected one form from bc-1 to bc-5, got {arguments.form!r}")
    if arguments.protocol == K.MODEL_LINE_PROTOCOL and arguments.form not in K.FUTURE_FORMS:
        raise UsageError(f"{arguments.protocol} is for bc-2 through bc-5")
    names = (arguments.form,)
    batch = load_batch(root, names)
    problems = [str(v) for v in batch.problems]
    form = batch.forms.get(names[0])
    if problems or form is None or not batch.strands:
        return _report("apcy blueprint bc ledger-init", problems, "")
    blueprint_hash = file_sha256(root / f"{names[0]}.yaml")
    sys.stdout.write(
        yaml.safe_dump(
            skeleton_ledger(form, batch.strands, blueprint_hash, protocol=arguments.protocol),
            sort_keys=False,
            default_flow_style=False,
            width=100,
        )
    )
    return 0


ITEMS_USAGE = "usage: apcy blueprint bc items {check|projection|hashes|plan|figures} FORM ..."


def _items_form(name: str, root: Path, items_dir: Path):
    """Load the blueprint of one form and its item records."""
    from apcy import bc_items

    if not re.fullmatch(K.FORM_ID_PATTERN, name):
        raise UsageError(f"form: expected one form from bc-1 to bc-5, got {name!r}")
    form, problems = load_form(root / f"{name}.yaml")
    if form is None:
        return None, {}, problems
    items, more = bc_items.load_form_items(items_dir, name)
    return form, items, [*problems, *more]


def items_command(argv: list[str]) -> int:
    """`items check|projection|hashes|plan|figures`: the Calculus BC item source records."""
    from apcy import bc_figures, bc_items

    if not argv or argv[0] not in ("check", "projection", "hashes", "plan", "figures"):
        print(ITEMS_USAGE, file=sys.stderr)
        return 2
    action = argv[0]
    parser = _parser(f"items {action}")
    parser.add_argument("--items", default=str(bc_items.ITEMS_DIR), help="item records directory")
    parser.add_argument(
        "--registry", default=str(bc_items.REGISTRY_PATH), help="scenario registry (check)"
    )
    parser.add_argument("form", help="bc-1 to bc-5")
    if action == "plan":
        parser.add_argument("-o", "--output", required=True, help="directory to write")
    if action == "figures":
        parser.add_argument("--write", action="store_true", help="render every SVG from its spec")
    arguments = parser.parse_args(argv[1:])
    root = _root(arguments.root)
    items_dir = Path(arguments.items)
    if not items_dir.is_dir():
        raise UsageError(f"{items_dir}: not a directory")
    form, items, problems = _items_form(arguments.form, root, items_dir)
    base = items_dir / arguments.form
    if form is None:
        return _report(f"apcy blueprint bc items {action}", [str(v) for v in problems], "")
    if action == "check":
        others = [
            item
            for other in sorted(p.name for p in items_dir.iterdir() if p.is_dir())
            if other != arguments.form
            for item in bc_items.load_form_items(items_dir, other)[0].values()
        ]
        registry = Path(arguments.registry)
        problems += bc_items.check_form(form, items, base, registry, others)
        for item in items.values():
            if bc_frq.is_frq(item):
                for note in bc_frq.advisories(item):
                    print(f"warning: {note}", file=sys.stderr)
        return _report(
            "apcy blueprint bc items check", [str(v) for v in problems], f" ({len(items)} item(s))"
        )
    if problems:
        return _report(f"apcy blueprint bc items {action}", [str(v) for v in problems], "")
    if action == "projection":
        sys.stdout.write(
            yaml.safe_dump(
                bc_items.projection(form, items), sort_keys=False, width=100, allow_unicode=True
            )
        )
        return 0
    if action == "hashes":
        sys.stdout.write(yaml.safe_dump(bc_items.hashes(items, base), sort_keys=False))
        return 0
    if action == "plan":
        out = bc_items.plan_source(form, items, base, Path(arguments.output))
        print(f"apcy blueprint bc items plan: wrote {out}")
        return 0
    found: list[str] = []
    for item in items.values():
        if "figure" not in item:
            continue
        spec = base / item["figure"]["spec"]
        svg = base / item["figure"]["svg"]
        try:
            if arguments.write:
                bc_figures.render_file(spec, svg)
        except bc_figures.FigureError as error:
            found += [f"{spec}: {line}" for line in str(error).splitlines()]
            continue
        found += bc_figures.check_files(spec, svg)
    return _report("apcy blueprint bc items figures", found, f" ({len(items)} item(s))")


def solves_command(action: str, argv: list[str]) -> int:
    from apcy import bc_items, bc_solves
    from apcy.yamlio import LoadError

    parser = _parser(action)
    parser.add_argument("form", help="bc-1 to bc-5")
    if action in ("packet", "seal"):
        parser.add_argument("--solver", required=True)
    if action == "packet":
        parser.add_argument("--out", required=True, type=Path)
    if action in ("seal", "score-init"):
        parser.add_argument("--model", required=True)
    if action == "seal":
        parser.add_argument("answers", type=Path)
    args = parser.parse_args(argv)
    git = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=False
    )
    if git.returncode:
        raise UsageError("run this command inside the repository checkout")
    repo = Path(git.stdout.strip())
    root = _root(repo / args.root)
    form, items, problems = _items_form(args.form, root, repo / bc_items.ITEMS_DIR)
    command = f"apcy blueprint bc {action}"
    if form is None or problems:
        return _report(command, [str(v) for v in problems], "")
    try:
        source = bc_solves.SolveForm(repo, form, items)
        if action == "packet":
            print(bc_solves.packet(source, args.solver, args.out))
        elif action == "seal":
            print(bc_solves.seal(source, args.answers, args.solver, args.model))
        elif action == "score-init":
            sys.stdout.buffer.write(bc_solves.score_template(source, args.model))
        else:
            for message in bc_solves.import_solves(source):
                print(message)
            print(f"{command}: imported sealed evidence")
    except (OSError, UnicodeError, LoadError, bc_solves.SolveError) as error:
        print(f"{command}: {error}", file=sys.stderr)
        return 1
    return 0


COMMANDS = {
    "items": items_command,
    "check": check_command,
    "conform": conform_command,
    "keys": keys_command,
    "matrix": matrix_command,
    "ledger": ledger_command,
    "ledger-init": ledger_init_command,
}


def bc_main(argv: list[str]) -> int:
    solve_actions = ("packet", "seal", "score-init", "import-solves")
    if not argv or argv[0] not in (*COMMANDS, *solve_actions):
        print(USAGE, file=sys.stderr)
        return 2
    try:
        if argv[0] in solve_actions:
            return solves_command(argv[0], argv[1:])
        return COMMANDS[argv[0]](argv[1:])
    except UsageError as error:
        print(f"apcy blueprint bc {argv[0]}: {error}", file=sys.stderr)
        return 2
