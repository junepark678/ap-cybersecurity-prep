"""Compare printed request lengths with the byte limits in the question."""

import re
from collections.abc import Iterator

from apcy.verify.helpers import logs as lg
from apcy.verify.items import ParsedItem
from apcy.verify.registry import hook

_INTEGER = r"(?:0|[1-9][0-9]*)"
_BYTES = rf"(?:{_INTEGER}|[1-9][0-9]{{0,2}}(?:,[0-9]{{3}})+)"
_ID = r"(?P<id>[A-Z][A-Z0-9]*)"

_URL_STEM = re.compile(
    rf"(?:[A-Z][A-Za-z0-9-]* )+accepts URLs up to and including ({_BYTES}) bytes\. "
    r"The log gives the URL length and the size of the reply\. "
    r"Which request should an analyst flag as a possible buffer overflow attempt "
    r"based on the length of the incoming data\?"
)
_URL_CAPTION = re.compile(r"[A-Z][A-Za-z0-9-]* service lengths in bytes")
_URL_ROW = re.compile(rf"id={_ID} url=(?P<url>{_INTEGER}) reply=(?P<reply>{_INTEGER})")
_URL_OPTION = re.compile(rf"The request labeled {_ID}\.?")
_PARTS_STEM = re.compile(
    rf"(?:[A-Z][A-Za-z0-9-]* )+accepts URLs up to and including ({_BYTES}) bytes\. "
    r"The service logs each incoming URL in two parts under the same request ID\. "
    r"Which request should an analyst flag as a possible buffer overflow attempt "
    r"based on the complete URL length\?"
)
_PARTS_CAPTION = re.compile(r"[A-Z][A-Za-z0-9-]* service URL parts in bytes")
_PART_ROW = re.compile(rf"id={_ID} part=(?P<part>[12]) bytes=(?P<bytes>{_INTEGER})")

_COOKIE_STEM = re.compile(
    r"An analyst flags a possible buffer overflow attempt because the cookie exceeded "
    r"its limit while the query and total stayed within theirs\. "
    rf"The service allows up to (?P<query>{_BYTES}) bytes for the query, "
    rf"(?P<cookie>{_BYTES}) for the cookie and (?P<total>{_BYTES}) for the whole request\. "
    r"Which alert supports the analyst[’']s specific claim\?"
)
_FORWARDED_STEM = re.compile(
    rf"The gateway logs each request\. It rejects any with a query over (?P<query>{_BYTES}) "
    rf"bytes or a total over (?P<total>{_BYTES}) bytes and forwards the rest\. The application "
    rf"accepts cookies up to (?P<cookie>{_BYTES}) bytes\. An analyst suspects that a forwarded "
    r"request targeted the cookie field\. Which alert and suspected attack fit that conclusion\?"
)
_COOKIE_CAPTION = re.compile(r"Large request alerts with sizes in bytes")
_COOKIE_ROW = re.compile(
    rf"id={_ID} query=(?P<query>{_INTEGER}) "
    rf"cookie=(?P<cookie>{_INTEGER}) total=(?P<total>{_INTEGER})"
)
_COOKIE_OPTION = re.compile(
    rf"{_ID} with a (?P<cookie>{_BYTES})-byte cookie and a (?P<total>{_BYTES})-byte total\.?"
)
_COOKIE_REPORT = re.compile(
    rf"{_ID} \((?P<cookie>{_BYTES})-byte cookie, (?P<total>{_BYTES}) bytes total\) "
    r"suggests a (?P<attack>buffer overflow|cross-site scripting) attempt\."
)


def _byte_count(text: str) -> int:
    return int(text.replace(",", ""))


def _messages(
    item: ParsedItem, caption: re.Pattern[str], message: re.Pattern[str], count: int
) -> Iterator[tuple[int | None, dict[str, str]]]:
    if len(item.stimulus) != 1 or item.stimulus[0]["type"] != "log":
        raise lg.LogError("print one request log")
    log = item.logs()[0]
    if not caption.fullmatch(log.caption):
        raise lg.LogError("caption the request log with its sizes in bytes")
    numbers = {n for n, _ in log.rows if type(n) is int and n > 0}
    if len(log.rows) != count or len(numbers) != count:
        raise lg.LogError(f"print {count} uniquely numbered log rows")
    rows = lg.parse_rows(log.rows, family="system_log")
    if len({(row.fields["host"], row.time.date()) for row in rows}) != 1:
        raise lg.LogError("print requests from one host on one date")

    for row in rows:
        match = message.fullmatch(row.fields["message"])
        if (
            not match
            or row.fields["process"] != "web"
            or row.fields["pid"]
            or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]*", row.fields["host"])
            or row.text[0].isdigit()
            or not row.text.isprintable()
        ):
            raise lg.LogError(f"row {row.number}: expected one web request ID and byte counts")
        yield row.number, match.groupdict()


def _requests(
    item: ParsedItem, caption: re.Pattern[str], message: re.Pattern[str]
) -> dict[str, dict[str, int]]:
    requests = {}
    for number, fields in _messages(item, caption, message, 4):
        label = fields.pop("id")
        if label in requests:
            raise lg.LogError(f"row {number}: duplicate request ID {label}")
        requests[label] = {name: int(value) for name, value in fields.items()}
    return requests


def _request_choices(
    item: ParsedItem, requests: dict[str, dict[str, int]], pattern: re.Pattern[str]
) -> list[tuple[str, str | None]]:
    """Check every quoted count, even on distractors, and reject repeated claims."""
    if len(item.options) != len(requests):
        raise lg.LogError("print four request options")
    choices = []
    for option in item.options:
        match = pattern.fullmatch(option.text)
        if not match or len(option.blocks) != 1 or option.blocks[0]["type"] != "paragraph":
            raise lg.LogError(f"option {option.label}: expected one complete request description")
        fields = match.groupdict()
        label = fields.pop("id")
        choice = (label, fields.pop("attack", None))
        if label not in requests or choice in choices:
            raise lg.LogError(f"option {option.label}: unknown or repeated request claim {label}")
        row = requests[label]
        for name, value in fields.items():
            if _byte_count(value) != row[name]:
                raise lg.LogError(f"option {option.label}: {name} size disagrees with row {label}")
        choices.append(choice)
    return choices


def _in_option_order(
    item: ParsedItem, requests: dict[str, dict[str, int]], pattern: re.Pattern[str]
) -> list[dict[str, int]]:
    """For descriptions without a diagnosis, require one option per ID."""
    return [requests[label] for label, _ in _request_choices(item, requests, pattern)]


@hook("logs.url-limit")
def url_limit(item: ParsedItem) -> list[bool]:
    """Only the incoming URL counts toward the inclusive limit."""
    stem = _URL_STEM.fullmatch(item.stem_text)
    if not stem or len(item.stem) != 1 or item.stem[0]["type"] != "paragraph":
        raise lg.LogError("state one inclusive URL limit and ask about incoming data")
    limit = _byte_count(stem[1])
    requests = _requests(item, _URL_CAPTION, _URL_ROW)
    return [row["url"] > limit for row in _in_option_order(item, requests, _URL_OPTION)]


@hook("logs.url-parts")
def url_parts(item: ParsedItem) -> list[bool]:
    """Reassemble each URL by request ID before applying the inclusive byte limit."""
    stem = _PARTS_STEM.fullmatch(item.stem_text)
    if not stem or len(item.stem) != 1 or item.stem[0]["type"] != "paragraph":
        raise lg.LogError("state an inclusive URL limit and two parts per request ID")
    limit = _byte_count(stem[1])
    parts: dict[str, dict[str, int]] = {}
    for number, fields in _messages(item, _PARTS_CAPTION, _PART_ROW, 8):
        label, part = fields["id"], fields["part"]
        request = parts.setdefault(label, {})
        if part in request:
            raise lg.LogError(f"row {number}: request {label} repeats part {part}")
        request[part] = int(fields["bytes"])
    if len(parts) != 4 or any(row.keys() != {"1", "2"} for row in parts.values()):
        raise lg.LogError("give each of four requests one part 1 and one part 2")
    totals = {label: {"url": sum(row.values())} for label, row in parts.items()}
    return [row["url"] > limit for row in _in_option_order(item, totals, _URL_OPTION)]


@hook("logs.cookie-only")
def cookie_only(item: ParsedItem) -> list[bool]:
    """An oversized cookie in a forwarded request can suggest an overflow attempt."""
    forwarded = _FORWARDED_STEM.fullmatch(item.stem_text)
    stem = forwarded or _COOKIE_STEM.fullmatch(item.stem_text)
    if not stem or len(item.stem) != 1 or item.stem[0]["type"] != "paragraph":
        raise lg.LogError("state three inclusive limits and ask about the cookie alert")
    query, cookie, total = map(_byte_count, stem.group("query", "cookie", "total"))
    requests = _requests(item, _COOKIE_CAPTION, _COOKIE_ROW)
    suspects = set()
    for label, row in requests.items():
        if row["total"] < row["query"] + row["cookie"]:
            raise lg.LogError(f"request {label}: total is smaller than query plus cookie")
        if row["query"] <= query and row["total"] <= total and row["cookie"] > cookie:
            suspects.add(label)
    if not forwarded:
        return [label in suspects for label, _ in _request_choices(item, requests, _COOKIE_OPTION)]

    choices = _request_choices(item, requests, _COOKIE_REPORT)
    named = {label for label, _ in choices}
    if len(named) != 2 or not suspects <= named:
        raise lg.LogError("pair both diagnoses with two requests covering the suspect alerts")
    # A byte count can indicate excess input. It reveals no script content.
    return [label in suspects and attack == "buffer overflow" for label, attack in choices]
