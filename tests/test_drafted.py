"""`apcy blueprint conform` and `apcy keys check` on drafted exams."""

from __future__ import annotations

import copy
import re
import shutil
from decimal import Decimal
from itertools import groupby, permutations
from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy import blueprint_constants as K
from apcy.blueprint import load_blueprint
from apcy.blueprint_cli import blueprint_main, keys_command
from apcy.drafted import (
    DraftedExam,
    blocks_text,
    conform,
    derive_stimulus_type,
    keys_check,
    load_drafted,
    natural_order_violations,
    numeric_value,
    reading_load,
    reading_mean_violations,
    timing_seconds,
)
from apcy.verify.helpers.firewall import parse_packet
from apcy.yamlio import load_yaml

FIXTURES = Path("blueprints/fixtures")
SAMPLE_WORDS = "alpha bravo charlie delta echo foxtrot golf hotel india juliet".split()

STIMULUS_BLOCKS: dict[str, list[dict[str, Any]]] = {
    "log": [{"type": "log", "rows": [{"n": 1, "text": "row one words"}]}],
    "config-table": [{"type": "table", "columns": ["k", "v"], "rows": [["a", "b"]]}],
    "message-document": [
        {
            "type": "message",
            "headers": [{"name": "From", "value": "ops"}],
            "body": [{"type": "paragraph", "text": "message body words"}],
        }
    ],
    "command-output": [{"type": "code", "variant": "terminal", "text": "$ run it"}],
    "figure": [{"type": "figure", "src": "figures/x.svg", "alt": "a network diagram"}],
}
NATURAL_OPTIONS = {
    "natural-numeric": ["10", "20", "30", "40"],
    "alpha": ["alpha", "bravo", "charlie", "delta"],
}


def paragraph(words: int, tag: str = "w") -> list[dict[str, Any]]:
    return [{"type": "paragraph", "text": " ".join(f"{tag}{n}" for n in range(words))}]


def write_exam(
    root: Path,
    blueprint: dict[str, Any],
    pad: int = 100,
    seconds: int = 70,
    skip: tuple[int, ...] = (),
    stimulus_words: int = 0,
) -> Path:
    """Write one drafted exam whose items follow the blueprint's slots."""
    exam = root / blueprint["exam"]
    (exam / "items").mkdir(parents=True)
    (exam / "stimuli").mkdir()
    written: set[str] = set()
    for slot in blueprint["slots"]:
        number = slot["number"]
        if number in skip:
            continue
        kind = slot["stimulus_type"]
        stimulus: Any = None
        if slot["set_id"] is not None:
            stimulus = {"ref": slot["set_id"]}
            if slot["set_id"] not in written:
                written.add(slot["set_id"])
                blocks = copy.deepcopy(STIMULUS_BLOCKS[kind])
                if stimulus_words:
                    blocks.append(paragraph(stimulus_words, "s")[0])
                record = {"id": slot["set_id"], "title": "t", "kind": "mixed", "blocks": blocks}
                (exam / "stimuli" / f"{slot['set_id']}.yaml").write_text(yaml.safe_dump(record))
        elif kind != "stem-only":
            stimulus = {"blocks": copy.deepcopy(STIMULUS_BLOCKS[kind])}
        order = slot["option_order"]
        texts = NATURAL_OPTIONS.get(order, [f"option {n}" for n in "ABCD"])
        item = {
            "schema_version": 1,
            "id": f"{blueprint['exam']}-q{number:02d}",
            "exam": blueprint["exam"],
            "number": number,
            "set_id": slot["set_id"],
            "unit": slot["unit"],
            "topic": slot["topic"],
            "lo": slot["lo"],
            "ek": slot["ek"],
            "skill_category": int(slot["skill"][0]),
            "skill": slot["skill"],
            "ai_support": slot["ai_support"],
            "stimulus": stimulus,
            "stem": paragraph(pad),
            "options": {
                letter: [{"type": "paragraph", "text": text}]
                for letter, text in zip("ABCD", texts, strict=True)
            },
            "key": slot["planned_key"],
            "option_order": K.ITEM_OPTION_ORDER[order],
            "difficulty": slot["difficulty"],
            "est_seconds": seconds,
        }
        (exam / "items" / f"q{number:02d}.yaml").write_text(yaml.safe_dump(item, sort_keys=False))
    return exam


def edit_item(exam: Path, number: int, change: Any) -> None:
    path = exam / "items" / f"q{number:02d}.yaml"
    data = load_yaml(path)
    change(data)
    path.write_text(yaml.safe_dump(data, sort_keys=False))


@pytest.fixture
def blueprints() -> list[dict[str, Any]]:
    loaded = []
    for name in ("fx-exam-1", "fx-exam-4"):
        data, errors = load_blueprint(FIXTURES / f"{name}.yaml")
        assert errors == [] and data is not None
        loaded.append(data)
    return loaded


def conform_messages(exam: Path, blueprint: dict[str, Any], complete: bool = False) -> list[str]:
    violations, _ = conform(load_drafted(exam), blueprint, complete)
    return [str(v) for v in violations]


def slot_where(blueprint: dict[str, Any], **match: Any) -> dict[str, Any]:
    return next(s for s in blueprint["slots"] if all(s[k] == v for k, v in match.items()))


# -- conform -------------------------------------------------------------------------------------


def test_a_matching_exam_conforms_in_full(tmp_path: Path, blueprints: list[dict[str, Any]]) -> None:
    exam = write_exam(tmp_path, blueprints[0])
    assert conform_messages(exam, blueprints[0], complete=True) == []


@pytest.mark.parametrize(
    ("field", "change"),
    [
        ("key", lambda d: d.update(key="A" if d["key"] != "A" else "B")),
        ("skill", lambda d: d.update(skill="3.A" if d["skill"] != "3.A" else "3.B")),
        ("lo", lambda d: d.update(lo="5.5.A")),
        (
            "difficulty",
            lambda d: d.update(difficulty="hard" if d["difficulty"] != "hard" else "easy"),
        ),
        ("ai_support", lambda d: d.update(ai_support="prompt-design")),
        ("unit", lambda d: d.update(unit="1" if d["unit"] != "1" else "2")),
        ("topic", lambda d: d.update(topic="5.5")),
        ("set_id", lambda d: d.update(set_id="fx-exam-1-s09")),
        (
            "option_order",
            lambda d: d.update(option_order="fixed" if d["option_order"] == "free" else "free"),
        ),
    ],
)
def test_conform_names_the_item_and_the_field(
    tmp_path: Path, blueprints: list[dict[str, Any]], field: str, change: Any
) -> None:
    exam = write_exam(tmp_path, blueprints[0])
    edit_item(exam, 1, change)
    found = [m for m in conform_messages(exam, blueprints[0]) if f"slot match ({field})" in m]
    assert len(found) == 1
    assert found[0].startswith("fx-exam-1-q01: slot match")
    assert "measured" in found[0] and "limit" in found[0] and "slot 1" in found[0]


def test_conform_fails_on_a_different_stimulus_type(
    tmp_path: Path, blueprints: list[dict[str, Any]]
) -> None:
    exam = write_exam(tmp_path, blueprints[0])
    number = slot_where(blueprints[0], stimulus_type="stem-only", set_id=None)["number"]
    edit_item(exam, number, lambda d: d.update(stimulus={"blocks": STIMULUS_BLOCKS["figure"]}))
    found = conform_messages(exam, blueprints[0])
    assert any(
        f"fx-exam-1-q{number:02d}: slot match (stimulus_type): measured 'figure', limit 'stem-only'"
        in m
        for m in found
    )


def test_conform_fails_on_a_set_stimulus_that_is_missing(
    tmp_path: Path, blueprints: list[dict[str, Any]]
) -> None:
    exam = write_exam(tmp_path, blueprints[0])
    (exam / "stimuli" / "fx-exam-1-s01.yaml").unlink()
    found = conform_messages(exam, blueprints[0])
    assert any("stimulus_type" in m and "fx-exam-1-s01" in m for m in found)


def test_a_natural_numeric_key_off_its_planned_position_says_not_to_reorder(
    tmp_path: Path, blueprints: list[dict[str, Any]]
) -> None:
    exam = write_exam(tmp_path, blueprints[0])
    number = slot_where(blueprints[0], option_order="natural-numeric")["number"]
    planned = blueprints[0]["slots"][number - 1]["planned_key"]
    other = "A" if planned != "A" else "B"
    edit_item(exam, number, lambda d: d.update(key=other))
    found = [m for m in conform_messages(exam, blueprints[0]) if "slot match (key)" in m]
    assert len(found) == 1
    assert f"measured {other!r}, limit {planned!r} (slot {number} planned_key)" in found[0]
    assert "change the distractor values or request a slot change" in found[0]
    assert "do not reorder the options" in found[0]


def test_a_free_slot_key_mismatch_has_no_reorder_hint(
    tmp_path: Path, blueprints: list[dict[str, Any]]
) -> None:
    exam = write_exam(tmp_path, blueprints[0])
    number = slot_where(blueprints[0], option_order="free")["number"]
    planned = blueprints[0]["slots"][number - 1]["planned_key"]
    edit_item(exam, number, lambda d: d.update(key="A" if planned != "A" else "B"))
    found = [m for m in conform_messages(exam, blueprints[0]) if "slot match (key)" in m]
    assert len(found) == 1 and "reorder" not in found[0]


def test_an_item_without_a_slot_fails(tmp_path: Path, blueprints: list[dict[str, Any]]) -> None:
    exam = write_exam(tmp_path, blueprints[0])
    path = exam / "items" / "q61.yaml"
    path.write_text((exam / "items" / "q01.yaml").read_text().replace("number: 1", "number: 61"))
    found = conform_messages(exam, blueprints[0])
    assert any("slot match (slot): measured question 61" in m for m in found)


def test_empty_slots_warn_before_assembly_and_fail_with_complete(
    tmp_path: Path, blueprints: list[dict[str, Any]], capsys: pytest.CaptureFixture[str]
) -> None:
    exam = write_exam(tmp_path, blueprints[0], skip=(5, 6))
    path = str(tmp_path / "blueprint.yaml")
    Path(path).write_text(yaml.safe_dump(blueprints[0], sort_keys=False))
    args = ["conform", str(exam), "--blueprint", path]
    assert blueprint_main(args) == 0
    assert "warning: fx-exam-1: 2 of 60 slots have no item yet" in capsys.readouterr().out
    assert blueprint_main([*args, "--complete"]) == 1
    err = capsys.readouterr().err
    assert "fx-exam-1 slot 5: slots filled: measured no item, limit an item" in err
    assert "fx-exam-1 slot 6" in err


def test_conform_uses_the_blueprint_named_after_the_exam_directory(
    tmp_path: Path, blueprints: list[dict[str, Any]], capsys: pytest.CaptureFixture[str]
) -> None:
    exam = write_exam(tmp_path, blueprints[0])
    (tmp_path / "bp").mkdir()
    (tmp_path / "bp" / "fx-exam-1.yaml").write_text(yaml.safe_dump(blueprints[0], sort_keys=False))
    code = blueprint_main(
        ["conform", str(exam), "--blueprints", str(tmp_path / "bp"), "--complete"]
    )
    assert code == 0, capsys.readouterr().err
    code = blueprint_main(["conform", str(exam), "--blueprints", str(tmp_path / "missing")])
    assert code == 1
    assert "blueprint not found" in capsys.readouterr().err


# -- reading load and timing -------------------------------------------------------------------


def test_a_shared_stimulus_is_counted_once(
    tmp_path: Path, blueprints: list[dict[str, Any]]
) -> None:
    blueprint = blueprints[0]
    plain = reading_load(load_drafted(write_exam(tmp_path / "plain", blueprint, pad=90)))
    extra = 100
    shared = write_exam(tmp_path / "shared", blueprint, pad=90, stimulus_words=extra)
    sets = {s["set_id"] for s in blueprint["slots"] if s["set_id"]}
    members = sum(1 for s in blueprint["slots"] if s["set_id"])
    assert members > len(sets)
    # One copy of the added words per set, not one per set question.
    assert reading_load(load_drafted(shared)) == plain + len(sets) * extra
    assert reading_load(load_drafted(shared)) < plain + members * extra


def test_the_reading_load_limits_apply(tmp_path: Path, blueprints: list[dict[str, Any]]) -> None:
    low, high = K.READING_WORDS_RANGE
    quiet = write_exam(tmp_path / "a", blueprints[0], pad=10)
    found = conform_messages(quiet, blueprints[0])
    assert found == []  # a partly drafted exam only has the upper limit
    found = conform_messages(quiet, blueprints[0], complete=True)
    assert [m for m in found if "reading load" in m and f"limit {low} to {high}" in m]
    loud = write_exam(tmp_path / "b", blueprints[0], pad=140)
    found = conform_messages(loud, blueprints[0])
    assert [m for m in found if "fx-exam-1: reading load: measured" in m and "words, limit" in m]


def test_a_shared_stimulus_that_counted_twice_would_break_the_limit(
    tmp_path: Path, blueprints: list[dict[str, Any]]
) -> None:
    """The exam is inside the limit counting each stimulus once and over it counting twice."""
    low, high = K.READING_WORDS_RANGE
    blueprint = blueprints[0]
    base = reading_load(load_drafted(write_exam(tmp_path / "base", blueprint, pad=96)))
    members = sum(1 for s in blueprint["slots"] if s["set_id"])
    sets = len({s["set_id"] for s in blueprint["slots"] if s["set_id"]})
    per_stimulus = 130
    exam_dir = write_exam(tmp_path / "big", blueprint, pad=96, stimulus_words=per_stimulus)
    once = reading_load(load_drafted(exam_dir))
    assert once == base + sets * per_stimulus
    assert low <= once <= high < once + (members - sets) * per_stimulus
    assert conform_messages(exam_dir, blueprint, complete=True) == []


def test_reading_load_counts_every_block_kind_once() -> None:
    from apcy.drafted import blocks_text

    blocks = [
        {"type": "paragraph", "text": ["see ", {"em": "this"}, " ", {"code": "x"}]},
        {"type": "list", "style": "ordered", "items": ["one two", "three"]},
        {"type": "table", "columns": ["a", "b"], "rows": [["c", "d"]], "caption": "cap tion"},
        {"type": "log", "rows": [{"n": 1, "text": "l1 l2"}]},
        {"type": "figure", "src": "figures/a.svg", "alt": "alt text"},
        {"type": "excerpt", "title": "T", "body": [{"type": "paragraph", "text": "p q"}]},
    ]
    assert len(blocks_text(blocks).split()) == 3 + 3 + 6 + 2 + 2 + 3


def test_timing_budget(tmp_path: Path, blueprints: list[dict[str, Any]]) -> None:
    ok = write_exam(tmp_path / "ok", blueprints[0], seconds=70)
    assert timing_seconds(load_drafted(ok)) == 4200
    assert not [m for m in conform_messages(ok, blueprints[0]) if "timing" in m]
    slow = write_exam(tmp_path / "slow", blueprints[0], seconds=80)
    found = [m for m in conform_messages(slow, blueprints[0]) if "timing budget" in m]
    assert found == [
        f"fx-exam-1: timing budget: measured 4800 seconds, limit at most {K.TIMING_BUDGET_SECONDS}"
    ]


def test_reading_load_stays_near_the_batch_mean() -> None:
    assert reading_mean_violations({"a": 6000, "b": 6100, "c": 5900}) == []
    found = reading_mean_violations({"a": 6000, "b": 6000, "c": 7000})
    assert [v.where for v in found] == ["c"]
    assert "measured 7000 words against a mean of 6333" in str(found[0])
    assert "limit within 8% of the mean" in str(found[0])
    assert reading_mean_violations({"a": 1}) == []


def test_conform_complete_checks_the_reading_mean_across_exams(
    tmp_path: Path, blueprints: list[dict[str, Any]], capsys: pytest.CaptureFixture[str]
) -> None:
    exams = [write_exam(tmp_path, b, pad=pad) for b, pad in zip(blueprints, (86, 106), strict=True)]
    (tmp_path / "bp").mkdir()
    for blueprint in blueprints:
        (tmp_path / "bp" / f"{blueprint['exam']}.yaml").write_text(
            yaml.safe_dump(blueprint, sort_keys=False)
        )
    args = ["conform", *map(str, exams), "--blueprints", str(tmp_path / "bp")]
    loads = [reading_load(load_drafted(exam)) for exam in exams]
    assert all(K.READING_WORDS_RANGE[0] <= words <= K.READING_WORDS_RANGE[1] for words in loads)
    # Two of five exams are not the full batch: the mean is not judged yet.
    assert blueprint_main([*args, "--complete"]) == 0
    out = capsys.readouterr().out
    assert "2 of 5 exams: reading-load mean not checked" in out
    assert blueprint_main([*args, "--complete", "--exams", "2"]) == 1
    err = capsys.readouterr().err
    assert err.count("reading load mean") == 2
    assert "reading load: measured" not in err


def test_more_exam_directories_than_the_batch_holds_is_an_error(
    tmp_path: Path, blueprints: list[dict[str, Any]], capsys: pytest.CaptureFixture[str]
) -> None:
    exams = [write_exam(tmp_path, b) for b in blueprints]
    (tmp_path / "bp").mkdir()
    for blueprint in blueprints:
        (tmp_path / "bp" / f"{blueprint['exam']}.yaml").write_text(
            yaml.safe_dump(blueprint, sort_keys=False)
        )
    args = ["conform", *map(str, exams), "--blueprints", str(tmp_path / "bp"), "--exams", "1"]
    assert blueprint_main(args) == 1
    assert "batch: exam ids: measured 2 exams, limit at most 1" in capsys.readouterr().err


# -- stimulus type -----------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("stimulus", "expected"),
    [
        (None, "stem-only"),
        ({"blocks": [{"type": "paragraph", "text": "one sentence"}]}, "stem-only"),
        ({"blocks": STIMULUS_BLOCKS["log"]}, "log"),
        ({"blocks": STIMULUS_BLOCKS["config-table"]}, "config-table"),
        ({"blocks": [{"type": "code", "text": "port 22"}]}, "config-table"),
        ({"blocks": STIMULUS_BLOCKS["command-output"]}, "command-output"),
        ({"blocks": STIMULUS_BLOCKS["message-document"]}, "message-document"),
        ({"blocks": [{"type": "excerpt", "title": "t", "body": []}]}, "message-document"),
        ({"blocks": STIMULUS_BLOCKS["figure"]}, "figure"),
        (
            {"blocks": [*STIMULUS_BLOCKS["log"], *STIMULUS_BLOCKS["figure"]]},
            "figure",
        ),
        (
            {"blocks": [*STIMULUS_BLOCKS["command-output"], *STIMULUS_BLOCKS["message-document"]]},
            "command-output",
        ),
    ],
)
def test_stimulus_type_is_derived_from_the_exhibit(stimulus: Any, expected: str) -> None:
    from apcy.drafted import DraftedExam

    exam = DraftedExam(Path("x"))
    assert derive_stimulus_type({"stimulus": stimulus}, exam) == expected


def test_a_shared_prose_stimulus_is_a_document() -> None:
    from apcy.drafted import DraftedExam

    exam = DraftedExam(
        Path("x"), stimuli={"s": {"blocks": [{"type": "paragraph", "text": "long"}]}}
    )
    assert derive_stimulus_type({"stimulus": {"ref": "s"}}, exam) == "message-document"
    assert derive_stimulus_type({"stimulus": {"ref": "gone"}}, exam) is None


# -- natural order and keys --------------------------------------------------------------------


def make_item(options: list[str]) -> dict[str, Any]:
    return {
        "options": {
            letter: [{"type": "paragraph", "text": text}] for letter, text in zip("ABCD", options)
        }
    }


@pytest.mark.parametrize(
    ("options", "ok"),
    [
        (["22", "80", "443", "8080"], True),
        (["22 (SSH)", "80 (HTTP)", "443 (HTTPS)", "3389 (RDP)"], True),
        (["1,024 bytes", "2,048 bytes", "4,096 bytes", "65,536 bytes"], True),
        (["10.0.0.9", "10.0.0.10", "10.0.1.1", "10.1.0.0"], True),
        (["0.5", "0.75", "1", "1.5"], True),
        ([f"The report is {n} pages long." for n in range(2, 6)], True),
        (["644", "640", "600", "755"], False),
        (["22", "22", "80", "443"], False),
        (["80", "22", "443", "8080"], False),
        (["none", "22", "80", "443"], False),
    ],
)
def test_natural_numeric_options_must_ascend(options: list[str], ok: bool) -> None:
    found = natural_order_violations("q", make_item(options), "natural-numeric")
    assert (found == []) is ok
    if not ok:
        assert found[0].rule == "natural order"
        assert "measured" in str(found[0]) and "limit" in str(found[0])


def test_exam_3_packet_sources_ascend_in_letter_order() -> None:
    bp = load_yaml(Path("blueprints/exam-3.yaml"))
    item = load_yaml(Path("exams/exam-3/items/q15.yaml"))
    assert slot_where(bp, number=15)["option_order"] == "natural-numeric"
    assert (item["option_order"], item["key"]) == ("fixed", "A")
    packets = [parse_packet(blocks_text(item["options"][k]), whole=True) for k in "ABCD"]
    sources = [p.source for p in packets]
    assert [str(a) for a in sources] == ["10.53.6.57", "10.53.6.74", "10.53.6.126", "10.53.8.91"]
    assert sources == sorted(sources)


def test_exam_3_keys_check_rejects_swapped_packet_distractors(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    exam = tmp_path / "exam-3"
    shutil.copytree("exams/exam-3/items", exam / "items")
    command = ["check", "--complete", str(exam)]
    assert keys_command(command) == 0
    capsys.readouterr()

    def swap_distractors(item: dict[str, Any]) -> None:
        options = item["options"]
        options["B"], options["C"] = options["C"], options["B"]

    edit_item(exam, 15, swap_distractors)
    assert keys_command(command) == 1
    err = capsys.readouterr().err
    assert "exam-3-q15: natural order:" in err
    assert "apcy keys check: 1 problem(s)" in err


PACKETS = [
    f"Outbound UDP port 65535 from {address} to 192.0.2.1"
    for address in ("10.9.9.9", "10.9.9.10", "10.9.10.1", "10.10.0.1")
]


@pytest.mark.parametrize(
    "options",
    [
        PACKETS,
        [
            f"Inbound TCP port 0 from {address} to 192.0.2.1"
            for address in ("10.255.255.255", "172.16.0.1", "172.16.0.10", "192.0.2.2")
        ],
    ],
)
def test_packet_sources_compare_all_octets_numerically(options: list[str]) -> None:
    for order in permutations(options):
        found = natural_order_violations("q", make_item(list(order)), "natural-numeric")
        assert (found == []) is (list(order) == options)


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("Outbound", "Inbound"),
        ("UDP", "TCP"),
        ("65535", "53"),
        ("192.0.2.1", "192.0.2.2"),
        ("10.9.9.9", "10.9.9.10"),
        ("10.9.9.9", "10.9.9.09"),
        ("10.9.9.9", "10.9.8.256"),
        ("10.9.9.9", "10.9.9"),
        ("10.9.9.9", "10.9.9.9 or 10.9.9.8"),
        ("10.9.9.9", "2001:db8::1"),
        (PACKETS[0], "10.9.9.9"),
        (PACKETS[0], "Sample 1 from 00:00"),
    ],
)
def test_packet_options_must_differ_only_in_source(old: str, new: str) -> None:
    options = [PACKETS[0].replace(old, new), *PACKETS[1:]]
    found = natural_order_violations("q", make_item(options), "natural-numeric")
    assert [v.rule for v in found] == ["natural order"]


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("192.0.2.1", "192.0.2.256"),
        ("192.0.2.1", "2001:db8::1"),
        (" to 192.0.2.1", ""),
        ("192.0.2.1", "192.0.2.1 via 192.0.2.2"),
        ("port 65535 ", ""),
        ("65535", "65536"),
        ("65535", "053"),
        ("65535", "+53"),
        ("UDP", "ALL"),
        ("Outbound", "Both"),
    ],
)
def test_packet_constants_must_be_valid_even_when_identical(old: str, new: str) -> None:
    options = [packet.replace(old, new) for packet in PACKETS]
    found = natural_order_violations("q", make_item(options), "natural-numeric")
    assert [v.rule for v in found] == ["natural order"]


@pytest.mark.parametrize("fields", ["port {} from unknown to unknown", "{} from unknown", "{}"])
def test_incomplete_packets_cannot_pass_as_single_numbers(fields: str) -> None:
    options = [f"Inbound TCP {fields.format(n)}" for n in range(1, 5)]
    found = natural_order_violations("q", make_item(options), "natural-numeric")
    assert [v.rule for v in found] == ["natural order"]


def test_exam_3_keys_check_rejects_the_old_radio_order() -> None:
    exam = load_drafted(Path("exams/exam-3"))
    bp = load_yaml(Path("blueprints/exam-3.yaml"))
    item = exam.items[51]
    assert slot_where(bp, number=51)["option_order"] == "natural-numeric"
    assert (item["option_order"], item["key"]) == ("fixed", "B")
    assert keys_check([(exam, bp)], complete=True) == ([], [])

    # Restore radios 4, 1, 2, 3 without changing the key or the plan.
    item["options"] = {k: item["options"][old] for k, old in zip("ABCD", "DABC", strict=True)}
    found, _ = keys_check([(exam, bp)], complete=True)
    assert [(v.where, v.rule) for v in found] == [("exam-3-q51", "natural order")]


@pytest.mark.parametrize("number", [28, 43, 44, 55])
def test_keys_check_accepts_only_the_numeric_order_of_printed_pairs(number: int) -> None:
    path = Path("exams/exam-5")
    item = load_yaml(path / "items" / f"q{number}.yaml")
    options = item["options"]

    def printed_numbers(letter: str) -> tuple[int, ...]:
        return tuple(map(int, re.findall(r"[0-9]+", blocks_text(options[letter]))))

    # Derive the ordered copy from the printed fields, independent of the current grid.
    ordered = tuple(sorted(options, key=printed_numbers))
    for order in permutations(ordered):
        remapped = dict(zip(K.OPTION_LETTERS, (options[old] for old in order), strict=True))
        key = K.OPTION_LETTERS[order.index(item["key"])]
        draft = {**item, "options": remapped, "key": key, "option_order": "fixed"}
        exam = DraftedExam(path, items={number: draft})
        slot = {
            "number": number,
            "set_id": item["set_id"],
            "planned_key": key,
            "option_order": "natural-numeric",
        }
        found, _ = keys_check([(exam, {"slots": [slot]})], complete=False)
        assert [v.rule for v in found] == ([] if order == ordered else ["natural order"])


SAMPLES = [
    "Sample 9 from 00:00",
    "Sample 9 from 23:59",
    "Sample 10 from 01:00",
    "Sample 100 from 00:01",
]
INTERVALS = [
    "After 00:00 and by 00:01 — possible tampering with file.txt",
    "After 00:00 and by 23:59 — approved update to notes.csv",
    "After 00:01 and by 01:00 — approved update to file.txt",
    "After 12:59 and by 13:00 — possible tampering with notes.csv",
]
REPORTS = [
    "The 00:00 report is 9 minutes early.",
    "The 00:00 report is 10 minutes early.",
    "The 00:01 report is 1 minute late.",
    "The 23:59 report is 2 minutes late.",
]
COST_PAIRS = [(9, 9), (9, 10), (10, 0), (10, "1,000")]
COSTS = [
    f"Coverage costs ${local} with local checks alone and ${plan} with the plan."
    for local, plan in COST_PAIRS
]
COMPACT_COSTS = [f"(${local}, ${plan})" for local, plan in COST_PAIRS]


@pytest.mark.parametrize("options", [SAMPLES, INTERVALS, REPORTS, COSTS, COMPACT_COSTS])
def test_numeric_pairs_compare_both_fields_as_numbers(options: list[str]) -> None:
    for order in permutations(options):
        found = natural_order_violations("q", make_item(list(order)), "natural-numeric")
        assert (found == []) is (list(order) == options)


@pytest.mark.parametrize(
    ("options", "old", "new"),
    [
        (SAMPLES, "9", "0"),
        (SAMPLES, "9", "09"),
        (SAMPLES, "9", "+9"),
        (SAMPLES, "00:00", "0:00"),
        (SAMPLES, "00:00", "00:60"),
        (SAMPLES, "00:00", "00:00 UTC"),
        (INTERVALS, "00:00", "00:01"),
        (INTERVALS, "00:00", "00:02"),
        (INTERVALS, "00:01", "24:00"),
        (INTERVALS, "00:00", "00:60"),
        (INTERVALS, "possible tampering with", "proven tampering with"),
        (INTERVALS, "file.txt", "file.txt at 00:03"),
        (INTERVALS, "file.txt", ""),
        (REPORTS, "00:00", "24:00"),
        (REPORTS, "9", "0"),
        (REPORTS, "9", "1"),
        (REPORTS, "minutes", "minute"),
        (REPORTS, "minutes", "hours"),
        (REPORTS, "early.", "early or late."),
        (REPORTS, "9 minutes early.", "on time."),
        (COSTS, "$9", "$-9"),
        (COSTS, "$9", "$09"),
        (COSTS, "and $9", "and 9"),
        (COSTS, "and $9", "and $1,00"),
        (COSTS, "and $9", "and $9.50"),
        (COSTS, "plan.", "plan plus $1."),
        (COMPACT_COSTS, "$9", "$-9"),
        (COMPACT_COSTS, "$9", "$09"),
        (COMPACT_COSTS, ", $9", ", 9"),
        (COMPACT_COSTS, ", $9", ", $1,00"),
        (COMPACT_COSTS, ", $9", ", $9.50"),
        (COMPACT_COSTS, ", $9", ", $9, $10"),
        (COMPACT_COSTS, ", $9", ""),
        (COMPACT_COSTS, ")", ") per file"),
    ],
)
def test_invalid_numeric_pair_fields_fail(options: list[str], old: str, new: str) -> None:
    changed = [options[0].replace(old, new, 1), *options[1:]]
    found = natural_order_violations("q", make_item(changed), "natural-numeric")
    assert [v.rule for v in found] == ["natural order"]
    assert "option A" in found[0].measured


@pytest.mark.parametrize(
    "options",
    [
        [SAMPLES[0], SAMPLES[0], *SAMPLES[2:]],
        [INTERVALS[0], INTERVALS[0].replace("file.txt", "other.txt"), *INTERVALS[2:]],
        [REPORTS[0], REPORTS[0].replace("early", "late"), *REPORTS[2:]],
        [*COSTS[:3], COSTS[2]],
        [*COSTS[:2], COSTS[3], COSTS[3].replace("1,000", "1000")],
        [*COMPACT_COSTS[:2], COMPACT_COSTS[3], COMPACT_COSTS[3].replace("1,000", "1000")],
        [COSTS[0], *COMPACT_COSTS[1:]],
        ["1", *COMPACT_COSTS[1:]],
        [f"(${n}, )" for n in range(1, 5)],
        [f"(, ${n})" for n in range(1, 5)],
        [f"(${n},  $4)" for n in range(1, 5)],
        [f"(${n}, $4)." for n in range(1, 5)],
        ["1", *SAMPLES[1:]],
        [SAMPLES[0], *COSTS[1:]],
        [INTERVALS[0], *REPORTS[1:]],
        [f"Sample {n} from unknown" for n in range(1, 5)],
        [f"Sample {n} from" for n in range(1, 5)],
        [f"Coverage costs ${n} with local checks alone and" for n in range(1, 5)],
        [f"{n} and {n + 1} minutes" for n in range(1, 5)],
    ],
)
def test_numeric_pairs_reject_ties_and_mixed_or_ambiguous_forms(options: list[str]) -> None:
    found = natural_order_violations("q", make_item(options), "natural-numeric")
    assert [v.rule for v in found] == ["natural order"]


def test_numeric_value_reads_the_first_number() -> None:
    assert numeric_value("port 443 open") == (443.0,)
    assert numeric_value("1,024") == (1024.0,)
    assert numeric_value("10.0.0.1") == (10.0, 0.0, 0.0, 1.0)
    assert numeric_value("none") is None


@pytest.mark.parametrize(
    ("options", "ok"),
    [
        (["Alpha", "bravo", "Charlie", "delta"], True),
        (["bravo", "alpha", "charlie", "delta"], False),
        (["alpha", "alpha", "charlie", "delta"], False),
    ],
)
def test_alpha_options_must_be_alphabetical(options: list[str], ok: bool) -> None:
    assert (natural_order_violations("q", make_item(options), "alpha") == []) is ok


def test_keys_check_fails_on_descending_numeric_options(
    tmp_path: Path, blueprints: list[dict[str, Any]], capsys: pytest.CaptureFixture[str]
) -> None:
    exam = write_exam(tmp_path, blueprints[0])
    path = str(tmp_path / "bp.yaml")
    Path(path).write_text(yaml.safe_dump(blueprints[0], sort_keys=False))
    assert keys_command(["check", str(exam), "--blueprint", path]) == 0
    capsys.readouterr()
    number = slot_where(blueprints[0], option_order="natural-numeric")["number"]

    def reverse(data: dict[str, Any]) -> None:
        data["options"] = dict(zip("ABCD", reversed(list(data["options"].values())), strict=True))

    edit_item(exam, number, reverse)
    assert keys_command(["check", str(exam), "--blueprint", path]) == 1
    err = capsys.readouterr().err
    assert f"fx-exam-1-q{number:02d}: natural order: measured A='40', B='30', C='20', D='10'" in err
    assert "limit numbers ascending from A to D" in err


def test_keys_check_fails_on_an_alpha_order_break(
    tmp_path: Path, blueprints: list[dict[str, Any]]
) -> None:
    exam = write_exam(tmp_path, blueprints[0])
    number = slot_where(blueprints[0], option_order="alpha")["number"]
    edit_item(
        exam,
        number,
        lambda d: d.update(
            options=dict(zip("ABCD", reversed(list(d["options"].values())), strict=True))
        ),
    )
    violations, _ = keys_check([(load_drafted(exam), blueprints[0])], False)
    assert [v.rule for v in violations if v.where.endswith(f"q{number:02d}")][0] == "natural order"


def test_keys_check_fails_when_a_key_is_not_the_planned_key(
    tmp_path: Path, blueprints: list[dict[str, Any]]
) -> None:
    exam = write_exam(tmp_path, blueprints[0])
    number = slot_where(blueprints[0], option_order="natural-numeric")["number"]
    planned = blueprints[0]["slots"][number - 1]["planned_key"]
    edit_item(exam, number, lambda d: d.update(key="C" if planned != "C" else "D"))
    violations, _ = keys_check([(load_drafted(exam), blueprints[0])], False)
    found = [str(v) for v in violations if v.rule == "planned key"]
    assert len(found) == 1
    assert f"limit {planned} (slot {number} planned_key)" in found[0]
    assert "do not reorder the options" in found[0]


def test_keys_check_applies_the_pattern_rules_to_drafted_keys(
    tmp_path: Path, blueprints: list[dict[str, Any]]
) -> None:
    exam = write_exam(tmp_path, blueprints[0])
    for number in range(1, 6):
        edit_item(exam, number, lambda d: d.update(key="A"))
    violations, _ = keys_check([(load_drafted(exam), blueprints[0])], False)
    assert "run length" in {v.rule for v in violations}


def test_keys_check_counts_keys_only_when_complete(
    tmp_path: Path, blueprints: list[dict[str, Any]]
) -> None:
    exam = write_exam(tmp_path, blueprints[0], skip=(60,))
    drafted = load_drafted(exam)
    violations, warnings = keys_check([(drafted, blueprints[0])], False)
    assert violations == []
    assert warnings == ["fx-exam-1: 59 of 60 keys drafted; key counts not checked"]
    violations, _ = keys_check([(drafted, blueprints[0])], True)
    assert {v.rule for v in violations} >= {"slots filled", "key count"}
    count = next(v for v in violations if v.rule == "key count")
    assert "limit exactly 15" in str(count)


@pytest.mark.parametrize("flags", [[], ["--complete"]])
def test_current_exam_1_and_4_keys_are_clear(
    flags: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    assert keys_command(["check", *flags, "exams/exam-1", "exams/exam-4"]) == 0
    captured = capsys.readouterr()
    assert captured.err == ""
    assert captured.out == "apcy keys check: ok (2 exam(s))\n"


def test_exam_4_unit_4_key_concentration() -> None:
    exam = load_drafted(Path("exams/exam-4"))

    def concentration() -> tuple[int, int]:
        items = [exam.items[n] for n in sorted(exam.items)]
        topics = [item["key"] for item in items if item["topic"] in {"4.2", "4.4"}]
        unit = [item["key"] for item in items if item["unit"] == "4"]
        return topics.count("B"), max(len(list(run)) for _, run in groupby(unit))

    b_count, longest = concentration()
    assert b_count <= 5
    assert longest <= 2

    # Restoring the pre-#290 grid should reproduce both concentrations.
    for number, key in ((14, "B"), (16, "A"), (22, "B"), (57, "D")):
        exam.items[number]["key"] = key
    assert concentration() == (7, 6)


def old_exam_4_grid() -> tuple[DraftedExam, dict[str, Any]]:
    """Restore the pre-#276 keys and matching plan in memory."""
    exam = load_drafted(Path("exams/exam-4"))
    bp = load_yaml(Path("blueprints/exam-4.yaml"))
    for number, key in ((42, "C"), (45, "D")):
        exam.items[number]["key"] = key
        slot_where(bp, number=number)["planned_key"] = key
    return exam, bp


@pytest.mark.parametrize("flags", [[], ["--complete"]])
def test_key_run_warning_is_advisory_on_full_forms(
    flags: list[str], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # Q37 breaks the five Ds only in the judgment group.
    exam, bp = old_exam_4_grid()
    monkeypatch.setattr("apcy.blueprint_cli.load_drafted", lambda path: exam)
    monkeypatch.setattr("apcy.blueprint_cli.load_blueprint", lambda path: (bp, []))
    assert keys_command(["check", *flags, "exams/exam-4"]) == 0
    captured = capsys.readouterr()
    assert captured.err == ""
    assert captured.out.splitlines() == [
        'warning: exam-4: 5 consecutive D keys in "best" stems: '
        "exam-4-q36, exam-4-q45, exam-4-q51, exam-4-q52, exam-4-q53",
        "apcy keys check: ok (1 exam(s))",
    ]


def test_old_exam_1_run_merges_groups_and_keeps_hard_errors() -> None:
    exam = load_drafted(Path("exams/exam-1"))
    bp = load_yaml(Path("blueprints/exam-1.yaml"))
    for number in (29, 31, 34, 37, 39, 40):
        exam.items[number]["key"] = "C"
    violations, warnings = keys_check([(exam, bp)], True)
    assert {"planned key", "key count"} <= {v.rule for v in violations}
    assert warnings == [
        'exam-1: 6 consecutive C keys in "best" stems and judgment items: '
        "exam-1-q29, exam-1-q31, exam-1-q34, exam-1-q37, exam-1-q39, exam-1-q40"
    ]


def test_key_runs_use_printed_stems_and_independent_judgment_flags(
    tmp_path: Path, blueprints: list[dict[str, Any]]
) -> None:
    bp = blueprints[0]
    exam = load_drafted(write_exam(tmp_path, bp))
    exam.items = dict(reversed(exam.items.items()))
    numbers = [n for n in sorted(exam.items) if exam.items[n]["key"] == "A"][:6]
    for index, number in enumerate(numbers):
        item = exam.items[number]
        item["id"] = f"item-{index}"
        item["judgment"] = index < 4
        if index < 4:
            item["stem"] = [{"type": "paragraph", "text": ["Which is ", {"em": "BeSt"}, "?"]}]
    fifth = exam.items[numbers[4]]
    fifth["stem"] = [
        {"type": "paragraph", "text": "A bestseller"},
        {"type": "figure", "caption": "Map", "alt": "best", "src": "figures/best.svg"},
    ]
    fifth["stimulus"] = {"blocks": [{"type": "paragraph", "text": "best"}]}
    fifth["explanation"] = "best"
    assert keys_check([(exam, bp)], True) == ([], [])

    fifth["judgment"] = True
    judgment = "fx-exam-1: 5 consecutive A keys in judgment items: " + ", ".join(
        f"item-{i}" for i in range(5)
    )
    assert keys_check([(exam, bp)], True) == ([], [judgment])
    exam.items[numbers[5]]["stem"] = [{"type": "figure", "alt": "Best?", "src": "figures/map.svg"}]
    visible = 'fx-exam-1: 5 consecutive A keys in "best" stems: ' + ", ".join(
        f"item-{i}" for i in (0, 1, 2, 3, 5)
    )
    assert keys_check([(exam, bp)], True) == ([], [judgment, visible])


def test_multiple_judgment_runs_survive_an_unreadable_stem(
    tmp_path: Path, blueprints: list[dict[str, Any]]
) -> None:
    bp = blueprints[0]
    exam = load_drafted(write_exam(tmp_path, bp))
    exam.items[1]["stem"] = [{"type": "table", "rows": None}]
    # Two groups of A keys separated by one judgment item with a different key.
    first, second = (3, 6, 12, 18, 20), (27, 30, 33, 36, 41)
    for number in (*first, 21, *second):
        exam.items[number]["judgment"] = True
    violations, warnings = keys_check([(exam, bp)], True)
    assert violations == []
    assert warnings == [
        "fx-exam-1: 5 consecutive A keys in judgment items: "
        + ", ".join(exam.items[n]["id"] for n in run)
        for run in (first, second)
    ]


@pytest.mark.parametrize("invalid_key", [False, True])
def test_incomplete_key_grid_skips_run_warnings(invalid_key: bool) -> None:
    exam, bp = old_exam_4_grid()
    if invalid_key:
        exam.items[60]["key"] = "E"
    else:
        del exam.items[60]
    violations, warnings = keys_check([(exam, bp)], False)
    assert [v.rule for v in violations] == (["key letter"] if invalid_key else [])
    assert warnings == ["exam-4: 59 of 60 keys drafted; key counts not checked"]
    violations, warnings = keys_check([(exam, bp)], True)
    assert "slots filled" in {v.rule for v in violations}
    assert warnings == []


def test_keys_check_reports_the_distance_between_exams(
    tmp_path: Path, blueprints: list[dict[str, Any]]
) -> None:
    first = write_exam(tmp_path, blueprints[0])
    twin = copy.deepcopy(blueprints[1])
    for slot, source in zip(twin["slots"], blueprints[0]["slots"], strict=True):
        slot["planned_key"] = source["planned_key"]
    second = write_exam(tmp_path, twin)
    pairs = [(load_drafted(first), blueprints[0]), (load_drafted(second), twin)]
    violations, _ = keys_check(pairs, True)
    found = [str(v) for v in violations if v.rule == "cross-exam key distance"]
    assert found == [
        "fx-exam-1 and fx-exam-4: cross-exam key distance: "
        "measured 0 of 60 positions differ, limit at least 40"
    ]
    ok, _ = keys_check(
        [
            (load_drafted(first), blueprints[0]),
            (load_drafted(write_exam(tmp_path / "x", blueprints[1])), blueprints[1]),
        ],
        True,
    )
    assert [v for v in ok if v.rule == "cross-exam key distance"] == []


def test_a_bad_key_letter_is_reported(tmp_path: Path, blueprints: list[dict[str, Any]]) -> None:
    exam = write_exam(tmp_path, blueprints[0])
    edit_item(exam, 3, lambda d: d.update(key="E"))
    violations, _ = keys_check([(load_drafted(exam), blueprints[0])], False)
    assert [str(v) for v in violations if v.rule == "key letter"] == [
        "fx-exam-1-q03: key letter: measured 'E', limit one of A, B, C, D"
    ]


def test_cli_subcommands_are_wired(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from apcy.cli import main

    monkeypatch.setattr(
        "sys.argv",
        [
            "apcy",
            "blueprint",
            "check",
            str(FIXTURES),
            "--index",
            str(FIXTURES / "index.yaml"),
            "--exams",
            "2",
        ],
    )
    with pytest.raises(SystemExit) as stop:
        main()
    assert stop.value.code == 0
    monkeypatch.setattr("sys.argv", ["apcy", "keys", "check"])
    with pytest.raises(SystemExit) as stop:
        main()
    assert stop.value.code == 2


# -- real fixture exam -------------------------------------------------------------------------


def blueprint_from_items(exam: Path, template: dict[str, Any]) -> dict[str, Any]:
    """A blueprint whose slots are read off a drafted exam, with the fixture FRQ plan."""
    drafted = load_drafted(exam)
    slots = []
    for number in sorted(drafted.items):
        item = drafted.items[number]
        slots.append(
            {
                "number": number,
                "unit": item["unit"],
                "topic": item["topic"],
                "lo": item["lo"],
                "ek": item["ek"],
                "skill": item["skill"],
                "ai_support": item["ai_support"],
                "stimulus_type": derive_stimulus_type(item, drafted),
                "set_id": item["set_id"],
                "difficulty": item["difficulty"],
                # The item record keeps `fixed`; a slot plans a natural order for it.
                "option_order": "natural-numeric" if item["option_order"] == "fixed" else "free",
                "planned_key": item["key"],
                "fingerprint": item["fingerprint"],
                "calibration_anchor": item["calibration_anchor"],
                "cluster": "A3.10" if item["set_id"] else "A3.1",
            }
        )
    return {**copy.deepcopy(template), "exam": "fx-exam-2", "slots": slots}


def test_conform_reads_the_a03_fixture_exam(
    tmp_path: Path, blueprints: list[dict[str, Any]], capsys: pytest.CaptureFixture[str]
) -> None:
    exam = Path("exams/fixtures/fx-full")
    blueprint = blueprint_from_items(exam, blueprints[0])
    path = tmp_path / "fx-full.yaml"
    path.write_text(yaml.safe_dump(blueprint, sort_keys=False))
    args = [str(exam), "--blueprint", str(path)]
    violations, _ = conform(load_drafted(exam), blueprint, False)
    # The fixture's placeholder timings add up to more than a real exam's budget; nothing else.
    assert [v.rule for v in violations] == ["timing budget"]
    assert blueprint_main(["conform", *args]) == 1
    blueprint["slots"][4]["skill"] = "2.A" if blueprint["slots"][4]["skill"] != "2.A" else "2.B"
    blueprint["slots"][5]["planned_key"] = (
        "D" if blueprint["slots"][5]["planned_key"] != "D" else "A"
    )
    path.write_text(yaml.safe_dump(blueprint, sort_keys=False))
    capsys.readouterr()
    assert blueprint_main(["conform", *args]) == 1
    err = capsys.readouterr().err
    assert "fx-full-q05: slot match (skill)" in err
    assert "fx-full-q06: slot match (key)" in err


# -- review fixes ----------------------------------------------------------------------------------


def test_an_undrafted_set_member_keeps_the_set_a_gap(
    tmp_path: Path, blueprints: list[dict[str, Any]]
) -> None:
    blueprint = blueprints[0]
    members = [s for s in blueprint["slots"] if s["set_id"] == "fx-exam-1-s01"]
    assert len(members) == 3
    for slot, key in zip(members, "BDD", strict=True):
        slot["planned_key"] = key
    skip = tuple(s["number"] for s in blueprint["slots"] if s["number"] not in (17, 18))
    exam = write_exam(tmp_path, blueprint, skip=skip)
    violations, _ = keys_check([(load_drafted(exam), blueprint)], False)
    assert [v for v in violations if v.rule == "set uniform key"] == []
    # Drafted in full, a set that really is uniform is still caught.
    members[0]["planned_key"] = "D"
    full = write_exam(tmp_path / "full", blueprint)
    violations, _ = keys_check([(load_drafted(full), blueprint)], False)
    assert [v.rule for v in violations if v.rule == "set uniform key"] == ["set uniform key"]


def test_keys_check_reports_a_question_without_a_slot_before_using_its_key(
    tmp_path: Path, blueprints: list[dict[str, Any]]
) -> None:
    exam = write_exam(tmp_path, blueprints[0], skip=(60,))
    stray = (exam / "items" / "q01.yaml").read_text().replace("number: 1\n", "number: 61\n")
    (exam / "items" / "q61.yaml").write_text(stray.replace("key: ", "key: Z # "))
    violations, _ = keys_check([(load_drafted(exam), blueprints[0])], False)
    assert [str(v) for v in violations if "q01" in v.where and v.rule != "key letter"] == [
        "fx-exam-1-q01: slot match (slot): measured question 61, limit a slot in the blueprint"
    ]
    assert [v for v in violations if v.rule == "key letter"] == []


def test_conform_catches_a_different_ek_under_the_same_lo(
    tmp_path: Path, blueprints: list[dict[str, Any]]
) -> None:
    exam = write_exam(tmp_path, blueprints[0])
    slot = blueprints[0]["slots"][0]
    lo = slot["lo"]
    other = next(f"{lo}.{n}" for n in (1, 2, 3) if f"{lo}.{n}" not in slot["ek"])
    edit_item(exam, 1, lambda d: d.update(ek=[other]))
    found = [m for m in conform_messages(exam, blueprints[0]) if "slot match (ek)" in m]
    assert found == [
        f"fx-exam-1-q01: slot match (ek): measured {[other]!r}, "
        f"limit {sorted(slot['ek'])!r} (slot 1 ek)"
    ]
    edit_item(exam, 1, lambda d: d.update(ek=list(reversed(slot["ek"]))))
    assert not [m for m in conform_messages(exam, blueprints[0]) if "(ek)" in m]


def test_numeric_options_on_a_free_slot_are_flagged(
    tmp_path: Path, blueprints: list[dict[str, Any]]
) -> None:
    exam = write_exam(tmp_path, blueprints[0])
    number = slot_where(blueprints[0], option_order="free")["number"]
    numeric = {
        letter: [{"type": "paragraph", "text": t}] for letter, t in zip("ABCD", "4 8 2 6".split())
    }
    edit_item(exam, number, lambda d: d.update(options=numeric))
    label = f"fx-exam-1-q{number:02d}"
    found = [str(v) for v in conform(load_drafted(exam), blueprints[0], False)[0]]
    flagged = [m for m in found if label in m and "natural order" in m]
    assert len(flagged) == 1
    assert "limit natural-numeric for options that are all numbers" in flagged[0]
    violations, _ = keys_check([(load_drafted(exam), blueprints[0])], False)
    assert [v.rule for v in violations if v.where == label] == ["natural order"]
    words = {
        letter: [{"type": "paragraph", "text": t}] for letter, t in zip("ABCD", "a b c d".split())
    }
    edit_item(exam, number, lambda d: d.update(options=words))
    assert not [m for m in conform_messages(exam, blueprints[0]) if "natural order" in m]


@pytest.mark.parametrize(
    "options",
    [
        [".9", ".10", ".25", ".30"],
        ["0.9", "0.10", "0.25", "0.30"],
        [".5", ".25", ".75", ".8"],
    ],
)
def test_leading_decimals_are_read_as_decimals(options: list[str]) -> None:
    found = natural_order_violations("q", make_item(options), "natural-numeric")
    assert [v.rule for v in found] == ["natural order"]
    assert "limit numbers ascending from A to D" in str(found[0])


def test_leading_decimals_that_ascend_pass() -> None:
    assert (
        natural_order_violations("q", make_item([".1", ".25", ".3", ".9"]), "natural-numeric") == []
    )
    assert numeric_value(".9") == (Decimal(".9"),)
    assert numeric_value(".10") == (Decimal(".10"),)


@pytest.mark.parametrize(
    ("options", "fragment"),
    [
        (["1,5", "2,5", "3,5", "4,5"], "ambiguous number '1,5'"),
        (["10,00", "20", "30", "40"], "ambiguous number '10,00'"),
        (["10 to 20", "20", "30", "40"], "has 2 numbers"),
        (["-5", "0", "5", "10"], "signed number '-5'"),
        (["1 MB", "2 KB", "3 KB", "4 KB"], "mixed units"),
        (["10", "20", "none", "40"], "option C has no number"),
    ],
)
def test_ambiguous_numeric_options_are_rejected(options: list[str], fragment: str) -> None:
    found = natural_order_violations("q", make_item(options), "natural-numeric")
    assert [v.rule for v in found] == ["natural order"]
    assert fragment in str(found[0])


def test_thousands_groups_and_units_are_unambiguous() -> None:
    assert (
        natural_order_violations(
            "q",
            make_item(["1,024 bytes", "2,048 bytes", "4,096 bytes", "1,048,576 bytes"]),
            "natural-numeric",
        )
        == []
    )
    assert numeric_value("1,024") == (1024.0,)


def test_numeric_order_preserves_run_boundaries_and_exact_values() -> None:
    item = make_item(["9", "10", "25", "30"])
    for blocks in item["options"].values():
        blocks[0]["text"] = [".", {"em": blocks[0]["text"]}]
    assert natural_order_violations("q", item, "natural-numeric")
    large = make_item([str(2**64 + i) for i in range(4)])
    assert not natural_order_violations("q", large, "natural-numeric")
    units = make_item(["1 MB", "2 Mb", "3 MB", "4 MB"])
    assert "mixed units" in str(natural_order_violations("q", units, "natural-numeric")[0])


@pytest.mark.parametrize("unit", ["", " milliseconds"])
def test_alpha_cannot_hide_numeric_options(
    tmp_path: Path, blueprints: list[dict[str, Any]], unit: str
) -> None:
    bp = blueprints[0]
    number = slot_where(bp, option_order="alpha")["number"]
    exam = write_exam(tmp_path, bp)
    edit_item(
        exam, number, lambda d: d.update(make_item([n + unit for n in ["10", "100", "20", "30"]]))
    )
    draft = load_drafted(exam)
    for found in (conform(draft, bp, False)[0], keys_check([(draft, bp)], False)[0]):
        assert any(v.rule == "natural order" and "natural-numeric" in str(v) for v in found)
