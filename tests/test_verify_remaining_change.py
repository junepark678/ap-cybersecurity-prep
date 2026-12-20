"""The follow-up entry is decided by the listing and the symbolic command already run."""

from itertools import permutations

import pytest
from apcy.verify import registry, runner
from apcy.verify.helpers.permissions import ChmodError
from apcy.verify.items import Option, ParsedItem

HOOK = "permissions.remaining-change"
TASK = (
    "An audit requires that the owner alone can run or change the file start.sh, while the "
    "group and others keep read access. The technician listed the file and then ran the chmod "
    "command shown without listing the file again. Which follow-up entry should the technician "
    "record to complete the requirement?"
)
SESSION = (
    "kai@lab:~$ ls -l start.sh",
    "-rwxrwxrwx 1 kai team 90 May 10 11:20 start.sh",
    "kai@lab:~$ chmod go-x start.sh",
)
ENTRIES = (
    "Group and others can still change the file; remove their write permission.",
    "Group and others can still run the file; remove their execute permission.",
    "The group can still change the file; remove the group's write permission.",
    "The owner can no longer run the file; restore the owner's execute permission.",
)


def sample(lines=SESSION, options=ENTRIES, stem=TASK):
    def paragraph(text):
        return {"type": "paragraph", "text": text}

    return ParsedItem(
        "synthetic",
        1,
        (paragraph(stem),),
        ({"type": "code", "variant": "terminal", "text": "\n".join(lines)},),
        tuple(Option(label, text, (paragraph(text),)) for label, text in zip("ABCD", options)),
    )


@pytest.mark.parametrize("options", list(permutations(ENTRIES)))
def test_finding_is_read_after_the_command(options):
    assert registry.lookup(HOOK)(sample(options=options)) == [
        entry == ENTRIES[0] for entry in options
    ]


def test_stale_key_and_other_starting_modes():
    assert runner.check_hook(sample(), HOOK, "A") is None
    assert runner.check_hook(sample(), HOOK, "B")
    group_only = (SESSION[0], SESSION[1].replace("rwxrwxrwx", "rwxrwxr-x"), SESSION[2])
    assert registry.lookup(HOOK)(sample(group_only)) == [False, False, True, False]
    # With `o-x` the owner keeps execute, so the owner finding is false as well.
    others_only = (SESSION[0], SESSION[1], SESSION[2].replace("go-x", "o-x"))
    assert registry.lookup(HOOK)(sample(others_only)) == [False] * 4
    # Removing execute from everyone makes the owner finding true and its fix completes it.
    everyone = (
        SESSION[0],
        SESSION[1].replace("rwxrwxrwx", "rwxr--r--"),
        "kai@lab:~$ chmod a-x start.sh",
    )
    assert registry.lookup(HOOK)(sample(everyone)) == [False, False, False, True]


@pytest.mark.parametrize(
    "item",
    [
        sample(stem=TASK.replace("owner alone", "group alone")),
        sample(SESSION[:2]),
        sample(SESSION + SESSION[2:]),
        sample(("reader@lab:~$ ls -l start.sh", *SESSION[1:])),
        sample((SESSION[0], SESSION[1].replace("start", "other"), SESSION[2])),
        sample((*SESSION[:2], "kai@lab:~$ chmod 744 start.sh")),
        sample((*SESSION[:2], "kai@lab:~$ chmod go=r start.sh")),
        sample((*SESSION[:2], "kai@lab:~$ chmod go-x other.sh")),
        sample((SESSION[0], SESSION[1].replace("rwxrwxrwx", "rwxrwx-wx"), SESSION[2])),
        sample((SESSION[0], SESSION[1].replace("rwxrwxrwx", "rwxr-xr-x"), SESSION[2])),
        sample(options=(ENTRIES[0].replace("their write", "the group's write"), *ENTRIES[1:])),
        sample(options=("Others may still change the file.", *ENTRIES[1:])),
    ],
)
def test_unsupported_or_settled_sessions(item):
    with pytest.raises(ChmodError):
        registry.lookup(HOOK)(item)
