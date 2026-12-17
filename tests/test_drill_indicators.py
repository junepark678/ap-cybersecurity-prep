"""Direct controls for the log helper extensions used by procedural drills."""

import pytest
from apcy.verify.helpers import indicators, logs


def burst(users, seconds=(0, 5, 10, 30)):
    return logs.parse_rows(
        f"Jun 14 12:00:{s:02} desk-01 login: Failed password for {user} from 10.42.2.8"
        for user, s in zip(users, seconds, strict=True)
    )


@pytest.mark.parametrize(
    ("context", "expected"),
    [
        (indicators.COMMON, "password spraying"),
        (indicators.STOLEN, "credential stuffing"),
        (indicators.FACTORY, "credential stuffing"),
        (indicators.UNKNOWN, "insufficient evidence"),
    ],
)
def test_same_multi_account_log_requires_independent_evidence(context, expected):
    rows = burst(["mvale", "nbell", "lneri", "aflint"])
    assert [label for label, _ in indicators.login_patterns(rows, context)] == [expected]


def test_guessing_and_conflicting_or_incomplete_context():
    rows = burst(["mvale"] * 4)
    assert indicators.login_patterns(rows, indicators.UNKNOWN)[0][0] == "online guessing"
    assert not indicators.login_patterns(rows, indicators.COMMON)
    assert not indicators.login_patterns(rows, indicators.FACTORY)
    assert not indicators.login_patterns(rows[:3], indicators.UNKNOWN)
    assert not indicators.login_patterns(burst(["mvale"] * 4, (0, 5, 10, 31)), indicators.UNKNOWN)
    assert not indicators.login_patterns(rows, "unrecognized")
    rows[-1] = logs.parse_row(rows[-1].text.replace("10.42.2.8", "10.42.2.9"))
    assert not indicators.login_patterns(rows, indicators.UNKNOWN)


@pytest.mark.parametrize(
    ("path", "tokens", "size", "expected"),
    [
        ("/index", ["poetry"], 1999, ["no indicator"]),
        ("/index", ["poetry"], 2000, []),
        ("/index", ["poetry"], 7999, []),
        ("/index", ["poetry"], 8000, ["buffer overflow"]),
        ("/index", ["'"], 220, []),
        ("/index", ["WHERE", '"'], 220, ["SQL injection"]),
        ("/index", ["<script>"], 250, ["cross-site scripting"]),
        ("/index/../[omitted]", ["poetry"], 280, ["directory traversal"]),
        ("/index/../[omitted]", ["poetry"], 8100, ["directory traversal", "buffer overflow"]),
    ],
)
def test_independent_request_indicators_and_size_boundaries(path, tokens, size, expected):
    row = logs.parse_row(f'[14/Jun/2026:11:20:00] "GET {path} HTTP/1.1" 400 9000')
    assert [label for label, _ in indicators.request_patterns(row, tokens, size)] == expected
