"""Topic 5.2: ports of the four file permission drills, and access through group membership.

The drill draws each port's problem and supplies the key. The group tables are drawn here: what
a few groups give, what a deny row takes away, and what joining one more group changes.
solvers/topic_5_2.py proves every key from the print.
"""

from __future__ import annotations

from random import Random

from apcy.drills.files import CLASSES, FILES, USERS
from apcy.trainer import distract
from apcy.trainer.template import (
    Choices,
    Draft,
    Option,
    Reject,
    Short,
    Template,
    code,
    paragraph,
    table,
)
from apcy.trainer.templates.cy._drill import drawn, local
from apcy.trainer.templates.cy.solvers import topic_5_2 as solvers
from apcy.verify.helpers import permissions as perm

SKILL = "cy-5-2"
# Unit 5's accounts and file names, from registry/scenarios.yaml.
ACCOUNTS = ("vocampo", "tnkosi", "rtanabe", "falbrecht", "srao", "cbrandt", "jreyes", "aeze")
NAMES = dict(zip(USERS, ACCOUNTS, strict=True))
DOCUMENT, SCRIPT = "report.pdf", "nightly-backup.sh"
# The classes a mode can grant one right to, as the drill writes them.
ANSWERS = ("owner", "group", "other", "owner, group", "owner, other", "group, other")
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line
# Modes built from read alone or read with others are the everyday ones.
EVERYDAY = set("04567")

SWAPPED = "This swaps group and other. The order is owner, group, other."
REVERSED = "This takes the classes from other to owner. The first is always the owner's."
WEIGHTS = "This counts execute as 4 and read as 1. Read is 4, write is 2 and execute is 1."


def _swap(groups: list[str]) -> list[str]:
    return [groups[0], groups[2], groups[1]]


def _thirds(letters: str) -> list[str]:
    return [letters[:3], letters[3:6], letters[6:]]


def _filed(text: str, runs: bool) -> str:
    """The drill's file under a unit name: a script where someone runs it, else a document."""
    return text.replace("lessons.bin", SCRIPT if runs else DOCUMENT)


def _everyday(digits: str) -> bool:
    return set(digits) <= EVERYDAY


@local(NAMES)
def letters(rng: Random, level: str) -> Draft:
    mode, solution = drawn(
        rng,
        FILES["numeric-to-string"],
        lambda text, _: _everyday(text) == (level == "easy"),
    )
    key = solution.answer
    parts = _thirds(key)
    backwards = "".join(
        "".join(c if c == "-" else "rwx"["xwr".index(c)] for c in p[::-1]) for p in parts
    )
    return Draft(
        stem=[
            paragraph(
                "Write the nine permission characters for this octal mode. Leave out the file "
                "type and keep owner, group and other in that order."
            ),
            code(mode),
        ],
        answer=Short(
            key,
            "Nine characters, like rw-r--r--",
            distract.near(
                key,
                [
                    ("".join(_swap(parts)), SWAPPED),
                    (backwards, WEIGHTS),
                    ("".join(parts[::-1]), REVERSED),
                ],
            ),
        ),
        explanation=(
            f"Each digit is a sum of read 4, write 2 and execute 1: {solution.reason}. "
            f"In owner, group, other order that gives {key}."
        ),
        identity=mode,
    )


@local(NAMES)
def digits(rng: Random, level: str) -> Draft:
    listing, solution = drawn(
        rng,
        FILES["string-to-numeric"],
        lambda _, found: _everyday(found.answer) == (level == "easy"),
    )
    key = solution.answer
    whole = listing.split()[0]
    listing = _filed(listing, "x" in whole)
    shifted = "".join(
        str(sum(w for c, w in zip(whole[i : i + 3], (4, 2, 1)) if c != "-")) for i in (0, 3, 6)
    )
    flipped = "".join(str(int(f"{int(d):03b}"[::-1], 2)) for d in key)
    return Draft(
        stem=[
            paragraph("Give the three-digit octal mode of this file. Keep any leading zero."),
            code(listing),
        ],
        answer=Short(
            key,
            "Three digits, like 640",
            distract.near(
                key,
                [
                    ("".join(_swap(list(key))), SWAPPED),
                    (
                        shifted,
                        "This starts at the file type. Skip the first character, then group "
                        "the permissions in threes.",
                    ),
                    (flipped, WEIGHTS),
                    (key[::-1], REVERSED),
                ],
            ),
            keyboard="decimal",
        ),
        explanation=(
            f"Skip the file type, then add read 4, write 2 and execute 1 in each triplet: "
            f"{solution.reason}, so the mode is {key}."
        ),
        identity=key,
    )


def _chmod_level(text: str) -> str:
    spec = text.splitlines()[1].split()[1]
    if "," in spec:
        return "hard"
    if spec.isdigit() or "=" in spec or spec.startswith("a") or spec[1] in "ugo":
        return "medium"
    return "easy"


def _chmod_mistakes(before: perm.Mode, spec: str) -> list[tuple[str, str]]:
    """What the listing shows after each likely misreading of the command."""
    if spec.isdigit():
        readings = [
            ("".join(_swap(list(spec))), SWAPPED),
            (spec[::-1], REVERSED),
            ("".join(str(int(f"{int(d):03b}"[::-1], 2)) for d in spec), WEIGHTS),
        ]
    else:
        clauses = spec.split(",")
        readings = []
        if len(clauses) > 1:
            readings += [
                (clauses[0], "Only the first change was made. Apply each one, left to right."),
                (clauses[1], "Only the second change was made. Apply each one, left to right."),
            ]
        if "=" in spec:
            readings.append(
                (
                    spec.replace("=", "+"),
                    "= replaces the whole triplet. This added the rights and kept the old ones.",
                )
            )
        if "+" in spec:
            readings.append(
                (spec.replace("+", "="), "+ only adds rights. This replaced the whole triplet.")
            )
        if "-" in spec:
            readings.append(
                (spec.replace("-", "="), "- removes rights. This set the triplet to them instead.")
            )
        swapped = ",".join(
            part[: _op(part)].translate(str.maketrans("go", "og")) + part[_op(part) :]
            for part in clauses
        )
        readings.append((swapped, "This changes the wrong class: g is group and o is other."))
        readings.append(
            (
                ",".join("a" + part[_op(part) :] for part in clauses),
                "This changes every class. Only the classes named before the sign change.",
            )
        )
    unchanged = before.symbolic()
    as_listed = "This is the mode as listed, before the command. The command does change it."
    # A misreading that happens to change nothing shows the listed mode, and is told as that.
    found = [(perm.chmod(before, reading).symbolic(), why) for reading, why in readings]
    found = [(mode, as_listed if mode == unchanged else why) for mode, why in found]
    found.append((unchanged, as_listed))
    return found


def _op(clause: str) -> int:
    return next(i for i, char in enumerate(clause) if char in "+-=")


@local(NAMES)
def change(rng: Random, level: str) -> Draft:
    text, solution = drawn(rng, FILES["chmod"], lambda found, _: _chmod_level(found) == level)
    listing, command = text.splitlines()
    spec = command.split()[1]
    before = perm.decode(listing.split()[0]).mode
    key = solution.answer.split(" ")[0]
    after = perm.decode(key).mode
    text = _filed(text, "x" in listing.split()[0] + key)
    how = (
        "A number replaces all nine bits."
        if spec.isdigit()
        else "u is the owner, g the group, o others and a all. + adds, - removes and = replaces."
    )
    return Draft(
        stem=[
            paragraph(
                "The chmod command below succeeds on the listed file. Give the file's new "
                "ten-character mode, including the file type."
            ),
            code(text),
        ],
        answer=Short(
            key,
            "Ten characters, like -rw-r--r--",
            distract.near(key, _chmod_mistakes(before, spec)),
        ),
        explanation=f"{how} The mode goes from {before.octal} to {after.octal}, which is {key}.",
        identity=solution.identity,
    )


# The precedence traps: the class that applies lacks a right that a later class grants.
TRAPS = ("owner in the group", "owner outside the group", "group member")


def _caller(text: str) -> str:
    """ "easy", "medium", or which of the TRAPS a file-access problem sets."""
    line, query = text.splitlines()
    if query.startswith("Which classes"):
        return "easy"
    owner, group = line.split()[2:4]
    _, caller, _, *groups = query.split()
    applies = 0 if caller == owner else 1 if group in groups else 2
    letters = line.split()[0][1:]
    held = [{c for c in letters[i : i + 3] if c != "-"} for i in (0, 3, 6)]
    if not set().union(*held[applies + 1 :]) - held[applies]:
        return "medium"
    if applies == 1:
        return "group member"
    return "owner in the group" if group in groups else "owner outside the group"


def _names(classes: tuple[str, ...]) -> str:
    if len(classes) == 1:
        return f"{classes[0]} alone"
    return f"{', '.join(classes[:-1])} and {classes[-1]}"


def _who_holds(line: str, action: str, answer: str) -> Draft:
    mode = perm.decode(line.split()[0]).mode
    triplets = dict(zip(CLASSES, (mode.owner, mode.group, mode.others)))
    key = tuple(answer.split(", "))
    mirrored = {"owner": "other", "group": "group", "other": "owner"}
    swapped = {"owner": "owner", "group": "other", "other": "group"}

    def ordered(chosen) -> tuple[str, ...]:
        return tuple(name for name in CLASSES if name in chosen)

    def why(chosen: tuple[str, ...]) -> str:
        said = [
            f"The triplet for {name} is {triplets[name].letters}, with no {action} permission."
            for name in chosen
            if name not in key
        ]
        said += [
            f"This misses {name}, whose triplet {triplets[name].letters} has {action} permission."
            for name in key
            if name not in chosen
        ]
        return " ".join(said)

    likely = [ordered({mirrored[n] for n in key}), ordered({swapped[n] for n in key})]
    likely.append(ordered(set(CLASSES) - set(key)))
    others = [("owner",), ("group",), ("other",), ("owner", "group"), ("owner", "other")]
    others.append(("group", "other"))
    return Draft(
        stem=[
            paragraph(
                f"Which classes have {action} permission on this regular file? "
                "Use only the mode shown."
            ),
            code(line),
        ],
        answer=distract.choices(
            key,
            [(chosen, why(chosen)) for chosen in (*likely, *others) if chosen],
            why=f"The {_names(key).removesuffix(' alone')} "
            + ("triplet is the one" if len(key) == 1 else "triplets are the ones")
            + f" with the {action} letter.",
            show=_names,
        ),
        explanation=(
            "After the file type the triplets are owner "
            f"{mode.owner.letters}, group {mode.group.letters}, other {mode.others.letters}."
        ),
        identity=f"{mode.octal} {action}",
    )


@local(NAMES)
def access(rng: Random, level: str) -> Draft:
    wanted = rng.choice(TRAPS) if level == "hard" else level
    # Easy: draw which classes are the answer first, or the owner alone would be it half the time.
    held = rng.choice(ANSWERS) if level == "easy" else None
    text, solution = drawn(
        rng,
        FILES["file-access"],
        lambda found, result: _caller(found) == wanted and held in (None, result.answer),
    )
    line, query = text.splitlines()
    if level == "easy":
        action = query.rstrip("?").split()[-1]
        return _who_holds(_filed(line, "x" in line.split()[0]), action, solution.answer)
    runs = "x" in line.split()[0]
    line, text = _filed(line, runs), _filed(text, runs)
    mode = perm.decode(line.split()[0]).mode
    triplets = dict(zip(CLASSES, (mode.owner, mode.group, mode.others)))
    applies = solution.answer.split(" ")[0]
    key = triplets[applies].letters
    owner, group = line.split()[2:4]
    caller = query.split()[1]
    reasons = {
        "owner": f"These are the owner's rights, and {caller} is not the owner.",
        "group": "These are the group's rights. The owner triplet comes first for the owner."
        if caller == owner
        else f"These are the group's rights, and {caller} is not in {group}.",
        "other": "These are the rights for others. They apply only to a caller who is neither "
        "the owner nor in the group.",
    }
    mistakes = [(t.letters, reasons[name]) for name, t in triplets.items() if name != applies]
    union = "".join(c if any(c in t.letters for t in triplets.values()) else "-" for c in "rwx")
    mistakes.append((union, "Rights of different classes never add up. Exactly one class applies."))
    if key == "---" and len({m for m, _ in mistakes} - {key}) < 2:
        raise Reject("too little to tell apart")
    owns = f"{caller} owns the file, so the owner triplet applies"
    why = {
        "owner": f"{owns} even though they are in {group}"
        if group in query.split()[3:]
        else f"{owns}, whatever the other triplets grant",
        "group": f"{caller} is not the owner but is in {group}, so the group triplet applies",
        "other": f"{caller} is neither the owner nor in {group}, so the triplet for other applies",
    }[applies]
    return Draft(
        stem=[
            paragraph(
                "Which permissions apply to this caller for the regular file below? The groups "
                "shown are all of the caller's groups. Answer with three characters."
            ),
            code(text),
        ],
        answer=Short(key, "Three characters, like r-x", distract.near(key, mistakes)),
        explanation=f"{why}: {key}.",
        identity=solution.identity,
    )


# -- access through groups ---------------------------------------------------------

# Unit 5's organizations in registry/scenarios.yaml.
PLACES = (
    "Rookery Lane Insurance",
    "Plumtree Aquarium",
    "Dunmarrow Savings",
    "Elverstone Institute",
    "Skylarking Games",
    "Briarcombe Care Home",
    "Wexmoor Transit Depot",
    "Juniperfold Studios",
)
MEMBERS = (*ACCOUNTS, "lsorensen", "dkeane", "ptehrani", "mgreco")
GROUPS = ("clerks", "billing", "audit", "temps", "leads", "interns", "support", "finance")
FOLDERS = ("Claims", "Payroll", "Reports", "Rosters", "Designs")
POLICY = (
    "gives each account the most that any of its groups allows, and edit includes read. A deny "
    "row for any one of its groups blocks that folder. With no row there is no access."
)
NOTHING, READ, EDIT = 0, 1, 2
GRANT = {READ: "read", EDIT: "edit"}
LEVEL_WORDS = ("no access", "read", "edit")
# A rule table: what each (group, folder) row says.
Rows = dict[tuple[str, str], str]


def _access(rows: Rows, groups, folder: str) -> int:
    held = [rows[group, folder] for group in groups if (group, folder) in rows]
    if "deny" in held:
        return NOTHING
    return max((EDIT if word == "edit" else READ for word in held), default=NOTHING)


def _group_tables(rng: Random, members: dict[str, list[str]], rows: Rows) -> list[dict]:
    listed = sorted(rows, key=lambda row: (GROUPS.index(row[0]), FOLDERS.index(row[1])))
    return [
        table(("Account", "Groups"), [(who, ", ".join(held)) for who, held in members.items()]),
        table(("Group", "Folder", "Access"), [(g, f, rows[g, f]) for g, f in listed]),
    ]


def _why_access(rows: Rows, who: str, groups: list[str], folder: str) -> str:
    """What an account's rows for one folder come to."""
    held = [(group, rows[group, folder]) for group in groups if (group, folder) in rows]
    if not held:
        return f"No group of {who} has a row for {folder}, so there is no access."
    said = " and ".join(f"{group} says {word}" for group, word in held)
    got = _access(rows, groups, folder)
    end = "a deny row blocks it" if "deny" in dict(held).values() else f"{who} can {GRANT[got]}"
    return f"For {folder}, {said}: {end}."


def _who_can_edit(rng: Random, level: str) -> Draft:
    """Which of four accounts can edit a folder."""
    folder, other = rng.sample(FOLDERS, 2)
    groups = rng.sample(GROUPS, 6)
    edits, reads, elsewhere, denies, plain, spare = groups
    rows: Rows = {
        (edits, folder): "edit",
        (reads, folder): "read",
        (elsewhere, other): "edit",
        (plain, other): "read",
    }
    if level == "easy":
        rows[spare, folder] = "read"
        wanted = {
            "key": [edits, rng.choice((reads, elsewhere, plain))],
            "read": [reads, rng.choice((elsewhere, plain))],
            "other": [elsewhere, plain],
            "spare": [spare, rng.choice((elsewhere, plain))],
        }
    else:
        rows[denies, folder] = "deny"
        wanted = {
            "key": [edits, rng.choice((reads, elsewhere, plain))],
            "denied": [edits, denies],
            "read": [reads, spare],
            "other": [elsewhere, rng.choice((reads, plain))],
        }
        if rng.random() < 0.5:
            rows[spare, folder] = "read"
    names = rng.sample(MEMBERS, 4)
    who = dict(zip(wanted, names))
    members = {who[kind]: rng.sample(held, len(held)) for kind, held in wanted.items()}
    order = rng.sample(list(members), 4)
    members = {name: members[name] for name in order}
    for name, held in members.items():
        if (_access(rows, held, folder) == EDIT) != (name == who["key"]):
            raise Reject("not one editor")

    options = []
    for kind, name in who.items():
        held = members[name]
        said = _why_access(rows, name, held, folder)
        if kind == "key":
            options.append(Option(name, said, True))
            continue
        trap = None
        if kind == "denied":
            said, trap = f"{said} A deny row wins over an edit row.", "gut-over-rule"
        elif kind == "other" and any((g, other) in rows and rows[g, other] == "edit" for g in held):
            said = f"{said} Its edit row is for {other}."
        elif _access(rows, held, folder) == READ:
            said = f"{said} Reading is not editing."
        options.append(Option(name, said, False, trap))
    return Draft(
        stem=[
            paragraph(f"{rng.choice(PLACES)} {POLICY}"),
            *_group_tables(rng, members, rows),
            paragraph(f"The folder in question is {folder}."),
            paragraph("Which of these accounts can edit it?"),
        ],
        answer=Choices(tuple(options)),
        explanation=_why_access(rows, who["key"], members[who["key"]], folder),
        identity=f"edit {level} {sorted(rows.items())} {sorted(wanted.values())}",
    )


def _slips(rows: Rows, held: list[str], joined: str, folder: str) -> dict[str, int]:
    """What each misreading gives for a folder. ``joined`` is the group just added, if any."""
    after = [*held, *([joined] if joined else [])]
    everyone = [word for (_, f), word in rows.items() if f == folder and word != "deny"]
    without = {key: word for key, word in rows.items() if word != "deny"}
    own = [_access(rows, [g], folder) for g in after if (g, folder) in rows]
    found = {
        "anyone": max((EDIT if w == "edit" else READ for w in everyone), default=NOTHING),
        "nodeny": _access(without, after, folder),
        "first": _access(rows, after[:1], folder),
        "strict": min(own, default=NOTHING),
    }
    if joined:
        found["before"] = _access(rows, held, folder)
        found["replaced"] = _access(rows, [joined], folder)
    return found


ACCESS_SLIPS = {
    "nodeny": "That passes over the deny row.",
    "before": "That leaves out the group just joined.",
    "replaced": "That reads the new group alone, but the old ones still count.",
    "first": "That stops at the first group listed.",
    "strict": "That takes the weakest row, and the rule gives the most.",
    "anyone": "That counts a row for a group the account is not in.",
}
# The misreadings a level's wrong lines come from, the likeliest explanation first.
USABLE = {
    "easy": ("first", "anyone"),
    "medium": ("nodeny", "first", "strict", "anyone"),
    "hard": ("nodeny", "before", "replaced", "strict"),
}


def _two_folders(rng: Random, level: str) -> Draft:
    """What one account gets in two folders, at the hard level after it joins one more group.
    Each option pairs one claim for each folder."""
    who = rng.choice(MEMBERS)
    *folders, third = rng.sample(FOLDERS, 3)
    words = ("read", "edit") if level == "easy" else ("read", "edit", "edit", "deny")
    for attempt in range(12000):
        # Drawn first, for each folder: the two levels offered, then which of them is true. Some
        # pairs of answers cannot be had from any table, so they are drawn again now and then.
        if attempt % 1500 == 0:
            offered = [rng.choice(((0, 1), (0, 2), (1, 2))) for _ in folders]
            truth = [rng.choice(pair) for pair in offered]
            claimed = [pair[0] if pair[1] == got else pair[1] for pair, got in zip(offered, truth)]
        chosen = rng.sample(GROUPS, 4)
        mine, joined, outside = chosen[:2], chosen[2] if level == "hard" else "", chosen[3]
        after = [*mine, *([joined] if joined else [])]
        rows: Rows = {}
        for group in [*after, outside]:
            for folder in (*folders, third):
                if rng.random() < 0.5:
                    rows[group, folder] = rng.choice(words)
        if not any(g == outside for g, _ in rows) or len(rows) < 3:
            continue
        if [_access(rows, after, f) for f in folders] != truth:
            continue
        # At the medium level a deny row stands for one of the two folders, for a group of the
        # account or for another: whose row it is has to be looked up.
        if level == "medium" and not any(
            rows.get((g, f)) == "deny" for g, f in rows if f in folders
        ):
            continue
        # Joining must matter in one of the two folders.
        if joined and truth == [_access(rows, mine, f) for f in folders]:
            continue
        slips = [_slips(rows, mine, joined, f) for f in folders]
        how = [
            [name for name in USABLE[level] if found[name] == wrong]
            for found, wrong in zip(slips, claimed)
        ]
        if all(how):
            break
    else:
        raise Reject("no table leads to these options")
    others = rng.choice([m for m in MEMBERS if m != who])
    second = rng.sample([g for g in GROUPS if g != outside], 1)
    members = {who: mine, others: [outside, *second]}
    members = {name: members[name] for name in rng.sample(list(members), 2)}
    why = [_why_access(rows, who, after, folder) for folder in folders]

    def words_for(levels) -> str:
        return " ".join(f"{f}: {LEVEL_WORDS[n]}." for f, n in zip(folders, levels))

    options = [Option(words_for(truth), " ".join(why), True)]
    for picked in ((0,), (1,), (0, 1)):
        levels = [claimed[i] if i in picked else truth[i] for i in (0, 1)]
        said = " ".join(f"{why[i]} {ACCESS_SLIPS[how[i][0]]}" for i in picked)
        against = any(how[i][0] in ("nodeny", "strict") for i in picked)
        options.append(Option(words_for(levels), said, False, "gut-over-rule" if against else None))
    asked = f"Work out what {who} gets in {folders[0]} and in {folders[1]}"
    if joined:
        tail = [
            paragraph(f"{who} is then added to {joined}. {asked} after that."),
            paragraph("Which line gives that account's access after the change?"),
        ]
    else:
        tail = [paragraph(f"{asked}."), paragraph("Which line gives that account's access?")]
    return Draft(
        stem=[
            paragraph(f"{rng.choice(PLACES)} {POLICY}"),
            *_group_tables(rng, members, rows),
            *tail,
        ],
        answer=Choices(tuple(options)),
        explanation=" ".join(why),
        identity=f"two {level} {sorted(rows.items())} {after} {folders}",
    )


JOIN_QUESTION = "Which group should the account join?"
NO_JOIN = "No single group does that"


def _everything(rows: Rows, groups) -> dict[str, int]:
    return {folder: _access(rows, groups, folder) for folder in FOLDERS}


def _random_rows(rng: Random, groups: list[str], folders: list[str], words) -> Rows:
    rows: Rows = {}
    for group in groups:
        for folder in rng.sample(folders, rng.choice((1, 2, 2))):
            rows[group, folder] = rng.choice(words)
    return rows


def _changed(before: dict, after: dict) -> str:
    """In words, how one set of access differs from another."""
    said = [
        f"{folder} goes from {LEVEL_WORDS[before[folder]]} to {LEVEL_WORDS[after[folder]]}"
        for folder in FOLDERS
        if before[folder] != after[folder]
    ]
    return " and ".join(said) if said else "nothing changes"


def _join(rng: Random) -> Draft:
    who = rng.choice(MEMBERS)
    # Drawn first: one of the three groups offered does it, or none does; whether the group that
    # does has a second row; how many of the wrong ones also have a read row for the folder; and,
    # where none does it, whether a deny the account already has is the reason.
    works = rng.random() < 0.75
    two_rows = rng.random() < 0.75
    readers = rng.choice((1, 2)) if works else rng.choice((1, 2, 3))
    blocked = not works and rng.random() < 0.5
    for _ in range(20000):
        folders = rng.sample(FOLDERS, 3)
        wanted = folders[0]
        groups = rng.sample(GROUPS, 5)
        held, offered = groups[:2], groups[2:]
        rows = _random_rows(rng, groups, folders, ("read", "read", "edit", "edit", "deny"))
        before = _everything(rows, held)
        if before[wanted] != NOTHING:
            continue
        deny = any(rows.get((group, wanted)) == "deny" for group in held)
        if not works and deny != blocked:
            continue
        goal = {**before, wanted: READ}
        after = {group: _everything(rows, [*held, group]) for group in offered}
        right = [group for group in offered if after[group] == goal]
        if len(right) != int(works):
            continue
        if works and (sum(g == right[0] for g, _ in rows) == 2) != two_rows:
            continue
        if sum(rows.get((g, wanted)) == "read" for g in offered if g not in right) != readers:
            continue
        break
    else:
        raise Reject("no table gives this answer")
    members = {who: held}

    def told(group: str) -> str:
        said = f"Joining {group}: {_changed(before, after[group])}."
        if after[group][wanted] == EDIT:
            return f"{said} Reading was all that was asked for."
        if after[group] != goal and after[group][wanted] == READ:
            return f"{said} Only {wanted} was to change."
        if after[group][wanted] != NOTHING:
            return said
        if any(rows.get((g, wanted)) == "deny" for g in held):
            return f"{said} A deny row the account already has still blocks {wanted}."
        if rows.get((group, wanted)) == "deny":
            return f"{said} Its row for {wanted} is a deny."
        return f"{said} It has no row for {wanted}."

    if works:
        key = right[0]
        options = [Option(key, told(key), True)]
        options += [Option(g, told(g)) for g in offered if g != key]
        options.append(Option(NO_JOIN, f"One does. {told(key)}"))
        explanation = told(key)
    else:
        explanation = " ".join(told(g) for g in offered)
        if blocked:
            holder = next(g for g in held if rows.get((g, wanted)) == "deny")
            explanation = (
                f"{who} is in {holder}, which denies {wanted}. A deny blocks the folder "
                "whatever the account joins."
            )
        options = [Option(NO_JOIN, explanation, True)]
        options += [Option(g, told(g)) for g in offered]
    return Draft(
        stem=[
            paragraph(f"{rng.choice(PLACES)} {POLICY}"),
            *_group_tables(rng, members, rows),
            paragraph(
                f"{who} needs to read {wanted}, not edit it. Nothing else about the account's "
                "access may change."
            ),
            paragraph(JOIN_QUESTION),
        ],
        answer=Choices(tuple(options)),
        explanation=explanation,
        identity=f"join {sorted(rows.items())} {held} {sorted(offered)} {wanted}",
    )


def groups(rng: Random, level: str) -> Draft:
    # The form is drawn first, so that each takes about half of its level.
    second = rng.random() < 0.5
    if level == "hard":
        return _two_folders(rng, level) if second else _join(rng)
    return (_two_folders if second else _who_can_edit)(rng, level)


def _template(key: str, levels: tuple[str, ...], draw, solve, seconds: int, drill: str):
    return Template(
        key,
        1,
        levels,
        draw,
        solve,
        est_seconds=seconds,
        lo=("5.2.D",),
        code="2.D",
        drill=drill,
        author=AUTHOR,
    )


TEMPLATES = [
    _template("t1", ("easy", "medium"), letters, solvers.letters, 30, "numeric-to-string"),
    _template("t2", ("easy", "medium"), digits, solvers.digits, 30, "string-to-numeric"),
    _template("t3", ("easy", "medium", "hard"), change, solvers.change, 60, "chmod"),
    _template("t4", ("easy", "medium", "hard"), access, solvers.access, 45, "file-access"),
    Template(
        "t5",
        1,
        ("easy", "medium", "hard"),
        groups,
        solvers.groups,
        est_seconds={"easy": 45, "medium": 70, "hard": 100},
        lo=("5.2.C",),
        code="2.C",
        author=AUTHOR,
    ),
]
