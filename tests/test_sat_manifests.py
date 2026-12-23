"""Committed SAT manifests and freeze evidence (#367 part B) must equal the tooling's output."""

from __future__ import annotations

import copy
import hashlib
import shutil
from pathlib import Path

import pytest
from apcy import sat_blueprint as B
from apcy import sat_blueprint_constants as K
from apcy import sat_evidence as E
from apcy.blueprint_cli import blueprint_main
from apcy.dupes.sat_screen import screen as raw_sat_screen
from apcy.yamlio import load_screen_yaml, load_yaml
from test_sat_blueprint import APPENDIX_B

ROOT = Path(__file__).resolve().parents[1]
MANIFESTS = ROOT / "blueprints" / "sat"
REVIEWS = ROOT / "reviews" / "sat"
FORMS = [f"sat-{n}" for n in range(1, 6)]
# The generation record, and the independent review once it is committed.
REPORTS = {
    "reviews/sat/blueprint-freeze-r1.md",
    "reviews/sat/blueprint-freeze-r1-review.md",
}
REVIEWER_FIELDS = ("date", "reviewer_model", "report")
GATE = (
    "uv run apcy blueprint sat check --root blueprints/sat --reviews reviews/sat "
    "--require-freeze"
)


def run(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str, str]:
    status = blueprint_main(["sat", *argv])
    captured = capsys.readouterr()
    return status, captured.out, captured.err


def _screen_identity(row: dict) -> tuple[str, tuple[str, ...]]:
    items = tuple(row["items"])
    if row["rule"] not in K.SCREEN_DIRECTIONAL_RULES:
        items = tuple(sorted(items))
    return row["rule"], items


def _unclosed_matches(
    raw: dict, history: dict
) -> set[tuple[str, tuple[str, ...], tuple[str, ...]]]:
    rows = [row for round_ in history["rounds"] for row in round_["adjudications"]]
    superseded = {row["supersedes"] for row in rows if row["supersedes"] is not None}
    latest_by_identity: dict[tuple[str, tuple[str, ...], tuple[str, ...]], list[dict]] = {}
    for row in rows:
        key = (_screen_identity(row)[0], _screen_identity(row)[1], tuple(row["hashes"]))
        latest_by_identity.setdefault(key, []).append(row)
    missing = set()
    for hit in raw["rows"]:
        key = (_screen_identity(hit)[0], _screen_identity(hit)[1], tuple(hit["hashes"]))
        current = [row for row in latest_by_identity.get(key, []) if row["id"] not in superseded]
        if len(current) != 1 or current[0]["status"] not in E.CLOSED:
            missing.add(key)
    return missing


# -- the manifests ------------------------------------------------------------------------------


def test_committed_manifests_are_byte_identical_to_generate_output() -> None:
    generated = B.generate_all()
    assert list(generated) == FORMS
    for name, record in generated.items():
        committed = (MANIFESTS / f"{name}.yaml").read_bytes()
        assert committed == B.dump_yaml(record).encode("utf-8"), (
            f"{name}: run apcy blueprint sat generate"
        )


def test_only_the_five_manifests_sit_beside_the_fixtures() -> None:
    assert sorted(p.name for p in MANIFESTS.glob("*.yaml")) == [f"{n}.yaml" for n in FORMS]


def test_committed_manifests_carry_the_appendix_b_digests() -> None:
    for name in FORMS:
        assert B.slot_digest(load_yaml(MANIFESTS / f"{name}.yaml")) == APPENDIX_B[name], name


def test_committed_manifests_pass_the_check_with_the_spec_pin(capsys) -> None:
    status, out, err = run(capsys, "check", "--root", str(MANIFESTS))
    assert (status, err) == (0, "") and "ok (5 form(s))" in out


# -- the freeze evidence ------------------------------------------------------------------------


def generated_fields_match(record: dict, entry: dict) -> bool:
    """What the tooling computes, compared apart from what a person records.

    The date, reviewer and report, and the findings, are the reviewer's. The findings are
    validated by the evidence checker, not compared here.
    """
    free = {key: entry[key] for key in REVIEWER_FIELDS}
    generated = E.freeze_round(record, **free)
    return {k: v for k, v in entry.items() if k != "findings"} == {
        k: v for k, v in generated.items() if k != "findings"
    }


@pytest.fixture(scope="module")
def evidence() -> dict[str, dict]:
    return {name: load_yaml(REVIEWS / name / "blueprint.yaml") for name in FORMS}


def test_the_freeze_check_passes_on_the_committed_evidence(capsys) -> None:
    status, out, err = run(capsys, "check", "--root", str(MANIFESTS), "--reviews", str(REVIEWS))
    assert (status, err) == (0, "") and "ok (5 form(s))" in out


def test_all_eleven_strict_freeze_files_and_the_batch_screen_exist() -> None:
    for name in FORMS:
        assert (REVIEWS / name / "blueprint.yaml").is_file(), name
    screen = load_screen_yaml(REVIEWS / "batch" / "screen.yaml")
    assert E.check_screen(screen) == []
    first = screen["rounds"][0]
    assert len(first["items"]) == 147
    assert first["pair_count"] == 10_731
    assert (
        first["inventory_hash"]
        == "387ef70cc82ff07e7685448c794db0314e151c7514ea1c23d748e7b67969f8ab"
    )
    assert (ROOT / first["report"]).is_file()
    events = first["adjudications"]
    assert events
    latest = screen["rounds"][-1]
    assert len(latest["items"]) == 735
    assert latest["pair_count"] == 269_745
    actual = raw_sat_screen(ROOT / "items" / "sat", ROOT / "registry" / "scenarios.yaml")
    actual_inventory = {row["id"]: row["hash"] for row in actual["inventory"]}
    assert actual["pair_count"] == 269_745
    assert {row["id"]: row["hash"] for row in latest["items"]} == actual_inventory
    assert latest["inventory_hash"] == actual["inventory_hash"]
    assert not _unclosed_matches(actual, screen)
    for name in FORMS:
        checks = load_yaml(REVIEWS / name / "checks.yaml")
        assert E.check_checks(load_yaml(MANIFESTS / f"{name}.yaml"), checks) == []
        current = checks["rounds"][-1]
        assert len(current["covered_items"]) == 147
        inventory = {row["id"]: row["hash"] for row in latest["items"]}
        assert all(inventory[row["id"]] == row["hash"] for row in current["covered_items"])
        assert (ROOT / current["report"]).is_file()


def test_a_missing_or_stale_screen_resolution_is_detected_without_full_inventory() -> None:
    hit = {"rule": "prompt-similarity", "items": ["sat-x-q01", "sat-x-q02"], "hashes": ["a", "b"]}
    history = {
        "rounds": [
            {
                "adjudications": [
                    {
                        "id": "sat-d-0001",
                        "rule": "prompt-similarity",
                        "items": ["sat-x-q01", "sat-x-q02"],
                        "hashes": ["a", "b"],
                        "status": "fixed",
                        "supersedes": "sat-d-0000",
                    }
                ]
            }
        ]
    }
    assert _unclosed_matches({"rows": [hit]}, history) == set()
    history["rounds"][0]["adjudications"][0]["hashes"] = ["stale", "b"]
    assert _unclosed_matches({"rows": [hit]}, history) == {
        ("prompt-similarity", ("sat-x-q01", "sat-x-q02"), ("a", "b"))
    }


def test_committed_evidence_is_exactly_what_the_tooling_writes(evidence) -> None:
    """Every row and byte follows from the manifest; only date, reviewer and report are free."""
    for name, record in B.generate_all().items():
        rounds = evidence[name]["rounds"]
        assert rounds
        assert generated_fields_match(record, rounds[-1])
        assert (REVIEWS / name / "blueprint.yaml").read_text(encoding="utf-8") == E.dump_evidence(
            evidence[name]
        )
        assert E.check_evidence(record, evidence[name]) == []


def test_the_freeze_rows_cover_every_slot_and_the_four_paths(evidence) -> None:
    for name, record in B.generate_all().items():
        entry = evidence[name]["rounds"][-1]
        assert entry["revision"] == record["blueprint_version"] == 1
        assert entry["blueprint_hash"] == E.blueprint_hash(record)
        assert len(entry["slots"]) == 147
        assert sum(1 for s in entry["slots"] if s["skill"].startswith("RW-")) == 81
        assert sum(1 for s in entry["slots"] if s["skill"].startswith("M-")) == 66
        assert [p["id"] for p in entry["paths"]] == ["ll", "lu", "ul", "uu"]
        for path in entry["paths"]:
            assert path["presented"] == len(path["item_ids"]) == 98
            assert path["scored"] + len(path["pretests"]) == 98
            assert len(set(path["item_ids"])) == 98
        assert (entry["content_count"], entry["solve_count"]) == (0, 0)
        assert entry["screen_status"] == "no-content"


def test_the_freeze_report_exists_and_is_the_same_for_the_five_forms(evidence) -> None:
    for name in FORMS:
        entry = evidence[name]["rounds"][-1]
        assert (ROOT / entry["report"]).is_file(), entry["report"]
    assert {evidence[n]["rounds"][-1]["report"] for n in FORMS} <= REPORTS
    assert len({evidence[n]["rounds"][-1]["report"] for n in FORMS}) == 1


def test_the_freeze_check_is_a_registered_gate() -> None:
    gates = (ROOT / "registry" / "gates.txt").read_text(encoding="utf-8").splitlines()
    assert gates.count(GATE) == 1


# -- the freeze command and a later round -------------------------------------------------------


def freeze(capsys, root: Path, reviews: Path, date: str = "2027-01-04") -> tuple[int, str, str]:
    return run(
        capsys,
        "freeze",
        "--root",
        str(root),
        "--reviews",
        str(reviews),
        "--date",
        date,
        "--reviewer-model",
        "synthetic-reviewer",
        "--report",
        "reviews/sat/synthetic.md",
    )


def test_freeze_is_deterministic_and_round_trips(tmp_path: Path, capsys) -> None:
    first, second = tmp_path / "a", tmp_path / "b"
    assert freeze(capsys, MANIFESTS, first)[0] == 0
    assert freeze(capsys, MANIFESTS, second)[0] == 0
    for name in FORMS:
        text = (first / name / "blueprint.yaml").read_bytes()
        assert text == (second / name / "blueprint.yaml").read_bytes()
        record = load_yaml(first / name / "blueprint.yaml")
        assert E.dump_evidence(record).encode() == text
    status, _, err = run(capsys, "check", "--root", str(MANIFESTS), "--reviews", str(first))
    assert (status, err) == (0, "")


def test_a_frozen_revision_is_not_frozen_twice(tmp_path: Path, capsys) -> None:
    assert freeze(capsys, MANIFESTS, tmp_path)[0] == 0
    before = (tmp_path / "sat-1" / "blueprint.yaml").read_bytes()
    status, _, err = freeze(capsys, MANIFESTS, tmp_path, "2027-01-05")
    assert status == 1 and "already frozen" in err
    assert (tmp_path / "sat-1" / "blueprint.yaml").read_bytes() == before


def test_a_revision_is_a_new_round_and_the_old_round_is_history(tmp_path: Path, capsys) -> None:
    roots = tmp_path / "forms"
    shutil.copytree(MANIFESTS, roots, ignore=shutil.ignore_patterns("fixtures"))
    reviews = tmp_path / "reviews"
    assert freeze(capsys, roots, reviews)[0] == 0
    for name in FORMS:
        path = roots / f"{name}.yaml"
        record = load_yaml(path)
        record["blueprint_version"] = 2
        path.write_text(B.dump_yaml(record), encoding="utf-8")
    assert freeze(capsys, roots, reviews, "2027-02-01")[0] == 0
    for name in FORMS:
        record = load_yaml(roots / f"{name}.yaml")
        saved = load_yaml(reviews / name / "blueprint.yaml")
        assert [r["revision"] for r in saved["rounds"]] == [1, 2]
        assert saved["rounds"][0]["blueprint_hash"] != saved["rounds"][1]["blueprint_hash"]
        assert E.check_evidence(record, saved) == []
        # The first round keeps every reservation and the four ordered path inventories.
        old = saved["rounds"][0]
        assert [row["id"] for row in old["slots"]] == [
            row["id"] for row in saved["rounds"][1]["slots"]
        ]
        assert [p["item_ids"] for p in old["paths"]] == [
            p["item_ids"] for p in saved["rounds"][1]["paths"]
        ]
    status, _, err = run(capsys, "check", "--root", str(roots), "--reviews", str(reviews))
    assert (status, err) == (0, "")


def test_freeze_refuses_manifests_that_fail_check(tmp_path: Path, capsys) -> None:
    roots = tmp_path / "forms"
    shutil.copytree(MANIFESTS, roots, ignore=shutil.ignore_patterns("fixtures"))
    (roots / "sat-3.yaml").unlink()
    status, _, err = freeze(capsys, roots, tmp_path / "reviews")
    assert status == 1 and "do not pass check" in err
    assert not (tmp_path / "reviews").exists()


def test_a_stale_committed_row_would_be_caught() -> None:
    record = B.generate_all()["sat-1"]
    evidence = copy.deepcopy(load_yaml(REVIEWS / "sat-1" / "blueprint.yaml"))
    evidence["rounds"][0]["slots"][0]["slot_hash"] = hashlib.sha256(b"x").hexdigest()
    assert "evidence slots" in {v.rule for v in E.check_evidence(record, evidence)}


def test_recording_the_independent_review_does_not_break_the_comparison(evidence) -> None:
    """A real reviewer, date, report path and a closed finding leave every computed field valid."""
    record = B.generate_all()["sat-1"]
    reviewed = copy.deepcopy(evidence["sat-1"])
    entry = reviewed["rounds"][0]
    entry["reviewer_model"] = "independent-reviewer"
    entry["date"] = "2026-12-22"
    entry["report"] = "reviews/sat/blueprint-freeze-r1-review.md"
    entry["findings"] = [
        {
            "id": "plan-1",
            "item": "sat-1-r1-q01",
            "criterion": "plan",
            "summary": "A note.",
            "status": "fixed",
        }
    ]
    assert entry["report"] in REPORTS
    assert generated_fields_match(record, entry)
    assert E.check_evidence(record, reviewed) == []
    entry["slots"][0]["slot_hash"] = hashlib.sha256(b"x").hexdigest()
    assert not generated_fields_match(record, entry)
