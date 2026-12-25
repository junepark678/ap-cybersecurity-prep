"""Machine checks of the hand-written topic 5.1 questions whose answer follows from the print.

This file's name starts with ``_`` so that the engine does not read it as a template. Each check
reads the printed question and works the answer out from it: sizes in a table of entries,
the depth of a folder and where a path ends up.
"""

from __future__ import annotations

import posixpath
import re

from apcy.trainer.template import plain_text


def _block(q, kind: str) -> dict:
    (found,) = [block for block in q.passage if block["type"] == kind]
    return found


def _only(found: list):
    if len(found) != 1:
        raise ValueError(f"{len(found)} answers: {found}")
    return found[0]


def _s23(q) -> str:
    """The field whose entry is longer than its buffer."""
    rows = _block(q, "table")["rows"]
    name = _only([field for field, buffer, sent in rows if int(sent) > int(buffer)])
    return _only([i for i, c in q.options.items() if plain_text(c) == name])


def _s28(q) -> int:
    """One step up for each folder below the root."""
    folder = re.search(r"folder (/[\w/]*\w)", plain_text(q.passage))[1]
    return len(folder.strip("/").split("/"))


def _s29(q) -> str:
    """The path that resolves to somewhere outside the served folder."""
    folder = re.search(r"folder (/[\w/]*\w)", plain_text(q.passage))[1]

    def outside(path: str) -> bool:
        return not posixpath.normpath(posixpath.join(folder, path)).startswith(folder + "/")

    return _only([i for i, c in q.options.items() if outside(plain_text(c))])


CHECKS = {"s23": _s23, "s28": _s28, "s29": _s29}
