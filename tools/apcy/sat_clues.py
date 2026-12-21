"""The misleading-clue screens of SAT items: option length, wording, grammar and key position.

A multiple-choice question must not be answerable from the shape of its options. This module holds
the mechanical half of the screen (decisions 5 and 8 of docs/drafting/sat-authoring.md); the editorial
check of another model line reads each item once without its key and once with it, and covers what a
rule cannot. Nothing here reads the passage to decide the answer: a rule fires on a property of the
four options, the stem and the position of the key.

Thresholds are PRACTICE values, tuned on the pilot and documented in the authoring chapter. They
are deliberately loose: the screen refuses an obvious cue, not every difference.
"""

from __future__ import annotations

import re
from typing import Any

from apcy.rulelib import Violation

OPTION_LETTERS = ("A", "B", "C", "D")
# PRACTICE: options longer than this many characters are screened for length.
LENGTH_FLOOR = 24
# PRACTICE: the longest option may be at most 1.8 times the shortest (content_lint's ratio).
LENGTH_RATIO = (9, 5)
# PRACTICE: the key may exceed (or fall short of) the mean of the other three by this share.
KEY_LENGTH_MARGIN_PERCENT = 25
# PRACTICE: options with fewer words than this are not compared for shared wording.
OVERLAP_MIN_WORDS = 5
# PRACTICE: the key may share this much more wording (summed Jaccard) than any other option.
OVERLAP_MARGIN = 0.20
# PRACTICE (#367 rules for later stages, mirrored): the number of times a letter is the key.
RW_KEY_RANGE = (4, 10)
MATH_KEY_RANGE = (2, 7)
MAX_RUN = 3
MAX_RUNS_OF_MAX = 2
PERIOD_RANGE = (2, 4)
PERIOD_SPAN = 8

EXTREME = frozenset(
    "always never only all none every entirely completely solely impossible must".split()
)
HEDGE = frozenset("often some may might can tends generally typically sometimes many most".split())
WORD = re.compile(r"[a-z0-9']+")
BLANK = "______"


def plain(text: str) -> str:
    stripped = text.strip()
    if stripped.startswith("\\(") and stripped.endswith("\\)"):
        stripped = stripped[2:-2].strip()
    return stripped


def words(text: str) -> list[str]:
    return WORD.findall(text.lower())


def _jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0


def clue_problems(
    item_id: str,
    options: dict[str, str],
    key: str,
    stem_text: str,
    passage_text: str,
    domain: str,
) -> list[Violation]:
    """Mechanical clue screens of one choice item (the stem and passage as running text)."""
    found: list[Violation] = []
    texts = {letter: plain(options[letter]) for letter in OPTION_LETTERS}

    def flag(what: str, measured: str, limit: str) -> None:
        found.append(Violation("item clue", item_id, f"{what}: {measured}", limit))

    lengths = {letter: len(text) for letter, text in texts.items()}
    if max(lengths.values()) > LENGTH_FLOOR:
        longest, shortest = max(lengths.values()), min(lengths.values())
        if longest * LENGTH_RATIO[1] > shortest * LENGTH_RATIO[0]:
            flag(
                "option length",
                f"{longest} and {shortest} characters",
                "longest within 1.8 times the shortest",
            )
        others = [n for letter, n in lengths.items() if letter != key]
        mean = sum(others) / 3
        margin = KEY_LENGTH_MARGIN_PERCENT / 100
        if lengths[key] == longest and lengths[key] > mean * (1 + margin):
            flag(
                "key length",
                f"the key has {lengths[key]} characters, the others {mean:.0f} on average",
                "the key is not the longest by more than 25%",
            )
        if lengths[key] == shortest and lengths[key] < mean * (1 - margin):
            flag(
                "key length",
                f"the key has {lengths[key]} characters, the others {mean:.0f} on average",
                "the key is not the shortest by more than 25%",
            )
    bags = {letter: set(words(text)) for letter, text in texts.items()}
    if all(len(words(t)) >= OVERLAP_MIN_WORDS for t in texts.values()):
        centrality = {
            letter: sum(
                _jaccard(bags[letter], bags[other]) for other in OPTION_LETTERS if other != letter
            )
            for letter in OPTION_LETTERS
        }
        best_other = max(v for letter, v in centrality.items() if letter != key)
        if centrality[key] - best_other >= OVERLAP_MARGIN:
            flag(
                "shared wording",
                f"the key shares {centrality[key]:.2f} of wording with the others, the next option "
                f"{best_other:.2f}",
                "the key is not the option most like the others",
            )
    key_words = set(words(texts[key]))
    distractor_words = [set(words(texts[letter])) for letter in OPTION_LETTERS if letter != key]
    if key_words & HEDGE and not any(w & HEDGE for w in distractor_words):
        if sum(bool(w & EXTREME) for w in distractor_words) >= 1:
            flag(
                "hedged key",
                "only the key is hedged while a distractor is absolute",
                "the same strength of claim in every option",
            )
    if domain != "RW-S":
        ends = {letter: texts[letter][-1:] in ".?!" for letter in OPTION_LETTERS if texts[letter]}
        if len(set(ends.values())) > 1 and all(len(words(t)) >= 4 for t in texts.values()):
            flag("terminal punctuation", "options end differently", "all options end alike")
    stem_words = words(stem_text)
    grams = {tuple(stem_words[i : i + 4]) for i in range(max(0, len(stem_words) - 3))}

    def echoes(letter: str) -> bool:
        seq = words(texts[letter])
        return any(tuple(seq[i : i + 4]) in grams for i in range(max(0, len(seq) - 3)))

    if echoes(key) and not any(echoes(letter) for letter in OPTION_LETTERS if letter != key):
        flag(
            "stem echo",
            "only the key repeats four words of the stem",
            "no option echoes the stem alone",
        )
    if BLANK in passage_text:
        before = (
            passage_text.split(BLANK)[0].split()[-1:]
            if passage_text.split(BLANK)[0].split()
            else []
        )
        if before and before[0].lower().strip("\"'(") in ("a", "an"):
            classes = {
                texts[letter][:1].lower() in "aeiou" for letter in OPTION_LETTERS if texts[letter]
            }
            if len(classes) > 1:
                flag(
                    "article",
                    "the word before the blank is a or an and the options mix vowel and consonant "
                    "starts",
                    "options that all fit the article",
                )
    return found


def key_balance_problems(label: str, keys: list[str], section: str) -> list[Violation]:
    """Key position carries no information (rules for later stages of sat-blueprint-rules.md): in a
    Reading and Writing module each letter is the key 4 to 10 times in 27; in a Math module each
    letter 2 to 7 times among its choice items; the longest run is three, with at most two runs of
    three, and no period of 2 to 4 repeats over eight or more consecutive choice items."""
    found: list[Violation] = []
    low, high = RW_KEY_RANGE if section == "rw" else MATH_KEY_RANGE
    for letter in OPTION_LETTERS:
        count = keys.count(letter)
        if not low <= count <= high:
            found.append(
                Violation(
                    "key position", label, f"{letter} is the key {count} times", f"{low} to {high}"
                )
            )
    runs, length = [], 1
    for index in range(1, len(keys) + 1):
        if index < len(keys) and keys[index] == keys[index - 1]:
            length += 1
        else:
            runs.append(length)
            length = 1
    if max(runs, default=0) > MAX_RUN:
        found.append(
            Violation("key position", label, f"a run of {max(runs)}", f"at most {MAX_RUN}")
        )
    if sum(r == MAX_RUN for r in runs) > MAX_RUNS_OF_MAX:
        found.append(
            Violation(
                "key position",
                label,
                f"{sum(r == MAX_RUN for r in runs)} runs of {MAX_RUN}",
                f"at most {MAX_RUNS_OF_MAX}",
            )
        )
    for period in range(PERIOD_RANGE[0], PERIOD_RANGE[1] + 1):
        streak = 0
        for index in range(period, len(keys)):
            streak = streak + 1 if keys[index] == keys[index - period] else 0
            if streak + period >= PERIOD_SPAN:
                found.append(
                    Violation(
                        "key position",
                        label,
                        f"a period of {period} over {streak + period} items",
                        f"no period of {period} over {PERIOD_SPAN} or more",
                    )
                )
                break
    return found


def option_values(item: dict[str, Any]) -> list[str]:
    return [plain(item["options"][letter]) for letter in OPTION_LETTERS]
