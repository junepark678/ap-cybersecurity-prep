"""Key recipes."""

from __future__ import annotations

import re

from apcy.verify.helpers import keys as ky
from apcy.verify.items import ParsedItem
from apcy.verify.registry import hook

_FLOW = re.compile(
    r"\b([A-Z][a-z]+)\s+(?:sends|transmits|writes|signs|encrypts|mails|emails)\b[^.?!]*?"
    r"\bto\s+([A-Z][a-z]+)\b"
)
_QUESTION = re.compile(r"\b(?:which|what) key\b[^?]*\??", re.IGNORECASE)
_OPERATION = re.compile(r"\b(encrypt|decrypt|sign|verif)(?:ying|ies|ing|ed|s|y)?\b", re.IGNORECASE)
_NEGATION = re.compile(
    r"\b(?:not|never|cannot|no|none|neither|nor|except|unable|without|least)\b|n't\b",
    re.IGNORECASE,
)
_SYMMETRIC = re.compile(
    r"\bsymmetric\b|\b(?:shared|secret|session|pre-?shared)(?:[- ]secret)?[- ]keys?\b"
    r"|\bshared[- ]secrets?\b",
    re.IGNORECASE,
)
_ASYMMETRIC = re.compile(
    r"\basymmetric\b"
    r"|\b(?:public|private)(?:\s*(?:/|,|and|or)\s*(?:public|private))?[- ]keys?\b"
    r"|\bkey[- ]?pairs?\b|\bpublic/private\b|\bpki\b",
    re.IGNORECASE,
)
_HYBRID = re.compile(r"\bhybrid\b", re.IGNORECASE)
_SIGNING = re.compile(r"\bsign(?:s|ed|ing|ature|atures)?\b", re.IGNORECASE)
_SECRECY = re.compile(
    r"\bconfidential(?:ity)?\b|\bsecrecy\b|\bprivacy\b|\bencrypt(?:s|ed|ing|ion)?\b",
    re.IGNORECASE,
)
_FAMILY = {"encrypt": "confidentiality", "decrypt": "confidentiality"}
_KEY_WORD = re.compile(
    r"\b(?:public|private|shared|secret|symmetric|asymmetric|session|same|pair)\b", re.IGNORECASE
)
_NAME = re.compile(r"\b[A-Z][a-z]+\b")
# Who performs each operation in the flow `<sender> sends ... to <receiver>`; None: anyone.
_ACTOR = {"encrypt": "sender", "sign": "sender", "decrypt": "receiver", "verify": None}


def _operations(text: str) -> tuple[list[str], str, str]:
    """The operations the one question asks about (in order, no repeats), the question clause and
    the rest of the stem. A stem with no question, two questions, a negated question or one that
    mixes encryption with signing is a finding."""
    found = list(_QUESTION.finditer(text))
    if not found:
        raise ky.KeyFlowError("the stem must ask `Which key encrypts/decrypts/signs/verifies ...`")
    if len(found) > 1:
        raise ky.KeyFlowError(
            f"ambiguous: the stem asks {len(found)} questions; ask one `Which key ...` question"
        )
    clause = found[0].group(0)
    setup = text[: found[0].start()] + " " + text[found[0].end() :]
    if _NEGATION.search(clause):
        raise ky.KeyFlowError(f"the question {clause!r} is negated; ask which key does the work")
    words = [word.lower() for word in _OPERATION.findall(clause)]
    if not words:
        raise ky.KeyFlowError("the stem must ask `Which key encrypts/decrypts/signs/verifies ...`")
    if len({_FAMILY.get(word, "signature") for word in words}) > 1:
        raise ky.KeyFlowError(
            f"ambiguous question {clause!r}: it mixes encryption and signing; ask for one operation"
        )
    operations = ["verify" if word == "verif" else word for word in dict.fromkeys(words)]
    return operations, clause, setup


def _flow(setup: str) -> tuple[str, str]:
    """The one `<Sender> sends ... to <Receiver>` the stem describes."""
    flows = {(found.group(1), found.group(2)) for found in _FLOW.finditer(setup)}
    if not flows:
        raise ky.KeyFlowError("the stem must say `<Sender> sends ... to <Receiver>`")
    if len(flows) > 1:
        raise ky.KeyFlowError(
            f"ambiguous: the stem describes more than one flow {sorted(flows)}; describe one"
        )
    sender, receiver = next(iter(flows))
    if sender == receiver:
        raise ky.KeyFlowError(f"{sender} cannot send a message to {sender}")
    return sender, receiver


def _check_actors(clause: str, operation: str, sender: str, receiver: str) -> None:
    """A party named in the question must be the one who does the operation."""
    role = _ACTOR[operation]
    if role is None:  # anyone can check a signature
        return
    for name in _NAME.findall(clause):
        if name.lower() in ("which", "what"):
            continue
        if name not in (sender, receiver):
            raise ky.KeyFlowError(f"the question names {name}, who is not in the flow")
        if name != (sender if role == "sender" else receiver):
            raise ky.KeyFlowError(
                f"ambiguous question {clause!r}: {name} is not the {role} who would {operation}"
            )


def _option_refs(item: ParsedItem) -> list[ky.KeyRef | None]:
    """The key each option names. An option that mentions a kind of key but names none the hook
    can read (`Bob's secret key`, `the private key of Bob`), or names two, is a finding."""
    refs = []
    for option in item.options:
        ref = ky.parse_key_ref(option.text)
        if ref is None and _KEY_WORD.search(ky.clean_text(option.text)):
            raise ky.KeyFlowError(
                f"option {option.label} ({option.text!r}) mentions a key the hook cannot read; "
                "write `Bob's public key`, `Alice's private key` or `the shared secret key`"
            )
        refs.append(ref)
    return refs


def _encryption_with_reason(item: ParsedItem, text: str) -> list[bool]:
    """Check both the proposed encryption key and the claimed decryption key."""
    flow = re.fullmatch(
        r"([A-Z][a-z]+) [A-Z][a-z]+ and ([A-Z][a-z]+) [A-Z][a-z]+ have separate key pairs\. "
        r"Each keeps the private key secret\. "
        r"(?P<sender>[A-Z][a-z]+) sends a confidential lab note to ([A-Z][a-z]+)\. "
        r"Which key should (?P=sender) use to encrypt the note, and why\?",
        text,
    )
    if item.stimulus or not flow:
        raise ky.KeyFlowError("expected a confidential note between two private key holders")
    first, second, sender, receiver = flow.groups()
    if sender == receiver or {first, second} != {sender, receiver}:
        raise ky.KeyFlowError("the sender and receiver must be the two distinct key holders")

    encrypt = ky.asymmetric_key("confidentiality", "encrypt", sender, receiver)
    decrypt = ky.asymmetric_key("confidentiality", "decrypt", sender, receiver)
    key = r"([a-z]+'s (?:public|private)[ -]key)"
    flags = []
    for option in item.options:
        pair = re.fullmatch(
            rf"{key}, because {key} can decrypt the note\.",
            ky.clean_text(option.text),
            re.IGNORECASE,
        )
        if not pair:
            raise ky.KeyFlowError(f"option {option.label} needs a key and decryption reason")
        flags.append((ky.parse_key_ref(pair[1]), ky.parse_key_ref(pair[2])) == (encrypt, decrypt))
    return flags


@hook("keys.which-key")
def which_key(item: ParsedItem) -> list[bool]:
    """The stem describes the flow and asks one `Which key encrypts/decrypts/signs/verifies ...?`.

    The purpose comes from the operation asked about: `sign` and `verify` are about a signature
    (the sender's key pair), `encrypt` and `decrypt` are about confidentiality (the receiver's key
    pair). A stem may mention both (`Alice signs and encrypts ...`); the operation decides. A
    question that mixes the two (`which key decrypts the signature`), that asks for two operations
    of a public/private pair (`encrypts and decrypts`, which use different keys), that is negated
    or repeated, that names a party who would not do the operation, or that asks `encrypt` or
    `decrypt` of a flow that only signs, is ambiguous and is a finding.

    Symmetric flow: the stem says `symmetric` (or a shared, secret or session key) and uses no
    public/private/asymmetric/hybrid wording; the satisfying option is the shared secret key.
    Wording of both kinds (a hybrid session-key stem) is a finding, singular or plural. Asymmetric
    flow: the stem says `<Sender> sends ... to <Receiver>`. Each option names a key as
    `Bob's public key` (any letter case), `Alice's private key` or `the shared secret key`; an
    option that mentions a kind of key but cannot be read as one is a finding. A question adding
    "and why?" requires a complete encryption choice and decryption reason in each option.
    """
    text = ky.clean_text(item.stem_text)
    operations, clause, setup = _operations(text)
    if re.search(r"\bwhy\b", clause, re.IGNORECASE):
        return _encryption_with_reason(item, text)
    symmetric, asymmetric = _SYMMETRIC.search(text), _ASYMMETRIC.search(text)
    hybrid = _HYBRID.search(text)
    if hybrid and not (symmetric and asymmetric):
        raise ky.KeyFlowError(
            f"the stem mixes symmetric wording with public/private-key wording ({hybrid.group(0)!r}"
            " scheme); ask about one kind of key"
        )
    if symmetric and asymmetric:
        raise ky.KeyFlowError(
            f"the stem mixes symmetric wording ({symmetric.group(0)!r}) with public/private-key "
            f"wording ({asymmetric.group(0)!r}); ask about one kind of key"
        )
    if symmetric:
        if set(operations) - {"encrypt", "decrypt"}:
            raise ky.KeyFlowError(
                f"a symmetric key does not {operations[0]}; ask encrypt or decrypt"
            )
        expected = ky.symmetric_key(operations[0])
    else:
        if len(operations) > 1:
            raise ky.KeyFlowError(
                f"ambiguous question {clause!r}: it asks for both {operations[0]} and "
                f"{operations[1]}, which use different keys; ask about one operation"
            )
        operation = operations[0]
        sender, receiver = _flow(setup)
        _check_actors(clause, operation, sender, receiver)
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
        expected = ky.asymmetric_key(purpose, operation, sender, receiver)
    return [ref == expected for ref in _option_refs(item)]


@hook("keys.midpoint-length")
def midpoint_length(item: ParsedItem) -> list[bool]:
    """The classroom estimate for n bits is 2**(n-1), whose bit length is n."""
    match = re.fullmatch(
        r"A classroom model estimates that finding a uniformly chosen binary key takes "
        r"about ([1-9][0-9]{0,2}(?:,[0-9]{3})*|[1-9][0-9]*) distinct guesses on average\. "
        r"Using the usual midpoint estimate for the number of guesses, "
        r"what key length fits this result\?",
        item.stem_text,
    )
    if not match or item.stimulus:
        raise ky.KeyFlowError("expected one midpoint count in a standalone question")
    count = int(match[1].replace(",", ""))
    if count & (count - 1):
        raise ky.KeyFlowError("the printed midpoint must be a power of two")
    lengths = []
    for option in item.options:
        bits = re.fullmatch(r"([1-9][0-9]*) bits?", option.text)
        if not bits:
            raise ky.KeyFlowError("expected one positive bit length per option")
        lengths.append(int(bits[1]))
    if len(set(lengths)) != len(lengths):
        raise ky.KeyFlowError("repeated length in midpoint options")
    return [length == count.bit_length() for length in lengths]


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
