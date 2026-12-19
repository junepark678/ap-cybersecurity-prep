"""Regression tests for the key and hash recipes (#6): they parse the printed stem and options
precisely, or report the item as unsupported. None of them may certify an answer while an
ambiguous or unreadable option is silently ignored."""

from __future__ import annotations

import hashlib
from itertools import permutations
from typing import Any

import pytest
from apcy.verify import registry, runner
from apcy.verify.helpers import hashes as hs
from apcy.verify.helpers import keys as ky
from apcy.verify.items import Option, ParsedItem

Inline = str | list[Any]


def make(stem: Inline, options: list[str]) -> ParsedItem:
    assert len(options) == 4
    return ParsedItem(
        "t-q01",
        1,
        ({"type": "paragraph", "text": stem},),
        (),
        tuple(
            Option(label, text, ({"type": "paragraph", "text": text},))
            for label, text in zip("ABCD", options, strict=True)
        ),
    )


def run(name: str, item: ParsedItem) -> list[bool]:
    return registry.normalize_result(registry.lookup(name)(item))


def code(text: str) -> dict[str, str]:
    return {"code": text}


def finding(name: str, item: ParsedItem, key: str) -> str | None:
    """What `apcy verify` would say about the item: None only when it certifies the key."""
    return runner.check_hook(item, name, key)


KEYS = ["Alice's public key", "Alice's private key", "Bob's public key", "Bob's private key"]

# ---------------------------------------------------------------------------
# keys: plural public/private keys are still public/private-key wording
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "stem",
    [
        "Alice and Bob use a symmetric session key, and Alice sends it to Bob under Bob's "
        "public keys. Which key encrypts the session key?",
        "Alice sends a message to Bob. A symmetric key protects the message and the key is "
        "wrapped with public keys. Which key decrypts the message?",
        "Alice sends a message to Bob under a shared secret key that was exchanged using "
        "public and private keys. Which key decrypts the message?",
        "Alice sends a message to Bob with a symmetric key wrapped by their private/public keys. "
        "Which key decrypts it?",
        "Alice sends a message to Bob with a secret key and a public‑key pair. "
        "Which key decrypts it?",
        "Alice sends a message to Bob using a hybrid scheme. Which key decrypts it?",
        "Alice sends a message to Bob; the session keys travel under asymmetric encryption. "
        "Which key decrypts it?",
    ],
)
def test_plural_and_variant_public_private_wording_still_makes_a_hybrid_finding(
    stem: str,
) -> None:
    with pytest.raises(ky.KeyFlowError, match="mixes symmetric"):
        run("keys.which-key", make(stem, KEYS))
    assert "could not evaluate" in (finding("keys.which-key", make(stem, KEYS), "D") or "")


def test_plural_shared_keys_are_symmetric_wording() -> None:
    stem = "Alice sends a message to Bob using shared keys. Which key decrypts it?"
    options = ["Bob's private key", "the shared secret key", "Bob's public key", "Alice's key"]
    assert run("keys.which-key", make(stem, options)) == [False, True, False, False]
    both = stem.replace("shared keys", "shared keys and Bob's public keys")
    with pytest.raises(ky.KeyFlowError, match="mixes symmetric"):
        run("keys.which-key", make(both, options))


# ---------------------------------------------------------------------------
# keys: one question asks for one operation
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "stem",
    [
        "Alice sends a confidential message to Bob. Which key encrypts and decrypts it?",
        "Alice sends a confidential message to Bob. Which key does Bob use to decrypt, and "
        "which key does Alice use to encrypt?",
        "Alice sends a confidential message to Bob. Which key signs and verifies it?",
        "Alice sends a confidential message to Bob. Which key encrypts it? Which key decrypts it?",
    ],
)
def test_a_question_that_asks_for_two_operations_is_a_finding(stem: str) -> None:
    with pytest.raises(ky.KeyFlowError, match="ambiguous"):
        run("keys.which-key", make(stem, KEYS))
    assert finding("keys.which-key", make(stem, KEYS), "C") is not None


def test_the_symmetric_key_both_encrypts_and_decrypts() -> None:
    stem = (
        "Alice sends a message to Bob using symmetric encryption. Which key encrypts and decrypts?"
    )
    options = ["Bob's private key", "the shared secret key", "Bob's public key", "Alice's key"]
    assert run("keys.which-key", make(stem, options)) == [False, True, False, False]


def test_a_symmetric_key_does_not_sign() -> None:
    stem = "Alice sends a message to Bob using symmetric encryption. Which key signs it?"
    with pytest.raises(ky.KeyFlowError, match="symmetric key does not sign"):
        run("keys.which-key", make(stem, KEYS))


@pytest.mark.parametrize(
    "stem",
    [
        "Alice sends a confidential message to Bob. Which key does Bob not use to decrypt it?",
        "Alice sends a confidential message to Bob. Which key can't decrypt it?",
        "Alice sends a confidential message to Bob. Which key never encrypts it?",
        "Alice sends a confidential message to Bob. Which key decrypts it, except for Bob's?",
    ],
)
def test_a_negated_question_is_a_finding(stem: str) -> None:
    with pytest.raises(ky.KeyFlowError, match="negated"):
        run("keys.which-key", make(stem, KEYS))


@pytest.mark.parametrize(
    "stem",
    [
        "Alice sends a confidential message to Bob. Which key does Alice use to decrypt it?",
        "Alice sends a confidential message to Bob. Which key does Bob use to encrypt it?",
        "Alice signs a message to Bob. Which key does Bob use to sign it?",
        "Alice sends a confidential message to Bob. Which key does Carol use to decrypt it?",
    ],
)
def test_a_party_who_would_not_do_the_operation_is_a_finding(stem: str) -> None:
    with pytest.raises(ky.KeyFlowError):
        run("keys.which-key", make(stem, KEYS))


def test_the_named_party_who_does_the_operation_is_accepted() -> None:
    sent = "Alice sends a confidential message to Bob. "
    assert run("keys.which-key", make(sent + "Which key does Alice use to encrypt it?", KEYS)) == [
        False,
        False,
        True,
        False,
    ]
    assert run("keys.which-key", make(sent + "Which key does Bob use to decrypt it?", KEYS)) == [
        False,
        False,
        False,
        True,
    ]
    sign = "Alice signs a message to Bob. Which key does Carol use to verify the signature?"
    assert run("keys.which-key", make(sign, KEYS)) == [True, False, False, False]


@pytest.mark.parametrize(
    "stem",
    [
        "Alice sends a message to Bob. Bob sends a reply to Alice. Which key decrypts it?",
        "Alice sends a message to Bob and Carol sends a message to Dave. Which key decrypts it?",
        "Alice sends a message to Alice. Which key decrypts it?",
    ],
)
def test_a_stem_without_exactly_one_flow_is_a_finding(stem: str) -> None:
    with pytest.raises(ky.KeyFlowError):
        run("keys.which-key", make(stem, KEYS))


# ---------------------------------------------------------------------------
# keys: options are read in any letter case, and an unreadable key option is a finding
# ---------------------------------------------------------------------------

DECRYPT = "Alice sends a confidential message to Bob. Which key does Bob use to decrypt it?"


def test_a_differently_capitalised_duplicate_of_the_answer_is_not_unique() -> None:
    options = ["Bob’s Private Key", "Alice's public key", "Bob's public key", "Bob's private key"]
    item = make(DECRYPT, options)
    assert run("keys.which-key", item) == [True, False, False, True]
    message = finding("keys.which-key", item, "D")
    assert message is not None and "not unique" in message and "A, D" in message


@pytest.mark.parametrize(
    "variant",
    [
        "BOB'S PRIVATE KEY",
        "bob's private key",
        "Bob’s private key",
        "Bob’s private-key",
        "Bob's  private   key.",
    ],
)
def test_every_way_of_writing_the_answer_key_is_the_same_key(variant: str) -> None:
    options = [variant, "Alice's public key", "Bob's public key", "Bob's private key"]
    assert run("keys.which-key", make(DECRYPT, options)) == [True, False, False, True]


@pytest.mark.parametrize(
    "unreadable",
    [
        "Bob's secret key",
        "the private key of Bob",
        "Bob's private keys",
        "Bob's private key and Alice's public key",
        "a private key",
        "Bob's public/private key pair",
    ],
)
def test_an_option_that_mentions_a_key_the_hook_cannot_read_is_a_finding(unreadable: str) -> None:
    options = [unreadable, "Alice's public key", "Bob's public key", "Bob's private key"]
    with pytest.raises(ky.KeyFlowError):
        run("keys.which-key", make(DECRYPT, options))
    message = finding("keys.which-key", make(DECRYPT, options), "D")
    assert message is not None and "could not evaluate" in message


def test_an_option_that_names_no_kind_of_key_is_still_just_not_the_answer() -> None:
    options = ["Alice's key", "Alice's public key", "Bob's public key", "Bob's private key"]
    assert run("keys.which-key", make(DECRYPT, options)) == [False, False, False, True]
    assert finding("keys.which-key", make(DECRYPT, options), "D") is None


def test_parse_key_ref_reads_one_key_or_refuses() -> None:
    assert ky.parse_key_ref("BOB’S PUBLIC KEY") == ky.KeyRef("public", "Bob")
    assert ky.parse_key_ref("Alice’s private‑key") == ky.KeyRef("private", "Alice")
    assert ky.parse_key_ref("Bob's public key, Bob's PUBLIC KEY") == ky.KeyRef("public", "Bob")
    assert ky.parse_key_ref("Alice's key") is None
    for text in (
        "Bob's public key or Bob's private key",
        "Bob's public key and Alice's public key",
        "Bob's private key (the shared secret key)",
    ):
        with pytest.raises(ky.KeyFlowError, match="more than one key"):
            ky.parse_key_ref(text)


def note(sender: str = "Alice", receiver: str = "Bob") -> str:
    return (
        "Alice West and Bob North have separate key pairs. Each keeps the private key secret. "
        f"{sender} sends a confidential lab note to {receiver}. "
        f"Which key should {sender} use to encrypt the note, and why?"
    )


REASONS = [
    "Alice's public key, because Bob's private key can decrypt the note.",
    "Bob’s public key, because Bob’s private key can decrypt the note.",
    "Bob's public key, because Alice's private key can decrypt the note.",
    "Alice's public key, because Alice's private key can decrypt the note.",
]


@pytest.mark.parametrize("stem,answer", [(note(), REASONS[1]), (note("Bob", "Alice"), REASONS[3])])
def test_encryption_reason_follows_the_recipient_and_rejects_stale_keys(
    stem: str, answer: str
) -> None:
    for order in permutations(REASONS):
        item = make(stem, list(order))
        for letter, option in zip("ABCD", order, strict=True):
            message = finding("keys.which-key", item, letter)
            if option == answer:
                assert message is None
            else:
                assert "wrong key letter" in (message or "")


@pytest.mark.parametrize(
    "wrong",
    [REASONS[2], REASONS[1].replace("private", "public"), REASONS[1].replace("public", "private")],
)
def test_both_key_kinds_and_owners_must_match(wrong: str) -> None:
    options = REASONS.copy()
    options[1] = wrong
    assert "no option satisfies" in (finding("keys.which-key", make(note(), options), "B") or "")


def test_duplicate_correct_explanations_are_not_unique() -> None:
    options = REASONS.copy()
    options[2] = REASONS[1].replace("’", "'")
    assert "not unique" in (finding("keys.which-key", make(note(), options), "B") or "")


@pytest.mark.parametrize(
    "broken",
    [
        "Alice's public key",
        REASONS[0].replace("can decrypt", "cannot decrypt"),
        REASONS[0] + " Or use Bob's public key.",
    ],
)
def test_incomplete_or_unreadable_decryption_reason_is_a_finding(broken: str) -> None:
    item = make(note(), [broken, *REASONS[1:]])
    with pytest.raises(ky.KeyFlowError, match="option A"):
        run("keys.which-key", item)


@pytest.mark.parametrize(
    "stem",
    [
        note("Bob", "Bob"),
        note("Alice", "Carol"),
        note().replace("should Alice", "should Bob"),
        note().replace("keeps the private key secret", "shares the private key"),
        note().replace(", and why", ""),
    ],
)
def test_decryption_reasons_require_a_matching_flow_and_question(stem: str) -> None:
    with pytest.raises(ky.KeyFlowError):
        run("keys.which-key", make(stem, REASONS))


# ---------------------------------------------------------------------------
# hashes: an algorithm outside the table is reported, never discarded
# ---------------------------------------------------------------------------

DIGEST_64 = hashlib.sha256(b"abc").hexdigest()
STEM_64 = ["A tool prints ", code(DIGEST_64), ". Which hash function could have produced it?"]


def test_a_sha3_option_beside_sha256_is_a_finding_not_a_unique_sha256() -> None:
    options = ["MD5", "SHA-256", "SHA3-256", "SHA-1"]
    with pytest.raises(hs.HashError, match="unsupported"):
        run("hashes.algorithm-of-digest", make(STEM_64, options))
    message = finding("hashes.algorithm-of-digest", make(STEM_64, options), "B")
    assert message is not None and "SHA3-256" in message


@pytest.mark.parametrize(
    "name",
    [
        "SHA3-256",
        "SHA-3",
        "SHA3_256",
        "SHA-512/256",
        "BLAKE2s",
        "RIPEMD-160",
        "Whirlpool",
        "SHAKE256",
    ],
)
def test_any_unsupported_option_name_is_a_finding(name: str) -> None:
    options = ["MD5", "SHA-256", name, "SHA-1"]
    with pytest.raises(hs.HashError, match="unsupported"):
        run("hashes.algorithm-of-digest", make(STEM_64, options))


def test_an_option_that_names_two_algorithms_is_a_finding() -> None:
    options = ["MD5", "SHA-256", "SHA-1 or SHA-256", "SHA-512"]
    with pytest.raises(hs.HashError, match="more than one algorithm"):
        run("hashes.algorithm-of-digest", make(STEM_64, options))


def test_the_supported_options_still_select_one_algorithm_by_length() -> None:
    options = ["MD5", "sha_256", "SHA-1", "None of these"]
    assert run("hashes.algorithm-of-digest", make(STEM_64, options)) == [False, True, False, False]
    assert finding("hashes.algorithm-of-digest", make(STEM_64, options), "B") is None


def test_unsupported_names_in_the_stem_of_the_other_hash_recipes_are_findings() -> None:
    options = ["a" * 64, "b" * 64, "c" * 32, "d" * 40]
    with pytest.raises(hs.HashError, match="unsupported"):
        run("hashes.length-matches", make("Which string could be a SHA3-256 digest?", options))
    with pytest.raises(hs.HashError, match="unsupported"):
        run(
            "hashes.real-digest",
            make(["What is the SHA-512/256 digest of ", code("abc"), "?"], options),
        )


def test_find_unsupported_lists_names_the_table_does_not_hold() -> None:
    assert hs.find_unsupported("SHA-256, SHA2-512, NT hash and MD5 are all known") == []
    assert hs.find_unsupported("not SHA3-256 or SHA-512/256, but SHA-1 and BLAKE2b") == [
        "SHA3-256",
        "SHA-512/256",
        "BLAKE2b",
    ]
    assert hs.find_unsupported("a plain sentence") == []
    with pytest.raises(hs.HashError):
        hs.algorithms_in("SHA3-256")
    assert hs.algorithms_in("MD5 and sha-1") == ["md5", "sha1"]


# ---------------------------------------------------------------------------
# hashes: an input that contains an algorithm name is still an input
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("text", ["md5-sum", "md5 sum", "sha-1-of-it", "MD5.txt"])
def test_an_input_that_only_starts_with_an_algorithm_name_is_the_input(text: str) -> None:
    stem = ["What is the SHA-256 digest of ", code(text), "?"]
    options = [
        hashlib.sha256(b"x").hexdigest(),
        hashlib.sha256(text.encode()).hexdigest(),
        hashlib.sha1(text.encode()).hexdigest(),
        "0" * 64,
    ]
    assert run("hashes.real-digest", make(stem, options)) == [False, True, False, False]
    assert finding("hashes.real-digest", make(stem, options), "B") is None


def test_a_code_run_that_is_only_an_algorithm_name_is_still_the_algorithm() -> None:
    stem = ["What is the ", code(" `sha_256` "), " digest of ", code("md5-sum"), "?"]
    options = [hashlib.sha256(b"md5-sum").hexdigest(), "0" * 64, "1" * 64, "2" * 64]
    assert run("hashes.real-digest", make(stem, options)) == [True, False, False, False]


@pytest.mark.parametrize(
    "stem",
    [
        ["What is the ", code("SHA3-256"), " digest of ", code("abc"), "?"],
        ["What is the SHA-256 digest of ", code("sha256sum"), "?"],
        ["What is the SHA-256 digest of ", code("MD5"), "?"],
        ["What is the SHA-256 digest of ", code("md5-sum"), " or ", code("abc"), "?"],
        ["What is the SHA-256 digest of ", code("abc"), " under SHA3-256?"],
    ],
)
def test_real_digest_stems_that_are_still_ambiguous_or_unsupported_are_findings(
    stem: list[Any],
) -> None:
    options = [hashlib.sha256(b"abc").hexdigest(), "0" * 64, "1" * 64, "2" * 64]
    with pytest.raises(hs.HashError):
        run("hashes.real-digest", make(stem, options))
    assert finding("hashes.real-digest", make(stem, options), "A") is not None
