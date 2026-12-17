"""Hash recipes."""

from __future__ import annotations

import re

from apcy.verify.helpers import hashes as hs
from apcy.verify.items import ParsedItem
from apcy.verify.registry import hook

_HEX_RUN = re.compile(r"(?<![0-9A-Za-z])[0-9a-fA-F]{32,128}(?![0-9A-Za-z])")
_SHORT_HEX_RUN = re.compile(r"(?<![0-9A-Za-z])[0-9a-fA-F]{8,}(?![0-9A-Za-z])")


def _stem_algorithm(item: ParsedItem) -> str:
    found = hs.find_algorithms(item.stem_text)
    if len(set(found)) != 1:
        raise hs.HashError(f"the stem must name exactly one hash algorithm, found {found}")
    return found[0]


@hook("hashes.algorithm-of-digest")
def algorithm_of_digest(item: ParsedItem) -> list[bool]:
    """A hex digest is printed (stem or stimulus); each option names a hash algorithm. The option
    satisfied is an algorithm whose digest has exactly that many hex characters."""
    digests = _HEX_RUN.findall(item.printed_text)
    if len(digests) != 1:
        raise hs.HashError(f"expected one digest in the printed material, found {len(digests)}")
    candidates = hs.algorithms_for_hex_length(len(digests[0]))
    flags = []
    for option in item.options:
        named = hs.find_algorithms(option.text)
        flags.append(len(named) == 1 and named[0] in candidates)
    return flags


@hook("hashes.length-matches")
def length_matches(item: ParsedItem) -> list[bool]:
    """The stem names one algorithm; each option prints a hex string. The option satisfied is the
    string with exactly the length of that algorithm's digest (it need not be a real digest)."""
    algorithm = _stem_algorithm(item)
    flags = []
    for option in item.options:
        found = _SHORT_HEX_RUN.findall(option.text)
        flags.append(len(found) == 1 and hs.fits_algorithm(found[0], algorithm))
    return flags


@hook("hashes.real-digest")
def real_digest(item: ParsedItem) -> list[bool]:
    """The stem names one algorithm and gives the input as its first inline code run; each option
    prints a hex digest. The option satisfied is the real digest of that input (UTF-8)."""
    algorithm = _stem_algorithm(item)
    runs = item.stem_code_runs()
    if not runs:
        raise hs.HashError("the hashed input must be an inline code run in the stem")
    expected = hs.digest(algorithm, runs[0])
    flags = []
    for option in item.options:
        found = _HEX_RUN.findall(option.text)
        flags.append(len(found) == 1 and hs.digests_equal(found[0], expected))
    return flags


def _equal_pair_flags(item: ParsedItem, equal: bool) -> list[bool]:
    shown = hs.parse_digest_rows(item.printed_text.splitlines())
    if len(shown) < 2:
        raise hs.HashError("fewer than two `file - digest` rows are printed")
    flags = []
    for option in item.options:
        named = [
            name
            for name in shown
            if re.search(rf"(?<![\w.-]){re.escape(name)}(?![\w-])", option.text)
        ]
        flags.append(
            len(named) == 2 and hs.digests_equal(shown[named[0]], shown[named[1]]) == equal
        )
    return flags


@hook("hashes.displayed-equal")
def displayed_equal(item: ParsedItem) -> list[bool]:
    """Rows `file-name - digest` are printed (in a code block, log or stem); each option names two
    of the files. The option satisfied is the pair whose displayed digests are equal (case is
    ignored)."""
    return _equal_pair_flags(item, True)


@hook("hashes.displayed-differ")
def displayed_differ(item: ParsedItem) -> list[bool]:
    """As `displayed-equal`, but the satisfying option is the pair whose digests differ."""
    return _equal_pair_flags(item, False)
