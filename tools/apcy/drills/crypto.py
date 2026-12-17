"""Key drills: which key each step of a message exchange uses, and keyspace comparisons.

Answers come from `apcy.verify.helpers.keys` (`asymmetric_key`, `symmetric_key`, `keyspace`,
`parse_key_ref`). Exchanges are about confidentiality only; signature workflows are outside the
framework's depth (`specs/scope-boundaries.md`). Keyspaces are compared within one algorithm.
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass

from apcy.drills.core import Degenerate, Problem, arrange, markdown_table, read_table
from apcy.drills.pool import DEFAULT, Pool, first_name, short_org
from apcy.verify.helpers import keys as ky

KEY_COVERAGE = ("LO-5.3.A", "EK-5.3.A.2", "LO-5.4.A", "EK-5.4.A.3", "EK-5.4.A.4")
SPACE_COVERAGE = ("LO-5.3.A", "EK-5.3.A.3", "LO-5.4.B", "EK-5.4.B.1", "EK-5.4.B.2", "EK-5.4.B.5")
ASYMMETRIC = (
    "{a} and {b} use asymmetric encryption for confidentiality: each has a key pair, "
    "publishes the public key and keeps the private key."
)
SYMMETRIC = (
    "{a} and {b} use symmetric encryption: they agreed on one shared secret key in person "
    "and use it for every message."
)
MESSAGES = (
    "renewal request",
    "reading list",
    "hold notice",
    "room booking",
    "fine statement",
    "volunteer roster",
)


@dataclass(frozen=True)
class Step:
    actor: str  # display name
    operation: str  # encrypt or decrypt
    message: str
    peer: str  # the receiver when encrypting, the sender when decrypting


@dataclass(frozen=True)
class ExchangeSpec:
    scheme: str  # asymmetric or symmetric
    parties: tuple[str, str]  # display names, the first one a person
    steps: tuple[Step, ...]
    asked: int  # index into steps


def owner_word(name: str) -> str:
    """How `parse_key_ref` names the owner: the last word, capitalized (`the library` ->
    `Library`)."""
    return name.split()[-1].capitalize()


def sentence_case(text: str) -> str:
    """`The library's key` inside a sentence is `the library's key`; a name keeps its capital."""
    return "the" + text[3:] if text.startswith("The ") else text


def possessive(name: str) -> str:
    return f"{name}'s"


def key_text(ref: ky.KeyRef, names: dict[str, str]) -> str:
    if ref.kind == "shared":
        return "The shared secret key"
    owner = names[ref.owner or ""]
    text = f"{possessive(owner)} {ref.kind} key"
    return text[0].upper() + text[1:]


def step_text(step: Step) -> str:
    if step.operation == "encrypt":
        return f"encrypts a {step.message} for {step.peer}"
    return f"decrypts {possessive(step.peer)} {step.message}"


def expected_key(scheme: str, step: Step) -> ky.KeyRef:
    if scheme == "symmetric":
        return ky.symmetric_key(step.operation)
    sender, receiver = (
        (step.actor, step.peer) if step.operation == "encrypt" else (step.peer, step.actor)
    )
    return ky.asymmetric_key(
        "confidentiality", step.operation, owner_word(sender), owner_word(receiver)
    )


_ENCRYPT = re.compile(r"encrypts an? (.+) for (.+)")
_DECRYPT = re.compile(r"decrypts (.+)'s (.+)")
_ASKED = re.compile(r"Which key does step (\d+) use\?")


class KeyStep:
    name = "key-step"
    title = "Which key at each step"
    coverage = KEY_COVERAGE
    intro = (
        "Each problem describes one exchange of confidential messages and numbers its steps. "
        "Choose the key the asked step uses. In asymmetric encryption for confidentiality the "
        "sender encrypts with the recipient's public key and the recipient decrypts with the "
        "matching private key; in symmetric encryption one shared secret key does both."
    )

    def __init__(self, pool: Pool = DEFAULT) -> None:
        self.pool = pool

    def parties(self, rng: random.Random) -> tuple[str, str]:
        person = first_name(rng.choice(self.pool.people))
        others = [first_name(p) for p in self.pool.people if first_name(p) != person]
        others += [f"the {short_org(org)}" for org in self.pool.organizations]
        return person, rng.choice(others)

    def draw(self, rng: random.Random) -> ExchangeSpec:
        a, b = self.parties(rng)
        scheme = "symmetric" if rng.random() < 0.2 else "asymmetric"
        steps: list[Step] = []
        sender, receiver = (a, b) if rng.random() < 0.5 else (b, a)
        for _ in range(rng.choice((2, 2, 3))):
            message = rng.choice(MESSAGES)
            steps.append(Step(sender, "encrypt", message, receiver))
            steps.append(Step(receiver, "decrypt", message, sender))
            if rng.random() < 0.7:
                sender, receiver = receiver, sender
        return ExchangeSpec(scheme, (a, b), tuple(steps), rng.randrange(len(steps)))

    def check(self, spec: ExchangeSpec) -> None:
        a, b = spec.parties
        if owner_word(a) == owner_word(b):
            raise Degenerate("both parties have the same name")
        if spec.scheme == "asymmetric":
            senders = {step.actor for step in spec.steps if step.operation == "encrypt"}
            if len(senders) < 2:
                raise Degenerate("messages flow one way only, so the key owner never changes")
            asked = expected_key(spec.scheme, spec.steps[spec.asked])
            if all(expected_key(spec.scheme, step) == asked for step in spec.steps):
                raise Degenerate("every step uses the same key")

    def pose(self, spec: ExchangeSpec, rng: random.Random) -> Problem:
        a, b = spec.parties
        names = {owner_word(a): a, owner_word(b): b}
        step = spec.steps[spec.asked]
        correct_ref = expected_key(spec.scheme, step)
        candidates = [
            ky.KeyRef(kind, owner_word(party)) for party in (a, b) for kind in ("public", "private")
        ]
        candidates.append(ky.KeyRef("shared"))
        rng.shuffle(candidates)
        wrong = [key_text(ref, names) for ref in candidates if ref != correct_ref]
        correct = key_text(correct_ref, names)
        options, key = arrange(
            rng, correct, wrong, lambda text: ky.parse_key_ref(text) == correct_ref
        )
        setup = (ASYMMETRIC if spec.scheme == "asymmetric" else SYMMETRIC).format(a=a, b=b)
        setup = setup[0].upper() + setup[1:]
        table = markdown_table(
            ("Step", "Who", "Action"),
            [
                [str(number), who[0].upper() + who[1:], step_text(s)]
                for number, s in enumerate(spec.steps, 1)
                for who in [s.actor]
            ],
        )
        if spec.scheme == "symmetric":
            work = "Symmetric encryption uses the one shared secret key for every step."
        elif step.operation == "encrypt":
            work = (
                f"In step {spec.asked + 1} the sender encrypts for {step.peer}, so it uses the "
                f"recipient's public key: {sentence_case(correct)}."
            )
        else:
            work = (
                f"In step {spec.asked + 1} the recipient, {step.actor}, decrypts, so the step "
                f"uses the recipient's own private key: {sentence_case(correct)}."
            )
        return Problem(
            self.name,
            f"{setup} Which key does step {spec.asked + 1} use?",
            table,
            options,
            key,
            correct,
            work,
        )

    def judge(self, problem: Problem) -> list[bool]:
        asked = _ASKED.search(problem.stem)
        if not asked:
            raise ValueError("no asked step")
        scheme = "symmetric" if "symmetric encryption:" in problem.stem else "asymmetric"
        _, rows = read_table(problem.stimulus)
        row = rows[int(asked[1]) - 1]
        actor, action = row[1], row[2]
        if encrypt := _ENCRYPT.fullmatch(action):
            step = Step(actor, "encrypt", encrypt[1], encrypt[2])
        elif decrypt := _DECRYPT.fullmatch(action):
            step = Step(actor, "decrypt", decrypt[2], decrypt[1])
        else:
            raise ValueError(f"unknown action {action!r}")
        wanted = expected_key(scheme, step)
        return [ky.parse_key_ref(text) == wanted for text in problem.options]


# -- keyspace ----------------------------------------------------------------------------------


@dataclass(frozen=True)
class SpaceSpec:
    shape: str  # ratio, average, extra-bits, count
    algorithm: str
    small: int  # key length in bits
    large: int  # second key length (ratio), or the multiplier exponent (extra-bits)


TOY = ("a classroom cipher", "a practice cipher", "a puzzle cipher")
AES = (128, 192, 256)


def power(exponent: int) -> str:
    """`2^12 (4,096)` for small exponents, `2^64` for large ones."""
    if exponent <= 20:
        return f"2^{exponent} ({2**exponent:,})"
    return f"2^{exponent}"


def read_number(text: str) -> int:
    """A count written as `2^k`, `2^k (n)`, or digits with commas."""
    text = text.strip().rstrip(".")
    found = re.match(r"2\^(\d+)", text)
    if found:
        return 2 ** int(found[1])
    found = re.match(r"([\d,]+)", text)
    if not found:
        raise ValueError(f"not a count: {text!r}")
    return int(found[1].replace(",", ""))


class Keyspace:
    name = "keyspace"
    title = "Keyspace comparisons"
    coverage = SPACE_COVERAGE
    intro = (
        "Each problem compares keyspaces within one algorithm. An idealized key of n bits has "
        "2^n possible values, so each extra bit doubles the keyspace, and a search that checks "
        "keys in random order needs about half the keyspace, 2^(n-1) guesses, on average."
    )

    _RATIO = re.compile(r"supports (\d+)-bit and (\d+)-bit keys")
    _AVERAGE = re.compile(r"an idealized (\d+)-bit key")
    _EXTRA = re.compile(r"(\d+)-bit key\b.*\bhave (\d[\d,]*) times as many")
    _COUNT = re.compile(r"How many different (\d+)-bit keys")

    def __init__(self, pool: Pool = DEFAULT) -> None:
        self.pool = pool

    def draw(self, rng: random.Random) -> SpaceSpec:
        shape = rng.choice(("ratio", "ratio", "average", "extra-bits", "count"))
        if shape == "ratio" and rng.random() < 0.4:
            small, large = sorted(rng.sample(AES, 2))
            return SpaceSpec(shape, "AES", small, large)
        algorithm = rng.choice(TOY)
        small = rng.randint(4, 24)
        if shape == "ratio":
            return SpaceSpec(shape, algorithm, small, small + rng.randint(0, 12))
        if shape == "extra-bits":
            return SpaceSpec(shape, algorithm, small, rng.randint(0, 10))
        return SpaceSpec(shape, algorithm, small, 0)

    def check(self, spec: SpaceSpec) -> None:
        if spec.shape == "ratio" and spec.large <= spec.small:
            raise Degenerate("the two key lengths are equal")
        if spec.shape == "extra-bits" and spec.large < 1:
            raise Degenerate("a multiplier of 1 needs no extra bits")
        if spec.small < 2:
            raise Degenerate("a key needs at least two bits here")

    def pose(self, spec: SpaceSpec, rng: random.Random) -> Problem:
        n, m = spec.small, spec.large
        if spec.shape == "ratio":
            diff = m - n
            value = ky.keyspace(m) // ky.keyspace(n)
            stem = (
                f"{spec.algorithm} supports {n}-bit and {m}-bit keys. How many times as many "
                f"possible keys does the {m}-bit setting have as the {n}-bit setting?"
            )
            correct = power(diff)
            wrong = [str(diff), power(diff - 1), power(diff + 1), f"{m / n:g}", power(m)]
            work = f"2^{m} / 2^{n} = 2^{diff}: each of the {diff} extra bits doubles the count."
            predicate = value
        elif spec.shape == "average":
            value = ky.keyspace(n) // 2
            stem = (
                f"{spec.algorithm.capitalize()} uses an idealized {n}-bit key. About how many "
                "guesses does a search in random order need on average?"
            )
            correct = power(n - 1)
            wrong = [power(n), power(n - 2), f"{n // 2}", f"{n * n}", power(n + 1)]
            work = f"The keyspace is 2^{n}; on average half of it, 2^{n - 1}, is checked."
            predicate = value
        elif spec.shape == "extra-bits":
            multiplier = 2**m
            value = m
            stem = (
                f"{spec.algorithm.capitalize()} now uses a {n}-bit key. How many bits must be "
                f"added to the key to have {multiplier:,} times as many possible keys?"
            )
            correct = str(m)
            wrong = [str(multiplier), str(multiplier // 2), str(m + 1), str(m - 1), str(2 * m)]
            work = f"{multiplier:,} = 2^{m}, and each added bit doubles the keyspace."
            predicate = value
        else:
            value = ky.keyspace(n)
            stem = f"How many different {n}-bit keys can {spec.algorithm} use?"
            correct = f"{value:,}"
            wrong = [f"{value // 2:,}", f"{n * n:,}", f"{2 * n:,}", f"{value * 2:,}", f"{n:,}"]
            work = f"Each of the {n} bits has two values, so there are 2^{n} = {value:,} keys."
            predicate = value
        options, key = arrange(
            rng,
            correct,
            wrong,
            lambda text: self.value_matches(spec.shape, n, text, predicate),
            read_number,
        )
        return Problem(self.name, stem[0].upper() + stem[1:], "", options, key, correct, work)

    @staticmethod
    def value_matches(shape: str, n: int, text: str, expected: int) -> bool:
        if shape == "extra-bits":
            return text.strip().isdigit() and int(text) == expected
        try:
            return read_number(text) == expected
        except ValueError:
            return False

    def judge(self, problem: Problem) -> list[bool]:
        stem = problem.stem
        if ratio := self._RATIO.search(stem):
            n, m = int(ratio[1]), int(ratio[2])
            wanted = ky.keyspace(m) // ky.keyspace(n)
            return [self.value_matches("ratio", n, text, wanted) for text in problem.options]
        if average := self._AVERAGE.search(stem):
            n = int(average[1])
            wanted = ky.keyspace(n) // 2
            return [self.value_matches("average", n, text, wanted) for text in problem.options]
        if extra := self._EXTRA.search(stem):
            n, multiplier = int(extra[1]), int(extra[2].replace(",", ""))
            flags = []
            for text in problem.options:
                added = int(text) if text.strip().isdigit() else -1
                flags.append(added >= 0 and ky.keyspace(n + added) == multiplier * ky.keyspace(n))
            return flags
        if count := self._COUNT.search(stem):
            wanted = ky.keyspace(int(count[1]))
            return [self.value_matches("count", 0, text, wanted) for text in problem.options]
        raise ValueError("unknown keyspace question")
