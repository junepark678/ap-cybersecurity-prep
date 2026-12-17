"""Build-time bridge between the app, apcy compile and the council gates."""

from __future__ import annotations

import argparse
import sys
from itertools import chain
from pathlib import Path

from apcy import assemble, council
from apcy.yamlio import LoadError, load_json

FORMS = tuple(f"exam-{n}" for n in range(1, 6))


def canonical_source(root: Path, exam: str) -> Path:
    # The compiler copies figures by value. Check links before a linked file
    # can become an apparently regular file in the staging directory.
    source = root / "exams" / exam
    if not source.is_dir():
        raise ValueError(f"{exam}: missing canonical exam directory")
    for path in chain((source.parent, source), source.rglob("*")):
        if path.is_symlink() or path.is_junction():
            raise ValueError(f"{exam}: symlink in canonical exam directory")
    return source


def renders_needed(root: Path) -> list[str]:
    """On a fresh CI checkout, reproduce any page inventories the decisions depend on."""
    needed = []
    for exam in FORMS:
        rounds = council.read_ledger(root / "reviews" / exam / "ledger.yaml", exam=exam, root=root)
        latest = {row["stage"]: row for row in rounds}
        if any("pages" in row for row in latest.values()):
            canonical_source(root, exam)
            needed.append(exam)
    return needed


def check_batch(root: Path, hashes: dict[str, str]) -> None:
    # check validates chronology, carried findings and the individual approvals at
    # the time of each batch vote. A valid ledger can still be unfinished or stale.
    council.check(root)
    rounds = council.read_ledger(root / "reviews/batch/ledger.yaml", exam=None, root=root)
    latest = {row["stage"]: row for row in rounds}
    for stage in council.STAGES:
        row = latest.get(stage)
        if row is None or not council._approved(row, council.BATCH_SCORE_KEYS):
            raise ValueError(f"batch: missing {stage} clearance")
        reviewed = {pair["exam"]: pair["exam_hash"] for pair in row["exams"]}
        if reviewed != hashes:
            raise ValueError(f"batch: {stage} exam hashes differ from the compiled exams")


def compile_release(root: Path, output: Path, exams: list[str]) -> None:
    # A5.12 covers all five together even if only some are listed in the app.
    # Use the actual compile entry point, never a checked-in package or a cached build.
    hashes = {}
    for exam in dict.fromkeys([*exams, *FORMS]):
        source = canonical_source(root, exam)
        target = output / exam
        target.mkdir()
        if assemble.main([str(source), "-o", str(target)]):
            raise ValueError(f"{exam}: compilation failed")
        status = council.status(root, exam, compiled=target)
        digest = load_json(target / "package.json")["exam_hash"]
        if digest != status["exam_hash"]:
            raise ValueError(f"{exam}: package and council hashes differ")
        for stage, state in status["stages"].items():
            if state["whole_exam_due"]:
                raise ValueError(f"{exam}: missing {stage} approval or ledger hash mismatch")
        if not status["cleared"]:
            detail = status.get("render_error", "check scores, solves, findings and page inventory")
            raise ValueError(f"{exam}: council clearance required ({detail})")
        hashes[exam] = digest
    check_batch(root, hashes)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("exams", choices=FORMS, nargs="+")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--renders", action="store_true")
    mode.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        if args.renders:
            print(" ".join(renders_needed(args.root)))
        else:
            compile_release(args.root, args.output, args.exams)
    except (OSError, ValueError, LoadError) as error:
        print(f"release: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
