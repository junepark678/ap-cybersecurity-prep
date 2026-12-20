"""Seeded counterexamples, publication, coverage by safety gates and CLI behavior."""

import os
import re
import shutil
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import pytest
import yaml
from apcy import cli, drills
from apcy.content_lint import check_registry, safety
from apcy.drills.model import Reject
from apcy.drills.network import read
from apcy.study import framework_ids
from apcy.verify.helpers import permissions

REPO = Path(__file__).resolve().parents[1]


def test_framework_coverage_and_seed_variation():
    los, eks = framework_ids(REPO)
    for drill in drills.KINDS.values():
        assert set(drill.coverage) <= los | eks
        assert set(drill.coverage) & los and set(drill.coverage) & eks
        assert drill.problems(7, 12) != drill.problems(8, 12)


def test_output_is_identical_across_processes_and_hash_seeds():
    script = (
        "from apcy import drills\n"
        "import hashlib\n"
        "for kind in drills.KINDS:\n"
        "    pair = drills.pages(kind, 6801, 12)\n"
        "    print(kind, hashlib.sha256(b''.join(pair.values())).hexdigest())\n"
    )
    outputs = []
    for seed in ("1", "731"):
        env = {**os.environ, "PYTHONHASHSEED": seed, "PYTHONPATH": str(REPO / "tools")}
        outputs.append(subprocess.check_output([sys.executable, "-c", script], env=env, cwd=REPO))
    assert len(outputs[0].splitlines()) == len(drills.KINDS)
    assert outputs[0] == outputs[1]


def mutate(kind, text):
    if kind == "numeric-to-string":
        return text[0] * 3
    if kind in ("string-to-numeric", "file-access"):
        return "-" + text[1:4] * 3 + text[10:]
    if kind == "chmod":
        listing = text.split()[0]
        return re.sub(r"chmod \S+", f"chmod {permissions.decode(listing).mode.octal}", text)
    if kind in ("packet-trace", "rule-swap"):
        return text.replace("Allow", "Deny")
    if kind == "login-window":
        return re.sub(r"Context for (\S+) — .*", r"Context for \1 — conflicting accounts", text)
    if kind == "request-class":
        return re.sub(r"value=\[.*\]", "value=[', OR, <script>]", text)
    if kind == "key-exchange":
        return text.replace("public-key", "symmetric")
    assert kind == "keyspace"
    n = re.search(r"\d+", text)[0]
    return f"Compare A {n} bits and B {n} bits"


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


@pytest.mark.parametrize("kind", ["string-to-numeric", "chmod", "file-access"])
def test_metadata_cannot_make_a_second_problem(kind):
    drill = drills.KINDS[kind]
    first, second = drill.problems(61, 2)
    same = re.sub(r"\d+ Jun", "99999 Jun", first[0])
    assert first[0] != same
    stream = iter([first[0], same, second[0]])
    assert replace(drill, draw=lambda rng: next(stream)).problems(61, 2) == [first, second]


def test_overwritten_change_is_redundant():
    line = "-rwxr-xrwx 1 mvale loans 1200 Jun 14 10:30 lessons.bin"
    with pytest.raises(Reject, match="redundant"):
        drills.KINDS["chmod"].solve(line + "\nchmod o-wx,o=r lessons.bin")


@pytest.mark.parametrize("seed", [1, 61, 1729])
def test_rule_swap_never_offers_a_list_of_swaps(seed):
    sheet, _ = (data.decode() for data in drills.pages("rule-swap", seed, 12).values())
    problems = re.split(r"^## Problem \d+\n\n", sheet, flags=re.M)[1:]
    assert len(problems) == 12
    for problem in problems:
        problem = problem.partition("\n\n[Check your answers]")[0].rstrip()
        _, _, task = problem.rpartition("\n\n")
        assert re.fullmatch(r"Move rule \d+ immediately before rule \d+\.", task)
        assert problem.count("Move rule ") == 1
        assert "↔" not in problem


def test_reorder_rejects_missing_invalid_or_ineffective_moves():
    drill = drills.KINDS["rule-swap"]
    text, _ = drill.problems(61, 1)[0]
    table, _, _ = text.rpartition("\n\n")
    packet, rules = read(table)
    _, second, third = [rule.number for rule in rules if rule.matches(packet)]
    with pytest.raises(Reject, match="one row move"):
        drill.solve(table)
    with pytest.raises(Reject, match="invalid rule labels"):
        drill.solve(f"{table}\n\nMove rule 0 immediately before rule {second}.")
    with pytest.raises(Reject, match="move toward the top"):
        drill.solve(f"{table}\n\nMove rule {second} immediately before rule {third}.")
    with pytest.raises(Reject, match="deciding rule must change"):
        drill.solve(f"{table}\n\nMove rule {third} immediately before rule {second}.")


def test_login_tie_and_irrelevant_window():
    drill = drills.KINDS["login-window"]
    text, _ = drill.problems(61, 1)[0]
    header, first, second, *rows = text.splitlines()
    start, end = re.findall(r"\d+:\d+:\d+", header)
    counted = [r for r in rows if "Failed" in r and start <= r.split()[4] <= end]
    sources = {r.split()[-1] for r in counted}
    one_each = [next(r for r in counted if r.split()[-1] == ip) for ip in sources]
    tie = [header, first, second, rows[0], *one_each, next(r for r in rows if "Accepted" in r)]
    with pytest.raises(Reject, match="found 2"):
        drill.solve("\n".join(tie))
    with pytest.raises(Reject, match="window"):
        drill.solve("\n".join([header, first, second, *rows[1:-1]]))
    missing = one_each[0].split()[-1]
    with pytest.raises(Reject, match="two sources"):
        drill.solve(
            "\n".join(
                r for r in text.splitlines() if not r.endswith("from " + missing) or "Accepted" in r
            )
        )


def test_request_allows_neutral_but_rejects_ambiguous_and_unredacted_data():
    drill = drills.KINDS["request-class"]
    neutral = (
        '[14/Jun/2026:11:20:00] "GET /shelf HTTP/1.1" 200 312\n'
        "field=term value=[poetry] request_bytes=200\n\n"
        "Is the original request below, at or above the oversized cutoff? "
        "Give the difference in bytes."
    )
    assert drill.solve(neutral).answer == "7,800 bytes — below the cutoff"
    at_cutoff = neutral.replace("bytes=200", "bytes=8000")
    assert drill.solve(at_cutoff).answer == "0 bytes — at the cutoff"
    with pytest.raises(Reject, match="found 0"):
        drill.solve(neutral.replace("bytes=200", "bytes=4000"))
    with pytest.raises(Reject, match="found 2"):
        drill.solve(mutate("request-class", neutral))
    with pytest.raises(Reject, match="isolated"):
        drill.solve(neutral.replace("poetry", "unclassified"))


def test_request_rejects_a_suspicion_the_printed_clue_does_not_support():
    drill = drills.KINDS["request-class"]
    text = (
        '[14/Jun/2026:11:20:00] "GET /shelf/../[omitted] HTTP/1.1" 400 312\n'
        "field=term value=[poetry] request_bytes=200\n\n"
        "Name the field and cite the clue that supports suspected directory traversal."
    )
    assert drill.solve(text).answer == "request path — parent step in a GET request"
    with pytest.raises(Reject, match="task does not match the evidence"):
        drill.solve(text.replace("directory traversal", "cross-site scripting"))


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
    assert len(re.findall(r"^## Problem \d+", sheet.read_text(), re.M)) == 7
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
    # Exercise an exam reservation on the key and a malformed address on the worksheet.
    shutil.copytree("registry", tmp_path / "registry")
    root = tmp_path / drills.GENERATED
    pair = drills.pages("packet-trace", 1, 2)
    sheet, key = pair
    pair[key] += b"\n10.51.31.9\n"
    assert drills.publish(root, pair, check=False, complete=False) == 1
    assert not root.exists()
    drills.write_pages(root, pair)
    assert safety(tmp_path) == 0
    assert check_registry(tmp_path) == 1
    pair[sheet] += b"\n10.42.999.10\n"
    drills.write_pages(root, pair)
    assert safety(tmp_path) == 1


def test_registry_uses_current_study_reservations(tmp_path, capsys):
    shutil.copytree("registry", tmp_path / "registry")
    path = tmp_path / "registry/scenarios.yaml"
    data = yaml.safe_load(path.read_text())
    study = data["namespaces"]["study"]
    assert set(drills.files.USERS) <= set(study["usernames"])
    assert "lessons.bin" in study["file_names"] and "desk-01" in study["hostnames"]
    pair = drills.pages("login-window", 1, 12)
    assert all(b"172.25." in page for page in pair.values())
    drills.write_pages(tmp_path / drills.GENERATED, pair)
    assert check_registry(tmp_path) == safety(tmp_path) == 0
    study["address_blocks"].remove("172.25.0.0/16")
    path.write_text(yaml.safe_dump(data))
    assert check_registry(tmp_path) == 1
    errors = capsys.readouterr().err
    assert "not registered in study" in errors
    assert all(str(p) in errors for p in pair)


@pytest.mark.parametrize("fragment", ["\x00", "value=[<script>extra]", "GET /shelf/../report"])
def test_preflight_rejects_broken_text_or_incomplete_redaction(tmp_path, fragment):
    pair = drills.pages("request-class", 61, 1)
    pair[next(iter(pair))] += fragment.encode()
    assert drills.publish(tmp_path, pair, check=False, complete=False) == 1
    assert not list(tmp_path.iterdir())


def test_large_keyspace_set_and_exact_factors():
    drill = drills.KINDS["keyspace"]
    assert len(drill.problems(13, 1500)) == 1500
    for factor in ("1", "17", "1.09091", "512 (513)"):
        with pytest.raises(Reject):
            drill.solve(f"Extend 64 bits for a factor of {factor}")


def test_large_runs_do_not_exhaust_permission_modes():
    questions = drills.KINDS["numeric-to-string"].problems(13, 600)
    assert len(questions) == 600
    assert len({text for text, _ in questions[:100]}) == 100


@pytest.mark.parametrize("obstacle", ["sheet-link", "key-directory", "parent-link", "root-link"])
def test_publication_refuses_unsafe_destinations_before_writing(tmp_path, obstacle, monkeypatch):
    root = tmp_path / "out"
    outside = tmp_path / "outside"
    outside.mkdir()
    victim = outside / "saved.md"
    victim.write_text("unrelated")
    sheet, key = drills.pages("chmod", 0, 1)
    if obstacle == "root-link":
        root.symlink_to(outside, target_is_directory=True)
    elif obstacle == "parent-link":
        root.mkdir()
        (root / sheet.parent).symlink_to(outside, target_is_directory=True)
    else:
        (root / sheet.parent).mkdir(parents=True)
        if obstacle == "sheet-link":
            (root / sheet).symlink_to(victim)
        else:
            (root / key).mkdir()
    assert run(monkeypatch, "--kind", "chmod", "--seed", 0, "--count", 1, "-o", root) == 1
    assert victim.read_text() == "unrelated"
    assert list(outside.iterdir()) == [victim]
    assert not (root / sheet).exists() or (root / sheet).is_symlink()


def test_publication_rolls_back_when_second_replace_fails(tmp_path, monkeypatch):
    pair = drills.pages("chmod", 0, 1)
    sheet, key = pair
    (tmp_path / sheet.parent).mkdir()
    (tmp_path / sheet).write_text("saved")
    replace_file = Path.replace

    def replace(path, target):
        if target == tmp_path / key:
            raise OSError("disk full")
        return replace_file(path, target)

    monkeypatch.setattr(Path, "replace", replace)
    with pytest.raises(OSError, match="disk full"):
        drills.write_pages(tmp_path, pair)
    assert (tmp_path / sheet).read_text() == "saved"
    assert not (tmp_path / key).exists()


def test_printed_evidence_tracks_calibrated_grammars():
    formats = yaml.safe_load((REPO / "specs/calibration.yaml").read_text())["formats"]
    auth = re.compile(formats["auth_log"]["grammar"])
    network = re.compile(formats["firewall_network"]["grammar"])
    extensions = set()
    for kind in ("packet-trace", "rule-swap", "login-window"):
        for path in (drills.GENERATED / kind).glob("*.md"):
            if path.name.endswith("-answers.md"):
                continue
            for block in path.read_text().split("## Problem ")[1:]:
                if kind == "login-window":
                    rows = block.split("~~~text\n")[1].split("\n~~~")[0].splitlines()[3:]
                    assert rows
                    for n, row in enumerate(rows, 1):
                        assert row.startswith(f"{n} - ") and auth.fullmatch(row)
                else:
                    rows = [s for s in block.splitlines() if re.match(r"^\| \d", s)]
                    assert rows
                    for row in rows:
                        fields = [s.strip() for s in row.strip("|").split("|")]
                        if fields[2] == "ALL":
                            extensions.add("direction")
                            fields[2] = "Inbound"
                        if "-" in fields[4]:
                            extensions.add("port")
                            low, high = map(int, fields[4].split("-"))
                            assert 0 < low < high <= 65535
                            fields[4] = str(low)
                        assert network.fullmatch(" ".join(fields))
    assert extensions == {"direction", "port"}
