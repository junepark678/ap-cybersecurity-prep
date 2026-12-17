"""Check cutoff recommendations against a replay with one score per event."""

import re
from itertools import pairwise
from typing import NamedTuple

from apcy.verify.helpers import logs as lg
from apcy.verify.items import LogBlock, Option, ParsedItem
from apcy.verify.registry import hook

_PERCENT = r"(?:100|[1-9]?[0-9])"
_INTEGER = r"(?:0|[1-9][0-9]*)"
_WORDS = "zero one two three four five six seven eight nine ten eleven twelve".split()
_COUNT = rf"(?:{_INTEGER}|{'|'.join(_WORDS)})"
_STEM = re.compile(
    rf"The current cutoff is ({_PERCENT})%\. The team needs alerts for at least "
    rf"({_COUNT}) attacks? and can investigate at most ({_COUNT}) false alarms?\. "
    r"Which recommendation best meets both limits on the replay\?"
)
_CAPTION = re.compile(
    r"(?:[A-Z][A-Za-z0-9-]* )+· AI replay of ([1-9][0-9]*) attacks and routine traffic, "
    r"one score per event"
)
_RESULT = re.compile(rf"cutoff ({_PERCENT})% true alerts ({_INTEGER}) false alerts ({_INTEGER})")
_ACTION = re.compile(rf"(Retain|Move to) ({_PERCENT})% to (.+)\.")
_RESERVE = re.compile(rf"keep ({_COUNT}) investigations? in reserve")


class Counts(NamedTuple):
    true_alerts: int
    false_alerts: int


def _count(text: str) -> int:
    return int(text) if text.isdigit() else _WORDS.index(text)


def _replay(log: LogBlock) -> dict[int, Counts]:
    caption = _CAPTION.fullmatch(log.caption)
    if not caption:
        raise lg.LogError("caption must give the replay's attack total and one score per event")
    attacks = int(caption[1])
    numbers = {n for n, _ in log.rows if type(n) is int and n > 0}
    if len(log.rows) != 4 or len(numbers) != 4:
        raise lg.LogError("print four uniquely numbered replay rows")
    rows = lg.parse_rows(log.rows, family="system_log")
    if len({(row.fields["host"], row.time.date()) for row in rows}) != 1:
        raise lg.LogError("print one replay from one host on one date")
    counts = {}
    for row in rows:
        result = _RESULT.fullmatch(row.fields["message"])
        if (
            not result
            or row.fields["process"] != "model"
            or row.fields["pid"]
            or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]*", row.fields["host"])
            or row.text[0].isdigit()
            or not row.text.isprintable()
        ):
            raise lg.LogError(f"row {row.number}: expected one model cutoff and both alert counts")
        cutoff, detected, false = map(int, result.groups())
        if cutoff in counts:
            raise lg.LogError(f"row {row.number}: duplicate cutoff {cutoff}%")
        if detected > attacks:
            raise lg.LogError(f"row {row.number}: more true alerts than attacks in the replay")
        counts[cutoff] = Counts(detected, false)

    # With fixed scores, raising the cutoff cannot add alerts of either kind.
    for low, high in pairwise(sorted(counts)):
        before, after = counts[low], counts[high]
        if after.true_alerts > before.true_alerts or after.false_alerts > before.false_alerts:
            raise lg.LogError(f"alert counts increase from cutoff {low}% to {high}%")
    return counts


def _recommendation(option: Option, counts: dict[int, Counts], current: int, cap: int) -> int:
    action = _ACTION.fullmatch(option.text)
    if not action or len(option.blocks) != 1 or option.blocks[0]["type"] != "paragraph":
        raise lg.LogError(f"option {option.label}: expected one cutoff recommendation and reason")
    verb, percent, reason = action.groups()
    cutoff = int(percent)
    if cutoff not in counts:
        raise lg.LogError(f"option {option.label}: no replay row for {cutoff}%")
    if (verb == "Retain") != (cutoff == current):
        raise lg.LogError(f"option {option.label}: action contradicts the current cutoff")

    row = counts[cutoff]
    if reason == "minimize unnecessary investigations":
        correct = row.false_alerts == min(r.false_alerts for r in counts.values())
    elif reason == "catch the largest number of attacks":
        correct = row.true_alerts == max(r.true_alerts for r in counts.values())
    elif reason == "use the full false alarm allowance":
        correct = row.false_alerts == cap
    elif reserve := _RESERVE.fullmatch(reason):
        correct = cap - row.false_alerts == _count(reserve[1])
    else:
        raise lg.LogError(f"option {option.label}: unsupported reason {reason!r}")
    if not correct:
        raise lg.LogError(f"option {option.label}: {reason!r} disagrees with the replay or limit")
    return cutoff


@hook("logs.alert-cutoff")
def alert_cutoff(item: ParsedItem) -> list[bool]:
    """Qualify rows by both limits independently of the reasons offered for each cutoff."""
    stem = _STEM.fullmatch(item.stem_text)
    if not stem or len(item.stem) != 1 or item.stem[0]["type"] != "paragraph":
        raise lg.LogError("state the current cutoff, minimum attacks and maximum false alarms")
    current, minimum, cap = map(_count, stem.groups())
    if len(item.stimulus) != 1 or item.stimulus[0]["type"] != "log":
        raise lg.LogError("print exactly one replay log")
    counts = _replay(item.logs()[0])
    if current not in counts:
        raise lg.LogError(f"no replay row for the current cutoff {current}%")
    qualifies = {
        cutoff: row.true_alerts >= minimum and row.false_alerts <= cap
        for cutoff, row in counts.items()
    }
    # Even a distractor must cite a distinct row and make a true claim about it.
    choices = [_recommendation(option, counts, current, cap) for option in item.options]
    if len(choices) != len(counts) or set(choices) != counts.keys():
        raise lg.LogError("recommend each printed cutoff exactly once")
    return [qualifies[cutoff] for cutoff in choices]
