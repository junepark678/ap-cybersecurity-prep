from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import unicodedata
from fractions import Fraction
from pathlib import Path

import pytest
from apcy.validate import main as validate_main
from apcy.versioned import (
    compile_plan,
    enterable_numeric_key,
    numeric_key_value,
    validate_plan,
)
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
    with pytest.raises(ValueError, match=r"rubric\.duplicate-criterion keys\.m1/fx-paper4-m1-q01"):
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


@pytest.mark.parametrize(
    "field_path",
    [
        ("title",),
        ("modules", 0, "directions", 0),
        ("modules", 0, "items", 0, "stem", 0, "text"),
    ],
    ids=["title", "directions", "stem"],
)
def test_malformed_unicode_is_located_and_never_compiles(tmp_path: Path, field_path: tuple) -> None:
    source = tmp_path / "source"
    shutil.copytree(BRANCH, source)
    plan = json.loads((source / "plan.json").read_text())
    value = plan
    for key in field_path[:-1]:
        value = value[key]
    value[field_path[-1]] += "\ud800"
    assert any(
        code == "unicode.invalid" and path.startswith("$/") for code, path, _ in validate_plan(plan)
    )
    (source / "plan.json").write_text(json.dumps(plan, ensure_ascii=True), encoding="utf-8")
    output = tmp_path / "output"
    with pytest.raises(ValueError, match="unicode.invalid"):
        compile_plan(source, output)
    assert not output.exists()


def test_validator_rejects_literal_surrogate_in_memory() -> None:
    plan = json.loads((BRANCH / "plan.json").read_text())
    plan["title"] += "\ud800"
    assert any(
        code == "unicode.invalid" and path == "$/title" for code, path, _ in validate_plan(plan)
    )


def test_unicode_and_independent_semantic_errors_are_both_reported() -> None:
    plan = json.loads((BRANCH / "plan.json").read_text())
    plan["title"] += "\ud800"
    plan["slots"][1]["rule"]["threshold"] = 99
    diagnostics = validate_plan(plan)
    assert "unicode.invalid" in {code for code, _, _ in diagnostics}
    assert "route.threshold" in {code for code, _, _ in diagnostics}


def test_compile_cli_reports_malformed_answer_key_without_traceback(tmp_path: Path) -> None:
    source = tmp_path / "source"
    shutil.copytree(BRANCH, source)
    (source / "keys/r1.json").write_text('{"\\ud800": {}}', encoding="utf-8")
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "from apcy.cli import main; main()",
            "compile-plan",
            str(source),
            "-o",
            str(tmp_path / "output"),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1
    assert "unicode.invalid keys.r1/\\ud800" in result.stdout
    assert "schema.invalid $/items/\\ud800" not in result.stdout
    assert "Traceback" not in result.stderr


def test_output_replacement_refuses_and_preserves_fifo(tmp_path: Path) -> None:
    output = tmp_path / "output"
    compile_plan(BRANCH, output)
    fifo = output / "extra"
    os.mkfifo(fifo)
    with pytest.raises(ValueError, match="outside a prior compiled package"):
        compile_plan(BRANCH, output)
    assert stat.S_ISFIFO(fifo.lstat().st_mode)


def test_compile_replaces_fixture_without_empty_route_keys_directory(tmp_path: Path) -> None:
    output = tmp_path / "fixture"
    digest = compile_plan(PAPER, output)
    shutil.rmtree(output / "route-keys")
    assert compile_plan(PAPER, output) == digest
    assert (output / "route-keys").is_dir()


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


def test_fx_bc_score_has_six_rubrics_and_a_current_compiled_copy(tmp_path: Path) -> None:
    # #361: 42 keyed and six written questions; 16 criteria worth 19 points; all synthetic.
    form = ROOT / "exams/fixtures/fx-bc-score"
    plan = json.loads((form / "plan.json").read_text())
    modules = {module["id"]: module for module in plan["modules"]}
    assert plan["profile"] == "calculus-bc/1"
    counts = [len(modules[m]["items"]) for m in ("mcq-a", "mcq-b", "frq-a", "frq-b")]
    assert counts == [29, 13, 2, 4]
    written = [item["id"] for m in ("frq-a", "frq-b") for item in modules[m]["items"]]
    criteria: list[int] = []
    for module in ("frq-a", "frq-b"):
        answers = json.loads((form / "keys" / f"{module}.json").read_text())
        assert list(answers) == [item["id"] for item in modules[module]["items"]]
        for item in answers.values():
            points = [criterion["points"] for criterion in item["scoring"]["criteria"]]
            assert item["scoring"]["points"] == sum(points) and item["rationale"]
            criteria += points
    assert len(written) == 6 and len(criteria) == 16 and sum(criteria) == 19
    for module in ("mcq-a", "mcq-b"):
        keys = json.loads((form / "keys" / f"{module}.json").read_text())
        assert all(set(key) == {"key"} and key["key"] in "ABCD" for key in keys.values())

    out = tmp_path / "compiled"
    compile_plan(form, out)
    assert files(out) == files(ROOT / "app/e2e/fixtures/plans/fx-bc-score")


def test_fx_ab_score_is_synthetic_ab_scoped_and_compiles(tmp_path: Path) -> None:
    form = ROOT / "exams/fixtures/fx-ab-score"
    plan = json.loads((form / "plan.json").read_text())
    assert plan["program"] == "calculus-ab" and plan["profile"] == "calculus-ab/1"
    assert [s.get("minutes") for s in plan["slots"] if s["type"] == "break"] == [10]
    assert [len(m["items"]) for m in plan["modules"]] == [29, 13, 2, 4]
    assert all(item["strand"] for m in plan["modules"] for item in m["items"])
    errors = validate_plan(plan)
    assert not errors
    out = tmp_path / "compiled"
    compile_plan(form, out)
    assert files(out) == files(ROOT / "app/e2e/fixtures/plans/fx-ab-score")
    from apcy.yamlio import load_yaml

    registry = load_yaml(ROOT / "blueprints/calculus-bc/strands.yaml")
    ab_units = {row["unit"] for row in registry["strands"] if row["scope"] == "ab"}
    represented_units = {
        int(item["strand"].split("-", 1)[0][1:])
        for module in plan["modules"] for item in module["items"]
    }
    assert represented_units == ab_units

    mutations = [
        (lambda item: item.pop("strand"), "profile.strand"),
        (lambda item: item.__setitem__("strand", "not-a-strand"), "profile.strand"),
        (lambda item: item.__setitem__("strand", ["u1-squeeze"]), "profile.strand"),
        (lambda item: item.__setitem__("strand", "u9-parametric-derivative"), "profile.strand"),
    ]
    for mutate, expected in mutations:
        broken = json.loads(json.dumps(plan))
        mutate(broken["modules"][0]["items"][0])
        assert expected in {error[0] for error in validate_plan(broken)}
    for field, value in (
        ("program", "calculus-bc"), ("profile", "calculus-bc/1"), ("profile", "fixture-paper/1"),
    ):
        broken = json.loads(json.dumps(plan))
        broken[field] = value
        assert "profile.program" in {error[0] for error in validate_plan(broken)}


@pytest.mark.parametrize("scope", [None, "ab-and-bc", ["ab"]])
def test_calculus_profile_rejects_unsupported_strand_scope(tmp_path, monkeypatch, scope) -> None:
    import apcy.versioned as versioned

    profile_root = tmp_path / "profiles"
    (profile_root / "calculus-ab").mkdir(parents=True)
    profile = json.loads((ROOT / "profiles/calculus-ab/1.json").read_text())
    if scope is None:
        del profile["calculus_strand_scope"]
    else:
        profile["calculus_strand_scope"] = scope
    write_json(profile_root / "calculus-ab/1.json", profile)
    monkeypatch.setattr(versioned, "ROOT", tmp_path)
    plan = json.loads((ROOT / "exams/fixtures/fx-ab-score/plan.json").read_text())
    assert "profile.invalid" in {error[0] for error in validate_plan(plan)}


def test_fx_bc_frq_written_parts_compile_without_keys(tmp_path: Path) -> None:
    """#360: six handwritten prompts in lettered parts. The manifest names each item's part
    letters, the question assets carry each part's stem, and no worked answer or rubric line
    reaches a student asset."""
    form = ROOT / "exams/fixtures/fx-bc-frq"
    out = tmp_path / "compiled"
    compile_plan(form, out)
    assert files(out) == files(ROOT / "app/e2e/fixtures/plans/fx-bc-frq")
    manifest = read_script(out / "plan.js")["payload"]
    summaries = [item for module in manifest["plan"]["modules"] for item in module["items"]]
    assert [item.get("parts") for item in summaries] == [
        ["a", "b", "c", "d"], ["a", "b", "c"], ["a", "b", "c"], ["a", "b", "c"],
        ["a", "b", "c", "d"], ["a", "b", "c"],
    ]
    for module in ("frq-a", "frq-b"):
        questions = read_script(out / f"questions/{module}.js")["payload"]
        for item in questions["items"]:
            assert item["kind"] == "paper"
            assert [part["part"] for part in item["parts"]] == list("abcd"[: len(item["parts"])])
            assert all(part["stem"] for part in item["parts"])
        student = (out / "plan.js").read_text() + (out / f"questions/{module}.js").read_text()
        for words in (
            "Worked answer", "Rubric point", "rationale", "criteria", "skill_groups", "feedback",
            "both endpoint rates contribute", "right endpoints for a rectangle sum",
        ):
            assert words not in student
        answers = read_script(out / f"answers/{module}.js")["payload"]
        for item in questions["items"]:
            criteria = answers["items"][item["id"]]["scoring"]["criteria"]
            assert [c["id"] for c in criteria] == [f"{part['part']}1" for part in item["parts"]]


@pytest.mark.parametrize(
    ("fields", "value", "code"),
    [
        (["version"], 2, "schema.invalid"),
        (["parts", 0, "unit"], 11, "schema.invalid"),
        (["parts", 0, "part"], "b", "rubric.feedback-parts"),
        (["parts", 0, "skill_groups"], ["1.A-1.B"], "schema.invalid"),
        (["parts", 0, "skill_groups"], ["4.A-4.E"], "rubric.feedback-skills"),
        (["parts", 0, "criteria", 0, "id"], "b1", "rubric.feedback-criteria"),
        (["parts", 0, "criteria", 0, "examples"], {"earning": {}}, "schema.invalid"),
        (["parts", 0, "criteria", 0, "examples", "earning", "response"], " \ufeff",
         "rubric.feedback-examples"),
        (["parts", 0, "criteria", 0, "examples", "earning", "verdict"], "Not earned: wrong label.",
         "rubric.feedback-verdict"),
        (["parts", 0, "criteria", 0, "examples", "not_earning", "response"], r"\(x",
         "math.delimiter"),
        (["parts", 0, "criteria", 0, "examples", "earning", "verdict"], r"Earned: \(\frac{2}\)",
         "math.syntax"),
    ],
)
def test_compile_and_validate_refuse_invalid_written_feedback(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], fields: list, value: object, code: str
) -> None:
    source = tmp_path / "source"
    shutil.copytree(ROOT / "exams/fixtures/fx-bc-frq", source)
    path = source / "keys/frq-a.json"
    answers = json.loads(path.read_text())
    feedback = answers["fx-bc-frq-frq-a-q01"]["scoring"]["feedback"]
    for field in fields[:-1]:
        feedback = feedback[field]
    feedback[fields[-1]] = value
    write_json(path, answers)
    output = tmp_path / "compiled"
    message = rf"{code} keys\.frq-a/fx-bc-frq-frq-a-q01/scoring/feedback"
    with pytest.raises(ValueError, match=message):
        compile_plan(source, output)
    assert not output.exists()
    assert validate_main([str(source)]) == 1
    assert re.search(message, capsys.readouterr().err)


def test_ab_written_feedback_units_must_be_in_scope(tmp_path: Path) -> None:
    source = tmp_path / "source"
    shutil.copytree(ROOT / "exams/fixtures/fx-bc-frq", source)
    plan = json.loads((source / "plan.json").read_text())
    plan.update(program="calculus-ab", profile="calculus-ab/1")
    for module in plan["modules"]:
        for item in module["items"]:
            item["strand"] = "u1-squeeze"
    write_json(source / "plan.json", plan)
    compile_plan(source, tmp_path / "valid")
    key = source / "keys/frq-a.json"
    answers = json.loads(key.read_text())
    answers["fx-bc-frq-frq-a-q01"]["scoring"]["feedback"]["parts"][0]["unit"] = 10
    write_json(key, answers)
    with pytest.raises(ValueError, match="profile.unit"):
        compile_plan(source, tmp_path / "invalid")
    assert validate_main([str(source)]) == 1


def test_validate_accepts_a_plan_directory_and_plan_json(
    capsys: pytest.CaptureFixture[str],
) -> None:
    source = ROOT / "exams/fixtures/fx-bc-frq"
    assert validate_main([str(source), str(source / "plan.json")]) == 0
    assert "ok (2 target(s))" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("path", "value", "where"),
    [
        (["modules", 0, "items", 0, "kind"], "typed", "$/modules/0/items/0/parts"),
        (["modules", 0, "items", 0, "parts", 2, "part"], "d", "$/modules/0/items/0/parts/2/part"),
    ],
)
def test_written_parts_belong_to_paper_items_in_letter_order(
    path: list, value: str, where: str
) -> None:
    plan = json.loads((ROOT / "exams/fixtures/fx-bc-frq/plan.json").read_text())
    container = plan
    for member in path[:-1]:
        container = container[member]
    container[path[-1]] = value
    assert ("item.parts", where) in {(code, at) for code, at, _ in validate_plan(plan)}


def test_handwritten_numbers_are_unique_within_a_module_only(tmp_path: Path) -> None:
    """#360: "Question N (x)" heads a response booklet page, so two handwritten questions of one
    module cannot share N. Each module has its own booklet, so modules may repeat numbers."""
    form = ROOT / "exams/fixtures/fx-bc-frq"
    plan = json.loads((form / "plan.json").read_text())
    plan["modules"][0]["items"][1]["number"] = 1
    found = {(code, at) for code, at, _ in validate_plan(plan)}
    assert ("item.number", "$/modules/0/items/1/number") in found
    source = tmp_path / "repeated"
    shutil.copytree(form, source)
    write_json(source / "plan.json", plan)
    with pytest.raises(ValueError, match="item.number"):
        compile_plan(source, tmp_path / "refused")
    assert not (tmp_path / "refused").exists()

    across = json.loads((form / "plan.json").read_text())
    across["modules"][1]["items"][0]["number"] = 1
    assert validate_plan(across) == []
    source = tmp_path / "across"
    shutil.copytree(form, source)
    write_json(source / "plan.json", across)
    compile_plan(source, tmp_path / "compiled")


def test_written_part_stems_are_checked_for_math_and_diagrams() -> None:
    plan = json.loads((ROOT / "exams/fixtures/fx-bc-frq/plan.json").read_text())
    part = plan["modules"][1]["items"][0]["parts"][1]
    part["stem"] = [
        {"type": "paragraph", "text": "Find \\(\\frac{1}\\)."},
        {"type": "diagram", "alt": "Two steps", "data": {
            "nodes": [{"id": "a", "label": "A"}, {"id": "a", "label": "B"}],
            "edges": [{"from": "a", "to": "z"}],
        }},
    ]
    codes = {(code, at) for code, at, _ in validate_plan(plan)}
    stem = "$/modules/1/items/0/parts/1/stem"
    assert any(code == "math.syntax" and at.startswith(stem) for code, at in codes)
    assert any(code == "diagram.duplicate-node" and at.startswith(stem) for code, at in codes)
    assert any(code == "diagram.unknown-node" and at.startswith(stem) for code, at in codes)


def _plan_with_independent_errors() -> dict:
    plan = json.loads((BRANCH / "plan.json").read_text())
    plan["title"] += "\ud800"
    item = plan["modules"][0]["items"][0]
    item["subject"] = "cyber\ud800"
    item["options"].pop()
    plan["slots"][1]["rule"]["threshold"] = 99
    return plan


@pytest.mark.parametrize("malformed_program", [False, True])
def test_validate_plan_collects_independent_errors(malformed_program: bool) -> None:
    plan = _plan_with_independent_errors()
    title_path = "$/title"
    if malformed_program:
        plan["title"] = "Synthetic plan"
        plan["program"] += "\ud800"
        title_path = "$/program"
    assert [(code, path) for code, path, _ in validate_plan(plan)] == [
        ("profile.option-count", "$/modules/0/items/0/options"),
        ("route.threshold", "$/slots/1/rule/threshold"),
        ("unicode.invalid", "$/modules/0/items/0/subject"),
        ("unicode.invalid", title_path),
    ]


def test_compile_collects_errors_across_plan_and_answers(tmp_path: Path) -> None:
    source = tmp_path / "source"
    shutil.copytree(BRANCH, source)
    (source / "plan.json").write_text(json.dumps(_plan_with_independent_errors()))
    path = source / "keys/r1.json"
    answers = json.loads(path.read_text())
    answers["fx-branch-r1-q01"]["rationale"] = "\ud800"
    answers["fx-branch-r1-q02"]["key"] = "Z"
    path.write_text(json.dumps(answers))
    output = tmp_path / "output"
    result = _compile_cli(source, output)
    assert result.returncode == 1
    assert [line.split(": ", 1)[0] for line in result.stdout.splitlines()] == [
        "keys.mismatch keys.r1/fx-branch-r1-q02/key",
        "profile.option-count $/modules/0/items/0/options",
        "route.threshold $/slots/1/rule/threshold",
        "unicode.invalid $/modules/0/items/0/subject",
        "unicode.invalid $/title",
        "unicode.invalid keys.r1/fx-branch-r1-q01/rationale",
    ]
    assert not result.stderr
    assert not output.exists()


@pytest.mark.parametrize("symlink", [False, True], ids=["fifo", "symlink-to-fifo"])
def test_output_replacement_refuses_nonregular_manifest(tmp_path: Path, symlink: bool) -> None:
    output = tmp_path / "output"
    compile_plan(BRANCH, output)
    manifest = output / "plan.js"
    manifest.unlink()
    fifo = tmp_path / "fifo" if symlink else manifest
    os.mkfifo(fifo)
    if symlink:
        manifest.symlink_to(fifo)

    result = _compile_cli(BRANCH, output)
    assert result.returncode == 1
    assert "outside a prior compiled package" in result.stdout
    assert stat.S_ISFIFO(fifo.lstat().st_mode)
    assert manifest.is_symlink() == symlink


def _compile_cli(source: Path, output: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            sys.executable,
            "-c",
            "from apcy.cli import main; main()",
            "compile-plan",
            str(source),
            "-o",
            str(output),
        ],
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )


def test_compile_checks_readable_documents_after_load_failures(tmp_path: Path) -> None:
    source = tmp_path / "source"
    shutil.copytree(BRANCH, source)
    plan = json.loads((source / "plan.json").read_text())
    plan["profile"] = "missing-profile/1"
    plan["slots"][1]["rule"]["threshold"] = 99
    plan["modules"].extend([plan["modules"][0], plan["modules"][0]])
    write_json(source / "plan.json", plan)

    (source / "keys/r1.json").write_text('{"duplicate": 1, "duplicate": 2}')
    keys_path = source / "keys/m1.json"
    answers = json.loads(keys_path.read_text())
    answers["unknown"] = {"key": "A"}
    answers["fx-branch-m1-q01"]["key"] = "!"
    answers["fx-branch-m1-q02"]["scoring"] = {
        "points": 1,
        "criteria": [
            {"id": "same", "text": "First", "points": 1},
            {"id": "same", "text": "Second", "points": 1},
        ],
    }
    write_json(keys_path, answers)

    result = _compile_cli(source, tmp_path / "output")
    assert result.returncode == 1
    assert not result.stderr
    for diagnostic in (
        "document.invalid keys.r1",
        "keys.mismatch keys.m1/unknown",
        "keys.mismatch keys.m1/fx-branch-m1-q01/key",
        "module.duplicate-id $/modules/6/id",
        "module.duplicate-id $/modules/7/id",
        "profile.invalid $/profile",
        "route.threshold $/slots/1/rule/threshold",
        "rubric.duplicate-criterion keys.m1/fx-branch-m1-q02/scoring/criteria/1/id",
    ):
        assert diagnostic in result.stdout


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


def test_sat_manifest_marks_each_item_with_a_passage(tmp_path: Path) -> None:
    """Restore checks passage highlights (ADR 0007) against the manifest, so it marks a passage
    item; the passage blocks themselves stay in the question asset (#373)."""
    output = tmp_path / "compiled"
    compile_plan(ROOT / "exams/fixtures/fx-sat-routing", output)
    manifest = read_script(output / "plan.js")["payload"]
    for module in manifest["plan"]["modules"]:
        questions = read_script(output / f"questions/{module['id']}.js")["payload"]["items"]
        for summary, question in zip(module["items"], questions, strict=True):
            assert summary.get("passage") is (True if "passage" in question else None)
            if "passage" in question:
                assert question["passage"]
    marked = {}
    for module in manifest["plan"]["modules"]:
        marked[module["id"]] = sum("passage" in item for item in module["items"])
    expected = {"r1": 27, "r2-lower": 27, "r2-upper": 27, "m1": 0, "m2-lower": 0, "m2-upper": 0}
    assert marked == expected


def test_compiler_rejects_numeric_keys_that_are_not_exact_values(tmp_path: Path) -> None:
    """A numeric key holds exact values (#372): no white space, and a whole part that fits."""
    source = tmp_path / "sat"
    shutil.copytree(ROOT / "exams/fixtures/fx-sat-routing", source)
    keys_file = source / "keys" / "m1.json"
    keys = json.loads(keys_file.read_text())
    vectors = json.loads((ROOT / "tests/fixtures/plans/route-key-whitespace.json").read_text())
    rejected = [
        form
        for case in vectors
        for form in [case["character"], f"{case['character']}1/2", f"1/2{case['character']}"]
    ]
    rejected += ["", "5.", ".", "-", "1/0", "1.5/2", "1 1/2", "+1", "1,000", "50%", "$5", "\u0663"]
    rejected += ["100000", "-100000", "200000/2"]
    accepted = [".5", "0.5", "1/2", "2/4", "-12.34", "2/3", "4.37682", "99999.99", "-99999"]
    accepted += ["0", "007"]
    for forms, valid in [([form], False) for form in rejected] + [(accepted, True)]:
        keys["fx-sat-routing-m1-q01"]["key"] = forms
        write_json(keys_file, keys)
        if valid:
            compile_plan(source, tmp_path / "compiled")
        else:
            with pytest.raises(ValueError, match="keys.mismatch"):
                compile_plan(source, tmp_path / "compiled")


def test_numeric_key_values_are_exact() -> None:
    assert numeric_key_value("2/4") == Fraction(1, 2)
    assert numeric_key_value(".5") == numeric_key_value("0.50") == Fraction(1, 2)
    assert numeric_key_value("-12.34") == Fraction(-1234, 100)
    assert numeric_key_value("4.37682") == Fraction(437682, 100000)
    assert numeric_key_value("1" + "0" * 5000) == 10**5000
    assert numeric_key_value("1/" + "0" * 5000) is None
    assert not enterable_numeric_key("1" + "0" * 5000)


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


def test_sat_compiler_collects_route_and_listed_key_diagnostics(tmp_path: Path) -> None:
    source = tmp_path / "sat"
    shutil.copytree(ROOT / "exams/fixtures/fx-sat-routing", source)
    plan_file = source / "plan.json"
    plan = json.loads(plan_file.read_text())
    index, route = next(
        (i, slot) for i, slot in enumerate(plan["slots"]) if slot.get("source") == "r1"
    )
    route["rule"]["kind"] += "\ud800"
    route["rule"]["threshold"] -= 1
    plan_file.write_text(json.dumps(plan))

    keys_file = source / "keys/m1.json"
    keys = json.loads(keys_file.read_text())
    keys["fx-sat-routing-m1-q01"]["key"] = ["\ud800\u00a0", "1/2\u00a0", "\ufeff.5"]
    keys_file.write_text(json.dumps(keys))

    assert [(code, path) for code, path, _ in validate_plan(plan)] == [
        ("unicode.invalid", f"$/slots/{index}/rule/kind"),
    ]
    result = _compile_cli(source, tmp_path / "compiled")
    assert result.returncode == 1
    assert [line.split(": ", 1)[0] for line in result.stdout.splitlines()] == [
        "keys.mismatch keys.m1/fx-sat-routing-m1-q01/key/1",
        "keys.mismatch keys.m1/fx-sat-routing-m1-q01/key/2",
        f"route.profile $/slots/{index}/rule/threshold",
        f"unicode.invalid $/slots/{index}/rule/kind",
        "unicode.invalid keys.m1/fx-sat-routing-m1-q01/key/0",
    ]
    assert not result.stderr
    assert not (tmp_path / "compiled").exists()


@pytest.fixture
def sat_profile_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    source = ROOT / "exams/fixtures/fx-sat-routing"
    profile_id = json.loads((source / "plan.json").read_text())["profile"]
    relative = (Path("profiles") / profile_id).with_suffix(".json")
    target = tmp_path / relative
    target.parent.mkdir(parents=True)
    shutil.copyfile(ROOT / relative, target)
    monkeypatch.setattr("apcy.versioned.ROOT", tmp_path)
    return target


def test_sat_compiler_normalizes_integer_valued_profile_numbers(
    tmp_path: Path, sat_profile_file: Path
) -> None:
    source = ROOT / "exams/fixtures/fx-sat-routing"
    expected = compile_plan(source, tmp_path / "baseline")
    profile = json.loads(sat_profile_file.read_text())
    profile["option_count"] = float(profile["option_count"])
    write_json(sat_profile_file, profile)

    output = tmp_path / "compiled"
    assert compile_plan(source, output) == expected
    assert files(output) == files(tmp_path / "baseline")


def test_sat_scorable_count_with_malformed_pretest_kind(tmp_path: Path) -> None:
    source = tmp_path / "sat"
    shutil.copytree(ROOT / "exams/fixtures/fx-sat-routing", source)
    plan_file = source / "plan.json"
    plan = json.loads(plan_file.read_text())
    index, module = next((i, m) for i, m in enumerate(plan["modules"]) if m["id"] == "r1")
    module["items"][0]["pretest"] = True
    pretest = module["items"][26]
    assert pretest["pretest"] is True
    pretest["kind"] += "\ud800"
    plan_file.write_text(json.dumps(plan))

    keys_file = source / "keys/r1.json"
    keys = json.loads(keys_file.read_text())
    del keys[module["items"][0]["id"]]
    write_json(keys_file, keys)

    assert [(code, path) for code, path, _ in validate_plan(plan)] == [
        ("route.scorable", "$/slots/1/source"),
        ("unicode.invalid", f"$/modules/{index}/items/26/kind"),
    ]
    output = tmp_path / "compiled"
    with pytest.raises(ValueError) as error:
        compile_plan(source, output)
    assert str(error.value).count("\n") == 1
    assert "route.scorable $/slots/1/source" in str(error.value)
    assert f"unicode.invalid $/modules/{index}/items/26/kind" in str(error.value)
    assert not output.exists()


def test_sat_compiler_collects_diagnostics_with_malformed_profile_subject(
    tmp_path: Path, sat_profile_file: Path
) -> None:
    source = tmp_path / "sat"
    shutil.copytree(ROOT / "exams/fixtures/fx-sat-routing", source)
    plan_file = source / "plan.json"
    plan = json.loads(plan_file.read_text())
    plan["slots"][1]["rule"]["threshold"] = 14
    plan["modules"][0]["items"][0]["options"].pop()
    write_json(plan_file, plan)

    keys_file = source / "keys/r1.json"
    keys = json.loads(keys_file.read_text())
    keys["fx-sat-routing-r1-q02"]["key"] = "Z"
    write_json(keys_file, keys)

    profile = json.loads(sat_profile_file.read_text())
    subject_index = len(profile["subjects"])
    profile["subjects"].append("bad\ud800")
    sat_profile_file.write_text(json.dumps(profile))

    assert [(code, path) for code, path, _ in validate_plan(plan)] == [
        ("profile.option-count", "$/modules/0/items/0/options"),
        ("unicode.invalid", f"profile/subjects/{subject_index}"),
    ]
    output = tmp_path / "compiled"
    with pytest.raises(ValueError) as error:
        compile_plan(source, output)
    assert [line.split(": ", 1)[0] for line in str(error.value).splitlines()] == [
        "keys.mismatch keys.r1/fx-sat-routing-r1-q02/key",
        "profile.option-count $/modules/0/items/0/options",
        "route.profile $/slots/1/rule/threshold",
        f"unicode.invalid profile/subjects/{subject_index}",
    ]
    assert not output.exists()


def test_sat_items_carry_domain_skill_and_passage_into_the_package(tmp_path: Path) -> None:
    source = ROOT / "exams/fixtures/fx-sat-routing"
    output = tmp_path / "compiled"
    compile_plan(source, output)
    manifest = read_script(output / "plan.js")["payload"]
    summaries = {module["id"]: module["items"] for module in manifest["plan"]["modules"]}
    assert summaries["r1"][0] == {
        "id": "fx-sat-routing-r1-q01",
        "kind": "choice",
        "subject": "reading-writing",
        "domain": "RW-C",
        "skill": "RW-C-01",
        "passage": True,
    }
    # One Math item names only its domain and another names neither: both stay valid.
    assert summaries["m2-lower"][19]["domain"] == "M-GT"
    assert "skill" not in summaries["m2-lower"][19]
    assert {"domain", "skill"}.isdisjoint(summaries["m2-upper"][19])
    item = read_script(output / "questions/r1.js")["payload"]["items"][0]
    assert item["passage"][0] == {"type": "paragraph", "text": "Synthetic passage r1, item 1."}
    assert "passage" not in read_script(output / "questions/m1.js")["payload"]["items"][0]
    profile = manifest["profile"]
    domains = ["RW-I", "RW-C", "RW-E", "RW-S", "M-A", "M-AM", "M-PDA", "M-GT"]
    assert [domain["id"] for domain in profile["domains"]] == domains
    assert sum(len(domain["skills"]) for domain in profile["domains"]) == 30


def test_sat_compiler_rejects_unknown_domains_and_skills_outside_their_domain(
    tmp_path: Path,
) -> None:
    source = tmp_path / "sat"
    shutil.copytree(ROOT / "exams/fixtures/fx-sat-routing", source)
    plan_file = source / "plan.json"
    plan = json.loads(plan_file.read_text())
    items = plan["modules"][0]["items"]
    items[0]["domain"] = "RW-X"
    items[1]["skill"] = "M-A-01"
    del items[2]["domain"]
    write_json(plan_file, plan)
    assert [(code, path) for code, path, _ in validate_plan(plan)] == [
        ("profile.domain", "$/modules/0/items/0/domain"),
        ("profile.skill", "$/modules/0/items/1/skill"),
        ("profile.skill", "$/modules/0/items/2/skill"),
    ]
    output = tmp_path / "compiled"
    with pytest.raises(ValueError, match="profile.skill"):
        compile_plan(source, output)
    assert not output.exists()


@pytest.mark.parametrize(
    "edit,path",
    [
        (lambda domains: domains[1].update(id="RW-I"), "profile/domains/1/id"),
        (
            lambda domains: domains[4]["skills"].append(dict(domains[0]["skills"][0])),
            "profile/domains/4/skills/5/id",
        ),
    ],
    ids=["domain", "skill"],
)
def test_sat_profile_category_ids_are_unique(
    tmp_path: Path, sat_profile_file: Path, edit, path: str
) -> None:
    profile = json.loads(sat_profile_file.read_text())
    edit(profile["domains"])
    write_json(sat_profile_file, profile)
    plan = json.loads((ROOT / "exams/fixtures/fx-sat-routing/plan.json").read_text())
    assert ("profile.invalid", path) in {(code, where) for code, where, _ in validate_plan(plan)}
    with pytest.raises(ValueError, match="profile.invalid"):
        compile_plan(ROOT / "exams/fixtures/fx-sat-routing", tmp_path / "compiled")


def test_playwright_plan_fixtures_match_compiler_bytes(tmp_path: Path) -> None:
    fixtures = ROOT / "app/e2e/fixtures/plans"
    sources = sorted((ROOT / "exams/fixtures").glob("*/plan.json"))
    assert {source.parent.name for source in sources} == {
        path.name for path in fixtures.iterdir() if path.is_dir()
    }
    for source in sources:
        form = source.parent.name
        output = tmp_path / form
        result = _compile_cli(source.parent, output)
        assert result.returncode == 0, result.stdout + result.stderr
        expected, actual = files(fixtures / form), files(output)
        assert actual.keys() == expected.keys(), form
        for name, contents in expected.items():
            assert actual[name] == contents, f"{form}/{name}: fixture differs from compile-plan"
