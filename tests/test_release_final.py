"""The final gate uses authored records, supplied render proofs and independent approvals."""

from __future__ import annotations

import hashlib
import json
import shutil
from copy import deepcopy
from pathlib import Path

import pytest
from apcy import assemble, council, release_final
from apcy.release import FORMS
from apcy.release_final import verify_final
from apcy.yamlio import load_yaml
from helpers import edit_yaml

RIGHTS = "**All rights reserved.**"
NOTICE = "This project is not affiliated with or endorsed by the College\nBoard."
TRACKER = "APCY_SWEEP_CANDIDATES"


def _write(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def _rounds(scores: tuple[str, ...], **scope) -> list[dict]:
    return [
        dict(
            stage=stage,
            reviewer_model="synthetic",
            date="2026-12-17",
            findings=[],
            scores=dict.fromkeys(scores, 100),
            report="reviews/synthetic.md",
            **scope,
        )
        for stage in council.STAGES
    ]


def _proof(directory: Path, artifacts: dict[str, bytes]) -> list[dict]:
    """Stand in for typesetting. The real read-only checker runs against these text layers."""
    directory.mkdir(parents=True)
    (directory / "key.csv").write_bytes(artifacts["key.csv"])
    keys = json.loads(artifacts["package.json"])["answers"]["keys"]
    texts = {
        "answer-key.pdf": "\n".join(f"{row['number']} {row['key']}" for row in keys),
        "answer-sheet.pdf": "\n".join(f"{number} A B C D" for number in range(1, 61)),
        "score-worksheet.pdf": (
            "MCQ correct × 70/60 + FRQ points × 30/14\n"
            "0 / 60 0 / 14 0.00%\n37 / 60 9 / 14 62.45%\n60 / 60 14 / 14 100.00%\n"
            "No official cut scores exist"
        ),
    }
    rows = []
    for document in council.PAGE_DOCUMENTS:
        path = directory / document
        content = texts.get(document, f"Synthetic {directory.parent.name} {document}").encode()
        path.write_bytes(content)
        path.with_suffix(".log").write_text("Output written on " + document)
        rows.append(
            {"document": document, "page": 1, "sha256": hashlib.sha256(content).hexdigest()}
        )
    _write(directory / "pages.json", {"pages": rows})
    return rows


def _poppler(args: tuple[str, ...]) -> bytes:
    if args[0] == "pdfinfo":
        return b"Page size: 595 x 842 pts (A4)\nPages: 1\n"
    if args[0] == "pdffonts":
        return b"name\n----\nXY+SourceSans3-Regular Type 1C WinAnsi yes no yes 42 0"
    assert args[:4] == ("pdftotext", "-layout", "-eol", "unix")
    return Path(args[4]).read_bytes() + b"\f"


@pytest.fixture(scope="module")
def batch(tmp_path_factory):
    base = tmp_path_factory.mktemp("final")
    root = base / "repo"
    _write(root / "exams/released.yaml", {"exams": FORMS[::-1]})
    (root / "README.md").write_text(f"{RIGHTS}\n\n{NOTICE}\n")
    (root / "blueprints").mkdir()
    hashes = {}
    for exam in FORMS:
        shutil.copyfile(f"blueprints/{exam}.yaml", root / f"blueprints/{exam}.yaml")
        source = root / "exams" / exam
        shutil.copytree(Path("exams") / exam, source)
        manifest = load_yaml(Path("exams/exam-1/manifest.yaml"))
        manifest.update(exam=exam, title=f"Synthetic example {exam}")
        _write(source / "manifest.yaml", manifest)
        artifacts = assemble._artifacts(source)
        pages = _proof(base / "proofs" / exam / "pdf", artifacts)
        report = json.loads(artifacts["hashes.json"])
        hashes[exam] = report["exam_hash"]
        items = {row["id"]: row["hash"] for row in report["items"]}
        items["frq"] = report["frq_hash"]
        covered = [dict(id=name, hash=digest, full_solve=True) for name, digest in items.items()]
        rounds = _rounds(
            council.SCORE_KEYS, exam_hash=hashes[exam], pages=pages, covered_items=covered
        )
        _write(root / "reviews" / exam / "ledger.yaml", dict(exam=exam, rounds=rounds))
    pairs = [dict(exam=name, exam_hash=digest) for name, digest in hashes.items()]
    rounds = _rounds(council.BATCH_SCORE_KEYS, exams=pairs)
    _write(root / "reviews/batch/ledger.yaml", dict(rounds=rounds))
    (root / "reviews/synthetic.md").write_text("Synthetic review for tests only.")
    return base, hashes


@pytest.fixture
def inputs(tmp_path, batch, monkeypatch):
    base, hashes = batch
    shutil.copytree(base, tmp_path, dirs_exist_ok=True)
    monkeypatch.setenv(TRACKER, json.dumps(hashes))
    monkeypatch.setattr("apcy.pdf.checks.subprocess.check_output", _poppler)
    return tmp_path / "repo", tmp_path / "proofs"


def _snapshot(root):
    return {
        path.relative_to(root): (
            path.stat().st_mtime_ns,
            path.read_bytes() if path.is_file() else None,
        )
        for path in root.rglob("*")
    }


def test_final_binds_all_five_to_supplied_proofs_and_leaves_both_trees_unchanged(inputs, batch):
    root, proofs = inputs
    _write(root / "build/exam-1/pdf/pages.json", {"pages": []})
    _write(root / "exams/exam-1/package.json", {"exam_hash": "0" * 64})
    # TARGET=all also renders unrelated fixtures alongside the five actual inputs.
    _write(proofs / "fx-full/pdf/pages.json", {"pages": []})
    before = _snapshot(root.parent)
    assert verify_final(root, proofs) == batch[1]
    assert _snapshot(root.parent) == before


@pytest.mark.parametrize(
    "name", ["LICENSE", "Licence.md", "license-MIT", "MIT-LICENSE", "COPYING.txt"]
)
def test_root_licence_refuses_final(inputs, name):
    root, proofs = inputs
    (root / name).touch()
    with pytest.raises(ValueError, match="licence file"):
        verify_final(root, proofs)


@pytest.mark.parametrize(
    ("readme", "error"),
    [
        (NOTICE, "All rights reserved"),
        (RIGHTS, "not affiliated"),
        (f"{RIGHTS}\n<!-- {NOTICE} -->", "not affiliated"),
        (f"{NOTICE}\n\n```\n{RIGHTS}\n```", "All rights reserved"),
    ],
)
def test_required_readme_notices_must_be_visible(inputs, readme, error):
    root, proofs = inputs
    (root / "README.md").write_text(readme)
    with pytest.raises(ValueError, match=error):
        verify_final(root, proofs)


@pytest.mark.parametrize(
    "ids", [FORMS[:-1], [*FORMS, "fx-full"], [*FORMS[:-1], "fx-full"], [*FORMS[:-1], "exam-1"]]
)
def test_needs_exactly_the_five_released_forms(inputs, ids):
    root, proofs = inputs
    _write(root / "exams/released.yaml", {"exams": ids})
    with pytest.raises(ValueError, match="released.yaml"):
        verify_final(root, proofs)


def test_candidates_are_strict_independent_json(inputs, batch, monkeypatch):
    root, proofs = inputs
    hashes = batch[1]
    raw = json.dumps(hashes)
    monkeypatch.delenv(TRACKER)
    with pytest.raises(ValueError, match=TRACKER):
        verify_final(root, proofs)
    for invalid in (
        "[]",
        "{}",
        "not JSON",
        '{"exam-1": "bad", ' + raw[1:],
        json.dumps({**hashes, "exam-1": "A" * 64}),
        json.dumps({**hashes, "exam-1": hashes["exam-2"]}),
        json.dumps({**hashes, "exam-6": "0" * 64}),
    ):
        monkeypatch.setenv(TRACKER, invalid)
        with pytest.raises(ValueError, match=TRACKER):
            verify_final(root, proofs)
    monkeypatch.setenv(TRACKER, json.dumps({**hashes, "exam-1": "0" * 64}))
    with pytest.raises(ValueError, match="exam-1: tracker hash mismatch"):
        verify_final(root, proofs)


@pytest.mark.parametrize("filename", ["manifest.yaml", "frq.yaml", "items/q60.yaml"])
def test_incomplete_exam_refuses_final(inputs, filename):
    root, proofs = inputs
    source = root / "exams/exam-1"
    (source / filename).unlink()
    if filename.startswith("items/"):
        # A self-consistent short form still compiles.
        edit_yaml(source / "manifest.yaml", lambda m: m["section1"].update(question_count=59))
    with pytest.raises(ValueError, match="manifest.yaml|frq.yaml|expected 60 items"):
        verify_final(root, proofs)


def test_count_one_point_criteria_not_parts(inputs):
    root, proofs = inputs
    path = root / "exams/exam-1/frq.yaml"
    question = load_yaml(path)
    part = question["parts"][0]
    part["earn_rules"].append(dict(id="another", points=1, text="Another rule"))
    part["points"] += 1
    _write(path, question)
    with pytest.raises(ValueError, match="criteria total 15"):
        verify_final(root, proofs)


def test_fixture_record_in_canonical_directory_refuses_final(inputs):
    root, proofs = inputs
    source = root / "exams/exam-1"
    fixture = load_yaml(Path("exams/fixtures/fx-full/items/q01.yaml"))
    fixture.update(exam="exam-1", id="exam-1-q01")
    _write(source / "items/q01.yaml", fixture)
    with pytest.raises(ValueError, match="fixture"):
        verify_final(root, proofs)


def test_source_link_refuses_final(inputs):
    root, proofs = inputs
    file = root / "exams/exam-1/frq.yaml"
    file.rename(root / "another.yaml")
    file.symlink_to(root / "another.yaml")
    with pytest.raises(ValueError, match="symlink"):
        verify_final(root, proofs)


def test_blueprint_mismatch_despite_current_hashes(inputs):
    root, proofs = inputs
    plan = root / "blueprints/exam-1.yaml"
    data = load_yaml(plan)
    slot = data["slots"][0]
    slot["planned_key"] = "A" if slot["planned_key"] != "A" else "B"
    _write(plan, data)
    with pytest.raises(ValueError, match="conform --complete.*planned_key"):
        verify_final(root, proofs)


def test_batch_reading_mean_applies_even_when_each_load_is_in_range(inputs, monkeypatch):
    def form(root, proofs, exam, expected):
        return expected, 5500 if exam == "exam-1" else 6800

    monkeypatch.setattr(release_final, "_form", form)
    with pytest.raises(ValueError, match="reading load mean"):
        verify_final(*inputs)


@pytest.mark.parametrize(
    ("defect", "error"),
    [
        ("missing-stage", "fable clearance"),
        ("open-finding", "fable clearance"),
        ("below-100", "fable clearance"),
        ("wrong-hash", "astra clearance"),
        ("no-inventory", "astra clearance"),
        ("unsolved-frq", "no full solve"),
    ],
)
def test_every_council_must_clear_current_items_frq_hash_and_pages(inputs, defect, error):
    root, proofs = inputs
    path = root / "reviews/exam-1/ledger.yaml"
    ledger = json.loads(path.read_text())
    rounds = ledger["rounds"]
    if defect == "missing-stage":
        rounds.pop()
    elif defect == "open-finding":
        rounds[-1]["findings"].append({"id": "review", "status": "open"})
    elif defect == "below-100":
        rounds[-1]["scores"].update({"8": 99, "overall": 99})
    elif defect == "wrong-hash":
        for row in rounds:
            row["exam_hash"] = "0" * 64
    elif defect == "no-inventory":
        for row in rounds:
            del row["pages"]
    else:
        rounds[-1]["covered_items"].pop()  # omit the FRQ solve
    _write(path, ledger)
    with pytest.raises(ValueError, match=error):
        verify_final(root, proofs)


@pytest.mark.parametrize("name", ["pages.json", "key.csv", "answer-sheet.pdf"])
def test_no_fallback_to_local_render(inputs, name):
    root, proofs = inputs
    directory = proofs / "exam-1/pdf"
    shutil.copytree(directory, root / "build/exam-1/pdf")
    (directory / name).unlink()
    with pytest.raises(ValueError, match=name):
        verify_final(root, proofs)


def test_reject_link_to_even_an_identical_proof(inputs):
    root, proofs = inputs
    key = proofs / "exam-1/pdf/key.csv"
    key.rename(proofs / "other.csv")
    key.symlink_to(proofs / "other.csv")
    with pytest.raises(ValueError, match="key.csv"):
        verify_final(root, proofs)


@pytest.mark.parametrize("defect", ["changed-pdf", "changed-inventory", "stale-key", "printed-key"])
def test_proof_must_match_actual_pdfs_and_canonical_key(inputs, defect):
    root, proofs = inputs
    directory = proofs / "exam-1/pdf"
    inventory = directory / "pages.json"
    pages = json.loads(inventory.read_text())
    if defect == "changed-pdf":
        (directory / "section-i.pdf").write_text("Unreviewed second rendering")
    elif defect == "changed-inventory":
        pages["pages"].pop()
    elif defect == "stale-key":
        shutil.copyfile(proofs / "exam-2/pdf/key.csv", directory / "key.csv")
    else:
        key = directory / "answer-key.pdf"
        key.write_text("1 A\n2 B")
        for row in pages["pages"]:
            if row["document"] == key.name:
                row["sha256"] = hashlib.sha256(key.read_bytes()).hexdigest()
    _write(inventory, pages)
    before = _snapshot(proofs)
    with pytest.raises(ValueError, match="render check"):
        verify_final(root, proofs)
    assert _snapshot(proofs) == before


def test_fresh_render_still_needs_approval_of_changed_pages(inputs):
    root, proofs = inputs
    directory = proofs / "exam-1/pdf"
    shutil.copytree(directory, root / "build/exam-1/pdf")
    page = directory / "section-i.pdf"
    page.write_text("Changed presentation")
    inventory = directory / "pages.json"
    pages = json.loads(inventory.read_text())
    pages["pages"][0]["sha256"] = hashlib.sha256(page.read_bytes()).hexdigest()
    _write(inventory, pages)
    with pytest.raises(ValueError, match="astra clearance"):
        verify_final(root, proofs)


@pytest.mark.parametrize(
    ("defect", "error"),
    [
        ("missing-stage", "fable clearance"),
        ("below-100", "fable clearance"),
        ("wrong-hashes", "needs astra approval"),
        ("historical", "batch: astra exam hashes differ"),
    ],
)
def test_batch_approval_requires_all_three_at_100_on_same_hashes(
    inputs, monkeypatch, defect, error
):
    root, proofs = inputs
    # Reuse the already compiled forms here. The real batch gate re-reads all
    # five sets of records and individual ledgers when checking chronology.
    monkeypatch.setattr(
        release_final, "_form", lambda root, proofs, exam, expected: (expected, 6000)
    )
    path = root / "reviews/batch/ledger.yaml"
    ledger = json.loads(path.read_text())
    rounds = ledger["rounds"]
    if defect == "missing-stage":
        rounds.pop()
    elif defect == "below-100":
        rounds[-1]["scores"].update(diversity=99, overall=99)
    else:
        for row in rounds:
            row["exams"][0]["exam_hash"] = "0" * 64
        if defect == "historical":
            # A valid earlier approval at the batch date still cannot stand
            # in for approval of the five candidates being released now.
            individual = root / "reviews/exam-1/ledger.yaml"
            history = json.loads(individual.read_text())
            earlier = deepcopy(history["rounds"])
            for row in earlier:
                row["exam_hash"] = "0" * 64
            history["rounds"] = earlier + history["rounds"]
            _write(individual, history)
    _write(path, ledger)
    with pytest.raises(ValueError, match=error):
        verify_final(root, proofs)
