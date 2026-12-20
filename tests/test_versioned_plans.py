from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

import pytest
from apcy.versioned import compile_plan, validate_plan
from apcy.yamlio import LoadError

ROOT = Path(__file__).resolve().parents[1]
BRANCH = ROOT / "exams/fixtures/fx-branch"
PAPER = ROOT / "exams/fixtures/fx-paper4"
PLAN_HASH = "7b622df12d950e07d1ce0fbe721a8634bdd622b78b3fc6596232703da73fd798"
CASES = json.loads((ROOT / "tests/fixtures/plans/validation-cases.json").read_text())


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")


def read_script(path: Path) -> dict:
    script = path.read_text()
    prefix, raw = script.split("]=JSON.parse(")
    assert prefix.startswith("(function(r){r[")
    suffix = ");})(self.APCY_DATA=self.APCY_DATA||{});\n"
    assert raw.endswith(suffix)
    return json.loads(json.loads(raw.removesuffix(suffix)))


def files(path: Path) -> dict[Path, bytes]:
    return {p.relative_to(path): p.read_bytes() for p in path.rglob("*") if p.is_file()}


def test_fx_branch_hash_and_compilation_are_pinned(tmp_path: Path) -> None:
    first, second = tmp_path / "first", tmp_path / "second"
    assert compile_plan(BRANCH, first) == compile_plan(BRANCH, second) == PLAN_HASH
    assert files(first) == files(second)
    manifest = read_script(first / "plan.js")["payload"]
    assert manifest["plan_hash"] == PLAN_HASH
    assert manifest["profile"]["scoring"] == "raw-tallies"
    assert "Synthetic prompt" not in (first / "plan.js").read_text()
    assert "rationale" not in (first / "plan.js").read_text()
    assert "Synthetic explanation" not in (first / "questions/r1.js").read_text()
    assert read_script(first / "route-keys/r1.js")["payload"] == {
        "keys": {
            "fx-branch-r1-q01": "A",
            "fx-branch-r1-q02": "B",
            "fx-branch-r1-q03": "B",
        },
        "rule": {"kind": "min-correct", "threshold": 2, "v": 1},
    }
    assert read_script(first / "route-keys/m1.js")["payload"] == {
        "keys": {
            "fx-branch-m1-q01": "A",
            "fx-branch-m1-q02": "B",
            "fx-branch-m1-q03": "C",
        },
        "rule": {"kind": "min-correct", "threshold": 2, "v": 1},
    }

    assets = {
        kind: {mid: read_script(first / kind / f"{mid}.js")["payload"] for mid in modules}
        for kind, modules in manifest["asset_hashes"].items()
    }
    material = {"plan": manifest["plan"], "profile": manifest["profile"], "assets": assets}
    raw = json.dumps(material, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    assert hashlib.sha256(raw.encode()).hexdigest() == PLAN_HASH


def test_compile_plan_cli_accepts_option_before_or_after_source(tmp_path: Path) -> None:
    source = str(BRANCH)
    outputs = [tmp_path / "before", tmp_path / "after"]
    commands = [
        [sys.executable, "-m", "apcy.cli", "compile-plan", "-o", str(outputs[0]), source],
        [sys.executable, "-m", "apcy.cli", "compile-plan", source, "-o", str(outputs[1])],
    ]
    results = [
        subprocess.run(command, capture_output=True, text=True, check=False) for command in commands
    ]
    assert all(result.returncode == 0 for result in results), [r.stderr for r in results]
    assert all((output / "plan.js").is_file() for output in outputs)


def test_compile_plan_cli_preserves_dot_slash_output_path(tmp_path: Path) -> None:
    result = subprocess.run(
        [sys.executable, "-m", "apcy.cli", "compile-plan", str(BRANCH), "-o", "./-output"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "-output/plan.js").is_file()


def test_compile_plan_cli_unknown_option_is_usage_error(tmp_path: Path) -> None:
    output = tmp_path / "unused-output"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "apcy.cli",
            "compile-plan",
            str(BRANCH),
            "-o",
            str(output),
            "--mystery",
            "value",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 2
    assert "usage: apcy " in result.stderr
    assert "unrecognized arguments: --mystery value" in result.stderr
    assert "Traceback" not in result.stderr


def test_fx_paper4_round_trips_block_shapes_and_scoring(tmp_path: Path) -> None:
    output = tmp_path / "package"
    assert validate_plan(json.loads((PAPER / "plan.json").read_text())) == []
    compile_plan(PAPER, output)
    manifest = read_script(output / "plan.js")["payload"]
    assert manifest["plan"]["slots"][2] == {"type": "break", "minutes": 10, "skippable": True}
    assert manifest["profile"]["scoring"] == "weighted-rubric"
    assert manifest["plan"]["modules"][3]["includes"] == ["m1", "m2"]
    paper = read_script(output / "questions/m1.js")["payload"]["items"][0]
    assert [block["type"] for block in paper["stem"]] == [
        "paragraph",
        "math-inline",
        "math-display",
        "table",
        "diagram",
    ]
    assert paper["response"] == "paper"
    typed = read_script(output / "questions/m2.js")["payload"]["items"][0]
    assert typed["response"] == "structured"
    numeric = read_script(output / "questions/m3.js")["payload"]["items"][0]
    assert (numeric["kind"], numeric["response"]) == ("numeric", "text")
    for mid in ("m1", "m2", "m3"):
        answers = read_script(output / f"answers/{mid}.js")["payload"]
        assert answers["items"] == json.loads((PAPER / "keys" / f"{mid}.json").read_text())


@pytest.mark.parametrize("case", CASES, ids=[case["name"] for case in CASES])
def test_shared_validation_cases(case: dict, tmp_path: Path) -> None:
    plan = json.loads((ROOT / case["fixture"]).read_text())
    if "path" in case:
        container = plan
        for member in case["path"][:-1]:
            container = container[member]
        if "value" in case:
            container[case["path"][-1]] = case["value"]
        else:
            del container[case["path"][-1]]
    diagnostics = validate_plan(plan)
    source = tmp_path / "source"
    shutil.copytree(BRANCH, source)
    write_json(source / "plan.json", plan)
    output = tmp_path / "output"
    if case["code"] is None:
        assert diagnostics == []
        compile_plan(source, output)
        return
    assert case["code"] in {code for code, _, _ in diagnostics}
    with pytest.raises(ValueError, match=case["code"]):
        compile_plan(source, output)
    assert not output.exists()


def test_answer_mismatch_has_diagnostic_and_leaves_no_package(tmp_path: Path) -> None:
    source = ROOT / "tests/fixtures/plans/invalid/answer-mismatch"
    output = tmp_path / "output"
    with pytest.raises(ValueError, match=r"keys.mismatch keys.r1"):
        compile_plan(source, output)
    assert not output.exists()


def test_duplicate_rubric_criterion_id_leaves_no_package(tmp_path: Path) -> None:
    source = tmp_path / "source"
    shutil.copytree(PAPER, source)
    path = source / "keys/m1.json"
    answers = json.loads(path.read_text())
    answers["fx-paper4-m1-q01"]["scoring"]["criteria"].append(
        {"id": "endpoints", "text": "Labels the client.", "points": 1}
    )
    write_json(path, answers)
    output = tmp_path / "output"
    with pytest.raises(ValueError, match=r"rubric\.duplicate-criterion keys\.m1\.fx-paper4-m1-q01"):
        compile_plan(source, output)
    assert not output.exists()


@pytest.mark.parametrize("member", ["plan.json", "keys/r1.json"])
def test_duplicate_json_member_leaves_no_package(tmp_path: Path, member: str) -> None:
    source = tmp_path / "source"
    shutil.copytree(BRANCH, source)
    (source / member).write_text('{"duplicate": 1, "duplicate": 2}')
    output = tmp_path / "output"
    with pytest.raises(LoadError, match="repeated key 'duplicate'"):
        compile_plan(source, output)
    assert not output.exists()


def test_hash_normalizes_unicode_and_covers_unvisited_branch(tmp_path: Path) -> None:
    source = tmp_path / "source"
    shutil.copytree(BRANCH, source)
    path = source / "plan.json"
    plan = json.loads(path.read_text())
    upper = next(module for module in plan["modules"] if module["id"] == "m2-upper")
    paragraph = upper["items"][0]["stem"][0]
    paragraph["text"] = "Café"
    write_json(path, plan)
    composed = compile_plan(source, tmp_path / "composed")
    paragraph["text"] = unicodedata.normalize("NFD", paragraph["text"])
    write_json(path, plan)
    assert composed == compile_plan(source, tmp_path / "decomposed")
    assert composed != PLAN_HASH


def test_output_replacement_protects_authoring_and_unrelated_files(tmp_path: Path) -> None:
    source = tmp_path / "source"
    shutil.copytree(BRANCH, source)
    original = files(source)
    for output in (source, tmp_path):
        with pytest.raises(ValueError, match="authoring directory or an ancestor"):
            compile_plan(source, output)
        assert files(source) == original

    output = tmp_path / "output"
    compile_plan(source, output)
    assert compile_plan(source, output) == PLAN_HASH
    extra = output / "questions" / "notes.txt"
    extra.write_text("unrelated")
    original_output = files(output)
    with pytest.raises(ValueError, match="outside a prior compiled package"):
        compile_plan(source, output)
    assert files(output) == original_output


def test_failed_swap_restores_existing_package(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    output = tmp_path / "output"
    compile_plan(BRANCH, output)
    original = files(output)
    rename = Path.rename

    def fail_swap(path: Path, target: Path) -> Path:
        if path.name == "new":
            raise OSError("injected swap failure")
        return rename(path, target)

    monkeypatch.setattr(Path, "rename", fail_swap)
    with pytest.raises(OSError, match="injected swap failure"):
        compile_plan(PAPER, output)
    assert files(output) == original


@pytest.mark.parametrize("source,scorable", [("r1", 25), ("m1", 20)])
@pytest.mark.parametrize(
    "edge,valid", [("zero", False), ("above", False), ("one", True), ("all", True)]
)
def test_sat_threshold_range(source: str, scorable: int, edge: str, valid: bool) -> None:
    plan = json.loads((ROOT / "exams/fixtures/fx-sat-routing/plan.json").read_text())
    route = next(slot for slot in plan["slots"] if slot.get("source") == source)
    route["rule"]["threshold"] = {"zero": 0, "above": scorable + 1, "one": 1, "all": scorable}[edge]
    assert (validate_plan(plan) == []) is valid


def test_sat_compiler_pins_profile_rules_and_listed_forms(tmp_path: Path) -> None:
    source = ROOT / "exams/fixtures/fx-sat-routing"
    output = tmp_path / "compiled"
    compile_plan(source, output)
    manifest = read_script(output / "plan.js")["payload"]
    for mid, threshold, scorable in [("r1", 15, 25), ("m1", 12, 20)]:
        route = read_script(output / f"route-keys/{mid}.js")["payload"]
        assert route["rule"] == manifest["profile"]["route_rules"][mid]
        assert route["rule"]["threshold"] == threshold
        assert len(route["keys"]) == scorable
    assert route["keys"]["fx-sat-routing-m1-q01"] == ["0.5", ".5", "1/2"]
    shutil.copytree(source, tmp_path / "wrong-rule")
    plan_file = tmp_path / "wrong-rule/plan.json"
    plan = json.loads(plan_file.read_text())
    plan["slots"][1]["rule"]["threshold"] = 14
    write_json(plan_file, plan)
    with pytest.raises(ValueError, match="route.profile"):
        compile_plan(plan_file.parent, tmp_path / "rejected")


def test_compiler_uses_ecmascript_whitespace_for_listed_route_keys(tmp_path: Path) -> None:
    source = tmp_path / "sat"
    shutil.copytree(ROOT / "exams/fixtures/fx-sat-routing", source)
    keys_file = source / "keys" / "m1.json"
    keys = json.loads(keys_file.read_text())
    vectors = json.loads((ROOT / "tests/fixtures/plans/route-key-whitespace.json").read_text())
    for case in vectors:
        character = case["character"]
        for form in [character, f"{character}1/2", f"1/2{character}"]:
            keys["fx-sat-routing-m1-q01"]["key"] = [form]
            write_json(keys_file, keys)
            if case["whitespace"]:
                with pytest.raises(ValueError, match="keys.mismatch"):
                    compile_plan(source, tmp_path / "compiled")
            else:
                compile_plan(source, tmp_path / "compiled")


@pytest.mark.parametrize("mid,number", [("r1", 25), ("m1", 20)])
def test_sat_compiler_rejects_a_reduced_scorable_count(
    tmp_path: Path, mid: str, number: int
) -> None:
    source = tmp_path / "sat"
    shutil.copytree(ROOT / "exams/fixtures/fx-sat-routing", source)
    plan_file = source / "plan.json"
    plan = json.loads(plan_file.read_text())
    module = next(module for module in plan["modules"] if module["id"] == mid)
    item = module["items"][number - 1]
    item["pretest"] = True
    write_json(plan_file, plan)
    keys_file = source / "keys" / f"{mid}.json"
    keys = json.loads(keys_file.read_text())
    del keys[item["id"]]
    write_json(keys_file, keys)
    with pytest.raises(ValueError, match="route.scorable"):
        compile_plan(source, tmp_path / "compiled")
