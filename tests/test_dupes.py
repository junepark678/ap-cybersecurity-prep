from argparse import ArgumentParser
from pathlib import Path
from time import perf_counter

import yaml
from apcy import dupes
from apcy.dupe_text import Normalizer
from apcy.dupes import (
    _item,
    configure,
    find_duplicates,
    load_bank,
    main,
    windows,
)
from apcy.yamlio import load_yaml

FIXTURE = Path("exams/fixtures/fx-mini")


def blocks(text):
    return [{"type": "paragraph", "text": text}]


def item(number, stem, *, exam="sample", bank="exam", lo="2.1.C"):
    record = load_yaml(FIXTURE / "items/q03.yaml")
    record.update(
        id=f"{exam}-q{number:02}",
        number=number,
        exam=exam,
        bank=bank,
        lo=lo,
        stem=blocks(stem),
        stimulus=None,
        artifacts=[],
        explanation=blocks("Fixture explanation."),
        options={
            letter: blocks(f"{word} {letter}")
            for letter, word in zip("ABCD", ("orchard", "glacier", "river", "valley"), strict=True)
        },
        fingerprint={
            field: f"{field.replace('_', '-')}-{number}" for field in record["fingerprint"]
        },
    )
    return record


def run_gate(root, output, *args):
    parser = ArgumentParser()
    configure(parser)
    return main(parser.parse_args([*args, "--output", str(output), str(root)]))


def save_item(root, record):
    directory = root / record["exam"] / "items"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / f"q{record['number']:02}.yaml").write_text(yaml.safe_dump(record))


def test_typed_normalization():
    normalize = Normalizer(["Sam Lee", "Bo Reed"])
    left = (
        "Sam Lee reviewed host=alpha after user=pat reached 192.0.2.4:1234 on "
        "2026-01-01T13:05:06Z. Read report.txt for example.test and compare 0xabcd "
        f"against digest {'a' * 64} for 17 messages."
    )
    right = (
        "Bo Reed reviewed host=beta after user=kim reached 198.51.100.7:443 on "
        "2026-10-19T02:15:41Z. Read queue.log for mail.example.org and compare 0x1234 "
        f"against digest {'e' * 64} for 208 messages."
    )
    expected = (
        "<hostname>",
        "<username>",
        "<address>",
        "<port>",
        "<timestamp>",
        "<filename>",
        "<domain>",
        "<hex>",
        "<digest>",
        "<number>",
    )
    assert normalize(left) == normalize(right)
    assert tuple(token for token in normalize(left) if token.startswith("<")) == expected
    assert normalize("2001:db8::1 [::1]:443 aa:bb:cc:dd:ee:ff") == (
        "<address>",
        "<address>",
        "<port>",
        "<address>",
    )


def test_address_number_and_name_variant_fails(tmp_path):
    root, output = tmp_path / "bank", tmp_path / "reports"
    registry = tmp_path / "names.yaml"
    registry.write_text("names: [Cedar Office, Maple Office]\n")
    first = item(1, "Cedar Office received 17 requests from 192.0.2.1 during the scheduled review.")
    second = item(
        2, "Maple Office received 3 requests from 198.51.100.2 during the scheduled review."
    )
    for record in (first, second):
        save_item(root, record)
    assert run_gate(root, output, "--scenarios", str(registry)) == 1
    questions = load_bank([root], Normalizer(["Cedar Office", "Maple Office"]))
    match = find_duplicates(questions)[0, 1]
    assert match.score >= 0.7
    report = (output / "dupes.md").read_text()
    assert "FAIL" in report
    assert "Normalized text is identical." in report


def test_report_threshold_is_exact_when_minhash_does_not_nominate_a_pair(monkeypatch):
    monkeypatch.setattr(dupes, "_minhash_pairs", lambda _: set())
    common = ("one", "two", "three", "four", "five", "six", "seven", "eight")
    questions = [
        dupes.Question(id_, "sample", "exam", (), (), (("stem", (*common, *ending)),))
        for id_, ending in (("left", ("red", "round")), ("right", ("blue", "square")))
    ]
    match = find_duplicates(questions)[0, 1]
    assert match.score == 0.5
    assert not match.fails


def test_option_permutation_and_cross_bank():
    first = item(1, "Rotate authorized backup media periodically according to written policy.")
    second = item(
        2, "Review expired certificates to restore access after the service outage.", bank="drill"
    )
    second["options"] = dict(zip("ABCD", reversed(list(first["options"].values())), strict=True))
    normalize = Normalizer()
    match = find_duplicates(
        [_item(record, {}, normalize) for record in (first, second)], cross_bank=True
    )[0, 1]
    assert match.reasons == ["same normalized option set"]
    assert match.fails
    second["bank"] = "exam"
    assert not find_duplicates(
        [_item(record, {}, normalize) for record in (first, second)], cross_bank=True
    )


def test_unrelated_contract_fixture_questions_score_below_reporting_threshold():
    questions = {question.id: question for question in load_bank([FIXTURE], Normalizer())}
    first, second = (set(windows(questions[id_].text, 5)) for id_ in ("fx-mini-q01", "fx-mini-q08"))
    assert len(first & second) / len(first | second) < 0.5


def test_fingerprint_collision_checks_three_components_and_lo():
    first = item(1, "Rotate authorized backup media periodically according to written policy.")
    second = item(2, "Review expired certificates to restore access after the service outage.")
    second["options"]["D"] = blocks("harbor D")
    second["fingerprint"] = dict(first["fingerprint"], concept="another-concept")
    normalize = Normalizer()
    match = find_duplicates([_item(record, {}, normalize) for record in (first, second)])[0, 1]
    assert match.score < 0.5
    assert match.reasons == [
        "fingerprint collision for 2.1.C (task_shape, evidence_kind, direction)"
    ]
    second["lo"] = "2.1.D"
    assert not find_duplicates([_item(record, {}, normalize) for record in (first, second)])


def test_waiver_applies_only_to_exact_pair_and_requires_reason(tmp_path):
    root, output = tmp_path / "bank", tmp_path / "reports"
    for i in range(1, 4):
        save_item(root, item(i, "Review the quarterly retention policy for archived records."))
    waivers = tmp_path / "waivers.yaml"
    waivers.write_text("waivers: [{pair: [sample-q02, sample-q01], reason: 'Intentional variant'}]")
    assert run_gate(root, output, "--waivers", str(waivers)) == 1
    report = (output / "dupes.md").read_text()
    assert report.count("· waived") == 1
    assert report.count("· FAIL") == 2
    waivers.write_text("waivers: [{pair: [sample-q02, sample-q01], reason: '  '}]")
    assert run_gate(root, output, "--waivers", str(waivers)) == 2


def test_leaks_from_stimulus_and_frq_are_advisory(tmp_path):
    root, output = tmp_path / "bank", tmp_path / "reports"
    first = item(1, "Which publishing condition applies to the collected records?")
    first["options"]["A"] = blocks("Records require independent approval")
    first["explanation"] = blocks("Quarterly audits identify gaps in mandatory annual reviews.")
    second = item(2, "Which sorting rule applies to the label on the printed packet?")
    second["options"] = {
        key: blocks(word)
        for key, word in zip("ABCD", ("east", "west", "south", "north"), strict=True)
    }
    second["set_id"] = "sample-s01"
    second["stimulus"] = {"ref": "sample-s01"}
    third = item(3, "What task comes next after the temporary form is closed?", exam="other")
    third["options"] = {
        key: blocks(word)
        for key, word in zip("ABCD", ("queue", "stack", "ring", "array"), strict=True)
    }
    third["stimulus"] = {"blocks": blocks("Records require independent approval.")}
    for record in (first, second, third):
        save_item(root, record)
    stimuli = root / "sample" / "stimuli"
    stimuli.mkdir()
    (stimuli / "sample-s01.yaml").write_text(
        yaml.safe_dump(
            {
                "schema_version": 1,
                "id": "sample-s01",
                "exam": "sample",
                "kind": "scenario",
                "title": "Packet",
                "blocks": blocks("The memo states: records require independent approval."),
            }
        )
    )
    frq = load_yaml(FIXTURE / "frq.yaml")
    frq["exam"] = "sample"
    frq["parts"] = frq["parts"][:1]
    frq["sources"][0]["blocks"] += blocks(
        "Quarterly audits identify gaps in mandatory annual reviews."
    )
    (root / "sample" / "frq.yaml").write_text(yaml.safe_dump(frq))
    assert run_gate(root, output) == 0
    report = (output / "leaks.md").read_text()
    assert "sample-q01 → sample-q02 (stimulus, key)" in report
    assert "sample-q01 → sample-frq-" in report and "(source S1, explanation)" in report
    assert "other-q03" not in report


def test_synthetic_bank_under_sixty_seconds(tmp_path):
    root, output = tmp_path / "bank", tmp_path / "reports"
    for index in range(400):
        number = index % 80 + 1
        exam = f"synthetic-{index // 80}"
        suffix = "".join(chr(97 + index // 26**power % 26) for power in (2, 1, 0))
        record = item(
            number, f"Test scenario {suffix} contains ordinary repeated framing text.", exam=exam
        )
        record["options"] = {
            letter: blocks(f"{word} for case {suffix}")
            for letter, word in zip("ABCD", ("attach", "archive", "save", "share"), strict=True)
        }
        save_item(root, record)

    start = perf_counter()
    assert run_gate(root, output) == 1
    elapsed = perf_counter() - start
    print(f"400 synthetic bank records, including report generation: {elapsed:.3f}s")
    assert elapsed < 60
    assert (output / "dupes.md").stat().st_size > 0
