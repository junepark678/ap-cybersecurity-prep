"""Machine checks of the hand-written topic 5.4 questions whose answer follows from the print.

The topic's templates are in topic_5_4.py; this file's name starts with ``_`` so that the engine
does not read it as another one. Each check reads the printed question and works the answer out
from it: pairs for a set of recipients, search time from key lengths and speeds, ciphertext
length, and which key file the printed commands leave able to decrypt.
"""

from __future__ import annotations

import re

from apcy.trainer.template import plain_text


def _block(q, kind: str) -> dict:
    (found,) = [block for block in q.passage if block["type"] == kind]
    return found


def _only(found: list):
    if len(found) != 1:
        raise ValueError(f"{len(found)} answers: {found}")
    return found[0]


def _number(text: str) -> int:
    return int(text.replace(",", ""))


def _option(q, pattern: str) -> str:
    """The one option whose text matches."""
    return _only([i for i, c in q.options.items() if re.search(pattern, plain_text(c))])


def _s25(q) -> int:
    """The doublings that make up for the speed-up."""
    words = {"twice": 2, "four times": 4, "eight times": 8}
    factor = words[
        re.search(r"become (twice|four times|eight times) as fast", plain_text(q.passage))[1]
    ]
    return factor.bit_length() - 1


def _s27(q) -> str:
    """The row with the most keys for each unit of speed."""
    rows = _block(q, "table")["rows"]
    times = {case: 2 ** int(length.split()[0]) / int(speed) for case, length, speed in rows}
    longest = max(times.values())
    case = _only([case for case, value in times.items() if value == longest])
    return _option(q, rf"^Case {case}$")


def _s30(q) -> int:
    text = plain_text(q.passage)
    bits = int(re.search(r"a (\d+)-bit key", text)[1])
    known = int(re.search(r"the first (\d+) bits", text)[1])
    return 2 ** (bits - known - 1)


def _s32(q) -> int:
    text = plain_text(q.passage)
    rate = int(re.search(r"checks (\d+) keys each second", text)[1])
    bits = int(re.search(r"a (\d+)-bit key", text)[1])
    return 2 ** (bits - 1) // rate


def _s37(q) -> int:
    """Ciphertext is as long as the key, in bytes."""
    bits = _number(re.search(r"a ([\d,]+)-bit pair give", plain_text(q.stem))[1])
    return bits // 8


def _s44(q) -> str:
    """The private key file that the public key in the encryption line came from."""
    text = _block(q, "code")["text"].replace("\\\n", " ")
    lines = [line.split() for line in text.splitlines()]

    def after(words: list[str], flag: str) -> str:
        return words[words.index(flag) + 1]

    exports = {after(w, "-out"): after(w, "-in") for w in lines if "-pubout" in w}
    encrypt = _only([w for w in lines if "-encrypt" in w])
    source = exports[after(encrypt, "-inkey")]
    return _option(q, rf"^{re.escape(source)}$")


CHECKS = {"s25": _s25, "s27": _s27, "s30": _s30, "s32": _s32, "s37": _s37, "s44": _s44}
