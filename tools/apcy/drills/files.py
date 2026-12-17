"""Ordinary file modes. A leading dash in a long listing denotes a regular file."""

import re
from random import Random

from apcy.drills.model import Drill, Solution, require, unique
from apcy.verify.helpers import permissions as perm

USERS = ("mvale", "nbell", "lneri", "aflint", "ngrey", "rmori", "ksoto", "orenn")
GROUPS = ("archive", "loans", "events", "editors")
CLASSES = ("owner", "group", "other")
ACTIONS = ("read", "write", "execute")
CONVERSIONS = ("LO-5.2.D", "EK-5.2.D.2", "EK-5.2.D.3", "EK-5.2.D.6")


def mode(rng: Random, *, conversion: bool = False) -> perm.Mode:
    # Mix typical decreasing access with the full range, including leading zeroes.
    if rng.randrange(7 if conversion else 2):
        return perm.Mode(rng.randrange(0o1000))
    owner = rng.choice((4, 5, 6, 7))
    group = rng.randrange(8) & owner
    other = rng.randrange(8) & group
    return perm.Mode((owner << 6) | (group << 3) | other)


def check_mode(value: perm.Mode) -> None:
    require(len(set(value.octal)) > 1, "identical permission classes")


def listing(rng: Random, *, conversion: bool = False) -> str:
    owner, group = rng.choice(USERS), rng.choice(GROUPS)
    size = rng.randrange(512, 9800)
    stamp = f"Jun {rng.randint(1, 28):2} {rng.randrange(24):02}:{rng.randrange(60):02}"
    bits = mode(rng, conversion=conversion)
    return f"{bits.symbolic()} 1 {owner} {group} {size} {stamp} lessons.bin"


def read_listing(line: str) -> perm.Mode:
    bits, links, owner, group, size, month, day, clock, name = line.split()
    require(links == "1" and size.isdigit() and name == "lessons.bin", "invalid listing")
    value = perm.decode(bits).mode
    require(bits == value.symbolic() and value.bits <= 0o777, "expected a regular file")
    check_mode(value)
    return value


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
    value = read_listing(text)
    return Solution(value.octal, contributions(value.symbolic()[1:]), value.octal)


def change(rng: Random) -> str:
    def clause() -> str:
        who = rng.choice(("u", "g", "o", "ug", "go", "a"))
        op = rng.choice("++--=")
        rights = rng.choice(("r", "w", "x", "rw", "rx", "wx"))
        return who + op + rights

    if rng.randrange(8) == 0:
        spec = mode(rng).octal
    else:
        spec = ",".join(clause() for _ in range(rng.choice((1, 2, 2))))
    return f"{listing(rng)}\nchmod {spec} lessons.bin"


def after_change(text: str) -> Solution:
    line, command = text.splitlines()
    before = read_listing(line)
    verb, spec, target = command.split()
    require(verb == "chmod" and target == line.split()[-1], "wrong file or command")
    clauses = spec.split(",")
    require(
        bool(re.fullmatch(r"[0-7]{3}", spec))
        or all(re.fullmatch(r"(?:[ugo]|ug|go|a)[+=-][rwx]{1,2}", part) for part in clauses),
        "bad mode",
    )
    after = perm.chmod(before, spec)
    require(before != after, "unchanged mode")
    check_mode(after)
    if len(clauses) > 1:
        for i in range(len(clauses)):
            shorter = ",".join(clauses[:i] + clauses[i + 1 :])
            require(perm.chmod(before, shorter) != after, "redundant clause")
    changed = [
        name for name, left, right in zip(CLASSES, before.octal, after.octal) if left != right
    ]
    return Solution(
        f"{after.symbolic()} — {', '.join(changed)}",
        f"{before.octal} → {after.octal}",
        f"{before.octal} {spec}",
    )


def access(rng: Random) -> str:
    line = listing(rng)
    if rng.randrange(3) == 0:
        return f"{line}\nWhich classes can {rng.choice(ACTIONS)}?"
    owner, group = line.split()[2:4]
    other = rng.choice([user for user in USERS if user != owner])
    first, second = rng.sample([g for g in GROUPS if g != group], 2)
    caller, member = rng.choice(
        ((owner, rng.choice((first, group))), (other, group), (other, first))
    )
    memberships = " ".join(sorted((member, second)))
    return f"{line}\nCaller {caller}  groups {memberships}"


def rights(text: str) -> Solution:
    line, query = text.splitlines()
    mode = read_listing(line)
    owner, group = line.split()[2:4]
    require(len(set(mode.octal)) == 3, "access classes must differ")
    triplets = dict(zip(CLASSES, (mode.owner, mode.group, mode.others)))
    inverse = re.fullmatch(r"Which classes can (read|write|execute)\?", query)
    if inverse:
        action = inverse[1]
        allowed = [name for name, bits in triplets.items() if getattr(bits, action)]
        require(0 < len(allowed) < 3, "right must distinguish classes")
        reason = " / ".join(triplet.letters for triplet in triplets.values())
        return Solution(", ".join(allowed), reason, f"{mode.octal} {action}")

    match = re.fullmatch(r"Caller (\w+)  groups (\w+) (\w+)", query)
    require(match is not None, "invalid caller")
    caller, *groups = match.groups()
    name = unique(
        name
        for name, applies in (
            ("owner", caller == owner),
            ("group", caller != owner and group in groups),
            ("other", caller != owner and group not in groups),
        )
        if applies
    )
    chosen = triplets[name]
    actions = [word for word in ACTIONS if getattr(chosen, word)]
    reason = chosen.letters
    if caller == owner and group in groups:
        reason += " (owner takes precedence over group)"
    return Solution(f"{name} — {', '.join(actions) or 'none'}", reason, f"{mode.octal} {name}")


FILES = {
    "numeric-to-string": Drill(
        "From octal to letters",
        "Write nine permission characters for each octal mode. Omit the file type. "
        "Keep owner, group and other in that order.",
        lambda rng: mode(rng, conversion=True).octal,
        letters,
        CONVERSIONS,
    ),
    "string-to-numeric": Drill(
        "From letters to octal",
        "Read each long listing. Skip the first dash (regular file) and convert the nine "
        "permission characters to three octal digits. Keep any leading zero.",
        lambda rng: listing(rng, conversion=True),
        digits,
        (*CONVERSIONS, "EK-5.2.D.4"),
    ),
    "chmod": Drill(
        "Track a mode change",
        "Work on paper. Each long listing precedes a successful chmod. Give the new "
        "ten-character mode including the file type, then name every class whose "
        "permissions changed in owner, group, other order.\n\n"
        "A number replaces all nine bits. Read comma-separated changes from left to right. "
        "For the named classes (u owner, g group, o other, a all), + adds rights, "
        "− removes them and = replaces the triplet with exactly the listed rights.",
        change,
        after_change,
        ("LO-5.2.D", "EK-5.2.D.4", "EK-5.2.D.5", "EK-5.2.D.6", "EK-5.2.D.7"),
    ),
    "file-access": Drill(
        "Which rights apply?",
        "For a named caller, give the applicable class and all its rights in read, "
        "write, execute order, or write none. The groups shown include all memberships. "
        "For a question about a single right, list every class that grants it in owner, "
        "group, other order. Use only the displayed mode bits of this regular binary file. "
        "Assume no special privileges or other restrictions.",
        access,
        rights,
        ("LO-5.2.D", "EK-5.2.D.1", "EK-5.2.D.2", "EK-5.2.D.3", "EK-5.2.D.4"),
    ),
}
