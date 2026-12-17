"""Ordinary file modes only. The leading '-' is a file type in the listings."""

import re
from random import Random

from apcy.drills.model import Drill, Solution, require, unique
from apcy.verify.helpers import permissions as perm


def mode(rng: Random) -> perm.Mode:
    return perm.Mode(rng.randrange(0o1000))


def check_mode(value: perm.Mode) -> None:
    require(len(set(value.octal)) > 1, "identical permission classes")


def contributions(text: str) -> str:
    sums = [
        "+".join(n for n, char in zip("421", text[i : i + 3]) if char != "-") or "0"
        for i in (0, 3, 6)
    ]
    return " / ".join(sums)


def letters(text: str) -> Solution:
    value = perm.parse_mode_text(text)
    require(text == value.octal and len(text) == 3, "expected three octal digits")
    check_mode(value)
    result = value.symbolic()[1:]
    require(perm.decode(result).mode == value, "failed mode round trip")
    return Solution(result, contributions(result))


def digits(text: str) -> Solution:
    value = perm.decode(text).mode
    require(text == value.symbolic()[1:] and len(value.octal) == 3, "expected nine rwx bits")
    check_mode(value)
    return Solution(value.octal, contributions(text))


def change(rng: Random) -> str:
    if rng.randrange(3):
        who = rng.choice(("u", "g", "o", "ug", "go", "a"))
        spec = who + rng.choice("+-") + rng.choice(("r", "w", "x", "rw", "rx", "wx"))
    else:
        spec = mode(rng).octal
    return f"{mode(rng).symbolic()}  FILE     chmod {spec} FILE"


def after_change(text: str) -> Solution:
    listing, file, command, spec, target = text.split()
    before = perm.decode(listing).mode
    require((file, command, target) == ("FILE", "chmod", "FILE"), "wrong file or command")
    require(listing == before.symbolic() and before.bits <= 0o777, "expected a regular file")
    require(bool(re.fullmatch(r"[0-7]{3}|(?:[ugo]|ug|go|a)[+-][rwx]{1,2}", spec)), "bad mode")
    after = perm.chmod(before, spec)
    require(before != after, "unchanged mode")
    check_mode(after)
    return Solution(after.symbolic(), f"{before.octal} → {after.octal}")


def access(rng: Random) -> str:
    owner, other = rng.sample(range(1001, 2000), 2)
    group, first, second = rng.sample(range(101, 900), 3)
    member = rng.choice((group, first))
    uid, gid = rng.choice(((owner, member), (other, group), (other, first)))
    groups = sorted((gid, second))
    return (
        f"File {mode(rng).symbolic()}  UID {owner}  GID {group}\n"
        f"Caller UID {uid}  groups {groups[0]} {groups[1]}"
    )


def rights(text: str) -> Solution:
    match = re.fullmatch(
        r"File (-[rwx-]{9})  UID ([1-9]\d*)  GID (\d+)\n"
        r"Caller UID ([1-9]\d*)  groups (\d+) (\d+)",
        text,
    )
    require(match is not None, "invalid access record")
    listing, owner, group, caller, *groups = match.groups()
    bits = perm.decode(listing)
    require(len(set(bits.mode.octal)) == 3, "access classes must differ")
    name, chosen = unique(
        (name, triplet)
        for applies, name, triplet in (
            (caller == owner, "owner", bits.owner),
            (caller != owner and group in groups, "group", bits.group),
            (caller != owner and group not in groups, "other", bits.others),
        )
        if applies
    )
    actions = [
        word
        for word, enabled in (
            ("read", chosen.read),
            ("write", chosen.write),
            ("execute", chosen.execute),
        )
        if enabled
    ]
    return Solution(f"{name} — {', '.join(actions) or 'none'}", chosen.letters)


FILES = {
    "numeric-to-string": Drill(
        "From octal to letters",
        "Write nine permission characters for each octal mode. Omit the file type. "
        "Keep owner, group and other in that order.",
        lambda rng: mode(rng).octal,
        letters,
    ),
    "string-to-numeric": Drill(
        "From letters to octal",
        "Convert each set of nine permission characters to three octal digits. "
        "Keep any leading zero.",
        lambda rng: mode(rng).symbolic()[1:],
        digits,
    ),
    "chmod": Drill(
        "Track a mode change",
        "The first two fields show the current mode and a placeholder for a regular file. "
        "Predict the ten-character mode after the displayed change, including the file type. "
        "Work on paper.",
        change,
        after_change,
    ),
    "file-access": Drill(
        "Which rights apply?",
        "For each regular binary file, name the class that applies to the caller "
        "(owner, group or other). List every right it grants in read, write, execute order, "
        "or write none. The groups shown include all memberships. Use standard mode bits "
        "alone, with no privileges or other restrictions.",
        access,
        rights,
    ),
}
