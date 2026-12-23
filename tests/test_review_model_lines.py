"""Versioned BC and SAT review records. All authored and solver evidence here is synthetic."""

from __future__ import annotations

import json
import subprocess
from copy import deepcopy
from pathlib import Path

import pytest
from apcy import bc_blueprint as bc
from apcy import bc_ledger, bc_solves, sat_drafts, sat_items
from apcy.bc_cli import bc_main
from apcy.review_policy import MODEL_LINES, model_identity
from apcy.sat_items_cli import items_main
from apcy.versioned import numeric_entry_matches
from apcy.yamlio import load_yaml, load_yaml_text
from bc_ledger_base import machine, screens, sha
from bc_ledger_base import solve as bc_solve

BC = Path("blueprints/calculus-bc")
SAT = Path("blueprints/sat")
SPR_BOUNDARIES = Path(__file__).with_name("fixtures") / "plans/spr-boundaries.json"


def actor(line: str, *, sat: bool = False) -> dict[str, str]:
    model, family = MODEL_LINES[line]
    return {"model": model, "family": family, **({"line": line} if sat else {})}


def adjudication(form: str, outcome: str, by: str = "gpt-sol", **fields) -> dict:
    return {
        "id": f"{form}-A001",
        "outcome": outcome,
        "by": [actor(by)["model"]],
        "date": "2026-12-21",
        "rationale": "Synthetic evidence for protocol validation.",
        "supersedes_hash": None,
        **fields,
    }


def test_model_registry_binds_family_line_and_version() -> None:
    assert (
        model_identity("gpt-6.1-terra")
        == model_identity("gpt-6-1-terra")
        == ("gpt-terra", "openai")
    )
    for model in ("gpt-6.2-terra", "gpt-6.1-astra", "gpt-terra", "gpt-6.1-unknown"):
        assert model_identity(model) is None


@pytest.mark.parametrize(
    ("line", "versions"),
    [
        (
            "claude-sonnet",
            ("claude-sonnet-5-5", "claude-sonnet-5.5", "claude-sonnet-5-6", "claude-sonnet-5.6"),
        ),
        (
            "claude-opus",
            ("claude-opus-5-5", "claude-opus-5.5", "claude-opus-5-6", "claude-opus-5.6"),
        ),
    ],
)
def test_claude_review_versions_share_line(line: str, versions: tuple[str, ...]) -> None:
    assert MODEL_LINES[line] == (f"{line}-5.6", "claude")
    assert {model_identity(version) for version in versions} == {(line, "claude")}
    assert model_identity(f"{line}-5.7") is None


def test_bc_ledger_reexports_model_identity_for_sat_blind_solves() -> None:
    assert bc_ledger.model_identity is model_identity
    assert bc_ledger.model_identity("gpt-6-1-terra") == ("gpt-terra", "openai")
    assert bc_ledger.model_identity("claude-sonnet-5-5") == ("claude-sonnet", "claude")
    assert bc_ledger.model_identity("gpt-6.1-astra", legacy=True) == ("gpt-astra", "openai")


@pytest.mark.parametrize("number", range(2, 6))
def test_frozen_bc_plan_can_adopt_v3(number: int, tmp_path: Path, capsys) -> None:
    name = f"bc-{number}"
    locked = load_yaml(Path(f"reviews/calculus-bc/{name}/checks.yaml"))
    assert bc_main(["ledger-init", name, "--protocol", "bc-checks/3"]) == 0
    draft = load_yaml_text(capsys.readouterr().out)
    assert draft["protocol"] == "bc-checks/3"
    assert draft["inventory"] == [{**row, "state": "planned"} for row in locked["inventory"]]
    assert draft["blueprint_sha256"] == locked["blueprint_sha256"]
    path = tmp_path / "checks.yaml"
    path.write_bytes(bc_solves.yaml_bytes({**locked, "protocol": "bc-checks/3"}))
    assert bc_main(["ledger", str(path)]) == 0


@pytest.fixture
def bc_review():
    path = BC / "bc-2.yaml"
    form, broken = bc.load_form(path)
    strands, broken_strands = bc.load_strands(BC / "strands.yaml")
    assert not broken and not broken_strands
    locked = load_yaml(Path("reviews/calculus-bc/bc-2/checks.yaml"))
    plan_hash = bc.file_sha256(path)
    ledger = bc_ledger.skeleton_ledger(form, strands, plan_hash, protocol="bc-checks/3")
    ledger["events"] = [event for event in locked["events"] if event["phase"] == "plan"]
    return form, strands, ledger, plan_hash


def test_bc_model_line_solves_and_adjudication(bc_review) -> None:
    form, strands, ledger, plan_hash = bc_review
    item = next(s for s in form["slots"] if s["id"] == "bc-2-mcq-a-q02")
    name, key = item["id"], item["planned_key"]
    item_hash = sha(name)
    next(entry for entry in ledger["inventory"] if entry["id"] == name)["state"] = "checked"
    row = {
        "item": name,
        "key": key,
        "response_format": "choice-4",
        "item_hash": item_hash,
        "author": actor("gpt-luna"),
        "solves": [],
        "status": "agree",
        "adjudication": None,
        "screens": screens(),
        "machine": machine("structural"),
    }
    ledger["rows"].append(row)

    def rules() -> set[str]:
        return {
            v.rule
            for v in bc_ledger.check_ledger(ledger, form, strands, plan_hash, {name: item_hash})
        }

    terra = {
        **bc_solve(actor("gpt-terra"), key, item_hash, seconds=1),
        "sealed_sha256": sha("terra"),
    }
    sol = {**bc_solve(actor("gpt-sol"), key, item_hash, seconds=1), "sealed_sha256": sha("sol")}
    row["solves"] = [terra]
    assert rules() == {"ledger solve count"}
    row["solves"].append({**terra, "solver": {"model": "gpt-6-1-terra", "family": "openai"}})
    assert rules() == {"ledger solve count"}
    row["solves"] = [terra, sol]
    assert rules() == set()
    ledger["protocol"] = "bc-checks/2"
    assert rules() == {"ledger family"}
    ledger["protocol"] = "bc-checks/3"

    editorial = deepcopy(ledger["events"][-1])
    editorial.update(id="bc-2-E003", author=actor("gpt-luna"), reviewer=actor("gpt-terra"))
    ledger["events"].append(editorial)
    assert rules() == set()
    editorial["reviewer"] = actor("gpt-luna")
    assert rules() == {"ledger family"}
    editorial["reviewer"] = actor("gpt-terra")

    wrong = next(letter for letter in "ABCD" if letter != key)
    astra = bc_solve(actor("gpt-astra"), wrong, item_hash, agrees=False, seconds=1)
    row["solves"].append(astra)
    assert rules() == {"ledger solve"}
    row.update(status="adjudicated", adjudication=adjudication("bc-2", "solver-error"))
    assert rules() == set()
    row["adjudication"]["by"] = ["gpt-6-3-astra"]
    assert rules() == {"ledger outcome"}
    row["adjudication"]["by"] = ["gpt-6.2-sol"]
    row["solves"][1]["blind"] = False
    assert rules() == {"ledger outcome", "ledger blind"}
    row["solves"][1]["blind"] = True
    row["solves"][0] = {**terra, "solver": {"model": "gpt-6.1-terra", "family": "claude"}}
    assert {"ledger family", "ledger outcome"} <= rules()


def test_bc_pilot_cannot_use_v3(capsys, tmp_path: Path) -> None:
    assert bc_main(["ledger-init", "bc-1", "--protocol", "bc-checks/3"]) == 2
    assert "bc-2 through bc-5" in capsys.readouterr().err
    path = tmp_path / "checks.yaml"
    ledger = load_yaml(Path("reviews/calculus-bc/bc-1/checks.yaml"))
    ledger.pop("predecessor_sha256", None)
    for row in ledger["rows"]:
        row.pop("prior_adjudication", None)
    path.write_bytes(bc_solves.yaml_bytes({**ledger, "protocol": "bc-checks/3"}))
    assert bc_main(["ledger", str(path)]) == 1
    assert "ledger protocol" in capsys.readouterr().err


def test_bc_v3_committed_seals_need_a_scorer_other_than_the_solver(bc_review, tmp_path) -> None:
    form, strands, ledger, plan_hash = bc_review
    question = form["frq"][0]
    part = question["parts"][0]
    name = question["id"]
    student_text = [{"type": "paragraph", "text": "Synthetic prompt."}]
    source = bc_solves.SolveForm(
        tmp_path,
        {"form": form["form"], "slots": [], "frq": [{**question, "parts": [part]}]},
        {
            name: {
                "id": name,
                "stem": student_text,
                "parts": [
                    {
                        "part": part["part"],
                        "stem": student_text,
                        "answer": "Synthetic key.",
                        "solution": [],
                        "methods": [],
                        "rubric": [],
                    }
                ],
            }
        },
    )
    key = f"{name}/{part['part']}"
    row = {
        "item": name,
        "part": part["part"],
        "response_format": "paper",
        "item_hash": source.hashes[key],
        "reference_answer": "Synthetic key.",
        "author": actor("gpt-luna"),
        "solves": [],
        "status": "agree",
        "adjudication": None,
        "screens": screens(),
        "machine": machine(part["check"]),
        "points": [{"id": p["id"], "reference": True, "solvers": []} for p in part["points"]],
    }
    ledger["rows"] = [row]
    next(entry for entry in ledger["inventory"] if entry["id"] == name)["state"] = "drafted"
    source.review.mkdir(parents=True)
    checks = source.review / "checks.yaml"
    checks.write_bytes(bc_solves.yaml_bytes(ledger))
    subprocess.run(["git", "init", "-q"], cwd=source.repo, check=True)
    solvers = ("gpt-terra", "gpt-sol")
    for line in solvers:
        packet = bc_solves.packet(source, line, tmp_path.parent / f"{tmp_path.name}-{line}")
        assert b"Synthetic key." not in (packet / "questions.md").read_bytes()
        table = packet / "answers.yaml"
        answers = load_yaml(table)
        answers["answers"][0].update(answer="Dummy answer", solution="Dummy work", seconds=1)
        table.write_bytes(bc_solves.yaml_bytes(answers))
        with pytest.raises(bc_solves.SolveError, match="registered model"):
            bc_solves.seal(source, table, line, "gpt-6.9-terra")
        seal = bc_solves.seal(source, table, line, actor(line)["model"])
        assert table.read_bytes() == seal.read_bytes()

    with pytest.raises(bc_solves.SolveError, match="before scoring"):
        bc_solves.score_template(source, actor("gpt-terra")["model"])
    subprocess.run(["git", "add", "reviews"], cwd=source.repo, check=True)
    subprocess.run(
        [
            "git",
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@example.invalid",
            "commit",
            "--no-gpg-sign",
            "-qm",
            "Seal synthetic answers",
        ],
        cwd=source.repo,
        check=True,
    )
    scores = source.review / "scores"
    scores.mkdir()
    for line, other in (solvers, solvers[::-1]):
        table = load_yaml_text(bc_solves.score_template(source, actor(line)["model"]).decode())
        (entry,) = table["scores"]
        assert entry["solver"] == other
        entry["agrees"] = True
        entry["points"] = dict.fromkeys(entry["points"], True)
        target = scores / f"{line}.yaml"
        if line == "gpt-sol":
            previous = load_yaml(scores / "gpt-terra.yaml")
            target.write_bytes(bc_solves.yaml_bytes({**previous, "model": actor(line)["model"]}))
            with pytest.raises(bc_solves.SolveError, match="scorer line equals the solver line"):
                bc_solves.import_solves(source)
            assert load_yaml(checks) == ledger
        target.write_bytes(bc_solves.yaml_bytes(table))
    assert bc_solves.import_solves(source) == []
    verified = checks.read_bytes()
    assert bc_solves.import_solves(source) == [] and checks.read_bytes() == verified
    imported = load_yaml(checks)
    assert bc_ledger.check_ledger(imported, form, strands, plan_hash, source.hashes) == []
    solve = imported["rows"][0]["solves"][0]
    solve["scorer"] = deepcopy(solve["solver"])
    assert {
        v.rule for v in bc_ledger.check_ledger(imported, form, strands, plan_hash, source.hashes)
    } == {"ledger scorer"}


def test_sat_initialize_frozen_form(tmp_path: Path, capsys) -> None:
    empty = tmp_path / "items"
    empty.mkdir()
    cmd = ["ledger-init", "sat-2", "--protocol", "sat-review-drafts/2"]
    assert items_main([*cmd, "--items", str(empty)]) == 0
    output = capsys.readouterr().out
    ledger = load_yaml_text(output)
    assert ledger["protocol"] == "sat-review-drafts/2"
    assert ledger["rows"] == ledger["editorial"] == ledger["findings"] == []
    (tmp_path / "sat-2").mkdir()
    (tmp_path / "sat-2/drafts.yaml").write_text(output)
    assert items_main(["ledger", "sat-2", "--reviews", str(tmp_path), "--items", str(empty)]) == 0
    assert items_main(["ledger-init", "sat-1", *cmd[2:], "--items", str(empty)]) == 2
    assert items_main(cmd) == 2
    assert "once items exist" in capsys.readouterr().err


@pytest.fixture
def sat_review(tmp_path: Path):
    form = load_yaml(SAT / "sat-2.yaml")
    items = {}
    for name, original, line in (
        ("sat-2-m1-q02", "sat-1-m1-q16", "gpt-luna"),
        ("sat-2-r1-q01", "sat-1-r1-q01", "claude-sonnet"),
    ):
        item = load_yaml(Path(f"items/sat/sat-1/{original}.yaml"))
        _, slot = sat_items.reservations(form)[name]
        item.update(id=name, form=form["form"], slot={k: v for k, v in slot.items() if k != "id"})
        item["slot"]["module"] = name.split("-")[2]
        item["provenance"]["author"] = actor(line)
        items[name] = item
    # This fixture exercises protocol records independently of the Math check derivation.
    machine = {
        "sat-2-m1-q02": {
            "kind": "structural",
            "methods": ["synthetic calculation"],
            "reference": "C",
            "accepted_forms": [],
            "distractors": "reproduced",
            "result": "pass",
        }
    }
    rows = sat_drafts.ledger_rows(form, items, tmp_path, machine, None, {})
    ledger = sat_drafts.new_ledger(form, rows, protocol="sat-review-drafts/2")
    return form, items, tmp_path, rows, ledger


def sat_rules(review) -> set[str]:
    form, items, base, rows, ledger = review
    return {v.rule for v in sat_drafts.check_drafts(form, ledger, items, base, rows)}


def sat_solve(row: dict, line: str, key: str, *, agrees: bool = True) -> dict:
    return {
        "solver": actor(line, sat=True),
        "blind": True,
        "item_hash": row["item_hash"],
        "answer": key,
        "agrees": agrees,
        "seconds": 1,
        "sealed_sha256": sha(line),
    }


def test_sat_v2_checked_rows_and_solver_error(sat_review) -> None:
    _, items, _, _, ledger = sat_review
    historical, row = ledger["rows"]
    key = items[row["item"]]["key"]
    terra = sat_solve(row, "gpt-terra", key)
    sol = sat_solve(row, "gpt-sol", key)
    historical.update(
        status="checked",
        solves=[sat_solve(historical, "gpt-terra", items[historical["item"]]["key"])],
    )
    row.update(status="checked", solves=[terra])
    assert sat_rules(sat_review) == {"drafts solver"}
    row["solves"].append(sol)
    assert sat_rules(sat_review) == set()
    row["solves"][1] = {**sol, "sealed_sha256": terra["sealed_sha256"]}
    assert sat_rules(sat_review) == {"drafts solver"}
    row["solves"][1] = sol
    row["author"] = actor("gpt-astra", sat=True)
    assert sat_rules(sat_review) == {"drafts author"}
    row["author"] = actor("gpt-luna", sat=True)

    del ledger["protocol"]
    assert sat_rules(sat_review) == {"drafts schema"}
    for r in ledger["rows"]:
        del r["adjudication"]
    assert sat_rules(sat_review) == {"drafts solver"}  # Valid shape, old cross-provider rule.
    ledger["protocol"] = "sat-review-drafts/2"
    for r in ledger["rows"]:
        r["adjudication"] = None

    wrong = next(letter for letter in "ABCD" if letter != key)
    row["solves"].append(sat_solve(row, "gpt-astra", wrong, agrees=False))
    assert sat_rules(sat_review) == {"drafts outcome"}
    row["adjudication"] = adjudication("sat-2", "solver-error")
    assert sat_rules(sat_review) == set()
    old_machine = row["machine"]
    row["machine"] = sat_drafts.none_machine()
    assert sat_rules(sat_review) == {"drafts outcome"}
    row["machine"] = old_machine
    row["adjudication"]["by"] = ["gpt-6.3-astra"]
    assert sat_rules(sat_review) == {"drafts outcome"}
    row["adjudication"]["by"] = ["gpt-6.2-sol"]
    row["solves"] = [terra, {**sol, "item_hash": sha("previous")}, row["solves"][-1]]
    assert {"drafts solver", "drafts outcome"} == sat_rules(sat_review)
    row["solves"] = [terra, {**sol, "solver": {**sol["solver"], "line": "gpt-terra"}}]
    row["adjudication"] = None
    assert sat_rules(sat_review) == {"drafts solver"}


def test_sat_refresh_preserves_review_and_requires_recheck_after_content_edit(sat_review) -> None:
    form, items, base, rows, ledger = sat_review
    historical, row = ledger["rows"]
    name = row["item"]
    key = items[name]["key"]
    ids = [historical["item"], name]

    def event(items: dict, number: int, reviewer: dict, verdict: str = "pass") -> dict:
        return {
            "id": f"sat-2-E{number:03}",
            "date": "2026-12-21",
            "items": ids,
            "author_lines": ["claude-sonnet", "gpt-luna"],
            "reviewer": reviewer,
            "source_sha256": sat_drafts.source_hash(sat_items.hashes(items, base), ids),
            "verdict": verdict,
            "findings": [],
            "report": "reviews/sat/sat-2/fixture.md",
        }

    before = event(items, 1, actor("gpt-terra", sat=True))
    ledger["editorial"] = [before]
    row.update(
        status="checked",
        solves=[
            sat_solve(row, "gpt-terra", key),
            sat_solve(row, "gpt-sol", key),
        ],
        adjudication=adjudication(
            "sat-2",
            "key-corrected",
            supersedes_hash=sha("superseded"),
            superseded_dissenting_lines=["gpt-astra"],
        ),
    )
    assert sat_rules(sat_review) == set()
    assert sat_drafts.refresh_ledger(form, deepcopy(rows), ledger) == ledger

    for reviewer in (
        actor("gpt-luna", sat=True),
        actor("claude-sonnet", sat=True),
        {**actor("gpt-terra", sat=True), "model": "gpt-6.2-terra"},
    ):
        ledger["editorial"] = [event(items, 1, reviewer)]
        assert sat_rules(sat_review) == {"drafts editorial"}
    ledger["editorial"] = [before]
    changed = deepcopy(items)
    changed[name]["rationale"][0]["text"] += " Synthetic revision."
    updated = sat_drafts.ledger_rows(form, changed, base, {name: row["machine"]}, None, {})
    refreshed = sat_drafts.refresh_ledger(form, updated, ledger)
    assert refreshed["protocol"] == ledger["protocol"]
    assert refreshed["editorial"] == [before]
    after = refreshed["rows"][-1]
    assert after["status"] == "drafted" and after["solves"] == [] and after["adjudication"] is None
    assert after["item_hash"] != row["item_hash"]
    assert sat_rules((form, changed, base, updated, refreshed)) == {"drafts editorial"}
    refreshed["editorial"].append(event(changed, 2, actor("gpt-terra", sat=True)))
    assert sat_rules((form, changed, base, updated, refreshed)) == set()


@pytest.mark.parametrize(
    ("keys", "first_answer", "answer", "forms", "machine_result", "agrees"),
    [
        (["1/11"], "1/011", "0.090", ["0.09", ".0909", "1/11", "0.091"], "pass", True),
        (["1/11"], "1/11", ".090", ["0.09", ".0909", "1/11", "0.091"], "pass", False),
        (["1/11"], "1/11", "01/011", ["0.09", ".0909", "1/11", "0.091"], "pass", False),
        (["42"], "42", "69", ["42", "69"], "pass", False),
        (["42", "-0.43625"], "42", "-.4363", [], "fail", True),
        (["9.99996"], "9.999", "20/2", [], "pass", True),
    ],
)
def test_sat_numeric_agreement_uses_current_keys_and_entry_rules(
    tmp_path: Path,
    keys: list[str],
    first_answer: str,
    answer: str,
    forms: list[str],
    machine_result: str,
    agrees: bool,
) -> None:
    form = load_yaml(SAT / "sat-2.yaml")
    name = "sat-2-m1-q12"
    item = load_yaml(Path("items/sat/sat-1/sat-1-m1-q12.yaml"))
    module, slot = sat_items.reservations(form)[name]
    item.update(
        id=name,
        form=form["form"],
        key=keys,
        slot={**{k: v for k, v in slot.items() if k != "id"}, "module": module["id"]},
    )
    item["provenance"]["author"] = actor("gpt-luna")
    items = {name: item}
    machine = {
        name: {
            "kind": "exact",
            "methods": ["synthetic calculation"],
            "reference": keys[0],
            "accepted_forms": forms,
            "distractors": "reproduced",
            "result": machine_result,
        }
    }
    rows = sat_drafts.ledger_rows(form, items, tmp_path, machine, None, {})
    ledger = sat_drafts.new_ledger(form, rows, protocol="sat-review-drafts/2")
    (row,) = ledger["rows"]
    row.update(
        status="checked",
        solves=[
            sat_solve(row, "gpt-terra", first_answer),
            sat_solve(row, "gpt-sol", answer),
        ],
    )
    review = form, items, tmp_path, rows, ledger
    assert sat_rules(review) == (set() if agrees else {"drafts solver"})


@pytest.mark.parametrize(
    "group", json.loads(SPR_BOUNDARIES.read_text())["groups"], ids=lambda g: g["rule"]
)
def test_sat_numeric_agreement_matches_app_boundary_fixtures(group: dict) -> None:
    key = group["key"]
    keys = [key] if isinstance(key, str) else key
    for entry, grade in group["cases"]:
        assert numeric_entry_matches(entry, keys) is (grade == "correct"), (keys, entry, grade)
