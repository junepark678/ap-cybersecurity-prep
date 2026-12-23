"""Student-view disclosure and the packet-to-ledger workflow."""

from __future__ import annotations

import json
import shutil
import subprocess
from copy import deepcopy
from pathlib import Path

import pytest
from apcy import bc_blueprint, bc_items, bc_solves
from apcy.bc_cli import bc_main
from apcy.package import canonical_json
from apcy.yamlio import load_yaml, load_yaml_text


@pytest.fixture(scope="module")
def bc1() -> bc_solves.SolveForm:
    repo = Path.cwd()
    form, problems = bc_blueprint.load_form(repo / "blueprints/calculus-bc/bc-1.yaml")
    assert not problems and form is not None
    items, problems = bc_items.load_form_items(repo / bc_items.ITEMS_DIR, "bc-1")
    assert not problems and len(items) == 48
    return bc_solves.SolveForm(repo, form, items)


# A correct option's letter and text intentionally appear among the four student options.
# Mutating all private fields in place tests that no keyed designation or private content
# contributes to the student view, even when a secret is identical to visible text.
def _assert_allowlisted(bc1: bc_solves.SolveForm, render) -> None:
    tainted = deepcopy(bc1)
    item_fields = {"id", "stem", "options", "figure", "parts"}
    block_fields = {"type", "text", "tex", "columns", "rows"}
    for item in tainted.items.values():
        for field in item.keys() - item_fields:
            item[field] = f"PRIVATE {item['id']} {field}"
        item["extra"] = "PRIVATE unknown field"
        if "figure" in item:
            for field in item["figure"].keys() - {"svg", "alt", "long_description"}:
                item["figure"][field] = f"PRIVATE figure {field}"
        for part in item.get("parts", []):
            for field in part.keys() - {"part", "stem"}:
                part[field] = f"PRIVATE {item['id']} {part['part']} {field}"
        for blocks in [item["stem"], *(p["stem"] for p in item.get("parts", []))]:
            for block in blocks:
                for field in block.keys() - block_fields:
                    block[field] = f"PRIVATE block {field}"
                block["extra"] = "PRIVATE nested field"
    for plan in tainted.plans.values():
        for field in plan.keys() - {"module"}:
            plan[field] = f"PRIVATE plan {field}"
    assert render(tainted) == render(bc1), "student view depends on a private field"


def test_packet_student_view_is_allowlisted(bc1: bc_solves.SolveForm, tmp_path: Path) -> None:
    _assert_allowlisted(bc1, bc_solves.student_view)
    path = bc_solves.packet(bc1, "gpt-astra", tmp_path / "packet")
    manifest = json.loads((path / "manifest.json").read_bytes())
    assert manifest["solver"] == "gpt-astra"
    assert len(manifest["items"]) == 48
    assert manifest.pop("packet_sha256") == bc_solves.digest(canonical_json(manifest))
    assert manifest["files"] == {
        p.relative_to(path).as_posix(): bc_solves.digest(p.read_bytes())
        for p in path.rglob("*")
        if p.is_file() and p.name != "manifest.json"
    }
    table = load_yaml(path / "answers.yaml")
    assert table["form"] == "bc-1" and table["solver"] == "gpt-astra"
    assert all(entry["answer"] is None for entry in table["answers"])
    with pytest.raises(bc_solves.SolveError, match="empty"):
        bc_solves.packet(bc1, "gpt-astra", path)
    with pytest.raises(bc_solves.SolveError, match="outside"):
        bc_solves.packet(bc1, "gpt-astra", bc1.repo / "packet")


def test_packet_allowlist_detects_breach(bc1: bc_solves.SolveForm) -> None:
    def leaks_key(source: bc_solves.SolveForm) -> dict[str, bytes]:
        result = bc_solves.student_view(source)
        result["questions.md"] += str(source.items["bc-1-mcq-a-q01"]["key"]).encode()
        return result

    with pytest.raises(AssertionError, match="private field"):
        _assert_allowlisted(bc1, leaks_key)


def test_seal_score_import_smoke(
    bc1: bc_solves.SolveForm,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture,
) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    shutil.copytree(bc1.base, repo / bc1.base.relative_to(bc1.repo))
    review = bc1.review.relative_to(bc1.repo)
    (repo / review).mkdir(parents=True)
    ledger = load_yaml(bc1.review / "checks.yaml")
    # This synthetic test exercises historical cross-provider sealing with dummy actors.
    ledger["protocol"] = "bc-checks/2"
    ledger.pop("predecessor_sha256", None)
    ledger["findings"] = []
    for row in ledger["rows"]:
        row.pop("prior_adjudication", None)
        row.update(solves=[], status="agree", adjudication=None)
        for point in row.get("points", []):
            point["solvers"] = []
    drafted = {row["item"] for row in ledger["rows"]}
    for item in ledger["inventory"]:
        item["state"] = "drafted" if item["id"] in drafted else "planned"
    checks = review / "checks.yaml"
    (repo / checks).write_bytes(bc_solves.yaml_bytes(ledger))
    blueprint = Path("blueprints/calculus-bc")
    (repo / blueprint).mkdir(parents=True)
    for file in ("bc-1.yaml", "strands.yaml"):
        shutil.copyfile(bc1.repo / blueprint / file, repo / blueprint / file)
    monkeypatch.chdir(repo)
    subprocess.run(["git", "init", "-q"], check=True)
    before = load_yaml(checks)
    packet = tmp_path / "packet"
    assert bc_main(["packet", "bc-1", "--solver", "gpt-astra", "--out", str(packet)]) == 0
    table = packet / "answers.yaml"
    original = load_yaml(table)
    answers = original["answers"]
    for entry in answers:
        entry.update(answer="dummy" if "part" in entry else "A", seconds=1)
        entry["solution" if "part" in entry else "method"] = "Dummy evidence"
    answers[0]["seconds"] = 1000
    valid = bc_solves.yaml_bytes(original)
    seal = ["seal", "bc-1", str(table)]
    astra = ["--solver", "gpt-astra", "--model", "gpt-6-3-astra"]
    stale = bc_solves.yaml_bytes(
        {**original, "answers": [{**answers[0], "item_hash": "0" * 64}, *answers[1:]]}
    )
    table.write_bytes(stale)
    assert bc_main([*seal, *astra]) == 1
    assert "stale" in capsys.readouterr().err
    table.write_bytes(valid)
    assert bc_main([*seal, "--solver", "claude-sonnet", "--model", "claude-sonnet-6-1"]) == 1
    assert "author line" in capsys.readouterr().err
    assert bc_main([*seal, *astra]) == 0
    fable = ["--solver", "claude-fable", "--model", "claude-fable-5-2"]
    assert bc_main([*seal, *fable]) == 1
    assert "duplicate answer table digest" in capsys.readouterr().err
    table.write_bytes(valid + b"\n")
    assert bc_main([*seal, *fable]) == 1
    assert "solver line claude-fable" in capsys.readouterr().err

    second_packet = tmp_path / "fable"
    assert bc_main(["packet", "bc-1", "--solver", "claude-fable", "--out", str(second_packet)]) == 0
    second_table = second_packet / "answers.yaml"
    second = load_yaml(second_table)
    for index, entry in enumerate(second["answers"]):
        entry.update(answers[index], seconds=answers[index]["seconds"] + 1)
        entry["solution" if "part" in entry else "method"] = "Independent fixture evidence"
    second_table.write_bytes(bc_solves.yaml_bytes(second))
    assert bc_main(["seal", "bc-1", str(second_table), *fable]) == 0
    imported = ["import-solves", "bc-1"]
    assert bc_main(imported) == 1
    assert "commit the seal" in capsys.readouterr().err
    subprocess.run(["git", "add", str(review / "solves"), str(review / "seals.yaml")], check=True)
    subprocess.run(
        [
            "git",
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.invalid",
            "commit",
            "-qm",
            "Seal dummy answers",
        ],
        check=True,
    )
    sealed = review / "solves" / "gpt-astra.yaml"
    assert sealed.read_bytes() == valid
    sealed.write_bytes(valid + b"\n")
    assert bc_main(imported) == 1
    assert "seal does not verify" in capsys.readouterr().err
    sealed.write_bytes(valid)
    # A matching seal digest does not make an answer table current.
    seals_path = review / "seals.yaml"
    seals_bytes = seals_path.read_bytes()
    records = load_yaml(seals_path)
    records[0]["sha256"] = records[1]["sha256"]
    seals_path.write_bytes(bc_solves.yaml_bytes(records))
    assert bc_main(imported) == 1
    assert "duplicate answer table digest" in capsys.readouterr().err
    seals_path.write_bytes(seals_bytes)
    records = load_yaml(seals_path)
    sealed.write_bytes(stale)
    next(record for record in records if record["line"] == "gpt-astra")["sha256"] = (
        bc_solves.digest(stale)
    )
    seals_path.write_bytes(bc_solves.yaml_bytes(records))
    assert bc_main(imported) == 1
    assert "stale" in capsys.readouterr().err
    sealed.write_bytes(valid)
    seals_path.write_bytes(seals_bytes)
    model = "claude-opus-5-5"
    assert bc_main(["score-init", "bc-1", "--model", model]) == 0
    scores = load_yaml_text(capsys.readouterr().out)
    for entry in scores["scores"]:
        entry["agrees"] = False
        entry["points"] = dict.fromkeys(entry["points"], False)
    scores_dir = review / "scores"
    scores_dir.mkdir()
    wrong = scores_dir / "claude-sonnet.yaml"
    wrong.write_bytes(bc_solves.yaml_bytes({**scores, "model": "claude-sonnet-6-1"}))
    assert bc_main(imported) == 1
    assert "scorer line claude-sonnet equals the author line" in capsys.readouterr().err
    wrong.unlink()
    (scores_dir / "claude-opus.yaml").write_bytes(bc_solves.yaml_bytes(scores))
    assert bc_main(imported) == 0
    assert "disagreement" in capsys.readouterr().out
    first = checks.read_bytes()
    assert bc_main(imported) == 0
    assert checks.read_bytes() == first
    after = load_yaml(checks)
    assert after["inventory"] == before["inventory"]
    for old, new in zip(before["rows"], after["rows"], strict=True):
        assert (new["status"], new["adjudication"]) == (old["status"], old["adjudication"])
        assert len(new["solves"]) == 2
    assert len([f for f in after["findings"] if f["kind"] == "time"]) == 2
    hashes = tmp_path / "hashes.yaml"
    hashes.write_bytes(bc_solves.yaml_bytes(bc1.hashes))
    assert bc_main(["ledger", str(checks), "--hashes", str(hashes)]) == 1
    validation = capsys.readouterr().err
    assert "ledger time" in validation and "ledger solve" in validation
    assert "ledger scorer" not in validation and "ledger item hash" not in validation


def test_unquoted_whole_number_value_is_kept_as_text(
    bc1: bc_solves.SolveForm, tmp_path: Path
) -> None:
    answers = deepcopy(bc1.answers)
    for entry in answers:
        entry.update(answer="dummy" if "part" in entry else "A", seconds=1)
        entry["solution" if "part" in entry else "method"] = "Dummy evidence"
    data = bc_solves.yaml_bytes({"form": "bc-1", "solver": "gpt-astra", "answers": answers})
    first = answers[0]["item"]
    assert "part" not in answers[0]
    data = data.replace(b"  value: null\n", b"  value: -26\n", 1)
    data = data.replace(b"  value: null\n", b"  value: 0.8\n", 1)
    data = data.replace(b"  value: null\n", b"  value: true\n", 1)
    path = tmp_path / "answers.yaml"
    with pytest.raises(bc_solves.SolveError, match="optional text value"):
        bc_solves.checked_answers(bc1, path, data, "gpt-astra")
    data = data.replace(b"  value: true\n", b"  value: null\n", 1)
    checked = bc_solves.checked_answers(bc1, path, data, "gpt-astra")
    assert checked[first]["value"] == "-26"
    assert checked[answers[1]["item"]]["value"] == "0.8"
