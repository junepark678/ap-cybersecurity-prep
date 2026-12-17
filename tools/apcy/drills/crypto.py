"""Confidentiality exchanges and abstract binary key counts."""

import re
from random import Random

from apcy.drills.model import Drill, Solution, require, unique
from apcy.verify.helpers import keys


def exchange(rng: Random) -> str:
    a, b, c = rng.sample("ABCDEF", 3)
    destination = rng.choice((a, c))
    modes = rng.choices(("symmetric", "public-key"), k=2)
    return f"{a} -> {b}  {modes[0]}\n{b} -> {destination}  {modes[1]}"


def key_sequence(text: str) -> Solution:
    lines = text.splitlines()
    require(len(lines) == 2, "expected two messages")
    answers = []
    receivers = []
    for line in lines:
        match = re.fullmatch(r"([A-F]) -> ([A-F])  (symmetric|public-key)", line)
        require(match is not None, "unknown exchange")
        sender, receiver, mode = match.groups()
        require(sender != receiver, "self-message")
        if receivers:
            require(sender == receivers[-1], "disconnected exchange")
        receivers.append(receiver)
        pair = []
        for step in ("encrypt", "decrypt"):
            if mode == "symmetric":
                key = keys.symmetric_key(step)
            else:
                key = keys.asymmetric_key("confidentiality", step, sender, receiver)
            pair.append(f"{key.owner} {key.kind}" if key.owner else key.kind)
        answers.append(" → ".join(pair))
    require(answers[0] != answers[1], "identical key sequences")
    return Solution(" / ".join(answers), f"Recipients in order are {' and '.join(receivers)}.")


def lengths(rng: Random) -> str:
    low = rng.randint(8, 240)
    a, b = rng.sample((low, low + rng.randint(1, 16)), 2)
    return f"A {a} bits    B {b} bits"


def compare(text: str) -> Solution:
    match = re.fullmatch(r"A ([1-9]\d{0,2}) bits    B ([1-9]\d{0,2}) bits", text)
    require(match is not None, "invalid binary key lengths")
    a, b = map(int, match.groups())
    sizes = {"A": keys.keyspace(a), "B": keys.keyspace(b)}
    winner = unique(label for label, size in sizes.items() if size == max(sizes.values()))
    factor = sizes[winner] // min(sizes.values())
    return Solution(f"{winner}, factor {factor}", f"2^({max(a, b)} − {min(a, b)}) = {factor}")


CRYPTO = {
    "key-exchange": Drill(
        "Follow the keys",
        "Each arrow carries a new confidential message from left to right. For each line, "
        "give the encryption key then the decryption key. Identify a public or private key "
        "by its owner. Use shared for the secret held by the two endpoints of a symmetric "
        "exchange. Each letter represents a different participant.",
        exchange,
        key_sequence,
    ),
    "keyspace": Drill(
        "Compare keyspaces",
        "A and B use the same hypothetical algorithm. Every bit string of the stated length "
        "is a possible key. Which setting has more keys, and by what exact integer factor?",
        lengths,
        compare,
    ),
}
