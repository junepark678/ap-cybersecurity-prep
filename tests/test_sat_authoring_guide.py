"""The SAT authoring guide is read first by every drafter and reviewer, so it must not hold what a
blind solve (#370) is blind to: the key of a drafted item, a table of them or the order of a
module's keys. Keys live in the item records and the ledger only."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

GUIDE = Path("docs/drafting/sat-authoring.md")
ITEMS = Path("items/sat")


def records() -> dict[str, dict]:
    found = {}
    for path in sorted(ITEMS.glob("*/*.yaml")):
        record = yaml.safe_load(path.read_text(encoding="utf-8"))
        found[record["id"]] = record
    return found


def cells(line: str) -> list[str]:
    return [c.strip().strip("`") for c in line.strip().strip("|").split("|")]


def test_the_guide_has_no_key_column() -> None:
    for line in GUIDE.read_text(encoding="utf-8").splitlines():
        if line.lstrip().startswith("|"):
            assert "key" not in [c.lower() for c in cells(line)], line


def test_the_guide_does_not_pair_an_item_with_its_key() -> None:
    """No line that names a drafted item holds that item's key as a whole table cell."""
    lines = GUIDE.read_text(encoding="utf-8").splitlines()
    for name, record in records().items():
        short = name.removeprefix("sat-1-")
        key = record["key"]
        keys = [key] if isinstance(key, str) else [str(k) for k in key]
        for line in lines:
            if name in line or f"`{short}`" in line:
                assert not set(keys) & set(cells(line)[1:]), (name, line)


ITEM_ID = re.compile(r"\b(?:sat-\d-)?[mr]\d(?:-[a-z]+)?-q\d+\b")
ANSWER_WORD = re.compile(r"\b(?:answers?|keys?|keyed|correct|solutions?)\b", re.IGNORECASE)
# explicit disclosures in prose: "the answer to m1-q17 is", "key: D", "the correct choice is C"
DISCLOSURE = re.compile(
    r"\b(?:answer|key)\s+(?:to|for|of)\s+(?:item\s+)?`?(?:sat-\d-)?[mr]\d(?:-[a-z]+)?-q\d+`?[^.\n]{0,40}\bis\b"
    r"|\b(?:answer|key)\s*[:=]\s*`?[A-D0-9.\-\u2212/]"
    r"|\bcorrect\s+(?:choice|option|answer)\s+(?:is|was)\b"
    r"|\bthe\s+answer\s+is\b",
    re.IGNORECASE,
)
LETTER_RUN = re.compile(
    r"(?<![\w`])`?[A-D](?:[`\s,/\-]+[A-D](?![\w]))`?(?:[`\s,/\-]+`?[A-D](?![\w])){4,}"
)


def paragraphs() -> list[str]:
    """The guide's paragraphs, list items and table rows, each on one line."""
    out, current = [], []
    for line in GUIDE.read_text(encoding="utf-8").splitlines() + [""]:
        starts_item = line.lstrip().startswith(("* ", "- ", "|")) or bool(
            re.match(r"\s*\d+\. ", line)
        )
        if not line.strip() or (current and starts_item):
            if current:
                out.append(" ".join(current))
            current = []
        if line.strip():
            current.append(line.strip())
    return out


def test_the_guide_gives_no_order_of_keys() -> None:
    text = GUIDE.read_text(encoding="utf-8")
    assert not LETTER_RUN.search(text), "a run of six or more answer letters"
    for letters in ("D B C B A D", "`D B C B A D`", "D, B, C, B, A, D", "A/B/C/D/A/B"):
        assert LETTER_RUN.search(letters), letters  # the guard sees what it is for


def test_the_guide_does_not_disclose_an_answer_in_prose() -> None:
    for paragraph in paragraphs():
        assert not DISCLOSURE.search(paragraph), paragraph
        if ITEM_ID.search(paragraph):
            assert not ANSWER_WORD.search(paragraph), paragraph  # an item named beside a key word
    for sentence in (
        "The answer to `m1-q17` is 9.",
        "The key for `sat-1-m1-q08` is D.",
        "key: D",
        "The correct choice is C.",
    ):
        assert DISCLOSURE.search(sentence), sentence


def test_the_guards_see_a_disclosure_added_to_the_guide() -> None:
    added = "The answer to `m1-q17` is 9."
    assert ITEM_ID.search(added) and ANSWER_WORD.search(added) and DISCLOSURE.search(added)


def test_the_guide_does_not_state_a_student_produced_key() -> None:
    text = GUIDE.read_text(encoding="utf-8")
    for name, record in records().items():
        if record["slot"]["format"] != "spr":
            continue
        for value in map(str, record["key"]):
            if "." in value or len(value) > 2:  # a short integer is too common a number to test
                assert not re.search(rf"(?<![\d.]){re.escape(value)}(?![\d])", text), (name, value)
