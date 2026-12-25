"""Topic 5.4: ports of the key exchange and keyspace drills.

For keyspaces the drill draws each problem and supplies the key. The exchange asks more than the
drill did: which key each side needs, one message or two, and what follows from who holds which
key. solvers/topic_5_4.py proves every key from the print.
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


PARTICIPANTS = "ABCDEFGHIJKL"
MODES = ("public-key", "symmetric")
SHARED = "Their shared key"
BOTH_SHARED = "Encrypt and decrypt with their shared key"
ONE_WAY = "Each letter is a different participant."


def _pair(encrypt: str, decrypt: str) -> str:
    return f"Encrypt with {encrypt}, decrypt with {decrypt}"


def _key(owner: str, kind: str) -> str:
    return f"{owner}'s {kind} key"


def _locked(asked: str, mode: str, s: str, r: str) -> tuple[str, list[tuple[str, str]]]:
    """For one confidential message from ``s`` to ``r``: the key to "both", "encrypt" or
    "decrypt" steps, and the likely wrong ones."""
    public, private = _key(r, "public"), _key(r, "private")
    senders, signing = _key(s, "public"), _key(s, "private")
    recipients = "A confidential message is locked for its recipient, not for its sender."
    signature = "That is how a signature works. Anyone holding the public key could read it."
    if mode == "symmetric":
        no_pair = "The message is marked symmetric, so one shared key does both jobs."
        same = "A symmetric message is opened with the same key that locked it."
        secret = "A symmetric exchange uses no public or private keys, only a shared secret."
        if asked == "both":
            return BOTH_SHARED, [
                (_pair(public, private), no_pair),
                (_pair(signing, senders), secret),
                (_pair("their shared key", private), same),
            ]
        wrong = [(public, no_pair), (signing, secret), (private, same)]
        if asked == "decrypt":
            wrong = [(private, same), (senders, secret), (public, no_pair)]
        return SHARED, wrong
    if asked == "both":
        return _pair(public, private), [
            (_pair(senders, signing), recipients),
            (_pair(signing, senders), signature),
            (
                _pair(private, public),
                "This uses the pair backwards. The sender does not hold that private key.",
            ),
        ]
    if asked == "encrypt":
        return public, [
            (senders, recipients),
            (signing, signature),
            (private, "Only the recipient holds that private key, so the sender cannot use it."),
        ]
    return private, [
        (public, "The public key locks the message. Its partner, the private key, opens it."),
        (senders, "The sender's pair plays no part in opening this message."),
        (signing, "The recipient does not hold the sender's private key."),
    ]


def _situation(shape: str, s: str, r: str) -> tuple[str, str, str, str, list[tuple[str, str]]]:
    """Questions about who holds a key: the facts, the question, the key, why it is right and
    the wrong answers."""
    if shape == "publish":
        return (
            f"{r} wants others to be able to send them files that {r} alone can read, using "
            "public-key encryption.",
            "Which key should be published?",
            "The public key of the pair",
            "Others lock files with the public key. The private key that opens them stays with "
            "its owner.",
            [
                (
                    "The private key of the pair",
                    "Whoever holds the private key can open the files, so it stays with its owner.",
                ),
                (
                    "Both keys of the pair",
                    "Publishing the private key lets readers open the files.",
                ),
                (
                    "A shared secret key",
                    "A public-key system needs no shared secret, and a published one is no secret.",
                ),
            ],
        )
    if shape == "compromise":
        return (
            f"{r} receives confidential files with a public-key pair. An intruder copies {r}'s "
            "private key.",
            "What should happen next?",
            "Discard both keys and generate a new pair",
            "The private key is no longer private, and its public key belongs to it alone.",
            [
                (
                    "Generate a new private key and keep the published public key",
                    "The two keys are made together. A new private key does not fit the old one.",
                ),
                (
                    "Keep the pair and take the public key off the website",
                    "The intruder still has the key that opens files locked with that public key.",
                ),
                (
                    "Keep the pair, since senders use the public key",
                    "A stolen private key opens the files locked with its public key.",
                ),
            ],
        )
    if shape == "self":
        return (
            f"{r} encrypts a file with {r}'s own public key before storing it.",
            "Which key recovers the file?",
            _key(r, "private"),
            "What the public key locks, its partner the private key opens.",
            [
                (
                    _key(r, "public"),
                    "The key that locked the file does not open it. Its partner does.",
                ),
                ("Either key of the pair", "One key of the pair encrypts and the other decrypts."),
                ("A shared key", "No shared key was used here."),
            ],
        )
    return (
        f"{s} holds a copy of {r}'s public key.",
        "What can the holder of that copy do with it?",
        "Encrypt a file that the matching private key opens",
        "A public key can be handed out so that others can lock files for its owner.",
        [
            (
                "Decrypt files that others encrypted for its owner",
                "Those need the private key, which the owner keeps.",
            ),
            (
                "Decrypt a file that this public key encrypted",
                "A key does not undo its own encryption. Its partner does.",
            ),
            (
                "Work out which files the owner has decrypted",
                "A public key records nothing about how the private key is used.",
            ),
        ],
    )


# Every question a level holds, apart from the letters: what is asked, and how messages are sent.
ARROWS = {
    "both": "Which keys encrypt and decrypt it?",
    "encrypt": "Which key does the sender encrypt it with?",
    "decrypt": "Which key does the recipient decrypt it with?",
}
ONE_MESSAGE = [(asked, mode) for asked in ARROWS for mode in MODES] + [
    (shape, "") for shape in ("publish", "compromise", "self", "holder")
]
PAIRS = {
    "both": "Which keys encrypt and decrypt each message?",
    "encrypt": "Which key does each sender encrypt with?",
    "decrypt": "Which key does each recipient decrypt with?",
    "middle": "One participant receives message 1 and sends message 2. Which key do they use "
    "to open the first, and which to encrypt the second?",
}
TWO_MESSAGES = [(asked, one, two) for asked in PAIRS for one in MODES for two in MODES]


def _show(option: str) -> list:
    return [paragraph(line) for line in option.splitlines()]


def _choices(right: str, mistakes: list[tuple[str, str]], why: str):
    return distract.choices(right, mistakes, why=why, show=_show)


WHICH_KEY = "A shared key serves a symmetric message; the recipient's pair serves a public-key one."
RULE = (
    "For confidentiality with public-key encryption, lock with the recipient's public key, so "
    "only the recipient's private key opens it. Symmetric encryption uses one shared key at "
    "both ends."
)
PAIR_RULE = (
    "The two keys of a pair are made together. The public one can be handed out; the private one "
    "stays with its owner, and what one locks the other opens. If the private key leaks, the "
    "whole pair is replaced."
)


def _one_message(rng: Random) -> Draft:
    asked, mode = rng.choice(ONE_MESSAGE)
    s, r = rng.sample(PARTICIPANTS, 2)
    identity = f"{asked} {mode}"
    if not mode:
        facts, question, right, why, mistakes = _situation(asked, s, r)
        return Draft(
            stem=[paragraph(facts), paragraph(question)],
            answer=_choices(right, mistakes, why),
            explanation=PAIR_RULE,
            identity=identity,
        )
    right, mistakes = _locked(asked, mode, s, r)
    return Draft(
        stem=[
            paragraph(f"The arrow sends one confidential message from left to right. {ONE_WAY}"),
            code(f"{s} -> {r}  {mode}"),
            paragraph(ARROWS[asked]),
        ],
        answer=_choices(
            right,
            mistakes,
            WHICH_KEY,
        ),
        explanation=RULE,
        identity=identity,
    )


def _two_messages(rng: Random) -> Draft:
    asked, one, two = rng.choice(TWO_MESSAGES)
    a, b, c = rng.sample(PARTICIPANTS, 3)
    d = rng.choice((a, c))
    steps = {"both": ("both", "both"), "middle": ("decrypt", "encrypt")}.get(asked, (asked, asked))
    first, wrong1 = _locked(steps[0], one, a, b)
    second, wrong2 = _locked(steps[1], two, b, d)
    labels = ("Message 1", "Message 2")
    if asked == "middle":
        labels = ("To open message 1", "To encrypt message 2")

    def both(x: str, y: str) -> str:
        return f"{labels[0]}: {x}.\n{labels[1]}: {y}."

    fb1, fb2 = wrong1[1][1], wrong2[1][1]
    mistakes = [
        (both(wrong1[0][0], second), f"The first message is wrong. {wrong1[0][1]}"),
        (both(first, wrong2[0][0]), f"The second message is wrong. {wrong2[0][1]}"),
        (
            both(wrong1[1][0], wrong2[1][0]),
            fb1 if fb1 == fb2 else f"Message 1: {fb1} Message 2: {fb2}",
        ),
        (both(second, first), "The keys are right but listed for the wrong messages."),
        (both(first, wrong2[1][0]), f"The second message is wrong. {fb2}"),
    ]
    return Draft(
        stem=[
            paragraph(f"Each arrow sends a new confidential message from left to right. {ONE_WAY}"),
            code(f"{a} -> {b}  {one}\n{b} -> {d}  {two}"),
            paragraph(PAIRS[asked]),
        ],
        answer=_choices(
            both(first, second),
            mistakes,
            WHICH_KEY,
        ),
        explanation=RULE,
        identity=f"{asked} {one} {two}",
    )


def exchange(rng: Random, level: str) -> Draft:
    return (_one_message if level == "easy" else _two_messages)(rng)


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
        explanation=f"2^({max(a, b)} − {min(a, b)}) = {factor:,}, so {key}.",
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
        # Ten and sixteen questions differ in more than their letters.
        count={"easy": len(ONE_MESSAGE), "medium": len(TWO_MESSAGES)},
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
