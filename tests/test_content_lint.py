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
from apcy.content_lint import CATEGORIES, Denylist, read_words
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
    ]  # fmt: skip
    for entries in data["namespaces"].values():
        assert list(entries) == list(CATEGORIES)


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
