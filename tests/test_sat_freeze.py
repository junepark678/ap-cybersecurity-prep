"""`apcy blueprint sat freeze`: atomic batches, strict metadata, hostile files, carried findings."""

from __future__ import annotations

import fcntl
import os
import shutil
import stat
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
        if p.is_file() and p.name != ".freeze.lock"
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
    assert snapshot(reviews) == {}
    assert [p.name for p in reviews.iterdir()] == [".freeze.lock"], "no form directory is left"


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
    from apcy import sat_freeze

    real = sat_freeze.dump_evidence
    monkeypatch.setattr(
        sat_freeze, "dump_evidence", lambda e: real(e).replace("sat-1-r1-q01", "sat-1-r1-q99", 1)
    )
    status, _, err = freeze(capsys, forms, tmp_path / "r")
    assert status == 1 and "differs" in err
    assert snapshot(tmp_path / "r") == {}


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


# -- the publication design: one lock, owned staging files, snapshots ---------------------------


def leftovers(reviews: Path) -> list[str]:
    return [str(p.relative_to(reviews)) for p in sorted(reviews.rglob("*.freeze-*"))]


def no_traceback(err: str) -> None:
    assert "Traceback" not in err and "Error:" not in err.replace("OSError: ", "")


needs_user = pytest.mark.skipif(os.geteuid() == 0, reason="permissions do not bind root")


# R7: a stale staging name is never opened


def test_a_stale_staging_symlink_is_not_followed(forms, tmp_path, capsys) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("precious", encoding="utf-8")
    reviews = tmp_path / "r"
    (reviews / "sat-4").mkdir(parents=True)
    for stale in ("blueprint.yaml.freeze-tmp", ".blueprint.yaml.freeze-abcdefgh"):
        (reviews / "sat-4" / stale).symlink_to(sample)
    assert freeze(capsys, forms, reviews)[0] == 0
    assert sample.read_text(encoding="utf-8") == "precious"
    published = reviews / "sat-4" / "blueprint.yaml"
    assert published.is_file() and not published.is_symlink()
    assert (reviews / "sat-4" / "blueprint.yaml.freeze-tmp").is_symlink()
    assert run(capsys, "check", "--root", str(forms), "--reviews", str(reviews))[0] == 0


def test_a_destination_that_is_a_symlink_is_still_refused(forms, tmp_path, capsys) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("precious", encoding="utf-8")
    reviews = tmp_path / "r"
    (reviews / "sat-2").mkdir(parents=True)
    (reviews / "sat-2" / "blueprint.yaml").symlink_to(sample)
    status, _, err = freeze(capsys, forms, reviews)
    assert status == 1 and "sat-2" in err and "symbolic link" in err
    assert sample.read_text(encoding="utf-8") == "precious" and not leftovers(reviews)


# R8: one lock serializes whole operations


def test_a_second_freeze_started_between_replacements_is_refused(
    forms, tmp_path, capsys, monkeypatch
) -> None:
    reviews = tmp_path / "r"
    real, seen = os.replace, {"calls": 0, "inner": None}

    def interleave(source, target, *args, **kwargs):
        result = real(source, target, *args, **kwargs)
        seen["calls"] += 1
        if seen["calls"] == 1:
            seen["inner"] = freeze(
                capsys, forms, reviews, date="2027-03-01", model="second-reviewer"
            )
        return result

    monkeypatch.setattr(os, "replace", interleave)
    status, _, _ = freeze(capsys, forms, reviews)
    monkeypatch.setattr(os, "replace", real)
    inner_status, _, inner_err = seen["inner"]
    assert status == 0
    assert (
        inner_status == 1
        and "another freeze holds" in inner_err
        and "nothing was written" in inner_err
    )
    saved = {n: load_yaml(reviews / n / "blueprint.yaml") for n in FORMS}
    assert {n: len(v["rounds"]) for n, v in saved.items()} == dict.fromkeys(FORMS, 1)
    assert {v["rounds"][0]["reviewer_model"] for v in saved.values()} == {"synthetic-reviewer"}
    assert run(capsys, "check", "--root", str(forms), "--reviews", str(reviews))[0] == 0
    assert not leftovers(reviews)


def test_the_lock_is_released_after_success_and_after_failure(forms, tmp_path, capsys) -> None:
    reviews = tmp_path / "r"
    assert freeze(capsys, forms, reviews)[0] == 0
    status, _, err = freeze(capsys, forms, reviews, date="2027-01-05")
    assert status == 1 and "already frozen" in err and "another freeze" not in err
    bump(forms)
    assert freeze(capsys, forms, reviews, date="2027-02-01")[0] == 0


def test_a_lock_held_elsewhere_stops_the_freeze_without_writing(forms, tmp_path, capsys) -> None:
    reviews = tmp_path / "r"
    reviews.mkdir()
    descriptor = os.open(reviews / ".freeze.lock", os.O_WRONLY | os.O_CREAT, 0o644)
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        status, _, err = freeze(capsys, forms, reviews)
    finally:
        os.close(descriptor)
    assert status == 1 and "another freeze holds" in err
    assert snapshot(reviews) == {}
    assert freeze(capsys, forms, reviews)[0] == 0


def test_a_lock_file_that_is_a_symlink_is_refused(forms, tmp_path, capsys) -> None:
    target = tmp_path / "elsewhere"
    target.write_text("keep", encoding="utf-8")
    reviews = tmp_path / "r"
    reviews.mkdir()
    (reviews / ".freeze.lock").symlink_to(target)
    status, _, err = freeze(capsys, forms, reviews)
    assert status == 1 and "lock" in err
    no_traceback(err)
    assert target.read_text(encoding="utf-8") == "keep" and snapshot(reviews) == {}


# R9: staging and cleanup failures never leave files or raise


def test_a_partial_staging_write_is_cleaned_up(forms, frozen, capsys, monkeypatch) -> None:
    bump(forms)
    before = snapshot(frozen)
    real, calls = os.write, []

    def partial(descriptor, data):
        calls.append(descriptor)
        if len(calls) == 4:
            real(descriptor, bytes(data)[:5])
            raise OSError(28, "No space left on device")
        return real(descriptor, data)

    monkeypatch.setattr(os, "write", partial)
    status, _, err = freeze(capsys, forms, frozen, date="2027-02-01")
    monkeypatch.setattr(os, "write", real)
    assert status == 1 and "No space left" in err and "every file restored" in err
    no_traceback(err)
    assert snapshot(frozen) == before and not leftovers(frozen)
    assert freeze(capsys, forms, frozen, date="2027-02-01")[0] == 0


@needs_user
def test_a_read_only_directory_fails_cleanly_and_leaves_no_staging_file(
    forms, frozen, capsys
) -> None:
    bump(forms)
    before = snapshot(frozen)
    (frozen / "sat-4" / "blueprint.yaml.freeze-tmp").write_text("stale", encoding="utf-8")
    before["sat-4/blueprint.yaml.freeze-tmp"] = b"stale"
    os.chmod(frozen / "sat-4", 0o555)
    try:
        status, _, err = freeze(capsys, forms, frozen, date="2027-02-01")
    finally:
        os.chmod(frozen / "sat-4", 0o755)
    assert status == 1 and "sat-4" in err
    no_traceback(err)
    assert snapshot(frozen) == before
    assert [p for p in leftovers(frozen) if "blueprint.yaml.freeze-tmp" not in p] == []


def test_a_failing_cleanup_is_reported_not_raised(forms, frozen, capsys, monkeypatch) -> None:
    bump(forms)
    real_replace, real_unlink, calls = os.replace, os.unlink, []

    def fail_fourth(source, target, *args, **kwargs):
        calls.append(target)
        if len(calls) == 4:
            raise OSError(5, "Input/output error")
        return real_replace(source, target, *args, **kwargs)

    refused = []

    def stubborn(path, *args, **kwargs):
        if ".freeze-" in str(path) and not refused:
            refused.append(path)
            raise PermissionError(13, "Permission denied")
        return real_unlink(path, *args, **kwargs)

    monkeypatch.setattr(os, "replace", fail_fourth)
    monkeypatch.setattr(os, "unlink", stubborn)
    status, _, err = freeze(capsys, forms, frozen, date="2027-02-01")
    assert status == 1 and "Input/output error" in err and "could not remove" in err
    no_traceback(err)
    monkeypatch.undo()
    stale = [p for p in leftovers(frozen)]
    assert len(stale) == 1 and all(p.startswith("sat-4/") or p.startswith("sat-5/") for p in stale)
    for name in ("sat-1", "sat-2", "sat-3"):
        assert [r["revision"] for r in load_yaml(frozen / name / "blueprint.yaml")["rounds"]] == [1]


@needs_user
def test_an_inaccessible_parent_is_reported_not_raised(forms, frozen, capsys) -> None:
    bump(forms)
    before = snapshot(frozen)
    os.chmod(frozen / "sat-4", 0)
    try:
        status, _, err = freeze(capsys, forms, frozen, date="2027-02-01")
    finally:
        os.chmod(frozen / "sat-4", 0o755)
    assert status == 1 and "sat-4" in err and "Permission denied" in err
    no_traceback(err)
    assert snapshot(frozen) == before and not leftovers(frozen)


def test_a_destination_changed_after_planning_is_not_overwritten(
    forms, frozen, capsys, monkeypatch
) -> None:
    from apcy import sat_freeze

    bump(forms)
    real = sat_freeze.plan_freeze

    def plan_then_tamper(*args, **kwargs):
        result = real(*args, **kwargs)
        (frozen / "sat-3" / "blueprint.yaml").write_text("tampered\n", encoding="utf-8")
        return result

    monkeypatch.setattr(sat_freeze, "plan_freeze", plan_then_tamper)
    monkeypatch.setattr("apcy.sat_cli.plan_freeze", plan_then_tamper)
    status, _, err = freeze(capsys, forms, frozen, date="2027-02-01")
    assert status == 1 and "changed while the freeze was running" in err
    assert (frozen / "sat-3" / "blueprint.yaml").read_text(encoding="utf-8") == "tampered\n"
    assert not leftovers(frozen)
    for name in ("sat-1", "sat-2", "sat-4", "sat-5"):
        assert [r["revision"] for r in load_yaml(frozen / name / "blueprint.yaml")["rounds"]] == [1]


def test_a_new_file_keeps_the_umask_mode(forms, tmp_path, capsys) -> None:
    reviews = tmp_path / "r"
    assert freeze(capsys, forms, reviews)[0] == 0
    mask = os.umask(0)
    os.umask(mask)
    mode = stat.S_IMODE((reviews / "sat-1" / "blueprint.yaml").stat().st_mode)
    assert mode == 0o666 & ~mask


# R10: line and paragraph separators are not one line


@pytest.mark.parametrize("separator", ["\u2028", "\u2029", "\x85", "\x0b", "\x0c"])
def test_a_line_separator_in_the_reviewer_is_refused(separator, forms, tmp_path, capsys) -> None:
    status, _, err = freeze(capsys, forms, tmp_path / "r", model=f"a{separator}b")
    assert status == 1 and "reviewer_model" in err
    assert snapshot(tmp_path / "r") == {}


@pytest.mark.parametrize("separator", ["\u2028", "\u2029"])
def test_the_checker_rejects_a_line_separator_in_a_round(separator) -> None:
    record = B.generate_all()["sat-1"]
    evidence = E.freeze_evidence(
        record, date="2027-01-04", reviewer_model=f"a{separator}b", report="reviews/sat/a.md"
    )
    found = E.check_evidence(record, evidence)
    assert {v.rule for v in found} == {"evidence rounds"}


# R12: a path component that is a link or an alias never reaches a write


def tree(root: Path) -> list[str]:
    """Every entry under `root`, links and directories included, lock file excluded."""
    return sorted(
        f"{p.relative_to(root)}{'@' if p.is_symlink() else ''}"
        for p in root.rglob("*")
        if p.name != ".freeze.lock"
    )


def refused(capsys, forms, reviews, *, needle: str, date: str = "2027-02-01") -> str:
    status, _, err = freeze(capsys, forms, reviews, date=date)
    assert status == 1 and needle in err, err
    no_traceback(err)
    assert not leftovers(reviews)
    return err


def test_a_symlinked_form_directory_is_refused_not_published_twice(forms, tmp_path, capsys) -> None:
    reviews = tmp_path / "r"
    (reviews / "sat-3").mkdir(parents=True)
    (reviews / "sat-4").symlink_to("sat-3")
    refused(capsys, forms, reviews, needle="sat-4: is a symbolic link", date="2026-12-21")
    assert tree(reviews) == ["sat-3", "sat-4@"]
    assert run(capsys, "check", "--root", str(forms), "--reviews", str(reviews))[0] == 0


def test_a_symlinked_form_directory_leaves_a_frozen_set_untouched(
    forms, frozen, tmp_path, capsys
) -> None:
    bump(forms)
    before, shape = snapshot(frozen), tree(frozen)
    shutil.rmtree(frozen / "sat-2")
    (frozen / "sat-2").symlink_to("sat-1")
    before = {k: v for k, v in before.items() if not k.startswith("sat-2/")}
    refused(capsys, forms, frozen, needle="sat-2: is a symbolic link")
    assert snapshot(frozen) == before
    assert sorted(set(tree(frozen)) - {"sat-2@"}) == sorted(
        set(shape) - {"sat-2", "sat-2/blueprint.yaml"}
    )


def test_a_symlink_to_a_missing_directory_is_refused_and_not_created_through(
    forms, tmp_path, capsys
) -> None:
    reviews, away = tmp_path / "r", tmp_path / "away"
    reviews.mkdir()
    (reviews / "sat-5").symlink_to(away)
    refused(capsys, forms, reviews, needle="sat-5: is a symbolic link")
    assert not away.exists() and tree(reviews) == ["sat-5@"]


def test_a_symlinked_review_root_is_refused(forms, tmp_path, capsys) -> None:
    real = tmp_path / "real"
    real.mkdir()
    reviews = tmp_path / "link"
    reviews.symlink_to(real)
    err = refused(capsys, forms, reviews, needle="symbolic link", date="2027-01-04")
    assert "review directory" in err
    assert list(real.iterdir()) == []


def test_a_form_directory_that_is_a_file_is_refused_by_name(forms, tmp_path, capsys) -> None:
    reviews = tmp_path / "r"
    reviews.mkdir()
    (reviews / "sat-1").write_text("x", encoding="utf-8")
    refused(capsys, forms, reviews, needle="sat-1: is not a directory")
    assert tree(reviews) == ["sat-1"]


def test_two_destination_files_that_are_one_inode_are_refused(forms, frozen, capsys) -> None:
    bump(forms)
    before = snapshot(frozen)
    (frozen / "sat-4" / "blueprint.yaml").unlink()
    os.link(frozen / "sat-3" / "blueprint.yaml", frozen / "sat-4" / "blueprint.yaml")
    before["sat-4/blueprint.yaml"] = before["sat-3/blueprint.yaml"]
    refused(capsys, forms, frozen, needle="are the same file or directory")
    assert snapshot(frozen) == before


def test_aliased_directories_are_refused_by_identity(forms, tmp_path, capsys, monkeypatch) -> None:
    """Hard-linked or bind-mounted directories share (st_dev, st_ino); here every one does."""
    from apcy import sat_freeze

    reviews = tmp_path / "r"
    for name in FORMS:
        (reviews / name).mkdir(parents=True)
    monkeypatch.setattr(sat_freeze, "identity", lambda info: (1, 1))
    err = refused(capsys, forms, reviews, needle="are the same file or directory")
    assert "sat-1 and sat-2" in err or "the review directory and sat-1" in err
    assert snapshot(reviews) == {}


def test_a_directory_swapped_after_planning_is_never_written_through(
    forms, frozen, capsys, monkeypatch
) -> None:
    from apcy import sat_freeze

    bump(forms)
    real = sat_freeze.plan_freeze

    def plan_then_swap(*args, **kwargs):
        result = real(*args, **kwargs)
        (frozen / "sat-5").rename(frozen / "sat-5.moved")
        (frozen / "sat-5").symlink_to("sat-1")
        return result

    monkeypatch.setattr("apcy.sat_cli.plan_freeze", plan_then_swap)
    refused(capsys, forms, frozen, needle="sat-5: was replaced while the freeze was running")
    for name in ("sat-1", "sat-2", "sat-3", "sat-4", "sat-5.moved"):
        assert [r["revision"] for r in load_yaml(frozen / name / "blueprint.yaml")["rounds"]] == [1]
    assert (frozen / "sat-5").is_symlink()


def test_a_failed_first_freeze_removes_the_directories_it_created(
    forms, tmp_path, capsys, monkeypatch
) -> None:
    reviews = tmp_path / "r"
    real, calls = os.replace, []

    def flaky(*args, **kwargs):
        calls.append(args)
        if len(calls) == 5:
            raise OSError(5, "Input/output error")
        return real(*args, **kwargs)

    monkeypatch.setattr(os, "replace", flaky)
    status, _, err = freeze(capsys, forms, reviews)
    monkeypatch.setattr(os, "replace", real)
    assert status == 1 and "every file restored" in err
    assert tree(reviews) == []


# R13: every directory this run created is removed, whether or not its handle was ever opened


@needs_user
def test_a_directory_that_cannot_be_opened_after_creation_is_still_removed(
    forms, tmp_path, capsys
) -> None:
    reviews = tmp_path / "r"
    reviews.mkdir()
    before = os.umask(0o777)  # new directories get mode 000: opening them fails
    try:
        status, _, err = freeze(capsys, forms, reviews)
    finally:
        os.umask(before)
    assert status == 1 and "sat-1" in err
    no_traceback(err)
    assert tree(reviews) == []
    assert [p.name for p in reviews.iterdir()] == [".freeze.lock"]

    lock = reviews / ".freeze.lock"
    created = lock.lstat()
    assert stat.S_ISREG(created.st_mode) and created.st_uid == os.geteuid()
    assert stat.S_IMODE(created.st_mode) == 0
    status, _, err = freeze(capsys, forms, reviews)
    assert status == 1 and "cannot open the lock" in err
    no_traceback(err)
    assert tree(reviews) == []

    lock.chmod(stat.S_IMODE(created.st_mode) | stat.S_IRUSR | stat.S_IWUSR)
    assert freeze(capsys, forms, reviews)[0] == 0
    recovered = lock.lstat()
    assert (recovered.st_dev, recovered.st_ino) == (created.st_dev, created.st_ino)
    assert stat.S_IMODE(recovered.st_mode) == 0o600


def test_an_open_failure_right_after_creating_a_directory_removes_every_new_directory(
    forms, tmp_path, capsys, monkeypatch
) -> None:
    from apcy import sat_freeze

    reviews = tmp_path / "r"
    real = sat_freeze.open_form

    def flaky(session, name):
        if name == "sat-2" and os.path.lexists(session.reviews / name):
            raise OSError(5, "Input/output error")
        return real(session, name)

    monkeypatch.setattr(sat_freeze, "open_form", flaky)
    status, _, err = freeze(capsys, forms, reviews)
    monkeypatch.setattr(sat_freeze, "open_form", real)
    assert status == 1 and "Input/output error" in err and "every file restored" in err
    no_traceback(err)
    assert [p.name for p in reviews.iterdir()] == [".freeze.lock"]
    assert freeze(capsys, forms, reviews)[0] == 0


def test_a_failing_directory_removal_does_not_skip_the_others(
    forms, tmp_path, capsys, monkeypatch
) -> None:
    reviews = tmp_path / "r"
    real, calls = os.rmdir, []

    def flaky_rmdir(path, *args, **kwargs):
        calls.append(path)
        if path == "sat-1":
            raise OSError(16, "Device or resource busy")
        return real(path, *args, **kwargs)

    def fail_replace(*args, **kwargs):
        raise OSError(5, "Input/output error")

    monkeypatch.setattr(os, "rmdir", flaky_rmdir)
    monkeypatch.setattr(os, "replace", fail_replace)
    status, _, err = freeze(capsys, forms, reviews)
    monkeypatch.undo()
    assert status == 1 and "could not remove the directory sat-1" in err
    no_traceback(err)
    assert sorted(calls) == FORMS, "each created directory was tried"
    assert sorted(p.name for p in reviews.iterdir() if p.is_dir()) == ["sat-1"]


# R15: a directory that vanishes right after it is created is a refusal, with a full rollback


@pytest.mark.parametrize("position", range(5), ids=FORMS)
def test_a_directory_that_vanishes_after_creation_rolls_everything_back(
    position, forms, tmp_path, capsys, monkeypatch
) -> None:
    committed = load_yaml(ROOT / "reviews" / "sat" / "sat-1" / "blueprint.yaml")["rounds"][0]
    metadata = {
        "date": committed["date"],
        "model": committed["reviewer_model"],
        "report": committed["report"],
    }
    reviews = tmp_path / "r"
    real_mkdir, real_rmdir = os.mkdir, os.rmdir

    def vanishing(path, *args, **kwargs):
        real_mkdir(path, *args, **kwargs)
        if path == FORMS[position]:
            real_rmdir(path, dir_fd=kwargs["dir_fd"])

    monkeypatch.setattr(os, "mkdir", vanishing)
    status, _, err = freeze(capsys, forms, reviews, **metadata)
    monkeypatch.setattr(os, "mkdir", real_mkdir)
    assert status == 1 and f"{FORMS[position]}: disappeared after creation" in err, err
    assert "every file restored" in err
    no_traceback(err)
    assert [p.name for p in reviews.iterdir()] == [".freeze.lock"]

    assert freeze(capsys, forms, reviews, **metadata)[0] == 0
    assert not leftovers(reviews)
    written = {n: (reviews / n / "blueprint.yaml").read_bytes() for n in FORMS}
    assert len(set(written.values())) == 5, "five distinct evidence files"
    for name in FORMS:
        shipped = load_yaml(ROOT / "reviews" / "sat" / name / "blueprint.yaml")
        shipped["rounds"][0]["findings"] = []  # a recorded review may add findings
        assert written[name] == E.dump_evidence(shipped).encode("utf-8"), name
