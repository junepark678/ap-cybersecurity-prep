"""Packs: the drills, the ADR shape, stable bytes and withdrawn questions."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import pytest
from apcy.trainer import cli, templates
from apcy.trainer.compile import build, compile_packs, payload, pool
from apcy.trainer.load import load
from apcy.yamlio import load_yaml
from conftest import ROOT, Tree, make_item

SKILL = "sat-m-a-01"


def digests(directory: Path) -> dict[str, str]:
    return {
        path.relative_to(directory).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(directory.rglob("*"))
        if path.is_file()
    }


def test_the_whole_bank_is_compiled_by_a_gate() -> None:
    gates = (ROOT / "registry/gates.txt").read_text(encoding="utf-8").splitlines()
    assert "uv run apcy trainer compile -o build/trainer" in gates
    # The gate holds the programs a release ships to what its build asks of them.
    listed = (ROOT / "app/scripts/trainer-packs.mjs").read_text(encoding="utf-8")
    programs = re.findall(r"'([a-z-]+)'", re.search(r"RELEASE_PROGRAMS = \[(.*)\]", listed)[1])
    paths = " ".join(f"trainer/content/{program}" for program in programs)
    assert f"uv run apcy trainer coverage --require-release {paths}" in gates


def test_the_drills_compile_with_stable_ids_and_identical_bytes(tmp_path: Path) -> None:
    before = digests(ROOT / "study/drills")
    # The drills are Cybersecurity's. The gate above compiles the other programs.
    for name in ("first", "second"):
        assert compile_packs(ROOT, tmp_path / name, programs=("cy",)).problems == []
    assert digests(ROOT / "study/drills") == before
    assert digests(tmp_path / "first") == digests(tmp_path / "second")

    items = {
        item["id"]: item
        for path in (tmp_path / "first/packs").glob("cy-*.js")
        for item in payload(path.read_bytes())["items"]
        if item["origin"]["kind"] == "drill" and item["origin"]["from"].startswith("drill-")
    }
    drills = sorted((ROOT / "study/drills").glob("unit-*/topic-*/items/q*.yaml"))
    assert len(drills) == 85
    expected = {
        f"cy-{path.parts[-3].removeprefix('topic-').replace('.', '-')}-d{int(path.stem[1:]):02d}"
        for path in drills
    }
    withdrawn = load_yaml(ROOT / "trainer/withdrawn.yaml")["withdrawn"]
    assert set(items) == expected - {row["id"] for row in withdrawn}
    first = items["cy-1-1-d01"]
    assert first["skill"] == "cy-1-1" and first["origin"]["from"] == "drill-1-1-q01"
    assert [option["id"] for option in first["answer"]["options"]] == list("abcd")
    assert all(option["feedback"] for option in first["answer"]["options"])


def test_packs_pools_voids_and_withdrawals(tree: Tree) -> None:
    tree.items(SKILL, [make_item(SKILL, number) for number in (1, 2, 3)])
    tree.finish(SKILL)
    (tree.root / "trainer/withdrawn.yaml").write_text(
        json.dumps(
            {
                "schema_version": 1,
                "withdrawn": [
                    {"id": f"{SKILL}-s08", "revs": "all", "reason": "unclear", "void": False},
                    {"id": f"{SKILL}-s09", "revs": [1], "reason": "wrong-key", "void": True},
                ],
            }
        )
    )
    output = tree.root / "dist"
    (output / "packs").mkdir(parents=True)
    (output / "packs/stale.js").write_text("old")
    assert compile_packs(tree.root, output).problems == []
    assert sorted(digests(output)) == ["index.js", f"packs/{SKILL}.js"]
    index = payload((output / "index.js").read_bytes())
    data = (output / f"packs/{SKILL}.js").read_bytes()
    assert index["packs"] == [
        {
            "id": SKILL,
            "program": "sat-math",
            "file": f"packs/{SKILL}.js",
            "hash": hashlib.sha256(data).hexdigest(),
            "skills": [SKILL],
        }
    ]
    assert (
        index["content_version"]
        == hashlib.sha256(index["packs"][0]["hash"].encode()).hexdigest()[:16]
    )
    assert index["pools"][SKILL][0] == {"id": f"{SKILL}-s01", "rev": 1, "d": "m", "s": 60}
    assert index["voids"] == [{"id": f"{SKILL}-s09", "revs": [1]}]
    assert len(index["skills"]) == 128
    assert [item["skill"] for item in payload(data)["items"]] == [SKILL] * 3
    assert data.startswith(f'(function(r){{r["trainer/pack/{SKILL}"]='.encode())


def test_nothing_is_written_when_the_check_fails(tree: Tree) -> None:
    tree.items(SKILL, [make_item(SKILL)])
    assert compile_packs(tree.root, tree.root / "dist").problems
    assert not (tree.root / "dist").exists()


def variant(number: int, level: str = "medium") -> dict:
    return {
        "id": f"{SKILL}-t1{level[0]}-{number:03d}",
        "rev": 1,
        "difficulty": level,
        "est_seconds": 60,
    }


def test_template_variants_share_a_pool_entry_unless_one_is_missing() -> None:
    whole = pool([variant(n) for n in (1, 2, 3)])
    assert whole == [{"id": f"{SKILL}-t1m", "rev": 1, "d": "m", "s": 60, "n": 3}]
    holed = pool([variant(n) for n in (1, 3)])
    assert [entry["id"] for entry in holed] == [f"{SKILL}-t1m-001", f"{SKILL}-t1m-003"]


def test_another_source_tree_compiles_on_the_schemas_alone(tree: Tree, tmp_path: Path) -> None:
    source = tmp_path / "fixture"
    directory = source / "content/sat-math" / SKILL
    directory.mkdir(parents=True)
    item = {**make_item(SKILL), "id": "x-sample-001"}
    document = {"schema_version": 1, "skill": SKILL, "items": [item]}
    (directory / "items.yaml").write_text(json.dumps(document), encoding="utf-8")
    assert compile_packs(tree.root, tmp_path / "dist", source).problems == []

    item["passage"] = [{"type": "figure", "src": "figures/none.svg", "alt": "A line."}]
    (directory / "items.yaml").write_text(json.dumps(document), encoding="utf-8")
    problems = compile_packs(tree.root, tmp_path / "bad", source).problems
    assert any("'long_description' is a required property" in line for line in problems)
    item["passage"][0] |= {"sha256": "0" * 64, "long_description": "A line rises."}
    (directory / "items.yaml").write_text(json.dumps(document), encoding="utf-8")
    problems = compile_packs(tree.root, tmp_path / "bad", source).problems
    assert any("none.svg: cannot read this figure" in line for line in problems)
    assert not (tmp_path / "bad").exists()


def test_compile_can_be_limited_to_programs(tree: Tree, monkeypatch: pytest.MonkeyPatch) -> None:
    tree.items(SKILL, [make_item(SKILL)])
    tree.finish(SKILL)
    tree.items("cy-1-1", [make_item("cy-1-1")])  # still being written: no lock and no solve
    assert compile_packs(tree.root, tree.root / "all").problems
    monkeypatch.chdir(tree.root)
    assert cli.main(["compile", "--program", "sat-math", "-o", "dist"]) == 0
    index = payload((tree.root / "dist/index.js").read_bytes())
    assert [pack["id"] for pack in index["packs"]] == [SKILL]
    assert {skill["program"] for skill in index["skills"]} == {"sat-math"}
    assert cli.main(["compile", "--program", "sat-math", "--program", "cy", "-o", "both"]) == 1


def test_a_withdrawn_variant_is_in_no_pack_or_pool(
    tree: Tree, monkeypatch: pytest.MonkeyPatch
) -> None:
    def variants(skill: str, only: object = None) -> list[dict]:
        return [variant(number) for number in (1, 2, 3) if skill == SKILL]

    monkeypatch.setattr(templates, "variants", variants)
    row = {"id": f"{SKILL}-t1m-002", "revs": "all", "reason": "mock", "void": False}
    (tree.root / "trainer/withdrawn.yaml").write_text(json.dumps({"withdrawn": [row]}))
    bank, report = load(tree.root)
    assert report.problems == []
    files = build(bank)
    kept = [f"{SKILL}-t1m-001", f"{SKILL}-t1m-003"]
    assert [item["id"] for item in payload(files[f"packs/{SKILL}.js"])["items"]] == kept
    index = payload(files["index.js"])
    assert [entry["id"] for entry in index["pools"][SKILL]] == kept
    assert index["voids"] == []
