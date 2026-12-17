"""Digest facts, real digests of stated inputs and comparison of displayed digests."""

from __future__ import annotations

import hashlib
import re

# Digest size in bits. Names are compared after `normalize_algorithm`.
# specs/framework/unit-4.yaml names MD5, SHA-1, SHA-256, SHA-512 and NTHash; SHA-224 and SHA-384
# are included as the rest of the SHA-2 family. Add a row (and a name pattern) for any other.
DIGEST_BITS = {
    "md5": 128,
    "nthash": 128,
    "sha1": 160,
    "sha224": 224,
    "sha256": 256,
    "sha384": 384,
    "sha512": 512,
}
DISPLAY_NAMES = {
    "md5": "MD5",
    "nthash": "NTHash",
    "sha1": "SHA-1",
    "sha224": "SHA-224",
    "sha256": "SHA-256",
    "sha384": "SHA-384",
    "sha512": "SHA-512",
}

_HEX = re.compile(r"[0-9a-fA-F]+")


class HashError(ValueError):
    """An unknown algorithm or a digest that cannot be read."""


def normalize_algorithm(name: str) -> str:
    """`SHA-256`, `sha_256`, `Sha256` and `SHA2-256` all mean `sha256`; `SHA-1` means `sha1`."""
    key = re.sub(r"[\s_-]+", "", name.strip().lower())
    key = key.replace("sha2", "sha", 1) if re.fullmatch(r"sha2\d{3}", key) else key
    if key not in DIGEST_BITS:
        raise HashError(f"unknown hash algorithm: {name!r}")
    return key


_NAME_PATTERNS = {
    "md5": r"MD5",
    "nthash": r"NT[-_ ]?Hash",
    "sha1": r"SHA[-_ ]?1",
    "sha224": r"SHA[-_ ]?(?:2[-_ ]?)?224",
    "sha256": r"SHA[-_ ]?(?:2[-_ ]?)?256",
    "sha384": r"SHA[-_ ]?(?:2[-_ ]?)?384",
    "sha512": r"SHA[-_ ]?(?:2[-_ ]?)?512",
}


def find_algorithms(text: str) -> list[str]:
    """Every known algorithm named in `text`, in order of appearance (normalized)."""
    found: list[tuple[int, str]] = []
    for key, pattern in _NAME_PATTERNS.items():
        for match in re.finditer(rf"(?<![A-Za-z0-9]){pattern}(?![A-Za-z0-9])", text, re.IGNORECASE):
            found.append((match.start(), key))
    return [key for _, key in sorted(found)]


# Anything written like a hash or password-hash name: `SHA3-256`, `SHA-512/256`, `BLAKE2b`,
# `RIPEMD-160`, `HMAC-SHA256`, `bcrypt`. Those the table does not hold are unsupported.
_ALGORITHM_LIKE = re.compile(
    r"(?<![A-Za-z0-9])(?:"
    r"(?:SHA|MD|CRC|XXH|FNV|HAVAL)[-_ ]?\d[A-Za-z0-9]*(?:[-_/]\d[A-Za-z0-9]*)*"
    r"|SHAKE[-_ ]?\d*"
    r"|NT[-_ ]?Hash|LM[-_ ]?Hash"
    r"|HMAC(?:[-_][A-Za-z0-9]+)*|BLAKE[-_]?[A-Za-z0-9]*|RIPEMD[-_ ]?[A-Za-z0-9]*"
    r"|Whirlpool|Streebog|Keccak[-_A-Za-z0-9]*|bcrypt|scrypt|argon2(?:id|i|d)?|PBKDF2"
    r")(?![A-Za-z0-9])",
    re.IGNORECASE,
)


def is_supported_algorithm(name: str) -> bool:
    """Is `name`, as a whole, one of the algorithms in the table?"""
    try:
        normalize_algorithm(name.strip())
    except HashError:
        return False
    return True


def find_unsupported(text: str) -> list[str]:
    """Names written like a hash algorithm that the table does not hold, in order. The table
    matches by length and value, so a name it cannot read must be reported, never ignored:
    `SHA3-256` is not `SHA-256`, and an option naming it would otherwise vanish."""
    return [
        match.group(0)
        for match in _ALGORITHM_LIKE.finditer(text)
        if not is_supported_algorithm(match.group(0))
    ]


def algorithms_in(text: str) -> list[str]:
    """`find_algorithms`, but text that also names an unsupported algorithm is a HashError."""
    unsupported = find_unsupported(text)
    if unsupported:
        raise HashError(f"unsupported hash algorithm {unsupported} in {text!r}")
    return find_algorithms(text)


def digest_bits(algorithm: str) -> int:
    return DIGEST_BITS[normalize_algorithm(algorithm)]


def hex_length(algorithm: str) -> int:
    """Characters in the hexadecimal rendering of a digest."""
    return digest_bits(algorithm) // 4


def algorithms_for_hex_length(length: int) -> list[str]:
    """Algorithms whose hex digest has exactly `length` characters."""
    return [key for key, bits in DIGEST_BITS.items() if bits // 4 == length]


def is_hex_digest(text: str) -> bool:
    return bool(_HEX.fullmatch(text.strip())) and len(text.strip()) % 2 == 0


def fits_algorithm(digest: str, algorithm: str) -> bool:
    """Is `digest` a hex string of exactly the right length for `algorithm`?"""
    stripped = digest.strip()
    return is_hex_digest(stripped) and len(stripped) == hex_length(algorithm)


def digest(algorithm: str, data: str | bytes, encoding: str = "utf-8") -> str:
    """Lower-case hex digest of the stated input."""
    key = normalize_algorithm(algorithm)
    if key == "nthash":  # MD4 of the UTF-16LE password, whatever `encoding` says
        return _md4(data.encode("utf-16-le") if isinstance(data, str) else data).hex()
    raw = data.encode(encoding) if isinstance(data, str) else data
    return hashlib.new(key, raw).hexdigest()


def _md4(message: bytes) -> bytes:
    """MD4 (RFC 1320); OpenSSL 3 builds often leave it out, and NTHash is defined by it."""
    mask = 0xFFFFFFFF

    def rotl(value: int, shift: int) -> int:
        return ((value << shift) | (value >> (32 - shift))) & mask

    padded = message + b"\x80" + b"\x00" * ((55 - len(message)) % 64)
    padded += (8 * len(message) & 0xFFFFFFFFFFFFFFFF).to_bytes(8, "little")
    a, b, c, d = 0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476
    for offset in range(0, len(padded), 64):
        x = [
            int.from_bytes(padded[offset + 4 * i : offset + 4 * i + 4], "little") for i in range(16)
        ]
        aa, bb, cc, dd = a, b, c, d
        for i in range(16):
            shift = (3, 7, 11, 19)[i % 4]
            f = (b & c) | (~b & d)
            a, b, c, d = d, rotl((a + f + x[i]) & mask, shift), b, c
        for i in range(16):
            shift = (3, 5, 9, 13)[i % 4]
            k = (i % 4) * 4 + i // 4
            g = (b & c) | (b & d) | (c & d)
            a, b, c, d = d, rotl((a + g + x[k] + 0x5A827999) & mask, shift), b, c
        for i in range(16):
            shift = (3, 9, 11, 15)[i % 4]
            k = (0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15)[i]
            h = b ^ c ^ d
            a, b, c, d = d, rotl((a + h + x[k] + 0x6ED9EBA1) & mask, shift), b, c
        a, b, c, d = (a + aa) & mask, (b + bb) & mask, (c + cc) & mask, (d + dd) & mask
    return b"".join(value.to_bytes(4, "little") for value in (a, b, c, d))


def digests_equal(first: str, second: str) -> bool:
    """Do two displayed digests show the same value? Case and surrounding space are ignored.

    Digests that are not hex strings, or have different lengths, are never equal.
    """
    a, b = first.strip(), second.strip()
    if not (is_hex_digest(a) and is_hex_digest(b)):
        return False
    return a.lower() == b.lower()


_DIGEST_ROW = re.compile(r"^\s*(\S+)\s+-\s+([0-9a-fA-F]{32,128})\s*$")


def parse_digest_rows(lines: list[str]) -> dict[str, str]:
    """Rows written `file-name - digest` into {file name: digest}. Other lines are skipped.

    A file listed twice is an error: the question would be ambiguous.
    """
    rows: dict[str, str] = {}
    for line in lines:
        match = _DIGEST_ROW.match(line)
        if not match:
            continue
        name, value = match.groups()
        if name in rows:
            raise HashError(f"file {name} is listed twice")
        rows[name] = value
    return rows
