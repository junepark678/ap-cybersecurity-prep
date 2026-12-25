"""Topic 5.2: ports of the four file permission drills.

The drill draws each problem and supplies the key; solvers/topic_5_2.py proves it from the print.
"""

from __future__ import annotations

from random import Random

from apcy.drills.files import CLASSES, FILES, USERS
from apcy.trainer import distract
from apcy.trainer.template import Draft, Reject, Short, Template, code, paragraph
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
]
