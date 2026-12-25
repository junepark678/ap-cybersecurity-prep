"""Permissions worked out by adding 4, 2 and 1 over the printed text.

Imports nothing that made a key: no apcy.drills, no apcy.verify.
"""

from __future__ import annotations

import re
from itertools import combinations

from apcy.trainer.template import Printed, plain_text

WEIGHTS = (("r", 4), ("w", 2), ("x", 1))
CLASSES = ("owner", "group", "other")


def _listing(line: str) -> tuple[list[set[str]], str, str]:
    """The rights of each class, the owner and the group of one long listing."""
    mode, _, owner, group = line.split()[:4]
    if len(mode) != 10 or mode[0] != "-":
        raise ValueError(f"not a regular file: {mode}")
    rights = []
    for start in (1, 4, 7):
        found = set()
        for offset, (letter, _) in enumerate(WEIGHTS):
            char = mode[start + offset]
            if char == letter:
                found.add(letter)
            elif char != "-":
                raise ValueError(f"unexpected {char} in {mode}")
        rights.append(found)
    return rights, owner, group


def _triplet(rights: set[str]) -> str:
    return "".join(letter if letter in rights else "-" for letter, _ in WEIGHTS)


def _for_digit(digit: str) -> set[str]:
    """The one set of rights whose weights add up to the digit."""
    (found,) = [
        {letter for letter, _ in chosen}
        for size in range(4)
        for chosen in combinations(WEIGHTS, size)
        if sum(weight for _, weight in chosen) == int(digit)
    ]
    return found


def _block(q: Printed) -> str:
    (text,) = [block["text"] for block in q.stem if block["type"] == "code"]
    return text


def letters(q: Printed) -> str:
    mode = _block(q)
    if not re.fullmatch(r"[0-7]{3}", mode):
        raise ValueError("expected three octal digits")
    return "".join(_triplet(_for_digit(digit)) for digit in mode)


def digits(q: Printed) -> str:
    rights, _, _ = _listing(_block(q))
    return "".join(
        str(sum(weight for letter, weight in WEIGHTS if letter in held)) for held in rights
    )


def change(q: Printed) -> str:
    line, command = _block(q).splitlines()
    rights, _, _ = _listing(line)
    match = re.fullmatch(r"chmod (\S+) \S+", command)
    spec = match[1]
    if re.fullmatch(r"[0-7]{3}", spec):
        rights = [_for_digit(digit) for digit in spec]
    else:
        for clause in spec.split(","):
            who, sign, letters_ = re.fullmatch(r"([ugoa]+)([-+=])([rwx]+)", clause).groups()
            for index, name in enumerate("ugo"):
                if name not in who and "a" not in who:
                    continue
                if sign == "+":
                    rights[index] = rights[index] | set(letters_)
                elif sign == "-":
                    rights[index] = rights[index] - set(letters_)
                else:
                    rights[index] = set(letters_)
    return "-" + "".join(map(_triplet, rights))


def _classes(words: str) -> set[str]:
    """The classes an option names: "group alone", or "owner, group and other"."""
    one = r"(?:owner|group|other)"
    if not re.fullmatch(rf"{one} alone|{one}(?:, {one})* and {one}", words):
        raise ValueError(f"not a list of classes: {words}")
    return set(re.findall(one, words))


def access(q: Printed):
    lines = _block(q).splitlines()
    rights, owner, group = _listing(lines[0])
    if len(lines) == 1:
        question = q.stem[0]["text"]
        action = re.match(r"Which classes have (read|write|execute) permission ", question)[1]
        names = {
            name for name, held in zip(CLASSES, rights) if action[:1].replace("e", "x") in held
        }
        return [i for i, content in q.options if _classes(plain_text(content)) == names]
    words = lines[1].split()
    if words[0] != "Caller" or words[2] != "groups":
        raise ValueError("expected a caller and their groups")
    caller, groups = words[1], words[3:]
    # A table of who the caller is: the first row that is true decides.
    table = ((caller == owner, 0), (group in groups, 1), (True, 2))
    return _triplet(rights[next(index for applies, index in table if applies)])
