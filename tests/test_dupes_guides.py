"""Cross-bank checks of Markdown guide questions against exam records."""

from pathlib import Path

import pytest
from test_dupes import dupes_main, item, para, write_pack

QUESTION = "Which logs record the failed attempts?"
OPTIONS = ["The gateway", "The router", "The switch", "The workstation"]


@pytest.fixture(autouse=True)
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)


def guide(text: str, path: str = "study/guides/unit-1.md") -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def test_multiline_questions_exclude_examples_feedback_and_other_lists(
    capsys: pytest.CaptureFixture[str],
) -> None:
    guide(f"""---
unit: 1
---
## 1.1 Logging

```md
**Check yourself**

1. {QUESTION}
```

1. {QUESTION}

**Check yourself**

1. Which **logs** record
   the `failed` attempts?
2. Where can we view a summary?

**Answers and feedback**

1. {QUESTION}

### Check yourself [coverage: LO-1.2.A]

1. {QUESTION}
""")
    write_pack(Path("exams"), "exam-1", [item("exam-1", 1, QUESTION, OPTIONS)])
    assert dupes_main([]) == 0
    assert dupes_main(["--cross-bank"]) == 1
    output = capsys.readouterr()
    assert "guide questions=3, exam units=1, comparisons=3" in output.out
    assert output.err.count("FAIL ") == 2
    for line in (16, 26):
        assert f"study/guides/unit-1.md:{line} <-> exam-1-q01: similarity 1.000" in output.err
    report = Path("build/dupes.md").read_text()
    assert "guide questions=3, exam units=1, comparisons=3" in report
    assert "| FRQ parts | 0 |" in report
    assert "exams/exam-1/items/q01.yaml" in report
    assert "(prompt text)" in report


@pytest.mark.parametrize(
    ("stem", "expected"),
    [
        ("Which logs record the failed", 1),  # one of two shingles
        ("Which logs record the failed requests", 0),  # one of three
    ],
)
def test_half_is_inclusive_even_with_higher_drill_thresholds_and_waiver(
    stem: str, expected: int, capsys: pytest.CaptureFixture[str]
) -> None:
    guide(f"**Check yourself**\n\n1. {QUESTION}")
    write_pack(Path("exams"), "exam-1", [item("exam-1", 1, stem, OPTIONS)])
    Path("waivers.yaml").write_text(
        "schema_version: 1\nwaivers:\n"
        "  - pair: ['study/guides/unit-1.md:3', exam-1-q01]\n    reason: Attempted waiver\n"
    )
    assert (
        dupes_main(
            ["--cross-bank", "--report-at", "0.9", "--fail-at", "1", "--waivers", "waivers.yaml"]
        )
        == expected
    )
    if expected:
        assert "similarity 0.500 (fails at 0.50)" in capsys.readouterr().err


def test_guides_match_frq_prompts_and_full_units(capsys: pytest.CaptureFixture[str]) -> None:
    source = "The library is considering a change to staffing during the weekend shift."
    prompt = "one reason for the change."
    frq = {
        "exam": "exam-1",
        "sources": [{"id": "S", "blocks": para(source)}],
        "parts": [
            {
                "part": "A",
                "verb": "Identify",
                "prompt": para(prompt),
                "evidence_rows": [{"source": "S"}],
            }
        ],
    }
    write_pack(Path("packs"), "exam-1", [], frq=frq)
    guide(f"**Check yourself**\n\n1. Identify {prompt}", "draft/unit-2.md")
    guide(f"**Check yourself**\n\n1. {source} Identify {prompt}", "other/unit-3.md")
    guide("This default guide must be skipped when explicit guides are given.")
    assert (
        dupes_main(["--cross-bank", "packs", "--guides", "draft", "--guides", "other/unit-3.md"])
        == 1
    )
    output = capsys.readouterr()
    assert "guide questions=2, exam units=1, comparisons=2" in output.out
    assert output.err.count("exam-1-frq-A: similarity 1.000") == 2
    report = Path("build/dupes.md").read_text()
    assert "1.000 (prompt text)" in report and "1.000 (full text)" in report


def test_guide_pairs_exclude_drills_and_other_guides(capsys: pytest.CaptureFixture[str]) -> None:
    guide(f"**Check yourself**\n\n1. {QUESTION}\n2. {QUESTION}")
    write_pack(Path("study/drills"), "drill", [item("drill", 1, QUESTION, OPTIONS)])
    write_pack(Path("exams"), "exam-1", [item("exam-1", 1, "Which device?", OPTIONS)])
    assert dupes_main(["--cross-bank"]) == 1
    err = capsys.readouterr().err
    assert "drill-q01 <-> exam-1-q01" in err and "same option set" in err
    assert "unit-1.md" not in err


def test_default_fixtures_and_drills_cannot_certify_guides(
    capsys: pytest.CaptureFixture[str],
) -> None:
    guide(f"**Check yourself**\n\n1. {QUESTION}")
    write_pack(Path("exams/fixtures"), "exam", [item("exam", 1, "Which device?", OPTIONS)])
    write_pack(Path("exams"), "drill", [item("drill", 1, QUESTION, OPTIONS, bank="drill")])
    assert dupes_main(["--cross-bank"]) == 1
    assert "No exam items or FRQ parts" in capsys.readouterr().err
    assert "No exam items or FRQ parts" in Path("build/dupes.md").read_text()
    assert dupes_main(["--cross-bank", "exams/fixtures"]) == 0


@pytest.mark.parametrize("path", ["typo", "draft", "draft/README.md", "draft/unit-1.md"])
def test_explicit_guide_paths_fail_closed(path: str, capsys: pytest.CaptureFixture[str]) -> None:
    guide("No questions", "draft/README.md")
    assert dupes_main(["--cross-bank", "--guides", path]) == 1
    assert path in capsys.readouterr().err
    assert dupes_main(["--guides", path]) == 2


@pytest.mark.parametrize(
    ("text", "error"),
    [
        ("## Worked example\n\n1. unrelated", "no Check yourself list"),
        ("**Check yourself**\n\n- Bullet", "expected numbered"),
        ("**Check yourself**\n\n1. ...", "empty Check yourself question"),
        ("**Check yourself**\n\n1. Fine?\n\n**Check yourself**", "expected numbered"),
    ],
)
def test_malformed_guides_fail_with_location(
    text: str, error: str, capsys: pytest.CaptureFixture[str]
) -> None:
    guide(text)
    assert dupes_main(["--cross-bank"]) == 1
    err = capsys.readouterr().err
    assert "study/guides/unit-1.md" in err and error in err


def test_overlapping_inputs_and_registry_normalization(capsys: pytest.CaptureFixture[str]) -> None:
    guide("**Check yourself**\n\n1. Does Marble\n   Station hold 13 records?")
    Path("names.yaml").write_text(
        "namespaces:\n  study:\n    organizations: [Marble Station, Pebble Depot]\n"
    )
    exam = item("exam-1", 1, "Does Pebble Depot hold 42 records?", OPTIONS)
    write_pack(Path("exams"), "exam-1", [exam])
    args = ["--guides", "study/guides", "--guides", "study/guides/unit-1.md"]
    assert dupes_main(["--cross-bank", "--registry", "names.yaml", *args]) == 1
    output = capsys.readouterr()
    assert output.err.count("similarity 1.000") == 1
    assert "guide questions=1," in output.out


@pytest.mark.parametrize(
    "marker",
    [
        "**Check yourself**",
        "Use the table.  \n**Check yourself**",
        "Use the table.\\\n**Check yourself**",
    ],
)
@pytest.mark.parametrize(
    "choices",
    [
        "",
        "\n   - System activity\n   - Sign-in history",
        "\n   1. First answer\n   2. Another answer",
    ],
)
def test_standalone_marker_and_nested_choices(marker, choices, capsys):
    guide(f"**Check yourself**\n\n1. What is a firewall?\n\n{marker}\n\n1. {QUESTION}{choices}")
    write_pack(Path("exams"), "exam-1", [item("exam-1", 1, QUESTION, OPTIONS)])
    assert dupes_main(["--cross-bank"]) == 1
    assert "similarity 1.000" in capsys.readouterr().err
