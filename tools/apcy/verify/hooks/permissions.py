"""Permission recipes."""

from __future__ import annotations

import re
from dataclasses import dataclass

from apcy.verify.helpers import permissions as perm
from apcy.verify.items import ParsedItem, Run, flatten_runs
from apcy.verify.registry import hook

DEFAULT_UMASK = 0o022

# Flags that do not change the mode. `-w` and `-x` are modes (remove write, remove execute), not
# flags, and so is whatever follows a bare `--`. Any other `--option` (`--reference=f`) changes
# what the command means and is not supported.
_SHORT_FLAGS = re.compile(r"-[Rvcf]+")
_LONG_FLAGS = {"--recursive", "--verbose", "--changes", "--silent", "--quiet"}
_CHMOD_WORD = re.compile(r"\bchmod\b")
_ARGUMENT = re.compile(r"[ \t]+(\S+)")
_PUNCTUATION = ".,;:?!)"

_LISTING_TYPED = re.compile(r"(?<![-\w])([-dlcbps])([-rwxsStT]{9})(?![-\w])")
_LISTING_BARE = re.compile(r"(?<![-\w])[-rwxsStT]{9}(?![-\w])")
# A bare octal is a mode only right after the word `mode` or `permissions` (`has mode 640`,
# `mode is 0644`, `permissions: 750`), and never when a unit follows (`mode 1024 bytes`).
_AFTER_MODE = re.compile(
    r"\b(?:mode|permissions?)(?:\s+(?:is|was|are|of|to|=|set\s+to|currently|now))*\s*[:=]?\s*"
    r"([0-7]{3,4})(?!\w)(?!\.\d)(?!\s+(?:bytes?|[kmg]b|kib|mib|lines?|characters?|files?)\b)",
    re.IGNORECASE,
)
# In a code block a bare octal must be a line of its own (`640`, `mode: 0640`).
_OCTAL_LINE = re.compile(r"[ \t]*(?:mode\s*[:=]?\s*)?([0-7]{3,4})[ \t]*", re.IGNORECASE)
_UMASK_WORD = re.compile(r"\bumask\b", re.IGNORECASE)
_UMASK_VALUE = re.compile(
    r"\bumask(?:\s+(?:is|was|of|to|set\s+to|=)|\s*[:=])*\s*([0-7]{3,4})(?!\w)(?!\.\d)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Command:
    """The one `chmod` command printed: its mode argument and where the command lies."""

    spec: str
    span: range


def find_command(text: str) -> Command:
    """The single `chmod [flags] [--] <mode> ...` command in the text.

    Flags that leave the mode alone are skipped; a bare `--` ends the options, so `chmod -- -w f`
    has the mode `-w`. An unsupported option, a missing mode, or more than one chmod command is
    an error: the hook never guesses which command the question means.
    """
    commands = []
    for word in _CHMOD_WORD.finditer(text):
        position, options_ended = word.end(), False
        while True:
            found = _ARGUMENT.match(text, position)
            if not found:
                raise perm.ChmodError("`chmod` is printed with no mode after it")
            token, position = found.group(1).rstrip(_PUNCTUATION), found.end()
            if not options_ended:
                if token == "--":
                    options_ended = True
                    continue
                if _SHORT_FLAGS.fullmatch(token) or token in _LONG_FLAGS:
                    continue
                if token.startswith("--"):
                    raise perm.ChmodError(f"chmod option {token!r} is not supported")
            break
        commands.append(Command(token, range(word.start(), position)))
    if not commands:
        raise perm.ChmodError("no `chmod <mode>` command is printed with the question")
    if len(commands) > 1:
        raise perm.ChmodError(f"{len(commands)} chmod commands are printed; print exactly one")
    return commands[0]


def printed_umask(text: str) -> int:
    """The umask the question prints (`umask 000`, `umask is 0027`), or the default 022.

    A umask that is mentioned but not written as octal digits (`umask -S`, `umask u=rwx`), or two
    different values, is an error.
    """
    values: dict[int, str] = {}
    for word in _UMASK_WORD.finditer(text):
        found = _UMASK_VALUE.match(text, word.start())
        if not found:
            raise perm.ChmodError(
                "the umask is mentioned but no octal value (`umask 022`) follows it"
            )
        value = int(found.group(1), 8)
        if value > 0o777:
            raise perm.ChmodError(f"umask {found.group(1)} is out of range")
        values[value] = found.group(1)
    if len(values) > 1:
        raise perm.ChmodError(
            f"{len(values)} different umasks are printed ({', '.join(values.values())}); "
            "print exactly one"
        )
    return next(iter(values), DEFAULT_UMASK)


def start_mode(
    command: Command, text: str, spans: list[tuple[int, int, Run]]
) -> tuple[perm.Mode, bool]:
    """The starting mode and whether it is a directory's, from the printed material only.

    Listings (`-rw-r-----`, `drwxr-x---` or nine letters) are looked for first. Only when none is
    printed is a bare octal accepted, and then only right after the word `mode` or `permissions`,
    or as a line of its own in a code block (a date such as 2026 or a size such as `1024` bytes is
    never a mode). The chmod argument itself is not a starting mode. More than one distinct
    candidate is a defect of the question.
    """
    listings: dict[tuple[str, int], str] = {}
    for found in _LISTING_TYPED.finditer(text):
        mode = perm.decode(found.group(0)).mode
        listings[(found.group(1), mode.bits)] = found.group(0)
    for found in _LISTING_BARE.finditer(text):
        mode = perm.decode(found.group(0)).mode
        listings[("-", mode.bits)] = found.group(0)
    if listings:
        if len(listings) > 1:
            raise perm.ChmodError(
                f"{len(listings)} different starting listings are printed "
                f"({', '.join(listings.values())}); print exactly one"
            )
        ((kind, bits),) = listings
        return perm.Mode(bits), kind == "d"
    candidates: dict[int, str] = {}
    for start, _, run in spans:
        if run.kind != "codeblock":
            continue
        offset = 0
        for line in run.text.splitlines(keepends=True):
            found = _OCTAL_LINE.fullmatch(line.rstrip("\r\n"))
            if found and start + offset + found.start(1) not in command.span:
                candidates[int(found.group(1), 8)] = found.group(1)
            offset += len(line)
    for found in _AFTER_MODE.finditer(text):
        if found.start(1) in command.span:
            continue
        candidates[int(found.group(1), 8)] = found.group(1)
    if not candidates:
        raise perm.ChmodError("no starting mode is printed with the question")
    if len(candidates) > 1:
        raise perm.ChmodError(
            f"{len(candidates)} possible starting modes are printed "
            f"({', '.join(candidates.values())}); print exactly one"
        )
    ((bits, _),) = candidates.items()
    return perm.Mode(bits), False


@hook("permissions.chmod-result")
def chmod_result(item: ParsedItem) -> list[bool]:
    """The question prints a long-listing line or mode (`-rw-r----- 1 ...` or `640`) and a
    `chmod <mode>` command; each option gives a resulting mode as nine letters, a listing line or
    octal digits. The option satisfied is the mode after the command.

    The start mode is the one printed listing; with no listing it is the one bare octal written
    right after the word `mode` or `permissions` or alone on a line of a code block. Two different
    candidates is a finding. A directory listing (type letter `d`) makes `X` and the special bits
    behave as for directories. `chmod -R`, `-v`, `-c` and `-f` are skipped and `--` ends the
    options (`chmod -- -w f` has the mode `-w`); another option, or a second chmod command, is a
    finding. A symbolic mode with no who letter depends on the umask: the question's `umask 000`
    (octal, written once) is used, and with none printed the usual 022.
    """
    text, spans = flatten_runs(item.printed_runs())
    command = find_command(text)
    umask = printed_umask(text)
    start, is_dir = start_mode(command, text, spans)
    result = perm.chmod(start, command.spec, is_dir=is_dir, umask=umask)
    flags = []
    for option in item.options:
        found = perm.find_mode(option.text)
        flags.append(found is not None and found.bits == result.bits)
    return flags


@hook("permissions.group-access")
def group_access(item: ParsedItem) -> list[bool]:
    """Check read and write access for a non-owner in the group of both files."""
    question = re.fullmatch(
        r"The account ([a-z][a-z0-9_-]*) belongs to ([a-z][a-z0-9_-]*) and owns neither file\. "
        r"Based on these Linux permissions, what access does \1 have\?",
        item.stem_text,
    )
    if not question or len(item.stimulus) != 1 or item.stimulus[0].get("type") != "code":
        raise perm.ChmodError("expected a non-owner group question with one listing")
    account, group = question.groups()
    rows = item.stimulus[0]["text"].splitlines()
    if len(rows) != 2:
        raise perm.ChmodError("expected two regular files")

    rights = {}
    for row in rows:
        fields = row.split()
        if len(fields) != 9 or not re.fullmatch(r"-[rwx-]{9}", fields[0]):
            raise perm.ChmodError("expected a plain regular file listing without ACL markers")
        mode, owner, file_group, name = fields[0], fields[2], fields[3], fields[-1]
        if owner == account or file_group != group:
            raise perm.ChmodError("the listing contradicts the account's group or ownership")
        if name in rights or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name):
            raise perm.ChmodError("expected distinct simple filenames")
        rights[name] = perm.decode(mode).group

    choices = {
        "Read both files without editing either.": set(),
        "Read and edit both listed files.": set(rights),
        **{f"Read both files and edit {name}.": {name} for name in rights},
    }
    if {option.text for option in item.options} != choices.keys():
        raise perm.ChmodError("expected each write-access choice once for the listed files")
    readable = all(bits.read for bits in rights.values())
    writable = {name for name, bits in rights.items() if bits.write}
    return [readable and choices[option.text] == writable for option in item.options]


@hook("permissions.owner-execute")
def owner_execute(item: ParsedItem) -> list[bool]:
    """Evaluate each proposed symbolic change without running a command."""
    question = re.fullmatch(
        r"After an audit, the owner alone should retain execute permission "
        r"on the file ([A-Za-z0-9_-]+\.sh)\. "
        r"The group and others must keep read access\. Which symbolic command does this "
        r"without changing any other permissions\?",
        item.stem_text,
    )
    if not question or len(item.stimulus) != 1 or item.stimulus[0].get("type") != "code":
        raise perm.ChmodError("expected a single script listing and an owner-execution question")
    filename = question[1]
    lines = item.stimulus[0]["text"].splitlines()
    if len(lines) != 2 or not lines[0].endswith(f"$ ls -l {filename}"):
        raise perm.ChmodError("expected ls -l for the named script")
    fields = lines[1].split()
    if len(fields) != 9 or fields[-1] != filename or not re.fullmatch(r"-[rwx-]{9}", fields[0]):
        raise perm.ChmodError("expected one plain regular file with the stated name")
    if not lines[0].startswith(f"{fields[2]}@"):
        raise perm.ChmodError("the command prompt must identify the file owner")
    original = perm.decode(fields[0]).mode
    if not (original.group.read and original.others.read):
        raise perm.ChmodError("the listing must already permit group and other reads")
    if not original.owner.execute:
        raise perm.ChmodError("the owner must already have execute permission to retain it")
    desired = original.bits & ~0o011
    flags = []
    for option in item.options:
        command = re.fullmatch(r"chmod ([ugoa]+[=+-][rwx]+) " + re.escape(filename), option.text)
        if not command:
            raise perm.ChmodError("expected a symbolic chmod command for the listed script")
        flags.append(perm.chmod(original, command[1]).bits == desired)
    return flags


_REMAINING_TASK = re.compile(
    r"An audit requires that the owner alone can run or change the file "
    r"([A-Za-z0-9_-]+\.sh), while the group and others keep read access\. "
    r"The technician listed the file and then ran the chmod command shown without listing "
    r"the file again\. Which follow-up entry should the technician record to complete the "
    r"requirement\?"
)
_REMAINING_ENTRY = re.compile(
    r"(The owner|The group|Others|Group and others) can (still|no longer) (read|change|run) "
    r"the file; (remove|restore) (the owner's|the group's|their) (read|write|execute) "
    r"permission\."
)
_ENTRY_CLASSES = {"The owner": "u", "The group": "g", "Others": "o", "Group and others": "go"}
_ENTRY_POSSESSIVE = {"u": "the owner's", "g": "the group's", "o": "their", "go": "their"}
_ENTRY_ABILITY = {"read": "read", "change": "write", "run": "execute"}
_ENTRY_LETTER = {"read": "r", "write": "w", "execute": "x"}


def _triplets(mode: perm.Mode, classes: str) -> list[perm.Triplet]:
    return [{"u": mode.owner, "g": mode.group, "o": mode.others}[c] for c in classes]


def _meets_owner_alone(mode: perm.Mode) -> bool:
    """The owner can run and change the file; the group and others can only read it."""
    reader = perm.Triplet(read=True, write=False, execute=False)
    return (
        mode.owner.write and mode.owner.execute and mode.group == reader and mode.others == reader
    )


@hook("permissions.remaining-change")
def remaining_change(item: ParsedItem) -> list[bool]:
    """A listing and a symbolic chmod already run; each option states a finding and one fix.

    The terminal block prints `ls -l <script>`, its listing and `chmod <who><op><perms>
    <script>`, in that order. The command is applied to the listing. An option is satisfied when
    its finding is true of the mode after the command and its fix then leaves the owner able to
    run and change the file while the group and others can only read it.
    """
    question = _REMAINING_TASK.fullmatch(item.stem_text)
    if not question or len(item.stimulus) != 1 or item.stimulus[0].get("type") != "code":
        raise perm.ChmodError("expected one terminal block and the follow-up entry question")
    filename = question[1]
    lines = item.stimulus[0]["text"].splitlines()
    if len(lines) != 3 or not lines[0].endswith(f"$ ls -l {filename}"):
        raise perm.ChmodError("expected ls -l, the listing and one chmod for the named script")
    fields = lines[1].split()
    if len(fields) != 9 or fields[-1] != filename or not re.fullmatch(r"-[rwx-]{9}", fields[0]):
        raise perm.ChmodError("expected one plain regular file with the stated name")
    if not (lines[0].startswith(f"{fields[2]}@") and lines[2].startswith(f"{fields[2]}@")):
        raise perm.ChmodError("the command prompts must identify the file owner")
    command = re.fullmatch(r"\S+\$ chmod ([ugoa]+[+-][rwx]+) " + re.escape(filename), lines[2])
    if not command:
        raise perm.ChmodError("expected one symbolic chmod command on the listed script")
    original = perm.decode(fields[0]).mode
    if not (original.group.read and original.others.read):
        raise perm.ChmodError("the listing must already permit group and other reads")
    after = perm.chmod(original, command[1])
    if _meets_owner_alone(after):
        raise perm.ChmodError("the command already completes the requirement")

    flags = []
    for option in item.options:
        entry = _REMAINING_ENTRY.fullmatch(option.text)
        if not entry:
            raise perm.ChmodError(f"unsupported follow-up entry: {option.text!r}")
        subject, tense, ability, action, possessive, permission = entry.groups()
        classes = _ENTRY_CLASSES[subject]
        if possessive != _ENTRY_POSSESSIVE[classes]:
            raise perm.ChmodError(
                f"the fix must name the same class as the finding: {option.text!r}"
            )
        has = [getattr(t, _ENTRY_ABILITY[ability]) for t in _triplets(after, classes)]
        finding = all(has) if tense == "still" else not any(has)
        fixed = perm.chmod(
            after, f"{classes}{'-' if action == 'remove' else '+'}{_ENTRY_LETTER[permission]}"
        )
        flags.append(finding and _meets_owner_alone(fixed))
    return flags
