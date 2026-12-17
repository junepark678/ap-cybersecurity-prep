"""Council review ledger: schema, clearance status, next scope and bundles.

Every test that reads a build uses a real `apcy compile` of the fx-full fixture (60 questions and
the free-response section) in a temporary repository root. PDFs are synthetic.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy import council
from apcy.assemble import main as compile_main
from apcy.council import CouncilError, ledger_errors, load_build, next_stage, status
from helpers import FIXTURES, edit_yaml

EXAM = "fx-full"
DATE = "2026-12-17"
STAGES = council.STAGES
ITEM_Q05 = f"{EXAM}-q05"
ITEM_Q06 = f"{EXAM}-q06"

TOKENS = {
    "answer-key": b"TOKEN-KEY-7f3a91",
    "explanations": b"TOKEN-EXPLANATION-91c2d4",
    "scoring-guidelines": b"TOKEN-RUBRIC-b44e07",
    "score-worksheet": b"TOKEN-WORKSHEET-0d1e5a",
}
OPEN_TOKENS = {
    "section-i": b"OPEN-SECTION-ONE",
    "section-ii": b"OPEN-SECTION-TWO",
    "answer-sheet": b"OPEN-ANSWER-SHEET",
}
PAGES = {"section-i.pdf": 6, "section-ii.pdf": 3, "answer-sheet.pdf": 1}


# -- fixtures and builders -----------------------------------------------------------------------


def compile_build(root: Path) -> None:
    assert compile_main([str(root / "exams" / EXAM), "-o", str(root / "build" / EXAM)]) == 0


def write_pdfs(
    root: Path,
    *,
    changed: frozenset[tuple[str, int]] = frozenset(),
    pages: dict[str, int] | None = None,
    with_pages_json: bool = True,
) -> list[dict[str, Any]]:
    """Synthetic PDFs plus a pages.json in the #11 shape; `changed` pages get another hash."""
    directory = root / "build" / EXAM / "pdf"
    directory.mkdir(parents=True, exist_ok=True)
    # The renderer writes its own copy before typesetting and publishes pages.json last.
    shutil.copyfile(directory.parent / "key.csv", directory / "key.csv")
    for name, token in {**OPEN_TOKENS, **TOKENS}.items():
        (directory / f"{name}.pdf").write_bytes(b"%PDF-1.4\n% " + token + b"\n%%EOF\n")
    rows = [
        {
            "document": document,
            "page": page,
            "sha256": hashlib.sha256(
                f"{document}:{page}:{(document, page) in changed}".encode()
            ).hexdigest(),
        }
        for document, count in (pages or PAGES).items()
        for page in range(1, count + 1)
    ]
    path = directory / "pages.json"
    if with_pages_json:
        path.write_text(json.dumps({"pages": rows}, indent=2), encoding="utf-8")
    else:
        path.unlink(missing_ok=True)
    return rows


@pytest.fixture(scope="module")
def base(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("council-base")
    shutil.copytree(FIXTURES / EXAM, root / "exams" / EXAM)
    compile_build(root)
    return root


@pytest.fixture
def repo(base: Path, tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    shutil.copytree(base, root)
    write_pdfs(root)
    return root


def change_item(root: Path, number: int = 5) -> None:
    """Edit one item's stem in the source records and recompile."""
    path = root / "exams" / EXAM / "items" / f"q{number:02d}.yaml"
    edit_yaml(path, lambda data: data["stem"][0].__setitem__("text", f"Changed stem {number}."))
    compile_build(root)


def change_frq(root: Path) -> None:
    path = root / "exams" / EXAM / "frq.yaml"
    edit_yaml(path, lambda data: data["parts"][0]["prompt"][0].__setitem__("text", "Changed."))
    compile_build(root)


def page_rows(root: Path) -> list[dict[str, Any]]:
    return json.loads((root / "build" / EXAM / "pdf" / "pages.json").read_text())["pages"]


def make_round(
    root: Path,
    stage: str,
    *,
    n: int = 1,
    date: str = DATE,
    items: list[str] | None = None,
    scores: dict[str, Any] | None = None,
    findings: list[dict[str, Any]] | None = None,
    pages: bool = True,
) -> dict[str, Any]:
    """A fully approving round at the current build, covering `items` (default: everything)."""
    build = load_build(root, EXAM)
    report = f"reviews/{EXAM}/{stage}-r{n}.md"
    (root / report).parent.mkdir(parents=True, exist_ok=True)
    (root / report).write_text("report\n", encoding="utf-8")
    covered = [
        {"id": item, "hash": digest, "full_solve": True}
        for item, digest in build.items.items()
        if items is None or item in items
    ]
    row: dict[str, Any] = {
        "stage": stage,
        "reviewer_model": f"fixture-{stage}",
        "date": date,
        "exam_hash": build.exam_hash,
        "scores": scores if scores is not None else {key: 100 for key in council.SCORE_KEYS},
        "covered_items": covered,
        "findings": findings or [],
        "report": report,
    }
    if pages and build.pages is not None:
        row["pages"] = page_rows(root)
    return row


def write_ledger(root: Path, rounds: list[dict[str, Any]], exam: str = EXAM) -> None:
    path = root / "reviews" / exam / "ledger.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    body = {"exam": exam, "rounds": rounds} if exam != "batch" else {"rounds": rounds}
    path.write_text(yaml.safe_dump(body, sort_keys=False), encoding="utf-8")


def approve_all(root: Path, *, n: int = 1, **kwargs: Any) -> list[dict[str, Any]]:
    return [make_round(root, stage, n=n, **kwargs) for stage in STAGES]


# -- AC1, AC2: clearance and what changed ----------------------------------------------------------


def test_every_stage_approving_the_current_hashes_is_cleared(repo: Path) -> None:
    write_ledger(repo, approve_all(repo))
    report = status(repo, EXAM)
    assert report["cleared"] is True
    for stage in STAGES:
        assert report["stages"][stage] == {
            "rounds": 1,
            "satisfied": True,
            "missing_items": [],
            "whole_exam_due": False,
            "whole_exam_criteria_due": [],
            "unresolved_findings": [],
            "scores_unset": [],
            "scores_below_100": {},
        }
    assert next_stage(repo, EXAM) == {
        "exam": EXAM,
        "stage": None,
        "scope": None,
        "cleared": True,
    }


def test_cleared_covers_the_free_response_section_as_well_as_the_questions(repo: Path) -> None:
    build = load_build(repo, EXAM)
    assert list(build.items)[-1] == "frq" and len(build.items) == 61
    assert (
        build.items["frq"]
        == json.loads((repo / "build" / EXAM / "hashes.json").read_text())["frq_hash"]
    )


def test_one_changed_item_is_listed_for_all_stages_and_whole_exam_criteria_are_due(
    repo: Path,
) -> None:
    write_ledger(repo, approve_all(repo))
    change_item(repo, 5)
    report = status(repo, EXAM)
    assert report["cleared"] is False
    for stage in STAGES:
        state = report["stages"][stage]
        assert state["missing_items"] == [ITEM_Q05]
        assert state["whole_exam_due"] is True
        assert state["whole_exam_criteria_due"] == ["5", "7", "8", "9"]
        assert state["satisfied"] is False


def test_changing_a_shared_stimulus_reopens_only_its_set(repo: Path) -> None:
    write_ledger(repo, approve_all(repo))
    path = repo / "exams" / EXAM / "stimuli" / f"{EXAM}-s01.yaml"
    edit_yaml(path, lambda record: record.update(title="Revised set"))
    compile_build(repo)
    for state in status(repo, EXAM)["stages"].values():
        assert state["missing_items"] == [f"{EXAM}-q10", f"{EXAM}-q11"]


def test_manifest_change_requires_whole_exam_review_without_new_solves(repo: Path) -> None:
    write_ledger(repo, approve_all(repo))
    edit_yaml(repo / "exams" / EXAM / "manifest.yaml", lambda record: record.update(title="New"))
    compile_build(repo)
    write_pdfs(repo)
    scope = next_stage(repo, EXAM)["scope"]
    assert scope["items"] == []
    assert scope["criteria"] == ["5", "7", "8", "9", "overall"]


def test_a_changed_free_response_section_is_listed_as_frq(repo: Path) -> None:
    write_ledger(repo, approve_all(repo))
    change_frq(repo)
    assert [status(repo, EXAM)["stages"][s]["missing_items"] for s in STAGES] == [["frq"]] * 3


def test_no_ledger_is_not_cleared_and_every_item_is_missing(repo: Path) -> None:
    report = status(repo, EXAM)
    assert report["cleared"] is False
    for stage in STAGES:
        state = report["stages"][stage]
        assert state["rounds"] == 0 and state["whole_exam_due"] is True
        assert state["missing_items"] == list(load_build(repo, EXAM).items)
        assert state["scores_unset"] == list(council.SCORE_KEYS)


def test_an_empty_ledger_is_not_cleared(repo: Path) -> None:
    write_ledger(repo, [])
    assert status(repo, EXAM)["cleared"] is False


def test_a_ledger_for_an_older_build_does_not_clear(repo: Path) -> None:
    write_ledger(repo, approve_all(repo))
    change_frq(repo)
    change_item(repo, 9)
    assert status(repo, EXAM)["cleared"] is False


# -- AC3: the 100 rule ----------------------------------------------------------------------------


def errors_of(root: Path, rounds: list[dict[str, Any]]) -> list[str]:
    return ledger_errors({"exam": EXAM, "rounds": rounds}, exam=EXAM, root=root)


@pytest.mark.parametrize("criterion", ["1", "2", "3", "4", "6"])
def test_a_perfect_item_criterion_with_incomplete_coverage_is_rejected(
    repo: Path, criterion: str
) -> None:
    row = make_round(repo, "astra")
    row["covered_items"][3]["full_solve"] = False
    row["scores"] = {criterion: 100}
    assert any("full_solve" in e for e in errors_of(repo, [row]))


@pytest.mark.parametrize("criterion", council.ITEM_CRITERIA)
def test_gate_rejects_an_omitted_solve_even_without_build_output(
    repo: Path, criterion: str, capsys: pytest.CaptureFixture[str]
) -> None:
    row = make_round(repo, "astra", scores={criterion: 100})
    row["covered_items"].pop()  # omits the FRQ while every submitted row is a full solve
    write_ledger(repo, [row])
    shutil.rmtree(repo / "build")
    assert council.main(["check", "--root", str(repo)]) == 1
    assert "no full solve at the current hash for frq" in capsys.readouterr().err


def test_a_perfect_item_criterion_without_any_coverage_is_rejected(repo: Path) -> None:
    row = make_round(repo, "astra", scores={"1": 100})
    row["covered_items"] = []
    assert any("covered_items" in e for e in errors_of(repo, [row]))


def test_incomplete_coverage_may_still_record_findings_and_other_scores(repo: Path) -> None:
    row = make_round(
        repo,
        "astra",
        scores={"1": 90, "5": 100, "7": 100, "8": 100, "9": 100},
        findings=[{"id": "F-1", "status": "open"}],
    )
    row["covered_items"][0]["full_solve"] = False
    assert errors_of(repo, [row]) == []


def test_the_rule_applies_to_criterion_100_only(repo: Path) -> None:
    row = make_round(repo, "astra", scores={"1": 99, "2": 0, "3": None, "5": 100})
    row["covered_items"][0]["full_solve"] = False
    assert errors_of(repo, [row]) == []


def test_council_check_rejects_the_incomplete_perfect_round_from_the_command_line(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    row = make_round(repo, "astra", scores={"1": 100})
    row["covered_items"][0]["full_solve"] = False
    write_ledger(repo, [row])
    assert council.main(["check", "--root", str(repo)]) == 1
    assert "full_solve" in capsys.readouterr().err


# -- partial scores -------------------------------------------------------------------------------


def test_unset_scores_are_distinct_from_zero(repo: Path) -> None:
    scores = {"1": 0, "2": None, "3": 100, "4": 100, "5": 100, "6": 100, "7": 100, "9": 100}
    write_ledger(repo, [make_round(repo, "astra", scores=scores)])
    state = status(repo, EXAM)["stages"]["astra"]
    assert state["scores_below_100"] == {"1": 0}
    assert state["scores_unset"] == ["2", "8", "overall"]  # null and absent are both unset
    assert state["satisfied"] is False


def test_a_missing_score_never_clears_even_when_the_rest_is_perfect(repo: Path) -> None:
    rounds = approve_all(repo)
    del rounds[2]["scores"]["8"]
    rounds[2]["scores"]["overall"] = None
    write_ledger(repo, rounds)
    report = status(repo, EXAM)
    assert report["cleared"] is False
    assert report["stages"]["fable"]["scores_unset"] == ["8", "overall"]


@pytest.mark.parametrize(
    "scores",
    [{"1": True}, {"1": 101}, {"1": -1}, {"1": "100"}, {"1": "99.5"}, {"10": 100}, {"x": 1}],
)
def test_malformed_scores_are_rejected(repo: Path, scores: dict[str, Any]) -> None:
    assert errors_of(repo, [make_round(repo, "astra", scores=scores)])


# -- AC4: findings --------------------------------------------------------------------------------


@pytest.mark.parametrize("state", ["open", "disputed"])
def test_an_unresolved_finding_blocks_clearance_even_with_every_score_at_100(
    repo: Path, state: str
) -> None:
    rounds = approve_all(repo)
    rounds[0]["findings"] = [{"id": "F-1", "status": state}]
    write_ledger(repo, [rounds[0]])
    report = status(repo, EXAM)
    assert report["cleared"] is False
    assert report["stages"]["astra"]["unresolved_findings"] == ["F-1"]
    assert next_stage(repo, EXAM)["stage"] == "astra"


@pytest.mark.parametrize("state", ["fixed", "withdrawn"])
def test_resolved_findings_do_not_block(repo: Path, state: str) -> None:
    rounds = approve_all(repo)
    rounds[1]["findings"] = [{"id": "F-1", "status": state}]
    write_ledger(repo, rounds)
    assert status(repo, EXAM)["cleared"] is True


def test_a_later_round_cannot_make_an_unresolved_finding_disappear(repo: Path) -> None:
    first = make_round(repo, "astra", scores={"5": 100}, findings=[{"id": "F-1", "status": "open"}])
    second = make_round(repo, "astra", n=2)  # perfect scores, but F-1 is not mentioned
    assert any("F-1" in e and "not restated" in e for e in errors_of(repo, [first, second]))
    write_ledger(repo, [first, second])
    with pytest.raises(CouncilError, match="F-1"):
        status(repo, EXAM)


def test_a_finding_is_resolved_by_restating_it(repo: Path) -> None:
    first = make_round(repo, "astra", scores={"5": 100}, findings=[{"id": "F-1", "status": "open"}])
    second = make_round(repo, "astra", n=2, findings=[{"id": "F-1", "status": "fixed"}])
    assert errors_of(repo, [first, second]) == []
    write_ledger(repo, [first, second])
    assert status(repo, EXAM)["stages"]["astra"]["unresolved_findings"] == []


def test_a_finding_id_belongs_to_one_stage_and_cannot_repeat_in_a_round(repo: Path) -> None:
    astra = make_round(repo, "astra", findings=[{"id": "F-1", "status": "fixed"}])
    opus = make_round(repo, "opus", findings=[{"id": "F-1", "status": "fixed"}])
    assert any("belongs to stage astra" in e for e in errors_of(repo, [astra, opus]))
    twice = make_round(repo, "astra", findings=[{"id": "F-2", "status": "fixed"}] * 2)
    assert any("repeats within the round" in e for e in errors_of(repo, [twice]))


# -- AC5: stage order ----------------------------------------------------------------------------


def test_next_walks_astra_opus_fable_and_never_skips(repo: Path) -> None:
    assert next_stage(repo, EXAM)["stage"] == "astra"
    astra, opus, fable = approve_all(repo)
    write_ledger(repo, [astra])
    assert next_stage(repo, EXAM)["stage"] == "opus"
    write_ledger(repo, [astra, opus])
    assert next_stage(repo, EXAM)["stage"] == "fable"
    write_ledger(repo, [astra, opus, fable])
    assert next_stage(repo, EXAM)["stage"] is None


def test_a_stage_cannot_be_recorded_before_the_stage_before_it_approved(repo: Path) -> None:
    astra, opus, fable = approve_all(repo)
    assert any("opus needs an earlier astra round" in e for e in errors_of(repo, [opus]))
    assert any("fable needs an earlier opus round" in e for e in errors_of(repo, [astra, fable]))
    blocked = dict(astra, findings=[{"id": "F-1", "status": "open"}])
    assert any("opus needs" in e for e in errors_of(repo, [blocked, opus]))
    imperfect = dict(astra, scores={**astra["scores"], "5": 99})
    assert any("opus needs" in e for e in errors_of(repo, [imperfect, opus]))
    write_ledger(repo, [opus])  # a ledger that skips astra is an error, not a clearance
    with pytest.raises(CouncilError):
        status(repo, EXAM)


def test_reopened_stage_supersedes_its_old_approval(repo: Path) -> None:
    astra, opus, fable = approve_all(repo)
    reopened = make_round(repo, "astra", n=2, scores={"5": 95})
    for rounds in ([astra, reopened, opus], [astra, opus, reopened, fable]):
        assert any("needs an earlier astra" in e for e in errors_of(repo, rounds))


def test_overall_is_the_minimum_and_stays_unset_if_incomplete(repo: Path) -> None:
    row = make_round(repo, "astra")
    for value in (99, None):
        row["scores"]["3"] = value
        assert any("overall" in e for e in errors_of(repo, [row]))
        row["scores"]["overall"] = value
        assert not errors_of(repo, [row])
        row["scores"]["overall"] = 100


@pytest.mark.parametrize("minimum", [0, 97, 100])
def test_all_nine_scores_require_overall_even_when_the_minimum_is_zero(
    repo: Path, minimum: int
) -> None:
    row = make_round(repo, "astra")
    row["scores"]["9"] = minimum
    del row["scores"]["overall"]
    assert any("overall" in e for e in errors_of(repo, [row]))
    row["scores"]["overall"] = None
    assert any("overall" in e for e in errors_of(repo, [row]))
    row["scores"]["overall"] = minimum
    assert errors_of(repo, [row]) == []


def test_approval_of_another_content_hash_does_not_open_the_next_stage(repo: Path) -> None:
    astra, opus, _ = approve_all(repo)
    astra["exam_hash"] = "0" * 64
    assert any("opus needs" in e for e in errors_of(repo, [astra, opus]))


def test_a_change_reopens_the_stages_in_order(repo: Path) -> None:
    write_ledger(repo, approve_all(repo))
    assert next_stage(repo, EXAM)["stage"] is None
    change_item(repo, 5)
    write_pdfs(repo)
    state = next_stage(repo, EXAM)
    assert state["stage"] == "astra" and state["scope"]["items"] == [ITEM_Q05]


def test_rounds_are_chronological(repo: Path) -> None:
    astra = make_round(repo, "astra", date="2026-12-18")
    opus = make_round(repo, "opus", date="2026-12-17")
    assert any("before the previous round" in e for e in errors_of(repo, [astra, opus]))


# -- changed items keep prior unchanged coverage ----------------------------------------


def test_a_partial_round_for_changed_items_keeps_prior_unchanged_coverage(repo: Path) -> None:
    write_ledger(repo, approve_all(repo))
    change_item(repo, 5)
    write_pdfs(repo)
    old = yaml.safe_load((repo / "reviews" / EXAM / "ledger.yaml").read_text())["rounds"]
    astra = make_round(repo, "astra", n=2, items=[ITEM_Q05])
    write_ledger(repo, [*old, astra])
    report = status(repo, EXAM)
    assert report["stages"]["astra"]["satisfied"] is True
    assert report["stages"]["astra"]["missing_items"] == []
    assert report["stages"]["opus"]["missing_items"] == [ITEM_Q05]  # opus is still on the old hash
    scope = next_stage(repo, EXAM)
    assert scope["stage"] == "opus" and scope["scope"]["type"] == "changed"
    assert scope["scope"]["items"] == [ITEM_Q05]
    opus = make_round(repo, "opus", n=2, items=[ITEM_Q05])
    fable = make_round(repo, "fable", n=2, items=[ITEM_Q05])
    write_ledger(repo, [*old, astra, opus, fable])
    assert status(repo, EXAM)["cleared"] is True


def test_a_perfect_round_that_omits_a_changed_item_is_rejected(repo: Path) -> None:
    write_ledger(repo, approve_all(repo))
    change_item(repo, 5)
    change_item(repo, 6)
    write_pdfs(repo)
    old = yaml.safe_load((repo / "reviews" / EXAM / "ledger.yaml").read_text())["rounds"]
    astra = make_round(repo, "astra", n=2, items=[ITEM_Q05])  # q06 changed too
    write_ledger(repo, [*old, astra])
    with pytest.raises(CouncilError, match=ITEM_Q06):
        status(repo, EXAM)


def test_a_later_not_fully_solved_row_withdraws_earlier_coverage(repo: Path) -> None:
    rounds = approve_all(repo)
    again = make_round(repo, "astra", n=2, items=[ITEM_Q05], scores={"5": 100})
    again["covered_items"][0]["full_solve"] = False
    write_ledger(repo, [rounds[0], again])
    state = status(repo, EXAM)["stages"]["astra"]
    assert state["missing_items"] == [ITEM_Q05]
    assert state["satisfied"] is False


# -- missing-item detection against the full scope ------------------------------------------------


@pytest.mark.parametrize("omitted", [ITEM_Q06, "frq", f"{EXAM}-q60"])
def test_omitting_one_item_fails_even_when_every_submitted_row_is_a_full_solve(
    repo: Path, omitted: str
) -> None:
    every = list(load_build(repo, EXAM).items)
    row = make_round(repo, "astra", items=[item for item in every if item != omitted])
    assert all(r["full_solve"] for r in row["covered_items"])
    assert errors_of(repo, [row]) == []  # structurally fine: the scope comes from the build
    write_ledger(repo, [row])
    with pytest.raises(CouncilError, match=omitted):
        status(repo, EXAM)


def test_omitting_an_item_without_claiming_item_criteria_lists_it_as_missing(repo: Path) -> None:
    scores = {"5": 100, "7": 100, "8": 100, "9": 100}
    row = make_round(
        repo,
        "astra",
        items=[i for i in load_build(repo, EXAM).items if i != ITEM_Q06],
        scores=scores,
    )
    write_ledger(repo, [row])
    state = status(repo, EXAM)["stages"]["astra"]
    assert state["missing_items"] == [ITEM_Q06]
    assert state["scores_unset"] == ["1", "2", "3", "4", "6", "overall"]


def test_rows_must_agree_with_the_build_when_the_round_names_the_current_exam_hash(
    repo: Path,
) -> None:
    wrong_hash = make_round(repo, "astra")
    wrong_hash["covered_items"][0]["hash"] = "f" * 64
    write_ledger(repo, [wrong_hash])
    with pytest.raises(CouncilError, match="different hash"):
        status(repo, EXAM)
    unknown = make_round(repo, "astra")
    unknown["covered_items"].append({"id": f"{EXAM}-q99", "hash": "e" * 64, "full_solve": True})
    write_ledger(repo, [unknown])
    with pytest.raises(CouncilError, match="not in the build"):
        status(repo, EXAM)


def test_an_item_covered_twice_in_one_round_is_not_double_counted(repo: Path) -> None:
    row = make_round(repo, "astra")
    row["covered_items"].append(dict(row["covered_items"][0]))
    assert any("covered twice" in e for e in errors_of(repo, [row]))


# -- stale ledgers and builds --------------------------------------------------------------------


def test_a_stale_build_is_refused(repo: Path) -> None:
    write_ledger(repo, approve_all(repo))
    edit_yaml(
        repo / "exams" / EXAM / "items" / "q05.yaml",
        lambda data: data["stem"][0].__setitem__("text", "Edited, not recompiled."),
    )
    for call in (status, next_stage):
        with pytest.raises(CouncilError, match="stale"):
            call(repo, EXAM)


def test_recompiling_in_place_cannot_pair_old_pdfs_with_new_hashes(
    repo: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_ledger(repo, approve_all(repo))
    build = repo / "build" / EXAM
    pdf = build / "pdf"
    before = files_under(pdf)
    change_item(repo, 5)
    assert files_under(pdf) == before
    assert (build / "key.csv").read_bytes() != before["key.csv"]
    report = status(repo, EXAM)
    assert not report["cleared"] and "stale" in report["render_error"]
    for state in report["stages"].values():
        assert state["missing_items"] == [ITEM_Q05]
    out = tmp_path / "bundle"
    capsys.readouterr()
    for action in (["next", EXAM], ["bundle", EXAM, "--stage", "astra", "--output", str(out)]):
        assert council.main([*action, "--root", str(repo)]) == 1
        result = capsys.readouterr()
        assert not result.out and "stale" in result.err and "apcy render" in result.err
        assert not out.exists()

    # A failed render can leave new key data alongside the previous PDFs.
    (pdf / "pages.json").unlink()
    shutil.copyfile(build / "key.csv", pdf / "key.csv")
    assert next_stage(repo, EXAM)["scope"]["criterion_8"] == {"scope": "all", "pages": []}
    with pytest.raises(CouncilError, match="pages.json"):
        council.bundle(repo, EXAM, "astra", out)
    assert not out.exists()

    write_pdfs(repo, changed=frozenset({("section-i.pdf", 2)}))
    assert next_stage(repo, EXAM)["scope"]["criterion_8"]["pages"] == [
        {"document": "section-i.pdf", "page": 2}
    ]
    council.bundle(repo, EXAM, "astra", out)
    assert json.loads((out / "bundle.json").read_text())["exam_hash"] == report["exam_hash"]


@pytest.mark.parametrize("defect", ["missing", "symlink", "hardlink", "both stale"])
def test_the_render_needs_independent_evidence_of_the_current_exam(repo: Path, defect: str) -> None:
    write_ledger(repo, approve_all(repo))
    compiled = repo / "build" / EXAM / "key.csv"
    rendered = compiled.parent / "pdf" / "key.csv"
    if defect == "both stale":
        change_item(repo, 5)
        shutil.copyfile(rendered, compiled)
    else:
        rendered.unlink()
        if defect == "symlink":
            rendered.symlink_to(compiled)
        elif defect == "hardlink":
            rendered.hardlink_to(compiled)
    assert not status(repo, EXAM)["cleared"]
    with pytest.raises(CouncilError, match="key.csv"):
        next_stage(repo, EXAM)
    with pytest.raises(CouncilError, match="key.csv"):
        council.bundle(repo, EXAM, "astra", None)


def test_next_without_any_render_uses_the_all_pages_fallback(repo: Path) -> None:
    shutil.rmtree(repo / "build" / EXAM / "pdf")
    assert next_stage(repo, EXAM)["scope"]["criterion_8"] == {"scope": "all", "pages": []}


def test_an_interrupted_rerender_cannot_reuse_approval_of_the_previous_pages(repo: Path) -> None:
    write_ledger(repo, approve_all(repo))
    (repo / "build" / EXAM / "pdf" / "pages.json").unlink()
    assert not status(repo, EXAM)["cleared"]
    result = next_stage(repo, EXAM)
    assert result["stage"] == "astra"
    assert result["scope"]["criteria"] == ["8", "overall"]
    assert result["scope"]["criterion_8"] == {"scope": "all", "pages": []}
    with pytest.raises(CouncilError, match="pages.json"):
        council.bundle(repo, EXAM, "astra", None)


def test_a_ledger_for_another_exam_is_refused(repo: Path) -> None:
    path = repo / "reviews" / EXAM / "ledger.yaml"
    write_ledger(repo, approve_all(repo))
    path.write_text(path.read_text().replace(f"exam: {EXAM}", "exam: fx-mini"), encoding="utf-8")
    with pytest.raises(CouncilError, match="expected 'fx-full'"):
        status(repo, EXAM)


def test_report_paths_must_exist_inside_the_repository(repo: Path) -> None:
    row = make_round(repo, "astra")
    for bad in ("reviews/missing.md", "/etc/passwd", "../outside.md", "reviews\\x.md"):
        assert errors_of(repo, [dict(row, report=bad)]), bad
    outside = repo.parent / "outside.md"
    outside.write_text("external report")
    (repo / "reviews" / "link.md").symlink_to(outside)
    assert errors_of(repo, [dict(row, report="reviews/link.md")])


@pytest.mark.parametrize(
    "mutate",
    [
        lambda r: r.update(exam_hash=r["exam_hash"].upper()),
        lambda r: r.update(date="2026-02-30"),
        lambda r: r.update(date="20261217"),
        lambda r: r.update(stage="sonnet"),
        lambda r: r.update(extra=1),
        lambda r: r.update(reviewer_model=""),
        lambda r: r["covered_items"][0].update(hash="abc"),
        lambda r: r["findings"].append({"id": "F", "status": "closed"}),
        lambda r: r["covered_items"][0].update(full_solve="yes"),
        lambda r: r.pop("findings"),
    ],
)
def test_malformed_rounds_are_rejected(repo: Path, mutate: Any) -> None:
    row = make_round(repo, "astra")
    mutate(row)
    assert errors_of(repo, [row])


def test_a_ledger_with_a_repeated_key_is_refused(repo: Path, capsys: pytest.CaptureFixture) -> None:
    path = repo / "reviews" / EXAM / "ledger.yaml"
    path.parent.mkdir(parents=True)
    path.write_text(f"exam: {EXAM}\nrounds: []\nrounds: []\n", encoding="utf-8")
    assert council.main(["check", "--root", str(repo)]) == 1
    assert "repeated key" in capsys.readouterr().err


# -- hashes.json and pages.json shapes -------------------------------------------------------------


def test_hashes_json_must_have_the_compiled_shape(repo: Path) -> None:
    path = repo / "build" / EXAM / "hashes.json"
    good = json.loads(path.read_text())
    shutil.rmtree(repo / "exams")  # so only the shape is under test, not staleness

    def broken(change: Any) -> None:
        document = json.loads(json.dumps(good))
        change(document)
        path.write_text(json.dumps(document), encoding="utf-8")
        with pytest.raises(CouncilError):
            load_build(repo, EXAM)

    broken(lambda d: d.update(exam="fx-mini"))
    broken(lambda d: d.update(exam_hash="0" * 64))  # not derived from the parts
    broken(lambda d: d.update(exam_hash=d["exam_hash"].upper()))
    broken(lambda d: d.pop("frq_hash"))
    broken(lambda d: d.update(items=[]))
    broken(lambda d: d["items"].append(dict(d["items"][0])))
    broken(lambda d: d["items"][0].update(number=0))
    broken(lambda d: d["items"][0].update(id="frq"))
    broken(lambda d: d["items"][0].update(hash="ab"))
    path.write_text(json.dumps(good), encoding="utf-8")
    assert load_build(repo, EXAM).exam_hash == good["exam_hash"]
    path.unlink()
    with pytest.raises(CouncilError, match="missing compiled hashes"):
        load_build(repo, EXAM)


def test_item_hashes_compare_as_exact_lowercase_digests(repo: Path) -> None:
    write_ledger(repo, approve_all(repo))
    text = (repo / "reviews" / EXAM / "ledger.yaml").read_text()
    digest = load_build(repo, EXAM).items[f"{EXAM}-q01"]
    assert digest in text
    (repo / "reviews" / EXAM / "ledger.yaml").write_text(
        text.replace(digest, digest.upper()), encoding="utf-8"
    )
    with pytest.raises(CouncilError):
        status(repo, EXAM)


@pytest.mark.parametrize(
    "row",
    [
        {"document": "section-i.pdf", "page": 0, "sha256": "a" * 64},  # pages are 1-based
        {"document": "section-i.pdf", "page": True, "sha256": "a" * 64},
        {"document": "section-i.pdf", "page": 1, "sha256": "A" * 64},
        {"document": "section-i.pdf", "page": 1, "sha256": "a" * 63},
        {"document": "section-3.pdf", "page": 1, "sha256": "a" * 64},
        {"document": "section-i", "page": 1, "sha256": "a" * 64},
    ],
)
def test_pages_json_rejects_malformed_rows(repo: Path, row: dict[str, Any]) -> None:
    path = repo / "build" / EXAM / "pdf" / "pages.json"
    path.write_text(json.dumps({"pages": [row]}), encoding="utf-8")
    with pytest.raises(CouncilError, match="pages"):
        load_build(repo, EXAM)


def test_pages_json_rejects_duplicates_and_wrong_shape(repo: Path) -> None:
    path = repo / "build" / EXAM / "pdf" / "pages.json"
    row = {"document": "section-i.pdf", "page": 1, "sha256": "a" * 64}
    for document in ({"pages": [row, row]}, {"pages": []}, {"rows": [row]}, [row]):
        path.write_text(json.dumps(document), encoding="utf-8")
        with pytest.raises(CouncilError):
            load_build(repo, EXAM)


# -- AC8: changed pages ---------------------------------------------------------------------------


def reviewed_then_changed(repo: Path, *, changed: frozenset[tuple[str, int]], **pdf: Any) -> None:
    write_ledger(repo, approve_all(repo))
    change_item(repo, 5)
    write_pdfs(repo, changed=changed, **pdf)


def test_next_lists_only_the_pages_whose_text_hash_changed(repo: Path) -> None:
    reviewed_then_changed(repo, changed=frozenset({("section-i.pdf", 2)}))
    scope = next_stage(repo, EXAM)["scope"]
    assert scope["type"] == "changed"
    assert scope["items"] == [ITEM_Q05]
    assert scope["criterion_8"] == {
        "scope": "changed",
        "pages": [{"document": "section-i.pdf", "page": 2}],
        "removed_pages": [],
    }
    assert scope["criteria"] == ["1", "2", "3", "4", "5", "6", "7", "8", "9", "overall"]
    assert scope["unresolved_findings"] == []


def test_a_changed_page_alone_reopens_presentation(repo: Path) -> None:
    write_ledger(repo, approve_all(repo))
    write_pdfs(repo, changed=frozenset({("section-ii.pdf", 1)}))
    report = status(repo, EXAM)
    assert not report["cleared"]
    for state in report["stages"].values():
        assert not state["whole_exam_due"]
        assert state["whole_exam_criteria_due"] == ["8"]
    scope = next_stage(repo, EXAM)["scope"]
    assert scope["items"] == []
    assert scope["criteria"] == ["8", "overall"]
    assert scope["criterion_8"]["pages"] == [{"document": "section-ii.pdf", "page": 1}]


def test_a_page_change_needs_new_approvals_in_stage_order(repo: Path) -> None:
    old = approve_all(repo)
    write_pdfs(repo, changed=frozenset({("section-i.pdf", 2)}))
    astra, opus, fable = approve_all(repo, n=2)
    assert astra["exam_hash"] == old[0]["exam_hash"]
    assert any("opus needs an earlier astra" in e for e in errors_of(repo, [*old, opus]))
    assert any("fable needs an earlier opus" in e for e in errors_of(repo, [*old, astra, fable]))
    write_ledger(repo, [*old, fable, opus, astra])
    assert council.main(["check", "--root", str(repo)]) == 1
    for call in (status, next_stage):
        with pytest.raises(CouncilError, match="fable needs an earlier"):
            call(repo, EXAM)

    # Row order has no effect on presentation identity.
    opus["pages"].reverse()
    write_ledger(repo, [*old, astra])
    assert next_stage(repo, EXAM)["stage"] == "opus"
    write_ledger(repo, [*old, astra, opus])
    assert next_stage(repo, EXAM)["stage"] == "fable"
    write_ledger(repo, [*old, astra, opus, fable])
    assert status(repo, EXAM)["cleared"]


def test_missing_inventory_cannot_stand_in_for_approval_of_new_pages(repo: Path) -> None:
    old = approve_all(repo, pages=False)
    assert not errors_of(repo, old)
    write_ledger(repo, old)
    scope = next_stage(repo, EXAM)["scope"]
    assert scope["criteria"] == ["8", "overall"]
    assert scope["criterion_8"]["scope"] == "all"
    assert any("opus needs" in e for e in errors_of(repo, [*old, make_round(repo, "opus", n=2)]))


def test_changed_pages_sort_by_document_and_numeric_page(repo: Path) -> None:
    write_pdfs(repo, pages={"section-i.pdf": 12, "section-ii.pdf": 3, "answer-sheet.pdf": 1})
    write_ledger(repo, approve_all(repo))
    change_item(repo, 5)
    write_pdfs(
        repo,
        pages={"section-i.pdf": 12, "section-ii.pdf": 3, "answer-sheet.pdf": 1},
        changed=frozenset({("section-i.pdf", 10), ("section-i.pdf", 2), ("answer-sheet.pdf", 1)}),
    )
    listed = next_stage(repo, EXAM)["scope"]["criterion_8"]["pages"]
    assert [(p["document"], p["page"]) for p in listed] == [
        ("section-i.pdf", 2),
        ("section-i.pdf", 10),
        ("answer-sheet.pdf", 1),
    ]


def test_pages_added_or_removed_between_builds_are_reported(repo: Path) -> None:
    reviewed_then_changed(
        repo,
        changed=frozenset(),
        pages={"section-i.pdf": 7, "section-ii.pdf": 2, "answer-sheet.pdf": 1},
    )
    scope = next_stage(repo, EXAM)["scope"]["criterion_8"]
    assert scope["pages"] == [{"document": "section-i.pdf", "page": 7}]
    assert scope["removed_pages"] == [{"document": "section-ii.pdf", "page": 3}]


def test_either_pages_file_missing_means_all_pages(repo: Path) -> None:
    every = [{"document": r["document"], "page": r["page"]} for r in page_rows(repo)]
    write_ledger(repo, [make_round(repo, "astra", pages=False)])  # reviewed build has no pages
    change_item(repo, 5)
    write_pdfs(repo)
    assert next_stage(repo, EXAM)["scope"]["criterion_8"] == {"scope": "all", "pages": every}

    write_ledger(repo, approve_all(repo))  # the reviewed build had pages ...
    change_item(repo, 6)
    write_pdfs(repo, with_pages_json=False)  # ... the current one does not
    assert next_stage(repo, EXAM)["scope"]["criterion_8"]["scope"] == "all"
    assert not (repo / "build" / EXAM / "pdf" / "pages.json").exists()


def test_a_first_review_covers_everything(repo: Path) -> None:
    scope = next_stage(repo, EXAM)["scope"]
    assert scope["type"] == "full"
    assert scope["items"] == list(load_build(repo, EXAM).items)
    assert scope["criteria"] == [*council.CRITERIA, "overall"]
    assert scope["criterion_8"]["scope"] == "all" and len(scope["criterion_8"]["pages"]) == 10


def test_when_nothing_changed_a_stage_with_a_low_score_rereviews_only_those_criteria(
    repo: Path,
) -> None:
    rounds = approve_all(repo)
    rounds[0]["scores"].update({"5": 80, "overall": 80})
    rounds[0]["findings"] = [{"id": "F-1", "status": "open"}]
    write_ledger(repo, [rounds[0]])
    scope = next_stage(repo, EXAM)["scope"]
    assert scope["type"] == "changed" and scope["items"] == []
    assert scope["criteria"] == ["5", "overall"]
    assert scope["criterion_8"] == {"scope": "none", "pages": []}
    assert scope["unresolved_findings"] == ["F-1"]


# -- AC6: the gate --------------------------------------------------------------------------------


def test_the_ledger_check_is_registered_in_make_check() -> None:
    lines = Path("registry/gates.txt").read_text(encoding="utf-8").splitlines()
    assert "uv run apcy council check" in lines
    assert "council" in Path("tools/apcy/cli.py").read_text(encoding="utf-8")


def test_the_checked_in_ledgers_are_valid() -> None:
    assert council.main(["check"]) == 0


def test_check_reads_every_ledger_and_reports_the_bad_one(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_ledger(repo, approve_all(repo))
    assert council.main(["check", "--root", str(repo)]) == 0
    assert "ok (1 ledgers)" in capsys.readouterr().out
    other = repo / "reviews" / "fx-mini" / "ledger.yaml"
    other.parent.mkdir()
    other.write_text("exam: fx-mini\nrounds: [1]\n", encoding="utf-8")
    assert council.main(["check", "--root", str(repo)]) == 1
    assert "fx-mini" in capsys.readouterr().err


def test_the_command_line_routes_to_the_council(
    repo: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    from apcy import cli

    write_ledger(repo, approve_all(repo))
    monkeypatch.setattr(sys, "argv", ["apcy", "council", "status", EXAM, "--root", str(repo)])
    with pytest.raises(SystemExit) as exit_:
        cli.main()
    assert exit_.value.code == 0
    assert json.loads(capsys.readouterr().out)["cleared"] is True


def test_reviews_are_not_part_of_the_content_hashes(repo: Path) -> None:
    before = (repo / "build" / EXAM / "hashes.json").read_bytes()
    write_ledger(repo, approve_all(repo))
    shutil.copytree(repo / "reviews", repo / "exams" / EXAM / "reviews")
    compile_build(repo)
    assert (repo / "build" / EXAM / "hashes.json").read_bytes() == before


# -- batch diversity ledger -----------------------------------------------------------------------


def batch_round(root: Path, stage: str = "astra", n: int = 1, **overrides: Any) -> dict[str, Any]:
    report = f"reviews/batch/{stage}-r{n}.md"
    (root / report).parent.mkdir(parents=True, exist_ok=True)
    (root / report).write_text("report\n", encoding="utf-8")
    row = {
        "stage": stage,
        "reviewer_model": f"fixture-{stage}",
        "date": DATE,
        "exams": [{"exam": f"exam-{n}", "exam_hash": str(n) * 64} for n in range(1, 6)],
        "scores": {"diversity": 100, "overall": 100},
        "findings": [],
        "report": report,
    }
    return {**row, **overrides}


def batch_errors(root: Path, rounds: list[dict[str, Any]]) -> list[str]:
    return ledger_errors({"rounds": rounds}, exam=None, root=root)


def test_a_batch_ledger_with_the_three_stages_is_valid(repo: Path) -> None:
    rounds = [batch_round(repo, stage) for stage in STAGES]
    assert batch_errors(repo, rounds) == []
    (repo / "reviews" / "batch" / "ledger.yaml").write_text(
        yaml.safe_dump({"rounds": rounds}, sort_keys=False), encoding="utf-8"
    )
    # The batch must follow same-stage approval of each of the five exam hashes.
    assert council.main(["check", "--root", str(repo)]) == 1
    approvals = approve_all(repo)
    for pair in rounds[0]["exams"]:
        rows = [dict(row, exam_hash=pair["exam_hash"]) for row in approvals]
        write_ledger(repo, rows, pair["exam"])
    assert council.main(["check", "--root", str(repo)]) == 0
    for invalid in (
        rows[:2],
        [*rows[:2], dict(rows[2], date="2026-12-18")],
        [*rows[:2], dict(rows[2], findings=[{"id": "fable-r1-01", "status": "open"}])],
        [dict(row, exam_hash="f" * 64) for row in rows],
    ):
        write_ledger(repo, invalid, "exam-5")
        assert council.main(["check", "--root", str(repo)]) == 1


def test_batch_can_use_an_earlier_same_day_approval_but_not_a_revoked_one(repo: Path) -> None:
    approved = make_round(repo, "astra")
    reopened = make_round(repo, "astra", n=2, scores={"5": 90})
    decisions = [approved, reopened]
    assert council._batch_eligible(decisions, "astra", approved["exam_hash"], DATE)
    assert not council._batch_eligible(decisions, "astra", approved["exam_hash"], "2026-12-18")


def test_a_batch_round_cannot_count_an_exam_twice(repo: Path) -> None:
    twice = batch_round(repo)
    twice["exams"][1]["exam"] = "exam-1"
    assert any("appears twice" in e for e in batch_errors(repo, [twice]))
    same_content = batch_round(repo)
    same_content["exams"][1]["exam_hash"] = "1" * 64
    assert any("share one exam hash" in e for e in batch_errors(repo, [same_content]))


def test_batch_requires_five_exams_equal_scores_and_no_finding_criterion(repo: Path) -> None:
    pairs = batch_round(repo)["exams"]
    for invalid in (
        batch_round(repo, exams=pairs[:2]),
        batch_round(repo, exams=[*pairs, {"exam": "exam-6", "exam_hash": "6" * 64}]),
        batch_round(repo, scores={"diversity": 90, "overall": 100}),
        batch_round(repo, scores={"diversity": 90}),
        batch_round(repo, findings=[{"id": "B-1", "status": "open", "criterion": "1"}]),
    ):
        assert batch_errors(repo, [invalid])


def test_a_batch_ledger_keeps_stage_order_findings_and_unset_scores(repo: Path) -> None:
    assert any("opus needs" in e for e in batch_errors(repo, [batch_round(repo, "opus")]))
    other_hashes = batch_round(repo)["exams"]
    other_hashes[0]["exam_hash"] = "6" * 64
    astra = batch_round(repo, "astra")
    opus = batch_round(repo, "opus", exams=other_hashes)
    assert any("opus needs" in e for e in batch_errors(repo, [astra, opus]))  # other content
    unscored = batch_round(repo, "astra", scores={"diversity": None})
    assert batch_errors(repo, [unscored, batch_round(repo, "opus")])  # unset is not approval
    open_finding = batch_round(repo, findings=[{"id": "B-1", "status": "open"}])
    dropped = batch_round(repo, n=2)
    assert any("B-1" in e for e in batch_errors(repo, [open_finding, dropped]))
    assert batch_errors(repo, [batch_round(repo, scores={"1": 100})])  # exam criteria do not apply


# -- AC7: the bundle ------------------------------------------------------------------------------


def files_under(root: Path) -> dict[str, bytes]:
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


def test_the_bundle_keeps_every_solution_token_inside_the_sealed_folder(
    repo: Path, tmp_path: Path
) -> None:
    out = tmp_path / "bundle"
    assert (
        council.main(
            ["bundle", EXAM, "--stage", "astra", "--output", str(out), "--root", str(repo)]
        )
        == 0
    )
    files = files_under(out)
    assert sorted(files) == [
        "answer-sheet.pdf",
        "bundle.json",
        "sealed/answer-key.pdf",
        "sealed/explanations.pdf",
        "sealed/score-worksheet.pdf",
        "sealed/scoring-guidelines.pdf",
        "section-i.pdf",
        "section-ii.pdf",
        "solve-table.yaml",
    ]
    for name, content in files.items():
        for document, token in TOKENS.items():
            assert (token in content) == (name == f"sealed/{document}.pdf"), (name, document)
        for banned in (b"explanation", b"guideline", b"key", b"sealed", b"rubric", b"worksheet"):
            if not name.startswith("sealed/"):
                assert banned not in content.lower(), (name, banned)
    for document, token in OPEN_TOKENS.items():
        assert token in files[f"{document}.pdf"]


def test_compiled_answers_stay_sealed(repo: Path) -> None:
    build = repo / "build" / EXAM
    answers = json.loads((build / "package.json").read_text())["answers"]
    payloads = {
        "answer-key": [f"{r['number']}. {r['key']}" for r in answers["keys"]],
        "explanations": [r["explanation"][0]["text"] for r in answers["explanations"]],
        "scoring-guidelines": [
            rule["text"] for part in answers["scoring"]["parts"] for rule in part["earn_rules"]
        ],
    }
    for name, lines in payloads.items():
        path = build / "pdf" / f"{name}.pdf"
        path.write_bytes(b"%PDF-1.4\n" + "\n".join(lines).encode() + b"\n%%EOF\n")
    files = files_under(council.bundle(repo, EXAM, "astra", None))
    public = b"\n".join(data for name, data in files.items() if not name.startswith("sealed/"))
    assert not re.search(rb"\b[A-D]\b", public)
    for name, lines in payloads.items():
        for line in lines:
            assert line.encode() in files[f"sealed/{name}.pdf"]
            assert line.encode() not in public


def test_the_solve_table_has_one_blank_row_per_item_with_the_current_hash(
    repo: Path, tmp_path: Path
) -> None:
    out = tmp_path / "bundle"
    council.bundle(repo, EXAM, "opus", out)
    table = yaml.safe_load((out / "solve-table.yaml").read_text())
    build = load_build(repo, EXAM)
    assert table["exam"] == EXAM and table["stage"] == "opus"
    assert table["exam_hash"] == build.exam_hash
    assert [(row["id"], row["hash"]) for row in table["items"]] == list(build.items.items())
    assert len(table["items"]) == 61
    assert all(row["answer"] is None and row["full_solve"] is False for row in table["items"])
    assert set(table["items"][0]) == {"id", "hash", "answer", "full_solve"}
    assert json.loads((out / "bundle.json").read_text())["exam_hash"] == build.exam_hash


def test_a_bundle_does_not_need_a_ledger(repo: Path, tmp_path: Path) -> None:
    assert not (repo / "reviews").exists()
    council.bundle(repo, EXAM, "astra", tmp_path / "out")
    assert (tmp_path / "out" / "solve-table.yaml").is_file()


def test_the_default_bundle_lives_under_build(repo: Path) -> None:
    target = council.bundle(repo, EXAM, "fable", None)
    assert target == (repo / "build" / "review-bundle" / EXAM / "fable").resolve()


@pytest.mark.parametrize("missing", council.REQUIRED_PDFS)
def test_a_bundle_requires_the_needed_artifacts(repo: Path, tmp_path: Path, missing: str) -> None:
    (repo / "build" / EXAM / "pdf" / f"{missing}.pdf").unlink()
    with pytest.raises(CouncilError, match=f"{missing}.pdf"):
        council.bundle(repo, EXAM, "astra", tmp_path / "out")
    assert not (tmp_path / "out").exists()


def test_a_bundle_rejects_a_file_that_is_not_a_pdf(repo: Path, tmp_path: Path) -> None:
    (repo / "build" / EXAM / "pdf" / "section-ii.pdf").write_bytes(b"not a pdf")
    with pytest.raises(CouncilError, match="section-ii.pdf"):
        council.bundle(repo, EXAM, "astra", tmp_path / "out")
    (repo / "build" / EXAM / "pdf" / "section-ii.pdf").write_bytes(b"%PDF-1.4\n")
    (repo / "build" / EXAM / "pdf" / "answer-sheet.pdf").write_bytes(b"")
    with pytest.raises(CouncilError, match="answer-sheet.pdf"):
        council.bundle(repo, EXAM, "astra", tmp_path / "out")


def test_optional_pdfs_are_left_out_when_absent(repo: Path, tmp_path: Path) -> None:
    for name in ("answer-sheet", "score-worksheet"):
        (repo / "build" / EXAM / "pdf" / f"{name}.pdf").unlink()
    council.bundle(repo, EXAM, "astra", tmp_path / "out")
    assert "answer-sheet.pdf" not in files_under(tmp_path / "out")
    assert "sealed/score-worksheet.pdf" not in files_under(tmp_path / "out")


def test_bundling_again_preserves_saved_solves_and_refuses_to_mix_files(repo: Path) -> None:
    out = council.bundle(repo, EXAM, "astra", None)
    table = out / "solve-table.yaml"
    edit_yaml(table, lambda data: data["items"][0].update(answer="C", full_solve=True))
    before = files_under(out)
    with pytest.raises(CouncilError, match="--output"):
        council.bundle(repo, EXAM, "astra", None)
    assert files_under(out) == before

    (out / "answer-key.pdf").write_bytes(b"%PDF-1.4\n" + TOKENS["answer-key"])
    (out / "notes.txt").write_text("keep these notes")
    before = files_under(out)
    with pytest.raises(CouncilError, match="nonempty"):
        council.bundle(repo, EXAM, "opus", out)
    assert files_under(out) == before
    fresh = council.bundle(repo, EXAM, "astra", out.with_name("astra-r2"))
    assert "answer-key.pdf" not in files_under(fresh)
    assert "notes.txt" not in files_under(fresh)
    assert files_under(out) == before


def test_bundle_marker_never_authorizes_removing_other_files(repo: Path, tmp_path: Path) -> None:
    out = tmp_path / "bundle"
    (out / "other").mkdir(parents=True)
    (out / "bundle.json").touch()
    (out / "other" / "notes.txt").write_text("mine")
    before = files_under(out)
    with pytest.raises(CouncilError, match="nonempty"):
        council.bundle(repo, EXAM, "astra", out)
    assert files_under(out) == before


def test_files_added_during_bundle_staging_are_preserved(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    out = tmp_path / "bundle"
    out.mkdir()
    copyfile = shutil.copyfile

    def copy_while_saving(source: Path, destination: Path) -> None:
        (out / "notes.txt").write_text("saved during copy")
        copyfile(source, destination)

    monkeypatch.setattr(shutil, "copyfile", copy_while_saving)
    with pytest.raises(OSError):
        council.bundle(repo, EXAM, "astra", out)
    assert files_under(out) == {"notes.txt": b"saved during copy"}
    assert not list(tmp_path.glob(".bundle.*"))


def test_a_failed_bundle_keeps_the_previous_one_untouched(repo: Path, tmp_path: Path) -> None:
    out = tmp_path / "bundle"
    council.bundle(repo, EXAM, "astra", out)
    before = files_under(out)
    (repo / "build" / EXAM / "pdf" / "answer-key.pdf").unlink()
    with pytest.raises(CouncilError):
        council.bundle(repo, EXAM, "opus", out)
    assert files_under(out) == before


def test_a_bundle_never_replaces_a_directory_that_is_not_a_bundle(
    repo: Path, tmp_path: Path
) -> None:
    out = tmp_path / "precious"
    out.mkdir()
    (out / "keep.txt").write_text("mine")
    with pytest.raises(CouncilError, match="nonempty"):
        council.bundle(repo, EXAM, "astra", out)
    assert (out / "keep.txt").read_text() == "mine"
    file_target = tmp_path / "file"
    file_target.write_text("x")
    with pytest.raises(CouncilError, match="not a directory"):
        council.bundle(repo, EXAM, "astra", file_target)
    link = tmp_path / "link"
    link.symlink_to(out, target_is_directory=True)
    with pytest.raises(CouncilError, match="not a directory"):
        council.bundle(repo, EXAM, "astra", link)
    assert (out / "keep.txt").read_text() == "mine"


def test_a_bundle_stays_out_of_tracked_source(repo: Path, tmp_path: Path) -> None:
    for inside in (
        repo / "reviews" / "bundle",
        repo / "exams" / "bundle",
        repo,
        repo / "build" / EXAM,
        repo / "build" / EXAM / "pdf" / "bundle",
        repo / "build",
        tmp_path,  # the parent of the repository
    ):
        with pytest.raises(CouncilError, match="outside tracked source"):
            council.bundle(repo, EXAM, "astra", inside)
    assert council.bundle(repo, EXAM, "astra", repo / "build" / "elsewhere").is_dir()


def test_a_bundle_refuses_a_stale_build(repo: Path, tmp_path: Path) -> None:
    edit_yaml(
        repo / "exams" / EXAM / "items" / "q05.yaml",
        lambda data: data["stem"][0].__setitem__("text", "Edited, not recompiled."),
    )
    with pytest.raises(CouncilError, match="stale"):
        council.bundle(repo, EXAM, "astra", tmp_path / "out")


@pytest.mark.parametrize("exam", ["../x", "Fx", "batch", "a/b", ""])
def test_exam_names_cannot_escape_the_build_folder(repo: Path, exam: str) -> None:
    with pytest.raises(CouncilError, match="is not an exam id"):
        load_build(repo, exam)
