"""Word 5-gram shingles, Jaccard similarity and a MinHash locality-sensitive index.

The index only proposes candidate pairs. Every reported score is the exact Jaccard of the two
shingle sets, so the numbers in the report do not depend on the signature size.
"""

from __future__ import annotations

import hashlib
import random
from collections import defaultdict
from collections.abc import Hashable, Iterable, Sequence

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
        self.buckets: dict[tuple[int, tuple[int, ...]], list[Hashable]] = defaultdict(list)

    def add(self, key: Hashable, signature: tuple[int, ...]) -> None:
        for band in range(len(signature) // self.rows):
            start = band * self.rows
            self.buckets[(band, signature[start : start + self.rows])].append(key)

    def candidate_pairs(self) -> set[tuple[Hashable, Hashable]]:
        pairs: set[tuple[Hashable, Hashable]] = set()
        for members in self.buckets.values():
            if len(members) < 2:
                continue
            ordered = sorted(set(members))  # type: ignore[type-var]
            for i, first in enumerate(ordered):
                for second in ordered[i + 1 :]:
                    pairs.add((first, second))
        return pairs
