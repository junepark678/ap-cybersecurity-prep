import subprocess
from pathlib import Path

import pytest
from apcy.example_grammar import GrammarError, validate_argv
from apcy.study import (
    FrameworkError,
    coverage,
    framework_ids,
    guide_artifacts,
    main,
    normalize_output,
    run_examples,
    validate_guide,
)

FRONT = "---\nunit: 1\ntitle: X\ntopics: []\n---\n"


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
    assert errors and "plain relative name" in errors[0]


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
        "# Topic [coverage: LO-1]\n![broken][img]\n[missing](#not-here)\n\n"
        "[img]: absent.png\n"
    )
    errors = validate_guide(guide, {"LO-1"}, set())
    assert any("broken link or image" in error for error in errors)
    assert any("broken fragment" in error for error in errors)


# --- closed command grammar (R1) ---------------------------------------------------------


def _block(tmp_path: Path, commands: str, expected: str = "") -> Path:
    guide = tmp_path / "guide.md"
    guide.write_text(
        f"```sh runnable\n{commands}\n```\n\n```text expected-output\n{expected}\n```\n",
        encoding="utf-8",
    )
    return guide


@pytest.mark.parametrize(
    "command",
    [
        "openssl help",
        "openssl version",
        "openssl list -commands",
        "openssl dgst -sha256 --help",
        "openssl dgst -sha256 -out x file.txt",
        "openssl dgst -sha256 a.txt b.txt",
        "openssl enc -aes-256-cbc -in a -out b -pass file:secret",
        "openssl enc -aes-256-cbc -in a -out b -pass env:HOME",
        "openssl enc -aes-256-cbc -in /etc/passwd",
        "openssl enc -in a",
        "openssl genrsa -out k.pem 512",
        "openssl rand -out r.bin 0",
        "shasum --version",
        "shasum -a 256 --version",
        "shasum -a 1 file",
        "shasum -a 256 -c sums",
        "sha256sum --version",
        "sha256sum -c sums",
        "sha256sum --help",
        "cat -n file",
        "cat -- file",
        "cat --version",
        "cat",
        "ls --help",
        "ls -R",
        "ls -- -l",
        "ls ./",
        "touch -r a b",
        "touch --version",
        "stat --version",
        "stat -c %a -L file",
        "stat -c %y file",
        "stat file",
        "mkdir --version",
        "chmod --version",
        "chmod -R 755 d",
        "chmod 755",
        "chmod 888 file",
        "printf --version",
        "printf -v x y",
        "printf '%n' x",
    ],
)
def test_option_like_and_unlisted_forms_are_rejected_without_running(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, command: str
) -> None:
    def forbidden(*args: object, **kwargs: object) -> None:
        raise AssertionError("subprocess must not run")

    monkeypatch.setattr(subprocess, "run", forbidden)
    errors = run_examples(_block(tmp_path, command))
    assert errors and "output mismatch" not in errors[0], command


@pytest.mark.parametrize(
    "command",
    [
        "cat -x",
        "cat -",
        "cat ../x",
        "cat a/../x",
        "cat /etc/passwd",
        "cat ./x",
        "cat a//b",
        "cat .hidden-start",
        "sha256sum -x",
        "touch -rf",
        "ls -l -x",
        "openssl dgst -sha256 -file",
        "openssl rsa -in -out",
        "openssl rsa -in k.pem -out /tmp/x",
        "openssl enc -aes-256-cbc -in a -out ../b",
        "openssl pkeyutl -encrypt -inkey k -in -x",
        "shasum -a 256 -",
    ],
)
def test_filename_positions_reject_options_and_escapes(tmp_path: Path, command: str) -> None:
    with pytest.raises(GrammarError):
        validate_argv(command.split(), tmp_path)


@pytest.mark.parametrize(
    "command",
    [
        "printf 'hello\\n'",
        "printf '%s\\n' value",
        "touch a.txt dir_1.txt",
        "mkdir -p one/two",
        "cat a.txt",
        "ls",
        "ls -la a.txt",
        "stat -c %a a.txt",
        "chmod 600 a.txt",
        "chmod u+x a.txt",
        "sha256sum a.txt",
        "shasum -a 256 a.txt",
        "openssl dgst -sha256 a.txt",
        "openssl dgst -sha512 -r a.txt",
        "openssl dgst -sha256 -hmac secret a.txt",
        "openssl enc -aes-256-cbc -pbkdf2 -pass pass:secret -in a.txt -out a.enc",
        "openssl enc -d -aes-256-cbc -pbkdf2 -pass pass:secret -in a.enc -out a.dec",
        "openssl genrsa -out key.pem 2048",
        "openssl rsa -in key.pem -pubout -out pub.pem",
        "openssl pkeyutl -encrypt -pubin -inkey pub.pem -in a.txt -out a.bin",
        "openssl pkeyutl -decrypt -inkey key.pem -in a.bin -pkeyopt rsa_padding_mode:oaep",
        "openssl rand -out r.bin 16",
        "openssl rand -hex 8",
    ],
)
def test_documented_forms_are_accepted(tmp_path: Path, command: str) -> None:
    import shlex

    validate_argv(shlex.split(command), tmp_path)


def test_symlink_escaping_the_temp_dir_is_rejected(tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "secret.txt").write_text("secret")
    work = tmp_path / "work"
    work.mkdir()
    (work / "link").symlink_to(outside)
    with pytest.raises(GrammarError, match="inside the temporary directory"):
        validate_argv(["cat", "link/secret.txt"], work)
    with pytest.raises(GrammarError, match="inside the temporary directory"):
        validate_argv(["touch", "link"], work)


def test_block_is_validated_completely_before_anything_runs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[object] = []
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: calls.append(a))
    errors = run_examples(_block(tmp_path, "touch marker\nopenssl help"))
    assert errors and "openssl subcommand is outside the allow-list" in errors[0]
    assert calls == []


def test_valid_file_and_openssl_forms_run_end_to_end(tmp_path: Path) -> None:
    commands = (
        "touch empty.txt\n"
        "sha256sum empty.txt\n"
        "shasum -a 256 empty.txt\n"
        "mkdir -p keys\n"
        "openssl genrsa -out keys/k.pem 2048\n"
        "openssl rsa -in keys/k.pem -pubout -out keys/p.pem\n"
        "chmod 600 keys/k.pem\n"
        "stat -c %a keys/k.pem\n"
        "ls keys"
    )
    digest = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    expected = f"{digest}  empty.txt\n{digest}  empty.txt\n600\nk.pem\np.pem"
    assert run_examples(_block(tmp_path, commands, expected)) == []


# --- CommonMark structure (R3, R4) -------------------------------------------------------


@pytest.mark.parametrize(
    "opening",
    [
        "- item\n\n  ```text\n  # Fake [coverage: EK-1]\n  ```\n",
        "- ```text\n  # Fake [coverage: EK-1]\n  ```\n",
    ],
)
def test_headings_inside_list_contained_fences_do_not_count(tmp_path: Path, opening: str) -> None:
    root = tmp_path / "repo"
    (root / "specs/framework").mkdir(parents=True)
    (root / "specs/framework/u.yaml").write_text("los:\n  - id: LO-1\n    eks:\n      - id: EK-1\n")
    guides = root / "study/guides"
    guides.mkdir(parents=True)
    guide = guides / "g.md"
    guide.write_text(FRONT + "# Real [coverage: LO-1]\n\n" + opening, encoding="utf-8")
    _, problems = coverage(guides, root, True)
    assert problems and "EK-1" in problems[0]
    assert validate_guide(guide, {"LO-1"}, {"EK-1"}) == []


def test_ordered_list_and_blockquote_fences_hide_headings(tmp_path: Path) -> None:
    guide = tmp_path / "g.md"
    guide.write_text(
        FRONT + "# Real [coverage: LO-1]\n\n1. one\n\n   ```text\n   # x\n   <b>raw</b>\n   ```\n\n"
        "> ```text\n> # y\n> ```\n",
        encoding="utf-8",
    )
    assert validate_guide(guide, {"LO-1"}, set()) == []


def test_four_space_list_contained_runnable_fence_is_validated(tmp_path: Path) -> None:
    guide = tmp_path / "g.md"
    guide.write_text(
        "- step\n\n    ```sh runnable\n    python -c 'print(1)'\n    ```\n\n"
        "    ```text expected-output\n    1\n    ```\n",
        encoding="utf-8",
    )
    errors = run_examples(tmp_path)
    assert errors and "outside the allow-list" in errors[0]


def test_list_contained_runnable_fence_runs_and_compares(tmp_path: Path) -> None:
    guide = tmp_path / "g.md"
    guide.write_text(
        "1. step\n\n   ```sh runnable\n   printf 'ok\\n'\n   ```\n\n"
        "   ```text expected-output\n   wrong\n   ```\n",
        encoding="utf-8",
    )
    errors = run_examples(tmp_path)
    assert errors and "output mismatch" in errors[0]


def test_unterminated_runnable_fence_fails_lint(tmp_path: Path) -> None:
    guide = tmp_path / "g.md"
    guide.write_text(FRONT + "# T [coverage: LO-1]\n\n```sh runnable\nls\n", encoding="utf-8")
    errors = validate_guide(guide, {"LO-1"}, set())
    assert any("unterminated code fence" in error for error in errors)


# --- links, images, fragments (R5) -------------------------------------------------------


def _lint(tmp_path: Path, body: str) -> list[str]:
    guide = tmp_path / "g.md"
    guide.write_text(FRONT + "# Files [coverage: LO-1]\n\n" + body, encoding="utf-8")
    return validate_guide(guide, {"LO-1"}, set())


def test_undefined_reference_images_and_links_fail(tmp_path: Path) -> None:
    errors = _lint(tmp_path, "![alt][nope]\n\n[text][nolabel]\n\n![collapsed][]\n")
    assert sum("undefined reference" in error for error in errors) == 3


def test_missing_image_with_whitespace_around_destination_fails(tmp_path: Path) -> None:
    errors = _lint(tmp_path, "![alt](  missing.png  )\n\n![alt]( <missing two.png> )\n")
    assert any("broken link or image: missing.png" in error for error in errors)
    assert any("broken link or image: missing two.png" in error for error in errors)


def test_destination_with_unquoted_space_is_malformed_not_ignored(tmp_path: Path) -> None:
    errors = _lint(tmp_path, "![alt](my file.png)\n")
    assert any("malformed link/image" in error for error in errors)


def test_existing_image_with_encoded_name_resolves(tmp_path: Path) -> None:
    (tmp_path / "my file.png").write_bytes(b"x")
    assert _lint(tmp_path, "![alt](<my file.png>)\n\n![ref][r]\n\n[r]: my%20file.png\n") == []


def test_unreferenced_definition_with_missing_target_fails(tmp_path: Path) -> None:
    errors = _lint(tmp_path, "[unused]: gone.md\n")
    assert any("broken link or image: gone.md" in error for error in errors)


@pytest.mark.parametrize("fragment", ["files!", "fi.les", "Files", "files-", "nothere", ""])
def test_fragments_must_match_github_slugs_exactly(tmp_path: Path, fragment: str) -> None:
    if fragment == "":
        assert _lint(tmp_path, "[self](#)\n") == []
        return
    errors = _lint(tmp_path, f"[self](#{fragment})\n")
    assert any("broken fragment" in error for error in errors), fragment


def test_valid_fragments_same_file_other_file_and_duplicates(tmp_path: Path) -> None:
    (tmp_path / "other.md").write_text(
        "# Hello, World! (v2)\n\n## Same\n\n## Same\n\n## `code` _under_\n\n## snake_case\n",
        encoding="utf-8",
    )
    body = (
        "[a](#files-coverage-lo-1)\n\n[b](other.md#hello-world-v2)\n\n"
        "[c](other.md#same)\n\n[d](other.md#same-1)\n\n[e](other.md#code-under)\n\n[f](other.md#snake_case)\n"
    )
    assert _lint(tmp_path, body) == []
    errors = _lint(tmp_path, "[x](other.md#same-2)\n\n[y](other.md#helloworld)\n")
    assert sum("broken fragment" in error for error in errors) == 2


def test_fragment_to_heading_inside_code_fence_fails(tmp_path: Path) -> None:
    (tmp_path / "other.md").write_text("# Real\n\n```text\n# Hidden\n```\n", encoding="utf-8")
    errors = _lint(tmp_path, "[x](other.md#hidden)\n")
    assert any("broken fragment" in error for error in errors)


def test_absolute_and_external_links(tmp_path: Path) -> None:
    errors = _lint(tmp_path, "[a](https://example.com/x#y)\n\n[b](/etc/passwd)\n")
    assert errors == [f"{tmp_path / 'g.md'}: link or image must be relative: /etc/passwd"]


# --- run/expected-output pairing (R6) ----------------------------------------------------


def test_expected_output_after_intervening_heading_is_malformed(tmp_path: Path) -> None:
    guide = tmp_path / "g.md"
    guide.write_text(
        FRONT + "# T [coverage: LO-1]\n\n```sh runnable\nprintf 'hi\\n'\n```\n\n"
        "## Next [coverage: LO-1]\n\n```text expected-output\nhi\n```\n",
        encoding="utf-8",
    )
    assert any("immediately following" in e for e in validate_guide(guide, {"LO-1"}, set()))
    errors = run_examples(tmp_path)
    assert errors and "malformed" in errors[0]


@pytest.mark.parametrize("between", ["paragraph text\n\n", "<!-- note -->\n\n", "---\n\n"])
def test_expected_output_after_any_other_block_is_malformed(tmp_path: Path, between: str) -> None:
    guide = tmp_path / "g.md"
    guide.write_text(
        "```sh runnable\nprintf 'hi\\n'\n```\n\n" + between + "```text expected-output\nhi\n```\n",
        encoding="utf-8",
    )
    errors = run_examples(tmp_path)
    assert errors and "malformed" in errors[0]


def test_whitespace_only_between_runnable_and_expected_is_allowed(tmp_path: Path) -> None:
    guide = tmp_path / "g.md"
    guide.write_text(
        "```sh runnable\nprintf 'hi\\n'\n```\n   \n\n\t\n```text expected-output\nhi\n```\n",
        encoding="utf-8",
    )
    assert run_examples(tmp_path) == []


def test_pairing_does_not_cross_list_containers(tmp_path: Path) -> None:
    guide = tmp_path / "g.md"
    guide.write_text(
        "- ```sh runnable\n  printf 'hi\\n'\n  ```\n\n```text expected-output\nhi\n```\n",
        encoding="utf-8",
    )
    errors = run_examples(tmp_path)
    assert errors and "malformed" in errors[0]


def test_orphan_expected_output_is_malformed(tmp_path: Path) -> None:
    guide = tmp_path / "g.md"
    guide.write_text("```text expected-output\nhi\n```\n", encoding="utf-8")
    errors = run_examples(tmp_path)
    assert errors and "malformed" in errors[0]


# --- framework YAML errors (R7) ----------------------------------------------------------


def _framework_root(tmp_path: Path, files: dict[str, str]) -> Path:
    root = tmp_path / "repo"
    framework = root / "specs/framework"
    framework.mkdir(parents=True)
    for name, text in files.items():
        (framework / name).write_text(text, encoding="utf-8")
    (root / "study/guides").mkdir(parents=True)
    return root


def test_malformed_framework_yaml_raises_with_filename(tmp_path: Path) -> None:
    root = _framework_root(
        tmp_path, {"good.yaml": "los:\n  - id: LO-1\n", "bad.yaml": "los: [unclosed\n"}
    )
    with pytest.raises(FrameworkError, match=r"bad\.yaml"):
        framework_ids(root)


@pytest.mark.parametrize("require_full", [True, False])
def test_malformed_framework_yaml_fails_coverage(tmp_path: Path, require_full: bool) -> None:
    root = _framework_root(tmp_path, {"bad.yml": "id: [LO-1\n  eks: :\n"})
    _, problems = coverage(root / "study/guides", root, require_full)
    assert problems and "bad.yml" in problems[0]


def test_malformed_framework_yaml_fails_cli_with_filename(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _framework_root(tmp_path, {"bad.yaml": "{"})
    assert (
        main(["coverage", str(root / "study/guides"), "--root", str(root), "--require-full"]) == 1
    )
    assert "bad.yaml" in capsys.readouterr().err
    monkeypatch.chdir(root)
    assert main(["lint", str(root / "study/guides")]) == 1
    assert "bad.yaml" in capsys.readouterr().err


@pytest.mark.parametrize("action", ["coverage", "lint"])
def test_constructor_failure_in_framework_yaml_has_line_and_cli_exit(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, action: str
) -> None:
    root = _framework_root(
        tmp_path, {"bad.yaml": "los:\n  - id: LO-1\n  - id: !!float \"\"\n"}
    )
    monkeypatch.chdir(root)
    args = [action, str(root / "study/guides")]
    if action == "coverage":
        args.extend(["--root", str(root)])
    assert main(args) == 1
    diagnostic = capsys.readouterr().err
    assert f"{root / 'specs/framework/bad.yaml'}:3:" in diagnostic
    assert "Traceback" not in diagnostic


@pytest.mark.parametrize("action", ["coverage", "lint", "run-examples"])
def test_bad_front_matter_constructor_has_line_and_cli_exit(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], action: str
) -> None:
    root = _framework_root(tmp_path, {"unit-1.yaml": "los:\n  - id: LO-1\n"})
    guide = root / "study/guides/g.md"
    guide.write_text(
        "---\nunit: 1\ntitle: okay\nvalue: !!timestamp abc\n---\n# T [coverage: LO-1]\n",
        encoding="utf-8",
    )
    path = root / "study/guides"
    if action == "coverage":
        result = main([action, str(path), "--root", str(root)])
    else:
        result = main([action, str(path)])
    assert result == 1
    diagnostic = capsys.readouterr().err
    assert f"{guide}:4:" in diagnostic
    assert "Traceback" not in diagnostic


@pytest.mark.parametrize("action", ["coverage", "lint", "run-examples"])
def test_bad_utf8_front_matter_has_byte_line_and_cli_exit(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], action: str
) -> None:
    root = _framework_root(tmp_path, {"unit-1.yaml": "los:\n  - id: LO-1\n"})
    guide = root / "study/guides/g.md"
    guide.write_bytes(b"---\nunit: 1\nprobe: \xff\n---\n# T [coverage: LO-1]\n")
    path = root / "study/guides"
    if action == "coverage":
        result = main([action, str(path), "--root", str(root)])
    else:
        result = main([action, str(path)])
    assert result == 1
    diagnostic = capsys.readouterr().err
    byte_offset = len(b"---\nunit: 1\nprobe: ")
    assert f"{guide}:3: cannot decode UTF-8 at byte offset {byte_offset}" in diagnostic
    assert "Traceback" not in diagnostic


def test_guide_artifacts_constructor_failure_keeps_source_line(tmp_path: Path) -> None:
    from apcy.yamlio import LoadError

    guide = tmp_path / "g.md"
    guide.write_text("---\ntitle: okay\nvalue: !!timestamp bad\n---\n# Heading\n", encoding="utf-8")
    with pytest.raises(LoadError, match=rf"{guide}:3: YAML error:"):
        list(guide_artifacts(guide))


def test_guide_artifacts_decode_failure_keeps_byte_offset_and_line(tmp_path: Path) -> None:
    from apcy.yamlio import LoadError

    guide = tmp_path / "g.md"
    guide.write_bytes(b"---\ntitle: okay\nprobe: \xff\n---\n# Heading\n")
    byte_offset = len(b"---\ntitle: okay\nprobe: ")
    with pytest.raises(
        LoadError, match=rf"{guide}:3: cannot decode UTF-8 at byte offset {byte_offset}"
    ):
        list(guide_artifacts(guide))


def test_require_full_fails_on_empty_framework_index(tmp_path: Path) -> None:
    root = _framework_root(tmp_path, {})
    _, problems = coverage(root / "study/guides", root, True)
    assert problems and "no LO or EK ids" in problems[0]
    _, problems = coverage(root / "study/guides", root, False)
    assert problems == []


def test_guide_with_bad_front_matter_is_reported_by_coverage(tmp_path: Path) -> None:
    root = _framework_root(tmp_path, {"u.yaml": "los:\n  - id: LO-1\n"})
    (root / "study/guides/g.md").write_text("---\nunit: [\n---\n# T [coverage: LO-1]\n")
    _, problems = coverage(root / "study/guides", root, False)
    assert problems and "g.md" in problems[0]


# --- review round 4 ---------------------------------------------------------------------


@pytest.mark.parametrize(
    "command",
    [
        "openssl dgst -sha256 a -r",
        "openssl dgst -sha256 a -hex",
        "openssl rand 16 -hex",
        "openssl genrsa 2048 -out key.pem",
        "ls a.txt -l",
        "mkdir one -p",
        "stat a.txt -c %a",
        "shasum a.txt -a 256",
        "chmod 600 a.txt -x",
    ],
)
def test_option_after_operand_is_rejected(tmp_path: Path, command: str) -> None:
    with pytest.raises(GrammarError, match="after operand"):
        validate_argv(command.split(), tmp_path)


def test_formatted_text_in_undefined_reference_fails(tmp_path: Path) -> None:
    for body in [
        "[**formatted**][missing]\n",
        "[a *b* c][missing]\n",
        "![**alt**][missing]\n",
        "[`openssl`][missing]\n",
        "[run `a]b` now][missing]\n",
    ]:
        errors = _lint(tmp_path, body)
        assert any("undefined reference" in error for error in errors), body
    assert _lint(tmp_path, "[**formatted**][r]\n\n[r]: https://example.com\n") == []
    assert _lint(tmp_path, "[`openssl`][r]\n\n[r]: https://example.com\n") == []
    assert _lint(tmp_path, "Run `a[b][c]` here.\n") == []


@pytest.mark.parametrize(
    ("headings", "expected"),
    [
        (["Foo", "Foo", "Foo 1"], ["foo", "foo-1", "foo-1-1"]),
        (["Foo", "Foo 1", "Foo", "Foo"], ["foo", "foo-1", "foo-2", "foo-3"]),
        (["Foo 1", "Foo", "Foo"], ["foo-1", "foo", "foo-2"]),
    ],
)
def test_duplicate_heading_slugs_follow_github(
    tmp_path: Path, headings: list[str], expected: list[str]
) -> None:
    from apcy.study import parse_guide

    guide = tmp_path / "g.md"
    guide.write_text(FRONT + "".join(f"# {text}\n\n" for text in headings), encoding="utf-8")
    assert [heading.slug for heading in parse_guide(guide).headings] == expected


def test_impossible_front_matter_date_is_reported_with_filename(tmp_path: Path) -> None:
    guide = tmp_path / "g.md"
    guide.write_text(
        "---\nunit: 1\ntitle: X\ntopics: []\ndate: 2026-02-31\n---\n# T [coverage: LO-1]\n"
    )
    errors = validate_guide(guide, {"LO-1"}, set())
    assert len(errors) == 1 and errors[0].startswith(f"{guide}: invalid YAML front matter")
    root = _framework_root(tmp_path / "r", {"u.yaml": "los:\n  - id: LO-1\n"})
    (root / "study/guides/g.md").write_text(guide.read_text())
    _, problems = coverage(root / "study/guides", root, False)
    assert problems and "g.md" in problems[0] and "invalid YAML" in problems[0]


def test_framework_yaml_with_impossible_date_raises_with_filename(tmp_path: Path) -> None:
    root = _framework_root(tmp_path, {"bad.yaml": "los:\n  - id: LO-1\n    when: 2026-02-31\n"})
    with pytest.raises(FrameworkError, match="bad.yaml"):
        framework_ids(root)


@pytest.mark.parametrize(
    "body", ["Some <b>inline</b> code.\n", "A <span>x</span>\n", "Line <br/> x\n"]
)
def test_inline_raw_html_fails_lint(tmp_path: Path, body: str) -> None:
    assert any("raw HTML" in error for error in _lint(tmp_path, body))


def test_html_in_code_and_autolinks_is_not_raw_html(tmp_path: Path) -> None:
    body = "Use `<b>` or <https://example.com> here.\n\n```html\n<b>x</b>\n```\n"
    assert _lint(tmp_path, body) == []


@pytest.mark.parametrize("front", ["[]\n", "", "just text\n", "unit: 1\ntitle: X\n"])
@pytest.mark.parametrize("require_full", [False, True])
def test_coverage_rejects_structurally_invalid_front_matter(
    tmp_path: Path, front: str, require_full: bool
) -> None:
    root = _framework_root(tmp_path, {"u.yaml": "los:\n  - id: LO-1\n"})
    (root / "study/guides/g.md").write_text(f"---\n{front}---\n# T [coverage: LO-1]\n")
    _, problems = coverage(root / "study/guides", root, require_full)
    assert any("g.md" in p and "front matter requires" in p for p in problems)


def test_certified_framework_maps_to_guide_tags(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    los, eks = framework_ids(root)
    assert (len(los), len(eks)) == (79, 335)
    assert len([key for key in los if key.startswith("LO-1.")]) == 13
    assert len([key for key in eks if key.startswith("EK-1.")]) == 40
    guide = tmp_path / "unit-1.md"
    guide.write_text(
        "---\nunit: 1\ntitle: Safety\ntopics: []\n---\n"
        "# Pressure [coverage: LO-1.1.A, EK-1.1.A.1]\n"
    )
    assert validate_guide(guide, los, eks) == []
    report, errors = coverage(tmp_path, root, False)
    assert not errors
    assert "LO-1.1.A: uncovered" not in report
    assert "EK-1.1.A.1: uncovered" not in report
    assert "EK-1.1.A.2: uncovered" in report


def test_reference_checks_do_not_replace_guide_coverage(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    index = tmp_path / "specs/framework"
    index.mkdir(parents=True)
    (index / "unit-1.yaml").write_text("los:\n  - id: LO-1\n    eks:\n      - id: EK-1\n")
    ref = tmp_path / "study/reference/example.md"
    ref.parent.mkdir(parents=True)
    ref.write_text(FRONT + "# Reference [coverage: LO-1, EK-1]\n")
    assert main(["lint"]) == 0
    assert main(["coverage", "--require-full"]) == 1
    assert main(["coverage", "study/reference", "--require-full"]) == 0
    ref.write_text(
        FRONT + "# Reference [coverage: LO-999]\n\n"
        "```sh runnable\nprintf 'test\\n'\n```\n\n```text expected-output\nwrong\n```\n"
    )
    assert main(["lint"]) == 1
    assert main(["run-examples"]) == 1
    # An explicit study root must exist. An empty guide bank still ignores references.
    (tmp_path / "study/guides").mkdir()
    assert main(["lint", "study/guides"]) == 0
    assert main(["run-examples", "study/guides"]) == 0
