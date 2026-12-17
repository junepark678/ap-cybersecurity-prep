"""Word 5-gram shingles, Jaccard similarity, and two ways to propose candidate pairs.

MinHash banding is fast and probabilistic (a pair at Jaccard 0.5 is missed about once in 270).
The prefix filter is exact: every pair at Jaccard 0.5 or more is proposed. The checks use both.
Neither decides anything: every reported score is the exact Jaccard of the two shingle sets, so
the numbers in the report do not depend on the signature size.
"""

from __future__ import annotations

import hashlib
import random
from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator, Sequence

SHINGLE_WORDS = 5
PERMUTATIONS = 126
BAND_ROWS = 3  # 42 bands of 3 rows: a pair at Jaccard 0.5 is proposed with probability 0.996
_MASK = (1 << 64) - 1


def shingles(words: Sequence[str], size: int = SHINGLE_WORDS) -> frozenset[str]:
    """Overlapping word n-grams; a text shorter than `size` is one shingle of all its words."""
    if not words:
        return frozenset()
    if len(words) < size:
        return frozenset([" ".join(words)])
    return frozenset(" ".join(words[i : i + size]) for i in range(len(words) - size + 1))


def jaccard(a: frozenset[str], b: frozenset[str]) -> float:
    if not a or not b:
        return 0.0
    union = len(a | b)
    return len(a & b) / union if union else 0.0


def _hash64(text: str) -> int:
    return int.from_bytes(hashlib.blake2b(text.encode("utf-8"), digest_size=8).digest(), "big")


class MinHasher:
    """Deterministic MinHash: the same shingles always give the same signature."""

    def __init__(self, permutations: int = PERMUTATIONS, seed: int = 20260217) -> None:
        rng = random.Random(seed)
        self.params = [(rng.getrandbits(64) | 1, rng.getrandbits(64)) for _ in range(permutations)]

    def signature(self, items: Iterable[str]) -> tuple[int, ...]:
        hashed = [_hash64(item) for item in items]
        if not hashed:
            return ()
        return tuple(min((a * x + b) & _MASK for x in hashed) for a, b in self.params)


class LshIndex:
    """Bands of signature rows hashed into buckets; items sharing a bucket are candidates."""

    def __init__(self, rows: int = BAND_ROWS) -> None:
        self.rows = rows
        self.buckets: dict[tuple[int, tuple[int, ...]], list[int]] = defaultdict(list)

    def add(self, key: int, signature: tuple[int, ...]) -> None:
        for band in range(len(signature) // self.rows):
            start = band * self.rows
            self.buckets[(band, signature[start : start + self.rows])].append(key)

    def candidate_pairs(self) -> set[tuple[int, int]]:
        pairs: set[tuple[int, int]] = set()
        for members in self.buckets.values():
            if len(members) < 2:
                continue
            ordered = sorted(set(members))
            for i, first in enumerate(ordered):
                for second in ordered[i + 1 :]:
                    pairs.add((first, second))
        return pairs


def prefix_pairs(sets: Sequence[frozenset[str]]) -> Iterator[tuple[int, int]]:
    """Guarantee recall at 0.5 by indexing prefixes in a common rare-first ordering."""
    frequency = Counter(gram for grams in sets for gram in grams)
    postings: dict[str, list[int]] = defaultdict(list)
    for index, grams in enumerate(sets):
        # At least ceil(len(grams) / 2) grams must be shared. If the first common
        # gram were outside either prefix, that set could not share enough grams.
        prefix = sorted(grams, key=lambda gram: (frequency[gram], gram))[: len(grams) // 2 + 1]
        for gram in prefix:
            for previous in postings[gram]:
                yield previous, index
            postings[gram].append(index)
