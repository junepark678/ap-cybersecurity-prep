"""Release inventory invariants and stale-manifest detection for Calculus BC."""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import pytest
from apcy.yamlio import load_yaml
from bc_bank_manifest import (
    BATCH,
    ROOT,
    build_manifest,
    check_artifacts,
    main,
    print_paths,
    read_proof,
    sha256,
)
from bc_draft_checks import check_draft_reviews, review_digest


def test_manifest_pins_bank_counts_and_representative_slot() -> None:
    manifest = build_manifest()
    assert manifest["counts"] == {
        "forms": 5,
        "mcq": 210,
        "frq": 30,
        "frq_parts": 112,
        "study_strands": 74,
    }
    assert len(manifest["authoritative_blueprint"]) == 8
    assert any(
        row["path"].endswith("/terra-bank3-derivative.md")
        and row["sha256"] == sha256(ROOT / row["path"])
        for row in manifest["draft_reports"]
    )
    files = manifest["reproducible_derived_files"]
    assert len(files) == 430
    assert sum(path.endswith(".pdf") for path in files) == 234
    assert sum(form["ledger_rows"] for form in manifest["forms"]) == 322
    for form in manifest["forms"]:
        assert f"{form['id']}/compiled/plan.js" in files
        assert len(form["plan_hash"]) == 64
        assert sum(len(p["points"]) for item in form["items"] for p in item.get("parts", [])) == 54
    # This pins the complete source mapping, including the checked links and ledger digests.
    snapshot = json.dumps(manifest, sort_keys=True, indent=2) + "\n"
    assert (
        hashlib.sha256(snapshot.encode()).hexdigest()
        == (ROOT / BATCH / "manifest.sha256").read_text().split()[0]
    )
    bc1 = next(form for form in manifest["forms"] if form["id"] == "bc-1")
    q1 = next(item for item in bc1["items"] if item["id"] == "bc-1-mcq-a-q01")
    assert q1["slot"] == {
        "number": 1,
        "module": "mcq-a",
        "strand": "u2-product-quotient",
        "difficulty": "easy",
        "calculator": {"class": "none", "ops": []},
        "skill": "1.E-1.F",
        "response_format": "choice-4",
    }
    frq = next(item for item in bc1["items"] if item["id"] == "bc-1-frq-a-q01")
    assert [part["id"] for part in frq["parts"]] == [
        f"bc-1-frq-a-q01/{letter}" for letter in "abcd"
    ]
    assert all(len(part["content_sha256"]) == 64 for part in frq["parts"])


def test_check_reports_source_drift(tmp_path: Path) -> None:
    for directory in (
        "blueprints/calculus-bc",
        "items/calculus-bc",
        "reviews/calculus-bc",
        "study-bc",
    ):
        shutil.copytree(ROOT / directory, tmp_path / directory)
    original = build_manifest(tmp_path)
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(
        json.dumps(original, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    source = tmp_path / "study-bc/guides/unit-1.md"
    source.write_text(source.read_text(encoding="utf-8") + "\nDrift.\n", encoding="utf-8")
    assert main(["--root", str(tmp_path), "--check", str(manifest_path)]) == 1


def test_cli_check_rejects_nonmatching_json(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "manifest.json"
    path.write_text("{}\n", encoding="utf-8")
    assert main(["--check", str(path)]) == 1
    assert "manifest differs" in capsys.readouterr().err


def test_proof_requires_complete_unique_paths_and_current_package(tmp_path: Path) -> None:
    spec = tmp_path / "proof.sha256"
    key = "bc-1/compiled/plan.js"
    digest = "1" * 64
    expected = {key: digest}
    rows = [f"{digest}  {name}\n" for name in [key, *sorted(print_paths())]]
    for broken in (rows[:-1], rows + [rows[0]], [rows[0].replace(digest, "2" * 64), *rows[1:]]):
        spec.write_text("".join(broken))
        with pytest.raises(ValueError):
            read_proof(spec, expected)


def test_proof_rejects_changed_bytes_or_failed_reports(tmp_path: Path) -> None:
    key = "bc-study/pdf-letter/render-check.json"
    report = tmp_path / key
    report.parent.mkdir(parents=True)
    report.write_text('{"failures":0,"checks":[{"ok":true}]}')
    expected = {key: sha256(report)}
    check_artifacts(tmp_path, expected)
    report.write_text('{"failures":1,"checks":[{"ok":false}]}')
    with pytest.raises(ValueError, match="changed proof"):
        check_artifacts(tmp_path, expected)
    with pytest.raises(ValueError, match="failed render"):
        check_artifacts(tmp_path, {key: sha256(report)})


@pytest.mark.parametrize("form", ["bc-3", "bc-5"])
def test_scoped_reviews_reject_rebinding_missing_passes_and_stale_sources(form: str) -> None:
    ledger = load_yaml(ROOT / "reviews/calculus-bc" / form / "checks.yaml")
    hashes = {
        r["item"] + ("/" + r["part"] if "part" in r else ""): r["item_hash"]
        for r in ledger["rows"]
    }
    check_draft_reviews(ledger, hashes)
    drafts = [event for event in ledger["events"] if event["phase"] == "draft"]
    before = drafts[0]["source_sha256"]
    drafts[0]["source_sha256"] = review_digest(hashes)
    with pytest.raises(ValueError, match="historical draft events"):
        check_draft_reviews(ledger, hashes)
    drafts[0]["source_sha256"] = before
    final = ledger["events"].pop()
    with pytest.raises(ValueError, match="missing, repeated or out-of-order"):
        check_draft_reviews(ledger, hashes)
    ledger["events"].append(final)
    scopes = load_yaml(ROOT / BATCH / "replacements.yaml")[form]["replacements"]
    changed = {key for scope in scopes.values() for key in scope}
    assert len(changed) == 5
    for key in changed:
        with pytest.raises(ValueError, match="no current pass"):
            check_draft_reviews(ledger, {**hashes, key: "0" * 64})
    unchanged = min(hashes.keys() - changed)
    with pytest.raises(ValueError, match="baseline inventory"):
        check_draft_reviews(ledger, {**hashes, unchanged: "0" * 64})
    final["source_sha256"] = review_digest(hashes)
    with pytest.raises(ValueError, match="stale replacement review"):
        check_draft_reviews(ledger, hashes)
    final["source_sha256"] = review_digest({k: hashes[k] for k in scopes[final["id"]]})
    final["report"] = drafts[-2]["report"]
    with pytest.raises(ValueError, match="no current pass"):
        check_draft_reviews(ledger, hashes)


def test_scoped_reviews_require_a_single_active_approval(tmp_path: Path) -> None:
    shutil.copytree(ROOT / "reviews/calculus-bc", tmp_path / "reviews/calculus-bc")
    ledger = load_yaml(tmp_path / "reviews/calculus-bc/bc-3/checks.yaml")
    hashes = {
        r["item"] + ("/" + r["part"] if "part" in r else ""): r["item_hash"]
        for r in ledger["rows"]
    }
    report = tmp_path / next(e["report"] for e in ledger["events"] if e["id"] == "bc-3-E007")
    approval = report.read_text(encoding="utf-8")
    withdrawal = approval.replace("## bc-3-frq-b-q04/a — PASS", "## bc-3-frq-b-q04/a — REVISE")
    assert withdrawal != approval
    withdrawal = " " + withdrawal
    fenced = f"```markdown\n{approval}\n```"
    for hidden in (f"<!-- {approval} -->", f"<!--\n{approval}\n-->", approval, fenced):
        report.write_text(f"{withdrawal}\n{hidden}", encoding="utf-8")
        with pytest.raises(ValueError, match="no current pass"):
            check_draft_reviews(ledger, hashes, tmp_path)
