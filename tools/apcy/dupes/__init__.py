"""`apcy dupes`: near-duplicate, option-set and fingerprint collisions, plus leak candidates.

Build-time repository tooling only; nothing here is shipped with the app.
"""

from __future__ import annotations

import argparse
import re
import sys
import time
from pathlib import Path
from typing import Any

from apcy.dupes import checks, normalize
from apcy.dupes.bank import load_bank
from apcy.dupes.report import classify, render_dupes, render_leaks, summary_line
from apcy.dupes.waivers import DEFAULT_PATH as DEFAULT_WAIVERS
from apcy.dupes.waivers import load_waivers
from apcy.yamlio import LoadError, load_yaml

DEFAULT_REGISTRY = Path("registry/scenarios.yaml")
# Keys under which the scenario registry (A0.8) lists the invented names a scenario may use.
NAME_KEYS = frozenset(
    "names people cast characters persons orgs organizations organisations companies vendors "
    "personas actors".split()
)


def registry_names(path: Path) -> tuple[list[str], list[str]]:
    """Names listed in the scenario registry, if it exists. Returns (names, errors)."""
    if not path.exists():
        return [], []
    try:
        data = load_yaml(path)
    except LoadError as error:
        return [], [str(error)]
    names: list[str] = []

    def walk(value: Any, listed: bool) -> None:
        if isinstance(value, str):
            if listed:
                names.append(value)
        elif isinstance(value, list):
            for entry in value:
                walk(entry, listed)
        elif isinstance(value, dict):
            for key, entry in value.items():
                under = listed or str(key) in NAME_KEYS
                if listed and isinstance(entry, str) and str(key) in ("name", "full_name"):
                    names.append(entry)
                walk(entry, under)

    walk(data, False)
    return names, []


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="apcy dupes",
        description="Find near-duplicate items, equal option sets, fingerprint collisions and "
        "leak candidates across exams and drills. Writes build/dupes.md and build/leaks.md.",
    )
    parser.add_argument(
        "paths",
        nargs="*",
        help="exam directories or directories of them (default: exams, skipping fixtures)",
    )
    parser.add_argument(
        "--drills",
        action="append",
        default=None,
        help="drill bank directory, repeatable (default: study/drills when no path is given)",
    )
    parser.add_argument("--waivers", default=str(DEFAULT_WAIVERS), help="waiver file")
    parser.add_argument("--registry", default=str(DEFAULT_REGISTRY), help="scenario registry")
    parser.add_argument("--out-dir", default="build", help="where dupes.md and leaks.md go")
    parser.add_argument("--report-at", type=float, default=checks.REPORT_AT)
    parser.add_argument("--fail-at", type=float, default=checks.FAIL_AT)
    return parser


def run(
    exam_roots: list[Path],
    drill_roots: list[Path],
    waiver_path: Path,
    registry_path: Path,
    out_dir: Path,
    report_at: float,
    fail_at: float,
    skip_fixtures: bool,
) -> int:
    started = time.monotonic()
    names, errors = registry_names(registry_path)
    pattern: re.Pattern[str] | None = normalize.name_pattern(names)
    bank = load_bank(exam_roots, drill_roots, pattern, skip_fixtures)
    errors = [*errors, *bank.errors]
    waivers, waiver_errors = load_waivers(waiver_path)
    errors += waiver_errors
    findings = checks.compare(bank.units, report_at, fail_at)
    outcome = classify(findings, waivers, fail_at)
    leaks = checks.find_leaks(bank)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "dupes.md").write_text(
        render_dupes(bank, outcome, report_at, fail_at, errors), encoding="utf-8"
    )
    (out_dir / "leaks.md").write_text(render_leaks(leaks), encoding="utf-8")
    for error in errors:
        print(error, file=sys.stderr)
    for finding, reasons in outcome.failing:
        print(f"FAIL {summary_line(finding, reasons, fail_at)}", file=sys.stderr)
    known = {unit.id for unit in bank.units}
    for waiver in outcome.unused_waivers:
        stale = "unknown id" if not waiver.pair <= known else "pair no longer fails"
        print(f"notice: waiver {sorted(waiver.pair)} matches no failing pair ({stale})")
    items = sum(1 for unit in bank.units if unit.kind == "item")
    print(
        f"apcy dupes: {items} items, {len(bank.units) - items} FRQ parts; "
        f"{len(outcome.failing)} failing, {len(outcome.waived)} waived, "
        f"{len(outcome.reported)} reported, {len(leaks)} leak candidates "
        f"({time.monotonic() - started:.1f}s)"
    )
    print(f"  report: {out_dir / 'dupes.md'}, {out_dir / 'leaks.md'}")
    return 1 if errors or outcome.failing else 0


def main(argv: list[str]) -> int:
    arguments = build_parser().parse_args(argv)
    explicit = bool(arguments.paths)
    exam_roots = [Path(p) for p in arguments.paths] if explicit else [Path("exams")]
    if arguments.drills is not None:
        drill_roots = [Path(p) for p in arguments.drills]
    else:
        drill_roots = [] if explicit else [Path("study/drills")]
    if not explicit:
        exam_roots = [root for root in exam_roots if root.exists()]
        drill_roots = [root for root in drill_roots if root.exists()]
    return run(
        exam_roots,
        drill_roots,
        Path(arguments.waivers),
        Path(arguments.registry),
        Path(arguments.out_dir),
        arguments.report_at,
        arguments.fail_at,
        skip_fixtures=not explicit,
    )
