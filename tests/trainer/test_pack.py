"""`apcy trainer brief` and `apcy trainer pack`, from a device's report to the pack the app loads.

`pack-sample/` is synthetic. `pack-sample/sample.json` is what its content packs to, and
app/src/shell/trainer-packs.test.ts loads that file as the app does.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy.trainer import brief, pack
from apcy.trainer.cli import main
from conftest import Tree, make_item

SAMPLE = Path(__file__).with_name("pack-sample")
REPORT = {
    "format": 1,
    "content_version": "0123456789abcdef",
    "goals": {
        "programs": {
            name: {"on": name == "cy", "exam": "2027-05-10" if name == "cy" else None}
            for name in ("cy", "bc", "sat-rw", "sat-math")
        },
        "minutes": 10,
        "stars": ["cy-1-2"],
    },
    "skills": [
        {"skill": "cy-1-2", "n": 6, "strength": 0.81, "band": "solid", "misses": 1, "last": 20},
        {"skill": "cy-1-1", "n": 4, "strength": 0.32, "band": "shaky", "misses": 3, "last": 30},
    ],
    "missed": [
        {"item": "cy-1-1-s02", "rev": 1, "skill": "cy-1-1", "t": 30, "trap": "pressure-mixed"}
    ],
}
TRAP = {"id": "pressure-mixed", "wrong": "Taking one pressure for another.", "right": "Read it."}


def write_report(folder: Path, device: str, report: dict[str, Any]) -> None:
    (folder / "reports").mkdir(parents=True, exist_ok=True)
    (folder / "reports" / f"{device}.json").write_text(json.dumps(report), encoding="utf-8")


@pytest.fixture
def source(tmp_path: Path) -> Path:
    directory = tmp_path / "pack-src"
    shutil.copytree(SAMPLE / "content", directory / "content")
    return directory


@pytest.fixture
def repo(tree: Tree) -> Tree:
    tree.write("cy-1-1", "sheet.yaml", {"traps": [TRAP]})
    return tree


def items_of(source: Path) -> list[dict[str, Any]]:
    path = source / "content/cy/cy-1-1/items.yaml"
    return yaml.safe_load(path.read_text(encoding="utf-8"))["items"]


def put_items(source: Path, items: list[dict[str, Any]]) -> None:
    path = source / "content/cy/cy-1-1/items.yaml"
    document = {"schema_version": 1, "skill": "cy-1-1", "items": items}
    path.write_text(yaml.safe_dump(document, sort_keys=False, allow_unicode=True), "utf-8")


def test_from_a_report_to_the_pack_the_app_loads(
    repo: Tree,
    source: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.chdir(repo.root)
    folder = tmp_path / "apcy-sync"
    write_report(folder, "00000000000000a1", REPORT)
    # Each report covers the merged log, so one behind the other adds nothing to it.
    write_report(folder, "00000000000000a2", {**REPORT, "skills": [], "missed": []})
    # A conflict copy is not a report.
    (folder / "reports/00000000000000a1.sync-conflict-20261225-101010-ABCDEFG.json").write_text("x")
    written = tmp_path / "brief.md"
    assert main(["brief", str(folder), "-o", str(written)]) == 0
    text = written.read_text(encoding="utf-8")
    assert "From the latest of 2 device reports." in text
    assert "Cybersecurity (`cy`), exam on 2027-05-10" in text
    assert "Calculus BC" not in text
    assert text.index("| `cy-1-1` |") < text.index("| `cy-1-2` |")  # weakest first
    assert "| 0.32 | easy | shaky |" in text and "| 0.81 | hard | solid |" in text
    assert "`cy-1-1-s02` rev 1" in text
    assert f"trap `pressure-mixed`: {TRAP['wrong']} Instead: {TRAP['right']}" in text

    output = tmp_path / "not/yet/sample.json"
    assert main(["pack", str(source), "-o", str(output)]) == 1
    assert not output.exists()
    assert repo.solve("cy-1-1", source=source) == []
    assert main(["pack", str(source), "-o", str(output)]) == 0
    assert output.read_bytes() == (SAMPLE / "sample.json").read_bytes()
    (tmp_path / "file").write_text("x")
    capsys.readouterr()
    assert main(["pack", str(source), "-o", str(tmp_path / "file/sample.json")]) == 1
    assert capsys.readouterr().err.startswith("Not written: ")


@pytest.mark.parametrize("marker", ["directory", "file"])
def test_a_brief_is_never_written_inside_a_checkout(
    tmp_path: Path, marker: str, capsys: pytest.CaptureFixture[str]
) -> None:
    folder = tmp_path / "apcy-sync"
    write_report(folder, "00000000000000a1", REPORT)
    checkout = tmp_path / "checkout"
    (checkout / "deep").mkdir(parents=True)
    if marker == "directory":
        (checkout / ".git").mkdir()
    else:  # a worktree
        (checkout / ".git").write_text("gitdir: elsewhere\n")
    (tmp_path / "link").symlink_to(checkout / "deep")
    for output in (checkout / "brief.md", checkout / "deep/brief.md", tmp_path / "link/brief.md"):
        assert brief.run(tmp_path, folder, output) == 1
        assert not output.exists()
    assert "inside the git checkout" in capsys.readouterr().err


def test_the_brief_gives_the_level_as_the_picker_does() -> None:
    levels = [brief.level(strength) for strength in (0.499, 0.5, 0.749, 0.75)]
    assert levels == ["easy", "medium", "medium", "hard"]


def test_a_brief_needs_a_report_and_skips_what_is_not_one(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    folder = tmp_path / "apcy-sync"
    write_report(folder, "00000000000000a1", {**REPORT, "given": "typed words"})
    assert brief.run(tmp_path, folder, tmp_path / "brief.md") == 1
    error = capsys.readouterr().err
    assert "00000000000000a1.json: not a report" in error
    assert "No report in" in error


def failed(repo: Tree, source: Path, name: str = "sample.json", solve: bool = True) -> str:
    """The gates that fail and why, after the current questions were solved blind."""
    if solve:
        repo.solve("cy-1-1", source=source)
    reports, text = pack.gate(repo.root, source, repo.root / name)
    assert text is None
    return "\n".join(f"{gate}: {line}" for gate, r in reports.items() for line in r.problems)


def change(source: Path, **fields: Any) -> None:
    first, second = items_of(source)
    put_items(source, [{**first, **fields}, second])


@pytest.mark.parametrize(
    ("fields", "gate", "words"),
    [
        ({"id": "x-other-001"}, "content", "an id in the pack sample looks like x-sample-001"),
        ({"id": "cy-1-1-s09"}, "content", "an id in the pack sample"),
        ({"difficulty": "brutal"}, "schema", "difficulty"),
        ({"tags": {"lo": ["9.9.A"], "code": "1.A"}}, "schema", "tags.lo"),
        (
            {"stem": [{"type": "figure", "src": "figures/a.svg", "sha256": "a" * 64, "alt": "a"}]},
            "pack",
            "cannot hold figures",
        ),
        (
            {"explanation": [{"type": "paragraph", "text": "Bluebook shows this."}]},
            "text",
            "prohibited app mark",
        ),
        ({"origin": {"kind": "authored", "author": "someone"}}, "blind solves", "must name"),
    ],
)
def test_each_gate_says_why_it_failed(
    repo: Tree, source: Path, fields: dict[str, Any], gate: str, words: str
) -> None:
    change(source, **fields)
    found = failed(repo, source, solve=False)
    assert any(line.startswith(f"{gate}: ") and words in line for line in found.splitlines()), found


def test_a_trap_must_be_one_of_the_built_in_sheet(tree: Tree, source: Path) -> None:
    assert "trap 'pressure-mixed' is not on this skill's sheet.yaml" in failed(tree, source)


def test_a_question_close_to_a_built_in_one_is_refused(repo: Tree, source: Path) -> None:
    built_in = make_item("cy-1-1")
    repo.items("cy-1-1", [built_in])
    change(source, stem=built_in["stem"], answer=built_in["answer"])
    assert "duplicates: " in failed(repo, source)
    assert "near-duplicate of cy-1-1-s01" in failed(repo, source)


def test_the_name_the_sheet_and_the_limits(
    repo: Tree, source: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert "1 to 24 small letters and digits" in failed(repo, source, name="My-Pack.json")
    (source / "content/cy/cy-1-1/sheet.yaml").write_text("traps: []\n")
    assert "a pack holds questions only" in failed(repo, source)
    (source / "content/cy/cy-1-1/sheet.yaml").unlink()
    monkeypatch.setattr(pack, "MOST_BYTES", 100)
    assert "a pack holds 100" in failed(repo, source)
    monkeypatch.setattr(pack, "MOST_ITEMS", 1)
    assert "2 questions; a pack holds 1" in failed(repo, source)


def test_an_empty_directory_is_no_pack(tree: Tree, tmp_path: Path) -> None:
    assert "no content/<program>/<skill>/items.yaml" in failed(tree, tmp_path / "none", solve=False)
