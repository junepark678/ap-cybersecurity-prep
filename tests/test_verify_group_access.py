"""Group rights are determined by the printed files and account."""

from itertools import permutations

import pytest
from apcy.verify import registry, runner
from apcy.verify.helpers.permissions import ChmodError
from apcy.verify.items import Option, ParsedItem

HOOK = "permissions.group-access"
STEM = (
    "The account kai belongs to team and owns neither file. "
    "Based on these Linux permissions, what access does kai have?"
)
ROWS = (
    "-rw-r----- 1 pat team 20 May 10 11:20 one.txt",
    "-r--rw-rw- 1 cam team 80 May 11 08:30 two.log",
)
OPTIONS = (
    "Read both files and edit two.log.",
    "Read both files and edit one.txt.",
    "Read and edit both listed files.",
    "Read both files without editing either.",
)


def sample(rows=ROWS, options=OPTIONS, stem=STEM):
    def paragraph(text):
        return {"type": "paragraph", "text": text}

    return ParsedItem(
        "synthetic",
        1,
        (paragraph(stem),),
        ({"type": "code", "text": "\n".join(rows)},),
        tuple(Option(label, text, (paragraph(text),)) for label, text in zip("ABCD", options)),
    )


@pytest.mark.parametrize("options", list(permutations(OPTIONS)))
def test_order_and_group_writes(options):
    for first, second, expected in (
        ("r--", "rw-", 0),
        ("rw-", "r--", 1),
        ("rw-", "rw-", 2),
        ("r--", "r--", 3),
    ):
        rows = (ROWS[0][:4] + first + ROWS[0][7:], ROWS[1][:4] + second + ROWS[1][7:])
        for order in permutations(rows):
            item = sample(order, options)
            assert registry.lookup(HOOK)(item) == [text == OPTIONS[expected] for text in options]


def test_stale_key_and_missing_read_permission_are_findings():
    assert runner.check_hook(sample(), HOOK, "A") is None
    assert runner.check_hook(sample(), HOOK, "C")
    rows = (ROWS[0].replace("-rw-r-----", "-rw----rw-"), ROWS[1])
    assert registry.lookup(HOOK)(sample(rows)) == [False] * 4
    assert runner.check_hook(sample(rows), HOOK, "A")


@pytest.mark.parametrize(
    "item",
    [
        sample((ROWS[0],)),
        sample(ROWS + ROWS),
        sample((ROWS[0], ROWS[0])),
        sample((ROWS[0].replace("pat", "kai"), ROWS[1])),
        sample((ROWS[0].replace("team", "staff"), ROWS[1])),
        sample((ROWS[0].replace("-rw-r-----", "-rw-r-----+"), ROWS[1])),
        sample((ROWS[0].replace("-rw-r-----", "drw-r-----"), ROWS[1])),
        sample((ROWS[0].replace("-rw-r-----", "-rw-w-----"), ROWS[1])),
        sample(options=(OPTIONS[0], *OPTIONS[:3])),
        sample(options=("Read both files and edit other.txt.", *OPTIONS[1:])),
        sample(stem=STEM.replace("does kai", "does pat")),
    ],
)
def test_unsupported_or_ambiguous_evidence(item):
    with pytest.raises(ChmodError):
        registry.lookup(HOOK)(item)


OWNER = "permissions.owner-execute"
TASK = (
    "After an audit, the owner alone should retain execute permission on the file start.sh. "
    "The group and others "
    "must keep read access. Which symbolic command does this without changing "
    "any other permissions?"
)
LISTING = ("kai@lab:~$ ls -l start.sh", "-rwxr-xr-x 1 kai team 90 May 10 11:20 start.sh")
COMMANDS = tuple(f"chmod {spec} start.sh" for spec in ("go-x", "o-x", "a-x", "go-rx"))


@pytest.mark.parametrize("options", list(permutations(COMMANDS)))
def test_symbolic_command_preserves_unrelated_bits(options):
    assert registry.lookup(OWNER)(sample(LISTING, options, TASK)) == [
        command == COMMANDS[0] for command in options
    ]


def test_symbolic_command_uses_the_listing_and_rejects_ties():
    assert runner.check_hook(sample(LISTING, COMMANDS, TASK), OWNER, "A") is None
    assert runner.check_hook(sample(LISTING, COMMANDS, TASK), OWNER, "B")
    tied = (LISTING[0], LISTING[1].replace("rwxr-xr-x", "rwxr--r-x"))
    item = sample(tied, COMMANDS, TASK)
    assert registry.lookup(OWNER)(item) == [True, True, False, False]
    assert runner.check_hook(item, OWNER, "A")
    options = ("chmod go=r start.sh", *COMMANDS[1:])
    writable = (LISTING[0], LISTING[1].replace("rwxr-xr-x", "rwxrwxr-x"))
    assert registry.lookup(OWNER)(sample(writable, options, TASK)) == [False] * 4


@pytest.mark.parametrize(
    "item",
    [
        sample(LISTING, COMMANDS, TASK.replace("owner", "group")),
        sample(LISTING * 2, COMMANDS, TASK),
        sample(("reader@lab:~$ ls -l start.sh", LISTING[1]), COMMANDS, TASK),
        sample((LISTING[0], LISTING[1].replace("start", "other")), COMMANDS, TASK),
        sample((LISTING[0], LISTING[1].replace("rwxr-xr-x", "rwx--xr-x")), COMMANDS, TASK),
        sample(LISTING, ("chmod go-x other.sh", *COMMANDS[1:]), TASK),
        sample(LISTING, ("chmod 744 start.sh", *COMMANDS[1:]), TASK),
    ],
)
def test_unrelated_or_unsupported_commands(item):
    with pytest.raises(ChmodError):
        registry.lookup(OWNER)(item)


def test_granting_owner_execute_is_not_retaining_it():
    listing = (LISTING[0], LISTING[1].replace("rwxr-xr-x", "rw-r--r--"))
    options = ("chmod u+x start.sh", *COMMANDS[1:])
    with pytest.raises(ChmodError, match="already have execute"):
        registry.lookup(OWNER)(sample(listing, options, TASK))
