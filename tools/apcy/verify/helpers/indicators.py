"""Interpret synthetic log evidence, without inferring secret values or a successful attack."""

from collections.abc import Sequence
from datetime import timedelta

from apcy.verify.helpers import logs

UNKNOWN = "no further evidence"
COMMON = "one common password"
STOLEN = "distinct stolen pairs"
FACTORY = "distinct factory pairs"


def login_patterns(failures: Sequence[logs.LogRow], context: str) -> list[tuple[str, str]]:
    """Classify one source's short burst using *separate* exercise facts (4.2.B and 4.4.D).

    The worksheet uses four or more attempts in 30 seconds to illustrate a burst.
    A common origin, or even password equality, cannot be read from auth records.
    """
    if len(failures) < 4:
        return []
    if any(
        row.family != "auth_log"
        or not row.fields["message"].startswith("Failed password for ")
        or not logs.account(row)
        or not logs.source_address(row)
        for row in failures
    ):
        return []
    times = [row.time for row in failures]
    if (
        max(times) - min(times) > timedelta(seconds=30)
        or len(logs.group_by(failures, "source")) != 1
    ):
        return []
    accounts = len(logs.group_by(failures, "account"))
    if accounts == 1 and context == UNKNOWN:
        return [("online guessing", f"{len(failures)} failures for one account.")]
    if accounts < 4:
        return []
    if context == COMMON:
        return [("password spraying", f"One common password across {accounts} accounts.")]
    if context in (STOLEN, FACTORY):
        return [("credential stuffing", f"{accounts} accounts with {context}.")]
    if context == UNKNOWN:
        return [("insufficient evidence", f"{accounts} accounts, but password use is unknown.")]
    return []


NORMAL_LIMIT = 2000
OVERSIZED = 8000
QUOTES = ("'", '"')
KEYWORDS = ("OR", "WHERE", "FROM", "IN")


def request_patterns(row: logs.LogRow, tokens: Sequence[str], size: int) -> list[tuple[str, str]]:
    """Return all indicated classes, including conflicts, for a tokenized review (5.6.E)."""
    if size <= 0 or NORMAL_LIMIT <= size < OVERSIZED:
        return []
    results = []
    if set(tokens).intersection(QUOTES) and set(tokens).intersection(KEYWORDS):
        results.append(("SQL injection", "A quote accompanies a database keyword."))
    if "<script>" in tokens:
        results.append(("cross-site scripting", "The value contains a script tag."))
    if row.fields["method"] == "GET" and ".." in row.fields["path"].split("/"):
        results.append(("directory traversal", "The GET path steps up a directory."))
    if size >= OVERSIZED:
        results.append(("buffer overflow", f"The request reached {size} bytes."))
    if results:
        return results
    if all(token.isalpha() and token.islower() for token in tokens):
        return [("no indicator", "Ordinary words, a plain path and a normal request size.")]
    return []
