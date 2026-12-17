"""`apcy dupes`: near-duplicate, option-set and fingerprint collisions, plus leak candidates.

Build-time repository tooling only; nothing here is shipped with the app.
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
from typing import Any

from apcy.dupes import checks, guides, report
from apcy.dupes.bank import load_bank
from apcy.dupes.normalize import RegistryMasks, registry_masks
from apcy.dupes.waivers import DEFAULT_PATH as DEFAULT_WAIVERS
from apcy.dupes.waivers import load_waivers
from apcy.yamlio import LoadError, load_yaml

DEFAULT_REGISTRY = Path("registry/scenarios.yaml")
# The scenario registry (`registry/scenarios.yaml`, schema in schemas/registry.schema.json) lists
# fictional artifacts per namespace. These categories are dropped from the compared text, each
# as the placeholder named here; the order is the order of precedence for a value listed twice.
REGISTRY_CATEGORIES = (
    ("domains", "<domain>"),
    ("file_names", "<file>"),
    ("hostnames", "<host>"),
    ("usernames", "<user>"),
    ("people", "<name>"),
    ("organizations", "<name>"),
)


def registry_entries(path: Path) -> tuple[list[tuple[str, str]], list[str]]:
    """(placeholder, value) pairs from the scenario registry, if it exists, and its errors.

    The shape is `namespaces: {<namespace>: {<category>: [<value>, ...]}}`. Categories this tool
    has no use for (sectors, settings, address blocks) are ignored; whether the file is valid is
    the registry check's job, so only what cannot be read at all is an error here.
    """
    if not path.exists():
        return [], []
    try:
        data = load_yaml(path)
    except LoadError as error:
        return [], [str(error)]
    namespaces = data.get("namespaces") if isinstance(data, dict) else None
    if not isinstance(namespaces, dict):
        return [], [f"{path}: expected a `namespaces` mapping"]
    errors: list[str] = []
    entries: list[tuple[str, str]] = []
    for category, placeholder in REGISTRY_CATEGORIES:
        for namespace, lists in namespaces.items():
            values: Any = lists.get(category) if isinstance(lists, dict) else None
            if values is None:
                continue
            if not isinstance(values, list) or not all(isinstance(v, str) for v in values):
                errors.append(f"{path}: namespaces.{namespace}.{category}: expected a list of text")
                continue
            entries.extend((placeholder, value) for value in values)
    return entries, errors


def configure(parser: argparse.ArgumentParser) -> None:
    """Add the `dupes` options to its (sub)parser."""
    parser.description = (
        "Find near-duplicate items, equal option sets, fingerprint collisions and leak "
        "candidates across exams, drills and guides. Writes build/dupes.md and build/leaks.md."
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
    parser.add_argument(
        "--cross-bank",
        action="store_true",
        help="compare drills and guide questions only against exams (guides fail at 0.5)",
    )
    parser.add_argument(
        "--guides",
        action="append",
        metavar="PATH",
        help="unit-*.md file or directory, repeatable (--cross-bank only, default: study/guides)",
    )
    parser.add_argument("--waivers", default=str(DEFAULT_WAIVERS), help="waiver file")
    parser.add_argument("--registry", default=str(DEFAULT_REGISTRY), help="scenario registry")
    parser.add_argument("--out-dir", default="build", help="where dupes.md and leaks.md go")
    parser.add_argument("--report-at", type=float, default=checks.REPORT_AT)
    parser.add_argument("--fail-at", type=float, default=checks.FAIL_AT)


def run(
    exam_roots: list[Path],
    drill_roots: list[Path],
    waiver_path: Path,
    registry_path: Path,
    out_dir: Path,
    report_at: float,
    fail_at: float,
    skip_fixtures: bool,
    cross_bank: bool = False,
    guide_roots: list[Path] | None = None,
) -> int:
    if not 0 <= report_at <= fail_at <= 1:
        print("expected 0 <= --report-at <= --fail-at <= 1", file=sys.stderr)
        return 2
    if guide_roots is not None and not cross_bank:
        print("--guides requires --cross-bank", file=sys.stderr)
        return 2
    started = time.monotonic()
    entries, errors = registry_entries(registry_path)
    masks: RegistryMasks | None = registry_masks(entries)
    bank = load_bank(exam_roots, drill_roots, masks, skip_fixtures)
    if cross_bank:
        guides.load_guides(bank, guide_roots, masks)
    errors = [*errors, *bank.errors]
    waivers, waiver_errors = load_waivers(waiver_path)
    errors += waiver_errors
    findings = checks.compare(bank.units, report_at, fail_at, cross_bank)
    outcome = report.classify(findings, waivers, fail_at)
    leaks = checks.find_leaks(bank)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "dupes.md").write_text(
        report.render_dupes(bank, outcome, report_at, fail_at, errors), encoding="utf-8"
    )
    (out_dir / "leaks.md").write_text(report.render_leaks(leaks), encoding="utf-8")
    for error in errors:
        print(error, file=sys.stderr)
    for finding, reasons in outcome.failing[: report.DETAIL_LIMIT]:
        print(f"FAIL {report.summary_line(finding, reasons, fail_at)}", file=sys.stderr)
    if len(outcome.failing) > report.DETAIL_LIMIT:
        more = len(outcome.failing) - report.DETAIL_LIMIT
        print(f"... and {more} more failing pairs (see the report)", file=sys.stderr)
    known = {unit.id for unit in bank.units}
    for waiver in outcome.unused_waivers:
        stale = "unknown id" if not waiver.pair <= known else "pair no longer fails"
        print(f"notice: waiver {sorted(waiver.pair)} matches no failing pair ({stale})")
    items = sum(1 for unit in bank.units if unit.kind == "item")
    parts = sum(unit.kind == "frq-part" for unit in bank.units)
    if cross_bank:
        print(report.guide_summary(bank))
    print(
        f"apcy dupes: {items} items, {parts} FRQ parts; "
        f"{len(outcome.failing)} failing, {len(outcome.waived)} waived, "
        f"{len(outcome.reported)} reported, {len(leaks)} leak candidates "
        f"({time.monotonic() - started:.1f}s)"
    )
    print(f"  report: {out_dir / 'dupes.md'}, {out_dir / 'leaks.md'}")
    return 1 if errors or outcome.failing else 0


def main(arguments: argparse.Namespace) -> int:
    """Run the gate with options parsed by a parser that `configure` set up."""
    explicit = bool(arguments.paths)
    exam_roots = [Path(p) for p in arguments.paths] if explicit else [Path("exams")]
    if arguments.drills is not None:
        drill_roots = [Path(p) for p in arguments.drills]
    else:
        drill_roots = [] if explicit else [Path("study/drills")]
    if not explicit:
        exam_roots = [root for root in exam_roots if root.exists()]
        if arguments.drills is None:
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
        cross_bank=arguments.cross_bank,
        guide_roots=[Path(p) for p in arguments.guides] if arguments.guides else None,
    )
