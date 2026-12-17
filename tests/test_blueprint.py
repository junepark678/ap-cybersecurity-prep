"""Blueprint rules: the fixture batch passes, and each rule group catches a seeded violation."""

from __future__ import annotations

import copy
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

import blueprint_fixture_gen
import pytest
from apcy import blueprint_constants as K
from apcy.blueprint import (
    Index,
    check_batch,
    check_exam,
    default_index_path,
    load_blueprint,
    load_vocab,
    read_index,
    run_check,
)
from apcy.blueprint_cli import blueprint_main
from apcy.rulelib import Violation

FIXTURES = Path("blueprints/fixtures")
INDEX_PATH = FIXTURES / "index.yaml"
VOCAB_PATH = Path("blueprints/vocab.yaml")

Exams = list[dict[str, Any]]


def load_fixture_batch() -> Exams:
    exams = []
    for name in ("fx-exam-1", "fx-exam-4"):
        data, errors = load_blueprint(FIXTURES / f"{name}.yaml")
        assert errors == []
        assert data is not None
        exams.append(data)
    return exams


FIXTURE_BATCH = load_fixture_batch()
FIXTURE_INDEX = read_index(INDEX_PATH)
VOCAB, VOCAB_ERRORS = load_vocab(VOCAB_PATH)


def fresh() -> tuple[Exams, Index]:
    return copy.deepcopy(FIXTURE_BATCH), copy.deepcopy(FIXTURE_INDEX)


def judge(exams: Exams, index: Index, expected: int = 2) -> list[Violation]:
    found: list[Violation] = []
    for blueprint in exams:
        found += check_exam(blueprint, index, VOCAB)
    return found + check_batch(exams, index, expected)


def slots_of(blueprint: dict[str, Any], **match: Any) -> list[dict[str, Any]]:
    return [s for s in blueprint["slots"] if all(s[k] == v for k, v in match.items())]


def slot(blueprint: dict[str, Any], number: int) -> dict[str, Any]:
    return blueprint["slots"][number - 1]


# -- the fixture batch ---------------------------------------------------------------------------


def test_vocab_is_valid_and_matches_the_constants() -> None:
    assert VOCAB_ERRORS == []
    assert VOCAB is not None
    assert set(VOCAB["stimulus_type"]) == set(K.STIMULUS_TYPES)
    assert {"forward", "inverse", "consequence", "remedy"} == set(VOCAB["direction"])


def test_fixture_batch_passes_every_rule() -> None:
    exams, index = fresh()
    assert [str(v) for v in judge(exams, index)] == []


def test_fixture_batch_passes_the_command(capsys: pytest.CaptureFixture[str]) -> None:
    code = blueprint_main(["check", str(FIXTURES), "--index", str(INDEX_PATH), "--exams", "2"])
    assert code == 0
    assert "ok (2 blueprint(s))" in capsys.readouterr().out


def test_fixture_blueprints_match_the_generator() -> None:
    assert blueprint_fixture_gen.main([]) == 0


def test_fixture_batch_exercises_both_key_and_option_orders() -> None:
    exams, _ = fresh()
    orders = {s["option_order"] for e in exams for s in e["slots"]}
    assert orders == set(K.OPTION_ORDERS)
    assert {e["exam"] for e in exams} == {"fx-exam-1", "fx-exam-4"}
    assert exams[0]["frq"]["points_split"] == list(K.FRQ_STANDARD_SPLIT)
    assert exams[1]["frq"]["points_split"] != list(K.FRQ_STANDARD_SPLIT)


def test_a_partial_batch_skips_the_rules_that_need_every_exam(
    capsys: pytest.CaptureFixture[str],
) -> None:
    code = blueprint_main(["check", str(FIXTURES), "--index", str(INDEX_PATH)])
    out = capsys.readouterr().out
    assert code == 0
    assert "2 of 5 blueprints" in out


# -- seeded violations, one per rule -----------------------------------------------------------

Seed = Callable[[Exams, Index], None]


def seed_unit_range(exams: Exams, index: Index) -> None:
    for s in slots_of(exams[0], unit="5")[:4]:
        s["unit"] = "4"


def seed_topic_coverage(exams: Exams, index: Index) -> None:
    for s in slots_of(exams[0], topic="1.1"):
        s["topic"] = "1.2"


def seed_lo_cap(exams: Exams, index: Index) -> None:
    for s in exams[0]["slots"][:3]:
        s["lo"] = "1.1.A"


def seed_skill_band(exams: Exams, index: Index) -> None:
    for s in [s for s in exams[0]["slots"] if s["skill"].startswith("1.")][:6]:
        s["skill"] = "2." + s["skill"][2]


def seed_skill_floor(exams: Exams, index: Index) -> None:
    for s in slots_of(exams[0], skill="2.B"):
        s["skill"] = "2.A"


def seed_skill_category_4(exams: Exams, index: Index) -> None:
    exams[0]["slots"][0]["skill"] = "4.A"


def seed_skill_split_record(exams: Exams, index: Index) -> None:
    exams[0]["skill_split"] = [19, 21, 20]


def seed_skill_split_distinct(exams: Exams, index: Index) -> None:
    for first, second in zip(exams[0]["slots"], exams[1]["slots"], strict=True):
        second["skill"] = first["skill"]
    exams[1]["skill_split"] = exams[0]["skill_split"]


def seed_ai_count(exams: Exams, index: Index) -> None:
    backed = [s for s in slots_of(exams[0], ai_support="none") if s["stimulus_type"] != "stem-only"]
    for s in backed[:4]:
        s["ai_support"] = "output-review"


def seed_set_count(exams: Exams, index: Index) -> None:
    for s in slots_of(exams[0], set_id="fx-exam-1-s01"):
        s["set_id"] = None


def seed_set_size(exams: Exams, index: Index) -> None:
    slot(exams[0], 28)["set_id"] = "fx-exam-1-s02"
    slot(exams[0], 28)["stimulus_type"] = "config-table"


def seed_set_consecutive(exams: Exams, index: Index) -> None:
    slot(exams[0], 18)["number"] = 20
    slot(exams[0], 20)["number"] = 18


def seed_set_position(exams: Exams, index: Index) -> None:
    slot(exams[0], 53)["number"] = 58
    slot(exams[0], 58)["number"] = 53


def seed_questions_in_sets(exams: Exams, index: Index) -> None:
    for s in slots_of(exams[1], set_id="fx-exam-4-s05"):
        s["set_id"] = None
    for s in slots_of(exams[1], set_id="fx-exam-4-s04")[:1]:
        s["set_id"] = None


def seed_set_stimulus(exams: Exams, index: Index) -> None:
    slot(exams[0], 16)["stimulus_type"] = "figure"


def seed_set_id(exams: Exams, index: Index) -> None:
    for s in slots_of(exams[0], set_id="fx-exam-1-s01"):
        s["set_id"] = "exam-9-s01"


def seed_set_layout(exams: Exams, index: Index) -> None:
    for first, second in zip(exams[0]["slots"], exams[1]["slots"], strict=True):
        second["set_id"] = (
            first["set_id"].replace("fx-exam-1", "fx-exam-4") if first["set_id"] else None
        )


def seed_stimulus_mix(exams: Exams, index: Index) -> None:
    for s in slots_of(exams[0], stimulus_type="stem-only")[:4]:
        s["stimulus_type"] = "figure"


def seed_key_count(exams: Exams, index: Index) -> None:
    slot(exams[0], 1)["planned_key"] = "B" if slot(exams[0], 1)["planned_key"] != "B" else "C"


def _set_keys(blueprint: dict[str, Any], keys: dict[int, str]) -> None:
    for number, key in keys.items():
        slot(blueprint, number)["planned_key"] = key


def seed_run_length(exams: Exams, index: Index) -> None:
    _set_keys(exams[0], {1: "A", 2: "A", 3: "A", 4: "A", 5: "A", 6: "B"})


def seed_run_count(exams: Exams, index: Index) -> None:
    keys: dict[int, str] = {}
    for first in (1, 31, 51, 57):
        for number in range(first, first + 3):
            keys[number] = "A"
        keys[first + 3] = "B"
        if first > 1:
            keys[first - 1] = "B"
    _set_keys(exams[0], keys)


def seed_periodic(exams: Exams, index: Index) -> None:
    _set_keys(exams[0], dict(zip(range(1, 11), "ABABABABAB", strict=True)))


def seed_set_uniform_key(exams: Exams, index: Index) -> None:
    for s in slots_of(exams[0], set_id="fx-exam-1-s03"):
        s["planned_key"] = "D"


def seed_key_distance(exams: Exams, index: Index) -> None:
    for first, second in zip(exams[0]["slots"], exams[1]["slots"], strict=True):
        second["planned_key"] = first["planned_key"]


def seed_difficulty_quarters(exams: Exams, index: Index) -> None:
    for s in [
        s for s in exams[0]["slots"] if 16 <= s["number"] <= 30 and s["difficulty"] != "hard"
    ][:3]:
        s["difficulty"] = "hard"


def seed_early_difficulty(exams: Exams, index: Index) -> None:
    slot(exams[0], 2)["difficulty"] = "hard"


def seed_difficulty_split(exams: Exams, index: Index) -> None:
    for s in slots_of(exams[0], difficulty="medium")[:6]:
        s["difficulty"] = "easy"


def seed_mean_difficulty(exams: Exams, index: Index) -> None:
    for s in slots_of(exams[1], difficulty="easy")[:10]:
        s["difficulty"] = "hard"


def seed_batch_lo_coverage(exams: Exams, index: Index) -> None:
    index.lo_topic["1.1.C"] = "1.1"
    index.ek_lo["1.1.C.1"] = "1.1.C"


def seed_ek_coverage(exams: Exams, index: Index) -> None:
    for blueprint in exams:
        for s in blueprint["slots"]:
            s["ek"] = [s["ek"][0].rsplit(".", 1)[0] + ".1"]


def seed_fingerprint_distance(exams: Exams, index: Index) -> None:
    first = slot(exams[0], 1)
    twin = next(s for s in slots_of(exams[1], lo=first["lo"]))
    twin["fingerprint"] = {
        **twin["fingerprint"],
        **{f: first["fingerprint"][f] for f in K.FINGERPRINT_DISTANCE_FIELDS},
    }


def seed_cluster(exams: Exams, index: Index) -> None:
    slot(exams[0], 16)["cluster"] = "A3.1"


def seed_cluster_cap(exams: Exams, index: Index) -> None:
    for blueprint in exams:
        for s in slots_of(blueprint, set_id=None):
            s["cluster"] = "A3.1"


def seed_slot_numbers(exams: Exams, index: Index) -> None:
    exams[0]["slots"].pop()


def seed_index(exams: Exams, index: Index) -> None:
    slot(exams[0], 1)["lo"] = "5.9.Z"


def seed_vocabulary(exams: Exams, index: Index) -> None:
    slot(exams[0], 1)["fingerprint"]["task_shape"] = "made-up-shape"


def seed_frq_points(exams: Exams, index: Index) -> None:
    exams[0]["frq"]["points_split"] = [2, 2, 3, 3, 5]


def seed_frq_split_standard(exams: Exams, index: Index) -> None:
    exams[0]["frq"]["points_split"] = [3, 3, 3, 3, 2]


def seed_frq_split_varied(exams: Exams, index: Index) -> None:
    exams[1]["frq"]["points_split"] = list(K.FRQ_STANDARD_SPLIT)


def seed_frq_write(exams: Exams, index: Index) -> None:
    for part in exams[0]["frq"]["parts"]:
        if part["verb"] == "Write":
            part["verb"] = "Explain"


def seed_frq_pairing(exams: Exams, index: Index) -> None:
    for part in exams[0]["frq"]["parts"]:
        part["source_refs"] = part["source_refs"][:1]


def seed_frq_verb(exams: Exams, index: Index) -> None:
    exams[0]["frq"]["parts"][0]["verb"] = "Discuss"


def seed_frq_skill(exams: Exams, index: Index) -> None:
    exams[0]["frq"]["parts"][0]["skill"] = "1.A"


def seed_frq_sources(exams: Exams, index: Index) -> None:
    exams[0]["frq"]["sources"] = exams[0]["frq"]["sources"][:3]


def seed_frq_source_refs(exams: Exams, index: Index) -> None:
    exams[0]["frq"]["parts"][0]["source_refs"] = ["S9"]


def seed_frq_parts(exams: Exams, index: Index) -> None:
    exams[0]["frq"]["parts"].pop()


def seed_frq_device(exams: Exams, index: Index) -> None:
    exams[1]["frq"]["device"] = exams[0]["frq"]["device"]


def seed_frq_concept(exams: Exams, index: Index) -> None:
    exams[1]["frq"]["parts"][0]["fingerprint"]["concept"] = exams[0]["frq"]["parts"][0][
        "fingerprint"
    ]["concept"]


def seed_frq_mapping(exams: Exams, index: Index) -> None:
    exams[1]["frq"]["sources"] = copy.deepcopy(exams[0]["frq"]["sources"])
    for varied, standard in zip(exams[1]["frq"]["parts"], exams[0]["frq"]["parts"], strict=True):
        varied["source_refs"] = list(standard["source_refs"])


def seed_exam_ids(exams: Exams, index: Index) -> None:
    exams[1]["exam"] = "fx-exam-1"


SEEDS: dict[str, Seed] = {
    "unit range": seed_unit_range,
    "topic coverage": seed_topic_coverage,
    "LO cap": seed_lo_cap,
    "skill-category band": seed_skill_band,
    "skill-letter floor": seed_skill_floor,
    "skill category 4": seed_skill_category_4,
    "skill split record": seed_skill_split_record,
    "skill split distinct": seed_skill_split_distinct,
    "AI-support count": seed_ai_count,
    "set count": seed_set_count,
    "set size": seed_set_size,
    "set consecutive": seed_set_consecutive,
    "set position": seed_set_position,
    "questions in sets": seed_questions_in_sets,
    "set stimulus": seed_set_stimulus,
    "set id": seed_set_id,
    "set layout": seed_set_layout,
    "stimulus mix": seed_stimulus_mix,
    "key count": seed_key_count,
    "run length": seed_run_length,
    "run count": seed_run_count,
    "periodic pattern": seed_periodic,
    "set uniform key": seed_set_uniform_key,
    "cross-exam key distance": seed_key_distance,
    "difficulty quarters": seed_difficulty_quarters,
    "early difficulty": seed_early_difficulty,
    "difficulty split": seed_difficulty_split,
    "mean difficulty": seed_mean_difficulty,
    "batch LO coverage": seed_batch_lo_coverage,
    "EK coverage": seed_ek_coverage,
    "same-LO fingerprint distance": seed_fingerprint_distance,
    "cluster": seed_cluster,
    "cluster cap": seed_cluster_cap,
    "slot numbers": seed_slot_numbers,
    "index": seed_index,
    "vocabulary": seed_vocabulary,
    "FRQ points": seed_frq_points,
    "FRQ split": seed_frq_split_standard,
    "FRQ split (varied exam)": seed_frq_split_varied,
    "FRQ write": seed_frq_write,
    "FRQ source pairing": seed_frq_pairing,
    "FRQ verb": seed_frq_verb,
    "FRQ skill": seed_frq_skill,
    "FRQ sources": seed_frq_sources,
    "FRQ source refs": seed_frq_source_refs,
    "FRQ parts": seed_frq_parts,
    "FRQ device": seed_frq_device,
    "FRQ concept": seed_frq_concept,
    "FRQ source mapping": seed_frq_mapping,
    "exam ids": seed_exam_ids,
}

# The rule groups the issue lists; each has a seeded case above.
ISSUE_RULE_GROUPS = [
    "unit range",
    "topic coverage",
    "LO cap",
    "skill-category band",
    "skill-letter floor",
    "set count",
    "set position",
    "stimulus mix",
    "key count",
    "run length",
    "periodic pattern",
    "set uniform key",
    "cross-exam key distance",
    "difficulty quarters",
    "batch LO coverage",
    "same-LO fingerprint distance",
]


def test_every_issue_rule_group_has_a_seeded_case() -> None:
    assert set(ISSUE_RULE_GROUPS) <= set(SEEDS)


@pytest.mark.parametrize("rule", sorted(SEEDS))
def test_seeded_violation_is_caught(rule: str) -> None:
    exams, index = fresh()
    assert judge(exams, index) == []
    SEEDS[rule](exams, index)
    name = rule.split(" (")[0]
    caught = [v for v in judge(exams, index) if v.rule == name]
    assert caught, f"{rule}: not caught"
    for violation in caught:
        text = str(violation)
        assert name in text
        assert "measured" in text and "limit" in text


def test_a_seeded_case_fails_the_command(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    exams, index = fresh()
    seed_run_length(exams, index)
    import yaml

    for blueprint in exams:
        (tmp_path / f"{blueprint['exam']}.yaml").write_text(
            yaml.safe_dump(blueprint, sort_keys=False), encoding="utf-8"
        )
    code = blueprint_main(["check", str(tmp_path), "--index", str(INDEX_PATH), "--exams", "2"])
    assert code == 1
    err = capsys.readouterr().err
    assert re.search(
        r"fx-exam-1 questions 1 to 5: run length: measured 5 in a row on A, limit", err
    )


def test_periodic_pattern_needs_two_full_periods() -> None:
    from apcy.keyrules import grid_violations

    # Period 6 over eight questions has only one and a third repetitions: not a repeating pattern.
    grid: list[str | None] = [*"ABCDABAB", *([None] * 52)]
    assert [v for v in grid_violations("x", grid, {}, False) if v.rule == "periodic pattern"] == []
    grid = [*"ABCDABCDABCD", *([None] * 48)]
    found = [v for v in grid_violations("x", grid, {}, False) if v.rule == "periodic pattern"]
    assert len(found) == 1
    assert "period 4" in found[0].measured


def test_a_gap_breaks_a_run_and_a_pattern() -> None:
    from apcy.keyrules import grid_violations

    grid: list[str | None] = [*"AAA", None, *"AAA", *([None] * 53)]
    assert grid_violations("x", grid, {}, False) == []


def test_runs_of_three_are_allowed_twice() -> None:
    from apcy.keyrules import grid_violations

    grid: list[str | None] = [*"AAABBBCDACDBCDBA", *([None] * 44)]
    assert [v.rule for v in grid_violations("x", grid, {}, False)] == []
    grid = [*"AAABBBCCCDBA", *([None] * 48)]
    assert [v.rule for v in grid_violations("x", grid, {}, False)] == ["run count"]


# -- constants and the written rules -----------------------------------------------------------


MARKER = re.compile(r"^# (ASSUMPTION \(R6\)|STATED|RULING \(R3\)|DERIVED)", re.MULTILINE)


def test_every_constant_carries_a_source_marker() -> None:
    text = Path("tools/apcy/blueprint_constants.py").read_text(encoding="utf-8")
    unmarked = []
    for block in text.split("\n\n"):
        names = re.findall(r"^([A-Z][A-Z0-9_]+)\s*(?::[^=\n]+)?=", block, re.MULTILINE)
        if names and not MARKER.search(block):
            unmarked += names
    assert unmarked == []


def test_assumptions_are_marked_as_assumptions() -> None:
    text = Path("tools/apcy/blueprint_constants.py").read_text(encoding="utf-8")
    for name in ("UNIT_TARGETS", "SET_SIZE_RANGE", "STIMULUS_MIX", "DIFFICULTY_SPLIT"):
        block = text.split(f"\n{name} =")[0].rsplit("\n\n", 1)[-1]
        assert "ASSUMPTION (R6)" in block, name
    assert "issues/1" in text
    assert "RULING (R3)" in text


def test_constants_mirror_the_written_rules() -> None:
    doc = Path("docs/drafting/blueprint-rules.md").read_text(encoding="utf-8")
    mix = K.STIMULUS_MIX
    assert (
        f"logs {mix['log']}; configuration or tables {mix['config-table']}; "
        f"messages or documents {mix['message-document']}; "
        f"command or crypto output {mix['command-output']}; figures {mix['figure']}"
    ) in doc
    assert f"stem-only or one-sentence scenario {mix['stem-only']}" in doc
    assert f"Exactly {K.SET_COUNT} sets of {K.SET_SIZE_RANGE[0]}–{K.SET_SIZE_RANGE[1]}" in doc
    assert f"{K.SET_QUESTION_RANGE[0]}–{K.SET_QUESTION_RANGE[1]} questions in sets" in doc
    assert f"No cluster owns more than {K.CLUSTER_SLOT_CAP} slots" in doc
    assert f"at most {K.TIMING_BUDGET_SECONDS:,}" in doc
    assert "/".join(map(str, K.FRQ_STANDARD_SPLIT)) in doc
    assert sum(K.UNIT_TARGETS.values()) == K.QUESTIONS
    assert sum(K.STIMULUS_MIX.values()) == K.QUESTIONS
    assert sum(K.DIFFICULTY_SPLIT.values()) == K.QUESTIONS


def test_full_batch_constants_are_consistent() -> None:
    assert K.EXAMS * K.QUESTIONS == K.BATCH_STANDALONE_SLOTS + K.BATCH_SET_SLOTS
    assert K.KEYS_PER_LETTER * len(K.OPTION_LETTERS) == K.QUESTIONS
    assert sum(K.FRQ_STANDARD_SPLIT) == K.FRQ_POINTS_TOTAL
    assert len(K.FRQ_STANDARD_SPLIT) == len(K.FRQ_PARTS)


# -- the framework index -----------------------------------------------------------------------


def test_the_framework_index_is_read_for_lo_and_ek_ids() -> None:
    index = read_index(Path("specs/framework"))
    assert len(index.topic_unit) == 24
    assert len(index.lo_topic) == 79
    assert len(index.ek_lo) == 335
    assert default_index_path() == Path("specs/framework")


def test_the_fixture_index_is_used_when_the_framework_index_is_absent(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    assert default_index_path() == Path("blueprints/fixtures/index.yaml")


def test_the_fixture_index_is_shaped_like_the_framework() -> None:
    assert len(FIXTURE_INDEX.topic_unit) == 24
    assert len(FIXTURE_INDEX.lo_topic) == 40
    assert len(FIXTURE_INDEX.ek_lo) == 120


def test_check_with_no_blueprints_is_ok(tmp_path: Path) -> None:
    problems, notices, count = run_check([tmp_path], INDEX_PATH, VOCAB_PATH, 5)
    assert (problems, count) == ([], 0)
    assert any("nothing to check" in n for n in notices)


def test_a_blueprint_with_a_wrong_file_name_is_reported(tmp_path: Path) -> None:
    import shutil

    shutil.copy(FIXTURES / "fx-exam-1.yaml", tmp_path / "exam-2.yaml")
    problems, _, _ = run_check([tmp_path], INDEX_PATH, VOCAB_PATH, 1)
    assert any("file name" in p and "measured" in p and "limit" in p for p in problems)


def test_a_blueprint_that_breaks_the_schema_is_reported(tmp_path: Path) -> None:
    import yaml

    exams, _ = fresh()
    del exams[0]["slots"][0]["planned_key"]
    exams[0]["slots"][1]["extra"] = 1
    (tmp_path / "fx-exam-1.yaml").write_text(yaml.safe_dump(exams[0], sort_keys=False), "utf-8")
    problems, _, count = run_check([tmp_path], INDEX_PATH, VOCAB_PATH, 1)
    assert count == 0
    assert (
        f"{tmp_path / 'fx-exam-1.yaml'} slots[0].planned_key: schema: "
        "measured absent, limit a required field"
    ) in problems
    assert (
        f"{tmp_path / 'fx-exam-1.yaml'} slots[1]: schema: "
        "measured unknown field 'extra', limit documented fields only"
    ) in problems


# -- review fixes ----------------------------------------------------------------------------------


def test_the_rules_doc_states_the_period_window_and_the_difficulty_tolerance() -> None:
    doc = Path("docs/drafting/blueprint-rules.md").read_text(encoding="utf-8")
    assert "no repeating pattern of period p (2–6) spanning at least max(8, 2p)" in doc
    assert f"within ±{K.DIFFICULTY_TOLERANCE} of its target" in doc
    assert K.KEY_PERIOD_MIN_SPAN == 8 and K.KEY_PERIOD_RANGE == (2, 6)
    assert K.DIFFICULTY_TOLERANCE == 2
    constants = Path("tools/apcy/blueprint_constants.py").read_text(encoding="utf-8")
    assert "max(KEY_PERIOD_MIN_SPAN, 2p)" in constants
    assert "within this many of its target" in constants


@pytest.mark.parametrize(
    ("pattern", "flagged"),
    [
        ("ABCDAABCD", False),  # period 5 over 9 questions: the window is 10
        ("ABCDACABCDA", False),  # period 6 over 11 questions: the window is 12
        ("ABCDAABCDA", True),  # period 5 over 10
        ("ABCDACABCDAC", True),  # period 6 over 12
        ("ABABABAB", True),  # period 2 over 8
        ("ABABABA", False),
        ("ABCABCABC", True),  # period 3 over 9
        ("ABCABCAB", True),  # period 3 over 8
    ],
)
def test_periodic_patterns_follow_the_documented_window(pattern: str, flagged: bool) -> None:
    from apcy.keyrules import grid_violations

    grid: list[str | None] = [*pattern, *([None] * (K.QUESTIONS - len(pattern)))]
    found = [v for v in grid_violations("x", grid, {}, False) if v.rule == "periodic pattern"]
    assert bool(found) is flagged


def _write_blueprint(directory: Path, blueprint: dict[str, Any], name: str | None = None) -> None:
    import yaml

    stem = name or blueprint["exam"]
    (directory / f"{stem}.yaml").write_text(yaml.safe_dump(blueprint, sort_keys=False), "utf-8")


def test_an_exam_outside_one_to_five_fails(tmp_path: Path) -> None:
    exams, index = fresh()
    exams[1]["exam"] = "exam-6"
    _write_blueprint(tmp_path, exams[0])
    _write_blueprint(tmp_path, exams[1], "exam-6")
    problems, _, _ = run_check([tmp_path], INDEX_PATH, VOCAB_PATH, 2)
    assert any("exam-6" in p and "schema" in p and "limit" in p for p in problems)
    exams[1]["exam"] = "fx-exam-6"
    assert any(v.rule == "exam ids" for v in check_exam(exams[1], index, VOCAB))


def test_exam_ids_are_unique_one_namespace_and_within_the_batch() -> None:
    from apcy.blueprint import membership_violations

    assert membership_violations(["exam-1", "exam-2", "exam-3", "exam-4", "exam-5"], 5) == []
    assert membership_violations(["fx-exam-1", "fx-exam-4"], 2) == []
    found = membership_violations(["exam-1", "exam-2", "exam-3", "exam-4", "exam-4"], 5)
    assert [v.rule for v in found] == ["exam ids"]
    assert "2 blueprints" in found[0].measured
    mixed = membership_violations(["exam-1", "fx-exam-4"], 2)
    assert "fixture and real exam ids together" in str(mixed)
    assert "at most 1" in str(membership_violations(["fx-exam-1", "fx-exam-4"], 1))
    assert "at most 5" in str(membership_violations(["exam-1"], 6))


def test_exams_one_on_two_fixtures_is_not_skipped_silently(
    capsys: pytest.CaptureFixture[str],
) -> None:
    code = blueprint_main(["check", str(FIXTURES), "--index", str(INDEX_PATH), "--exams", "1"])
    assert code == 1
    assert "batch: exam ids: measured 2 blueprints, limit at most 1" in capsys.readouterr().err


def test_the_frq_split_rules_follow_the_exam_number() -> None:
    from apcy.blueprint import check_frq

    exams, index = fresh()
    frq = copy.deepcopy(exams[1]["frq"])
    frq["points_split"] = list(K.FRQ_STANDARD_SPLIT)
    assert any(v.rule == "FRQ split" for v in check_frq("exam-4", frq, index))
    assert any(v.rule == "FRQ split" for v in check_frq("fx-exam-4", frq, index))
    other = copy.deepcopy(exams[0]["frq"])
    other["points_split"] = [3, 3, 3, 3, 2]
    assert any(v.rule == "FRQ split" for v in check_frq("exam-2", other, index))
    assert not any(v.rule == "FRQ split" for v in check_frq("exam-5", other, index))


def test_a_stem_only_ai_slot_does_not_count() -> None:
    exams, index = fresh()
    assert [v for v in judge(exams, index) if v.rule == "AI-support count"] == []
    plain = [s for s in exams[0]["slots"] if s["stimulus_type"] == "stem-only"][:4]
    for s in plain:
        s["ai_support"] = "prompt-design"
    assert [v for v in judge(exams, index) if v.rule == "AI-support count"] == []
    for s in exams[0]["slots"]:
        if s["ai_support"] != "none" and s["stimulus_type"] != "stem-only":
            s["ai_support"] = "none"
    found = [v for v in judge(exams, index) if v.rule == "AI-support count"]
    assert found and "measured 0, limit 3 to 6" in str(found[0])


def test_frq_skill_letters_come_from_the_skills_file() -> None:
    from apcy.blueprint import check_frq

    exams, index = fresh()
    assert len(read_index(Path("specs/framework")).skills) == 16
    for source in (index, read_index(Path("specs/framework"))):
        frq = copy.deepcopy(exams[0]["frq"])
        frq["parts"][0]["skill"] = "3.Z"
        assert any(
            v.rule == "FRQ skill" and "3.Z" in str(v) for v in check_frq("exam-1", frq, source)
        )
        frq["parts"][0]["skill"] = "3.B"
        assert not [v for v in check_frq("exam-1", frq, source) if v.rule == "FRQ skill"]


def test_the_blueprint_schema_allows_only_the_documented_option_orders() -> None:
    exams, _ = fresh()
    assert K.OPTION_ORDERS == ("free", "natural-numeric", "alpha")
    from apcy.schemas import schema_errors

    exams[0]["slots"][0]["option_order"] = "fixed"
    assert any("option_order" in where for where, _ in schema_errors("blueprint", exams[0]))


def test_schema_failures_are_rule_diagnostics(tmp_path: Path) -> None:
    exams, _ = fresh()
    exams[0]["slots"][0]["option_order"] = "fixed"
    exams[0]["slots"][1]["difficulty"] = "easy-ish"
    exams[0]["skill_split"] = [20, 20]
    _write_blueprint(tmp_path, exams[0])
    problems, _, _ = run_check([tmp_path], INDEX_PATH, VOCAB_PATH, 1)
    assert len(problems) >= 3
    for problem in problems:
        assert ": schema: measured " in problem and ", limit " in problem
    assert any("slots[0].option_order: schema: measured 'fixed', limit enum" in p for p in problems)


def test_set_id_must_match_the_whole_exam_prefix() -> None:
    exams, index = fresh()
    for slot in slots_of(exams[0], set_id="fx-exam-1-s01"):
        slot["set_id"] = "fx-exam-1-shadow-s01"
    assert any(v.rule == "set id" for v in judge(exams, index))
