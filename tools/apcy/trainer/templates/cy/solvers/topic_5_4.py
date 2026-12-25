"""A table of who holds which key, and keyspaces counted by doubling.

Imports nothing that made a key: no apcy.drills, no apcy.verify.
"""

from __future__ import annotations

import re
from fractions import Fraction

from apcy.trainer.template import Printed

# How each kind of confidential message is locked and opened, for sender s and recipient r.
KEYS = {
    "symmetric": "Encrypt and decrypt with their shared key",
    "public-key": "Encrypt with {r}'s public key, decrypt with {r}'s private key",
}


def exchange(q: Printed) -> str:
    (listing,) = [block["text"] for block in q.stem if block["type"] == "code"]
    said = []
    previous = None
    for line in listing.splitlines():
        sender, recipient, mode = re.fullmatch(r"([A-L]) -> ([A-L])  (\S+)", line).groups()
        if sender == recipient or previous not in (None, sender):
            raise ValueError("the messages do not form a chain")
        previous = recipient
        said.append(KEYS[mode].format(r=recipient))
    if len(said) == 1:
        return said[0]
    return "\n".join(f"Message {n}: {text}." for n, text in enumerate(said, 1))


def _keys(bits: int) -> int:
    """Count the bit strings: each added bit gives every string two continuations."""
    total = 1
    for _ in range(bits):
        total += total
    return total


def _exponent(total: int) -> int:
    steps = 0
    while total > 1:
        if total % 2:
            raise ValueError("not a power of two")
        total //= 2
        steps += 1
    return steps


def keyspace(q: Printed):
    (text,) = [block["text"] for block in q.stem]
    if found := re.fullmatch(r"An algorithm uses keys that are (\d+) bits long.*possible\?", text):
        return f"2^{_exponent(_keys(int(found[1])))}"
    if found := re.fullmatch(r"Keys are (\d+) bits long.*On average.*What is n\?", text):
        return Fraction(_exponent(_keys(int(found[1])) // 2))
    if found := re.fullmatch(r"A (\d+)-bit key is made longer.*becomes ([\d,]+) times.*", text):
        bits, factor = int(found[1]), int(found[2].replace(",", ""))
        length = bits
        while _keys(length) < factor * _keys(bits):
            length += 1
        if _keys(length) != factor * _keys(bits):
            raise ValueError("no whole number of bits gives that factor")
        return Fraction(length)
    found = re.fullmatch(r"Two settings.* (\d+)-bit keys \(setting A\) and (\d+)-bit keys.*", text)
    sizes = {"A": _keys(int(found[1])), "B": _keys(int(found[2]))}
    less, more = sorted(sizes, key=sizes.get)
    if sizes[less] == sizes[more]:
        raise ValueError("the settings are the same size")
    return f"{more} has {sizes[more] // sizes[less]:,} times as many keys as {less}"
