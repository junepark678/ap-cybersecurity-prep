"""Machine checks of the hand-written topic 5.3 questions whose answer follows from the print.

This file's name starts with ``_`` so that the engine does not read it as a template. Each check
reads the printed question and works the answer out from it: the parts of an ``openssl enc``
command, a count of branches that need a key of their own, and where each backup's password is.
"""

from __future__ import annotations

import re

from apcy.trainer.template import plain_text

WORDS = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6}


def _block(q, kind: str) -> dict:
    (found,) = [block for block in q.passage if block["type"] == kind]
    return found


def _only(found: list):
    if len(found) != 1:
        raise ValueError(f"{len(found)} answers: {found}")
    return found[0]


def _option(q, pattern: str) -> str:
    """The one option whose text matches."""
    return _only([i for i, c in q.options.items() if re.search(pattern, plain_text(c))])


def _commands(q) -> list[list[str]]:
    """Each command of the printed listing as its words, continued lines joined."""
    text = _block(q, "code")["text"].replace("\\\n", " ")
    return [line.split() for line in text.splitlines() if line.strip()]


def _after(words: list[str], flag: str) -> str:
    return words[words.index(flag) + 1]


def _s11(q) -> str:
    """The file that -e writes."""
    (command,) = _commands(q)
    if "-e" not in command:
        raise ValueError("the command does not encrypt")
    return _option(q, rf"^{re.escape(_after(command, '-out'))}$")


def _s19(q) -> str:
    (command,) = _commands(q)
    (bits,) = [int(m[1]) for word in command if (m := re.fullmatch(r"-aes-(\d+)-cbc", word))]
    return _option(q, rf"^{bits} bits$")


def _s20(q) -> str:
    (command,) = _commands(q)
    return _option(q, rf"^{re.escape(_after(command, '-k'))}$")


def _s24(q) -> int:
    """One key for each branch that may not read the others."""
    text = plain_text(q.passage)
    if not re.search(r"No branch may be able to read another", text):
        raise ValueError("the branches are not kept apart")
    return WORDS[re.search(r"with (\w+) branches", text)[1]]


def _s27(q) -> str:
    """The one thing besides direction and file names in which the two lines differ."""
    first, second = _commands(q)
    ciphers = [next(w for w in c if w.startswith("-aes-")) for c in (first, second)]
    if ciphers[0] == ciphers[1]:
        raise ValueError("the ciphers match")
    return _option(q, r"different cipher")


def _s35(q) -> str:
    """The backup whose password did not travel with it."""
    rows = _block(q, "table")["rows"]
    apart = _only([row[0] for row in rows if row[2] == "sent separately"])
    return _option(q, rf"^Drive {apart}$")


CHECKS = {"s11": _s11, "s19": _s19, "s20": _s20, "s24": _s24, "s27": _s27, "s35": _s35}
