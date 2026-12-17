"""Confidentiality exchanges and abstract binary key counts."""

import re
from random import Random

from apcy.drills.model import Drill, Solution, require, unique
from apcy.verify.helpers import keys


def exchange(rng: Random) -> str:
    a, b, c = rng.sample("ABCDEFGHIJKL", 3)
    destination = rng.choice((a, c))
    modes = rng.choices(("symmetric", "public-key"), k=2)
    return f"{a} -> {b}  {modes[0]}\n{b} -> {destination}  {modes[1]}"


def key_sequence(text: str) -> Solution:
    lines = text.splitlines()
    require(len(lines) == 2, "expected two messages")
    answers = []
    receivers = []
    participants = []
    for line in lines:
        match = re.fullmatch(r"([A-L]) -> ([A-L])  (symmetric|public-key)", line)
        require(match is not None, "unknown exchange")
        sender, receiver, mode = match.groups()
        require(sender != receiver, "self-message")
        if receivers:
            require(sender == receivers[-1], "disconnected exchange")
        receivers.append(receiver)
        participants.append(sender + receiver if mode == "symmetric" else receiver)
        pair = []
        for step in ("encrypt", "decrypt"):
            if mode == "symmetric":
                key = keys.symmetric_key(step)
            else:
                key = keys.asymmetric_key("confidentiality", step, sender, receiver)
            pair.append(f"{key.owner} {key.kind}" if key.owner else key.kind)
        answers.append(" → ".join(pair))
    require(answers[0] != answers[1], "identical key sequences")
    return Solution(
        " / ".join(answers),
        f"Recipients in order are {' and '.join(receivers)}.",
        " ".join(participants),
    )


def lengths(rng: Random) -> str:
    low = rng.randint(8, 240)
    delta = rng.randint(1, 16)
    shape = rng.choice(("Compare", "Compare", "Count keys", "Average guesses", "Extend"))
    if shape == "Compare":
        a, b = rng.sample((low, low + delta), 2)
        return f"Compare A {a} bits and B {b} bits"
    if shape == "Extend":
        return f"Extend {low} bits for a factor of {keys.keyspace(delta)}"
    return f"{shape} for {low} bits"


def compare(text: str) -> Solution:
    single = re.fullmatch(r"(Count keys|Average guesses) for ([1-9]\d{0,2}) bits", text)
    if single:
        bits = int(single[2])
        require(bits >= 2, "trivial keyspace")
        average = single[1] == "Average guesses"
        size = keys.keyspace(bits)
        result = size // 2 if average else size
        reason = f"Half of 2^{bits}." if average else f"Two choices at each of {bits} positions."
        return Solution(f"2^{result.bit_length() - 1}", reason)
    extend = re.fullmatch(r"Extend ([1-9]\d{0,2}) bits for a factor of ([1-9]\d*)", text)
    if extend:
        bits, factor = map(int, extend.groups())
        extra = factor.bit_length() - 1
        require(extra > 0 and keys.keyspace(extra) == factor, "need a power of two above one")
        return Solution(f"+{extra} → {bits + extra} bits", f"2^{extra} = {factor}.")
    match = re.fullmatch(r"Compare A ([1-9]\d{0,2}) bits and B ([1-9]\d{0,2}) bits", text)
    require(match is not None, "invalid binary key lengths")
    a, b = map(int, match.groups())
    sizes = {"A": keys.keyspace(a), "B": keys.keyspace(b)}
    winner = unique(label for label, size in sizes.items() if size == max(sizes.values()))
    factor = sizes[winner] // min(sizes.values())
    return Solution(
        f"{winner}, factor {factor}",
        f"2^({max(a, b)} − {min(a, b)}) = {factor}",
        f"Compare {min(a, b)} {max(a, b)}",
    )


CRYPTO = {
    "key-exchange": Drill(
        "Follow the keys",
        "Each arrow carries a new confidential message from left to right. For each line, "
        "give the encryption key then the decryption key. Identify a public or private key "
        "by its owner. Use shared for the secret held by the two endpoints of a symmetric "
        "exchange. Each letter represents a different participant.",
        exchange,
        key_sequence,
        ("LO-5.3.A", "EK-5.3.A.4", "LO-5.4.A", "EK-5.4.A.4"),
    ),
    "keyspace": Drill(
        "Compare keyspaces",
        "Use one hypothetical algorithm. Every bit string of the stated length is a possible "
        "key. For Compare, give the larger setting and the exact integer factor. For Extend, "
        "give both the bits to add and the new length. For Count keys and Average guesses, "
        "write one power of two. Use the course estimate of half the keyspace for the average.",
        lengths,
        compare,
        ("LO-5.4.B", "EK-5.4.B.1", "EK-5.4.B.2"),
    ),
}
