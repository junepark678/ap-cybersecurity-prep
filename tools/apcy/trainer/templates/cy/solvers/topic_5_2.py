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


POLICY = (
    r".+ gives each account the most that any of its groups allows, and edit includes read\. A "
    r"deny row for any one of its groups blocks that folder\. With no row there is no access\."
)
WORTH = {"read": {"read"}, "edit": {"read", "edit"}}


def _policy(q: Printed):
    """The accounts' groups, the rule rows and the sentences after the policy."""
    intro, *tail = [block["text"] for block in q.stem if block["type"] == "paragraph"]
    if not re.fullmatch(POLICY, intro):
        raise ValueError("unknown rule for combining groups")
    accounts, rules = [block for block in q.stem if block["type"] == "table"]
    if accounts["columns"] != ["Account", "Groups"] or rules["columns"] != [
        "Group",
        "Folder",
        "Access",
    ]:
        raise ValueError("unknown tables")
    members = {who: set(held.split(", ")) for who, held in accounts["rows"]}
    rows = {(group, folder): word for group, folder, word in rules["rows"]}
    if len(members) != len(accounts["rows"]) or len(rows) != len(rules["rows"]):
        raise ValueError("an account or a row is listed twice")
    if set(rows.values()) - {"read", "edit", "deny"}:
        raise ValueError("unknown access word")
    return members, rows, tail


def _may(rows: dict, groups: set, folder: str) -> set:
    """The rights left after adding up every allowing row and striking out on a deny."""
    words = [word for (group, at), word in rows.items() if group in groups and at == folder]
    if "deny" in words:
        return set()
    return set().union(*(WORTH[word] for word in words))


def _all(rows: dict, groups: set) -> set:
    return {(folder, right) for _, folder in rows for right in _may(rows, groups, folder)}


def _claimed(word: str) -> set:
    return {"no access": set(), "read": {"read"}, "edit": {"read", "edit"}}[word]


def groups(q: Printed) -> list[str]:
    members, rows, tail = _policy(q)
    said, question = tail
    options = [(identifier, plain_text(content)) for identifier, content in q.options]
    if question == "Which of these accounts can edit it?":
        folder = re.fullmatch(r"The folder in question is (\w+)\.", said)[1]
        if {words for _, words in options} - set(members):
            raise ValueError("an option is not a listed account")
        return [i for i, who in options if "edit" in _may(rows, members[who], folder)]
    if question.startswith("Which line gives that account's access"):
        asked = r"Work out what (\w+) gets in (\w+) and in (\w+)"
        if question == "Which line gives that account's access?":
            who, first, second = re.fullmatch(rf"{asked}\.", said).groups()
            held = members[who]
        elif question == "Which line gives that account's access after the change?":
            added, group, who, first, second = re.fullmatch(
                rf"(\w+) is then added to (\w+)\. {asked} after that\.", said
            ).groups()
            if added != who or group in members[who] or group not in {g for g, _ in rows}:
                raise ValueError("the change does not fit the tables")
            held = members[who] | {group}
        else:
            raise ValueError(f"unknown question: {question}")
        right = []
        for identifier, words in options:
            word = "(no access|read|edit)"
            a, b = re.fullmatch(rf"{first}: {word}\. {second}: {word}\.", words).groups()
            if _claimed(a) == _may(rows, held, first) and _claimed(b) == _may(rows, held, second):
                right.append(identifier)
        return right
    if question != "Which group should the account join?":
        raise ValueError(f"unknown question: {question}")
    ((who, held),) = members.items()
    folder = re.fullmatch(
        rf"{who} needs to read (\w+), not edit it\. Nothing else about the account's "
        r"access may change\.",
        said,
    )[1]
    if (folder, "read") in _all(rows, held):
        raise ValueError("the account reads it already")
    goal = _all(rows, held) | {(folder, "read")}
    listed = {group for group, _ in rows}
    works = []
    for identifier, words in options:
        if words == "No single group does that":
            continue
        if words not in listed or words in held:
            raise ValueError(f"not a group to join: {words}")
        if _all(rows, held | {words}) == goal:
            works.append(identifier)
    return works or [i for i, words in options if words == "No single group does that"]
