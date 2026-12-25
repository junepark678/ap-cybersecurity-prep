"""A table of who holds which key, and keyspaces counted by doubling.

Every option in words is read and judged on its own.

Imports nothing that made a key: no apcy.drills, no apcy.verify.
"""

from __future__ import annotations

import re
from fractions import Fraction

from apcy.trainer.template import Printed, plain_text

# For each way of sending, the key that locks and the key that opens, for recipient r.
KEYS = {
    "symmetric": ("shared", "shared"),
    "public-key": ("{r} public", "{r} private"),
}
ONE = r"(?:[A-L]'s (?:public|private) key|[Tt]heir shared key)"


def _named(words: str) -> str:
    """The key an option's words name."""
    if words.lower() == "their shared key":
        return "shared"
    owner, kind = re.fullmatch(r"([A-L])'s (public|private) key", words).groups()
    return f"{owner} {kind}"


def _claim(line: str) -> tuple[str, ...]:
    """The keys one line of an option names, encrypting before decrypting."""
    if found := re.fullmatch(rf"Encrypt and decrypt with ({ONE})", line):
        return (_named(found[1]),) * 2
    if found := re.fullmatch(rf"Encrypt with ({ONE}), decrypt with ({ONE})", line):
        return (_named(found[1]), _named(found[2]))
    return (_named(line),)


def _lines(words: str) -> list[tuple[str, tuple[str, ...]]]:
    """An option as (label, keys), one for each line."""
    said = []
    for line in words.splitlines():
        label, _, claim = line.rpartition(": ")
        said.append((label, _claim(claim.removesuffix("."))))
    return said


def _holding(q: Printed, question: str) -> list[str]:
    """The questions about who holds a key, judged by what each option claims."""
    facts = q.stem[0]["text"]
    if question == "Which key recovers the file?":
        owner = re.match(r"([A-L]) encrypts a file with \1's own public key", facts)[1]
        right = f"{owner}'s private key"
    else:
        right = {
            "Which key should be published?": r"The public key of the pair",
            "What should happen next?": r"Discard both keys .*new pair",
            "What can the holder of that copy do with it?": r"Encrypt .*private key opens",
        }[question]
    return [i for i, content in q.options if re.fullmatch(right, plain_text(content))]


def exchange(q: Printed) -> list[str]:
    question = q.stem[-1]["text"]
    listings = [block["text"] for block in q.stem if block["type"] == "code"]
    if not listings:
        return _holding(q, question)
    messages = []
    previous = None
    for line in listings[0].splitlines():
        sender, recipient, mode = re.fullmatch(r"([A-L]) -> ([A-L])  (\S+)", line).groups()
        if sender == recipient or previous not in (None, sender):
            raise ValueError("the messages do not form a chain")
        previous = recipient
        messages.append(tuple(key.format(r=recipient) for key in KEYS[mode]))
    if question.startswith("Which keys encrypt and decrypt"):
        wanted = messages
    elif "sender encrypt" in question:
        wanted = [(lock,) for lock, _ in messages]
    elif "recipient decrypt" in question:
        wanted = [(open_,) for _, open_ in messages]
    elif question.startswith("One participant receives message 1"):
        wanted = [(messages[0][1],), (messages[1][0],)]
    else:
        raise ValueError(f"unknown question: {question}")
    labels = [""] if len(messages) == 1 else ["Message 1", "Message 2"]
    if question.startswith("One participant"):
        labels = ["To open message 1", "To encrypt message 2"]
    truth = list(zip(labels, wanted, strict=True))
    return [i for i, content in q.options if _lines(plain_text(content)) == truth]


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
    if found := re.fullmatch(
        r"An algorithm uses keys that are (\d+) bits long.*How many keys are possible\?.*", text
    ):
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
    right = []
    for identifier, content in q.options:
        more, times, less = re.fullmatch(
            r"([AB]) has ([\d,]+) times as many keys as ([AB])", plain_text(content)
        ).groups()
        if more != less and sizes[more] == int(times.replace(",", "")) * sizes[less]:
            right.append(identifier)
    return right
