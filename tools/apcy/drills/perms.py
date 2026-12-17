"""Permission drills: string to digits, digits to string, applying `chmod`, and who may do what.

Every answer comes from `apcy.verify.helpers.permissions` (`decode`, `Mode`, `parse_mode_text`,
`chmod`). Only ordinary files with the nine basic permission bits are drawn: no special bits, no
directories, and every symbolic `chmod` clause names its classes, so the umask never matters.
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass

from apcy.drills.core import (
    Degenerate,
    Problem,
    arrange,
    fence,
    read_fence,
    strip_code,
)
from apcy.drills.pool import DEFAULT, Pool
from apcy.verify.helpers import permissions as pm

MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
MODE_COVERAGE = ("LO-5.2.D", "EK-5.2.D.2", "EK-5.2.D.3", "EK-5.2.D.4", "EK-5.2.D.6")
CHMOD_COVERAGE = ("LO-5.2.D", "EK-5.2.D.4", "EK-5.2.D.5", "EK-5.2.D.7")
ACCESS_COVERAGE = ("LO-5.2.D", "EK-5.2.D.1", "EK-5.2.D.2", "EK-5.2.D.3", "EK-5.2.D.4")
CLASSES = ("owner", "group", "other")


@dataclass(frozen=True)
class Listing:
    bits: int
    owner: str
    group: str
    size: int
    stamp: str
    name: str

    def line(self) -> str:
        return (
            f"{pm.Mode(self.bits).symbolic()} 1 {self.owner} {self.group} {self.size} "
            f"{self.stamp} {self.name}"
        )


def draw_listing(rng: random.Random, pool: Pool, bits: int, program: bool = False) -> Listing:
    names = pool.programs if program else pool.files
    stamp = f"{rng.choice(MONTHS)} {rng.randint(1, 28):2d} {rng.randint(7, 21):02d}:" + (
        f"{rng.randrange(60):02d}"
    )
    return Listing(
        bits,
        rng.choice(pool.accounts),
        rng.choice(pool.groups),
        rng.randint(120, 9800),
        stamp,
        rng.choice(names),
    )


def read_listing(line: str) -> tuple[pm.Decoded, list[str]]:
    """The decoded permission string of a long-listing line and the line's fields."""
    fields = line.split()
    return pm.decode(fields[0]), fields


def digits(bits: int) -> tuple[int, int, int]:
    return (bits >> 6) & 7, (bits >> 3) & 7, bits & 7


def from_digits(owner: int, group: int, other: int) -> int:
    return (owner << 6) | (group << 3) | other


def class_order_matters(bits: int) -> bool:
    """With three equal digits, reading the classes in the wrong order gives the right answer."""
    return len(set(digits(bits))) > 1


def weight_swap(digit: int) -> int:
    """The digit someone gets by weighting read 1 and execute 4 instead of 4 and 1."""
    return ((digit & 4) >> 2) | (digit & 2) | ((digit & 1) << 2)


def mode_mistakes(bits: int, rng: random.Random) -> list[int]:
    """Plausible wrong modes: classes reversed, read and execute weights swapped, write and execute
    confused in one class, one class taken from its neighbour, then random modes."""
    owner, group, other = digits(bits)
    found = [
        from_digits(other, group, owner),
        from_digits(weight_swap(owner), weight_swap(group), weight_swap(other)),
        from_digits(group, owner, other),
        from_digits(owner, other, group),
        from_digits(owner ^ 3 if owner & 3 in (1, 2) else owner ^ 1, group, other),
        from_digits(owner, group ^ 3 if group & 3 in (1, 2) else group ^ 2, other),
        from_digits(owner, group, other ^ 4),
    ]
    found.extend(rng.randrange(512) for _ in range(12))
    return found


def basic_mode(rng: random.Random) -> int:
    """Mostly modes a real file might have (each class holding no more than the one before it),
    sometimes any of the 512 modes, so careless class order still costs marks."""
    if rng.random() < 0.3:
        return rng.randrange(512)
    owner = rng.choice((4, 5, 6, 6, 7, 7))
    group = rng.choice([d for d in range(8) if d & owner == d])
    other = rng.choice([d for d in range(8) if d & group == d])
    return from_digits(owner, group, other)


# -- 1. permission string to digits ------------------------------------------------------------


@dataclass(frozen=True)
class ModeSpec:
    listing: Listing


def check_mode(spec: ModeSpec) -> None:
    if spec.listing.bits & 0o7000:
        raise Degenerate("special bits are out of scope")
    if not class_order_matters(spec.listing.bits):
        raise Degenerate("all three classes share one digit")


class PermStringToOctal:
    name = "perm-string-to-octal"
    title = "Permission string to digits"
    coverage = MODE_COVERAGE
    intro = (
        "Each problem prints one line of a long listing for an ordinary file. Read the nine "
        "permission letters as owner, group and others, and choose the three-digit numeric mode. "
        "Read is worth 4, write 2 and execute 1."
    )

    def __init__(self, pool: Pool = DEFAULT) -> None:
        self.pool = pool

    def draw(self, rng: random.Random) -> ModeSpec:
        return ModeSpec(draw_listing(rng, self.pool, basic_mode(rng)))

    def check(self, spec: ModeSpec) -> None:
        check_mode(spec)

    def pose(self, spec: ModeSpec, rng: random.Random) -> Problem:
        mode = pm.Mode(spec.listing.bits)
        options, key = arrange(
            rng,
            mode.octal,
            [pm.Mode(bits).octal for bits in mode_mistakes(mode.bits, rng)],
            lambda text: pm.parse_mode_text(text) == mode,
        )
        letters = mode.symbolic()[1:]
        return Problem(
            self.name,
            f"Which numeric mode gives `{spec.listing.name}` these permissions?",
            fence(spec.listing.line()),
            options,
            key,
            f"`{mode.octal}`",
            f"`{letters[0:3]}` is {mode.owner.digit}, `{letters[3:6]}` is {mode.group.digit} "
            f"and `{letters[6:9]}` is {mode.others.digit}, so the mode is `{mode.octal}`.",
        )

    def judge(self, problem: Problem) -> list[bool]:
        decoded, _ = read_listing(read_fence(problem.stimulus)[0])
        return [pm.parse_mode_text(strip_code(text)) == decoded.mode for text in problem.options]


# -- 2. digits to permission string ------------------------------------------------------------


class PermOctalToString:
    name = "perm-octal-to-string"
    title = "Digits to permission string"
    coverage = MODE_COVERAGE
    intro = (
        "Each problem gives the numeric mode of an ordinary file. Choose the permission string "
        "that a long listing would print for it, file-type dash included."
    )

    _STEM = re.compile(r"numeric mode `([0-7]{3})`")

    def __init__(self, pool: Pool = DEFAULT) -> None:
        self.pool = pool

    def draw(self, rng: random.Random) -> ModeSpec:
        return ModeSpec(draw_listing(rng, self.pool, basic_mode(rng)))

    def check(self, spec: ModeSpec) -> None:
        check_mode(spec)

    def pose(self, spec: ModeSpec, rng: random.Random) -> Problem:
        mode = pm.Mode(spec.listing.bits)
        options, key = arrange(
            rng,
            f"`{mode.symbolic()}`",
            [f"`{pm.Mode(bits).symbolic()}`" for bits in mode_mistakes(mode.bits, rng)],
            lambda text: pm.decode(strip_code(text)).mode == mode,
        )
        owner, group, other = digits(mode.bits)
        return Problem(
            self.name,
            f"`chmod {mode.octal} {spec.listing.name}` gives the file numeric mode "
            f"`{mode.octal}`. Which permission string does `ls -l` then show?",
            "",
            options,
            key,
            f"`{mode.symbolic()}`",
            f"{owner} is `{mode.owner.letters}`, {group} is `{mode.group.letters}` and {other} "
            f"is `{mode.others.letters}`, after the `-` of a regular file.",
        )

    def judge(self, problem: Problem) -> list[bool]:
        found = self._STEM.search(problem.stem)
        if not found:
            raise ValueError("stem gives no numeric mode")
        mode = pm.parse_mode_text(found[1])
        flags = []
        for text in problem.options:
            decoded = pm.decode(strip_code(text))
            flags.append(decoded.file_type == "-" and decoded.mode == mode)
        return flags


# -- 3. apply a chmod to a listing -------------------------------------------------------------

WHO = ("u", "g", "o", "a", "ug", "go", "uo")
LETTER_SETS = ("r", "w", "x", "rw", "rx", "wx", "rwx")


@dataclass(frozen=True)
class ChmodSpec:
    listing: Listing
    clauses: tuple[str, ...]

    @property
    def spec(self) -> str:
        return ",".join(self.clauses)


def draw_clause(rng: random.Random) -> str:
    op = rng.choice("+-+-=")
    letters = rng.choice(LETTER_SETS)
    if op == "=" and rng.random() < 0.2:
        letters = ""
    return f"{rng.choice(WHO)}{op}{letters}"


def clause_variants(clause: str) -> list[str]:
    """The clause as it is often misread: another class, the opposite sign, `=` read as `+`."""
    match = re.fullmatch(r"([ugoa]+)([-+=])([rwx]*)", clause)
    assert match
    who, op, letters = match.groups()
    found = [f"{other}{op}{letters}" for other in WHO if other != who]
    if op in "+-" and letters:
        found.insert(0, f"{who}{'-' if op == '+' else '+'}{letters}")
    if op == "=" and letters:
        found.insert(0, f"{who}+{letters}")
    return found


class ChmodApply:
    name = "chmod-apply"
    title = "Apply chmod to a listing"
    coverage = CHMOD_COVERAGE
    intro = (
        "Each problem shows a file's long listing and then one `chmod` command. Apply the command "
        "and choose the permission string a new listing would show. Clauses separated by commas "
        "apply left to right; `u`, `g`, `o` and `a` name owner, group, others and all three."
    )

    _COMMAND = re.compile(r"^\$ chmod (\S+) (\S+)$")

    def __init__(self, pool: Pool = DEFAULT) -> None:
        self.pool = pool

    def draw(self, rng: random.Random) -> ChmodSpec:
        clauses = tuple(draw_clause(rng) for _ in range(1 if rng.random() < 0.55 else 2))
        program = any("x" in clause for clause in clauses)
        return ChmodSpec(draw_listing(rng, self.pool, basic_mode(rng), program), clauses)

    def check(self, spec: ChmodSpec) -> None:
        if spec.listing.bits & 0o7000:
            raise Degenerate("special bits are out of scope")
        bits = spec.listing.bits
        for clause in spec.clauses:
            after = pm.chmod(bits, clause).bits
            if after == bits:
                raise Degenerate(f"clause {clause} changes nothing")
            bits = after
        if bits == spec.listing.bits:
            raise Degenerate("the command as a whole changes nothing")

    def result(self, spec: ChmodSpec) -> pm.Mode:
        return pm.chmod(spec.listing.bits, spec.spec)

    def pose(self, spec: ChmodSpec, rng: random.Random) -> Problem:
        start = pm.Mode(spec.listing.bits)
        result = self.result(spec)
        wrong: list[int] = [start.bits]
        for index, clause in enumerate(spec.clauses):
            for variant in clause_variants(clause):
                clauses = list(spec.clauses)
                clauses[index] = variant
                wrong.append(pm.chmod(start.bits, ",".join(clauses)).bits)
        if len(spec.clauses) > 1:
            wrong.append(pm.chmod(start.bits, spec.clauses[0]).bits)
            wrong.append(pm.chmod(start.bits, spec.clauses[-1]).bits)
        wrong.extend(mode_mistakes(result.bits, rng))
        options, key = arrange(
            rng,
            f"`{result.symbolic()}`",
            [f"`{pm.Mode(bits).symbolic()}`" for bits in wrong],
            lambda text: pm.decode(strip_code(text)).mode == result,
        )
        stimulus = fence(
            "\n".join(
                [
                    f"$ ls -l {spec.listing.name}",
                    spec.listing.line(),
                    f"$ chmod {spec.spec} {spec.listing.name}",
                ]
            )
        )
        steps = []
        bits = start.bits
        for clause in spec.clauses:
            bits = pm.chmod(bits, clause).bits
            steps.append(f"`{clause}` gives `{pm.Mode(bits).symbolic()}`")
        return Problem(
            self.name,
            f"Which permission string does `ls -l {spec.listing.name}` show after the command?",
            stimulus,
            options,
            key,
            f"`{result.symbolic()}`",
            f"Starting from `{start.symbolic()}`, " + ", then ".join(steps) + ".",
        )

    def judge(self, problem: Problem) -> list[bool]:
        lines = read_fence(problem.stimulus)
        decoded, _ = read_listing(lines[1])
        command = self._COMMAND.match(lines[2])
        if not command:
            raise ValueError("no chmod command")
        result = pm.chmod(decoded.mode, command[1], is_dir=decoded.file_type == "d")
        return [pm.decode(strip_code(text)).mode == result for text in problem.options]


# -- 4. who can do what to this file -----------------------------------------------------------

RIGHTS = ("read", "write", "execute")
SUBJECTS = {
    "owner": "`{owner}`, the file's owner",
    "group": "an account in group `{group}` that does not own the file",
    "other": "an account that neither owns the file nor belongs to group `{group}`",
}
ACTIONS = {"read": "read", "write": "change", "execute": "run"}
CLASS_SETS = {
    frozenset({"owner"}): "The owner only",
    frozenset({"group"}): "Group members only",
    frozenset({"other"}): "Other accounts only",
    frozenset({"owner", "group"}): "The owner and group members",
    frozenset({"owner", "other"}): "The owner and other accounts",
    frozenset({"group", "other"}): "Group members and other accounts",
    frozenset(CLASSES): "Every account",
    frozenset(): "No account",
}


def rights_text(triplet: pm.Triplet) -> str:
    held = [
        name for name, flag in zip(RIGHTS, (triplet.read, triplet.write, triplet.execute)) if flag
    ]
    if not held:
        return "No access"
    if len(held) == 1:
        return f"{held[0].capitalize()} only"
    if len(held) == 2:
        return f"{held[0].capitalize()} and {held[1]}"
    return "Read, write and execute"


def parse_rights(text: str) -> pm.Triplet:
    words = set(re.findall(r"read|write|execute", text.lower()))
    if text == "No access":
        return pm.Triplet(False, False, False)
    if not words:
        raise ValueError(f"not a set of rights: {text!r}")
    return pm.Triplet("read" in words, "write" in words, "execute" in words)


def triplet_of(decoded: pm.Decoded, cls: str) -> pm.Triplet:
    return {"owner": decoded.owner, "group": decoded.group, "other": decoded.others}[cls]


def holders(decoded: pm.Decoded, right: str) -> frozenset[str]:
    return frozenset(cls for cls in CLASSES if getattr(triplet_of(decoded, cls), right))


@dataclass(frozen=True)
class AccessSpec:
    listing: Listing
    shape: str  # "rights" (what can this account do) or "holders" (who can do this)
    subject: str  # a class for "rights", a right for "holders"


class FileAccess:
    name = "file-access"
    title = "Who can do what to this file"
    coverage = ACCESS_COVERAGE
    intro = (
        "Each problem shows one ordinary file in a long listing. An account that owns the file "
        "uses the owner triplet only; otherwise a member of the file's group uses the group "
        "triplet; everyone else uses the last triplet. Rights from different classes never add "
        "together. Execute on a program means running it."
    )

    _SUBJECT = re.compile(r"What can (.+) do to `[^`]+`\?")
    _HOLDERS = re.compile(r"Which accounts can (read|change|run) `[^`]+`\?")

    def __init__(self, pool: Pool = DEFAULT) -> None:
        self.pool = pool

    def draw(self, rng: random.Random) -> AccessSpec:
        shape = rng.choice(("rights", "rights", "holders"))
        subject = rng.choice(CLASSES) if shape == "rights" else rng.choice(RIGHTS)
        program = subject == "execute" or rng.random() < 0.3
        return AccessSpec(draw_listing(rng, self.pool, basic_mode(rng), program), shape, subject)

    def check(self, spec: AccessSpec) -> None:
        decoded = pm.decode(pm.Mode(spec.listing.bits).symbolic())
        if spec.listing.bits & 0o7000:
            raise Degenerate("special bits are out of scope")
        if spec.shape == "rights":
            mine = triplet_of(decoded, spec.subject)
            if all(triplet_of(decoded, cls) == mine for cls in CLASSES):
                raise Degenerate("every class has the same rights, so the class does not matter")
        else:
            if holders(decoded, spec.subject) in (frozenset(), frozenset(CLASSES)):
                raise Degenerate("every class answers the same way, so the class does not matter")

    def pose(self, spec: AccessSpec, rng: random.Random) -> Problem:
        decoded = pm.decode(pm.Mode(spec.listing.bits).symbolic())
        listing = spec.listing
        stimulus = fence(listing.line())
        if spec.shape == "rights":
            mine = triplet_of(decoded, spec.subject)
            others = [triplet_of(decoded, cls) for cls in CLASSES if cls != spec.subject]
            union = pm.Triplet(
                *(any(getattr(t, r) for t in [mine, *others]) for r in ("read", "write", "execute"))
            )
            wrong = [*others, union]
            wrong.extend(
                pm.Triplet(bool(v & 4), bool(v & 2), bool(v & 1)) for v in rng.sample(range(8), 8)
            )
            options, key = arrange(
                rng,
                rights_text(mine),
                [rights_text(t) for t in wrong],
                lambda text: parse_rights(text) == mine,
            )
            who = SUBJECTS[spec.subject].format(owner=listing.owner, group=listing.group)
            return Problem(
                self.name,
                f"What can {who} do to `{listing.name}`?",
                stimulus,
                options,
                key,
                rights_text(mine),
                f"That account uses the {spec.subject} triplet `{mine.letters}`.",
            )
        right = spec.subject
        correct = holders(decoded, right)
        wrong_sets = [frozenset(CLASSES) - correct, frozenset(CLASSES), frozenset()]
        wrong_sets.extend(correct ^ {cls} for cls in CLASSES)  # one class too many or too few
        wrong_sets.extend(rng.sample(list(CLASS_SETS), len(CLASS_SETS)))
        options, key = arrange(
            rng,
            CLASS_SETS[correct],
            [CLASS_SETS[frozenset(s)] for s in wrong_sets],
            lambda text: text == CLASS_SETS[correct],
        )
        letters = pm.Mode(listing.bits).symbolic()[1:]
        return Problem(
            self.name,
            f"Which accounts can {ACTIONS[right]} `{listing.name}`?",
            stimulus,
            options,
            key,
            CLASS_SETS[correct],
            f"The {right} position is set in "
            + (", ".join(cls for cls in CLASSES if cls in correct))
            + f" of `{letters[0:3]} {letters[3:6]} {letters[6:9]}`.",
        )

    def judge(self, problem: Problem) -> list[bool]:
        decoded, fields = read_listing(read_fence(problem.stimulus)[0])
        owner, group = fields[2], fields[3]
        asked = self._SUBJECT.search(problem.stem)
        if asked:
            who = asked[1]
            for cls, template in SUBJECTS.items():
                if who == template.format(owner=owner, group=group):
                    mine = triplet_of(decoded, cls)
                    return [parse_rights(text) == mine for text in problem.options]
            raise ValueError(f"unknown subject {who!r}")
        action = self._HOLDERS.search(problem.stem)
        if not action:
            raise ValueError("unknown question")
        right = next(name for name, verb in ACTIONS.items() if verb == action[1])
        names = {text: cls for cls, text in CLASS_SETS.items()}
        return [names[text] == holders(decoded, right) for text in problem.options]
