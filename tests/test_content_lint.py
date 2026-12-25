"""Regression tests for `apcy registry check`, `apcy lint safety` and `apcy lint style`.

Every test builds a small throwaway repository (a copy of `registry/`, the fixture exams and the
seeded content) and runs the real command line entry point against it.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy.cli import main as cli_main
from apcy.content_lint import BC_CATEGORIES, CATEGORIES, Denylist, read_words
from apcy.yamlio import load_yaml

REPO = Path(__file__).resolve().parents[1]
ITEM = "exams/exam-1/items/q01.yaml"


# -- harness ---------------------------------------------------------------------------------


class Repo:
    """A throwaway repository root with the real registry config and the fixture exams."""

    def __init__(self, root: Path, monkeypatch: pytest.MonkeyPatch, capsys: Any) -> None:
        self.root = root
        self.monkeypatch = monkeypatch
        self.capsys = capsys
        shutil.copytree(REPO / "registry", root / "registry")
        # Only fx-mini and fx-full are copied here. Leave the other address blocks
        # available to synthetic exams. The repository test covers the full registry.
        self.registry(
            fixtures={
                "usernames": ["a", "b", "fixture", "fixture-sender", "fixture-team"],
                "hostnames": ["host-a", "host-b"],
                "address_blocks": ["10.0.0.0/24", "10.0.1.0/24"],
                "file_names": ["a.txt", "b.txt", "c.txt"],
            }
        )
        self.add_fixture("fx-mini")

    def add_fixture(self, name: str) -> None:
        """Copy one fixture exam; only fx-mini is there by default to keep the tests quick."""
        shutil.copytree(REPO / "exams/fixtures" / name, self.root / "exams/fixtures" / name)

    def write(self, relative: str, data: Any) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8")
        return path

    def registry(self, **namespaces: dict[str, list[str]]) -> None:
        """Replace entries of the registry; `exam_1=...` keys become `exam-1`."""
        path = self.root / "registry/scenarios.yaml"
        data = load_yaml(path)
        for name, entries in namespaces.items():
            data["namespaces"][name.replace("_", "-")].update(entries)
        path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")

    def config(self, name: str, lines: list[str]) -> None:
        (self.root / "registry" / name).write_text("\n".join(lines) + "\n", encoding="utf-8")

    def run(self, *args: str) -> tuple[int, str, str]:
        self.monkeypatch.chdir(self.root)
        self.monkeypatch.setattr(sys, "argv", ["apcy", *args])
        try:
            cli_main()
            code = 0
        except SystemExit as exit_:
            code = int(exit_.code or 0)
        captured = self.capsys.readouterr()
        return code, captured.out, captured.err

    def registry_check(self) -> tuple[int, str, str]:
        return self.run("registry", "check")

    def safety(self) -> tuple[int, str, str]:
        return self.run("lint", "safety")

    def style(self) -> tuple[int, str, str]:
        return self.run("lint", "style")


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Any) -> Repo:
    return Repo(tmp_path, monkeypatch, capsys)


def paragraph(text: Any) -> list[dict[str, Any]]:
    return [{"type": "paragraph", "text": text}]


def blocks(value: Any) -> list[dict[str, Any]]:
    """Blocks as given, or a paragraph holding the text or inline runs."""
    if isinstance(value, list) and value and isinstance(value[0], dict) and "type" in value[0]:
        return value
    return paragraph(value)


def item(
    stem: Any = "Which statement is correct?",
    options: dict[str, Any] | None = None,
    key: str = "D",
    explanation: Any = "The keyed option matches the evidence.",
    **extra: Any,
) -> dict[str, Any]:
    options = options or {
        "A": "Option text alpha.",
        "B": "Option text bravo.",
        "C": "Option text delta.",
        "D": "Option text gamma.",
    }
    data: dict[str, Any] = {
        "schema_version": 1,
        "id": "exam-1-q01",
        "exam": "exam-1",
        "number": 1,
        "stem": blocks(stem),
        "options": {name: blocks(value) for name, value in options.items()},
        "key": key,
        "explanation": blocks(explanation),
    }
    data.update(extra)
    return data


def write_item(repo: Repo, number: int = 1, exam: str = "exam-1", **kwargs: Any) -> Path:
    data = item(**kwargs)
    data["id"] = f"{exam}-q{number:02d}"
    data["number"] = number
    return repo.write(f"exams/{exam}/items/q{number:02d}.yaml", data)


def write_frq_with(repo: Repo, blocks: list[dict[str, Any]], exam: str = "exam-1") -> None:
    repo.write(
        f"exams/{exam}/frq.yaml",
        {
            "schema_version": 1,
            "exam": exam,
            "title": "Placeholder",
            "sources": [{"id": "S1", "title": "Log", "kind": "log", "blocks": blocks}],
            "parts": [],
        },
    )


def log_block(*rows: str) -> list[dict[str, Any]]:
    return [{"type": "log", "rows": [{"n": n, "text": text} for n, text in enumerate(rows, 1)]}]


def failing(result: tuple[int, str, str], *needles: str) -> None:
    code, _, err = result
    assert code == 1, err
    for needle in needles:
        assert needle in err, err


def passing(result: tuple[int, str, str]) -> None:
    code, out, err = result
    assert code == 0, err
    assert "content lint passed" in out


# -- acceptance: the repository itself -------------------------------------------------------


@pytest.mark.parametrize("args", [["registry", "check"], ["lint", "safety"], ["lint", "style"]])
def test_checked_in_fixtures_pass_each_gate(args: list[str]) -> None:
    result = subprocess.run(
        [sys.executable, "-m", "apcy.cli", *args],
        capture_output=True,
        text=True,
        check=False,
        cwd=REPO,
        env={"PYTHONPATH": str(REPO / "tools"), "PATH": ""},
    )
    assert result.returncode == 0, result.stderr
    assert "content lint passed" in result.stdout


def test_all_three_gates_are_registered_for_make_check() -> None:
    gates = (REPO / "registry/gates.txt").read_text(encoding="utf-8").splitlines()
    for command in ("registry check", "lint safety", "lint style"):
        assert f"uv run apcy {command}" in gates
    assert "apcy.gates" in (REPO / "Makefile").read_text(encoding="utf-8")


def test_unknown_lint_command_is_a_usage_error(repo: Repo) -> None:
    assert repo.run("lint", "bogus")[0] == 2
    assert repo.run("lint")[0] == 2


def test_denylist_is_seeded_with_two_hundred_distinct_names() -> None:
    names = read_words(REPO, "registry/real-orgs-denylist.txt")
    assert len({name.casefold() for name in names}) >= 200
    for original in ("google", "microsoft", "department of defense", "fbi"):
        assert original in names


def test_every_denylist_name_is_found_inside_prose() -> None:
    names = read_words(REPO, "registry/real-orgs-denylist.txt")
    denylist = Denylist(names)
    for name in names:
        sentence = f"An analyst at {name.upper()} received mail."
        assert denylist.search(sentence), name


def test_checked_in_config_lists_match_the_issue() -> None:
    assert set(read_words(REPO, "registry/absolute-words.txt")) == {
        "always", "never", "must", "only", "all", "none", "every", "impossible",
    }  # fmt: skip
    assert set(read_words(REPO, "registry/production-words.txt")) == {
        "council", "reviewer", "verify", "blueprint", "slot",
    }  # fmt: skip


# -- safety ----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "text",
    [
        "The server at 198.51.100.7 answered.",
        "The server at 10.255.255.255 answered.",
        "The server at 172.16.0.1 and 172.31.255.255 answered.",
        "The server at 192.168.1.1, 192.0.2.1 and 203.0.113.250 answered.",
        "The loopback address 127.255.255.254 answered.",
        "The server at 2001:db8::1 answered.",
        "The server at 2001:DB8:ffff:ffff::1 answered.",
        "The subnet 2001:db8:1::/48 is local.",
        "Open https://[2001:db8::1]:8080/login now.",
        "The address 2001:db8::1. Then the next step.",
        "The address 2001:db8::1: refused.",
        "At 10:15:30 on 2026-01-01T00:00:00Z the MAC 00:1A:2B:3C:4D:5E logged in.",
        "Visit example.com. Then visit www.example.net, or mail.corp.example.org!",
        "Visit EXAMPLE.COM and Host.Example.TEST.",
        "See https://EXAMPLE.COM/Path and HTTPS://Server.Example.ORG:8443/a?b=c#d",
        "Fetch https://server.example.org/report.csv today.",
        "Open report.csv, backup.zip and notes.txt, not badsite.txt.",
        "Visit https://localhost:8080/ or http://www.corp.invalid/.",
        "Write to alice@corp.example.test or BOB@EXAMPLE.COM.",
        "Section 2.1.C.1 and version 2.10 of 1.2.3 apply, e.g. here, i.e. there.",
    ],
)
def test_safe_text_passes(repo: Repo, text: str) -> None:
    write_item(repo, stem=text)
    passing(repo.safety())


@pytest.mark.parametrize(
    ("text", "value"),
    [
        ("The server at 8.8.8.8 answered.", "8.8.8.8"),
        ("The server at 11.0.0.1 answered.", "11.0.0.1"),
        ("The server at 172.32.0.1 answered.", "172.32.0.1"),
        ("The server at 192.169.0.1 answered.", "192.169.0.1"),
        ("The server at 198.51.101.1 answered.", "198.51.101.1"),
        ("The server at 203.0.114.1 answered.", "203.0.114.1"),
        ("The server at 192.0.3.1 answered.", "192.0.3.1"),
        ("Nothing but 255.255.255.255 here.", "255.255.255.255"),
        ("The server 999.1.1.1 answered.", "999.1.1.1"),
        ("The server 010.0.0.1 answered.", "010.0.0.1"),
        ("The server at 2001:4860:4860::8888 answered.", "2001:4860:4860::8888"),
        ("The server at 2001:db9::1 answered.", "2001:db9::1"),
        ("The server at 2001:db7:ffff::1 answered.", "2001:db7:ffff::1"),
        ("The server at fe80::1 answered.", "fe80::1"),
        ("The server at ::1 answered.", "::1"),
        ("The server at 2606:4700:4700::1111%eth0 answered.", "2606:4700:4700::1111"),
        ("The server at ::ffff:8.8.8.8 answered.", "::ffff:8.8.8.8"),
        ("Open https://[2001:4860:4860::8888]/ now.", "2001:4860:4860::8888"),
        ("Open http://[2606:4700::1111]:8080/x now.", "2606:4700::1111"),
        ("Open http://8.8.8.8:8080/ now.", "8.8.8.8"),
        ("Open http://user:pw@8.8.4.4/ now.", "8.8.4.4"),
        ("Visit unreserved.co.", "unreserved.co"),
        ("Visit unreserved.co, then stop.", "unreserved.co"),
        ("Visit https://unregistered/path today.", "unregistered"),
        ("Visit https://badsite.txt/ today.", "badsite.txt"),
        ("Visit https://BADSITE.COM/x today.", "BADSITE.COM"),
        ("Visit https://example.com.evil.net/x today.", "example.com.evil.net"),
        ("Visit https://notexample.com/ today.", "notexample.com"),
        ("Visit notexample.org today.", "notexample.org"),
        ("Visit www.shop.co.uk today.", "www.shop.co.uk"),
        ("Visit evil.test.com today.", "evil.test.com"),
        ("Mail alice@evil.com now.", "evil.com"),
        ("Mail alice@evil.txt now.", "evil.txt"),
        ("Go to Example.Org.Evil.io.", "Example.Org.Evil.io"),
    ],
)
def test_unsafe_text_fails_naming_file_and_value(repo: Repo, text: str, value: str) -> None:
    write_item(repo, stem=text)
    failing(repo.safety(), ITEM, value)


@pytest.mark.parametrize(
    "text",
    [
        "An analyst at Google received mail.",
        "An analyst at GOOGLE received mail.",
        "an analyst at google received mail",
        "Ask the Department of Defense.",
        "Ask the Department  of\nDefense.",
        "Ask the department-of-defense.",
        "The AT&T outage was long.",
        "She works for Amazon Web Services, then left.",
        "Contact support@microsoft-update.example.test now.",
        "A Ｇｏｏｇｌｅ analyst wrote.",
        "A Goo​gle analyst wrote.",
        "The (Cisco) router, Cisco's firewall.",
    ],
)
def test_real_organizations_are_found_inside_prose(repo: Repo, text: str) -> None:
    write_item(repo, stem=text)
    failing(repo.safety(), ITEM, "denylist")


@pytest.mark.parametrize(
    "text",
    [
        "The CIA triad names confidentiality, integrity and availability.",
        "Googleplex is not a listed name.",
        "A googled answer and a microsoftware word.",
        "Threat intel and slack space are course terms.",
        "A target shell on Windows and Linux.",
    ],
)
def test_course_vocabulary_is_not_an_organization(repo: Repo, text: str) -> None:
    write_item(repo, stem=text)
    passing(repo.safety())


@pytest.mark.parametrize(
    "build",
    [
        lambda text: {"stem": text},
        lambda text: {"options": {"A": text, "B": "Two.", "C": "Three.", "D": "Four."}},
        lambda text: {"explanation": text},
        lambda text: {"stem": [{"type": "code", "variant": "terminal", "text": f"ping {text}"}]},
        lambda text: {
            "stem": [{"type": "list", "style": "ordered", "items": [["a ", {"em": text}]]}]
        },
        lambda text: {
            "stem": [{"type": "table", "columns": ["host"], "rows": [[["x ", {"code": text}]]]}]
        },
        lambda text: {
            "stem": [
                {
                    "type": "message",
                    "headers": [{"name": "To", "value": text}],
                    "body": paragraph("x"),
                }
            ]
        },
        lambda text: {
            "stem": [{"type": "excerpt", "title": "Doc", "body": [{"type": "code", "text": text}]}]
        },
        lambda text: {"stem": log_block("2026-01-01T00:00:00Z host-a daemon[1]: " + text)},
        lambda text: {"option_evidence": {"A": text}},
        lambda text: {"runner_up": {"option": "B", "why": text}},
        lambda text: {"stimulus": {"blocks": paragraph(text)}},
    ],
    ids=[
        "stem",
        "option",
        "explanation",
        "terminal",
        "list-run",
        "table-cell",
        "message-header",
        "excerpt-code",
        "log-row",
        "option-evidence",
        "runner-up",
        "inline-stimulus",
    ],  # fmt: skip
)
def test_safety_reads_every_rendered_place(repo: Repo, build: Any) -> None:
    data = item()
    data.update(build("8.8.8.8"))
    data["options"] = {key: blocks(value) for key, value in data["options"].items()}
    repo.write(ITEM, data)
    failing(repo.safety(), "8.8.8.8")


def test_safety_scans_stimuli_frqs_and_manifests(repo: Repo) -> None:
    repo.write(
        "exams/exam-1/stimuli/exam-1-s01.yaml",
        {"id": "exam-1-s01", "title": "Set", "blocks": paragraph("Server 8.8.8.8 replied.")},
    )
    write_frq_with(repo, log_block("2026-01-01T00:00:00Z host-a daemon[1]: from 1.1.1.1"))
    repo.write("exams/exam-1/manifest.yaml", {"title": "Ask Google", "section1": {}})
    failing(repo.safety(), "exam-1-s01.yaml", "8.8.8.8", "frq.yaml", "1.1.1.1", "manifest.yaml")


def test_safety_reports_a_broken_content_file(repo: Repo) -> None:
    path = repo.root / ITEM
    path.parent.mkdir(parents=True)
    path.write_text("key: [unterminated\n", encoding="utf-8")
    failing(repo.safety(), ITEM)


def test_safety_needs_its_config_files(repo: Repo) -> None:
    (repo.root / "registry/real-orgs-denylist.txt").unlink()
    failing(repo.safety(), "real-orgs-denylist.txt")


def test_denylist_is_extendable(repo: Repo) -> None:
    write_item(repo, stem="A Zeta Widgets analyst wrote.")
    passing(repo.safety())
    repo.config("real-orgs-denylist.txt", ["# extra", "zeta widgets"])
    failing(repo.safety(), "Zeta Widgets", "denylist")


def test_registered_file_names_are_not_domains(repo: Repo) -> None:
    write_item(repo, stem="Open capture.bundle now.")
    failing(repo.safety(), "capture.bundle")
    repo.registry(exam_1={"file_names": ["capture.bundle"]})
    passing(repo.safety())


def test_safety_does_not_check_registry_ownership(repo: Repo) -> None:
    write_item(repo, stem="Server host-z at 192.0.2.5 and alice@corp.example.test.")
    passing(repo.safety())


# -- style -----------------------------------------------------------------------------------


def opts(
    a: Any, b: Any = "Beta one.", c: Any = "Gamma one.", d: Any = "Delta one."
) -> dict[str, Any]:
    return {"A": a, "B": b, "C": c, "D": d}


@pytest.mark.parametrize(
    "option",
    [
        "All of the above",
        "all of the above.",
        "None of the above",
        "NONE OF THE ABOVE",
        "None  of   the above",
        "None of\nthe above",
        ["None of the ", {"em": "above"}],
        ["No", {"em": "ne of the above"}],
        ["None ", {"code": "of"}, " the ", {"em": "above"}],
        [{"em": "All"}, " of the above"],
        "Choose none of the above here",
    ],
)
def test_all_or_none_of_the_above_fails(repo: Repo, option: Any) -> None:
    write_item(repo, options=opts("Alpha one.", b=option))
    failing(repo.style(), ITEM, "options.B", "of the above")


def test_none_of_the_above_in_a_figure_alt_text_fails(repo: Repo) -> None:
    figure = [
        {"type": "figure", "src": "figures/x.svg", "alt": "None of the above", "caption": "X"}
    ]
    write_item(repo, options=opts("Alpha one.", b=figure))
    failing(repo.style(), "options.B")


@pytest.mark.parametrize(
    "word", ["always", "never", "must", "only", "all", "none", "every", "impossible"]
)
@pytest.mark.parametrize("template", ["It is {} true.", "{}", "Is {}.", "{}-way"])
def test_absolute_words_in_options_fail(repo: Repo, word: str, template: str) -> None:
    write_item(repo, options=opts("Alpha one.", b=template.format(word.upper())))
    failing(repo.style(), ITEM, "options.B", f"'{word}'")


@pytest.mark.parametrize(
    "option",
    [
        ["alw", {"em": "ays"}, " applies"],
        ["ne", {"code": "ver"}, " applies"],
        [{"em": "on"}, "ly this"],
    ],
)
def test_absolute_words_hidden_by_inline_formatting_fail(repo: Repo, option: Any) -> None:
    write_item(repo, options=opts("Alpha one.", b=option))
    failing(repo.style(), "options.B")


@pytest.mark.parametrize("text", ["Allocate memory", "Alley", "Nonetheless", "Everyone", "Only1"])
def test_words_that_merely_contain_an_absolute_word_pass(repo: Repo, text: str) -> None:
    write_item(repo, options=opts("Alpha one.", b=text))
    code, _, err = repo.style()
    assert code == 0, err


def test_absolute_words_are_read_from_the_config_file(repo: Repo) -> None:
    write_item(repo, options=opts("Alpha one.", b="Guaranteed result."))
    passing(repo.style())
    repo.config("absolute-words.txt", ["# list", "guaranteed"])
    failing(repo.style(), "'guaranteed'")
    write_item(repo, options=opts("Alpha one.", b="Never done."))
    passing(repo.style())


def test_fixture_exams_get_no_absolute_word_exemption(repo: Repo) -> None:
    path = repo.root / "exams/fixtures/fx-mini/items/q02.yaml"
    data = load_yaml(path)
    data["options"]["A"] = paragraph("This always happens.")
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    failing(repo.style(), "fx-mini/items/q02.yaml", "options.A", "'always'")


def test_absolute_words_in_the_stem_are_allowed(repo: Repo) -> None:
    write_item(repo, stem="Which of these is never done?")
    passing(repo.style())


def sized_items(repo: Repo, exam: str, total: int, longest_keys: int) -> None:
    """`total` items; the key is the unique longest option in the first `longest_keys` of them."""
    for number in range(1, total + 1):
        if number <= longest_keys:
            options = opts(
                "Option text here plus",
                "Option text here.",
                "Option text here!",
                "Option text here?",
            )
        else:
            options = opts(
                "Option text here.",
                "Option text here plus",
                "Option text here!",
                "Option text here?",
            )
        write_item(repo, number, exam, options=options, key="A")


@pytest.mark.parametrize(
    ("total", "longest", "fails"),
    [(10, 0, False), (10, 3, False), (10, 4, True), (5, 2, True), (5, 1, False), (1, 1, True)],
)
def test_key_longest_share_limit(repo: Repo, total: int, longest: int, fails: bool) -> None:
    sized_items(repo, "exam-1", total, longest)
    if fails:
        failing(repo.style(), "exams/exam-1", "keys are longest in")
    else:
        passing(repo.style())


def test_forty_percent_exam_fails_with_its_percentage(repo: Repo) -> None:
    sized_items(repo, "exam-1", 5, 2)
    failing(repo.style(), "exams/exam-1: keys are longest in 40% of items (limit 30%)")


def test_longest_key_share_is_measured_per_exam_not_pooled(repo: Repo) -> None:
    shutil.rmtree(repo.root / "exams/fixtures")
    sized_items(repo, "fixtures/fx-a", 5, 2)
    sized_items(repo, "fixtures/fx-b", 5, 0)
    sized_items(repo, "exam-2", 10, 3)
    failing(repo.style(), "exams/fixtures/fx-a: keys are longest in 40%")
    _, _, err = repo.style()
    assert "fx-b" not in err
    assert "exams/exam-2" not in err


def test_a_tied_longest_option_does_not_count_against_the_key(repo: Repo) -> None:
    for number in range(1, 6):
        write_item(repo, number, options=opts("Same size", "Same size", "Same size", "Same size"))
    passing(repo.style())


def test_option_length_counts_inline_runs_without_inserted_spaces(repo: Repo) -> None:
    runs = ["ab", {"em": "cd"}, "e", {"code": "fgh"}, "ij"]  # ten visible characters
    write_item(repo, options=opts(runs, "12345", "12345", "12345"))
    code, _, err = repo.style()
    assert code == 0
    assert "1.8 times" in err
    assert "(10 characters)" in err and "shortest (5)" in err


def test_inline_formatting_does_not_inflate_the_longest_key_share(repo: Repo) -> None:
    """Runs `ab`+`cd`+`ef` show six characters; joined with spaces they would look like eight."""
    for number in range(1, 6):
        runs = ["ab", {"em": "cd"}, {"code": "ef"}]
        write_item(repo, number, options=opts(runs, "1234567", "1234567", "1234567"), key="A")
    passing(repo.style())


def test_inline_formatting_cannot_hide_a_longest_key_violation(repo: Repo) -> None:
    for number in range(1, 6):
        runs = ["abc", {"em": "def"}, {"code": "ghij"}]  # ten characters, or twelve with spaces
        options = opts(runs, "123456789", "123456789", "123456789")
        write_item(repo, number, options=options, key="A" if number <= 2 else "B")
    failing(repo.style(), "exams/exam-1: keys are longest in 40% of items (limit 30%)")


def test_option_length_ignores_block_metadata(repo: Repo) -> None:
    write_item(repo, options=opts("abcde", "abcdefghij", "abcdefg", "abcdefgh"))
    code, _, err = repo.style()
    assert code == 0
    assert (
        f"{ITEM}: warning: longest option (10 characters) exceeds 1.8 times the shortest (5)" in err
    )


@pytest.mark.parametrize(
    ("shortest", "longest", "warns"),
    [
        ("abcde", "abcdefghi", False),
        ("abcde", "abcdefghij", True),
        ("a", "ab", True),
        ("ab", "ab", False),
        ("a" * 10, "b" * 18, False),
        ("a" * 10, "b" * 19, True),
    ],
)
def test_length_ratio_warning_boundary(
    repo: Repo, shortest: str, longest: str, warns: bool
) -> None:
    write_item(repo, options=opts(shortest, longest, shortest, shortest))
    code, _, err = repo.style()
    assert code == 0, err
    assert ("1.8 times" in err) is warns


def test_option_with_only_a_figure_has_no_visible_length(repo: Repo) -> None:
    figure = [{"type": "figure", "src": "figures/x.svg", "alt": "A diagram"}]
    write_item(repo, options=opts(figure, "Text option.", "Text option.", "Text option."))
    code, _, err = repo.style()
    assert code == 0 and "warning" not in err


def test_multi_block_option_counts_every_block(repo: Repo) -> None:
    blocks = [
        {"type": "paragraph", "text": "abcde"},
        {"type": "list", "style": "ordered", "items": [["ab", {"em": "cd"}], "efgh"]},
        {"type": "log", "rows": [{"n": 99, "text": "abc"}]},
        {"type": "table", "columns": ["x"], "rows": [["yz"]]},
    ]
    write_item(repo, options=opts(blocks, "a" * 40, "a" * 40, "a" * 40))
    code, _, err = repo.style()
    assert code == 0 and "warning" in err


@pytest.mark.parametrize("word", ["council", "reviewer", "verify", "blueprint", "slot"])
@pytest.mark.parametrize("template", ["The {} said so.", "{}", "Then {}."])
def test_production_words_in_explanations_fail(repo: Repo, word: str, template: str) -> None:
    write_item(repo, explanation=template.format(word.title()))
    failing(repo.style(), ITEM, f"'{word}'", "explanation")


@pytest.mark.parametrize(
    "explanation",
    [
        ["veri", {"em": "fy"}, " the claim"],
        ["The ", {"code": "council"}, " approved"],
        ["The slo", {"em": "t"}],
    ],
)
def test_production_words_hidden_by_inline_formatting_fail(repo: Repo, explanation: Any) -> None:
    write_item(repo, explanation=explanation)
    failing(repo.style(), "explanation")


def test_production_words_in_other_blocks_of_an_explanation_fail(repo: Repo) -> None:
    data = item()
    data["explanation"] = [
        {"type": "paragraph", "text": "Fine."},
        {
            "type": "list",
            "style": "unordered",
            "items": ["Fine.", ["See the ", {"em": "blueprint"}]],
        },
    ]
    repo.write(ITEM, data)
    failing(repo.style(), "'blueprint'")


def test_production_words_outside_explanations_are_not_flagged(repo: Repo) -> None:
    write_item(repo, stem="Which council reviewer will verify the slot?", review_note="blueprint")
    passing(repo.style())


def test_production_words_are_read_from_the_config_file(repo: Repo) -> None:
    write_item(repo, explanation="The draft was approved.")
    passing(repo.style())
    repo.config("production-words.txt", ["draft"])
    failing(repo.style(), "'draft'")
    write_item(repo, explanation="The council agreed.")
    passing(repo.style())


def test_style_needs_its_config_files(repo: Repo) -> None:
    (repo.root / "registry/absolute-words.txt").unlink()
    failing(repo.style(), "absolute-words.txt")


@pytest.mark.parametrize(
    ("text", "needle"),
    [
        ("Broken � text", "U+FFFD"),
        ("Private  use", "private-use character U+E000"),
        ("Private  use", "private-use character U+F8FF"),
        ("Plane 15 \U000f0000 use", "private-use character U+F0000"),
        ("Plane 16 \U0010fffd use", "private-use character U+10FFFD"),
        ("Bell \x07 char", "control character U+0007"),
        ("Null-ish \x01 char", "control character U+0001"),
        ("Escape \x1b[0m", "control character U+001B"),
        ("Delete \x7f char", "control character U+007F"),
        ("Next line \x85 char", "control character U+0085"),
        ("C1 \x9f char", "control character U+009F"),
        ("Noncharacter ￾ char", "noncharacter U+FFFE"),
        ("cafÃ© au lait", "mojibake"),
        ("Itâ\u0080\u0099s", "mojibake"),
        ("Ã¼ber", "mojibake"),
        ("smile ð\u009f\u0098\u0080", "U+0098" if False else "control character"),
        ("Ã¢â\u0082¬â\u0084¢", "mojibake"),
        ("quote â€™ here", "mojibake"),
        ("dash â€“ here", "mojibake"),
        ("smile ðŸ˜€", "mojibake"),
    ],
)
@pytest.mark.parametrize("place", ["stem", "option", "explanation", "stimulus", "frq"])
def test_broken_text_fails_in_items_stimuli_and_frqs(
    repo: Repo, place: str, text: str, needle: str
) -> None:
    if place == "stem":
        write_item(repo, stem=text)
        target = ITEM
    elif place == "option":
        write_item(repo, options=opts("Alpha one.", b=text))
        target = ITEM
    elif place == "explanation":
        write_item(repo, explanation=text)
        target = ITEM
    elif place == "stimulus":
        repo.write(
            "exams/exam-1/stimuli/exam-1-s01.yaml",
            {"id": "exam-1-s01", "title": "Set", "blocks": paragraph(text)},
        )
        target = "stimuli/exam-1-s01.yaml"
    else:
        write_frq_with(repo, log_block(text))
        target = "exam-1/frq.yaml"
    failing(repo.style(), target, needle)


@pytest.mark.parametrize(
    "text",
    [
        "Café au lait, naïve façade, señor, über, Ångström",
        "Emoji \U0001f600 and CJK 漢字 and arrows →",
        "Tabs\tand\nnewlines\r\nare fine",
        "Quotes “like this” and ‘this’ and a dash – here …",
        "Multiplication 3 × 4 and degrees 90° and © 2026",
    ],
)
def test_legitimate_unicode_passes(repo: Repo, text: str) -> None:
    write_item(repo, stem=text)
    passing(repo.style())


def test_broken_text_is_not_reported_by_the_safety_gate(repo: Repo) -> None:
    write_item(repo, stem="Broken � text")
    passing(repo.safety())


# -- registry: the file itself ---------------------------------------------------------------


def loaded(repo: Repo) -> dict[str, Any]:
    return load_yaml(repo.root / "registry/scenarios.yaml")


def save(repo: Repo, data: Any) -> None:
    (repo.root / "registry/scenarios.yaml").write_text(
        yaml.safe_dump(data, sort_keys=False), encoding="utf-8"
    )


def test_registry_covers_every_namespace_and_category() -> None:
    data = load_yaml(REPO / "registry/scenarios.yaml")
    assert list(data["namespaces"]) == [
        "exam-1", "exam-2", "exam-3", "exam-4", "exam-5", "study", "fixtures",
        "bc-1", "bc-2", "bc-3", "bc-4", "bc-5",
        "sat-1", "sat-2", "sat-3", "sat-4", "sat-5",
        "trainer", "trainer-u1", "trainer-u2", "trainer-u3", "trainer-u4", "trainer-u5",
    ]  # fmt: skip
    for namespace, entries in data["namespaces"].items():
        short = namespace.startswith(("bc-", "sat-")) or namespace == "trainer"
        wanted = BC_CATEGORIES if short else CATEGORIES
        assert list(entries) == list(wanted)


# -- Calculus BC namespaces (decision log #336, D2, 2026-12-21) ---------------------------------


def test_the_bc_pilot_settings_are_registered_under_bc_1() -> None:
    bc = load_yaml(REPO / "registry/scenarios.yaml")["namespaces"]["bc-1"]
    assert "film set lighting rig" in bc["settings"]
    assert {"camera dolly", "spotlight", "vertical mast", "steel cable"} <= set(bc["objects"])
    assert {"cleaning robot", "glass tower face", "guard rail"} <= set(bc["objects"])


def test_a_bc_namespace_lists_settings_objects_and_people_only(repo: Repo) -> None:
    repo.registry(bc_2={"hostnames": ["bc-host"]})
    failing(repo.registry_check(), "hostnames")


def test_a_bc_namespace_may_not_be_missing(repo: Repo) -> None:
    path = repo.root / "registry/scenarios.yaml"
    data = load_yaml(path)
    del data["namespaces"]["bc-3"]
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    failing(repo.registry_check(), "bc-3")


@pytest.mark.parametrize("category", ["settings", "objects", "people"])
def test_two_forms_may_not_share_a_setting_object_or_person(repo: Repo, category: str) -> None:
    shared = {"settings": "boat yard", "objects": "pulley block", "people": "Rhea Dunmore"}[
        category
    ]
    repo.registry(bc_2={category: [shared]}, bc_4={category: [shared]})
    failing(repo.registry_check(), shared, "appears in namespaces bc-2 and bc-4")


def test_a_bc_setting_may_not_reuse_a_cybersecurity_setting(repo: Repo) -> None:
    repo.registry(bc_2={"settings": ["platform ticket hall"]})
    failing(repo.registry_check(), "platform ticket hall", "exam-1", "bc-2")


def test_a_bc_entry_is_not_denied_by_the_check_when_it_is_a_new_object(repo: Repo) -> None:
    repo.registry(bc_2={"objects": ["wooden crate"]})
    passing(repo.registry_check())


def test_registered_fixture_identifiers_live_under_the_fixtures_namespace() -> None:
    fixtures = load_yaml(REPO / "registry/scenarios.yaml")["namespaces"]["fixtures"]
    assert {"host-a", "host-b"} <= set(fixtures["hostnames"])
    assert "example.invalid" in fixtures["domains"]
    assert {"fixture-sender", "fixture-team", "fixture"} <= set(fixtures["usernames"])
    assert fixtures["address_blocks"]


@pytest.mark.parametrize(
    ("mutate", "needle"),
    [
        (lambda d: d["namespaces"]["exam-1"].clear(), "'organizations' is a required property"),
        (lambda d: d["namespaces"]["exam-2"].pop("hostnames"), "namespaces.exam-2"),
        (lambda d: d["namespaces"]["exam-3"].update(hostnamez=[]), "hostnamez"),
        (lambda d: d["namespaces"].pop("study"), "'study' is a required property"),
        (lambda d: d["namespaces"].update(**{"exam-6": {}}), "exam-6"),
        (lambda d: d.update(extra=1), "extra"),
        (
            lambda d: d["namespaces"]["exam-1"].update(hostnames="web01"),
            "namespaces.exam-1.hostnames",
        ),
        (
            lambda d: d["namespaces"]["exam-1"].update(hostnames=[1]),
            "namespaces.exam-1.hostnames[0]",
        ),
        (lambda d: d["namespaces"]["exam-1"].update(hostnames=["a", "a"]), "non-unique"),
        (lambda d: d["namespaces"]["exam-1"].update(people=[""]), "namespaces.exam-1.people[0]"),
        (
            lambda d: d["namespaces"]["exam-1"].update(people=[" Dana"]),
            "namespaces.exam-1.people[0]",
        ),
        (lambda d: d.pop("namespaces"), "'namespaces' is a required property"),
    ],
)
def test_registry_is_validated_against_its_schema(repo: Repo, mutate: Any, needle: str) -> None:
    data = loaded(repo)
    mutate(data)
    save(repo, data)
    failing(repo.registry_check(), "registry/scenarios.yaml", needle)


def test_schema_errors_stop_the_check_before_ownership(repo: Repo) -> None:
    write_item(repo, stem="Server 192.0.2.5 and host-z.")
    data = loaded(repo)
    data["namespaces"]["exam-1"].pop("people")
    save(repo, data)
    code, _, err = repo.registry_check()
    assert code == 1
    assert "not registered" not in err


def test_missing_or_broken_registry_fails(repo: Repo) -> None:
    (repo.root / "registry/scenarios.yaml").write_text("namespaces: [", encoding="utf-8")
    failing(repo.registry_check(), "scenarios.yaml")
    (repo.root / "registry/scenarios.yaml").unlink()
    failing(repo.registry_check(), "scenarios.yaml")


@pytest.mark.parametrize(
    ("category", "bad"),
    [
        ("address_blocks", "192.0.2.5/24"),
        ("address_blocks", "not-a-block"),
        ("address_blocks", "192.0.2.0/33"),
        ("hostnames", "bad host"),
        ("domains", "-bad.example.test"),
        ("domains", "double..dot.test"),
    ],
)
def test_registry_entries_must_be_well_formed(repo: Repo, category: str, bad: str) -> None:
    repo.registry(exam_1={category: [bad]})
    failing(repo.registry_check(), bad)


def test_registry_entries_may_not_name_real_organizations(repo: Repo) -> None:
    repo.registry(exam_1={"organizations": ["Google"]})
    failing(repo.registry_check(), "Google", "denylist")


def test_duplicates_after_normalization_within_a_namespace_fail(repo: Repo) -> None:
    repo.registry(exam_1={"hostnames": ["web01", "WEB01"]})
    failing(repo.registry_check(), "WEB01", "duplicate")
    repo.registry(exam_1={"hostnames": [], "people": ["Dana  Whitfield", "dana whitfield"]})
    failing(repo.registry_check(), "duplicate")


# -- registry: ownership across namespaces ---------------------------------------------------


@pytest.mark.parametrize(
    ("category", "first", "second"),
    [
        ("hostnames", "web01", "web01"),
        ("hostnames", "web01", "WEB01"),
        ("hostnames", "web01.", "web01"),
        ("hostnames", "web01.corp.example.test", "Web01.Corp.Example.Test."),
        ("hostnames", "web01.corp.example.test", "corp.example.test"),
        ("domains", "corp.example.test", "CORP.example.TEST"),
        ("domains", "example.test", "corp.example.test"),
        ("domains", "corp.example.test", "mail.corp.example.test"),
        ("organizations", "Northwind Traders", "northwind  traders"),
        ("usernames", "alice", "ALICE"),
        ("people", "Dana Whitfield", "dana whitfield"),
        ("file_names", "notes.txt", "Notes.TXT"),
        ("sectors", "healthcare", "Healthcare"),
        ("settings", "a small clinic", "A Small Clinic"),
        ("address_blocks", "192.0.2.0/24", "192.0.2.0/24"),
        ("address_blocks", "192.0.2.0/24", "192.0.2.128/25"),
        ("address_blocks", "10.0.0.0/8", "10.1.2.0/24"),
        ("address_blocks", "2001:db8::/32", "2001:db8:1::/48"),
    ],
)
def test_an_entry_in_two_namespaces_fails(
    repo: Repo, category: str, first: str, second: str
) -> None:
    repo.registry(exam_1={category: [first]}, exam_2={category: [second]})
    code, _, err = repo.registry_check()
    assert code == 1, err
    assert "exam-1" in err and "exam-2" in err, err


def test_a_hostname_reused_in_two_exam_namespaces_names_it(repo: Repo) -> None:
    repo.registry(exam_3={"hostnames": ["host-q"]}, exam_4={"hostnames": ["host-q"]})
    failing(repo.registry_check(), "registry/scenarios.yaml", "host-q", "exam-3", "exam-4")


def test_address_blocks_of_different_families_do_not_overlap(repo: Repo) -> None:
    repo.registry(
        exam_1={"address_blocks": ["192.0.2.0/24"]}, exam_2={"address_blocks": ["2001:db8::/32"]}
    )
    passing(repo.registry_check())


def test_neighbouring_blocks_and_unrelated_names_are_allowed(repo: Repo) -> None:
    repo.registry(
        exam_1={
            "address_blocks": ["192.0.2.0/25"],
            "hostnames": ["web01"],
            "domains": ["corp-a.example.test"],
            "usernames": ["alice"],
        },
        exam_2={
            "address_blocks": ["192.0.2.128/25"],
            "hostnames": ["web02", "web01.other.example.test"],
            "domains": ["corp-b.example.test"],
            "usernames": ["bob"],
        },
    )
    passing(repo.registry_check())


# -- registry: artifacts belong to their file's namespace ------------------------------------

ALICE = {
    "usernames": ["alice"],
    "hostnames": ["web01"],
    "domains": ["corp.example.test"],
    "address_blocks": ["192.0.2.0/24", "2001:db8:1::/48"],
    "organizations": ["Northwind Traders", "Zeta Dynamics Inc"],
    "people": ["Dana Whitfield"],
    "file_names": ["capture.bundle"],
}


@pytest.mark.parametrize(
    "text",
    [
        "Mail alice@corp.example.test today.",
        "Mail ALICE@CORP.EXAMPLE.TEST. today.",
        "The server web01.corp.example.test and mail.corp.example.test answered.",
        "The server at 192.0.2.42 answered.",
        "The server at 192.0.2.0 and 192.0.2.255 answered.",
        "The server at [2001:db8:1::5]:443 answered.",
        "Open https://[2001:db8:1::5]/ now.",
        "Open https://web01.corp.example.test:8443/a/b.csv now.",
        "Open https://alice@web01.corp.example.test/ now.",
        "ssh alice@web01 and ssh alice@corp.example.test",
        "Zeta Dynamics Inc and Northwind Traders and Dana Whitfield met.",
        "Ask Zeta Dynamics Inc. about it.",
        "Open capture.bundle and notes.txt now.",
    ],
)
def test_registered_artifacts_pass(repo: Repo, text: str) -> None:
    repo.registry(exam_1=ALICE)
    write_item(repo, stem=text)
    passing(repo.registry_check())


@pytest.mark.parametrize(
    ("text", "value"),
    [
        ("The server at 192.0.3.1 answered.", "192.0.3.1"),
        ("The server at 8.8.8.8 answered.", "8.8.8.8"),
        ("The server at 2001:db8:2::5 answered.", "2001:db8:2::5"),
        ("Open https://[2001:db8:2::5]/ now.", "2001:db8:2::5"),
        ("Mail mallory@corp.example.test today.", "mallory"),
        ("Mail alice@other.example.test today.", "other.example.test"),
        ("Mail alice@example.test today.", "example.test"),
        ("Mail alice@notcorp.example.test today.", "notcorp.example.test"),
        ("The server web02.lab.example.test answered.", "web02.lab.example.test"),
        ("Visit unreserved.co.", "unreserved.co"),
        ("Visit https://unregistered/path today.", "unregistered"),
        ("Visit https://badsite.txt/ today.", "badsite.txt"),
        ("Visit https://server.example.org/report.csv today.", "server.example.org"),
        ("ssh alice@web02", "web02"),
        ("ssh mallory@web01", "mallory"),
        ("Contact Acme Widgets Inc today.", "Acme Widgets Inc"),
        ("Contact Zeta Dynamics Corp today.", "Zeta Dynamics Corp"),
        ("Login user=mallory failed.", "mallory"),
        ("Failed password for invalid user mallory from 192.0.2.5", "mallory"),
    ],
)
def test_unregistered_artifacts_fail(repo: Repo, text: str, value: str) -> None:
    repo.registry(exam_1=ALICE)
    write_item(repo, stem=text)
    failing(repo.registry_check(), ITEM, value, "not registered in exam-1")


@pytest.mark.parametrize(
    ("text", "value"),
    [
        ("The server at 198.51.100.9 answered.", "198.51.100.9"),
        ("The server at [2001:db8:9::1]:80 answered.", "2001:db8:9::1"),
        ("Mail bob@corp.example.test today.", "bob"),
        ("Mail alice@lab.example.test today.", "lab.example.test"),
        ("The host db01 answered.", "db01"),
        ("The host db01.lab.example.test answered.", "db01.lab.example.test"),
        ("Open https://db01/ now.", "db01"),
        ("Ask Initech Systems Inc today.", "Initech Systems Inc"),
        ("Ask Initech Systems about it.", "Initech Systems"),
        ("Ask Eve Hollis about it.", "Eve Hollis"),
        ("Open sysmon-trace.pcap and a notes file.", "sysmon-trace.pcap"),
        ("Login user=bob failed.", "bob"),
    ],
)
def test_artifacts_owned_by_another_exam_fail(repo: Repo, text: str, value: str) -> None:
    repo.registry(
        exam_1=ALICE,
        exam_2={
            "usernames": ["bob"],
            "hostnames": ["db01", "db01.lab.example.test"],
            "domains": ["lab.example.test"],
            "address_blocks": ["198.51.100.0/24", "2001:db8:9::/48"],
            "organizations": ["Initech Systems", "Initech Systems Inc"],
            "people": ["Eve Hollis"],
            "file_names": ["sysmon-trace.pcap"],
        },
    )
    write_item(repo, stem=text)
    failing(repo.registry_check(), ITEM, value, "belongs to namespace exam-2, not exam-1")


def test_a_hostname_from_another_exam_in_an_frq_log_fails(repo: Repo) -> None:
    repo.registry(exam_1=ALICE, exam_2={"hostnames": ["db01"]})
    write_frq_with(
        repo,
        log_block(
            "2026-01-01T00:00:00Z web01 sshd[1]: accepted",
            "2026-01-01T00:00:01Z db01 sshd[2]: accepted",
        ),
    )
    failing(repo.registry_check(), "exams/exam-1/frq.yaml", "db01", "belongs to namespace exam-2")
    _, _, err = repo.registry_check()
    assert "web01" not in err


def test_a_bare_hostname_in_a_log_must_be_registered(repo: Repo) -> None:
    repo.registry(exam_1=ALICE)
    write_frq_with(repo, log_block("Jan  3 10:00:00 db99 sshd[1]: accepted"))
    failing(repo.registry_check(), "db99", "not registered in exam-1")


def test_a_plain_word_username_of_another_exam_is_only_caught_in_code_and_logs(repo: Repo) -> None:
    repo.registry(exam_1=ALICE, exam_2={"usernames": ["backup"], "hostnames": ["svc-store"]})
    write_item(repo, stem="Perform a backup before the update.")
    passing(repo.registry_check())
    write_item(repo, stem=[{"type": "code", "variant": "terminal", "text": "su backup"}])
    failing(repo.registry_check(), "backup", "username belongs to namespace exam-2")
    write_item(repo, stem="Connect to svc-store first.")
    failing(repo.registry_check(), "svc-store", "hostname belongs to namespace exam-2")


def test_an_organization_of_another_exam_is_found_inside_prose(repo: Repo) -> None:
    repo.registry(exam_1=ALICE, exam_2={"organizations": ["Contoso Freight"]})
    write_item(repo, stem="A clerk at CONTOSO  FREIGHT reported it.")
    failing(repo.registry_check(), "CONTOSO  FREIGHT", "organization belongs to namespace exam-2")


def test_a_registered_username_and_a_registered_domain_combine_into_an_email(repo: Repo) -> None:
    repo.registry(exam_1={"usernames": ["alice"], "domains": ["corp.example.test"]})
    write_item(repo, stem="Mail alice@corp.example.test.")
    passing(repo.registry_check())
    repo.registry(exam_1={"usernames": []})
    failing(repo.registry_check(), "alice", "username is not registered")


def test_address_block_containment_not_string_equality(repo: Repo) -> None:
    repo.registry(exam_1={"address_blocks": ["192.0.2.0/24"]})
    write_item(repo, stem="Hosts 192.0.2.42 and 192.0.2.1 talk.")
    passing(repo.registry_check())
    repo.registry(exam_1={"address_blocks": ["192.0.2.0/27"]})
    failing(repo.registry_check(), "192.0.2.42")


def test_dns_names_are_normalized_before_lookup(repo: Repo) -> None:
    repo.registry(
        exam_1={"hostnames": ["Web01.Corp.Example.Test."], "domains": ["Lab.Example.Test"]}
    )
    write_item(
        repo, stem="See web01.corp.example.test, WEB01.CORP.EXAMPLE.TEST. and a.LAB.example.test."
    )
    passing(repo.registry_check())


def test_fixture_exams_are_not_exempt_from_ownership(repo: Repo) -> None:
    data = loaded(repo)
    data["namespaces"]["fixtures"]["hostnames"].remove("host-a")
    save(repo, data)
    failing(repo.registry_check(), "exams/fixtures/fx-mini", "host-a", "not registered in fixtures")


def test_fixture_artifacts_may_not_be_registered_in_an_exam_namespace(repo: Repo) -> None:
    repo.registry(exam_1={"hostnames": ["host-a"]})
    failing(repo.registry_check(), "host-a", "fixtures", "exam-1")


@pytest.mark.parametrize(
    ("category", "entry", "needle"),
    [
        ("hostnames", "host-b", "host-b"),
        ("usernames", "fixture-team", "fixture-team"),
        ("domains", "example.invalid", "example.invalid"),
        ("address_blocks", "10.0.1.0/24", "10.0.1."),
    ],
)
def test_every_identifier_the_fixtures_use_must_stay_registered(
    repo: Repo, category: str, entry: str, needle: str
) -> None:
    repo.add_fixture("fx-full")
    data = loaded(repo)
    data["namespaces"]["fixtures"][category].remove(entry)
    save(repo, data)
    failing(repo.registry_check(), "exams/fixtures/", needle, "not registered in fixtures")


def test_a_content_directory_without_a_namespace_fails(repo: Repo) -> None:
    repo.write("exams/exam-9/items/q01.yaml", item())
    failing(repo.registry_check(), "exams/exam-9/items/q01.yaml", "no namespace exam-9")


def test_exam_files_are_checked_against_their_own_namespace(repo: Repo) -> None:
    repo.registry(exam_1=ALICE, exam_2={"hostnames": ["db01"]})
    repo.write("exams/exam-2/items/q01.yaml", item(stem="Server web01 and db01."))
    failing(repo.registry_check(), "exams/exam-2/items/q01.yaml", "web01")
    _, _, err = repo.registry_check()
    assert "db01" not in err


def test_stimuli_and_frqs_are_checked_too(repo: Repo) -> None:
    repo.registry(exam_1=ALICE)
    repo.write(
        "exams/exam-1/stimuli/exam-1-s01.yaml",
        {"id": "exam-1-s01", "title": "Set", "blocks": paragraph("Server 8.8.8.8 replied.")},
    )
    write_frq_with(repo, log_block("2026-01-01T00:00:00Z web01 daemon[1]: from 203.0.113.9"))
    failing(repo.registry_check(), "exam-1-s01.yaml", "8.8.8.8", "frq.yaml", "203.0.113.9")


def test_record_metadata_is_not_scanned_for_artifacts(repo: Repo) -> None:
    write_item(
        repo,
        stem="Plain text.",
        scenario="fixture.scenario-name",
        verification={"kind": "computed", "hook": "fixture.log-line"},
        calibration_anchor="v1.2.3.4",
    )
    passing(repo.registry_check())


def test_a_malformed_address_fails_the_ownership_check_too(repo: Repo) -> None:
    repo.registry(exam_1=ALICE)
    write_item(repo, stem="The server 999.1.1.1 answered.")
    failing(repo.registry_check(), ITEM, "999.1.1.1", "malformed")


# -- second review: context-sensitive reading ------------------------------------------------

READER = {
    "usernames": ["alice", "alice.smith"],
    "hostnames": ["web01", "router"],
    "domains": ["corp.example.test", "local.test", "inside.test"],
    "address_blocks": ["192.0.2.0/24", "2001:db8::/32"],
    "organizations": ["Lakeview, Inc.", "North Ridge High School Inc"],
    "file_names": ["capture.bundle"],
}


def code_stem(text: str) -> list[dict[str, Any]]:
    return [{"type": "code", "variant": "terminal", "text": text}]


# 1. IP literals with a packet port suffix or a field label


@pytest.mark.parametrize(
    ("text", "value"),
    [
        ("Packets from 8.8.8.8.53 arrived.", "8.8.8.8.53"),
        ("Packets from 2001:db9::5.443 arrived.", "2001:db9::5.443"),
        ("Fields src:2001:db9::5 and dst:2606:4700::1111 appear.", "2001:db9::5"),
        ("The field dst:8.8.4.4 appears.", "8.8.4.4"),
        ("The field src=2001:db9::5 appears.", "2001:db9::5"),
        ("Mapped ::ffff:8.8.8.8.53 appears.", "::ffff:8.8.8.8"),
        ("Packets from 8.8.8.8.53, then more.", "8.8.8.8.53"),
        ("Packets from 8.8.8.8.99999 arrived.", "8.8.8.8.99999"),
        ("Packets from 999.1.1.1.53 arrived.", "999.1.1.1"),
        ("Open http://8.8.8.8.53/x now.", "8.8.8.8.53"),
        ("Header Host: 8.8.8.8.53", "8.8.8.8"),
    ],
)
def test_ip_literals_cannot_hide_behind_a_port_suffix_or_a_field_label(
    repo: Repo, text: str, value: str
) -> None:
    write_item(repo, stem=[{"type": "paragraph", "text": text}], explanation=text)
    failing(repo.safety(), ITEM, value)
    repo.registry(exam_1=READER)
    failing(repo.registry_check(), ITEM, value)


@pytest.mark.parametrize(
    "text",
    [
        "Packets from 192.0.2.7.53 arrived.",
        "Packets from 2001:db8::5.443 arrived.",
        "Fields src:2001:db8::5 and dst:192.0.2.9 appear.",
        "The field src=2001:db8::5 appears.",
        "The packet 192.0.2.7.53. Then more.",
        "The times 10:15:30.5 and 00:1A:2B:3C:4D:5E and ts:10:15:30 are not addresses.",
    ],
)
def test_reserved_literals_with_a_port_suffix_or_label_pass_both_gates(
    repo: Repo, text: str
) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem=text)
    passing(repo.safety())
    passing(repo.registry_check())


def test_a_label_that_could_be_an_ipv6_group_is_not_stripped(repo: Repo) -> None:
    """`cafe:` may be the first group of an address, so the whole token is the address."""
    write_item(repo, stem="The field cafe:2001:db8::5 appears.")
    failing(repo.safety(), "cafe:2001:db8::5")


def test_unregistered_reserved_literals_with_a_suffix_fail_ownership(repo: Repo) -> None:
    repo.registry(exam_1={"address_blocks": ["192.0.2.0/24", "2001:db8:1::/48"]})
    write_item(repo, stem="From 198.51.100.7.53 and src:2001:db8:5::5 and 192.0.2.7.53.")
    failing(repo.registry_check(), "198.51.100.7.53", "2001:db8:5::5")
    _, _, err = repo.registry_check()
    assert "192.0.2.7" not in err
    passing(repo.safety())


# 2. URL authorities: the userinfo ends at the last @, sentence punctuation is not the host


@pytest.mark.parametrize(
    ("text", "value"),
    [
        ("Read https://inside.test;@outside.co/ now.", "outside.co"),
        ("Read https://inside.test:pw;x@outside.co/ now.", "outside.co"),
        ("Read https://inside.test,@outside.co/ now.", "outside.co"),
        ("Read https://a.test@b.test@outside.co/ now.", "outside.co"),
        ("Read https://inside.test;outside.co/x now.", "outside.co"),
        ("Read https://inside.test;@8.8.8.8:80/ now.", "8.8.8.8"),
        ("Read https://inside.test;@[2606:4700::1111]/ now.", "2606:4700::1111"),
    ],
)
def test_url_authority_does_not_stop_at_a_semicolon(repo: Repo, text: str, value: str) -> None:
    write_item(repo, stem=text)
    failing(repo.safety(), ITEM, value)
    repo.registry(exam_1=READER)
    failing(repo.registry_check(), ITEM, value, "not registered in exam-1")


@pytest.mark.parametrize(
    "text",
    [
        "Read https://local.test:8443. Then stop.",
        "Read https://local.test:8443, then stop.",
        "Read (https://local.test:8443).",
        "Read https://local.test:8443; then stop.",
        "Read https://local.test. Then stop.",
        "Read https://alice@web01.corp.example.test:8443/a now.",
        "Read https://alice:secret@local.test/ now.",
        "Read https://[2001:db8::5]:443. Then stop.",
        "Read https://192.0.2.5:8443. Then stop.",
        "Read https://local.test/a and https://inside.test/b.",
    ],
)
def test_prose_punctuation_after_a_url_is_not_part_of_its_host(repo: Repo, text: str) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem=text)
    passing(repo.safety())
    passing(repo.registry_check())


def test_a_url_host_is_still_checked_when_punctuation_follows(repo: Repo) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem="Read https://other.test:8443. Then stop.")
    failing(repo.registry_check(), "other.test", "not registered in exam-1")
    write_item(repo, stem="Read https://outside.co:8443. Then stop.")
    failing(repo.safety(), "outside.co")


# 3. A file name needs file context; a registered name or a file extension is not enough


@pytest.mark.parametrize(
    "text",
    [
        "Visit www.bank.sh today.",
        "Visit www.news.zip today.",
        "Open www.bank.sh today.",
        "Download www.news.zip today.",
        "Run www.bank.sh now.",
        "Visit outside.co today.",
        "Contact bank.sh for details.",
        "Go to news.zip and read.",
        "The sites bank.sh and news.zip are linked.",
        "Visit bank.sh, then open report.csv.",
    ],
)
def test_bare_external_domains_cannot_pass_as_file_names(repo: Repo, text: str) -> None:
    repo.registry(
        exam_1={"file_names": ["www.bank.sh", "www.news.zip", "outside.co", "bank.sh", "news.zip"]}
    )
    write_item(repo, stem=text)
    code, _, err = repo.safety()
    assert code == 1, err
    assert any(
        name in err for name in ("www.bank.sh", "www.news.zip", "outside.co", "bank.sh", "news.zip")
    )
    code, _, err = repo.registry_check()
    assert code == 1, err


@pytest.mark.parametrize(
    "text",
    [
        "Open backup.zip now.",
        "Run backup.sh now.",
        "Open the file named backup.sh now.",
        "Download report.md and notes.py today.",
        "Open report.csv, backup.zip and notes.txt, not badsite.txt.",
        "Run ./backup.sh now.",
        "Edit /etc/app/server.key now.",
        "Copy C:\\logs\\export.zip now.",
        "Save it as report.md file.",
        "The attachment report.md was sent.",
        "Open capture.bundle now.",
        "Open outside.co now.",
    ],
)
def test_genuine_file_context_keeps_a_file_name_a_file(repo: Repo, text: str) -> None:
    repo.registry(exam_1={"file_names": ["capture.bundle", "outside.co"]})
    write_item(repo, stem=text)
    passing(repo.safety())
    passing(repo.registry_check())


def test_file_context_in_code_blocks(repo: Repo) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem=code_stem("cat notes.md\nbash backup.sh\nrm -f old.zip\nzip -r a.zip ."))
    passing(repo.safety())
    write_item(repo, stem=code_stem("curl bank.sh\nping www.news.zip"))
    failing(repo.safety(), "bank.sh", "www.news.zip")


def test_a_permission_listing_names_files(repo: Repo) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem=code_stem("-rw-r--r-- 1 alice staff 12 Jan 3 10:00 backup.zip"))
    passing(repo.safety())


def test_a_file_column_names_files(repo: Repo) -> None:
    table = [{"type": "table", "columns": ["File", "Host"], "rows": [["report.md", "report.md"]]}]
    write_item(repo, stem=table)
    failing(repo.safety(), "stem[0].rows[0][1]")
    _, _, err = repo.safety()
    assert "rows[0][0]" not in err


def test_extensions_that_cannot_be_a_domain_are_files_without_context(repo: Repo) -> None:
    write_item(repo, stem="See Node.js, notes.txt and report.csv.")
    passing(repo.safety())


def test_a_file_in_a_url_path_is_a_file_but_the_host_is_not(repo: Repo) -> None:
    write_item(repo, stem="Fetch https://server.example.org/a/backup.zip today.")
    passing(repo.safety())
    write_item(repo, stem="Fetch https://bank.sh/a/backup.zip today.")
    failing(repo.safety(), "bank.sh")


def test_tld_extensions_are_read_from_the_config_file(repo: Repo) -> None:
    write_item(repo, stem="Visit bank.sh today.")
    failing(repo.safety(), "bank.sh")
    repo.config("tld-extensions.txt", ["# none"])
    passing(repo.safety())
    repo.config("tld-extensions.txt", ["sh"])
    failing(repo.safety(), "bank.sh")
    (repo.root / "registry/tld-extensions.txt").unlink()
    failing(repo.safety(), "tld-extensions.txt")


# 4. Names that are not hosts: standards, code and field values


@pytest.mark.parametrize(
    "text",
    [
        "The 802.1X port and 802.11ax radios use TLS.",
        "Wi-Fi 6 is 802.11ax and 802.1Q tags frames.",
        "Version 2.0.1-beta and 1.2.3 and SHA.256 and TLS.1.3 apply.",
        "In Python, import os.path first.",
        "In Python, from os.path import join first.",
        "Call hashlib.sha256(data) then compare.",
        "The filter src.ip=192.0.2.1 matches.",
        "The filter ip.addr == 192.0.2.1 matches.",
        "The log has user=alice.smith and user=alice.",
        "The log has account=alice.smith.",
        "The log has USER=alice.smith failed.",
    ],
)
def test_standards_modules_fields_and_values_are_not_hosts(repo: Repo, text: str) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem=text)
    passing(repo.safety())
    passing(repo.registry_check())


@pytest.mark.parametrize(
    "text",
    [
        "import os.path\nx = hashlib.sha256(data)\nos.path.join(a, b)\nfrom os.path import join",
        'ip.addr == 192.0.2.1 and http.host contains "x" and tcp.port == 443',
        "user=alice.smith src.ip=192.0.2.1 dst.host=web01",
    ],
)
def test_code_names_are_not_hosts_in_code_blocks(repo: Repo, text: str) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem=code_stem(text))
    passing(repo.safety())
    passing(repo.registry_check())


def test_a_user_value_that_looks_like_a_domain_is_a_username_only(repo: Repo) -> None:
    write_item(repo, stem="The log has user=mallory.smith failed.")
    passing(repo.safety())
    repo.registry(exam_1=READER)
    failing(repo.registry_check(), "mallory.smith", "username is not registered in exam-1")
    _, _, err = repo.registry_check()
    assert "domain is not registered" not in err


@pytest.mark.parametrize(
    ("text", "value"),
    [
        ("Call evil.co now.", "evil.co"),
        ("Call evil.co(now) later.", "evil.co"),
        ("Field evil.co=1 and see evil.co.", "evil.co"),
        ("The 802.1X port, then evil.co.", "evil.co"),
        ("Import os.path and visit evil.co.", "evil.co"),
        ("The setting src.ip=8.8.8.8 matters.", "8.8.8.8"),
        ("Login user=alice@evil.co failed.", "evil.co"),
        ("Login user=alice failed from evil.co", "evil.co"),
    ],
)
def test_code_exceptions_do_not_hide_external_hosts(repo: Repo, text: str, value: str) -> None:
    write_item(repo, stem=text)
    failing(repo.safety(), value)


def test_call_syntax_is_code_only_in_code_blocks(repo: Repo) -> None:
    write_item(repo, stem=code_stem("os.path.join(a, b)\nrequests.get(evil.co)"))
    failing(repo.safety(), "evil.co")
    _, _, err = repo.safety()
    assert "os.path" not in err


# 5. Networks must be wholly inside the allowed or the owned range


@pytest.mark.parametrize(
    ("text", "value"),
    [
        ("Allow 192.0.2.0/23 today.", "192.0.2.0/23"),
        ("Allow 192.0.2.0/22 today.", "192.0.2.0/22"),
        ("Allow 10.0.0.0/7 today.", "10.0.0.0/7"),
        ("Allow 172.16.0.0/11 today.", "172.16.0.0/11"),
        ("Allow 192.168.0.0/15 today.", "192.168.0.0/15"),
        ("Allow 0.0.0.0/0 today.", "0.0.0.0/0"),
        ("Allow 2001:db8::/31 today.", "2001:db8::/31"),
        ("Allow ::/0 today.", "::/0"),
        ("Allow 192.0.2.0/255.255.254.0 today.", "192.0.2.0/255.255.254.0"),
        ("Allow 192.0.2.0/0.0.1.255 today.", "192.0.2.0/0.0.1.255"),
        ("Allow 8.8.8.0/24 today.", "8.8.8.0/24"),
        ("Allow 192.0.2.0/33 today.", "192.0.2.0/33"),
        ("Allow 2001:db8::/129 today.", "2001:db8::/129"),
        ("Allow 192.0.2.0/24, 8.8.8.0/24.", "8.8.8.0/24"),
        ("Allow 127.0.0.0/7 today.", "127.0.0.0/7"),
    ],
)
def test_a_cidr_block_must_lie_wholly_inside_the_reserved_ranges(
    repo: Repo, text: str, value: str
) -> None:
    write_item(repo, stem=text)
    failing(repo.safety(), ITEM, value)


@pytest.mark.parametrize(
    "text",
    [
        "Allow 192.0.2.0/24 today.",
        "Allow 192.0.2.128/25 and 192.0.2.7/32 today.",
        "Allow 192.0.2.5/24 today.",
        "Allow 192.0.2.0/255.255.255.0 today.",
        "Allow 10.0.0.0/8 and 172.16.0.0/12 and 192.168.0.0/16 today.",
        "Allow 198.51.100.0/24 and 203.0.113.0/24 and 127.0.0.0/8 today.",
        "Allow 2001:db8::/32 and 2001:db8:1::/48 and 2001:db8::5/128 today.",
        "The ratio 1/2 and the date 10/12 and 192.0.2.1/foo are not networks.",
    ],
)
def test_a_cidr_block_inside_the_reserved_ranges_passes(repo: Repo, text: str) -> None:
    write_item(repo, stem=text)
    passing(repo.safety())


def test_a_network_may_not_exceed_the_registered_blocks(repo: Repo) -> None:
    repo.registry(exam_1={"address_blocks": ["192.0.2.0/24", "2001:db8:1::/48"]})
    write_item(repo, stem="Allow 192.0.2.0/24, 192.0.2.64/26 and 2001:db8:1:2::/64 today.")
    passing(repo.registry_check())
    write_item(repo, stem="Allow 192.0.2.0/23 today.")
    failing(repo.registry_check(), ITEM, "192.0.2.0/23", "network is not registered in exam-1")
    write_item(repo, stem="Allow 2001:db8::/32 today.")
    failing(repo.registry_check(), "2001:db8::/32", "not registered in exam-1")
    write_item(repo, stem="Allow 192.0.2.0/255.255.254.0 today.")
    failing(repo.registry_check(), "192.0.2.0/255.255.254.0")


def test_a_network_spanning_two_namespaces_is_owned_by_neither(repo: Repo) -> None:
    repo.registry(
        exam_1={"address_blocks": ["192.0.2.0/25"]}, exam_2={"address_blocks": ["192.0.2.128/25"]}
    )
    write_item(repo, stem="Allow 192.0.2.0/24 today.")
    failing(repo.registry_check(), "192.0.2.0/24", "not registered in exam-1")
    write_item(repo, stem="Allow 192.0.2.128/25 today.")
    failing(repo.registry_check(), "192.0.2.128/25", "belongs to namespace exam-2, not exam-1")


def test_a_malformed_network_fails_both_gates(repo: Repo) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem="Allow 192.0.2.0/33 and 192.0.2.0/255.0.255.0 today.")
    failing(repo.safety(), "192.0.2.0/33", "192.0.2.0/255.0.255.0", "malformed")
    failing(repo.registry_check(), "192.0.2.0/33", "malformed")


# 6. host=router is a hostname; bare localhost is harvested


def test_a_host_value_must_be_registered_as_a_hostname(repo: Repo) -> None:
    write_item(repo, stem=code_stem("host=router"))
    repo.registry(exam_1={"hostnames": ["router"]})
    passing(repo.registry_check())
    for category, entry in (
        ("hostnames", "other"),
        ("domains", "router"),
        ("usernames", "router"),
        ("organizations", "Router Inc"),
        ("people", "Router"),
        ("file_names", "router.txt"),
    ):
        repo.registry(exam_1={"hostnames": [], category: [entry]})
        failing(repo.registry_check(), ITEM, "router", "hostname is not registered in exam-1")


@pytest.mark.parametrize(
    "stem",
    [
        "The host=router answered.",
        "Open https://router/ now.",
        "Mail alice@router now.",
        "Jan  3 10:00:00 router sshd[1]: accepted",
        "hostname=Router",
        "src_host='router'",
    ],
)
def test_single_label_hosts_are_hostnames_in_every_form(repo: Repo, stem: str) -> None:
    write_item(repo, stem=code_stem(stem))
    repo.registry(exam_1={"usernames": ["alice"], "domains": ["router"]})
    failing(repo.registry_check(), "hostname is not registered in exam-1")
    assert "router" in repo.registry_check()[2].lower()
    repo.registry(exam_1={"hostnames": ["router"]})
    code, _, err = repo.registry_check()
    assert "hostname is not registered" not in err, err


@pytest.mark.parametrize(
    "text",
    [
        "Connect to localhost first.",
        "Connect to LocalHost: first.",
        "Connect to localhost:8080 first.",
        "Open https://localhost:8080/ first.",
        "The loopback (localhost) answers.",
        "ssh localhost",
        "Jan  3 10:00:00 localhost sshd[1]: accepted",
        "host=localhost",
    ],
)
def test_bare_localhost_must_be_registered(repo: Repo, text: str) -> None:
    repo.registry(exam_1={"hostnames": ["web01"]})
    write_item(repo, stem=text)
    passing(repo.safety())
    failing(repo.registry_check(), ITEM, "hostname is not registered in exam-1")
    assert "localhost" in repo.registry_check()[2].lower()
    repo.registry(exam_1={"hostnames": ["web01", "localhost"]})
    passing(repo.registry_check())


def test_localhost_inside_a_longer_name_is_not_the_bare_word(repo: Repo) -> None:
    repo.registry(exam_1={"hostnames": ["web01"], "domains": ["x.localhost"]})
    write_item(repo, stem="See x.localhost, mylocalhost, localhost-dev and localhost.x.test.")
    code, _, err = repo.registry_check()
    assert "hostname is not registered" not in err, err


def test_localhost_owned_by_another_exam_fails(repo: Repo) -> None:
    repo.registry(exam_1={"hostnames": ["web01"]}, exam_2={"hostnames": ["localhost"]})
    write_item(repo, stem="Connect to localhost first.")
    failing(repo.registry_check(), "localhost", "belongs to namespace exam-2, not exam-1")


# 7. Host headers, host= values and log levels


@pytest.mark.parametrize(
    "text",
    [
        "GET / HTTP/1.1\nHost: [2001:db8::5]:443",
        "GET / HTTP/1.1\nHost: [2001:db8::5]",
        "GET / HTTP/1.1\nHost: 2001:db8::5",
        "GET / HTTP/1.1\nhost: 192.0.2.5:8080",
        "GET / HTTP/1.1\nHost: web01.corp.example.test:8443",
        "GET / HTTP/1.1\nHost: web01",
        "host=2001:db8::5",
        "host=[2001:db8::5]:443",
        'host="2001:db8::5"',
        "src_host=192.0.2.5 dst_host=web01.corp.example.test",
        "hostname=192.0.2.9.53",
    ],
)
def test_registered_address_hosts_pass_in_headers_and_host_values(repo: Repo, text: str) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem=code_stem(text))
    passing(repo.safety())
    passing(repo.registry_check())


@pytest.mark.parametrize(
    ("text", "value"),
    [
        ("GET / HTTP/1.1\nHost: [2001:db8:9::5]:443", "2001:db8:9::5"),
        ("GET / HTTP/1.1\nHost: [2001:db9::5]:443", "2001:db9::5"),
        ("host=2001:db8:9::5", "2001:db8:9::5"),
        ("host=2001:db9::5", "2001:db9::5"),
        ("host=198.51.100.9", "198.51.100.9"),
        ("host=8.8.8.8.53", "8.8.8.8"),
    ],
)
def test_unregistered_address_hosts_fail_as_addresses(repo: Repo, text: str, value: str) -> None:
    repo.registry(exam_1={"address_blocks": ["2001:db8::/48"]})
    write_item(repo, stem=code_stem(text))
    failing(repo.registry_check(), value)
    _, _, err = repo.registry_check()
    assert "hostname" not in err, err


def test_an_address_host_is_never_read_as_a_hostname(repo: Repo) -> None:
    write_item(repo, stem=code_stem("Host: [2001:db8::5]:443\nhost=2001:db8::5"))
    repo.registry(exam_1={"address_blocks": ["2001:db8::/48"], "hostnames": []})
    passing(repo.registry_check())


@pytest.mark.parametrize(
    "row",
    [
        "2026-01-01T00:00:00Z INFO auth: login ok",
        "2026-01-01 12:00:00 WARN auth: login failed",
        "2026-01-01T00:00:00Z [ERROR] auth: login failed",
        "2026-01-01T00:00:00Z debug auth: login ok",
        "2026-01-01T00:00:00Z auth: login ok",
        "2026-01-01T00:00:00Z CRITICAL auth: user: bob",
        "Jan  3 10:00:00 INFO auth: login ok",
    ],
)
def test_a_log_level_is_not_a_host(repo: Repo, row: str) -> None:
    repo.registry(exam_1={"hostnames": ["web01"]})
    write_frq_with(repo, log_block(row))
    passing(repo.registry_check())
    passing(repo.safety())


@pytest.mark.parametrize(
    "row",
    [
        "2026-01-01T00:00:00Z INFO db99 sshd[1]: accepted",
        "2026-01-01T00:00:00Z [WARN] db99 sshd[1]: accepted",
        "2026-01-01T00:00:00Z db99 sshd[1]: accepted",
        "Jan  3 10:00:00 db99 sshd[1]: accepted",
    ],
)
def test_the_host_after_a_log_level_is_still_a_host(repo: Repo, row: str) -> None:
    repo.registry(exam_1={"hostnames": ["web01"]})
    write_frq_with(repo, log_block(row))
    failing(repo.registry_check(), "db99", "not registered in exam-1")
    repo.registry(exam_1={"hostnames": ["web01", "db99"]})
    passing(repo.registry_check())


# 8. Usernames and organizations need their own syntax


@pytest.mark.parametrize(
    "text",
    [
        "The application rejects invalid user input.",
        "The form rejects invalid user input from the keyboard.",
        "Log invalid user names and invalid user ids.",
        "Failed logins for users were counted.",
        "Failed password for the administrator was logged.",
        "A session closed for user safety reasons.",
        "The PLC controls a pump.",
        "The Modbus PLC and the SCADA PLC controls a pump.",
        "A PLC, an RTU and an HMI are shown.",
        "The Corp. filed it, and the Ltd. agreed.",
    ],
)
def test_prose_does_not_invent_usernames_or_organizations(repo: Repo, text: str) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem=text, explanation=text)
    passing(repo.registry_check())
    passing(repo.safety())


@pytest.mark.parametrize(
    ("text", "value"),
    [
        ("Failed password for invalid user mallory from 192.0.2.5 port 22", "mallory"),
        ("Invalid user mallory from 192.0.2.5 port 22", "mallory"),
        ("Failed password for mallory from 192.0.2.5 port 22 ssh2", "mallory"),
        ("Accepted publickey for mallory from 2001:db8::5 port 22", "mallory"),
        ("Failed keyboard-interactive/pam for mallory from web01.corp.example.test", "mallory"),
        ("Connection closed by invalid user mallory 192.0.2.5 port 22", "mallory"),
        ("pam_unix(sshd:session): session opened for user mallory(uid=1000) by (uid=0)", "mallory"),
        ("session opened for user mallory by root", "mallory"),
        ("Login user=mallory failed.", "mallory"),
    ],
)
def test_authentication_log_lines_still_name_their_users(repo: Repo, text: str, value: str) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem=text)
    failing(repo.registry_check(), value, "username is not registered in exam-1")
    repo.registry(exam_1={"usernames": ["mallory"]})
    passing(repo.registry_check())


@pytest.mark.parametrize(
    "text",
    [
        "Lakeview, Inc. and North Ridge High School Inc met.",
        "Lakeview Inc and North Ridge High School Inc. met.",
        "Ask Lakeview, Inc. about it.",
        "A clerk at LAKEVIEW,  INC. wrote.",
        "The North Ridge High School Inc, Lakeview Inc.",
        "North Ridge\nHigh School Inc met.",
    ],
)
def test_organizations_are_recognized_whole(repo: Repo, text: str) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem=text)
    passing(repo.registry_check())


@pytest.mark.parametrize(
    ("text", "value"),
    [
        ("Harbor Point, Inc. met.", "Harbor Point, Inc."),
        ("South Ridge High School Inc met.", "South Ridge High School Inc"),
        ("The Bank of Lakeview and Trust Corp wrote.", "Bank of Lakeview and Trust Corp"),
        ("Lakeview Holdings, Inc. wrote.", "Lakeview Holdings, Inc."),
        ("Zeta Dynamics Plc wrote.", "Zeta Dynamics Plc"),
        ("Zeta Dynamics, LLC wrote.", "Zeta Dynamics, LLC"),
    ],
)
def test_unregistered_organizations_are_reported_whole(repo: Repo, text: str, value: str) -> None:
    repo.registry(exam_1=READER)
    write_item(repo, stem=text)
    failing(repo.registry_check(), ITEM, value, "organization is not registered in exam-1")


def test_an_organization_of_another_exam_is_found_with_its_punctuation(repo: Repo) -> None:
    repo.registry(
        exam_1={"hostnames": ["web01"]},
        exam_2={"organizations": ["Lakeview, Inc.", "North Ridge High School Inc"]},
    )
    write_item(repo, stem="Lakeview Inc and North Ridge High School Inc met.")
    failing(repo.registry_check(), "organization belongs to namespace exam-2, not exam-1")
    write_item(repo, stem="A clerk at Lakeview, Inc. wrote.")
    failing(repo.registry_check(), "Lakeview, Inc.", "namespace exam-2")


def test_organization_punctuation_does_not_make_two_entries(repo: Repo) -> None:
    repo.registry(exam_1={"organizations": ["Lakeview, Inc.", "lakeview inc"]})
    failing(repo.registry_check(), "lakeview inc", "duplicate")
    repo.registry(
        exam_1={"organizations": ["Lakeview, Inc."]}, exam_2={"organizations": ["Lakeview Inc"]}
    )
    failing(repo.registry_check(), "exam-1", "exam-2")


# 9. Course vocabulary that contains a denylisted word


@pytest.mark.parametrize(
    "text",
    [
        "The HTML meta tag sets the viewport.",
        "An HTML META TAG and a meta-tag and a meta\ntag.",
        "The meta refresh and meta charset elements are fine.",
        "A padding oracle leaks plaintext.",
        "The Padding Oracle attack needs a decryption oracle.",
        "A padding oracle attack, a signing oracle and a random oracle.",
        "Metadata and meta-analysis are not the company.",
    ],
)
def test_course_vocabulary_is_not_an_organization_in_safety(repo: Repo, text: str) -> None:
    write_item(repo, stem=text, explanation=text)
    passing(repo.safety())


@pytest.mark.parametrize(
    ("text", "name"),
    [
        ("An analyst at Oracle wrote.", "Oracle"),
        ("An analyst at Meta wrote.", "Meta"),
        ("An analyst at oracle wrote.", "oracle"),
        ("The padding oracle at Oracle failed.", "Oracle"),
        ("The HTML meta tag from Meta failed.", "Meta"),
        ("Oracle and a padding oracle.", "Oracle"),
        ("A padding oracle and Google.", "Google"),
        ("An oracle wrote.", "oracle"),
        ("A meta wrote.", "meta"),
        ("A padding-oracle at Meta.", "Meta"),
    ],
)
def test_the_organization_check_stays_on_for_the_same_words(
    repo: Repo, text: str, name: str
) -> None:
    write_item(repo, stem=text)
    failing(repo.safety(), ITEM, name, "denylist")


def test_course_phrases_are_read_from_the_config_file(repo: Repo) -> None:
    write_item(repo, stem="An apple pie recipe.")
    failing(repo.safety(), "apple", "denylist")
    repo.config("course-phrases.txt", ["# list", "apple pie"])
    passing(repo.safety())
    write_item(repo, stem="A padding oracle leaks plaintext.")
    failing(repo.safety(), "oracle", "denylist")
    (repo.root / "registry/course-phrases.txt").unlink()
    failing(repo.safety(), "course-phrases.txt")


def test_registry_entries_may_not_hide_a_company_behind_a_course_phrase(repo: Repo) -> None:
    repo.registry(exam_1={"organizations": ["Oracle Consulting"]})
    failing(repo.registry_check(), "Oracle Consulting", "denylist")
    repo.registry(exam_1={"organizations": ["Meta Tag Works Inc"]})
    passing(repo.registry_check())


# 10. Mojibake split across inline runs


@pytest.mark.parametrize(
    "runs",
    [
        ["Ã", {"em": "©"}],
        ["caf", "Ã", {"em": "©"}, " au lait"],
        ["Ã", {"code": "¼"}, "ber"],
        ["â", {"em": "€"}, {"code": "™"}],
        ["Ã", "¨"],
        [{"em": "â"}, {"em": "€™"}],
        ["Itâ", {"em": "\u0080"}, "\u0099s"],
        ["ðŸ", {"em": "˜"}, "€"],
        ["Ã¢â", {"code": "\u0082"}, "¬"],
    ],
)
@pytest.mark.parametrize("place", ["stem", "option", "explanation", "list", "table", "frq"])
def test_mojibake_split_across_inline_runs_fails(repo: Repo, place: str, runs: list[Any]) -> None:
    if place == "stem":
        write_item(repo, stem=runs)
    elif place == "option":
        write_item(repo, options=opts("Alpha one.", b=runs))
    elif place == "explanation":
        write_item(repo, explanation=runs)
    elif place == "list":
        write_item(repo, stem=[{"type": "list", "style": "ordered", "items": [runs]}])
    elif place == "table":
        write_item(repo, stem=[{"type": "table", "columns": ["x"], "rows": [[runs]]}])
    else:
        write_frq_with(repo, [{"type": "paragraph", "text": runs}])
    failing(repo.style(), "mojibake")


@pytest.mark.parametrize(
    "runs",
    [
        ["Ã", " ", {"em": "©"}],
        ["Caf", {"em": "é"}, " au lait"],
        ["Ã", {"em": "x"}],
        [{"em": "naïve"}, " façade"],
        ["A ", {"code": "Ã"}, ", then ", {"em": "©"}],
    ],
)
def test_runs_that_do_not_form_a_mojibake_sequence_pass(repo: Repo, runs: list[Any]) -> None:
    write_item(repo, stem=runs)
    passing(repo.style())


def test_split_mojibake_is_reported_once_with_its_rendered_field(repo: Repo) -> None:
    write_item(repo, stem=["caf", "Ã", {"em": "©"}])
    failing(repo.style(), f"{ITEM}: stem[0].text: text contains mojibake sequence 'Ã©'")


def test_mojibake_is_not_joined_across_blocks(repo: Repo) -> None:
    write_item(repo, stem=[{"type": "paragraph", "text": "Ã"}, {"type": "paragraph", "text": "©"}])
    passing(repo.style())


# 11. The merge with main keeps every gate


def test_every_gate_and_command_is_registered_after_the_merge() -> None:
    gates = (REPO / "registry/gates.txt").read_text(encoding="utf-8").splitlines()
    for command in (
        "guard",
        "study lint",
        "study coverage --require-full",
        "study index --check",
        "study run-examples",
        "validate exams/fixtures schemas/samples",
        "framework check",
        "compile exams/fixtures/fx-mini -o build/fx-mini",
        "verify exams/fixtures",
        "registry check",
        "lint safety",
        "lint style",
    ):
        assert f"uv run apcy {command}" in gates
    assert len(gates) == len(set(gates))


def test_the_assembler_commands_still_run_next_to_the_lint_commands(
    repo: Repo, tmp_path: Path
) -> None:
    code, _, err = repo.run("compile", "exams/fixtures/fx-mini", "-o", str(tmp_path / "out"))
    assert code == 0, err
    assert repo.run("hash", "exams/fixtures/fx-mini")[0] in (0, 2)
    assert repo.run("lint", "style")[0] == 0
