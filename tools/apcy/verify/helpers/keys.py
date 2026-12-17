"""Which key encrypts and which decrypts, and the size of a keyspace."""

from __future__ import annotations

import re
from dataclasses import dataclass


class KeyFlowError(ValueError):
    """A key flow that is not defined (for example a signature that is 'encrypted for' someone)."""


KEY_KINDS = ("shared", "public", "private")


@dataclass(frozen=True)
class KeyRef:
    """A key by owner and kind. A symmetric (shared) key has no single owner."""

    kind: str
    owner: str | None = None

    def __post_init__(self) -> None:
        if self.kind not in KEY_KINDS:
            raise KeyFlowError(f"key kind must be one of {KEY_KINDS}, got {self.kind!r}")
        if self.kind == "shared" and self.owner is not None:
            raise KeyFlowError("a shared key has no owner")
        if self.kind != "shared" and not self.owner:
            raise KeyFlowError(f"a {self.kind} key needs an owner")


def keyspace(bits: int) -> int:
    """Number of distinct keys of `bits` bits (2 to the power `bits`)."""
    if isinstance(bits, bool) or not isinstance(bits, int) or bits < 0:
        raise KeyFlowError(f"key length must be a non-negative integer, got {bits!r}")
    return 2**bits


def symmetric_key(operation: str) -> KeyRef:
    """Symmetric encryption uses the same shared secret to encrypt and to decrypt."""
    if operation.strip().lower() not in ("encrypt", "decrypt"):
        raise KeyFlowError(f"symmetric operation must be encrypt or decrypt, got {operation!r}")
    return KeyRef("shared")


_ALIASES = {"encrypt": "encrypt", "decrypt": "decrypt", "sign": "sign", "verify": "verify"}


def asymmetric_key(purpose: str, operation: str, sender: str, receiver: str) -> KeyRef:
    """The key that performs `operation` when `sender` sends a message to `receiver`.

    - purpose `confidentiality`: the sender encrypts with the receiver's public key and the
      receiver decrypts with the receiver's private key.
    - purpose `signature`: the sender signs with the sender's private key (the operation may be
      called `sign` or `encrypt`) and anyone checks with the sender's public key (`verify` or
      `decrypt`).
    """
    way = purpose.strip().lower()
    step = _ALIASES.get(operation.strip().lower())
    if step is None:
        raise KeyFlowError(f"unknown operation {operation!r}")
    if way in ("confidentiality", "confidential", "secrecy"):
        if step not in ("encrypt", "decrypt"):
            raise KeyFlowError(f"{step} is not an operation of a confidential message")
        return KeyRef("public", receiver) if step == "encrypt" else KeyRef("private", receiver)
    if way in ("signature", "authenticity", "signing"):
        if step in ("sign", "encrypt"):
            return KeyRef("private", sender)
        return KeyRef("public", sender)
    raise KeyFlowError(f"unknown purpose {purpose!r}")


_OWNED = re.compile(r"\b([A-Z][A-Za-z]*)(?:'s|’s)\s+(public|private)\s+key\b")


def parse_key_ref(text: str) -> KeyRef | None:
    """Read a key named in text: `Bob's public key`, `the shared secret key`; None otherwise."""
    owned = _OWNED.search(text)
    if owned:
        return KeyRef(owned[2], owned[1])
    if re.search(r"\b(shared|same)\b.*\b(key|secret)\b|\bsymmetric key\b", text, re.IGNORECASE):
        return KeyRef("shared")
    return None
