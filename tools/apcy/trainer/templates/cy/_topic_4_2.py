"""Machine checks for the written questions of cy-4-2.

Each check works out the answer again from what the question prints: its tables, lists, log and the
rule that it states.
"""

from __future__ import annotations

import re

from apcy.trainer.template import plain_text

_DEPRECATED = ("MD5", "SHA-1", "NTHash")
_KINDS = {
    "password": "knowledge",
    "PIN": "knowledge",
    "fingerprint": "biometric",
    "token": "possession",
    "security question": "knowledge",
    "network": "location",
}
_WORDS = {"three": 3, "four": 4, "five": 5, "six": 6, "eight": 8}


def _blocks(q, kind: str) -> list[dict]:
    return [block for block in q.passage if block["type"] == kind]


def _one(found: list, what: str):
    if len(found) != 1:
        raise ValueError(f"{len(found)} {what} fit")
    return found[0]


def _option(q, text: str) -> str:
    """The one option that reads ``text``."""
    found = [i for i, content in q.options.items() if plain_text(content) == text]
    return _one(found, f"options reading {text!r}")


def _rows(q) -> list[list[str]]:
    return _one(_blocks(q, "table"), "tables")["rows"]


def _items(q) -> list[str]:
    return _one(_blocks(q, "list"), "lists")["items"]


def _s11(q) -> str:
    """The service whose function is deprecated."""
    return _option(q, _one([name for name, used in _rows(q) if used in _DEPRECATED], "services"))


def _s12(q) -> int:
    """Bits of the digest over bits a hexadecimal digit."""
    bits, per = re.search(
        r"gives (\d+) bits, and each hexadecimal digit stands for (\d+)", plain_text(q.passage)
    ).groups()
    return int(bits) // int(per)


def _s26(q) -> str:
    """The record that the table's function, salt and length all cover."""
    story = plain_text(q.passage)
    function = re.search(r"table built for (\w+)", story)[1]
    longest = _WORDS[re.search(r"up to (\w+) small letters", story)[1]]
    hit = []
    for user, stored, made in _rows(q):
        used, salting = stored.split(", ")
        if used == function and salting == "unsalted" and int(made.split()[0]) <= longest:
            hit.append(user)
    return _option(q, _one(hit, "records"))


def _s35(q) -> int:
    """The number of different kinds of factor among the checks listed."""
    kinds = set()
    for entry in _items(q):
        kinds.add(_one([kind for word, kind in _KINDS.items() if word in entry], "kinds"))
    return len(kinds)


def _s37(q) -> str:
    """The option that is further back than the history reaches."""
    story = plain_text(q.passage)
    reach = _WORDS[re.search(r"current password and the (\w+) used before it", story)[1]]
    used = [entry.split()[0] for entry in _items(q)]
    allowed = used[reach + 1 :]
    return _option(q, _one([name for name in allowed], "passwords"))


def _s38(q) -> str:
    """The entry that meets the printed complexity rule."""
    shortest = int(re.search(r"at least (\d+) characters", plain_text(q.passage))[1])
    hit = [
        number
        for number, entry in enumerate(_items(q), 1)
        if len(entry) >= shortest
        and re.search(r"[A-Z]", entry)
        and re.search(r"[a-z]", entry)
        and re.search(r"\d", entry)
        and re.search(r"[^A-Za-z0-9]", entry)
    ]
    return _option(q, f"Entry {_one(hit, 'entries')}")


def _s40(q) -> int:
    """The limit less the run of failures since the last success."""
    limit = _WORDS[re.search(r"after (\w+) failed sign-ins in a row", plain_text(q.passage))[1]]
    run = 0
    for row in _one(_blocks(q, "log"), "logs")["rows"]:
        run = 0 if row["text"].endswith("ok") else run + 1
        if run >= limit:
            raise ValueError("the account is already locked")
    return limit - run


def _s41(q) -> str:
    """The server with a value outside the printed standard."""
    story = plain_text(q.passage)
    length = int(re.search(r"at least (\d+) characters", story)[1])
    low, high = map(int, re.search(r"history of (\d+) to (\d+)", story).groups())
    first, last = map(int, re.search(r"lockout after (\d+) to (\d+)", story).groups())
    networked = re.search(r"Staff sign in to (.+?) over the network", story)[1].split(" and ")
    hit = []
    for server, one, two in _rows(q):
        characters, history = map(int, one.split(", "))
        lock, expiry = two.split(", ")
        meets = characters >= length and low <= history <= high and expiry == "none"
        if server in networked:
            meets = meets and lock.isdigit() and first <= int(lock) <= last
        if not meets:
            hit.append(server)
    return _option(q, _one(hit, "servers"))


def _s44(q) -> str:
    """Count each rule's passwords and order the sites by it."""
    sizes = []
    for number, entry in enumerate(_items(q), 1):
        length = int(entry.split()[0])
        choices = int(re.search(r"(\d+) choices each", entry)[1])
        sizes.append((choices**length, number))
    return _option(q, ", ".join(str(number) for _, number in sorted(sizes, reverse=True)))


def _s14(q) -> str:
    """The site's file arrived as the site holds it, and is not the maker's."""
    value = dict(_rows(q))
    maker, site, held = (
        value["the maker’s page"],
        value["the download site"],
        value["the garage’s file"],
    )
    if not (held == site != maker):
        raise ValueError("the values do not show a different file on the site")
    return _option(q, "The site holds a file that differs from the maker’s release")


def _s19(q) -> str:
    """The changed bytes whose total is the stored one."""

    def numbers(text: str) -> list[int]:
        return [int(part) for part in text.split()]

    held = numbers(_one(_blocks(q, "code"), "code blocks")["text"])
    fits = [
        ident
        for ident, content in q.options.items()
        if numbers(plain_text(content)) != held and sum(numbers(plain_text(content))) == sum(held)
    ]
    return _one(fits, "files")


def _s25(q) -> str:
    """The account with a common password and nothing else asked for."""
    hit = [n for n, word, token in _rows(q) if "common" in word and token == "no"]
    return _option(q, _one(hit, "accounts"))


def _s30(q) -> str:
    """The calls where the score's verdict differs from who was speaking."""
    needed = int(re.search(r"a score of (\d+) or more", plain_text(q.passage))[1])
    wrong = [
        claimed
        for claimed, speaker, score in _rows(q)
        if (int(score) >= needed) != speaker.startswith(claimed)
    ]
    return _option(q, " and ".join(wrong))


def _s36(q) -> int:
    """The sign-ins with the right password from the office's time zone."""
    return sum(word == "right" and zone == "office" for _, word, zone in _rows(q))


def _s39(q) -> str:
    """The accounts with a sign that the password is out."""
    out = [
        entry.split(":")[0] for entry in _items(q) if "leaked list" in entry or "fake page" in entry
    ]
    return _option(q, " and ".join(out))


CHECKS = {
    "s11": _s11,
    "s12": _s12,
    "s14": _s14,
    "s19": _s19,
    "s25": _s25,
    "s26": _s26,
    "s30": _s30,
    "s35": _s35,
    "s36": _s36,
    "s37": _s37,
    "s38": _s38,
    "s39": _s39,
    "s40": _s40,
    "s41": _s41,
    "s44": _s44,
}
