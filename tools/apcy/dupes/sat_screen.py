"""Deterministic SAT draft-pair evidence.

    from pathlib import Path
    from apcy.dupes.sat_screen import screen

    result = screen(Path("items/sat"), Path("registry/scenarios.yaml"))

The report uses the SAT ledger inventory format and item hashes. Its rows are
ordered by rule and item ids, with the source first for directional matches.
"""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import chain, combinations, pairwise
from pathlib import Path
from typing import Any

from apcy import sat_blueprint_constants as K
from apcy.dupes import REGISTRY_CATEGORIES, registry_entries
from apcy.dupes.bank import FINGERPRINT_PARTS
from apcy.dupes.checks import _STOPWORDS, LEAK_MIN_CONTENT, LEAK_WINDOW
from apcy.dupes.minhash import shingles
from apcy.dupes.normalize import RegistryMasks, registry_masks
from apcy.dupes.sat_screen_text import NUMBER, Text, is_number, item_lines, tokenize
from apcy.sat_evidence import inventory_hash
from apcy.sat_items import item_hash, load_item

_PPM = 1_000_000
_VIEWS = ("stimulus", "prompt", "full")
_STOP = _STOPWORDS | {"choice", "choices", "incorrect"}
# Unit-bearing results can match after delimited TeX and prose share a token stream.
_UNIT_NAMES = (
    "mm|millimeters?|cm|centimeters?|m|meters?|km|kilometers?|inches?|ft|feet|foot|yd|yards?|mi|miles?",
    "mg|milligrams?|g|grams?|kg|kilograms?|oz|ounces?|lb|pounds?",
    "ml|milliliters?|l|liters?|gallons?",
    "s|sec|seconds?|min|minutes?|h|hours?|days?|weeks?|months?|years?|mph",
    "dollars?|cents?|euros?|degrees?|radians?|units?|percent|%|°",
    "books?|students?|people|bees?|pages?|copies|tickets?|points?|items?",
)
_UNIT = r"(?:(?:square|cubic) )?(?:" + "|".join(_UNIT_NAMES) + r")(?: \^ (?:[23]|\{ [23] \}))?"
_AMOUNT = rf"(?:\( {NUMBER} \)|{NUMBER})"
_QUANTITY = rf"[+-]? ?{_AMOUNT}(?: / {_AMOUNT})?"
_VALUE_UNIT = re.compile(
    rf"(?<![\w.])(?P<value>{_QUANTITY}) (?P<unit>{_UNIT}(?:(?: per | / ){_UNIT})?)(?!\w)"
    rf"|(?P<sign>[+-] )?(?P<currency>[$€£]) (?P<amount>{_AMOUNT})(?![\w.])"
)
_QUANTITY_PUNCTUATION = str.maketrans("", "", " ()")
_UNIT_ALIASES = {"%": "percent", "°": "degrees", "$": "dollars", "€": "euros", "£": "pounds"}

Clue = tuple[str, tuple[str, ...]]
ShingleSet = frozenset[str]


@dataclass
class Prepared:
    id: str
    hash: str
    views: dict[tuple[str, str], ShingleSet]
    literal_options: tuple[tuple[str, ...], ...]
    masked_options: tuple[tuple[str, ...], ...]
    collapsed: bool
    stem: tuple[str, ...]
    templates: tuple[tuple[str, ...], ...]
    skill: str
    fingerprint: dict[str, str]
    key: Text | None
    rationale: list[Text]
    fields: list[tuple[str, Text]]


def _view_tokens(texts: list[Text], stream: str) -> tuple[str, ...]:
    return tuple(chain.from_iterable(getattr(text, stream) for text in texts))


def _prepare(item: dict[str, Any], base: Path, masks: RegistryMasks | None) -> Prepared:
    stimulus, prompt, stem, rationale = item_lines(item, base)
    options = item.get("options", {})
    lines = dict.fromkeys(chain((line for _, line in chain(prompt, rationale)), options.values()))
    texts = {line: tokenize(line, masks) for line in lines}
    stimulus_texts = [texts[line] for _, line in stimulus]
    prompt_texts = [texts[line] for _, line in prompt]
    option_texts = [texts[options[letter]] for letter in sorted(options)]
    option_views = {
        stream: tuple(sorted(getattr(option, stream) for option in option_texts))
        for stream in K.SCREEN_STREAMS
    }
    literal_options, masked_options = option_views["literal"], option_views["masked"]
    collapsed = (
        len(masked_options) == 4 and len(set(masked_options)) == 1 and len(set(literal_options)) > 1
    )
    views = {}
    for stream in K.SCREEN_STREAMS:
        context = _view_tokens(stimulus_texts, stream)
        body = _view_tokens(prompt_texts, stream)
        full = body + tuple(chain.from_iterable(option_views[stream]))
        for view, tokens in zip(_VIEWS, (context, body, full), strict=True):
            views[stream, view] = shingles(tokens, K.SCREEN_SHINGLE)
    fields = [(field, texts[line]) for field, line in prompt]
    fields += [(f"option {letter}", texts[value]) for letter, value in sorted(options.items())]
    return Prepared(
        item["id"],
        item_hash(item, base),
        views,
        literal_options,
        masked_options,
        collapsed,
        _view_tokens([texts[line] for _, line in stem], "literal"),
        tuple(chain.from_iterable(text.templates for text in prompt_texts)),
        item["slot"]["skill"],
        item["fingerprint"],
        texts[options[item["key"]]] if options else None,
        [texts[line] for _, line in rationale],
        fields,
    )


def _similarities(a: Prepared, b: Prepared) -> dict[str, tuple[Fraction, dict[str, Any]]]:
    best: dict[str, tuple[Fraction, dict[str, Any]]] = {}
    for (stream, view), left in a.views.items():
        right = b.views[stream, view]
        if (
            not left
            or not right
            or (stream == "masked" and view == "full" and (a.collapsed or b.collapsed))
        ):
            continue
        # Even perfect containment cannot report if the shingle counts are too far apart.
        if min(len(left), len(right)) * _PPM < K.SCREEN_REPORT_PPM * max(len(left), len(right)):
            continue
        shared = len(left & right)
        total = len(left) + len(right) - shared
        if shared * _PPM < K.SCREEN_REPORT_PPM * total:
            continue
        score = Fraction(shared, total)
        rule = "stimulus-similarity" if view == "stimulus" else "prompt-similarity"
        if rule not in best or score > best[rule][0]:
            best[rule] = (
                score,
                {
                    "stream": stream,
                    "view": view,
                    "shared_shingles": shared,
                    "union_shingles": total,
                    "blocking_threshold_met": shared * _PPM >= K.SCREEN_BLOCK_PPM * total,
                },
            )
    return best


def _content(word: str) -> bool:
    return len(word) >= 2 and word[0].isalpha() and word not in _STOP


def _word(token: str) -> bool:
    return token[0].isalnum() or is_number(token)


def _clues(text: Text) -> set[Clue]:
    tokens = text.literal
    # Keep the sign on a number in a prose sequence, even though punctuation is dropped.
    words = tuple(
        tokens[i - 1] + token if i and tokens[i - 1] in ("-", "+") and is_number(token) else token
        for i, token in enumerate(tokens)
        if _word(token)
    )
    clues: set[Clue] = set()
    for i in range(len(words) - LEAK_WINDOW + 1):
        phrase = words[i : i + LEAK_WINDOW]
        if sum(map(_content, phrase)) >= LEAK_MIN_CONTENT:
            clues.add(("sequence", phrase))
    # Test verbatim shorter phrases with content words at both ends. This screens for
    # candidates for distinctiveness and leaves meaning and relevance to a reviewer.
    for i, token in enumerate(tokens):
        if not _content(token):
            continue
        for j in range(i + 1, min(i + LEAK_WINDOW - 1, len(tokens))):
            if _content(tokens[j]):
                clues.add(("short-phrase", tokens[i : j + 1]))
    for equation in text.equations:
        cuts = [-1, *(i for i, token in enumerate(equation) if token == "="), len(equation)]
        sides = [equation[i + 1 : j] for i, j in pairwise(cuts)]
        for lhs, rhs in pairwise(sides):
            if lhs and rhs and any(is_number(t) or t in "+-*/^" for t in (*lhs, *rhs)):
                clues.add(("worked-equation", (*lhs, "=", *rhs)))
    for match in _VALUE_UNIT.finditer(text.quantity_text):
        value = (match["value"] or (match["sign"] or "") + match["amount"]).translate(
            _QUANTITY_PUNCTUATION
        )
        try:
            value = str(Fraction(value))
        except (ValueError, ZeroDivisionError):
            continue
        unit = match["unit"] or match["currency"]
        clues.add(("value-with-unit", (value, _UNIT_ALIASES.get(unit, unit))))
    return clues


def _leaks(items: list[Prepared]) -> dict[tuple[str, str, str], dict[str, Any]]:
    sources: dict[Clue, set[tuple[str, str]]] = defaultdict(set)
    rationales: dict[str, set[Clue]] = {}
    for item in items:
        rationale = set().union(*map(_clues, item.rationale))
        rationales[item.id] = rationale
        for clue in rationale:
            sources[clue].add((item.id, "rationale"))
        if item.key:
            for clue in _clues(item.key):
                sources[clue].add((item.id, "key"))

    # Keep the longest example of each kind for each source and target field.
    # Lexical order breaks ties independently of hash iteration order.
    hits: dict[tuple[str, str, str], dict[tuple[str, str, str], tuple[int, tuple[str, ...]]]] = {}
    for item in items:
        targets = [(field, _clues(text)) for field, text in item.fields]
        targets.append(("rationale", rationales[item.id]))
        for field, clues in targets:
            for kind, phrase in clues & sources.keys():
                if field == "rationale" and kind != "sequence":
                    continue
                for source, source_field in sources[kind, phrase]:
                    if source == item.id or (field == "rationale" and source_field != "rationale"):
                        continue
                    rule = "answer-phrase" if kind == "short-phrase" else "key-leak"
                    hit = hits.setdefault((rule, source, item.id), {})
                    location = (kind, source_field, field)
                    rank = (-len(phrase), phrase)
                    if location not in hit or rank < hit[location]:
                        hit[location] = rank
    return {
        key: {
            "matches": [
                {"kind": kind, "source": source, "target": target, "text": " ".join(phrase)}
                for (kind, source, target), (_, phrase) in sorted(matches.items())
            ]
        }
        for key, matches in hits.items()
    }


def screen(root: Path, registry: Path) -> dict[str, Any]:
    """Screen the authored SAT YAML beneath an items directory, including route alternatives.

    Return JSON-ready evidence with the sorted inventory, inventory hash, pair count,
    and one row per (rule, item ids). Similarity rows carry floored exact Jaccard ppm
    and the winning stream and view. Structural and leak rows have a null score.
    Invalid item records, duplicate ids and unreadable inputs raise an error.
    """
    if not root.is_dir():
        raise ValueError(f"{root}: expected an SAT items directory")
    entries, errors = registry_entries(
        registry, categories=(*REGISTRY_CATEGORIES, ("settings", "<name>"), ("objects", "<name>"))
    )
    if errors:
        raise ValueError("\n".join(errors))
    masks = registry_masks(("<name>", name) for _, name in entries)
    items: dict[str, Prepared] = {}
    for path in sorted(root.rglob("*.yaml")):
        if path.name.endswith(".fig.yaml"):
            continue
        record, problems = load_item(path)
        if record is None:
            raise ValueError("\n".join(map(str, problems)))
        ident = record["id"]
        if ident in items:
            raise ValueError(f"{path}: duplicate SAT item id {ident}")
        items[ident] = _prepare(record, path.parent, masks)

    ordered = [items[ident] for ident in sorted(items)]
    inventory = [{"id": item.id, "hash": item.hash} for item in ordered]
    rows = []

    def add(
        rule: str, ids: tuple[str, str], evidence: dict[str, Any], ppm: int | None = None
    ) -> None:
        rows.append(
            {
                "rule": rule,
                "items": list(ids),
                "hashes": [items[ident].hash for ident in ids],
                "evidence": evidence,
                "score_ppm": ppm,
            }
        )

    for a, b in combinations(ordered, 2):
        ids = (a.id, b.id)
        for rule, (score, evidence) in _similarities(a, b).items():
            add(rule, ids, evidence, score.numerator * _PPM // score.denominator)
        raw = a.collapsed or b.collapsed
        left, right = (
            (a.literal_options, b.literal_options) if raw else (a.masked_options, b.masked_options)
        )
        if left and left == right:
            add(
                "option-multiset",
                ids,
                {"stream": "literal" if raw else "masked", "options": [" ".join(t) for t in left]},
            )
        if a.stem and a.stem == b.stem:
            add("stem-identical", ids, {"stem": " ".join(a.stem)})
        if a.templates and a.templates == b.templates:
            add("math-template", ids, {"template": [" ".join(t) for t in a.templates]})
        if a.skill == b.skill:
            equal = [
                part for part in FINGERPRINT_PARTS if a.fingerprint[part] == b.fingerprint[part]
            ]
            if len(equal) >= 3:
                add("fingerprint-match", ids, {"skill": a.skill, "equal_fields": equal})
    for (rule, source, target), evidence in _leaks(ordered).items():
        add(rule, (source, target), evidence)
    return {
        "inventory": inventory,
        "inventory_hash": inventory_hash(inventory),
        "pair_count": len(items) * (len(items) - 1) // 2,
        "rows": sorted(rows, key=lambda row: (row["rule"], row["items"])),
    }
