"""Seeded counterexamples, publication, coverage by safety gates and CLI behavior."""

import re
import shutil
import sys
from dataclasses import replace

import pytest
from apcy import cli, drills
from apcy.content_lint import check_registry, safety
from apcy.drills.model import Reject
from apcy.verify.helpers import permissions


def mutate(kind, text):
    if kind == "numeric-to-string":
        return text[0] * 3
    if kind == "string-to-numeric":
        return text[:3] * 3
    if kind == "chmod":
        listing = text.split()[0]
        return re.sub(r"chmod \S+", f"chmod {permissions.decode(listing).mode.octal}", text)
    if kind == "file-access":
        listing = text.split()[1]
        return text.replace(listing, "-" + listing[1:4] * 3)
    if kind in ("packet-trace", "rule-swap"):
        return text.replace("allow", "deny ")
    if kind == "login-window":
        return re.sub("common|leaked|preset", "unknown", text)
    if kind == "request-class":
        return re.sub(r"=\S+", "=[TEXT][DB-WORD][QUOTE][SCRIPT-TAG]", text)
    if kind == "key-exchange":
        return text.replace("public-key", "symmetric")
    assert kind == "keyspace"
    a, b = re.findall(r"\d+", text)
    return text.replace(f"B {b}", f"B {a}")


@pytest.mark.parametrize("kind", drills.KINDS)
@pytest.mark.parametrize("seed", [1, 61, 1729])
def test_reject_and_redraw_mutated_seed(kind, seed):
    drill = drills.KINDS[kind]
    first, second = drill.problems(seed, 2)
    bad = mutate(kind, first[0])
    with pytest.raises(Reject):
        drill.solve(bad)
    # Force both a bad draw and a duplicate into the actual generator.
    stream = iter([bad, first[0], first[0], second[0]])
    injected = replace(drill, draw=lambda rng: next(stream))
    assert injected.problems(seed, 2) == [first, second]


def test_rejection_has_a_bound():
    drill = replace(drills.KINDS["numeric-to-string"], draw=lambda rng: "000")
    with pytest.raises(ValueError, match="could not draw problem 1 for seed 61"):
        drill.problems(61, 1)


def test_no_valid_swap_when_matching_rows_are_separated():
    drill = drills.KINDS["packet-trace"]
    for text, solution in drill.problems(61, 30):
        winner = int(solution.answer.split()[1])
        later = int(solution.reason.split()[1])
        if later > winner + 1:
            with pytest.raises(Reject, match="found 0"):
                drills.KINDS["rule-swap"].solve(text)
            return
    pytest.fail("expected a non-adjacent pair")


def test_login_tie_and_irrelevant_window():
    drill = drills.KINDS["login-window"]
    text, _ = drill.problems(61, 1)[0]
    header, *rows = text.splitlines()
    start, end = re.findall(r"\d+:\d+:\d+", header)
    counted = [r for r in rows if "Failed" in r and start <= r.split()[2] <= end]
    sources = {r.split()[7] for r in counted}
    one_each = [next(r for r in counted if r.split()[7] == ip) for ip in sources]
    tie = [header, rows[0], *one_each, next(r for r in rows if "Accepted" in r), rows[-1]]
    with pytest.raises(Reject, match="found 2"):
        drill.solve("\n".join(tie))
    with pytest.raises(Reject, match="window"):
        drill.solve("\n".join([header, *rows[1:-1]]))


def test_request_requires_exactly_one_indicator():
    drill = drills.KINDS["request-class"]
    text, _ = drill.problems(61, 1)[0]
    line = text.splitlines()[1]
    ordinary = re.sub(r"GET \S+", "GET /shelf?term=[TEXT]", line)
    neutral = f"Request bytes 80   Expected limit 256\n{ordinary}"
    with pytest.raises(Reject, match="found 0"):
        drill.solve(neutral)
    with pytest.raises(Reject, match="found 2"):
        drill.solve(mutate("request-class", neutral))
    with pytest.raises(Reject, match="redacted"):
        drill.solve(neutral.replace("[TEXT]", "unclassified"))


def run(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["apcy", "drills", "generate", *map(str, args)])
    with pytest.raises(SystemExit) as result:
        cli.main()
    return result.value.code


def test_committed_collection_matches_check(monkeypatch):
    assert run(monkeypatch, "--check") == 0
    assert len(drills.KINDS) == 10
    for kind in drills.KINDS:
        files = sorted((drills.GENERATED / kind).glob("*.md"))
        assert len(files) == 20
        for sheet in (p for p in files if not p.stem.endswith("-answers")):
            key = sheet.with_name(f"{sheet.stem}-answers.md")
            prompts, answers = (p.read_text(encoding="utf-8") for p in (sheet, key))
            assert f"]({key.name})" in prompts and f"]({sheet.name})" in answers
            assert len(re.findall(r"^(?:## Problem \d+|\d+\. `)", prompts, re.M)) == 12
            assert len(re.findall(r"^\d+\. \*\*`", answers, re.M)) == 12
            assert "**`" not in prompts


def test_single_set_and_read_only_check(monkeypatch, tmp_path):
    args = ("--kind", "chmod", "--seed", 0, "--count", 7, "-o", tmp_path)
    assert run(monkeypatch, *args, "--check") == 1
    assert not list(tmp_path.iterdir())
    assert run(monkeypatch, *args) == run(monkeypatch, *args, "--check") == 0
    sheet = tmp_path / "chmod/seed-00-7.md"
    key = tmp_path / "chmod/seed-00-7-answers.md"
    assert len(re.findall(r"^\d+\.", sheet.read_text(), re.M)) == 7
    key.write_bytes(key.read_bytes().replace(b"\n", b"\r\n"))
    assert run(monkeypatch, *args, "--check") == 1
    assert b"\r\n" in key.read_bytes()
    key.unlink()
    assert run(monkeypatch, *args, "--check") == 1
    assert not key.exists()


def test_full_check_rejects_extra_file(tmp_path):
    expected = drills.pages("file-access", 42, 1)
    drills.write_pages(tmp_path, expected)
    extra = tmp_path / "orphan.md"
    extra.write_bytes(b"")
    assert drills.publish(tmp_path, expected, check=True, complete=True) == 1
    assert extra.exists()


@pytest.mark.parametrize(
    "args",
    [
        (),
        ("--kind", "chmod"),
        ("--seed", 1),
        ("--kind", "chmod", "--seed", -1),
        ("--kind", "chmod", "--seed", 1, "--count", 0),
        ("--kind", "missing", "--seed", 1),
        ("--all", "--seed", 1),
        ("--check", "--count", 5),
    ],
)
def test_invalid_request_writes_nothing(monkeypatch, tmp_path, args):
    assert run(monkeypatch, *args, "-o", tmp_path) != 0
    assert not list(tmp_path.iterdir())


def test_gates_cover_both_generated_pages_and_prevent_bad_writes(tmp_path):
    # Negative controls use an unassigned private address and a malformed address.
    shutil.copytree("registry", tmp_path / "registry")
    root = tmp_path / drills.GENERATED
    pair = drills.pages("packet-trace", 1, 2)
    sheet, key = pair
    pair[key] += b"\n10.41.31.9\n"
    assert drills.publish(root, pair, check=False, complete=False) == 1
    assert not root.exists()
    drills.write_pages(root, pair)
    assert safety(tmp_path) == 0
    assert check_registry(tmp_path) == 1
    pair[sheet] += b"\n10.42.999.10\n"
    drills.write_pages(root, pair)
    assert safety(tmp_path) == 1


def test_large_runs_do_not_exhaust_permission_modes():
    questions = drills.KINDS["numeric-to-string"].problems(13, 600)
    assert len(questions) == 600
    assert len({text for text, _ in questions[:100]}) == 100
