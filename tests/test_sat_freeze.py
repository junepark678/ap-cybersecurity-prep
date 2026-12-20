"""`apcy blueprint sat freeze`: atomic batches, strict metadata, hostile files, carried findings."""

from __future__ import annotations

import os
import shutil
from pathlib import Path

import pytest
from apcy import sat_blueprint as B
from apcy import sat_evidence as E
from apcy.blueprint_cli import blueprint_main
from apcy.yamlio import load_yaml

ROOT = Path(__file__).resolve().parents[1]
MANIFESTS = ROOT / "blueprints" / "sat"
FORMS = [f"sat-{n}" for n in range(1, 6)]
FINDING = {
    "id": "plan-1",
    "item": "sat-1-r1-q01",
    "criterion": "plan",
    "summary": "Check the opening slot.",
    "status": "open",
}


def run(capsys, *argv: str) -> tuple[int, str, str]:
    status = blueprint_main(["sat", *argv])
    captured = capsys.readouterr()
    return status, captured.out, captured.err


def freeze(
    capsys,
    root: Path,
    reviews: Path,
    *,
    date: str = "2027-01-04",
    model: str = "synthetic-reviewer",
    report: str = "reviews/sat/synthetic.md",
) -> tuple[int, str, str]:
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
        model,
        "--report",
        report,
    )


@pytest.fixture
def forms(tmp_path: Path) -> Path:
    target = tmp_path / "forms"
    shutil.copytree(MANIFESTS, target, ignore=shutil.ignore_patterns("fixtures"))
    return target


def bump(forms: Path) -> None:
    for name in FORMS:
        path = forms / f"{name}.yaml"
        record = load_yaml(path)
        record["blueprint_version"] += 1
        path.write_text(B.dump_yaml(record), encoding="utf-8")


def snapshot(reviews: Path) -> dict[str, bytes]:
    return {
        str(p.relative_to(reviews)): p.read_bytes()
        for p in sorted(reviews.rglob("*"))
        if p.is_file()
    }


@pytest.fixture
def frozen(forms: Path, tmp_path: Path, capsys) -> Path:
    reviews = tmp_path / "reviews"
    assert freeze(capsys, forms, reviews)[0] == 0
    return reviews


# -- R1: a batch is all or nothing --------------------------------------------------------------


def test_a_bad_last_destination_leaves_every_file_as_it_was(forms, frozen, capsys) -> None:
    bump(forms)
    (frozen / "sat-5" / "blueprint.yaml").unlink()
    (frozen / "sat-5" / "blueprint.yaml").mkdir()
    before = snapshot(frozen)
    status, _, err = freeze(capsys, forms, frozen, date="2027-02-01")
    assert status == 1 and "sat-5" in err and "Traceback" not in err
    assert snapshot(frozen) == before
    (frozen / "sat-5" / "blueprint.yaml").rmdir()
    # Nothing was half frozen, so the same call now succeeds for sat-5 only after it is restored.
    shutil.copy(
        MANIFESTS.parent.parent / "reviews" / "sat" / "sat-5" / "blueprint.yaml",
        frozen / "sat-5" / "blueprint.yaml",
    )
    assert freeze(capsys, forms, frozen, date="2027-02-01")[0] == 0


def test_a_write_failure_rolls_every_file_back(forms, frozen, capsys, monkeypatch) -> None:
    bump(forms)
    before = snapshot(frozen)
    real, calls = os.replace, []

    def flaky(source, target, *args, **kwargs):
        calls.append(target)
        if len(calls) == 4:
            raise OSError("disk full")
        return real(source, target, *args, **kwargs)

    monkeypatch.setattr(os, "replace", flaky)
    status, _, err = freeze(capsys, forms, frozen, date="2027-02-01")
    assert status == 1 and "disk full" in err and "restored" in err
    assert snapshot(frozen) == before
    monkeypatch.setattr(os, "replace", real)
    assert freeze(capsys, forms, frozen, date="2027-02-01")[0] == 0


def test_a_failed_first_freeze_leaves_no_directory_behind(
    forms, tmp_path, capsys, monkeypatch
) -> None:
    reviews = tmp_path / "fresh"
    real, calls = os.replace, []

    def flaky(source, target, *args, **kwargs):
        calls.append(target)
        if len(calls) == 3:
            raise OSError("disk full")
        return real(source, target, *args, **kwargs)

    monkeypatch.setattr(os, "replace", flaky)
    assert freeze(capsys, forms, reviews)[0] == 1
    assert not reviews.exists() or snapshot(reviews) == {}


# -- R2 / R3: the metadata is validated as whole strings ------------------------------------------


@pytest.mark.parametrize(
    "date",
    [
        "2026-02-29",
        "2026-13-00",
        "2026-00-10",
        "2026-12-32",
        "2026-12-21\n",
        "20261221",
        "2026-1-5",
    ],
)
def test_an_impossible_or_inexact_date_is_refused_without_writing(
    date, forms, tmp_path, capsys
) -> None:
    status, _, err = freeze(capsys, forms, tmp_path / "r", date=date)
    assert status == 1 and "date" in err
    assert not (tmp_path / "r").exists()


def test_a_real_leap_day_is_accepted(forms, tmp_path, capsys) -> None:
    assert freeze(capsys, forms, tmp_path / "r", date="2028-02-29")[0] == 0
    assert run(capsys, "check", "--root", str(forms), "--reviews", str(tmp_path / "r"))[0] == 0


def test_the_checker_rejects_a_date_that_is_not_a_day() -> None:
    record = B.generate_all()["sat-1"]
    for date in ("2026-02-29", "2026-13-00", "2026-12-21\n"):
        evidence = E.freeze_evidence(
            record, date=date, reviewer_model="r", report="reviews/sat/a.md"
        )
        assert "evidence rounds" in {v.rule for v in E.check_evidence(record, evidence)}, date
    ok = E.freeze_evidence(record, date="2028-02-29", reviewer_model="r", report="reviews/sat/a.md")
    assert E.check_evidence(record, ok) == []


@pytest.mark.parametrize(
    ("model", "report"),
    [
        ("synthetic", "reviews/sat/r.md\n"),
        ("A\x7fB", "reviews/sat/r.md"),
        ("A\tB", "reviews/sat/r.md"),
        ("A​B", "reviews/sat/r.md"),
        ("synthetic\n", "reviews/sat/r.md"),
        (" synthetic", "reviews/sat/r.md"),
        ("synthetic", "reviews/sat/../r.md"),
    ],
)
def test_metadata_that_would_not_survive_the_file_is_refused(
    model, report, forms, tmp_path, capsys
) -> None:
    status, _, err = freeze(capsys, forms, tmp_path / "r", model=model, report=report)
    assert status == 1 and "Traceback" not in err
    assert not (tmp_path / "r").exists()


def test_the_written_text_is_reloaded_and_compared_before_any_write(
    forms, tmp_path, capsys, monkeypatch
) -> None:
    from apcy import sat_cli

    real = sat_cli.dump_evidence
    monkeypatch.setattr(
        sat_cli, "dump_evidence", lambda e: real(e).replace("sat-1-r1-q01", "sat-1-r1-q99", 1)
    )
    status, _, err = freeze(capsys, forms, tmp_path / "r")
    assert status == 1 and "differs" in err
    assert not (tmp_path / "r").exists()


# -- R4: an existing file is validated before it is read ---------------------------------------


@pytest.mark.parametrize(
    "text",
    [
        "",
        "null\n",
        "[]\n",
        "rounds: [{}]\n",
        "form: sat-1\nrounds: [{}]\n",
        "schema_version: 1\nform: sat-2\nrounds: []\n",
        "a: [\n",
        "a: 1\na: 2\n",
    ],
)
def test_an_invalid_existing_file_is_reported_and_never_overwritten(
    text, forms, tmp_path, capsys
) -> None:
    reviews = tmp_path / "r"
    (reviews / "sat-1").mkdir(parents=True)
    path = reviews / "sat-1" / "blueprint.yaml"
    path.write_text(text, encoding="utf-8")
    status, _, err = freeze(capsys, forms, reviews)
    assert status == 1 and "sat-1" in err and "Traceback" not in err
    assert path.read_text(encoding="utf-8") == text
    assert snapshot(reviews) == {"sat-1/blueprint.yaml": text.encode()}


def test_a_directory_in_place_of_a_parent_is_reported(forms, tmp_path, capsys) -> None:
    reviews = tmp_path / "r"
    reviews.mkdir()
    (reviews / "sat-2").write_text("not a directory", encoding="utf-8")
    status, _, err = freeze(capsys, forms, reviews)
    assert status == 1 and "sat-2" in err and "Traceback" not in err
    assert snapshot(reviews) == {"sat-2": b"not a directory"}


def test_an_empty_rounds_file_gets_its_first_round(forms, tmp_path, capsys) -> None:
    reviews = tmp_path / "r"
    (reviews / "sat-1").mkdir(parents=True)
    (reviews / "sat-1" / "blueprint.yaml").write_text(
        "schema_version: 1\nform: sat-1\nrounds: []\n"
    )
    assert freeze(capsys, forms, reviews)[0] == 0
    assert len(load_yaml(reviews / "sat-1" / "blueprint.yaml")["rounds"]) == 1


# -- R5: unresolved findings travel with the freeze --------------------------------------------


def with_finding(path: Path, finding: dict) -> None:
    saved = load_yaml(path)
    saved["rounds"][-1]["findings"] = [finding]
    path.write_text(E.dump_evidence(saved), encoding="utf-8")


@pytest.mark.parametrize("status", ["open", "disputed"])
def test_an_unresolved_finding_is_carried_into_the_next_round(
    status, forms, frozen, capsys
) -> None:
    finding = {**FINDING, "status": status}
    with_finding(frozen / "sat-1" / "blueprint.yaml", finding)
    assert run(capsys, "check", "--root", str(forms), "--reviews", str(frozen))[0] == 0
    bump(forms)
    assert freeze(capsys, forms, frozen, date="2027-02-01")[0] == 0
    saved = load_yaml(frozen / "sat-1" / "blueprint.yaml")
    assert [r["findings"] for r in saved["rounds"]] == [[finding], [finding]]
    assert load_yaml(frozen / "sat-2" / "blueprint.yaml")["rounds"][1]["findings"] == []
    assert run(capsys, "check", "--root", str(forms), "--reviews", str(frozen))[0] == 0


def test_a_closed_finding_is_not_carried(forms, frozen, capsys) -> None:
    with_finding(frozen / "sat-1" / "blueprint.yaml", {**FINDING, "status": "fixed"})
    bump(forms)
    assert freeze(capsys, forms, frozen, date="2027-02-01")[0] == 0
    assert load_yaml(frozen / "sat-1" / "blueprint.yaml")["rounds"][1]["findings"] == []
