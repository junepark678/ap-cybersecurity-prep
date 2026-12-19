"""Hash-aware council review ledger: checks, clearance status, next scope and review bundles.

The ledger answers "what must be re-reviewed, and is this exam cleared?" against the compiled
build (`build/<exam>/hashes.json`, and `build/<exam>/pdf/pages.json` when the PDFs exist). Every
read goes through strict validation: a ledger or build that is stale, malformed or inconsistent
raises an error and never reports an exam as cleared.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import shutil
import sys
import tempfile
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path, PurePosixPath
from typing import Any

import yaml
from jsonschema import Draft202012Validator

from apcy import package as pkg
from apcy.assemble import _hash_report, _records
from apcy.schemas import format_path, schema_dir
from apcy.yamlio import LoadError, load_json, load_yaml

STAGES = ("astra", "opus", "fable")
CRITERIA = tuple(str(number) for number in range(1, 10))
ITEM_CRITERIA = ("1", "2", "3", "4", "6")  # scored per item: need a full solve of every item
WHOLE_EXAM_CRITERIA = ("5", "7", "8", "9")  # scored on the exam as a whole
SCORE_KEYS = (*CRITERIA, "overall")
BATCH_SCORE_KEYS = ("diversity", "overall")
UNRESOLVED = ("open", "disputed")
FRQ_ID = "frq"  # the free-response section is one scope entry, hashed by `frq_hash`

# The PDFs of the #11 interface: build/<exam>/pdf/<name>.pdf
BOOKLETS = ("section-i", "section-ii", "answer-sheet")
SEALED = ("answer-key", "explanations", "scoring-guidelines", "score-worksheet")
REQUIRED_PDFS = ("section-i", "section-ii", "answer-key", "explanations", "scoring-guidelines")
PAGE_DOCUMENTS = tuple(f"{name}.pdf" for name in (*BOOKLETS, *SEALED))
BUNDLE_MARKER = "bundle.json"

HASH = re.compile(r"^[0-9a-f]{64}$")
EXAM_ID = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
ITEM_ID = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*-q[0-9]{2,3}$")


class CouncilError(ValueError):
    """The ledger, the build or a requested action is invalid; nothing is cleared."""


@dataclass(frozen=True)
class Build:
    exam: str
    exam_hash: str
    items: dict[str, str]  # item id (and FRQ_ID last) -> current content hash
    pages: dict[tuple[str, int], str] | None  # only inventories for this build
    render_error: str | None = None  # status can still report item coverage after recompilation


# -- reading ------------------------------------------------------------------------------------


def _is_hash(value: Any) -> bool:
    return isinstance(value, str) and HASH.fullmatch(value) is not None


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _load(loader: Any, path: Path) -> Any:
    try:
        return loader(path)
    except LoadError as error:
        raise CouncilError(str(error)) from error


def _check_exam(exam: str) -> None:
    if len(exam) > 40 or not EXAM_ID.fullmatch(exam) or exam == "batch":
        raise CouncilError(f"{exam!r} is not an exam id")


def _page_rows(rows: Any) -> tuple[dict[tuple[str, int], str], list[str]]:
    """Pages as {(document, page): sha256}; the pages.json row shape with 1-based pages."""
    if not isinstance(rows, list) or not rows:
        return {}, ["pages must be a non-empty list"]
    pages: dict[tuple[str, int], str] = {}
    errors: list[str] = []
    for index, row in enumerate(rows):
        ok = (
            isinstance(row, dict)
            and row.get("document") in PAGE_DOCUMENTS
            and _is_int(row.get("page"))
            and row["page"] >= 1
            and _is_hash(row.get("sha256"))
        )
        if not ok:
            errors.append(
                f"pages[{index}] needs a known document, a 1-based page and a lowercase SHA-256"
            )
            continue
        key = (row["document"], row["page"])
        if key in pages:
            errors.append(f"pages[{index}] repeats {key[0]} page {key[1]}")
        pages[key] = row["sha256"]
    return pages, errors


def _load_pages(path: Path) -> dict[tuple[str, int], str]:
    document = _load(load_json, path)
    if not isinstance(document, dict) or "pages" not in document:
        raise CouncilError(f"{path}: expected an object with a pages list")
    pages, errors = _page_rows(document["pages"])
    if errors:
        raise CouncilError(f"{path}: " + "; ".join(errors))
    return pages


def _render_matches(compiled: Path, pdf: Path, exam: str, digest: str, numbers: list[int]) -> bool:
    """The renderer writes an independent copy of the canonical key, including the exam hash."""
    rendered = pdf / "key.csv"
    if (
        not compiled.is_file()
        or not rendered.is_file()
        or rendered.is_symlink()
        or rendered.samefile(compiled)
    ):
        return False
    data = rendered.read_bytes()
    if data != compiled.read_bytes():
        return False
    # Even matching copies could both predate hashes.json in a partially restored build.
    try:
        rows = csv.reader(data.decode("utf-8").splitlines(), strict=True)
        if next(rows, None) != ["exam", "exam_hash", "question", "key"]:
            return False
        for number in numbers:
            row = next(rows, [])
            if len(row) != 4 or row[:3] != [exam, digest, str(number)]:
                return False
        return next(rows, None) is None
    except (UnicodeError, csv.Error):
        return False


def _source_dir(root: Path, exam: str) -> Path | None:
    for candidate in (root / "exams" / exam, root / "exams" / "fixtures" / exam):
        if (candidate / "manifest.yaml").is_file():
            return candidate
    return None


def _source_hashes(source: Path) -> dict[str, Any]:
    try:
        return _hash_report(*_records(source))
    except (OSError, ValueError, KeyError) as error:
        raise CouncilError(f"cannot recompile {source}: {error}") from error


def load_build(root: Path, exam: str, *, compiled: Path | None = None) -> Build:
    """Read fresh compiler output, always checking the repository's own render and records."""
    _check_exam(exam)
    directory = root / "build" / exam
    compiled = compiled or directory
    path = compiled / "hashes.json"
    if not path.is_file():
        raise CouncilError(f"missing compiled hashes: {path}; run `apcy compile` first")
    document = _load(load_json, path)
    problems: list[str] = []
    if not isinstance(document, dict):
        raise CouncilError(f"{path}: expected an object")
    if document.get("exam") != exam:
        problems.append(f"exam is {document.get('exam')!r}, expected {exam!r}")
    for name in ("exam_hash", "manifest_hash", "frq_hash"):
        if not _is_hash(document.get(name)):
            problems.append(f"{name} must be 64 lowercase hexadecimal characters")
    rows = document.get("items")
    by_number: dict[int, tuple[str, str]] = {}
    ids: set[str] = set()
    if not isinstance(rows, list) or not rows:
        problems.append("items must be a non-empty list")
        rows = []
    for index, row in enumerate(rows):
        if not (
            isinstance(row, dict)
            and _is_int(row.get("number"))
            and row["number"] >= 1
            and isinstance(row.get("id"), str)
            and ITEM_ID.fullmatch(row["id"])
            and _is_hash(row.get("hash"))
        ):
            problems.append(f"items[{index}] needs a number, an item id and a lowercase hash")
        elif row["number"] in by_number or row["id"] in ids:
            problems.append(f"items[{index}] repeats a number or an id")
        else:
            by_number[row["number"]] = (row["id"], row["hash"])
            ids.add(row["id"])
    if problems:
        raise CouncilError(f"{path}: " + "; ".join(problems))
    numbers = sorted(by_number)
    ordered = [by_number[number] for number in numbers]
    if (
        pkg.exam_hash(
            [digest for _, digest in ordered], document["frq_hash"], document["manifest_hash"]
        )
        != document["exam_hash"]
    ):
        raise CouncilError(
            f"{path}: exam_hash does not follow from its item, FRQ and manifest hashes"
        )
    source = _source_dir(root, exam)
    if source is not None and _source_hashes(source) != document:
        raise CouncilError(f"{path} is stale relative to {source}; run `apcy compile` again")
    pdf = directory / "pdf"
    pages_path = pdf / "pages.json"
    pages = None
    render_error = None
    if pages_path.is_file() or any((pdf / name).is_file() for name in PAGE_DOCUMENTS):
        if not _render_matches(compiled / "key.csv", pdf, exam, document["exam_hash"], numbers):
            render_error = f"{pdf}: stale or missing render key.csv. Run `apcy render` again."
        elif pages_path.is_file():
            pages = _load_pages(pages_path)
    return Build(
        exam=exam,
        exam_hash=document["exam_hash"],
        items={**dict(ordered), FRQ_ID: document["frq_hash"]},
        pages=pages,
        render_error=render_error,
    )


# -- ledger structure and rules that need several rounds -----------------------------------------


@lru_cache(maxsize=None)
def _validator(name: str) -> Draft202012Validator:
    schema = json.loads((schema_dir() / name).read_text(encoding="utf-8"))
    return Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER)


def _report_error(report: str, root: Path) -> str | None:
    path = PurePosixPath(report)
    target = root / Path(*path.parts)
    if (
        path.is_absolute()
        or ".." in path.parts
        or "\\" in report
        or not target.resolve().is_relative_to(root.resolve())
    ):
        return f"report {report!r} must be a relative path inside the repository"
    if not target.is_file():
        return f"report {report!r} does not exist"
    return None


def _approved(round_: dict[str, Any], score_keys: tuple[str, ...]) -> bool:
    scores = round_["scores"]
    return all(scores.get(key) == 100 for key in score_keys) and not any(
        finding["status"] in UNRESOLVED for finding in round_["findings"]
    )


def _round_errors(
    rounds: list[dict[str, Any]], root: Path, score_keys: tuple[str, ...], batch: bool
) -> list[str]:
    errors: list[str] = []
    previous_date = ""
    owner: dict[str, str] = {}  # finding id -> the stage that first recorded it
    carried: dict[str, dict[str, str]] = {}  # stage -> finding id -> status in its latest round
    approved: dict[str, Any] = {}  # only the latest round of each stage can authorize another
    scope = "five exam hashes" if batch else "exam hash and page inventory"
    for index, round_ in enumerate(rounds):
        where = f"rounds[{index}]"
        stage = round_["stage"]
        position = STAGES.index(stage)
        scores = round_["scores"]
        key: Any
        if batch:
            if scores.get("overall") != scores.get("diversity"):
                errors.append(f"{where}: batch overall must equal diversity")
            key = tuple(sorted((row["exam"], row["exam_hash"]) for row in round_["exams"]))
            exams = [row["exam"] for row in round_["exams"]]
            hashes = [row["exam_hash"] for row in round_["exams"]]
            if len(set(exams)) != len(exams):
                errors.append(f"{where}: an exam appears twice in one batch round")
            if len(set(hashes)) != len(hashes):
                errors.append(f"{where}: two exams share one exam hash, counting it twice")
        else:
            values = [scores.get(name) for name in CRITERIA]
            expected = None if None in values else min(values)
            if scores.get("overall") != expected:
                errors.append(
                    f"{where}: overall must equal the minimum of all nine scores "
                    "and must be unset while any score is unset"
                )
            ids = [row["id"] for row in round_["covered_items"]]
            if len(set(ids)) != len(ids):
                errors.append(f"{where}: an item is covered twice in one round")
            pages = None
            if "pages" in round_:
                pages, page_errors = _page_rows(round_["pages"])
                errors += [f"{where}: {message}" for message in page_errors]
            # A new presentation needs its own ordered approvals, even at the same exam hash.
            key = (round_["exam_hash"], pages)
        if round_["date"] < previous_date:
            errors.append(f"{where}: dated {round_['date']}, before the previous round")
        previous_date = round_["date"]
        for prior in STAGES[:position]:
            if approved.get(prior) != key:
                errors.append(
                    f"{where}: stage {stage} needs an earlier {prior} round of the same "
                    f"{scope} with every score 100 and no open or disputed finding"
                )
        finding_ids = [finding["id"] for finding in round_["findings"]]
        if len(set(finding_ids)) != len(finding_ids):
            errors.append(f"{where}: a finding id repeats within the round")
        for finding_id in finding_ids:
            if owner.setdefault(finding_id, stage) != stage:
                errors.append(f"{where}: finding {finding_id} belongs to stage {owner[finding_id]}")
        dropped = sorted(
            finding_id
            for finding_id, status in carried.get(stage, {}).items()
            if status in UNRESOLVED and finding_id not in finding_ids
        )
        if dropped:
            errors.append(
                f"{where}: unresolved finding(s) {', '.join(dropped)} of stage {stage} are not "
                "restated; list them with their new status"
            )
        carried[stage] = {finding["id"]: finding["status"] for finding in round_["findings"]}
        message = _report_error(round_["report"], root)
        if message:
            errors.append(f"{where}: {message}")
        approved[stage] = key if _approved(round_, score_keys) else None
    return errors


def ledger_errors(value: Any, *, exam: str | None, root: Path) -> list[str]:
    """Problems in a ledger document; `exam` is None for the batch ledger."""
    batch = exam is None
    validator = _validator(
        "review-batch-ledger.schema.json" if batch else "review-ledger.schema.json"
    )
    found = sorted(validator.iter_errors(value), key=lambda error: list(map(str, error.path)))
    if found:
        return [
            f"{format_path(error.absolute_path) or 'ledger'}: {error.message}" for error in found
        ]
    errors = []
    if not batch and value["exam"] != exam:
        errors.append(f"exam is {value['exam']!r}, expected {exam!r}")
    keys = BATCH_SCORE_KEYS if batch else SCORE_KEYS
    return errors + _round_errors(value["rounds"], root, keys, batch)


def read_ledger(path: Path, *, exam: str | None, root: Path) -> list[dict[str, Any]]:
    value = _load(load_yaml, path)
    errors = ledger_errors(value, exam=exam, root=root)
    if errors:
        raise CouncilError(f"{path}:\n  " + "\n  ".join(errors))
    return value["rounds"]


def _batch_eligible(rounds: list[dict[str, Any]], stage: str, digest: str, date: str) -> bool:
    """An approval must be current when the batch round takes place.

    Separate ledgers have day precision only. A batch may precede another round on the
    same day, so consider approvals that day and the last stage decision before it.
    """
    for row in reversed(rounds):
        if row["stage"] != stage or row["date"] > date:
            continue
        if row["exam_hash"] == digest and _approved(row, SCORE_KEYS):
            return True
        if row["date"] < date:
            break
    return False


def check(root: Path) -> int:
    """Check ledgers even on a clean checkout where no compiled builds are present."""
    paths = sorted((root / "reviews").glob("*/ledger.yaml"))
    ledgers = {}
    for path in paths:
        name = path.parent.name
        rounds = read_ledger(path, exam=None if name == "batch" else name, root=root)
        ledgers[name] = rounds
        if name == "batch":
            continue
        source = _source_dir(root, name)
        if source is not None:
            hashes = _source_hashes(source)
            items = {row["id"]: row["hash"] for row in hashes["items"]}
            items[FRQ_ID] = hashes["frq_hash"]
            build = Build(name, hashes["exam_hash"], items, None)
        elif (root / "build" / name / "hashes.json").is_file():
            build = load_build(root, name)
        else:
            continue  # archived ledger without its source or build
        _stage_states(build, rounds)
    for index, batch in enumerate(ledgers.get("batch", [])):
        for pair in batch["exams"]:
            stage, exam = batch["stage"], pair["exam"]
            if not _batch_eligible(ledgers.get(exam, []), stage, pair["exam_hash"], batch["date"]):
                raise CouncilError(
                    f"reviews/batch/ledger.yaml: rounds[{index}] needs {stage} approval "
                    f"of {exam} at the listed hash by {batch['date']}"
                )
    print(f"apcy council check: ok ({len(paths)} ledgers)")
    return 0


# -- status and next ------------------------------------------------------------------------------


def _exam_rounds(root: Path, exam: str) -> list[dict[str, Any]]:
    path = root / "reviews" / exam / "ledger.yaml"
    return read_ledger(path, exam=exam, root=root) if path.is_file() else []


def _page_sort(key: tuple[str, int]) -> tuple[int, int]:
    return PAGE_DOCUMENTS.index(key[0]), key[1]


def _stage_state(
    stage: str, rounds: list[dict[str, Any]], build: Build, errors: list[str]
) -> dict[str, Any]:
    covered: dict[str, tuple[str, bool]] = {}  # item id -> (hash, full solve), latest round wins
    latest: dict[str, Any] | None = None
    count = 0
    for index, round_ in enumerate(rounds):
        if round_["stage"] != stage:
            continue
        latest = round_
        count += 1
        for row in round_["covered_items"]:
            covered[row["id"]] = (row["hash"], row["full_solve"])
        lacking = [
            item for item, digest in build.items.items() if covered.get(item) != (digest, True)
        ]
        if round_["exam_hash"] == build.exam_hash:
            for row in round_["covered_items"]:
                if row["id"] not in build.items:
                    errors.append(f"rounds[{index}]: covers {row['id']}, which is not in the build")
                elif build.items[row["id"]] != row["hash"]:
                    errors.append(
                        f"rounds[{index}]: item {row['id']} has a different hash than the build "
                        "although the round names the current exam hash"
                    )
            if any(round_["scores"].get(key) == 100 for key in ITEM_CRITERIA) and lacking:
                errors.append(
                    f"rounds[{index}]: scores 100 on a per-item criterion, but no full solve at "
                    f"the current hash for {', '.join(lacking)}"
                )
    scores = latest["scores"] if latest else {}
    due = latest is None or latest["exam_hash"] != build.exam_hash
    # A new render can change page text or pagination without changing the records.
    reviewed = _page_rows(latest["pages"])[0] if latest and "pages" in latest else None
    pages_changed = build.render_error is not None or reviewed != build.pages
    criteria_due = list(WHOLE_EXAM_CRITERIA) if due else []
    if pages_changed and not due:
        criteria_due.append("8")
    unresolved = (
        [row["id"] for row in latest["findings"] if row["status"] in UNRESOLVED] if latest else []
    )
    missing = [item for item, digest in build.items.items() if covered.get(item) != (digest, True)]
    unset = [key for key in SCORE_KEYS if scores.get(key) is None]
    below = {
        key: scores[key] for key in SCORE_KEYS if scores.get(key) is not None and scores[key] < 100
    }
    return {
        "rounds": count,
        "satisfied": not (missing or due or pages_changed or unresolved or unset or below),
        "missing_items": missing,
        "whole_exam_due": due,
        "whole_exam_criteria_due": criteria_due,
        "unresolved_findings": unresolved,
        "scores_unset": unset,
        "scores_below_100": below,
        "_latest": latest,
    }


def _stage_states(build: Build, rounds: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    errors: list[str] = []
    states = {stage: _stage_state(stage, rounds, build, errors) for stage in STAGES}
    if errors:
        raise CouncilError(f"reviews/{build.exam}/ledger.yaml:\n  " + "\n  ".join(errors))
    return states


def evaluate(
    root: Path, exam: str, *, compiled: Path | None = None
) -> tuple[Build, dict[str, dict[str, Any]]]:
    """The build and the per-stage state; a ledger that contradicts the build raises."""
    build = load_build(root, exam, compiled=compiled)
    return build, _stage_states(build, _exam_rounds(root, exam))


def status(root: Path, exam: str, *, compiled: Path | None = None) -> dict[str, Any]:
    build, states = evaluate(root, exam, compiled=compiled)
    public = {
        stage: {key: value for key, value in state.items() if not key.startswith("_")}
        for stage, state in states.items()
    }
    return {
        "exam": exam,
        "exam_hash": build.exam_hash,
        **({"render_error": build.render_error} if build.render_error else {}),
        "cleared": all(state["satisfied"] for state in states.values()),
        "stages": public,
    }


def _page_scope(latest: dict[str, Any] | None, build: Build) -> dict[str, Any]:
    """Criterion 8 pages: those whose text hash differs between the reviewed and current build."""

    def listing(keys: Any) -> list[dict[str, Any]]:
        return [{"document": d, "page": p} for d, p in sorted(keys, key=_page_sort)]

    if build.pages is None or latest is None or "pages" not in latest:
        return {"scope": "all", "pages": listing(build.pages or {})}
    reviewed = _page_rows(latest["pages"])[0]
    changed = [key for key, digest in build.pages.items() if reviewed.get(key) != digest]
    removed = [key for key in reviewed if key not in build.pages]
    return {
        "scope": "changed",
        "pages": listing(changed),
        "removed_pages": listing(removed),
    }


def next_stage(root: Path, exam: str) -> dict[str, Any]:
    build, states = evaluate(root, exam)
    if build.render_error:
        raise CouncilError(build.render_error)
    stage = next((name for name in STAGES if not states[name]["satisfied"]), None)
    if stage is None:
        return {"exam": exam, "stage": None, "scope": None, "cleared": True}
    state = states[stage]
    latest = state["_latest"]
    if latest is None:
        scope = {
            "type": "full",
            "items": list(build.items),
            "criteria": [*CRITERIA, "overall"],
            "criterion_8": _page_scope(None, build),
        }
    else:
        scores = latest["scores"]
        gaps = {key for key in SCORE_KEYS if scores.get(key) != 100}
        criteria = set(gaps)
        if state["missing_items"]:
            criteria.update(ITEM_CRITERIA)
        criteria.update(state["whole_exam_criteria_due"])
        criteria.add("overall")
        if "8" not in criteria:
            page_scope: dict[str, Any] = {"scope": "none", "pages": []}
        elif "8" not in gaps:
            page_scope = _page_scope(latest, build)
        else:
            page_scope = _page_scope(None, build)
        scope = {
            "type": "changed",
            "items": state["missing_items"],
            "criteria": [key for key in SCORE_KEYS if key in criteria],
            "criterion_8": page_scope,
        }
    scope["unresolved_findings"] = state["unresolved_findings"]
    return {"exam": exam, "stage": stage, "scope": scope, "cleared": False}


# -- bundle ---------------------------------------------------------------------------------------


def _inside(path: Path, parent: Path) -> bool:
    return path == parent or parent in path.parents


def _is_pdf(path: Path) -> bool:
    if not path.is_file() or path.is_symlink():
        return False
    with path.open("rb") as handle:
        return handle.read(5) == b"%PDF-"


def bundle(root: Path, exam: str, stage: str, output: Path | None) -> Path:
    """Write the review bundle: booklets, a sealed folder and a blank solve table."""
    build = load_build(root, exam)
    pdfs = root / "build" / exam / "pdf"
    if build.render_error:
        raise CouncilError(build.render_error)
    # The renderer removes this inventory before updating the key and publishes it last.
    if build.pages is None:
        raise CouncilError(f"{pdfs}: missing pages.json. Complete `apcy render` before bundling.")
    missing = [name for name in REQUIRED_PDFS if not _is_pdf(pdfs / f"{name}.pdf")]
    if missing:
        raise CouncilError(
            f"cannot bundle {exam}: missing or invalid PDF(s) in {pdfs}: "
            + ", ".join(f"{name}.pdf" for name in missing)
        )
    broken = [
        f"{name}.pdf"
        for name in (*BOOKLETS, *SEALED)
        if name not in REQUIRED_PDFS
        and (pdfs / f"{name}.pdf").exists()
        and not _is_pdf(pdfs / f"{name}.pdf")
    ]
    if broken:
        raise CouncilError(f"cannot bundle {exam}: invalid PDF(s): {', '.join(broken)}")
    base = root.resolve()
    requested = output or base / "build" / "review-bundle" / exam / stage
    if requested.is_symlink():
        raise CouncilError(f"{requested}: not a directory")
    target = requested.resolve()
    source = (base / "build" / exam).resolve()
    if _inside(base, target) or (
        _inside(target, base)
        and (
            not _inside(target, base / "build")
            or _inside(source, target)
            or _inside(target, source)
        )
    ):
        raise CouncilError(
            f"{target}: bundles go outside tracked source (under build/ or elsewhere)"
        )
    if target.exists() and not target.is_dir():
        raise CouncilError(f"{target}: not a directory")
    if target.is_dir() and any(target.iterdir()):
        raise CouncilError(
            f"{target}: refusing to overwrite a nonempty directory. "
            "Choose a new --output directory to preserve existing work."
        )
    target.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=f".{target.name}.", dir=target.parent))
    try:
        (staging / "sealed").mkdir()
        for name in (*BOOKLETS, *SEALED):
            source_pdf = pdfs / f"{name}.pdf"
            if not source_pdf.is_file():
                continue
            folder = staging if name in BOOKLETS else staging / "sealed"
            shutil.copyfile(source_pdf, folder / source_pdf.name)
        rows = [
            {"id": item, "hash": digest, "answer": None, "full_solve": False}
            for item, digest in build.items.items()
        ]
        header = {"exam": exam, "stage": stage, "exam_hash": build.exam_hash}
        (staging / "solve-table.yaml").write_text(
            yaml.safe_dump({**header, "items": rows}, sort_keys=False), encoding="utf-8"
        )
        (staging / BUNDLE_MARKER).write_text(
            json.dumps(header, indent=2) + "\n",
            encoding="utf-8",
        )
        staging.chmod(0o755)
        (staging / "sealed").chmod(0o755)
        # A directory rename also refuses a destination populated while we were staging.
        os.replace(staging, target)
    except BaseException:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    return target


# -- command line ---------------------------------------------------------------------------------


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="apcy council")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--root", type=Path, default=Path("."), help="repository root")
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("check", parents=[common], help="validate checked-in review ledgers")
    for name in ("status", "next"):
        commands.add_parser(name, parents=[common]).add_argument("exam")
    bundle_parser = commands.add_parser("bundle", parents=[common])
    bundle_parser.add_argument("exam")
    bundle_parser.add_argument("--stage", choices=STAGES, required=True)
    bundle_parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.action == "check":
            return check(args.root)
        if args.action == "status":
            print(json.dumps(status(args.root, args.exam), indent=2))
        elif args.action == "next":
            print(json.dumps(next_stage(args.root, args.exam), indent=2))
        else:
            target = bundle(args.root, args.exam, args.stage, args.output)
            print(f"apcy council bundle: ok ({target})")
        return 0
    except (OSError, CouncilError) as error:
        print(f"apcy council: {error}", file=sys.stderr)
        return 1
