"""Key recipes."""

from __future__ import annotations

import re

from apcy.verify.helpers import keys as ky
from apcy.verify.items import ParsedItem
from apcy.verify.registry import hook

_FLOW = re.compile(
    r"\b([A-Z][a-z]+)\s+(?:sends|transmits|writes|signs|encrypts|mails|emails)\b.*?"
    r"\bto\s+([A-Z][a-z]+)\b",
    re.DOTALL,
)
_QUESTION = re.compile(r"\b(?:which|what) key\b[^?]*\??", re.IGNORECASE)
_OPERATION = re.compile(r"\b(encrypt|decrypt|sign|verif)(?:s|ed|ing|y|ies)?\b", re.IGNORECASE)
_SYMMETRIC = re.compile(
    r"\bsymmetric\b|\bshared[- ](?:secret[- ])?key\b|\bsecret[- ]key\b", re.IGNORECASE
)
_ASYMMETRIC = re.compile(
    r"\basymmetric\b|\b(?:public|private)[- ]key\b|\bkey pair\b|\bpublic/private\b",
    re.IGNORECASE,
)
_SIGNING = re.compile(r"\bsign(?:s|ed|ing|ature|atures)?\b", re.IGNORECASE)
_SECRECY = re.compile(
    r"\bconfidential(?:ity)?\b|\bsecrecy\b|\bprivacy\b|\bencrypt(?:s|ed|ing|ion)?\b",
    re.IGNORECASE,
)
_FAMILY = {"encrypt": "confidentiality", "decrypt": "confidentiality"}


def _operation(text: str) -> tuple[str, str, str]:
    """The operation the question asks about, the question clause and the rest of the stem."""
    found = _QUESTION.search(text)
    if not found:
        raise ky.KeyFlowError("the stem must ask `Which key encrypts/decrypts/signs/verifies ...`")
    clause = found.group(0)
    setup = text[: found.start()] + " " + text[found.end() :]
    words = [word.lower() for word in _OPERATION.findall(clause)]
    if not words:
        raise ky.KeyFlowError("the stem must ask `Which key encrypts/decrypts/signs/verifies ...`")
    if len({_FAMILY.get(word, "signature") for word in words}) > 1:
        raise ky.KeyFlowError(
            f"ambiguous question {clause!r}: it mixes encryption and signing; ask for one operation"
        )
    return {"verif": "verify"}.get(words[0], words[0]), clause, setup


@hook("keys.which-key")
def which_key(item: ParsedItem) -> list[bool]:
    """The stem describes the flow and asks `Which key encrypts/decrypts/signs/verifies ...?`.

    The purpose comes from the operation asked about: `sign` and `verify` are about a signature
    (the sender's key pair), `encrypt` and `decrypt` are about confidentiality (the receiver's key
    pair). A stem may mention both (`Alice signs and encrypts ...`); the operation decides. A
    question that mixes the two (`which key decrypts the signature`), or that asks `encrypt` or
    `decrypt` of a flow that only signs, is ambiguous and is a finding.

    Symmetric flow: the stem says `symmetric` and uses no public/private/asymmetric wording; the
    satisfying option is the shared secret key. Wording of both kinds (a hybrid session-key
    stem) is a finding. Asymmetric flow: the stem says `<Sender> sends ... to <Receiver>`. Each
    option names a key as `Bob's public key`, `Alice's private key` or `the shared secret key`.
    """
    text = item.stem_text
    operation, clause, setup = _operation(text)
    symmetric, asymmetric = _SYMMETRIC.search(text), _ASYMMETRIC.search(text)
    if symmetric and asymmetric:
        raise ky.KeyFlowError(
            f"the stem mixes symmetric wording ({symmetric.group(0)!r}) with public/private-key "
            f"wording ({asymmetric.group(0)!r}); ask about one kind of key"
        )
    if symmetric:
        expected = ky.symmetric_key(operation)
    else:
        flow = _FLOW.search(text)
        if not flow:
            raise ky.KeyFlowError("the stem must say `<Sender> sends ... to <Receiver>`")
        if operation in ("sign", "verify"):
            purpose = "signature"
        else:
            if _SIGNING.search(clause):
                raise ky.KeyFlowError(
                    f"ambiguous question {clause!r}: it asks to {operation} something signed; "
                    "ask which key signs or verifies, or which key encrypts or decrypts the message"
                )
            if _SIGNING.search(setup) and not _SECRECY.search(setup):
                raise ky.KeyFlowError(
                    "ambiguous: the flow only signs, yet the question asks which key "
                    f"{operation}s; ask which key signs or verifies"
                )
            purpose = "confidentiality"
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
