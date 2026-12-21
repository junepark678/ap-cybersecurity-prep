"""``apcy blueprint sat items check | figures | hashes | authored | plan | ledger FORM``.

Exit codes: 0 ok, 1 violations, 2 bad usage. Diagnostics print one per line in a fixed order.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import yaml

from apcy import sat_blueprint as B
from apcy import sat_drafts as D
from apcy import sat_figures
from apcy import sat_items as I  # noqa: E741
from apcy.rulelib import Violation
from apcy.sat_conform import conform
from apcy.yamlio import LoadError, load_yaml

USAGE = (
    "usage: apcy blueprint sat items "
    "{check|figures|hashes|authored|plan|ledger|ledger-init} FORM [options]"
)
REVIEWS_DIR = Path("reviews/sat")


def _parser(command: str) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog=f"apcy blueprint sat items {command}")
    parser.add_argument("form", help="sat-1 to sat-5")
    parser.add_argument("--items", default=str(I.ITEMS_DIR), help="directory of the item records")
    parser.add_argument("--root", default=str(B.BLUEPRINT_DIR), help="directory of the blueprints")
    return parser


def _load(
    arguments: argparse.Namespace,
) -> tuple[dict[str, Any], dict[str, dict[str, Any]], Path, list[Violation]] | int:
    root = Path(arguments.root)
    path = root / f"{arguments.form}.yaml"
    if not path.is_file():
        print(f"apcy blueprint sat items: no blueprint {path}", file=sys.stderr)
        return 2
    try:
        record = load_yaml(path)
    except LoadError as error:
        print(f"apcy blueprint sat items: {error}", file=sys.stderr)
        return 2
    broken = B.check_form(record, stem=arguments.form, spec_root=B.REPO)
    if broken:
        for problem in B.sort_violations(broken):
            print(problem, file=sys.stderr)
        print("apcy blueprint sat items: the blueprint does not pass check", file=sys.stderr)
        return 1
    base = form_base(Path(arguments.items), arguments.form)
    items, problems = I.load_form_items(Path(arguments.items), arguments.form)
    return record, items, base, problems


def form_base(items: Path, form: str) -> Path:
    return items / form


def _report(command: str, problems: list[Violation], detail: str) -> int:
    for problem in B.sort_violations(problems):
        print(problem, file=sys.stderr)
    if problems:
        print(f"{command}: {len(problems)} problem(s)", file=sys.stderr)
        return 1
    print(f"{command}: ok{detail}")
    return 0


def check_command(argv: list[str]) -> int:
    parser = _parser("check")
    parser.add_argument("--registry", default=str(I.REGISTRY_PATH), help="scenario registry")
    parser.add_argument(
        "--complete", action="store_true", help="every slot of the form must have an item"
    )
    arguments = parser.parse_args(argv)
    loaded = _load(arguments)
    if isinstance(loaded, int):
        return loaded
    record, items, base, problems = loaded
    problems = list(problems)
    problems += I.check_form(record, items, base, Path(arguments.registry))
    projection = I.authored(record, items)
    if items:
        found, notices = conform(
            record, projection, complete=arguments.complete, label=arguments.form
        )
        problems += found
        for notice in notices:
            print(f"notice: {notice}")
    _, key_notices = I.key_rules(record, items)
    for notice in key_notices:
        print(f"notice: {notice}")
    return _report("apcy blueprint sat items check", problems, f" ({len(items)} item(s))")


def figures_command(argv: list[str]) -> int:
    parser = _parser("figures")
    parser.add_argument("--write", action="store_true", help="re-render every figure from its spec")
    arguments = parser.parse_args(argv)
    loaded = _load(arguments)
    if isinstance(loaded, int):
        return loaded
    _, items, base, problems = loaded
    problems = list(problems)
    count = 0
    for item in items.values():
        figure = item.get("figure")
        if figure is None:
            continue
        count += 1
        spec_path, svg_path = base / figure["spec"], base / figure["svg"]
        if arguments.write:
            try:
                sat_figures.render_file(spec_path, svg_path)
            except (sat_figures.FigureError, OSError, Exception) as error:  # noqa: BLE001
                problems.append(
                    Violation("item figure", item["id"], str(error)[:200], "a spec that draws")
                )
            continue
        problems += [
            Violation("item figure", item["id"], line, "a figure drawn to its spec")
            for line in sat_figures.check_files(spec_path, svg_path)
        ]
    return _report("apcy blueprint sat items figures", problems, f" ({count} figure(s))")


def hashes_command(argv: list[str]) -> int:
    arguments = _parser("hashes").parse_args(argv)
    loaded = _load(arguments)
    if isinstance(loaded, int):
        return loaded
    _, items, base, problems = loaded
    if problems:
        return _report("apcy blueprint sat items hashes", problems, "")
    for name, digest in I.hashes(items, base).items():
        print(f"{name} {digest}")
    return 0


def authored_command(argv: list[str]) -> int:
    arguments = _parser("authored").parse_args(argv)
    loaded = _load(arguments)
    if isinstance(loaded, int):
        return loaded
    record, items, _, problems = loaded
    if problems:
        return _report("apcy blueprint sat items authored", problems, "")
    print(json.dumps(I.authored(record, items), indent=2, ensure_ascii=False))
    return 0


def plan_command(argv: list[str]) -> int:
    parser = _parser("plan")
    parser.add_argument(
        "-o", "--output", required=True, help="directory to write the v2 plan source into"
    )
    parser.add_argument(
        "--complete",
        action="store_true",
        help="the whole form: six modules, the routes and the break",
    )
    parser.add_argument(
        "--scaffold",
        action="store_true",
        help="with --complete: fill undrafted slots with labelled placeholders (a build check)",
    )
    arguments = parser.parse_args(argv)
    if arguments.scaffold and not arguments.complete:
        print("apcy blueprint sat items plan: --scaffold needs --complete", file=sys.stderr)
        return 2
    loaded = _load(arguments)
    if isinstance(loaded, int):
        return loaded
    record, items, base, problems = loaded
    problems = list(problems) + I.check_form(record, items, base, None)
    if problems:
        return _report("apcy blueprint sat items plan", problems, "")
    try:
        out = I.plan_source(
            record,
            items,
            base,
            Path(arguments.output),
            complete=arguments.complete,
            scaffold=arguments.scaffold,
        )
    except ValueError as error:
        print(f"apcy blueprint sat items plan: {error}", file=sys.stderr)
        return 1
    print(f"apcy blueprint sat items plan: wrote {out}")
    return 0


def ledger_command(argv: list[str]) -> int:
    parser = _parser("ledger")
    parser.add_argument("--reviews", default=str(REVIEWS_DIR), help="reviews/sat directory")
    parser.add_argument("--registry", default=str(I.REGISTRY_PATH))
    arguments = parser.parse_args(argv)
    loaded = _load(arguments)
    if isinstance(loaded, int):
        return loaded
    record, items, base, problems = loaded
    path = Path(arguments.reviews) / arguments.form / "drafts.yaml"
    if not path.is_file():
        print(f"apcy blueprint sat items ledger: {path} does not exist", file=sys.stderr)
        return 2
    try:
        ledger = load_yaml(path)
    except LoadError as error:
        print(f"apcy blueprint sat items ledger: {error}", file=sys.stderr)
        return 2
    duplicates = D.duplicate_pairs(Path(arguments.items), Path(arguments.registry))
    expected = D.ledger_rows(record, items, base, {}, {}, duplicates)
    found = list(problems) + D.check_drafts(record, ledger, items, base, expected)
    return _report("apcy blueprint sat items ledger", found, f" ({len(expected)} row(s))")


def ledger_init_command(argv: list[str]) -> int:
    parser = _parser("ledger-init")
    parser.add_argument("--protocol", required=True, choices=(D.MODEL_LINE_PROTOCOL,))
    arguments = parser.parse_args(argv)
    if arguments.form not in D.FUTURE_FORMS:
        parser.error(f"{arguments.protocol} is for sat-2 through sat-5")
    loaded = _load(arguments)
    if isinstance(loaded, int):
        return loaded
    record, items, _, problems = loaded
    if problems:
        return _report("apcy blueprint sat items ledger-init", problems, "")
    if items:
        parser.error("use the form's draft ledger builder once items exist")
    ledger = D.new_ledger(record, [], protocol=arguments.protocol)
    sys.stdout.write(yaml.safe_dump(ledger, sort_keys=False))
    return 0


COMMANDS = {
    "check": check_command,
    "figures": figures_command,
    "hashes": hashes_command,
    "authored": authored_command,
    "plan": plan_command,
    "ledger": ledger_command,
    "ledger-init": ledger_init_command,
}


def items_main(argv: list[str]) -> int:
    if not argv or argv[0] not in COMMANDS:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        return COMMANDS[argv[0]](argv[1:])
    except SystemExit as stop:
        return stop.code if isinstance(stop.code, int) else 2
