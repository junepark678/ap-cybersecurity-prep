"""Near-duplicates between Trainer items and the mock sources, and within the Trainer bank.

Text is normalized and shingled as `apcy dupes` does it, so numbers, names and addresses are
masked. A short question is mostly its own generic form, so the mask is trusted only for longer
text. docs/dupes.md records this rule and the scores it rests on.

Each pair is scored on three views: the passage, the prompt (passage and stem) and the full text
(passage, stem and sorted options).
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from apcy.dupes import bank, normalize, registry_entries
from apcy.dupes.minhash import shingles
from apcy.dupes.normalize import RegistryMasks, block_lines, registry_masks, tokens

LONG = 20  # masked tokens on both sides before masked numbers are trusted
FULL_FAIL = 0.5  # the cross-bank limit `apcy dupes` uses for drills against exams
PROMPT_FAIL = 0.7
PASSAGE_FAIL = 0.5  # always with numbers as written: two tables of one shape mask alike
SHORT_FAIL = 0.7  # full text with numbers as written, when either side is short
SOURCES = {"exams": "exams", "calculus-bc": "items/calculus-bc", "sat": "items/sat"}
VIEWS = ("full", "prompt", "passage")
CACHE = Path("build/trainer-mocks.json")


@dataclass
class View:
    size: int  # masked tokens
    masked: frozenset[int]
    literal: frozenset[int] | None


@dataclass
class Text:
    id: str
    source: str  # a key of SOURCES, or "trainer"
    views: dict[str, View]


@dataclass(frozen=True)
class Match:
    score: float
    view: str
    fails: bool
    item: str
    other: str
    source: str


def _hashed(words: list[str]) -> frozenset[int]:
    return frozenset(
        int.from_bytes(hashlib.blake2b(gram.encode(), digest_size=8).digest(), "big")
        for gram in shingles(words)
    )


def _words(lines: Iterable[str]) -> list[str]:
    return [word for line in lines for word in tokens(line)]


def _views(
    masked: tuple[list[str], list[str], list[str]],
    literal: tuple[list[str], list[str], list[str]] | None,
) -> dict[str, View]:
    """Views from (passage lines, stem lines, option texts)."""

    def texts(parts: tuple[list[str], list[str], list[str]]) -> dict[str, list[str]]:
        passage = _words(parts[0])
        prompt = passage + _words(parts[1])
        full = prompt + [w for o in sorted(parts[2]) for w in (bank.SECTION, *tokens(o))]
        return {"full": full, "prompt": prompt, "passage": passage}

    plain = texts(masked)
    exact = texts(literal) if literal else {}
    return {
        name: View(
            len(plain[name]),
            _hashed(plain[name]),
            _hashed(exact[name]) if literal else None,
        )
        for name in VIEWS
        if plain[name]
    }


def item_text(data: dict[str, Any], masks: RegistryMasks | None, seen: dict | None = None) -> Text:
    """The compared text of one Trainer item. `seen` keeps lines already normalized."""
    seen = {} if seen is None else seen

    def read(line: str, literal: bool) -> str:
        if (line, literal) not in seen:
            seen[line, literal] = normalize.normalize(line, masks, literal_numbers=literal)
        return seen[line, literal]

    passage = block_lines(data.get("passage"))
    passage += [
        block["long_description"]
        for block in data.get("passage") or []
        if isinstance(block, dict) and isinstance(block.get("long_description"), str)
    ]
    answer = data.get("answer") if isinstance(data.get("answer"), dict) else {}
    options = [
        " ".join(block_lines(option.get("content")))
        for option in answer.get("options") or []
        if isinstance(option, dict)
    ]
    raw = (passage, block_lines(data.get("stem")), options)

    def normalized(literal: bool) -> tuple[list[str], list[str], list[str]]:
        return tuple([read(line, literal) for line in part] for part in raw)

    return Text(str(data.get("id")), "trainer", _views(normalized(False), normalized(True)))


def _mock_text(unit: bank.Unit, source: str) -> Text:
    literal = None
    if unit.fields:
        stem = unit.fields.get("stem", unit.fields.get("prompt", ""))
        literal = (
            [unit.fields.get("stimulus", "")],
            [stem],
            [text for name, text in unit.fields.items() if name.startswith("option ")],
        )
    return Text(unit.id, source, _views((unit.context, unit.body, unit.options), literal))


def _cache_key(root: Path, registry: Path) -> str:
    """Everything the mock views depend on."""
    seen = hashlib.sha256()
    paths = [*sorted(Path(__file__).parent.glob("*.py")), registry]  # every step of the reading
    for directory in SOURCES.values():
        paths += sorted((root / directory).rglob("*.yaml"))
    for path in paths:
        if path.is_file():
            seen.update(f"{path}\0".encode())
            seen.update(hashlib.sha256(path.read_bytes()).digest())
    return seen.hexdigest()


def _masks(root: Path) -> tuple[RegistryMasks | None, list[str], Path]:
    registry = root / "registry/scenarios.yaml"
    entries, errors = registry_entries(registry)
    return registry_masks(entries), errors, registry


def _mock_texts(root: Path, masks: RegistryMasks | None, registry: Path) -> tuple[list[Text], list]:
    cache = root / CACHE
    key = _cache_key(root, registry)
    try:
        saved = json.loads(cache.read_text(encoding="utf-8"))
        if saved["key"] == key:
            return [
                Text(
                    ident,
                    source,
                    {
                        name: View(
                            size,
                            frozenset(masked),
                            None if literal is None else frozenset(literal),
                        )
                        for name, (size, masked, literal) in views.items()
                    },
                )
                for ident, source, views in saved["texts"]
            ], []
    except (OSError, ValueError, KeyError, TypeError):
        pass
    texts, errors = [], []
    for source, directory in SOURCES.items():
        if (root / directory).is_dir():
            loaded = bank.load_bank([root / directory], [], masks, skip_fixtures=True)
            errors += loaded.errors
            texts += [_mock_text(unit, source) for unit in loaded.units]
    if not errors:
        cache.parent.mkdir(parents=True, exist_ok=True)
        rows = [
            [
                text.id,
                text.source,
                {
                    name: [
                        view.size,
                        sorted(view.masked),
                        None if view.literal is None else sorted(view.literal),
                    ]
                    for name, view in text.views.items()
                },
            ]
            for text in texts
        ]
        cache.write_text(json.dumps({"key": key, "texts": rows}), encoding="utf-8")
    return texts, errors


class Index:
    """Shared-shingle counts give the exact Jaccard score without scoring unrelated pairs."""

    def __init__(self, texts: list[Text]) -> None:
        self.texts = texts
        self.postings: dict[tuple[str, str, int], list[int]] = defaultdict(list)
        for position, text in enumerate(texts):
            for name, view in text.views.items():
                for kind, grams in (("masked", view.masked), ("literal", view.literal)):
                    for gram in grams or ():
                        self.postings[(name, kind, gram)].append(position)

    def _scores(self, name: str, kind: str, grams: frozenset[int]) -> dict[int, float]:
        shared: Counter[int] = Counter()
        for gram in grams:
            shared.update(self.postings.get((name, kind, gram), ()))
        return {
            position: count
            / (len(grams) + len(getattr(self.texts[position].views[name], kind)) - count)
            for position, count in shared.items()
        }

    def matches(self, text: Text) -> list[Match]:
        """One match per other text that shares anything: its highest failing view, or else its
        highest masked score."""
        best: dict[int, tuple[bool, float, str]] = {}

        def offer(position: int, score: float, name: str, fails: bool) -> None:
            if (fails, score) > best.get(position, (False, -1.0, ""))[:2]:
                best[position] = (fails, score, name)

        for name, view in text.views.items():
            masked = self._scores(name, "masked", view.masked)
            literal = self._scores(name, "literal", view.literal) if view.literal else {}
            for position in masked.keys() | literal.keys():
                long = min(view.size, self.texts[position].views[name].size) >= LONG
                if name == "passage":
                    score = literal.get(position, 0.0)
                    if long:  # a short shared line is no evidence, and no pair worth listing
                        offer(position, score, name, score >= PASSAGE_FAIL)
                    continue
                score = masked.get(position, 0.0)
                if long:
                    limit = FULL_FAIL if name == "full" else PROMPT_FAIL
                    offer(position, score, name, score >= limit)
                    continue
                offer(position, score, name, False)
                if name == "full" and literal.get(position, 0.0) >= SHORT_FAIL:
                    offer(position, literal[position], name, True)
        return [
            Match(score, name, fails, text.id, self.texts[p].id, self.texts[p].source)
            for p, (fails, score, name) in best.items()
        ]


@dataclass
class Result:
    failing: list[Match]
    highest: dict[str, Match]  # per mock source
    errors: list[str]


def compare(root: Path, items: list[tuple[dict[str, Any], str]], selected: set[str]) -> Result:
    """Score the selected Trainer items against the mocks and every other item.

    `items` is every item of the bank as (data, origin). Every template variant is compared with
    the mocks, and with no Trainer item: variants of one template are alike by design.
    """
    masks, errors, registry = _masks(root)
    mocks, mock_errors = _mock_texts(root, masks, registry)
    errors += mock_errors

    seen: dict = {}  # the variants of a template repeat most of their lines
    compared = [(item_text(data, masks, seen), origin) for data, origin in items]
    against = Index(mocks)
    within = Index([text for text, origin in compared if origin != "template"])
    origins = {text.id: origin for text, origin in compared}
    failing: list[Match] = []
    highest: dict[str, Match] = {}
    paired: set[frozenset[str]] = set()
    for text, origin in compared:
        if text.id not in selected:
            continue
        for match in against.matches(text):
            best = highest.get(match.source)
            if best is None or (match.score, best.other) > (best.score, match.other):
                highest[match.source] = match
            if match.fails:
                failing.append(match)
        if origin == "template":
            continue
        for match in within.matches(text):
            pair = frozenset((match.item, match.other))
            if len(pair) < 2 or pair in paired or not match.fails:
                continue
            if origin == "drill" and origins[match.other] == "drill":
                continue  # `apcy dupes` already gates drills against each other
            paired.add(pair)
            failing.append(match)
    failing.sort(key=lambda m: (m.item, -m.score, m.other))
    return Result(failing, highest, errors)
