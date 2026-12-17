from pathlib import Path

from apcy.study import coverage, framework_ids, normalize_output, run_examples, validate_guide


def test_fixture_lints_and_has_per_unit_coverage(tmp_path: Path) -> None:
    guides = tmp_path / "guides"
    guides.mkdir()
    guide = guides / "guide.md"
    guide.write_text(
        "---\nunit: 1\ntitle: Sample\ntopics: [files]\n---\n"
        "# Files [coverage: LO-1, EK-1]\nA short lesson.\n\n"
        "```sh runnable\nprintf 'hello\\n'\n```\n\n"
        "```text expected-output\nhello\n```\n",
        encoding="utf-8",
    )
    framework = tmp_path / "specs/framework"
    framework.mkdir(parents=True)
    (framework / "unit-1.yaml").write_text(
        "los:\n  - id: LO-1\n    eks:\n      - id: EK-1\n", encoding="utf-8"
    )
    assert validate_guide(guide, {"LO-1"}, {"EK-1"}) == []
    report, errors = coverage(guides, tmp_path, False)
    assert "## Per unit" in report
    assert "LO-1:" in report
    assert errors == []
    assert run_examples(guides) == []


def test_broken_link_fails_lint(tmp_path: Path) -> None:
    guide = tmp_path / "guide.md"
    guide.write_text("---\nunit: 1\ntitle: X\ntopics: []\n---\n[missing](absent.md)\n")
    errors = validate_guide(guide, set(), set())
    assert any("broken link" in error for error in errors)


def test_unknown_framework_id_fails_lint(tmp_path: Path) -> None:
    guide = tmp_path / "guide.md"
    guide.write_text("---\nunit: 1\ntitle: X\ntopics: []\n---\n# Topic [coverage: EK-NOPE]\n")
    errors = validate_guide(guide, {"LO-1"}, {"EK-1"})
    assert any("unknown coverage id: EK-NOPE" in error for error in errors)


def test_heading_without_coverage_tag_fails_lint(tmp_path: Path) -> None:
    guide = tmp_path / "guide.md"
    guide.write_text("---\nunit: 1\ntitle: X\ntopics: []\n---\n# Topic\n")
    errors = validate_guide(guide, set(), set())
    assert any("every section heading" in error for error in errors)


def test_require_full_reports_uncovered_framework_ids(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    framework = root / "specs/framework"
    framework.mkdir(parents=True)
    (framework / "unit-1.yaml").write_text("los:\n  - id: LO-1\n    eks:\n      - id: EK-1\n")
    guides = root / "study/guides"
    guides.mkdir(parents=True)
    guide = guides / "guide.md"
    guide.write_text("---\nunit: 1\ntitle: X\ntopics: []\n---\n# Topic [coverage: LO-1]\n")
    report, errors = coverage(guides, root, True)
    assert "EK-1" in errors[0]
    assert "uncovered" in report


def test_wrong_output_fails_with_diff(tmp_path: Path) -> None:
    guide = tmp_path / "guide.md"
    guide.write_text(
        "```sh runnable\nprintf 'actual\\n'\n```\n```text expected-output\nexpected\n```\n"
    )
    errors = run_examples(tmp_path)
    assert errors and "output mismatch" in errors[0] and "expected" in errors[0]


def test_disallowed_command_is_rejected(tmp_path: Path) -> None:
    guide = tmp_path / "guide.md"
    guide.write_text("```sh runnable\nprintf 'must not run'\n```\n```text expected-output\n\n```\n")
    # A second, disallowed command is rejected before execution.
    guide.write_text("```sh runnable\npython -c 'print(1)'\n```\n```text expected-output\n1\n```\n")
    errors = run_examples(tmp_path)
    assert errors and "outside the allow-list" in errors[0]


def test_output_normalizes_dates_and_owner(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr("apcy.study.getpass.getuser", lambda: "sampleuser")
    assert normalize_output("2026-12-17 sampleuser") == "<date> <owner>"


def test_framework_ids_use_yaml_record_ids(tmp_path: Path) -> None:
    framework = tmp_path / "specs/framework"
    framework.mkdir(parents=True)
    (framework / "unit-1.yaml").write_text(
        "unit:\n  id: U1\n  los:\n    - id: LO-1.A\n"
        "      eks:\n        - id: EK-1.A.1\nlocal logs: irrelevant\n",
        encoding="utf-8",
    )
    assert framework_ids(tmp_path) == ({"LO-1.A"}, {"EK-1.A.1"})


def test_code_samples_do_not_count_as_headings_or_raw_html(tmp_path: Path) -> None:
    guide = tmp_path / "guide.md"
    guide.write_text(
        "---\nunit: 1\ntitle: X\ntopics: []\n---\n"
        "# Topic [coverage: LO-1]\n\n```text expected-output\n"
        "<date> <owner>\n# fake [coverage: EK-1]\n````\n",
        encoding="utf-8",
    )
    errors = validate_guide(guide, {"LO-1"}, {"EK-1"})
    assert not any("raw HTML" in error or "heading" in error for error in errors)
    assert not any("EK-1" in error for error in errors)


def test_indented_fence_is_checked_for_disallowed_command(tmp_path: Path) -> None:
    guide = tmp_path / "guide.md"
    guide.write_text(
        "   ```sh runnable\n   python -c 'print(1)'\n   ```\n"
        "   ```text expected-output\n   1\n   ```\n",
        encoding="utf-8",
    )
    errors = run_examples(tmp_path)
    assert errors and "outside the allow-list" in errors[0]


def test_example_block_validates_paths_and_openssl_operations(tmp_path: Path) -> None:
    guide = tmp_path / "guide.md"
    guide.write_text(
        "```sh runnable\ncat /etc/passwd\n````\n```text expected-output\nignored\n````\n",
        encoding="utf-8",
    )
    errors = run_examples(tmp_path)
    assert errors and "inside the temporary directory" in errors[0]


def test_expected_output_must_immediately_follow_runnable(tmp_path: Path) -> None:
    guide = tmp_path / "guide.md"
    guide.write_text(
        "```sh runnable\nprintf 'hello\\n'\n```\n"
        "```text\nintervening\n```\n"
        "```text expected-output\nhello\n```\n",
        encoding="utf-8",
    )
    errors = run_examples(tmp_path)
    assert errors and "malformed" in errors[0]


def test_reference_image_and_fragment_are_validated(tmp_path: Path) -> None:
    guide = tmp_path / "guide.md"
    guide.write_text(
        "---\nunit: 1\ntitle: X\ntopics: []\n---\n"
        "# Topic [coverage: LO-1]\n![broken][img]\n[missing](#not-here)\n"
        "[img]: absent.png\n"
    )
    errors = validate_guide(guide, {"LO-1"}, set())
    assert any("broken link or image" in error for error in errors)
    assert any("broken fragment" in error for error in errors)
