"""The exam scenario gates also cover the student-facing Markdown guides."""

import shutil
from pathlib import Path

import pytest
from apcy.content_lint import check_registry, safety

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def guide(tmp_path):
    shutil.copytree(ROOT / "registry", tmp_path / "registry")
    shutil.copytree(ROOT / "schemas", tmp_path / "schemas")
    path = tmp_path / "study/guides/nested/unit-1.md"
    path.parent.mkdir(parents=True)
    return path


@pytest.mark.parametrize(
    "body",
    [
        "A packet from **8.8**.8.8 arrived.",
        "[Portal](https://outside.co/)",
        "[link][ref]\n\n[ref]: https://outside.co/",
        "![**8.8**.8.8](../assets/test.svg)",
        "[portal](//news.zip/)",
        "[portal](//outside%2eco/)",
        "Use `os.path.join(a,b)` and visit outside.co in a browser.",
        "![outside.co](../assets/test.svg)",
        "~~~text\nHost: outside.co\n~~~",
        "    host=outside.co",
        "Use `host=outside.co` here.",
        "---\ntitle: outside.co\n---\nText",
    ],
)
def test_guide_rejects_external_artifacts(tmp_path, guide, body, capsys):
    guide.write_text(body)
    for gate in (check_registry, safety):
        assert gate(tmp_path) == 1
        message = capsys.readouterr().err
        assert "study/guides/nested/unit-1.md" in message
        assert "line " in message
        assert any(
            token in message for token in ("outside.co", "8.8.8.8", "news.zip", "outside%2eco")
        )


def test_guide_owns_only_study_artifacts(tmp_path, guide, capsys):
    guide.write_text("~~~text\nhost=host-a src=192.0.2.9\n~~~")
    assert safety(tmp_path) == 0
    assert check_registry(tmp_path) == 1
    message = capsys.readouterr().err
    assert "fixtures" in message and "study" in message
    assert "host-a" in message and "192.0.2.9" in message


def test_guide_accepts_registered_examples_and_local_links(tmp_path, guide):
    guide.write_text(
        "# Example [coverage: LO-1.1.A, EK-1.1.A.1]\n\n"
        "Mira Vale at Pinecross Library reads [a diagram](../assets/network.svg).\n\n"
        "~~~text\nhost=desk-01 user=mvale src=10.42.0.1\n~~~\n\n"
        "[Portal](https://pinecross.test/)"
    )
    assert check_registry(tmp_path) == safety(tmp_path) == 0


@pytest.mark.parametrize("body", ["Run `backup.sh` now.", "Call `os.path.join(a,b)` now."])
def test_inline_code_retains_context(tmp_path, guide, body):
    guide.write_text(body)
    assert check_registry(tmp_path) == safety(tmp_path) == 0


def test_inline_host_header_still_requires_registration(tmp_path, guide, capsys):
    guide.write_text("Read `Host: unknown-router` carefully.")
    assert check_registry(tmp_path) == 1
    assert "unknown-router" in capsys.readouterr().err


def test_inline_syslog_preserves_line_start(tmp_path, guide, capsys):
    guide.write_text("Review `Dec 17 12:34:56 outside%2eco sshd[123]: connected` now.")
    for gate in (check_registry, safety):
        assert gate(tmp_path) == 1
        assert "outside%2eco" in capsys.readouterr().err


@pytest.mark.parametrize(
    "command",
    ["session opened for user mallory", "session closed for user alice.smith", "id admin"],
)
@pytest.mark.parametrize("prefix", ["Run ", "Find"])
def test_inline_user_checks(tmp_path, guide, capsys, command, prefix):
    guide.write_text(f"{prefix}`{command}` now.")
    assert check_registry(tmp_path) == 1
    assert command.split()[-1] in capsys.readouterr().err
    assert safety(tmp_path) == 0


def test_code_only_names_in_surrounding_prose_do_not_leak(tmp_path, guide):
    guide.write_text("The admin can run `id mvale` here.")
    assert check_registry(tmp_path) == 0


def test_references_use_study_namespace_and_reject_external_hosts(tmp_path, guide, capsys):
    ref = tmp_path / "study/reference/logs.md"
    ref.parent.mkdir()
    ref.write_text("Read the record from `host=desk-01` at Pinecross Library.")
    assert check_registry(tmp_path) == safety(tmp_path) == 0
    ref.write_text("Read the record from `host=outside.co`.")
    for gate in (check_registry, safety):
        assert gate(tmp_path) == 1
        assert "study/reference/logs.md" in capsys.readouterr().err


def test_arp_reply_has_no_syslog_host_but_still_checks_address(tmp_path, guide, capsys):
    def write(address):
        guide.write_text(
            f"Read `2026-05-06 11:07:10 ARP Reply: {address} is-at 02:4e:27:13:6a:33`."
        )

    write("10.42.5.31")
    assert check_registry(tmp_path) == safety(tmp_path) == 0
    write("8.8.8.8")
    for gate in (check_registry, safety):
        assert gate(tmp_path) == 1
        assert "8.8.8.8" in capsys.readouterr().err
