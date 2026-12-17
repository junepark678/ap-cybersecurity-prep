"""`apcy verify`: the hook runner, the recipe hooks and the fixture exams."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
from apcy.verify import registry, runner
from apcy.verify.items import ParsedItem, parse_item
from apcy.yamlio import load_yaml
from helpers import FIXTURES, copy_fixture, edit_yaml

EXAM = "fx-verify"
COMPUTED_ITEMS = [f"q{n:02d}" for n in range(1, 17)]
CONCEPTUAL_ITEMS = ["q17", "q18"]


def run(root: Path) -> runner.ExamResult:
    return runner.verify_exam(root)


def problems(result: runner.ExamResult) -> list[str]:
    return [*result.errors, *(o.message for o in result.outcomes if o.status == runner.FAILED)]


def verify_cli(*paths: Path | str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "apcy.cli", "verify", *map(str, paths)],
        capture_output=True,
        text=True,
        check=False,
    )


# ---------------------------------------------------------------------------
# the fixtures
# ---------------------------------------------------------------------------


def test_fixture_exams_verify_and_count() -> None:
    result = run(FIXTURES / EXAM)
    assert problems(result) == []
    assert result.count(runner.VERIFIED) == 16 and result.count(runner.CONCEPTUAL) == 2
    for name in ("fx-mini", "fx-full"):  # each holds one placeholder log question with a hook
        other = run(FIXTURES / name)
        assert problems(other) == [] and other.count(runner.VERIFIED) == 1


def test_every_helper_has_a_hook_in_the_fixtures() -> None:
    used = set()
    for path in sorted((FIXTURES / EXAM / "items").glob("*.yaml")):
        verification = load_yaml(path)["verification"]
        if verification["kind"] == "computed":
            used.add(verification["hook"])
    # Supplemental printed records exercise new helpers without changing the fixture exams.
    for path in sorted(Path("tests/fixtures/verify").glob("*.yaml")):
        record = load_yaml(path)
        assert runner.check_item(record, {}) == (runner.VERIFIED, "")
        used.add(record["verification"]["hook"])
    assert {name.split(".")[0] for name in used} == set(registry.helpers())
    assert used <= set(registry.registered())


def test_cli_passes_and_states_counts() -> None:
    result = verify_cli(FIXTURES)
    assert result.returncode == 0, result.stderr
    assert "18 script-verified" in result.stdout and "conceptual" in result.stdout
    assert f"{FIXTURES / EXAM}: 16 script-verified, 2 conceptual" in result.stdout
    assert "conceptual in fx-verify (not script-verified): q17, q18" in result.stdout
    assert f"{FIXTURES / 'fx-full'}: 1 script-verified, 59 conceptual" in result.stdout
    assert f"{FIXTURES / 'fx-mini'}: 1 script-verified, 7 conceptual" in result.stdout


def test_gate_is_registered_for_make_check() -> None:
    gates = Path("registry/gates.txt").read_text(encoding="utf-8").splitlines()
    assert "uv run apcy verify exams/fixtures" in gates


def test_cli_without_a_path_or_with_a_bad_path_fails(tmp_path: Path) -> None:
    result = verify_cli(tmp_path / "nowhere")
    assert result.returncode == 1 and "no exam directory" in result.stderr
    assert verify_cli(tmp_path).returncode == 1  # a folder with no exam inside


# ---------------------------------------------------------------------------
# seeded defects
# ---------------------------------------------------------------------------


def test_wrong_key_letter_fails_and_names_the_item(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, EXAM)
    edit_yaml(root / "items" / "q01.yaml", lambda d: d.update(key="A"))
    result = run(root)
    messages = problems(result)
    assert len(messages) == 1
    assert (
        "fx-verify-q01" in messages[0] and "key is A" in messages[0] and "selects B" in messages[0]
    )
    assert result.count(runner.VERIFIED) == 15  # the wrong-key item is not counted as verified
    cli = verify_cli(root)
    assert cli.returncode == 1 and "q01.yaml: verification: fx-verify-q01:" in cli.stderr


def test_two_options_satisfying_the_predicate_fail_as_not_unique(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, EXAM)
    # q06 asks for an address inside 198.51.100.64/26; make option A inside it as well.
    edit_yaml(
        root / "items" / "q06.yaml",
        lambda d: d["options"].update(A=[{"type": "paragraph", "text": "198.51.100.65"}]),
    )
    messages = problems(run(root))
    assert len(messages) == 1
    assert "not unique" in messages[0] and "fx-verify-q06" in messages[0]
    assert "options A, D" in messages[0]


def test_no_option_satisfying_the_predicate_fails(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, EXAM)
    edit_yaml(
        root / "items" / "q06.yaml",
        lambda d: d["options"].update(D=[{"type": "paragraph", "text": "198.51.100.200"}]),
    )
    messages = problems(run(root))
    assert len(messages) == 1 and "no option satisfies the predicate" in messages[0]
    assert "fx-verify-q06" in messages[0]


def rotate_options(data: dict[str, Any], shift: int) -> None:
    labels = list("ABCD")
    old = dict(data["options"])
    data["options"] = {labels[(i + shift) % 4]: old[labels[i]] for i in range(4)}
    data["key"] = labels[(labels.index(data["key"]) + shift) % 4]


@pytest.mark.parametrize("shift", [1, 2, 3])
def test_reordering_options_without_touching_the_hook_still_verifies(
    tmp_path: Path, shift: int
) -> None:
    root = copy_fixture(tmp_path, EXAM)
    before = {n: load_yaml(root / "items" / f"{n}.yaml")["key"] for n in COMPUTED_ITEMS}
    for name in COMPUTED_ITEMS:
        edit_yaml(root / "items" / f"{name}.yaml", lambda d: rotate_options(d, shift))
    after = {n: load_yaml(root / "items" / f"{n}.yaml")["key"] for n in COMPUTED_ITEMS}
    assert all(before[n] != after[n] for n in COMPUTED_ITEMS)  # every key letter moved
    result = run(root)
    assert problems(result) == [] and result.count(runner.VERIFIED) == 16


def test_reversing_the_printed_order_also_verifies(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, EXAM)

    def reverse(data: dict[str, Any]) -> None:
        old = dict(data["options"])
        data["options"] = dict(zip("ABCD", reversed([old[k] for k in "ABCD"]), strict=True))
        data["key"] = "ABCD"[3 - "ABCD".index(data["key"])]

    for name in COMPUTED_ITEMS:
        edit_yaml(root / "items" / f"{name}.yaml", reverse)
    assert problems(run(root)) == []


def test_hook_reads_the_printed_stimulus_not_a_stale_answer(tmp_path: Path) -> None:
    """Change the printed rule table: the old key no longer holds and the item fails."""
    root = copy_fixture(tmp_path, EXAM)

    def open_rule_two(data: dict[str, Any]) -> None:
        data["stimulus"]["blocks"][0]["rows"][1][1] = "Allow"  # rule 2 now lets TCP through

    edit_yaml(root / "items" / "q01.yaml", open_rule_two)
    messages = problems(run(root))
    assert len(messages) == 1 and "fx-verify-q01" in messages[0]


# ---------------------------------------------------------------------------
# computed items need a real hook; conceptual items are listed apart
# ---------------------------------------------------------------------------


def test_computed_item_with_no_hook_fails(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, EXAM)
    edit_yaml(
        root / "items" / "q02.yaml",
        lambda d: d.update(verification={"kind": "computed", "hook": "none"}),
    )
    result = run(root)
    assert result.errors and any("q02.yaml" in e and "hook" in e for e in result.errors)
    cli = verify_cli(root)
    assert cli.returncode == 1 and "q02.yaml" in cli.stderr


def test_check_item_without_verification_or_hook_name_fails() -> None:
    record = load_yaml(FIXTURES / EXAM / "items" / "q01.yaml")
    status, message = runner.check_item({**record, "verification": None}, {})
    assert status == runner.FAILED and "fx-verify-q01" in message
    status, message = runner.check_item(
        {**record, "verification": {"kind": "computed", "hook": "none"}}, {}
    )
    assert status == runner.FAILED and "no hook is named" in message


def test_unknown_helper_and_unknown_hook_fail(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, EXAM)
    edit_yaml(
        root / "items" / "q01.yaml",
        lambda d: d.update(verification={"kind": "computed", "hook": "telepathy.guess"}),
    )
    edit_yaml(
        root / "items" / "q04.yaml",
        lambda d: d.update(verification={"kind": "computed", "hook": "permissions.nope"}),
    )
    messages = problems(run(root))
    assert any("unknown helper 'telepathy'" in m and "fx-verify-q01" in m for m in messages)
    assert any("unknown hook 'permissions.nope'" in m and "fx-verify-q04" in m for m in messages)
    assert len(messages) == 2


def test_conceptual_items_are_listed_separately_and_never_counted_as_verified(
    tmp_path: Path,
) -> None:
    root = copy_fixture(tmp_path, EXAM)
    result = run(root)
    conceptual = [o.item_id for o in result.outcomes if o.status == runner.CONCEPTUAL]
    assert conceptual == ["fx-verify-q17", "fx-verify-q18"]
    # Marking a computed item conceptual moves it out of the verified count.
    edit_yaml(
        root / "items" / "q01.yaml",
        lambda d: d.update(verification={"kind": "none", "hook": "none"}),
    )
    moved = run(root)
    assert (moved.count(runner.VERIFIED), moved.count(runner.CONCEPTUAL)) == (15, 3)
    cli = verify_cli(root)
    assert "15 script-verified, 3 conceptual" in cli.stdout
    assert "q01, q17, q18" in cli.stdout


def test_a_hook_that_crashes_is_a_finding_not_a_traceback(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, EXAM)
    # q12 counts rows of the log; remove the log block so the hook cannot read its item.
    edit_yaml(root / "items" / "q12.yaml", lambda d: d.update(stimulus=None, artifacts=[]))
    messages = problems(run(root))
    assert len(messages) == 1
    assert "fx-verify-q12" in messages[0] and "could not evaluate the item" in messages[0]


def test_unreadable_records_are_reported(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, EXAM)
    (root / "items" / "q03.yaml").write_text("id: [unclosed\n", encoding="utf-8")
    result = run(root)
    assert any("q03.yaml" in e for e in result.errors)
    assert result.failed


# ---------------------------------------------------------------------------
# the hook interface
# ---------------------------------------------------------------------------


def make_item() -> ParsedItem:
    record = load_yaml(FIXTURES / EXAM / "items" / "q06.yaml")
    return parse_item(record, {})


def test_parsed_item_exposes_printed_material_only() -> None:
    item = make_item()
    assert [o.label for o in item.options] == ["A", "B", "C", "D"]
    assert item.options[3].text == "198.51.100.127"
    assert item.stem_code_runs() == ["198.51.100.64/26"]
    assert not hasattr(item, "key") and not hasattr(item, "explanation")


def test_hook_results_are_validated() -> None:
    normalize = registry.normalize_result
    assert normalize([True, False, False, False]) == [True, False, False, False]
    assert normalize({"A": False, "B": True, "C": False, "D": False})[1] is True
    for bad in ([True, False], [1, 0, 0, 0], "TFFF", None, {"A": True}):
        with pytest.raises(registry.HookResultError):
            normalize(bad)  # type: ignore[arg-type]


def test_hook_names_must_follow_the_pattern() -> None:
    with pytest.raises(ValueError, match="bad hook name"):
        registry.hook("NoDots")
    with pytest.raises(ValueError, match="twice"):
        registry.hook("addresses.in-network")(lambda item: [False] * 4)


def test_a_broken_hook_result_is_reported(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(registry._HOOKS, "addresses.broken", lambda item: [True, False])
    message = runner.check_hook(make_item(), "addresses.broken", "D")
    assert message and "fx-verify-q06" in message and "returned 2 results" in message


def test_hook_exceptions_are_reported(monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(item: ParsedItem) -> list[bool]:
        raise ValueError("cannot read this")

    monkeypatch.setitem(registry._HOOKS, "addresses.boom", boom)
    message = runner.check_hook(make_item(), "addresses.boom", "D")
    assert message and "ValueError: cannot read this" in message


def test_hooks_accept_a_label_mapping(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(
        registry._HOOKS,
        "addresses.mapping",
        lambda item: {label: label == "D" for label in "ABCD"},
    )
    assert runner.check_hook(make_item(), "addresses.mapping", "D") is None


# ---------------------------------------------------------------------------
# recipe conventions: small behaviours of the shipped hooks
# ---------------------------------------------------------------------------


def hook_flags(name: str, number: int) -> list[bool]:
    record = load_yaml(FIXTURES / EXAM / "items" / f"q{number:02d}.yaml")
    stimuli = {}
    for path in (FIXTURES / EXAM / "stimuli").glob("*.yaml"):
        data = load_yaml(path)
        stimuli[data["id"]] = data
    return registry.normalize_result(registry.lookup(name)(parse_item(record, stimuli)))


def test_firewall_recipes_on_the_fixture_set() -> None:
    assert hook_flags("firewall.packet-allowed", 1) == [False, True, False, False]
    assert hook_flags("firewall.matching-rule", 2) == [False, False, True, False]
    assert hook_flags("firewall.packet-denied", 3) == [False, False, False, True]


def test_permissions_recipe_covers_symbolic_and_octal_forms() -> None:
    assert hook_flags("permissions.chmod-result", 4) == [False, False, True, False]
    assert hook_flags("permissions.chmod-result", 5) == [False, False, True, False]


def test_hash_recipes_on_the_fixtures() -> None:
    assert hook_flags("hashes.algorithm-of-digest", 8) == [False, False, False, True]
    assert hook_flags("hashes.length-matches", 9) == [False, True, False, False]
    assert hook_flags("hashes.real-digest", 10) == [False, False, True, False]
    assert hook_flags("hashes.displayed-equal", 11) == [False, False, False, True]
    assert hook_flags("hashes.displayed-differ", 11) == [True, True, True, False]


def test_log_and_key_recipes_on_the_fixtures() -> None:
    assert hook_flags("logs.count-matching", 12) == [False, True, False, False]
    assert hook_flags("logs.top-source", 13) == [False, False, True, False]
    assert hook_flags("logs.top-account", 14) == [False, False, False, True]
    assert hook_flags("keys.which-key", 15) == [False, False, False, True]
    assert hook_flags("keys.keyspace-size", 16) == [True, False, False, False]


# ---------------------------------------------------------------------------
# the authoring guide stays true
# ---------------------------------------------------------------------------


def test_every_python_block_in_the_authoring_guide_runs(monkeypatch: pytest.MonkeyPatch) -> None:
    text = Path("docs/drafting/verify-hooks.md").read_text(encoding="utf-8")
    blocks = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    helpers_covered = {
        name for name in registry.helpers() for block in blocks if f"helpers import {name}" in block
    }
    assert helpers_covered == set(registry.helpers()), "one worked example per helper"
    monkeypatch.setattr(registry, "_HOOKS", dict(registry._HOOKS))  # the guide registers a hook
    for block in blocks:
        exec(compile(block, "verify-hooks.md", "exec"), {})
    assert "firewall.first-allowing-rule" in registry.registered()


# ---------------------------------------------------------------------------
# the exam must be whole; conceptual ids are printed even when a run fails
# ---------------------------------------------------------------------------


def test_the_manifest_question_count_must_match_the_items(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, EXAM)
    (root / "items" / "q18.yaml").unlink()
    messages = problems(run(root))
    assert any("question_count" in m and "18" in m and "17 item" in m for m in messages), messages
    assert any("missing 18" in m for m in messages), messages
    cli = verify_cli(root)
    assert cli.returncode == 1 and "manifest says 18" in cli.stderr


def test_an_empty_exam_fails(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, EXAM)
    for path in (root / "items").glob("*.yaml"):
        path.unlink()
    result = run(root)
    assert result.failed and any("empty exam" in m for m in problems(result))
    cli = verify_cli(root)
    assert cli.returncode == 1 and "empty exam" in cli.stderr
    assert "0 script-verified" in cli.stderr


def test_an_exam_without_a_readable_manifest_fails(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, EXAM)
    (root / "manifest.yaml").write_text("exam: [unclosed\n", encoding="utf-8")
    assert any("manifest.yaml" in m for m in problems(run(root)))


def test_item_numbers_must_run_from_one_to_the_manifest_count(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, EXAM)
    edit_yaml(root / "items" / "q18.yaml", lambda d: d.update(number=20))
    messages = problems(run(root))
    assert any("missing 18" in m and "outside 1-N 20" in m for m in messages), messages


def test_a_missing_stimulus_fails_and_names_it(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, EXAM)
    (root / "stimuli" / "fx-verify-s01.yaml").unlink()
    messages = problems(run(root))
    assert any("missing stimulus 'fx-verify-s01'" in m for m in messages), messages


def test_conceptual_ids_are_printed_when_verification_fails(tmp_path: Path) -> None:
    root = copy_fixture(tmp_path, EXAM)
    edit_yaml(root / "items" / "q01.yaml", lambda d: d.update(key="A"))
    cli = verify_cli(root)
    assert cli.returncode == 1 and "q01.yaml: verification:" in cli.stderr
    assert "conceptual in fx-verify (not script-verified): q17, q18" in cli.stdout


def test_the_fixture_log_questions_are_computed_and_survive_rotation(tmp_path: Path) -> None:
    for name, item in (("fx-full", "q05"), ("fx-mini", "q03")):
        record = load_yaml(FIXTURES / name / "items" / f"{item}.yaml")
        assert record["verification"] == {"kind": "computed", "hook": "logs.row-containing"}
        assert "placeholder event" in record["stem"][0]["text"]  # a real question, not a stub
        assert not record["explanation"][0]["text"].startswith("Placeholder")
        root = copy_fixture(tmp_path, name)
        edit_yaml(root / "items" / f"{item}.yaml", lambda d: rotate_options(d, 1))
        assert problems(run(root)) == []
        edit_yaml(
            root / "items" / f"{item}.yaml",
            lambda d: d.update(key="ABCD"["ABCD".index(d["key"]) - 1]),
        )
        assert any(f"{name}-{item}" in m for m in problems(run(root)))
