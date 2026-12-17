"""Recognize evidence in synthetic, redacted log records.

These predicates extend the log helpers for framework 4.2.B.4–5, 4.4.D.3–4
and 5.6.E.1–4. They return every supported interpretation, including ties.
They do not infer a credential's origin from failure counts or an incident's
success from a suspicious request.
"""

import re
from collections.abc import Sequence

from apcy.verify.helpers import logs


def login_patterns(failures: Sequence[logs.LogRow]) -> list[tuple[str, str]]:
    """One source's failures. Slot and comparison numbers are opaque local labels."""
    slots, comparisons, evidence = set(), set(), set()
    for row in failures:
        match = re.fullmatch(
            r"Failed from \S+ slot (\d+) mark (\d+) (common|leaked|preset|unknown)",
            row.fields["message"],
        )
        if not match:
            raise logs.LogError("missing or invalid comparison record")
        slots.add(match[1])
        comparisons.add(match[2])
        evidence.add(match[3])
    results = []
    if len(slots) < 4:  # Keep a clear multi-account burst in these exercises.
        return results
    if len(comparisons) == 1 and evidence == {"common"}:
        results.append(("password spraying", f"One common mark across {len(slots)} slots."))
    if len(comparisons) > 1 and evidence <= {"leaked", "preset"}:
        origin = " and ".join(sorted(evidence))
        results.append(
            ("credential stuffing", f"Distinct {origin} pairs across {len(slots)} slots.")
        )
    return results


def request_patterns(row: logs.LogRow, size: int, limit: int) -> list[str]:
    """Apply independent indicators to one compact log's redacted request and byte counts."""
    path = row.fields["path"]
    route, _, field = path.partition("?")
    results = []
    if "[DB-WORD]" in field and "[QUOTE]" in field:
        results.append("SQL injection")
    if "[SCRIPT-TAG]" in field:
        results.append("cross-site scripting")
    if row.fields["method"] == "GET" and "[PARENT]" in route.split("/"):
        results.append("directory traversal")
    if size > limit:
        results.append("buffer overflow")
    return results
