"""Read-only prerequisites shared by final release builds and checks."""

from __future__ import annotations

import os
import re
from pathlib import Path

from markdown_it import MarkdownIt

from apcy import assemble, blueprint, council, drafted, frq, pdf, release
from apcy.blueprint_constants import FRQ_SOURCE_RANGE, QUESTIONS
from apcy.content_text import all_strings, collapse
from apcy.yamlio import LoadError, load_json_text, load_yaml

CANDIDATES = "APCY_SWEEP_CANDIDATES"
LICENCE = re.compile(r"(?:^|[. _-])(?:(?:un)?licen[cs]es?|licensing|copying)(?:$|[. _-])", re.I)
FIXTURE = re.compile(r"\b(?:fixtures?|fx-[\w-]+|placeholder (?:stem|option|directions))\b", re.I)


def _file(root: Path, name: str) -> Path:
    path = root / name
    if not path.is_file() or path.resolve() != root.resolve() / name:
        raise ValueError(f"{path}: expected a regular file without links")
    return path


def _notices(root: Path) -> None:
    for path in root.iterdir():
        if LICENCE.search(path.name) and (path.is_symlink() or not path.is_dir()):
            raise ValueError(f"{path.name}: repository root must have no licence file")

    readme = _file(root, "README.md").read_text(encoding="utf-8")
    # Ignore examples in code blocks, comments, and link destinations. Markdown
    # emphasis and line wrapping are fine in the visible notices.
    text = collapse(
        " ".join(
            child.content
            for token in MarkdownIt().parse(readme)
            for child in token.children or []
            if child.type == "text"
        )
    ).casefold()
    if not re.search(r"\ball rights reserved\b", text):
        raise ValueError("README.md: missing 'All rights reserved'")
    if not re.search(
        r"\bnot affiliated with(?:,? (?:(?:or|and) )?(?:endorsed|approved|sponsored) by)*"
        r" (?:the )?college board\b",
        text,
    ):
        raise ValueError(
            "README.md: missing statement that we are not affiliated with College Board"
        )


def _candidates(root: Path, raw: str | None = None) -> dict[str, str]:
    catalog = load_yaml(_file(root, "exams/released.yaml"))
    ids = catalog.get("exams") if isinstance(catalog, dict) else None
    if (
        not isinstance(ids, list)
        or set(catalog) != {"exams"}
        or not all(isinstance(name, str) for name in ids)
        or sorted(ids) != list(release.FORMS)
    ):
        raise ValueError("exams/released.yaml must list exactly exam-1 through exam-5")

    if raw is None:
        raw = os.environ.get(CANDIDATES, "")
    if not raw.strip():
        raise ValueError(f"{CANDIDATES}: missing tracker hashes")
    hashes = load_json_text(raw, CANDIDATES)
    if (
        not isinstance(hashes, dict)
        or set(hashes) != set(release.FORMS)
        or not all(isinstance(h, str) and council.HASH.fullmatch(h) for h in hashes.values())
        or len(set(hashes.values())) != len(release.FORMS)
    ):
        raise ValueError(f"{CANDIDATES}: expected five distinct tracker hashes for exam-1..5")
    return hashes


def _clearance(root: Path, proofs: Path, source: Path, hashes: dict) -> None:
    exam = source.name
    directory = proofs / exam / "pdf"
    for name in pdf.DOCUMENTS:
        _file(proofs, f"{exam}/pdf/{name}.pdf")
        _file(proofs, f"{exam}/pdf/{name}.log")
    _file(proofs, f"{exam}/pdf/key.csv")
    pages = council._load_pages(_file(proofs, f"{exam}/pdf/pages.json"))
    # --check recomputes every page hash from the seven PDFs, checks the printed
    # key against key.csv and compares the latter byte for byte with fresh records.
    if pdf.render(source, directory, "a4", check=True):
        raise ValueError(f"{exam}: failed render check for {directory}")

    # council.status always looks under root/build. Evaluate the same stages
    # against the actual supplied proof, even when a local build also exists.
    items = {row["id"]: row["hash"] for row in hashes["items"]}
    items[council.FRQ_ID] = hashes["frq_hash"]
    build = council.Build(exam, hashes["exam_hash"], items, pages)
    path = _file(root, f"reviews/{exam}/ledger.yaml")
    rounds = council.read_ledger(path, exam=exam, root=root)
    for stage, state in council._stage_states(build, rounds).items():
        if not state["satisfied"]:
            raise ValueError(f"{exam}: missing {stage} clearance at current hashes and pages")


def _form(root: Path, proofs: Path, exam: str, expected: str) -> tuple[str, int]:
    source = release.canonical_source(root, exam)
    # Validated compiler records require a matching manifest, one frq.yaml,
    # consecutive item numbers and canonical ids throughout the form.
    records = assemble._records(source)
    manifest, items, stimuli, question = records
    if any(FIXTURE.search(value) for _, value in all_strings(list(records))):
        raise ValueError(f"{exam}: fixture content in final exam")
    if len(items) != QUESTIONS:
        raise ValueError(f"{exam}: expected {QUESTIONS} items, found {len(items)}")
    if (
        manifest["section1"]["minutes"],
        manifest["break_minutes"],
        manifest["section2"]["minutes"],
    ) != (80, 10, 50):
        raise ValueError(f"{exam}: expected 80, 10 and 50 minutes for the sections and break")
    low, high = FRQ_SOURCE_RANGE
    if not low <= len(question["sources"]) <= high:
        raise ValueError(f"{exam}: expected {low} to {high} FRQ sources")
    # Production rules require A-E with exactly 14 one-point earn rules.
    problems, _ = frq.frq_problems(question)
    if problems:
        raise ValueError(f"{exam}: FRQ: {problems[0][0]}: {problems[0][1]}")

    plan, errors = blueprint.load_blueprint(_file(root, f"blueprints/{exam}.yaml"))
    if errors or plan is None or plan["exam"] != exam:
        raise ValueError(f"{exam}: invalid blueprint: {errors or 'wrong exam id'}")
    draft = drafted.DraftedExam(source, {item["number"]: item for item in items}, stimuli)
    violations, _ = drafted.conform(draft, plan, complete=True)
    if violations:
        raise ValueError(f"{exam}: blueprint conform --complete: {violations[0]}")

    hashes = assemble._hash_report(*records)
    if hashes["exam_hash"] != expected:
        raise ValueError(f"{exam}: tracker hash mismatch ({CANDIDATES})")
    _clearance(root, proofs, source, hashes)
    return hashes["exam_hash"], drafted.reading_load(draft)


def verify_final(root: Path, proofs: Path) -> dict[str, str]:
    """Return the five verified exam hashes or raise ValueError without changing either tree."""
    try:
        _notices(root)
        candidates = _candidates(root)
        hashes, loads = {}, {}
        for exam in release.FORMS:
            hashes[exam], loads[exam] = _form(root, proofs, exam, candidates[exam])
        # The five-form invocation of blueprint conform --complete also checks the mean.
        violations = drafted.reading_mean_violations(loads)
        if violations:
            raise ValueError(str(violations[0]))
        _file(root, "reviews/batch/ledger.yaml")
        release.check_batch(root, hashes)
        return hashes
    except (OSError, LoadError, KeyError, TypeError, RecursionError) as error:
        raise ValueError(f"invalid final release inputs: {error}") from error
