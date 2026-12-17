"""Hash recipes."""

from __future__ import annotations

import re

from apcy.verify.helpers import hashes as hs
from apcy.verify.items import ParsedItem
from apcy.verify.registry import hook

_HEX_RUN = re.compile(r"(?<![0-9A-Za-z])[0-9a-fA-F]{32,128}(?![0-9A-Za-z])")
_SHORT_HEX_RUN = re.compile(r"(?<![0-9A-Za-z])[0-9a-fA-F]{8,}(?![0-9A-Za-z])")


def _stem_algorithm(item: ParsedItem) -> str:
    found = hs.algorithms_in(item.stem_text)
    if len(set(found)) != 1:
        raise hs.HashError(f"the stem must name exactly one hash algorithm, found {found}")
    return found[0]


@hook("hashes.algorithm-of-digest")
def algorithm_of_digest(item: ParsedItem) -> list[bool]:
    """A hex digest is printed (stem or stimulus); each option names a hash algorithm. The option
    satisfied is an algorithm whose digest has exactly that many hex characters. An option that
    names an algorithm outside the table (`SHA3-256`) or two different algorithms is a finding."""
    digests = _HEX_RUN.findall(item.printed_text)
    if len(digests) != 1:
        raise hs.HashError(f"expected one digest in the printed material, found {len(digests)}")
    candidates = hs.algorithms_for_hex_length(len(digests[0]))
    flags = []
    for option in item.options:
        named = set(hs.algorithms_in(option.text))
        if len(named) > 1:
            raise hs.HashError(
                f"option {option.label} names more than one algorithm: {option.text!r}"
            )
        flags.append(len(named) == 1 and next(iter(named)) in candidates)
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


def _algorithm_and_input(item: ParsedItem) -> tuple[str, str]:
    """The one algorithm and the one input a `real-digest` stem names.

    The algorithm is named in prose or as an inline code run that is nothing but its name; the
    input is the one other inline code run. A code run is the algorithm only when the whole run is
    an algorithm name: `md5-sum` or `md5 sum` is input text. A code run written like an algorithm
    outside the table (`SHA3-256`) is a finding, as is an unsupported name in the prose. No input,
    two inputs, no algorithm or two algorithms make the stem ambiguous and are findings.
    """
    named: list[str] = []
    inputs: list[str] = []
    for run in item.stem_runs():
        if run.kind == "code":
            whole = run.text.strip(" `\n\t")
            if hs.is_supported_algorithm(whole):
                named.append(hs.normalize_algorithm(whole))
            elif hs.find_unsupported(whole) == [whole]:
                raise hs.HashError(f"unsupported hash algorithm {whole!r}")
            else:
                inputs.append(run.text)
        else:
            named += hs.algorithms_in(run.text)
    if len(set(named)) != 1:
        raise hs.HashError(f"the stem must name exactly one hash algorithm, found {named}")
    if len(inputs) != 1:
        raise hs.HashError(
            f"the stem must give exactly one inline code run as the input to hash, found "
            f"{len(inputs)}: {inputs}"
        )
    return named[0], inputs[0]


@hook("hashes.real-digest")
def real_digest(item: ParsedItem) -> list[bool]:
    """The stem names one algorithm (in prose, or as an inline code run holding only its name) and
    gives the input as the one other inline code run; each option prints a hex digest. The option
    satisfied is the real digest of that input (UTF-8). A stem with no input, two inputs or two
    algorithms is ambiguous and is a finding."""
    algorithm, text = _algorithm_and_input(item)
    expected = hs.digest(algorithm, text)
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
