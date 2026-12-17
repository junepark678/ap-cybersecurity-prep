"""The pairwise checks (similarity, option sets, fingerprints) and the leak search."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field

from apcy.dupes.bank import FINGERPRINT_PARTS, SECTION, Bank, Unit, padded
from apcy.dupes.minhash import LshIndex, MinHasher, jaccard, shingles
from apcy.dupes.normalize import tokens

REPORT_AT = 0.5
FAIL_AT = 0.7
FINGERPRINT_FAIL_AT = 3  # equal parts, out of four, within one LO
LEAK_WINDOW = 6
LEAK_MIN_CONTENT = 4

_STOPWORDS = frozenset(
    "a an the and or but nor of to in on at by for with from as is are was were be been being it "
    "its this that these those which who whom what when where why how not no yes can could should "
    "would will may might must do does did has have had if then than so such into onto over under "
    "about after before between during also only one two each any all both either neither more "
    "most less least other another same their there they them you your we our i he she his her "
    "option options answer correct because while".split()
)


@dataclass
class Finding:
    a: Unit
    b: Unit
    score: float = 0.0
    options_equal: bool = False
    fingerprint_lo: str | None = None
    fingerprint_equal: list[str] = field(default_factory=list)
    similar_by: str = "full"  # "full" or "body" (a shared stimulus is left out of the score)

    def failing(self, fail_at: float) -> list[str]:
        reasons = []
        if self.score >= fail_at:
            reasons.append("similarity")
        if self.options_equal:
            reasons.append("options")
        if len(self.fingerprint_equal) >= FINGERPRINT_FAIL_AT:
            reasons.append("fingerprint")
        return reasons


def _same_group(a: Unit, b: Unit) -> bool:
    return a.group is not None and a.group == b.group


def _score(a: Unit, b: Unit, sets: dict[tuple[str, str], frozenset[str]]) -> tuple[float, str]:
    mode = "body" if _same_group(a, b) else "full"
    return jaccard(sets[(a.id, mode)], sets[(b.id, mode)]), mode


def compare(
    units: list[Unit], report_at: float = REPORT_AT, fail_at: float = FAIL_AT
) -> list[Finding]:
    """Every pair that scores `report_at`, shares an option set or collides in a fingerprint.

    Sorted by score, highest first. A pair in one group (items of one set, parts of one FRQ) is
    scored without the stimulus or sources they share by construction.
    """
    sets: dict[tuple[str, str], frozenset[str]] = {}
    index = LshIndex()
    hasher = MinHasher()
    for position, unit in enumerate(units):
        body_words = unit.body_words()
        context_words = unit.context_words()
        sets[(unit.id, "body")] = shingles(body_words)
        sets[(unit.id, "full")] = shingles(context_words + body_words)
        index.add(position, hasher.signature(sets[(unit.id, "full")]))
        if context_words:
            index.add(position, hasher.signature(sets[(unit.id, "body")]))
    found: dict[tuple[int, int], Finding] = {}

    def entry(i: int, j: int) -> Finding:
        i, j = (i, j) if i < j else (j, i)
        if (i, j) not in found:
            found[(i, j)] = Finding(units[i], units[j])
        return found[(i, j)]

    for i, j in index.candidate_pairs():
        score, mode = _score(units[i], units[j], sets)  # type: ignore[index]
        if score >= report_at:
            finding = entry(i, j)  # type: ignore[arg-type]
            finding.score, finding.similar_by = score, mode
    by_options: dict[tuple[str, ...], list[int]] = defaultdict(list)
    for position, unit in enumerate(units):
        key = unit.option_key()
        if key is not None:
            by_options[key].append(position)
    for members in by_options.values():
        for n, i in enumerate(members):
            for j in members[n + 1 :]:
                entry(i, j).options_equal = True
    by_lo: dict[str, list[int]] = defaultdict(list)
    for position, unit in enumerate(units):
        if unit.fingerprint is not None:
            for lo in unit.lo:
                by_lo[lo].append(position)
    for lo, members in sorted(by_lo.items()):
        for n, i in enumerate(members):
            for j in members[n + 1 :]:
                equal = [
                    part
                    for part in FINGERPRINT_PARTS
                    if units[i].fingerprint[part] == units[j].fingerprint[part]  # type: ignore[index]
                ]
                if len(equal) >= FINGERPRINT_FAIL_AT:
                    finding = entry(i, j)
                    if len(equal) > len(finding.fingerprint_equal):
                        finding.fingerprint_lo, finding.fingerprint_equal = lo, equal
    for (i, j), finding in found.items():
        if finding.score == 0.0:
            finding.score, finding.similar_by = _score(units[i], units[j], sets)
    return sorted(found.values(), key=lambda f: (-f.score, f.a.id, f.b.id))


# -- leak candidates ----------------------------------------------------------------------------


@dataclass(frozen=True)
class Leak:
    exam: str
    source: str  # item id
    what: str  # "key" or "explanation"
    phrase: str
    target: str  # item id, or "FRQ"
    where: str  # "stem", "option B", "stimulus", "FRQ source S2", "FRQ prompt A"


def _content_count(words: list[str]) -> int:
    return sum(1 for w in words if w not in _STOPWORDS and not w.startswith("<") and w != SECTION)


def find_leaks(bank: Bank) -> list[Leak]:
    """Report-only: a key or a distinctive explanation phrase that shows up in another question.

    Within one exam, an item's key text (two or more content words) or a run of explanation words
    (a window of six holding four or more content words and not part of the item's own text) is
    searched in the stems, options and stimuli of the other items and in the FRQ sources and
    prompts. A stimulus the two items share is not a leak. The match is exact on normalized
    words.
    """
    by_exam: dict[str, list[Unit]] = defaultdict(list)
    for unit in bank.units:
        if unit.kind == "item":
            by_exam[unit.exam].append(unit)
    leaks: set[Leak] = set()
    for exam, items in by_exam.items():
        targets: list[tuple[str, str, str]] = []  # (target id, where, padded text)
        window_index: dict[tuple[str, ...], set[tuple[str, str]]] = defaultdict(set)
        for unit in items:
            for where, text in unit.fields.items():
                targets.append((unit.id, where, text))
        for where, text in bank.frq_fields.get(exam, {}).items():
            targets.append(("FRQ", where, text))
        for target, where, text in targets:
            words = text.split()
            for start in range(len(words) - LEAK_WINDOW + 1):
                window_index[tuple(words[start : start + LEAK_WINDOW])].add((target, where))
        for unit in items:
            own = padded(unit.own_text)
            key_words = tokens(unit.key_text)
            if _content_count(key_words) >= 2:
                needle = f" {' '.join(key_words)} "
                for target, where, text in targets:
                    if target == unit.id or needle not in text:
                        continue
                    if where == "stimulus" and text == unit.fields.get("stimulus"):
                        continue
                    leaks.add(Leak(exam, unit.id, "key", " ".join(key_words), target, where))
            words = tokens(unit.explanation)
            runs: dict[tuple[str, str], list[list[int]]] = defaultdict(list)
            for w in range(len(words) - LEAK_WINDOW + 1):
                window = words[w : w + LEAK_WINDOW]
                if _content_count(window) < LEAK_MIN_CONTENT or f" {' '.join(window)} " in own:
                    continue
                for hit in window_index.get(tuple(window), ()):
                    if hit[0] == unit.id:
                        continue
                    if hit[1] == "stimulus" and _owns_stimulus(unit, hit[0], items):
                        continue
                    spans = runs[hit]
                    if spans and spans[-1][1] == w - 1:
                        spans[-1][1] = w
                    else:
                        spans.append([w, w])
            for (target, where), spans in runs.items():
                for start, end in spans:
                    phrase = " ".join(words[start : end + LEAK_WINDOW][:24])
                    leaks.add(Leak(exam, unit.id, "explanation", phrase, target, where))
    return sorted(leaks, key=lambda x: (x.exam, x.source, x.what, x.target, x.where, x.phrase))


def _owns_stimulus(unit: Unit, target: str, items: list[Unit]) -> bool:
    """True when `target` shows the very stimulus `unit` shows (a shared set)."""
    for other in items:
        if other.id == target:
            return other.fields.get("stimulus") == unit.fields.get("stimulus")
    return False
