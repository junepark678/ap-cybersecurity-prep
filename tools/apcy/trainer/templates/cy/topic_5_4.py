"""Topic 5.4: ports of the key exchange and keyspace drills.

The drill draws each problem and supplies the key; solvers/topic_5_4.py proves it from the print.
"""

from __future__ import annotations

import math
import re
from random import Random

from apcy.drills.crypto import CRYPTO
from apcy.trainer import distract
from apcy.trainer.template import Draft, Numeric, Template, code, paragraph
from apcy.trainer.templates.cy._drill import drawn, ranked
from apcy.trainer.templates.cy.solvers import topic_5_4 as solvers
from apcy.verify.helpers import keys

SKILL = "cy-5-4"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line


def _pair(encrypt: str, decrypt: str) -> str:
    return f"Encrypt with {encrypt}, decrypt with {decrypt}"


SHARED = "Encrypt and decrypt with their shared key"


def _public(owner: str) -> str:
    return _pair(f"{owner}'s public key", f"{owner}'s private key")


def _private_first(owner: str) -> str:
    return _pair(f"{owner}'s private key", f"{owner}'s public key")


def _readings(line: str, step: str) -> tuple[str, list[tuple[str, str]]]:
    """The keys for one message, from the drill's answer, and the likely wrong ones."""
    sender, receiver, mode = re.fullmatch(r"(\w) -> (\w)  (\S+)", line).groups()
    encrypt, decrypt = step.split(" → ")
    if mode == "symmetric":
        right = SHARED if (encrypt, decrypt) == ("shared", "shared") else ""
        wrong = [
            (
                _public(receiver),
                "The message is marked symmetric, so one shared key does both jobs.",
            ),
            (
                _private_first(sender),
                "A symmetric exchange uses no public or private keys, only a shared secret.",
            ),
            (
                _pair("their shared key", f"{receiver}'s private key"),
                "A symmetric message is opened with the same key that locked it.",
            ),
        ]
    else:
        owner, kind = encrypt.split()
        right = _public(owner) if kind == "public" and decrypt == f"{owner} private" else ""
        wrong = [
            (
                _public(sender),
                "A confidential message is locked for its recipient, not for its sender.",
            ),
            (
                _private_first(sender),
                "That is how a signature works. Anyone holding the public key could read it.",
            ),
            (
                _private_first(receiver),
                "This uses the pair backwards. The sender does not hold that private key.",
            ),
        ]
    if not right:
        raise ValueError(f"unexpected key sequence {step!r}")
    return right, wrong


def _lines(text: str) -> list:
    return [paragraph(line) for line in text.splitlines()]


def exchange(rng: Random, level: str) -> Draft:
    text, solution = drawn(rng, CRYPTO["key-exchange"], lambda *_: True)
    lines = text.splitlines()
    steps = solution.answer.split(" / ")
    if level == "easy":
        which = rng.randrange(2)
        lines, steps = [lines[which]], [steps[which]]
    read = [_readings(line, step) for line, step in zip(lines, steps)]
    if level == "easy":
        right, wrong = read[0]
        mistakes = wrong
        stem = "The arrow sends one confidential message from left to right."
        identity = lines[0]
    else:
        (first, wrong1), (second, wrong2) = read

        def both(a: str, b: str) -> str:
            return f"Message 1: {a}.\nMessage 2: {b}."

        one, two = wrong1[1][1], wrong2[1][1]
        twice = one if one == two else f"Message 1: {one} Message 2: {two}"

        right = both(first, second)
        mistakes = [
            (both(first, wrong2[0][0]), f"The second message is wrong. {wrong2[0][1]}"),
            (both(wrong1[0][0], second), f"The first message is wrong. {wrong1[0][1]}"),
            (both(wrong1[1][0], wrong2[1][0]), twice),
            (both(second, first), "The keys are right but listed for the wrong messages."),
            (both(first, wrong2[1][0]), f"The second message is wrong. {wrong2[1][1]}"),
        ]
        stem = "Each arrow sends a new confidential message from left to right."
        identity = solution.identity
    return Draft(
        stem=[
            paragraph(f"{stem} Each letter is a different participant."),
            code("\n".join(lines)),
            paragraph("Which keys encrypt and decrypt?"),
        ],
        answer=distract.choices(
            right,
            mistakes,
            why="A shared key serves a symmetric message; the recipient's pair serves a "
            "public-key one.",
            show=_lines,
        ),
        explanation=(
            "For confidentiality with public-key encryption, lock with the recipient's public "
            "key, so only the recipient's private key opens it. Symmetric encryption uses one "
            "shared key at both ends."
        ),
        identity=identity,
    )


def _count(rng: Random, level: str) -> Draft:
    """Easy: how many keys a length gives."""
    text, solution = drawn(rng, CRYPTO["keyspace"], lambda found, _: found.startswith("Count keys"))
    bits = int(re.findall(r"\d+", text)[0])
    key = solution.answer
    # (size as a power of two, option, feedback); the sizes only need to sort as the values do.
    mistakes = [
        (bits - 1, f"2^{bits - 1}", "That is half of them: the average number of guesses."),
        (
            math.log2(2 * bits),
            f"2 × {bits}",
            "Each bit doubles the count. Doubling is repeated, not added.",
        ),
        (
            2 * math.log2(bits),
            f"{bits}^2",
            "This squares the length. Two choices are made once per bit.",
        ),
        (bits + 1, f"2^{bits + 1}", "One doubling too many. There is one choice of two per bit."),
        (
            8 * bits,
            f"2^{8 * bits}",
            "This reads the length as bytes. It is already in bits.",
        ),
        (
            bits * math.log2(10),
            f"10^{bits}",
            "This gives each position ten choices. A bit has two.",
        ),
    ]
    offered = ranked(rng, rng.randint(1, 4), bits, mistakes)
    return Draft(
        stem=(
            f"An algorithm uses keys that are {bits} bits long, and every bit string of that "
            "length is a possible key. How many keys are possible?"
        ),
        answer=distract.choices(
            key,
            [(shown, feedback) for _, shown, feedback in offered],
            why=f"Two choices at each of {bits} positions.",
        ),
        explanation=f"{solution.reason} That is {key} keys.",
        identity=text,
    )


def _exponent(rng: Random) -> Draft:
    """Medium: average guesses, or the length needed for a bigger keyspace."""
    text, solution = drawn(
        rng,
        CRYPTO["keyspace"],
        lambda found, _: found.startswith(("Average guesses", "Extend")),
    )
    numbers = [int(n) for n in re.findall(r"\d+", text)]
    if text.startswith("Average"):
        bits = numbers[0]
        key = int(solution.answer.removeprefix("2^"))
        stem = (
            f"Keys are {bits} bits long and every bit string is a possible key. An attacker "
            "tries keys one at a time. On average it takes about 2^n guesses to find the key. "
            "What is n?"
        )
        mistakes = [
            (str(bits), "That covers the whole keyspace. On average half of it is searched."),
            (str(bits // 2), "Halving the number of keys takes 1 off the exponent, not half."),
            (str(bits - 2), "Halve the keyspace once, not twice."),
        ]
        explanation = f"Half of 2^{bits} is 2^{key}, so n is {key}."
    else:
        bits, factor = numbers
        key = int(solution.answer.split("→ ")[1].split()[0])
        stem = (
            f"A {bits}-bit key is made longer so that the number of possible keys becomes "
            f"{factor:,} times as large. What is the new key length in bits?"
        )
        mistakes = [
            (str(bits + factor), "Each added bit doubles the keys. Do not add the factor itself."),
            (str(key - bits), "That is the number of bits added, not the new length."),
            (str(key - 1), f"One doubling short. Check which power of two {factor:,} is."),
        ]
        explanation = (
            f"{factor:,} is 2^{key - bits}, so {key - bits} bits are added: "
            f"{bits} + {key - bits} = {key}."
        )
    return Draft(
        stem=stem,
        answer=Numeric(key, distract.near(str(key), mistakes)),
        explanation=explanation,
        identity=text,
    )


def _compare(rng: Random) -> Draft:
    """Hard: which of two lengths has more keys, and by what factor."""

    def wide(found: str, _) -> bool:
        numbers = [int(n) for n in re.findall(r"\d+", found)]
        # From five extra bits there are three smaller wrong factors, as well as larger ones.
        return found.startswith("Compare") and abs(numbers[0] - numbers[1]) >= 5

    text, solution = drawn(rng, CRYPTO["keyspace"], wide)
    a, b = (int(n) for n in re.findall(r"\d+", text))
    winner, factor = re.fullmatch(r"([AB]), factor (\d+)", solution.answer).groups()
    loser = "B" if winner == "A" else "A"
    factor = int(factor)
    gap = abs(a - b)

    def claim(more: str, times: int, less: str) -> str:
        return f"{more} has {times:,} times as many keys as {less}"

    key = claim(winner, factor, loser)
    wrong = ranked(
        rng,
        rng.randint(1, 4),
        factor,
        [
            (gap, "This is the difference in bits. Each bit doubles."),
            (2 * gap, "Each extra bit doubles the count; it is a power."),
            (keys.keyspace(gap - 1), "One doubling short."),
            (keys.keyspace(gap - 2), "Two doublings short."),
            (keys.keyspace(gap + 1), "One doubling too many."),
            (keys.keyspace(gap + 2), "Two doublings too many."),
            (keys.keyspace(2 * gap), "This doubles twice for each extra bit."),
        ],
    )
    # Two of the three name the shorter key as the larger, so neither direction has a majority.
    reversed_ = rng.sample(range(3), 2)
    mistakes = [
        (claim(loser, times, winner), f"The longer key has the larger keyspace. {feedback}")
        if index in reversed_
        else (claim(winner, times, loser), feedback)
        for index, (times, feedback) in enumerate(wrong)
    ]
    return Draft(
        stem=(
            f"Two settings of one algorithm use {a}-bit keys (setting A) and {b}-bit keys "
            "(setting B), and every bit string is a possible key. Which comparison is right?"
        ),
        answer=distract.choices(
            key,
            mistakes,
            why=f"The {gap} extra bits double the keyspace {gap} times.",
        ),
        explanation=f"{solution.reason}, so {key}.",
        identity=solution.identity,
    )


def keyspace(rng: Random, level: str) -> Draft:
    if level == "easy":
        return _count(rng, level)
    return _exponent(rng) if level == "medium" else _compare(rng)


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium"),
        exchange,
        solvers.exchange,
        est_seconds=45,
        lo=("5.4.A",),
        code="2.A",
        drill="key-exchange",
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        keyspace,
        solvers.keyspace,
        est_seconds=40,
        lo=("5.4.B",),
        code="2.C",
        drill="keyspace",
        author=AUTHOR,
    ),
]
