"""Key recipes."""

from __future__ import annotations

import re

from apcy.verify.helpers import keys as ky
from apcy.verify.items import ParsedItem
from apcy.verify.registry import hook

_FLOW = re.compile(
    r"\b([A-Z][a-z]+)\s+(?:sends|transmits|writes|signs)\b.*?\bto\s+([A-Z][a-z]+)\b", re.DOTALL
)
_OPERATION = re.compile(
    r"\b(?:which key|what key)\b.*?\b(encrypts?|decrypts?|signs?|verif(?:y|ies))\b",
    re.IGNORECASE | re.DOTALL,
)


def _operation(text: str) -> str:
    found = _OPERATION.search(text)
    if not found:
        raise ky.KeyFlowError("the stem must ask `Which key encrypts/decrypts/signs/verifies ...`")
    word = found.group(1).lower()
    return {
        "encrypts": "encrypt",
        "decrypts": "decrypt",
        "signs": "sign",
        "verifies": "verify",
    }.get(word, word.removesuffix("s"))


@hook("keys.which-key")
def which_key(item: ParsedItem) -> list[bool]:
    """The stem describes the flow and asks `Which key encrypts/decrypts/signs/verifies ...?`.

    Symmetric flow: the stem says `symmetric` (and not `asymmetric`); the satisfying option is the
    shared secret key. Asymmetric flow: the stem says `<Sender> sends ... to <Receiver>` and either
    mentions a signature (then the key is the sender's) or not (then the key is the receiver's).
    Each option names a key as `Bob's public key`, `Alice's private key` or `the shared secret
    key`.
    """
    text = item.stem_text
    operation = _operation(text)
    if re.search(r"\bsymmetric\b", text, re.IGNORECASE) and not re.search(
        r"asymmetric", text, re.IGNORECASE
    ):
        expected = ky.symmetric_key(operation)
    else:
        flow = _FLOW.search(text)
        if not flow:
            raise ky.KeyFlowError("the stem must say `<Sender> sends ... to <Receiver>`")
        purpose = (
            "signature"
            if re.search(r"\bsign(?:ature|ed|s)?\b", text, re.IGNORECASE)
            else "confidentiality"
        )
        expected = ky.asymmetric_key(purpose, operation, flow.group(1), flow.group(2))
    return [ky.parse_key_ref(option.text) == expected for option in item.options]


@hook("keys.keyspace-size")
def keyspace_size(item: ParsedItem) -> list[bool]:
    """The stem states one key length (`a 12-bit key`); each option holds one count of possible
    keys, written as digits (commas allowed) or as a power of two (`2^12`). The option satisfied is
    2 to the power of the length."""
    lengths = re.findall(r"\b(\d+)[- ]bit\b", item.stem_text)
    if len(lengths) != 1:
        raise ky.KeyFlowError(
            f"the stem must state exactly one key length in bits, found {lengths}"
        )
    expected = ky.keyspace(int(lengths[0]))
    flags = []
    for option in item.options:
        text = option.text.strip().rstrip(".")
        power = re.fullmatch(r"2\s*(?:\^|\*\*)\s*(\d+)", text)
        plain = re.fullmatch(r"\d{1,3}(?:,\d{3})+|\d+", text)
        if power:
            value = ky.keyspace(int(power.group(1)))
        elif plain:
            value = int(text.replace(",", ""))
        else:
            flags.append(False)
            continue
        flags.append(value == expected)
    return flags
