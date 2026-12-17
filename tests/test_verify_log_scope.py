"""Regression tests for #6: a log recipe must read the scope the stem states or report it, never
count the wrong rows and certify the answer. Each case is checked on the hook (the printed item
built here from text) and, where it can be, through `apcy verify` on a copied fixture exam."""

from __future__ import annotations

import subprocess
import sys
from datetime import time, timedelta, timezone
from pathlib import Path
from typing import Any

import pytest
from apcy.verify import registry
from apcy.verify.helpers import logs as lg
from apcy.verify.items import Option, ParsedItem
from helpers import FIXTURES, copy_fixture, edit_yaml

Inline = str | list[Any]


# ---------------------------------------------------------------------------
# building items: on the hook directly, and as a fixture exam for the CLI
# ---------------------------------------------------------------------------


def code(text: str) -> dict[str, str]:
    return {"code": text}


def make(stem: Inline, options: list[str], *rows: str) -> ParsedItem:
    assert len(options) == 4
    log = {"type": "log", "rows": [{"n": n, "text": t} for n, t in enumerate(rows, 1)]}
    return ParsedItem(
        "t-q01",
        1,
        ({"type": "paragraph", "text": stem},),
        (log,),
        tuple(
            Option(label, text, ({"type": "paragraph", "text": text},))
            for label, text in zip("ABCD", options, strict=True)
        ),
    )


def run(hook: str, stem: Inline, options: list[str], *rows: str) -> list[bool]:
    item = make(stem, options, *rows)
    return registry.normalize_result(registry.lookup(hook)(item))


def verify_cli(root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "apcy.cli", "verify", str(root)],
        capture_output=True,
        text=True,
        check=False,
    )


def cli(
    tmp_path: Path, hook: str, stem: Inline, options: list[str], key: str, *rows: str
) -> subprocess.CompletedProcess[str]:
    """Rewrite fx-verify question 12 as this item (log rows, stem, options, key and hook) and run
    `apcy verify` on the whole exam."""
    root = copy_fixture(tmp_path, "fx-verify")

    def change(data: dict[str, Any]) -> None:
        data["stimulus"]["blocks"][0]["rows"] = [{"n": n, "text": t} for n, t in enumerate(rows, 1)]
        data["stem"] = [{"type": "paragraph", "text": stem}]
        data["options"] = {
            label: [{"type": "paragraph", "text": text}]
            for label, text in zip("ABCD", options, strict=True)
        }
        data["key"] = key
        data["verification"]["hook"] = hook

    edit_yaml(root / "items" / "q12.yaml", change)
    return verify_cli(root)


def passes(result: subprocess.CompletedProcess[str]) -> None:
    assert result.returncode == 0, result.stderr
    assert "apcy verify: ok" in result.stdout


def fails(result: subprocess.CompletedProcess[str], *words: str) -> None:
    assert result.returncode == 1, result.stdout
    assert "fx-verify-q12" in result.stderr
    for word in words:
        assert word in result.stderr, result.stderr


def test_the_fixture_exam_still_verifies_before_any_rewrite() -> None:
    result = verify_cli(FIXTURES / "fx-verify")
    passes(result)


def ssh(second: int, user: str, source: str, minute: int = 47) -> str:
    return (
        f"Feb 17 18:{minute:02d}:{second:02d} gallery sshd[1]: Failed password for {user} "
        f"from {source} port {4000 + second} ssh2"
    )


COUNTS = ["2", "3", "4", "5"]


# ---------------------------------------------------------------------------
# 1. a time constraint in words is a finding, never "the whole log"
# ---------------------------------------------------------------------------

TWO_MINUTES = [
    ssh(0, "root", "203.0.113.9"),
    ssh(20, "root", "203.0.113.9"),
    ssh(40, "admin", "203.0.113.9"),
    ssh(5, "root", "203.0.113.9", minute=48),
    ssh(30, "root", "203.0.113.9", minute=48),
]


@pytest.mark.parametrize(
    "tail",
    [
        " in the first minute?",
        " during the first minute of the log?",
        " in the last minute?",
        " in the final minute?",
        " within one minute?",
        " in a minute?",
        " in the first sixty seconds?",
        " in the opening hour?",
        " during the earliest minute?",
        " on the same day?",
        " that day?",
        " in the next ten minutes?",
        " before the last row?",
        " in the first two rows?",
        " among rows 2 to 4?",
        " today?",
        " in February?",
        " in the evening?",
        " at 6:47 pm?",
    ],
)
@pytest.mark.parametrize("hook", ["logs.count-matching", "logs.count-status", "logs.top-source"])
def test_a_time_or_position_stated_in_words_is_a_finding(hook: str, tail: str) -> None:
    stem = ["How many rows contain ", code("Failed password"), tail]
    with pytest.raises(lg.LogError, match="time constraint"):
        run(hook, stem, COUNTS, *TWO_MINUTES)


def test_the_first_minute_is_a_finding_at_the_cli_and_names_the_item(tmp_path: Path) -> None:
    stem = ["How many rows contain ", code("Failed password"), " in the first minute?"]
    # the whole log has five rows: the key the old hook would have certified
    result = cli(tmp_path, "logs.count-matching", stem, COUNTS, "D", *TWO_MINUTES)
    fails(result, "time constraint", "first")
    assert "3 script-verified" not in result.stderr and "failed" in result.stderr


def test_a_stem_without_a_time_constraint_still_counts_the_whole_log(tmp_path: Path) -> None:
    stem = ["How many rows contain ", code("Failed password"), "?"]
    assert run("logs.count-matching", stem, COUNTS, *TWO_MINUTES) == [False, False, False, True]
    passes(cli(tmp_path, "logs.count-matching", stem, COUNTS, "D", *TWO_MINUTES))


def test_ordinary_words_are_not_mistaken_for_a_constraint() -> None:
    stem = ["Which of the following addresses has the most rows containing ", code("Failed"), "?"]
    options = ["198.51.100.7", "203.0.113.9", "192.0.2.1", "10.0.0.1"]
    assert run("logs.top-source", stem, options, *TWO_MINUTES) == [False, True, False, False]
    which = ["Which row number contains ", code("admin"), "?"]
    assert run("logs.row-containing", which, ["1", "2", "3", "4"], *TWO_MINUTES) == [
        False,
        False,
        True,
        False,
    ]


# ---------------------------------------------------------------------------
# 2. row-containing reads no time scope, so a stem that states one is a finding
# ---------------------------------------------------------------------------

ROWS = [
    "Feb 17 18:47:00 gallery systemd[1]: Started inventory refresh.",
    "Feb 17 18:47:01 gallery systemd[1]: Started inventory refresh.",
    "Feb 17 18:47:02 gallery sshd[2]: Accepted password for kiosk from 198.51.100.7 port 4",
    "Feb 17 18:48:30 gallery systemd[1]: Started inventory refresh.",
]


@pytest.mark.parametrize(
    "tail",
    [
        " between 18:47:00 and 18:47:30?",
        " between 18:47:00 and 18:47:30 UTC?",
        " after 18:47:01?",
        " before 18:48:00?",
        " in the first minute?",
        " from 18:47:00 through 18:47:30?",
        " on 2026-02-17?",
        " in the last ten seconds?",
    ],
)
def test_row_containing_refuses_a_time_constraint(tail: str) -> None:
    stem = ["Which row contains ", code("Started inventory refresh"), tail]
    with pytest.raises(lg.LogError, match="time constraint"):
        run("logs.row-containing", stem, ["1", "2", "3", "4"], *ROWS)


@pytest.mark.parametrize(
    "stem",
    [
        'Which is the first row that contains the text "Started inventory refresh"?',
        'Which row after row 1 contains the text "Started inventory refresh"?',
        'Which of the last rows contains the text "Started inventory refresh"?',
    ],
)
def test_row_containing_refuses_a_position_constraint(stem: str) -> None:
    with pytest.raises(lg.LogError, match="time constraint"):
        run("logs.row-containing", stem, ["1", "2", "3", "4"], *ROWS)


def test_row_containing_still_reads_a_quoted_clock_as_the_text_to_find() -> None:
    stem = 'Which row contains the text "18:47:02 gallery sshd"?'
    assert run("logs.row-containing", stem, ["1", "2", "3", "4"], *ROWS) == [
        False,
        False,
        True,
        False,
    ]
    inline = ["Which row contains ", code("18:48:30"), "?"]
    assert run("logs.row-containing", inline, ["1", "2", "3", "4"], *ROWS) == [
        False,
        False,
        False,
        True,
    ]


def test_row_containing_with_a_window_is_a_finding_at_the_cli(tmp_path: Path) -> None:
    stem = ["Which row contains ", code("Started inventory refresh"), " after 18:47:01?"]
    # row 4 is the only row after 18:47:01 that contains it: the answer the old hook ignored
    options = ["1", "2", "3", "4"]
    fails(cli(tmp_path / "window", "logs.row-containing", stem, options, "D", *ROWS), "after")
    plain = ["Which row contains ", code("Accepted password"), "?"]
    passes(cli(tmp_path / "plain", "logs.row-containing", plain, options, "C", *ROWS))


# ---------------------------------------------------------------------------
# 3. zones: a window in UTC is not a window in the row's printed clock
# ---------------------------------------------------------------------------


def web(stamp: str, zone: str | None, path: str = "/a") -> str:
    zone_text = f" {zone}" if zone else ""
    return f'[17/Feb/2026:{stamp}{zone_text}] "GET {path} HTTP/1.1" 404 120'


def utc_stem(window: str) -> list[Any]:
    return ["How many responses had status ", code("404"), f" {window}?"]


PLUS_NINE = [web("18:47:00", "+0900"), web("18:47:30", "+0900", "/b")]


def test_a_window_in_utc_converts_rows_with_another_offset() -> None:
    counts = ["0", "1", "2", "3"]
    # 18:47:00 +0900 is 09:47:00 UTC: outside 18:46-18:48 UTC, inside 09:46-09:48 UTC
    assert run(
        "logs.count-status", utc_stem("between 18:46:00 and 18:48:00 UTC"), counts, *PLUS_NINE
    ) == [
        True,
        False,
        False,
        False,
    ]
    assert run(
        "logs.count-status", utc_stem("between 09:46:00 and 09:48:00 UTC"), counts, *PLUS_NINE
    ) == [
        False,
        False,
        True,
        False,
    ]


def test_a_window_zone_may_follow_either_end_or_be_an_offset() -> None:
    counts = ["0", "1", "2", "3"]
    both = utc_stem("between 09:46:00 UTC and 09:48:00 UTC")
    assert run("logs.count-status", both, counts, *PLUS_NINE)[2]
    nine = utc_stem("between 18:46:00 and 18:48:00 +0900")
    assert run("logs.count-status", nine, counts, *PLUS_NINE)[2]
    named = utc_stem("between 18:46:00 and 18:48:00 UTC+09:00")
    assert run("logs.count-status", named, counts, *PLUS_NINE)[2]
    with pytest.raises(lg.LogError, match="different time zones"):
        run(
            "logs.count-status",
            utc_stem("between 09:46:00 UTC and 09:48:00 +0900"),
            counts,
            *PLUS_NINE,
        )


def test_a_window_in_utc_reads_rows_in_several_zones() -> None:
    rows = [
        web("18:47:00", "+0900"),
        web("09:47:10", "+0000", "/b"),
        web("03:47:20", "-0600", "/c"),
    ]
    stem = utc_stem("between 09:46:00 and 09:48:00 UTC")
    assert run("logs.count-status", stem, ["0", "1", "2", "3"], *rows) == [
        False,
        False,
        False,
        True,
    ]


def test_rows_with_a_non_utc_offset_need_the_window_to_name_a_zone() -> None:
    stem = utc_stem("between 18:46:00 and 18:48:00")
    with pytest.raises(lg.LogError, match="window names no zone"):
        run("logs.count-status", stem, ["0", "1", "2", "3"], *PLUS_NINE)
    # rows printed in UTC, or with no offset at all, are read as printed
    utc = [web("18:47:00", "+0000"), web("18:47:30", None, "/b")]
    with pytest.raises(lg.LogError, match="more than one day or time zone"):
        run("logs.count-status", stem, ["0", "1", "2", "3"], *utc)
    assert run("logs.count-status", stem, ["0", "1", "2", "3"], web("18:47:00", "+0000"))[1]
    assert run("logs.count-status", stem, ["0", "1", "2", "3"], web("18:47:00", None))[1]


def test_a_window_zone_needs_rows_that_print_an_offset() -> None:
    stem = utc_stem("between 18:46:00 and 18:48:00 UTC")
    with pytest.raises(lg.LogError, match="print no offset"):
        run("logs.count-status", stem, ["0", "1", "2", "3"], web("18:47:00", None))
    with pytest.raises(lg.LogError, match="print no offset"):
        run(
            "logs.count-matching",
            ["How many rows contain ", code("Failed"), " between 18:46:00 and 18:48:00 UTC?"],
            COUNTS,
            *TWO_MINUTES,
        )


@pytest.mark.parametrize(
    "window", ["between 18:46:00 and 18:48:00 in UTC", "between 25:00:00 and 26:00:00 UTC"]
)
def test_a_zone_outside_the_window_or_an_impossible_time_is_a_finding(window: str) -> None:
    with pytest.raises(lg.LogError):
        run("logs.count-status", utc_stem(window), ["0", "1", "2", "3"], *PLUS_NINE)


def test_unparsed_zone_and_year_never_fall_back_to_all_rows(tmp_path: Path) -> None:
    counts = ["0", "1", "2", "3"]
    row = web("18:47:00", "+0000")
    window = "between 18:46:00 and 18:48:00"
    for index, suffix in enumerate(("(+0900)", "(-0730)", "(+09:00)")):
        stem = utc_stem(f"{window} {suffix}")
        fails(
            cli(tmp_path / str(index), "logs.count-status", stem, counts, "B", row),
            "time constraint",
        )
    for label in ("web-01", "port 8080", "port 2025"):
        stem = utc_stem(f"in the {label} log")
        passes(cli(tmp_path / label, "logs.count-status", stem, counts, "B", row))
    stem = utc_stem("in 2025")
    rows = [row.replace("2026", "2025"), row]
    fails(cli(tmp_path / "year", "logs.count-status", stem, counts, "C", *rows), "time constraint")
    # The supported zone syntax must still convert the row into the printed window's zone.
    stem = utc_stem(f"{window} +0900")
    passes(cli(tmp_path / "zone", "logs.count-status", stem, counts, "A", row))


def test_the_offset_trap_is_caught_through_the_cli(tmp_path: Path) -> None:
    counts = ["0", "1", "2", "3"]
    # 18:47:00 +0900 is not inside 18:46-18:48 UTC: the count is 0, not the 1 the old hook gave
    stem = utc_stem("between 18:46:00 and 18:48:00 UTC")
    passes(cli(tmp_path, "logs.count-status", stem, counts, "A", PLUS_NINE[0]))
    result = cli(tmp_path / "wrong", "logs.count-status", stem, counts, "B", PLUS_NINE[0])
    fails(result, "key is B", "selects A")
    # the same stem on rows printed in UTC counts the printed clock
    passes(cli(tmp_path / "utc", "logs.count-status", stem, counts, "B", web("18:47:00", "+0000")))
    # an unstated zone on +0900 rows is a finding, not a printed-clock guess
    bare = utc_stem("between 18:46:00 and 18:48:00")
    fails(
        cli(tmp_path / "bare", "logs.count-status", bare, counts, "B", PLUS_NINE[0]),
        "names no zone",
    )


def test_helper_windows_in_a_zone_convert_the_row() -> None:
    row = lg.parse_row('[17/Feb/2026:18:47:00 +0900] "GET /a HTTP/1.1" 404 120')
    utc = timezone.utc
    assert not lg.in_window(row, time(18, 46, tzinfo=utc), time(18, 48, tzinfo=utc))
    assert lg.in_window(row, time(9, 46, tzinfo=utc), time(9, 48, tzinfo=utc))
    nine = timezone(timedelta(hours=9))
    assert lg.in_window(row, time(18, 46, tzinfo=nine), time(18, 48, tzinfo=nine))
    assert lg.in_window(row, time(23, 0, tzinfo=utc), time(10, 0, tzinfo=utc))  # wraps midnight
    with pytest.raises(lg.LogError, match="same zone"):
        lg.in_window(row, time(9, 46, tzinfo=utc), time(9, 48, tzinfo=nine))
    with pytest.raises(lg.LogError, match="no offset"):
        naive = lg.parse_row('[17/Feb/2026:18:47:00] "GET /a HTTP/1.1" 404 120')
        lg.in_window(naive, time(9, 46, tzinfo=utc), time(9, 48, tzinfo=utc))


# ---------------------------------------------------------------------------
# 4. years: the same month and day in two years is two days
# ---------------------------------------------------------------------------


def test_the_same_day_in_two_years_is_not_one_day() -> None:
    rows = [
        '[17/Feb/2025:18:47:00 +0000] "GET /a HTTP/1.1" 404 120',
        '[17/Feb/2026:18:47:10 +0000] "GET /b HTTP/1.1" 404 120',
    ]
    stem = utc_stem("between 18:47:00 and 18:47:30")
    with pytest.raises(lg.LogError, match="more than one day"):
        run("logs.count-status", stem, ["0", "1", "2", "3"], *rows)
    utc = utc_stem("between 18:47:00 and 18:47:30 UTC")
    with pytest.raises(lg.LogError, match="more than one day"):
        run("logs.count-status", utc, ["0", "1", "2", "3"], *rows)


def test_a_utc_window_over_a_log_that_crosses_a_utc_midnight_is_a_finding() -> None:
    # one local day (+0900), two UTC days
    rows = [web("08:30:00", "+0900"), web("09:30:00", "+0900", "/b")]
    stem = utc_stem("between 23:00:00 and 23:59:59 UTC")
    with pytest.raises(lg.LogError, match="more than one day"):
        run("logs.count-status", stem, ["0", "1", "2", "3"], *rows)
    local = utc_stem("between 08:00:00 and 08:59:59 +0900")
    assert run("logs.count-status", local, ["0", "1", "2", "3"], *rows)[1]


def test_the_year_check_does_not_trip_on_rows_that_print_no_year() -> None:
    rows = [
        "2026-02-17 18:47:00 ARP Reply: 192.0.2.7 is-at 02:b1:52:0a:13:49",
        "Feb 17 18:47:10 gallery sshd[1]: Failed password for root from 203.0.113.9 port 1 ssh2",
    ]
    stem = ["How many rows contain ", code("192.0.2.7"), " between 18:47:00 and 18:47:30?"]
    assert run("logs.count-matching", stem, ["0", "1", "2", "3"], *rows)[1]
    other_day = [rows[0], rows[1].replace("Feb 17", "Feb 18")]
    with pytest.raises(lg.LogError, match="more than one day"):
        run("logs.count-matching", stem, ["0", "1", "2", "3"], *other_day)


def test_the_year_trap_is_caught_through_the_cli(tmp_path: Path) -> None:
    rows = [
        '[17/Feb/2025:18:47:00 +0000] "GET /a HTTP/1.1" 404 120',
        '[17/Feb/2026:18:47:10 +0000] "GET /b HTTP/1.1" 404 120',
        '[17/Feb/2026:18:47:40 +0000] "GET /c HTTP/1.1" 404 120',
    ]
    stem = utc_stem("between 18:47:00 and 18:47:30")
    # rows 2 and 3 sit inside the clock window, and row 1 in another year: the old hook said 2
    fails(
        cli(tmp_path, "logs.count-status", stem, ["0", "1", "2", "3"], "C", *rows),
        "more than one day",
    )


# ---------------------------------------------------------------------------
# 5. IPv6 sources are sources
# ---------------------------------------------------------------------------

V6_ROWS = [
    ssh(0, "root", "2001:DB8:0:0::1"),
    ssh(10, "root", "2001:db8::1"),
    ssh(20, "root", "203.0.113.9"),
]
SOURCES = ["203.0.113.9", "2001:DB8:0:0::1", "198.51.100.7", "192.0.2.1"]


def test_ipv6_rows_are_grouped_by_their_normalised_address() -> None:
    stem = ["Which address has the most rows containing ", code("Failed password"), "?"]
    assert run("logs.top-source", stem, SOURCES, *V6_ROWS) == [False, True, False, False]


def test_the_ipv6_trap_is_caught_through_the_cli(tmp_path: Path) -> None:
    stem = ["Which address has the most rows containing ", code("Failed password"), "?"]
    passes(cli(tmp_path, "logs.top-source", stem, SOURCES, "B", *V6_ROWS))
    # the IPv4 answer the old hook certified, because the IPv6 rows had disappeared
    fails(cli(tmp_path / "v4", "logs.top-source", stem, SOURCES, "A", *V6_ROWS), "key is A")


@pytest.mark.parametrize(
    "source",
    ["2001:db8::1", "[2001:db8::1]:22", "2001:DB8:0:0:0:0:0:1", "fe80::1%eth0"],
)
def test_ipv6_source_spellings(source: str) -> None:
    row = lg.parse_row(ssh(0, "root", source))
    assert lg.source_address(row) == lg.normalize_address(source.strip("[]").split("]")[0])


def test_ipv4_source_with_a_port_or_trailing_punctuation_is_read() -> None:
    assert lg.source_address(lg.parse_row(ssh(0, "root", "203.0.113.9:22"))) == "203.0.113.9"
    row = "Feb 17 18:47:00 h sshd[1]: Connection from 203.0.113.9."
    assert lg.source_address(lg.parse_row(row)) == "203.0.113.9"
    assert (
        lg.source_address(lg.parse_row("Feb 17 18:47:00 h sshd[1]: waiting from the console"))
        is None
    )


@pytest.mark.parametrize(
    "source",
    ["2001:db8:::1", "203.0.113.032", "999.1.1.1", "scanner.example.net", "::ffff:203.0.113.9"],
)
def test_a_source_that_is_not_one_address_is_a_finding_not_a_missing_row(source: str) -> None:
    stem = ["Which address has the most rows containing ", code("Failed password"), "?"]
    rows = [*V6_ROWS, ssh(30, "root", source)]
    with pytest.raises(lg.LogError, match="source address"):
        run("logs.top-source", stem, SOURCES, *rows)


def test_ipv6_options_and_patterns_are_normalised() -> None:
    stem = ["Which address has the most rows containing ", code("Failed password"), "?"]
    options = ["2001:db8::1", "2001:DB8:0:0::1", "203.0.113.9", "198.51.100.7"]
    # two spellings of the one address are two options that are both right: not unique at the CLI
    assert run("logs.top-source", stem, options, *V6_ROWS) == [True, True, False, False]
    count = ["How many rows have ", code("source=2001:DB8:0:0::1"), "?"]
    assert run("logs.count-matching", count, ["1", "2", "3", "4"], *V6_ROWS)[1]
    mapped = ["How many rows have ", code("source=::ffff:203.0.113.9"), "?"]
    with pytest.raises(lg.LogError, match="IPv4-mapped"):
        run("logs.count-matching", mapped, ["1", "2", "3", "4"], *V6_ROWS)
    with pytest.raises(lg.LogError, match="option C"):
        run("logs.top-source", stem, [*options[:2], "::ffff:203.0.113.9", options[3]], *V6_ROWS)


def test_a_web_row_with_no_client_names_no_source() -> None:
    row = lg.parse_row('1 - - - - [17/Feb/2026:18:47:06 +0000] "GET /a HTTP/2" 200 5 "-" "x"')
    assert lg.source_address(row) is None
    counts = lg.group_by([row, lg.parse_row(ssh(0, "root", "203.0.113.9"))], "source")
    assert dict(counts) == {"203.0.113.9": 1}


# ---------------------------------------------------------------------------
# 6. account=root reads the account of an SSH row as well as a web row
# ---------------------------------------------------------------------------

WEB_ROOT = '203.0.113.88 - root [17/Feb/2026:18:47:06 +0000] "GET /admin HTTP/2" 200 5 "-" "x"'
WEB_KIOSK = '203.0.113.88 - kiosk [17/Feb/2026:18:47:07 +0000] "GET /map HTTP/2" 200 5 "-" "x"'
MIXED = [
    WEB_ROOT,
    WEB_KIOSK,
    ssh(0, "root", "203.0.113.9"),
    ssh(10, "admin", "203.0.113.9"),
    ssh(20, "root", "203.0.113.9"),
]
SSH_ONLY = [row for row in MIXED if "sshd" in row]
ROOT_COUNT = ["1", "2", "3", "4"]


def account_stem(pattern: str) -> list[Any]:
    return ["How many rows have ", code(pattern), "?"]


@pytest.mark.parametrize("pattern", ["account=root", "user=root"])
def test_account_equals_reads_web_and_ssh_rows(pattern: str) -> None:
    # root: one web row and two SSH rows
    assert run("logs.count-matching", account_stem(pattern), ROOT_COUNT, *MIXED) == [
        False,
        False,
        True,
        False,
    ]


@pytest.mark.parametrize("pattern", ["account=root", "user=root"])
def test_account_equals_on_ssh_only_is_not_rejected(pattern: str) -> None:
    assert run("logs.count-matching", account_stem(pattern), ROOT_COUNT, *SSH_ONLY) == [
        False,
        True,
        False,
        False,
    ]


def test_account_equals_with_no_account_anywhere_is_still_a_finding() -> None:
    rows = ["Feb 17 18:47:00 h cron[1]: Started backup", "Feb 17 18:47:01 h cron[1]: Started sync"]
    with pytest.raises(lg.LogError, match="no row carries the field 'account'"):
        run("logs.count-matching", account_stem("account=root"), ROOT_COUNT, *rows)


def test_source_equals_reads_ssh_rows_too() -> None:
    stem = ["How many rows have ", code("source=203.0.113.9"), "?"]
    assert run("logs.count-matching", stem, ROOT_COUNT, *MIXED)[2]  # the three SSH rows
    ipv6 = ["How many rows have ", code("source=2001:db8::1"), "?"]
    assert run("logs.count-matching", ipv6, ROOT_COUNT, *V6_ROWS)[1]


def test_the_account_trap_is_caught_through_the_cli(tmp_path: Path) -> None:
    stem = account_stem("account=root")
    # mixed web + SSH: 3, not the 1 web row the old hook counted
    passes(cli(tmp_path / "mixed", "logs.count-matching", stem, ROOT_COUNT, "C", *MIXED))
    fails(cli(tmp_path / "old", "logs.count-matching", stem, ROOT_COUNT, "A", *MIXED), "key is A")
    # SSH only: 2, where the old hook rejected the item as having no `account` field
    passes(cli(tmp_path / "ssh", "logs.count-matching", stem, ROOT_COUNT, "B", *SSH_ONLY))


def test_field_value_reads_derived_and_parsed_fields() -> None:
    row = lg.parse_row(ssh(0, "root", "2001:DB8::1"))
    assert lg.field_value(row, "account") == "root"
    assert lg.field_value(row, "source") == "2001:db8::1"
    assert lg.field_value(row, "host") == "gallery"
    assert lg.field_value(row, "status") is None
