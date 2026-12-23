"""The single #516 recheck cannot replace the historical pilot policy."""

from copy import deepcopy
from pathlib import Path

import pytest
from apcy import bc_ledger, bc_recheck, bc_solves
from apcy.yamlio import load_yaml


@pytest.fixture(scope="module")
def current():
    path = Path("reviews/calculus-bc/bc-1/checks.yaml")
    ledger, problems = bc_ledger.load_ledger(path)
    assert not problems
    assert ledger["protocol"] == bc_recheck.PROTOCOL
    assert not bc_recheck.check_returns(ledger)
    return ledger


def test_replacement_is_not_an_initialization_option():
    assert bc_ledger._protocol_problem("bc-1", "bc-checks/2") is None
    assert bc_ledger._protocol_problem("bc-1", "bc-checks/3")
    assert bc_ledger._protocol_problem("bc-2", bc_recheck.PROTOCOL)
    assert bc_recheck.PROTOCOL not in bc_ledger.K.PROTOCOLS


@pytest.mark.parametrize(
    "edit",
    [
        "form",
        "missing",
        "pin",
        "old",
        "other",
        "slot",
        "attribution",
        "history",
        "decision",
        "dissent",
        "downgrade",
    ],
)
def test_rejects_unrelated_or_relabelled_revision(current, tmp_path, edit):
    data = deepcopy(current)
    row = next(r for r in data["rows"] if r["item"] == bc_recheck.SERIES)
    match edit:
        case "form":
            data["form"] = "bc-2"
        case "missing":
            del data["predecessor_sha256"]
        case "pin":
            data["predecessor_sha256"] = "1" * 64
        case "old":
            row["item_hash"] = bc_recheck.ORIGINAL[row["part"]]
        case "other":
            data["rows"][0]["item_hash"] = "2" * 64
        case "slot":
            next(r for r in data["inventory"] if r["id"] == row["item"])["slot_sha256"] = "3" * 64
        case "attribution":
            row["author"] = data["rows"][0]["author"]
        case "history":
            data["findings"].clear()
        case "decision":
            row["adjudication"]["supersedes_hash"] = "4" * 64
        case "dissent":
            row["adjudication"]["superseded_dissenting_lines"] = ["gpt-terra"]
        case "downgrade":
            data["protocol"] = "bc-checks/2"
    path = tmp_path / "checks.yaml"
    path.write_bytes(bc_solves.yaml_bytes(data))
    result, problems = bc_ledger.load_ledger(path)
    assert result is None and problems


@pytest.mark.parametrize("edit", ["missing", "split", "old", "unknown", "scorer", "unset"])
def test_whole_form_incumbents_cannot_be_reused(current, edit):
    data = deepcopy(current)
    row = next(r for r in data["rows"] if r["item"] == bc_recheck.SERIES)
    solve = row["solves"][0]
    match edit:
        case "missing":
            row["solves"].pop()
        case "split":
            solve["sealed_sha256"] = "0" * 64
        case "old":
            for r in data["rows"]:
                r["solves"][0]["sealed_sha256"] = (
                    "c9dc6e94119748b6aa7cf6bd1a1aef30adff623bc68403b73267ebbc33e8967a"
                )
        case "unknown":
            for r in data["rows"]:
                r["solves"][0]["sealed_sha256"] = "1" * 64
        case "scorer":
            solve["scorer"] = solve["solver"]
        case "unset":
            solve.pop("scorer")
    assert bc_recheck.check_returns(data)


def test_whole_form_pins_match_signed_evidence(current):
    directory = Path("reviews/calculus-bc/bc-1")
    expected = {seal["line"]: seal["sha256"] for seal in load_yaml(directory / "seals.yaml")}
    assert expected == bc_recheck.SOLVER_SEALS
    for line, digest in expected.items():
        assert bc_solves.digest((directory / "solves" / f"{line}.yaml").read_bytes()) == digest
        for row in current["rows"]:
            (solve,) = [s for s in row["solves"] if bc_recheck.actor_line(s["solver"]) == line]
            assert solve["sealed_sha256"] == digest


@pytest.mark.parametrize(
    "edit", ["previous", "lost", "current", "dissent", "superseded", "reviewer", "unrelated"]
)
def test_preserves_euler_history_and_only_the_two_approved_revisions(current, tmp_path, edit):
    data = deepcopy(current)
    row = next(r for r in data["rows"] if r["item"] == bc_recheck.EULER and r.get("part") == "b")
    assert row["prior_adjudication"]["id"] == "bc-1-A008"
    match edit:
        case "previous":
            row["prior_adjudication"]["rationale"] = "Different record"
        case "lost":
            del row["prior_adjudication"]
        case "current":
            row["item_hash"] = row["adjudication"]["supersedes_hash"]
        case "dissent":
            row["adjudication"]["superseded_dissenting_lines"] = []
        case "superseded":
            row["adjudication"]["supersedes_hash"] = "1" * 64
        case "reviewer":
            row["adjudication"]["by"] = ["gpt-6.2-sol"]
        case "unrelated":
            data["rows"][0]["prior_adjudication"] = None
    path = tmp_path / "checks.yaml"
    path.write_bytes(bc_solves.yaml_bytes(data))
    result, problems = bc_ledger.load_ledger(path)
    assert result is None and problems


def test_each_response_is_bound_to_the_signed_table_and_point_judgments(current):
    folder = Path("reviews/calculus-bc/bc-1")
    tables = {
        line: {
            bc_solves.label(r): r for r in load_yaml(folder / "solves" / f"{line}.yaml")["answers"]
        }
        for line in bc_recheck.SOLVER_SEALS
    }
    grades = load_yaml(folder / "scores/gpt-luna.yaml")
    assert grades["model"] == "gpt-6-luna"
    scores = {(r["solver"], bc_solves.label(r)): r for r in grades["scores"]}
    assert len(scores) == len(grades["scores"]) == 46
    for row in current["rows"]:
        key = bc_solves.label(row)
        for index, solve in enumerate(row["solves"]):
            line = bc_recheck.actor_line(solve["solver"])
            signed = tables[line].pop(key)
            assert signed["item_hash"] == solve["item_hash"] == row["item_hash"]
            for field in ("answer", "seconds"):
                assert solve[field] == signed[field]
            if "part" in row:
                score = scores.pop((line, key))
                assert score["sealed_sha256"] == solve["sealed_sha256"]
                assert score["item_hash"] == row["item_hash"]
                assert score["agrees"] == solve["agrees"]
                assert score["points"] == {p["id"]: p["solvers"][index] for p in row["points"]}
            else:
                assert signed["method"] == solve["method"]
                assert signed["value"] == solve["value"]
    assert not scores and not any(tables.values())


@pytest.mark.parametrize("field", ["seconds", "answer", "method", "point", "model"])
def test_same_seal_cannot_cover_a_changed_response(current, field):
    data = deepcopy(current)
    row = data["rows"][-1]
    solve = row["solves"][0]
    if field == "seconds":
        solve["seconds"] += 1
    elif field == "point":
        row["points"][0]["solvers"][0] = False
    elif field == "model":
        solve["solver"]["model"] = "gpt-6.2-astra"
    else:
        solve[field] = "changed"
    assert bc_recheck.check_returns(data)


@pytest.mark.parametrize(
    "name",
    ["seals.yaml", "solves/gpt-terra.yaml", "solves/gpt-astra.yaml", "scores/gpt-luna.yaml"],
)
def test_completion_requires_the_actual_sealed_files(tmp_path, name):
    folder = bc_recheck.EVIDENCE
    for path in [folder / "checks.yaml", folder / "seals.yaml", *folder.glob("*/*.yaml")]:
        target = tmp_path / path.relative_to(folder)
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(path.read_bytes())

    def check():
        return bc_ledger.run_ledger_check(
            tmp_path / "checks.yaml", Path("blueprints/calculus-bc"), complete=True
        )[0]

    assert not check()
    record = tmp_path / name
    record.write_bytes(record.read_bytes() + b"\n")
    assert any("changed evidence" in problem for problem in check())
    record.unlink()
    assert any("original sealed evidence" in problem for problem in check())
