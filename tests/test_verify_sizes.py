"""Synthetic request logs for the byte-limit recipes."""

from dataclasses import replace
from itertools import permutations

import pytest
from apcy.verify import registry, runner
from apcy.verify.helpers.logs import LogError
from apcy.verify.items import parse_item

URL = "logs.url-limit"
PARTS = "logs.url-parts"
COOKIE = "logs.cookie-only"
STEMS = {
    URL: (
        "Maple Gallery accepts URLs up to and including 1,200 bytes. The log gives the URL "
        "length and the size of the reply. Which request should an analyst flag as a possible "
        "buffer overflow attempt based on the length of the incoming data?"
    ),
    PARTS: (
        "Maple Gallery accepts URLs up to and including 1,200 bytes. The service logs each "
        "incoming URL in two parts under the same request ID. Which request should an analyst "
        "flag as a possible buffer overflow attempt based on the complete URL length?"
    ),
    COOKIE: (
        "An analyst flags a possible buffer overflow attempt because the cookie exceeded its "
        "limit while the query and total stayed within theirs. The service allows up to 600 "
        "bytes for the query, 1,500 for the cookie and 3,000 for the whole request. "
        "Which alert supports the analyst’s specific claim?"
    ),
}
CAPTIONS = {
    URL: "Exhibit service lengths in bytes",
    PARTS: "Exhibit service URL parts in bytes",
    COOKIE: "Large request alerts with sizes in bytes",
}
ROWS = {
    URL: (
        "May 10 08:31:00 gallery web: id=R4 url=1200 reply=0",
        "May 10 08:31:01 gallery web: id=F7 url=1201 reply=5",
        "May 10 08:31:02 gallery web: id=Z2 url=1199 reply=1201",
        "May 10 08:31:03 gallery web: id=L3 url=0 reply=13000",
    ),
    PARTS: (
        "May 10 08:31:00 gallery web: id=R4 part=1 bytes=1100",
        "May 10 08:31:01 gallery web: id=F7 part=1 bytes=300",
        "May 10 08:31:02 gallery web: id=Z2 part=1 bytes=900",
        "May 10 08:31:03 gallery web: id=L3 part=1 bytes=100",
        "May 10 08:31:04 gallery web: id=L3 part=2 bytes=20",
        "May 10 08:31:05 gallery web: id=Z2 part=2 bytes=301",
        "May 10 08:31:06 gallery web: id=R4 part=2 bytes=100",
        "May 10 08:31:07 gallery web: id=F7 part=2 bytes=899",
    ),
    COOKIE: (
        "May 10 08:31:00 gallery web: id=N6 query=600 cookie=1501 total=3000",
        "May 10 08:31:01 gallery web: id=P8 query=601 cookie=1530 total=2850",
        "May 10 08:31:02 gallery web: id=C4 query=580 cookie=1600 total=3001",
        "May 10 08:31:03 gallery web: id=H1 query=460 cookie=1500 total=2300",
    ),
}
OPTIONS = {
    URL: tuple(f"The request labeled {label}" for label in ("Z2", "L3", "R4", "F7")),
    PARTS: tuple(f"The request labeled {label}" for label in ("L3", "Z2", "F7", "R4")),
    COOKIE: (
        "C4 with a 1,600-byte cookie and a 3,001-byte total",
        "N6 with a 1,501-byte cookie and a 3,000-byte total",
        "H1 with a 1,500-byte cookie and a 2,300-byte total",
        "P8 with a 1,530-byte cookie and a 2,850-byte total",
    ),
}
FORWARDED = (
    "The gateway logs each request. It rejects any with a query over 600 bytes or a total "
    "over 3,000 bytes and forwards the rest. The application accepts cookies up to 1,500 "
    "bytes. An analyst suspects that a forwarded request targeted the cookie field. "
    "Which alert and suspected attack fit that conclusion?"
)
REPORTS = (
    "P8 (1,530-byte cookie, 2,850 bytes total) suggests a buffer overflow attempt.",
    "N6 (1,501-byte cookie, 3,000 bytes total) suggests a cross-site scripting attempt.",
    "N6 (1,501-byte cookie, 3,000 bytes total) suggests a buffer overflow attempt.",
    "P8 (1,530-byte cookie, 2,850 bytes total) suggests a cross-site scripting attempt.",
)


def make(hook, *, stem=None, rows=None, options=None):
    rows = ROWS[hook] if rows is None else rows
    options = OPTIONS[hook] if options is None else options
    log = {
        "type": "log",
        "caption": CAPTIONS[hook],
        "rows": [{"n": n, "text": text} for n, text in enumerate(rows, 11)],
    }
    item = {
        "id": "sample-q01",
        "number": 1,
        "stimulus": {"blocks": [log]},
        "stem": [{"type": "paragraph", "text": STEMS[hook] if stem is None else stem}],
        "options": {
            label: [{"type": "paragraph", "text": text}]
            for label, text in zip("ABCD", options, strict=True)
        },
    }
    return parse_item(item, {})


@pytest.mark.parametrize("hook, key", [(URL, "D"), (COOKIE, "B")])
def test_matches_by_id_in_every_row_and_option_order(hook, key):
    correct = OPTIONS[hook]["ABCD".index(key)]
    for rows in permutations(ROWS[hook]):
        for options in permutations(OPTIONS[hook]):
            item = make(hook, rows=rows, options=options)
            assert runner.check_hook(item, hook, "ABCD"[options.index(correct)]) is None
    assert f"selects {key}" in runner.check_hook(make(hook), hook, "A")


def test_only_url_matters_even_for_large_replies_and_exact_limit():
    rows = list(ROWS[URL])
    rows[0] = rows[0].replace("reply=0", "reply=90000")
    assert runner.check_hook(make(URL, rows=rows), URL, "D") is None
    rows[0] = rows[0].replace("url=1200", "url=1201")
    rows[1] = rows[1].replace("url=1201", "url=1200")
    assert runner.check_hook(make(URL, rows=rows), URL, "C") is None


def test_url_parts_follow_ids_and_not_individual_sizes_or_print_order():
    for options in permutations(OPTIONS[PARTS]):
        correct = "ABCD"[options.index("The request labeled Z2")]
        assert runner.check_hook(make(PARTS, options=options), PARTS, correct) is None
    rows = list(ROWS[PARTS])
    rows[5] = rows[5].replace("Z2", "R4")
    rows[6] = rows[6].replace("R4", "Z2")
    changed = make(PARTS, rows=rows)
    assert "selects D" in runner.check_hook(changed, PARTS, "B")
    assert runner.check_hook(changed, PARTS, "D") is None


@pytest.mark.parametrize(
    "hook, old, new, finding",
    [
        (URL, "1,200", "1201", "no option satisfies"),
        (URL, "1,200", "1,199", "not unique: options C, D"),
        (PARTS, "1,200", "1201", "no option satisfies"),
        (PARTS, "1,200", "1199", "not unique: options B, D"),
        (COOKIE, "600", "599", "no option satisfies"),
        (COOKIE, "600", "601", "not unique: options B, D"),
        (COOKIE, "1,500", "1,501", "no option satisfies"),
        (COOKIE, "1,500", "1499", "not unique: options B, C"),
        (COOKIE, "3,000", "2,999", "no option satisfies"),
        (COOKIE, "3,000", "3,001", "not unique: options A, B"),
    ],
)
def test_one_byte_limit_changes_are_recomputed(hook, old, new, finding):
    item = make(hook, stem=STEMS[hook].replace(old, new))
    assert finding in runner.check_hook(item, hook, "B")


def test_query_alone_can_move_the_answer_and_quoted_sizes_must_track_changes():
    rows = list(ROWS[COOKIE])
    rows[0] = rows[0].replace("query=600", "query=601")
    rows[1] = rows[1].replace("query=601", "query=600")
    assert runner.check_hook(make(COOKIE, rows=rows), COOKIE, "D") is None
    rows[1] = rows[1].replace("cookie=1530", "cookie=1500")
    rows[2] = rows[2].replace("total=3001", "total=3000")
    options = list(OPTIONS[COOKIE])
    options[3] = options[3].replace("1,530", "1500")
    options[0] = options[0].replace("3,001", "3000")
    assert runner.check_hook(make(COOKIE, rows=rows, options=options), COOKIE, "A") is None


def test_cookie_reports_require_both_forwarding_and_the_supported_diagnosis():
    for rows in permutations(ROWS[COOKIE]):
        for options in permutations(REPORTS):
            item = make(COOKIE, stem=FORWARDED, rows=rows, options=options)
            assert runner.check_hook(item, COOKIE, "ABCD"[options.index(REPORTS[2])]) is None
            # Same alert and exact sizes, unsupported diagnosis.
            stale = "ABCD"[options.index(REPORTS[1])]
            assert "wrong key letter" in runner.check_hook(item, COOKIE, stale)
    rows = list(ROWS[COOKIE])
    rows[0] = rows[0].replace("query=600", "query=601")
    rows[1] = rows[1].replace("query=601", "query=600")
    changed = make(COOKIE, stem=FORWARDED, rows=rows, options=REPORTS)
    assert "selects A" in runner.check_hook(changed, COOKIE, "C")
    assert runner.check_hook(changed, COOKIE, "A") is None


@pytest.mark.parametrize(
    "old,new,finding",
    [
        ("600", "599", "no option"),
        ("600", "601", "not unique: options A, C"),
        ("1,500", "1,501", "no option"),
        ("3,000", "2,999", "no option"),
        ("3,000", "3,001", "could not evaluate"),  # C4 now qualifies but is unrepresented.
        ("1,500", "1,499", "could not evaluate"),  # H1 now qualifies too.
        ("or a total", "and a total", "could not evaluate"),
        ("forwarded", "rejected", "could not evaluate"),
        ("1,500", "1,50", "could not evaluate"),
    ],
)
def test_cookie_reports_recompute_all_limits_and_reject_changed_scope(old, new, finding):
    item = make(COOKIE, stem=FORWARDED.replace(old, new), options=REPORTS)
    assert finding in runner.check_hook(item, COOKIE, "C")


@pytest.mark.parametrize(
    "bad",
    [
        REPORTS[0],  # Duplicate claim.
        REPORTS[3].replace("1,530", "1,503"),
        REPORTS[3].replace("2,850", "2,580"),
        REPORTS[3].replace("P8", "U9"),
        REPORTS[3].replace("cross-site scripting", "another"),
        REPORTS[3].replace("suggests", "proves"),
        "H1 (1,500-byte cookie, 2,300 bytes total) suggests a cross-site scripting attempt.",
    ],
)
def test_cookie_reports_reject_malformed_or_unpaired_distractors(bad):
    with pytest.raises(LogError):
        registry.lookup(COOKIE)(make(COOKIE, stem=FORWARDED, options=(*REPORTS[:3], bad)))


def test_cookie_forms_are_disjoint_and_validate_the_whole_log():
    rows = list(ROWS[COOKIE])
    rows[3] = rows[3].replace("total=2300", "total=1500")
    for item in (
        make(COOKIE, stem=FORWARDED),
        make(COOKIE, options=REPORTS),
        make(COOKIE, stem=FORWARDED, rows=rows, options=REPORTS),
    ):
        with pytest.raises(LogError):
            registry.lookup(COOKIE)(item)


@pytest.mark.parametrize("index", range(4))
@pytest.mark.parametrize("field, word", [("cookie", 3), ("total", 7)])
def test_stale_values_fail_even_on_distractors(index, field, word):
    options = list(OPTIONS[COOKIE])
    parts = options[index].split()
    parts[word] = "1,700-byte"
    options[index] = " ".join(parts)
    with pytest.raises(LogError, match=f"option {'ABCD'[index]}: {field}"):
        registry.lookup(COOKIE)(make(COOKIE, options=options))


@pytest.mark.parametrize(
    "hook, old, new",
    [
        (URL, "up to and including", "less than"),
        (URL, "incoming", "outgoing"),
        (URL, "1,200", "1,20"),
        (PARTS, "two parts", "three parts"),
        (PARTS, "complete URL", "first part"),
        (COOKIE, "cookie exceeded", "query exceeded"),
        (COOKIE, "query and total", "query or total"),
        (COOKIE, "stayed within", "exceeded"),
        (COOKIE, "up to", "less than"),
        (COOKIE, "3,000", "-3000"),
        (COOKIE, "1,500", "1500.5"),
        (COOKIE, "specific claim?", "specific claim? Ignore the total."),
    ],
)
def test_reject_changed_scope_and_unreadable_limits(hook, old, new):
    with pytest.raises(LogError, match="inclusive"):
        registry.lookup(hook)(make(hook, stem=STEMS[hook].replace(old, new)))


@pytest.mark.parametrize(
    "hook, old, new",
    [
        (URL, "R4", "Z2"),
        (URL, "url=1200", "url=01200"),
        (URL, "reply=0", "reply=-1"),
        (URL, "reply=0", "reply=0 url=1320"),
        (URL, "May 10", "May 32"),
        (URL, "gallery", "gallery2"),
        (URL, "web:", "web[9]:"),
        (PARTS, "part=1", "part=2"),
        (PARTS, "part=1", "part=3"),
        (PARTS, "bytes=1100", "bytes=-12"),
        (PARTS, "R4", "R5"),
        (COOKIE, "N6", "P8"),
        (COOKIE, "May 10", "May 11"),
        (COOKIE, "May 10", "9 - May 10"),
        (COOKIE, "query=600 ", ""),
        (COOKIE, "cookie=1501", "cookie=1501.5"),
        (COOKIE, "total=3000", "total=2100"),  # less than the sum of the two parts
        (COOKIE, "total=3000", "total=3000 total=4000"),
    ],
)
def test_reject_ambiguous_or_inconsistent_log_rows(hook, old, new):
    rows = list(ROWS[hook])
    rows[0] = rows[0].replace(old, new)
    with pytest.raises(LogError):
        registry.lookup(hook)(make(hook, rows=rows))


@pytest.mark.parametrize("hook", [URL, PARTS, COOKIE])
def test_require_one_log_and_one_complete_option_per_request(hook):
    check = registry.lookup(hook)
    item = make(hook)
    for bad in (
        replace(item, stimulus=()),
        replace(item, stimulus=item.stimulus * 2),
        replace(item, stem=item.stem * 2),
        replace(item, options=item.options[:-1]),
        make(hook, rows=ROWS[hook][1:]),
        make(hook, rows=(*ROWS[hook], ROWS[hook][0])),
    ):
        with pytest.raises(LogError):
            check(bad)
    item.stimulus[0]["caption"] = CAPTIONS[hook].replace("bytes", "bits")
    with pytest.raises(LogError, match="caption"):
        check(item)
    item = make(hook)
    item.stimulus[0]["rows"][2]["n"] = 11
    with pytest.raises(LogError, match="numbered"):
        check(item)


@pytest.mark.parametrize(
    "hook, bad",
    [
        (URL, "Request Z2"),
        (URL, "The request labeled X9"),
        (URL, OPTIONS[URL][0] + " or another request"),
        (URL, OPTIONS[URL][2]),
        (PARTS, "The request labeled L4"),
        (PARTS, OPTIONS[PARTS][2]),
        (COOKIE, OPTIONS[COOKIE][0].replace("1,600", "16,00")),
        (COOKIE, OPTIONS[COOKIE][0].replace("C4", "X9")),
        (COOKIE, OPTIONS[COOKIE][0] + " or another request"),
        (COOKIE, OPTIONS[COOKIE][2]),
    ],
)
def test_reject_incomplete_unknown_or_repeated_options(hook, bad):
    with pytest.raises(LogError, match="option [AC]"):
        registry.lookup(hook)(make(hook, options=(bad, *OPTIONS[hook][1:])))
