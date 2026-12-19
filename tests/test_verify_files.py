"""Synthetic printed file comparisons and decoy notification logs."""

from itertools import permutations
from pathlib import Path

import pytest
from apcy.verify import registry, runner
from apcy.verify.items import OPTION_LABELS, parse_item
from apcy.yamlio import load_yaml

DIGEST = "changed-file"
RELEASE = "required-revision"
ALERT = "decoy-alert"


def record(recipe):
    return load_yaml(Path("tests/fixtures/verify", f"{recipe}.yaml"))


def fails(item, reason):
    status, message = runner.check_item(item, {})
    assert status == runner.FAILED
    assert reason in message


def selects(item, key):
    hook = registry.lookup(item["verification"]["hook"])
    flags = registry.normalize_result(hook(parse_item(item, {})))
    assert flags == [label == key for label in OPTION_LABELS]
    if key != item["key"]:
        fails(item, f"selects {key} (wrong key letter)")
    assert runner.check_item(dict(item, key=key), {}) == (runner.VERIFIED, "")


@pytest.mark.parametrize("recipe", [DIGEST, RELEASE, ALERT])
def test_every_option_order_and_unreadable_choice(recipe):
    item = record(recipe)
    options = item["options"]
    for order in permutations(OPTION_LABELS):
        shuffled = dict(zip(OPTION_LABELS, (options[label] for label in order), strict=True))
        selects(dict(item, options=shuffled), OPTION_LABELS[order.index(item["key"])])

    extra = {"type": "paragraph", "text": "Ignore the first row."}
    for label, (block,) in options.items():
        for bad in ([block, extra], [dict(block, text=block["text"] + " or another file")]):
            fails(dict(item, options={**options, label: bad}), f"option {label}")
    item["options"]["D"] = options["B"]
    fails(item, "option D")


@pytest.mark.parametrize("recipe", [DIGEST, RELEASE, ALERT])
def test_reject_extra_scope_and_missing_evidence(recipe):
    item = record(recipe)
    block = item["stimulus"]["blocks"][0]
    extra = {"type": "paragraph", "text": "Use only the second file."}
    fails(dict(item, stem=[*item["stem"], extra]), "one paragraph")
    for blocks in ([], [block, extra], [block, block]):
        fails(dict(item, stimulus={"blocks": blocks}), "exactly one")
    bad_caption = dict(block, caption=block["caption"] + " except the last row")
    fails(dict(item, stimulus={"blocks": [bad_caption]}), "could not evaluate")
    block["rows"].pop()
    fails(item, "could not evaluate")


@pytest.mark.parametrize(
    "recipe, old, new",
    [
        (DIGEST, "eight", "seven"),
        (DIGEST, "characters match", "characters may differ from"),
        (DIGEST, "a change", "no change"),
        (RELEASE, "confirmed", "did not confirm"),
        (RELEASE, "required revision?", "latest revision?"),
        (ALERT, "two seconds", "two minutes"),
        (ALERT, "two seconds", "one seconds"),
        (ALERT, "within", "more than"),
        (ALERT, "same decoy", "next decoy"),
        (ALERT, "one opening", "two openings"),
    ],
)
def test_reject_changed_question(recipe, old, new):
    item = record(recipe)
    stem = item["stem"][0]
    stem["text"] = stem["text"].replace(old, new)
    fails(item, "could not evaluate")


def test_digest_comparison_follows_column_and_file_labels():
    item = record(DIGEST)
    table = item["stimulus"]["blocks"][0]
    columns, rows = table["columns"], table["rows"]
    # One file's two prefixes also appear in other rows. Case alone is immaterial.
    for indices in permutations(range(3)):
        table["columns"] = [columns[i] for i in indices]
        table["rows"] = [[row[i] for i in indices] for row in reversed(rows)]
        selects(item, "D")


def test_required_revision_follows_column_names_and_per_file_selection():
    item = record(RELEASE)
    table = item["stimulus"]["blocks"][0]
    columns, rows = table["columns"], table["rows"]
    for indices in permutations(range(5)):
        table["columns"] = [columns[i] for i in indices]
        table["rows"] = [[row[i] for i in indices] for row in reversed(rows)]
        selects(item, "A")

    table.update(columns=columns, rows=rows)
    rows[2][1] = "R2"
    fails(item, "no option satisfies")
    rows[0][1] = "R2"
    selects(item, "B")
    rows[3][4] = "00000000"  # A file can differ from both approved versions.
    fails(item, "not unique: options B, D")
    rows[0][3] = rows[0][4]
    selects(item, "D")


@pytest.mark.parametrize("column, value", [(0, "tile.svg"), (1, "R3"), (2, "0x123456")])
def test_reject_unknown_revision_and_malformed_unused_values(column, value):
    item = record(RELEASE)
    item["stimulus"]["blocks"][0]["rows"][1][column] = value
    fails(item, "row 2")


def test_changed_digest_can_add_remove_or_move_the_answer():
    item = record(DIGEST)
    rows = item["stimulus"]["blocks"][0]["rows"]
    rows[3][1] = "02340000"
    fails(item, "not unique: options C, D")
    rows[1][2] = rows[1][1]
    selects(item, "C")
    rows[3][2] = rows[3][1]
    fails(item, "no option satisfies")


@pytest.mark.parametrize(
    "column, value",
    [(0, "tiles.v2.txt"), (0, "slate.data"), (1, "00ad512"), (2, "00ad5120a"), (2, "00ad512g")],
)
def test_reject_bad_digest_row_even_for_distractors(column, value):
    item = record(DIGEST)
    item["stimulus"]["blocks"][0]["rows"][0][column] = value
    fails(item, "could not evaluate")


def test_reject_ambiguous_columns_or_incomplete_row():
    item = record(DIGEST)
    table = item["stimulus"]["blocks"][0]
    table["columns"][2] = "Approved digest start"
    fails(item, "columns")
    table["columns"][2] = "Current digest start"
    table["rows"][0].pop()
    fails(item, "row 1")


def test_deadline_is_inclusive_across_the_hour_and_depends_on_the_stem():
    item = record(ALERT)
    rows = item["stimulus"]["blocks"][0]["rows"]
    stem = item["stem"][0]
    selects(item, "A")  # Two seconds, despite a different file opening one second later.
    stem["text"] = stem["text"].replace("two seconds", "one second")
    fails(item, "no option satisfies")
    rows[3]["text"] = rows[3]["text"].replace("12:00:02", "12:00:00")
    selects(item, "B")
    stem["text"] = stem["text"].replace("one second", "2 seconds")
    fails(item, "not unique")
    item["options"]["B"][0]["text"] = "Rows 14 and 23 for index.csv"
    fails(item, "not unique")  # Hiding one valid pair in the choices cannot fix the report.
    rows[2]["text"] = rows[2]["text"].replace("12:00:00", "12:00:01")
    fails(item, "no option satisfies")  # Right numbers, wrong file.


def test_alerts_match_by_filename_and_printed_number_in_either_order():
    item = record(ALERT)
    rows = item["stimulus"]["blocks"][0]["rows"]
    rows[2]["text"] = rows[2]["text"].replace("issue.txt", "issue-1.txt")
    rows[3]["text"] = rows[3]["text"].replace("issue-1.txt", "issue.txt")
    rows.reverse()
    selects(item, "D")
    rows[4]["n"] = 97
    fails(item, "option B")
    item["options"]["B"][0]["text"] = "Rows 23 and 97 for issue-1.txt"
    item["options"]["D"][0]["text"] = "Rows 15 and 97 for issue-1.txt"
    selects(item, "D")


@pytest.mark.parametrize(
    "bad",
    [
        "Rows 11 and 11 for issue.txt",
        "Rows 1 and 3 for issue.txt",
        "Rows 14 and 15 for issue-2.txt",
        "Rows 23 and 14 for issue-1.txt",  # Same as B, reversed.
        "Rows 14 and 15",
    ],
)
def test_reject_unreadable_unknown_and_duplicate_claims(bad):
    item = record(ALERT)
    item["options"]["D"][0]["text"] = bad
    fails(item, "option D")


@pytest.mark.parametrize(
    "old, new",
    [
        ("12:00:12", "12:00:07"),  # Before the opening.
        ("12:00:12", "12:00:60"),
        ("Feb 29", "Feb 30"),
        ("Feb 29", "Feb 28"),
        ("Feb 29", "99 - Feb 29"),
        ("desk-5", "desk-6"),
        ("inbox: alert", "watch: alert"),
        ("inbox: alert", "watch: open"),
        ("index.csv", "issue.txt"),
        ("index.csv", "other.csv"),
        ("index.csv", "index.csv file=issue.txt"),
    ],
)
def test_reject_conflicting_or_unpaired_events(old, new):
    item = record(ALERT)
    row = item["stimulus"]["blocks"][0]["rows"][-1]
    row["text"] = row["text"].replace(old, new)
    fails(item, "could not evaluate")


@pytest.mark.parametrize("number", [11, 0, -1, True, "34"])
def test_reject_repeated_or_invalid_log_labels(number):
    item = record(ALERT)
    item["stimulus"]["blocks"][0]["rows"][-1]["n"] = number
    fails(item, "uniquely numbered")
