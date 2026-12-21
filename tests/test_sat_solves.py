"""Room-clean blind-solve tooling tests. Signed returns in these tests are fixtures only."""

from __future__ import annotations

import json
import shutil
import xml.etree.ElementTree as ET
from dataclasses import replace
from pathlib import Path

import pytest
from apcy import sat_solves as S
from apcy.blueprint import validator
from apcy.sat_cli import sat_main
from apcy.sat_reference import markdown as math_reference
from apcy.yamlio import load_yaml

SOL = "gpt-6-2-sol"
ASTRA = "gpt-6-3-astra"


@pytest.fixture(scope="module")
def math() -> S.SolveModule:
    return S.SolveModule.load("sat-1", "m1")


@pytest.fixture(scope="module")
def reading() -> S.SolveModule:
    return S.SolveModule.load("sat-1", "r1")


@pytest.mark.parametrize(
    ("module", "count"),
    [
        ("r1", 27),
        ("r2-lower", 27),
        ("r2-upper", 27),
        ("m1", 22),
        ("m2-lower", 22),
        ("m2-upper", 22),
    ],
)
def test_packet_exposes_only_student_material(module: str, count: int, tmp_path: Path):
    source = S.SolveModule.load("sat-1", module)
    output = S.packet(source, ASTRA, tmp_path / "packet")
    questions = (output / "questions.md").read_text()
    table = load_yaml(output / "answers.yaml")
    manifest = json.loads((output / "manifest.json").read_bytes())
    assert questions.count("## Question ") == len(table["answers"]) == count
    assert table.keys() == {"schema_version", "packet_sha256", "signature", "answers"}
    assert table["signature"] == {"model": None, "blind": None}
    assert [r["number"] for r in table["answers"]] == list(range(1, count + 1))
    assert all(
        {k: v for k, v in row.items() if k != "number"} == dict.fromkeys(S.ANSWER_FIELDS)
        for row in table["answers"]
    )
    assert manifest["packet_sha256"] == table["packet_sha256"]
    assert manifest["files"] == {
        path.relative_to(output).as_posix(): S.digest(path.read_bytes())
        for path in output.rglob("*")
        if path.is_file() and path.name != "manifest.json"
    }
    assert manifest["files"]["solver-instructions.md"] == S.digest(
        (output / "solver-instructions.md").read_bytes()
    )
    instructions = (output / "solver-instructions.md").read_text()
    for required in (
        "packet_sha256",
        "elapsed_seconds",
        "measured",
        "estimated",
        "easy",
        "medium",
        "hard",
        "7200",
        "ambiguity",
        "accessibility",
        "signature.blind: true",
    ):
        assert required in instructions
    assert "module, student, author, key" in instructions
    for path in manifest["files"]:
        data = (output / path).read_text()
        for private in (
            "sat-1-",
            "pretest",
            "r2-lower",
            "r2-upper",
            "m2-lower",
            "m2-upper",
            "data-expr",
            "data-value",
            "item_hash",
            "planned_key",
        ):
            assert private not in data
    for q in source.questions:
        item = q.item
        if "figure" in item:
            number = q.slot["number"]
            assert f"![{item['figure']['alt']}](figures/q{number:02d}.svg)" in questions
            assert item["figure"]["long_description"] in questions
            emitted = (output / f"figures/q{number:02d}.svg").read_bytes()
            assert emitted.startswith(b'<svg xmlns="http://www.w3.org/2000/svg"')
            assert b"ns0:svg" not in emitted
            root = ET.fromstring(emitted)
            source_root = ET.fromstring(S.read_figure(source.base, item["figure"]["svg"]))
            assert root.tag == source_root.tag
            assert [element.attrib for element in root.iter()] == [
                {k: v for k, v in element.attrib.items() if not k.startswith("data-")}
                for element in source_root.iter()
            ]
        for letter, option in item.get("options", {}).items():
            assert f"**{letter}.** {option}" in questions
    if module.startswith("m"):
        assert "offline scientific or graphing" in questions
        assert "Numeric response." in questions
        assert (output / "reference.md").read_text() == math_reference()
    else:
        assert "Calculator unavailable." in questions
        assert not (output / "reference.md").exists()
    if module == "r1":
        assert "Text 1\n\n" in questions and "Text 2\n\n" in questions
        assert "| --- |" in questions and "Table with the columns" in questions
        assert "• " in questions


def _signed_table(source: S.SolveModule, model: str, tmp_path: Path) -> dict:
    folder = S.packet(source, model, tmp_path / f"packet-{model}")
    table = load_yaml(folder / "answers.yaml")
    table["signature"] = {"model": model, "blind": True}
    for row, q in zip(table["answers"], source.questions, strict=True):
        row.update(
            answer="A" if q.slot["format"] == "choice-4" else "8",
            reasoning=f"Synthetic explanation from {model} for a tooling test.",
            elapsed_seconds=32,
            time_kind="estimated",
            blind_band="medium",
            issues=[],
        )
    if source.module["id"] == "m1":
        table["answers"][5]["answer"] = "8/1" if model == ASTRA else "8.0"
        table["answers"][5]["issues"] = [{"kind": "scope", "detail": "Synthetic issue flag."}]
    return table


def _seal_fixture(source: S.SolveModule, model: str, tmp_path: Path) -> Path:
    table = _signed_table(source, model, tmp_path)
    path = tmp_path / f"answers-{model}.yaml"
    path.write_bytes(S.yaml_bytes(table))
    return S.seal(source, model, path, tmp_path / "store")


def test_round_trip_compares_and_projects_two_independent_solves(
    math: S.SolveModule, tmp_path: Path
):
    seals = [_seal_fixture(math, model, tmp_path) for model in (SOL, ASTRA)]
    for path in seals:
        assert (
            path.parent.joinpath("answers.yaml").read_bytes()
            == (
                tmp_path / f"answers-{json.loads(path.read_bytes())['solver']['model']}.yaml"
            ).read_bytes()
        )
    report = tmp_path / "comparison.json"
    imported = tmp_path / "draft-solves.json"
    for action, output in (("compare", report), ("import-solves", imported)):
        assert (
            sat_main(
                [
                    action,
                    math.form,
                    math.module["id"],
                    "--seals",
                    *map(str, seals),
                    "-o",
                    str(output),
                ]
            )
            == 0
        )
    comparison = json.loads(report.read_bytes())
    row = comparison["rows"][5]
    assert row["item"] == "sat-1-m1-q06"
    assert row["has_other_family"]
    assert [s["answer"] for s in row["solves"]] == ["8/1", "8.0"]
    assert all(s["agrees"] and s["time_kind"] == "estimated" and s["issues"] for s in row["solves"])
    assert any(not s["agrees"] for r in comparison["rows"] for s in r["solves"])
    payload = json.loads(imported.read_bytes())
    assert payload["comparison_sha256"] == S.sha256_hex(comparison)
    assert len(payload["rows"]) == len(math.questions)
    schema = validator("sat-review-drafts").evolve(
        schema=validator("sat-review-drafts").schema["$defs"]["solve"]
    )
    for row, compared in zip(payload["rows"], comparison["rows"], strict=True):
        assert row.keys() == {"item", "item_hash", "slot_hash", "time_kinds", "solves"}
        assert row["time_kinds"] == {"gpt-astra": "estimated", "gpt-sol": "estimated"}
        assert len(row["solves"]) == 2
        for solve, evidence in zip(row["solves"], compared["solves"], strict=True):
            schema.validate(solve)
            assert solve["item_hash"] == row["item_hash"]
            assert solve["sealed_sha256"] == evidence["sealed_sha256"]
            assert solve["agrees"] == evidence["agrees"]


def test_seal_rejects_signature_unbound_packet_and_incomplete_answers(
    math: S.SolveModule, reading: S.SolveModule, tmp_path: Path
):
    table = _signed_table(reading, ASTRA, tmp_path)
    answers = tmp_path / "answers.yaml"
    store = tmp_path / "store"
    answers.write_bytes(S.yaml_bytes(table))
    with pytest.raises(S.SolveError, match="mismatched packet hash"):
        S.seal(math, ASTRA, answers, store)
    table["signature"]["model"] = SOL
    answers.write_bytes(S.yaml_bytes(table))
    with pytest.raises(S.SolveError, match="must sign"):
        S.seal(reading, ASTRA, answers, store)
    table["signature"]["model"] = ASTRA
    removed = table["answers"].pop()
    answers.write_bytes(S.yaml_bytes(table))
    with pytest.raises(S.SolveError, match="missing answers"):
        S.seal(reading, ASTRA, answers, store)
    table["answers"].append({**removed, "number": 1})
    answers.write_bytes(S.yaml_bytes(table))
    with pytest.raises(S.SolveError, match="duplicate question number"):
        S.seal(reading, ASTRA, answers, store)
    assert not store.exists()


def test_seals_must_be_current_distinct_and_untampered(
    math: S.SolveModule, reading: S.SolveModule, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    first, second = [_seal_fixture(math, model, tmp_path) for model in (SOL, ASTRA)]

    def unexpected_grade(*_):
        pytest.fail("numeric grading ran before both seals verified")

    monkeypatch.setattr(S, "_grade_numeric", unexpected_grade)
    first_table = load_yaml(first.parent / "answers.yaml")
    second_table = load_yaml(second.parent / "answers.yaml")
    second_table["answers"] = list(reversed(first_table["answers"]))
    # Keep the second identity and packet binding, but duplicate all normalized answer records.
    duplicate_answers = tmp_path / "reordered-copy.yaml"
    duplicate_answers.write_bytes(S.yaml_bytes(second_table))
    duplicate_seal = S._seal_record(math, S._actor(ASTRA), duplicate_answers.read_bytes())
    duplicate_store = tmp_path / "reordered-seal"
    (duplicate_store / "gpt-astra").mkdir(parents=True)
    (duplicate_store / "gpt-astra" / "answers.yaml").write_bytes(duplicate_answers.read_bytes())
    (duplicate_store / "gpt-astra" / "seal.json").write_bytes(S._json_bytes(duplicate_seal))
    with pytest.raises(S.SolveError, match="duplicate normalized answer records"):
        S.compare(math, [first, duplicate_store / "gpt-astra" / "seal.json"])
    with pytest.raises(S.SolveError, match="two sealed"):
        S.compare(math, [first])
    with pytest.raises(S.SolveError, match="two distinct"):
        S.compare(math, [first, first])
    with pytest.raises(S.SolveError, match="stale or mismatched"):
        S.compare(reading, [first, second])
    answers = tmp_path / f"answers-{SOL}.yaml"
    with pytest.raises(S.SolveError, match="already exists"):
        S.seal(math, SOL, answers, tmp_path / "store")
    wrong_slot = replace(math.questions[0], slot_hash="0" * 64)
    changed = replace(math, questions=(wrong_slot, *math.questions[1:]))
    with pytest.raises(S.SolveError, match="stale or mismatched"):
        S.compare(changed, [first, second])
    second.with_name("answers.yaml").write_bytes(b"altered")
    with pytest.raises(S.SolveError, match="seal does not verify"):
        S.compare(math, [first, second])


def test_author_identity_and_outside_checkout_rules(reading: S.SolveModule, tmp_path: Path):
    author = replace(reading.questions[0], author=S._actor(ASTRA))
    edited = replace(reading, questions=(author, *reading.questions[1:]))
    with pytest.raises(S.SolveError, match="equals an author line"):
        S.packet(edited, ASTRA, tmp_path / "author-packet")
    with pytest.raises(S.SolveError, match="approved GPT"):
        S.packet(reading, author.item["provenance"]["author"]["model"], tmp_path / "other-packet")
    with pytest.raises(S.SolveError, match="outside the checkout"):
        S.packet(reading, ASTRA, reading.repo / "should-not-exist")


def test_load_requires_a_complete_module_and_current_slot_rows(tmp_path: Path):
    items = tmp_path / "items"
    base = items / "sat-1"
    base.mkdir(parents=True)
    with pytest.raises(S.SolveError, match="incomplete module"):
        S.SolveModule.load("sat-1", "r1", items=items)
    reviews = tmp_path / "reviews"
    (reviews / "sat-1").mkdir(parents=True)
    ledger = load_yaml(S.B.REPO / "reviews/sat/sat-1/drafts.yaml")
    ledger["rows"][0]["slot_hash"] = "0" * 64
    (reviews / "sat-1/drafts.yaml").write_bytes(S.yaml_bytes(ledger))
    for record in (S.B.REPO / "items/sat/sat-1").glob("sat-1-r1-*.yaml"):
        shutil.copy(record, base)
    with pytest.raises(S.SolveError, match="stale drafts item hash, slot hash or format"):
        S.SolveModule.load("sat-1", "r1", items=items, reviews=reviews)


def test_spr_comparison_uses_the_app_rules(math: S.SolveModule):
    cases = [
        (".6666", ["2/3"]),
        ("0.667", ["2/3"]),
        (".666", ["2/3"]),
        ("-4.377", ["-4.37682"]),
        ("10", ["9.99996"]),
        ("4.37", ["4.37682"]),
        ("1/2", ["10", "0.5"]),
        ("00.67", ["2/3"]),
    ]
    assert S._grade_numeric(math, cases) == [True, True, False, True, True, False, True, False]
    for invalid in ("1/0", " 1", "+2", "0.6667", "1 1/2", "−4"):
        assert not S._valid_entry(invalid, "spr")
