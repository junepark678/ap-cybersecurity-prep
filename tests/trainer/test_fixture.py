"""The fxtrainer fixture, authored and compiled, holds what later Trainer issues build against."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from apcy.mathtex import check_math_text, check_tex
from apcy.schemas import schema_errors
from apcy.trainer.compile import compile_packs
from apcy.trainer.load import TEMPLATE_KEY
from apcy.yamlio import load_yaml

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "app/e2e/fixtures/trainer"
COMPILED = FIXTURE / "compiled"


def files(root: Path) -> dict[str, bytes]:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}


def registered(path: Path) -> Any:
    text = path.read_text(encoding="utf-8")
    body = text.split("=", 1)[1].rsplit(";})(self.APCY_DATA=self.APCY_DATA||{});", 1)[0]
    return json.loads(body)


def nodes(value: Any):
    """Every object inside a value."""
    if isinstance(value, dict):
        yield value
    for child in value.values() if isinstance(value, dict) else value:
        if isinstance(child, (dict, list)):
            yield from nodes(child)


def compiled() -> tuple[dict, list[dict], dict[str, dict]]:
    index = registered(COMPILED / "index.js")
    packs = [registered(COMPILED / pack["file"]) for pack in index["packs"]]
    items = [item for pack in packs for item in pack["items"]]
    sheets = {sheet["skill"]: sheet for pack in packs for sheet in pack["sheets"]}
    return index, items, sheets


def test_compiled_output_is_current(tmp_path: Path) -> None:
    assert compile_packs(ROOT, tmp_path, FIXTURE).problems == []
    assert files(tmp_path) == files(COMPILED), (
        "run `uv run apcy trainer compile --source app/e2e/fixtures/trainer "
        "-o app/e2e/fixtures/trainer/compiled`"
    )


def test_authored_and_compiled_files_match_their_schemas() -> None:
    for path in sorted(FIXTURE.glob("content/*/*/*.yaml")):
        assert schema_errors(f"trainer-{path.stem.removesuffix('s')}", load_yaml(path)) == [], path
    index, _, _ = compiled()
    assert schema_errors("trainer-index", index) == []
    for pack in index["packs"]:
        text = (COMPILED / pack["file"]).read_bytes()
        assert pack["hash"] == hashlib.sha256(text).hexdigest()
        assert schema_errors("trainer-pack", registered(COMPILED / pack["file"])) == []


def test_every_reference_resolves() -> None:
    index, items, sheets = compiled()
    by_id = {item["id"]: item for item in items}
    assert len(by_id) == len(items)
    pooled = {}
    for skill, entries in index["pools"].items():
        for entry in entries:
            ids = (
                [f"{entry['id']}-{n:03d}" for n in range(1, entry["n"] + 1)]
                if "n" in entry
                else [entry["id"]]
            )
            for ident in ids:
                item = by_id[ident]
                assert (skill, entry["rev"], entry["d"], entry["s"]) == (
                    item["skill"],
                    item["rev"],
                    item["difficulty"][0],
                    item["est_seconds"],
                )
                pooled[ident] = entry
    assert pooled.keys() == by_id.keys()
    for item in items:
        answer = item["answer"]
        traps = {trap["id"] for trap in sheets[item["skill"]]["traps"]}
        rows = answer.get("options", []) + answer.get("near", [])
        assert {row["trap"] for row in rows if row.get("trap")} <= traps, item["id"]
    known = {skill["id"] for skill in index["skills"]}
    for skill, sheet in sheets.items():
        assert set(sheet["see_also"]) <= known
        assert all(by_id[check]["skill"] == skill for check in sheet["checks"])
    figures = {
        node["src"]: node
        for node in nodes([items, list(sheets.values())])
        if node.get("type") == "figure"
    }
    assert {f"figures/{name}" for name in files(COMPILED / "figures")} == set(figures)
    for src, node in figures.items():
        if "sha256" in node:
            assert node["sha256"] == hashlib.sha256((COMPILED / src).read_bytes()).hexdigest()


def test_tex_stays_in_the_closed_subset_and_is_real() -> None:
    _, items, sheets = compiled()
    used = ""
    for node in nodes([items, list(sheets.values())]):
        if "tex" in node:
            assert check_tex(node["tex"]) is None, node["tex"]
            used += node["tex"]
        for value in node.values():
            if isinstance(value, str):
                assert check_math_text(value) is None, value
    assert all(command in used for command in ("\\frac", "\\sqrt", "\\int"))


def test_fixture_covers_what_later_issues_need() -> None:
    index, items, sheets = compiled()
    assert len(items) >= 60 and len({item["skill"] for item in items}) >= 12
    assert len({item["stem"][0].get("text", item["id"]) for item in items}) >= 40
    for program in ("cy", "bc", "sat-rw", "sat-math"):
        assert len([p for p in index["packs"] if p["program"] == program]) >= 2, program
    answers = [item["answer"] for item in items]
    assert {(item["answer"]["kind"], item["difficulty"]) for item in items} == {
        (kind, difficulty)
        for kind in ("choice", "numeric", "short")
        for difficulty in ("easy", "medium", "hard")
    }
    assert any(a.get("entry") == "sat" for a in answers)
    assert any(a.get("tolerance") for a in answers)
    assert any(a.get("unit") for a in answers)
    assert any(a.get("order") == "fixed" for a in answers)
    assert any(a.get("keyboard") == "decimal" for a in answers)
    assert {"case", "space"} <= {a.get("normalize") for a in answers}
    assert any(a.get("near") for a in answers)
    assert any(item["origin"]["kind"] == "drill" for item in items)
    assert any(item["check"]["kind"] == "machine" for item in items)
    assert any("n" in entry for entries in index["pools"].values() for entry in entries)
    assert any(sheet["see_also"] for sheet in sheets.values())
    assert {"table", "figure"} <= {node.get("type") for node in nodes(items)}
    assert "1.1.A" in {lo for item in items for lo in item["tags"]["lo"]}
    passages = [item for item in items if item["passage"]]
    assert passages and all(item["skill"].startswith("sat-rw-") for item in passages)
    texts = [[b.get("text", "") for b in item["passage"]] for item in passages]
    assert any(len(" ".join(parts).split()) >= 140 for parts in texts)
    assert any([t[:7] for t in parts] == ["Text 1:", "Text 2:"] for parts in texts)

    live = {item["id"]: item["rev"] for item in items}
    voids = {row["id"]: row["revs"] for row in index["voids"]}
    withdrawn = load_yaml(FIXTURE / "withdrawn.yaml")["withdrawn"]
    assert [row["id"] in voids for row in withdrawn] == [row["void"] for row in withdrawn]
    assert any(not row["void"] for row in withdrawn)
    assert any(live.get(ident) == 2 and revs == [1] for ident, revs in voids.items())


def test_each_withdrawn_row_of_the_bank_names_one_locked_question() -> None:
    rows = load_yaml(ROOT / "trainer/withdrawn.yaml")["withdrawn"]
    assert len({row["id"] for row in rows}) == len(rows)
    for row in rows:
        ident = row["id"]
        skill = re.sub(r"-(?:[sd]\d+|t\d+[emh]-\d+)$", "", ident)
        (path,) = (ROOT / "trainer/content").glob(f"*/{skill}/lock.json")
        lock = json.loads(path.read_text(encoding="utf-8"))
        variant = TEMPLATE_KEY.search(ident)
        assert variant[1] in lock["templates"] if variant else ident in lock["items"], ident
