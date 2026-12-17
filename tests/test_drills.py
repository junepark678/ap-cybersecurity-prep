"""Generated hands-on drills (A6.8): determinism, unique helper-verified answers, degeneracy,
the study namespace and safety gates, and the committed sets."""

from __future__ import annotations

import hashlib
import os
import random
import re
import shutil
import subprocess
import sys
from collections import Counter
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

import pytest
import yaml
from apcy import drills
from apcy.drills import crypto, net, perms, requests, signin
from apcy.drills.core import Degenerate, Problem, Stats, generate
from apcy.drills.gate import gate_errors
from apcy.drills.pool import DEFAULT, Pool
from apcy.study import framework_ids

REPO = Path(__file__).resolve().parents[1]
KINDS = drills.kinds()
PROPERTY_SEEDS = range(1000, 1200)  # 200 seeds per kind
ISSUE_KINDS = {
    "perm-octal-to-string": "numeric-to-string permissions",
    "perm-string-to-octal": "string-to-numeric permissions",
    "chmod-apply": "apply a chmod to a listing",
    "file-access": "who can do what to this file",
    "firewall-trace": "trace a packet through a rule table",
    "rule-swap": "which rule swap changes the verdict",
    "failed-logins": "count failed logins per source in a window and name the pattern",
    "request-class": "match a request line to an attack class",
    "key-step": "which key is used at each step of a message exchange",
    "keyspace": "keyspace comparisons",
}


def test_all_ten_issue_kinds_are_implemented() -> None:
    assert set(KINDS) == set(ISSUE_KINDS)
    assert len(KINDS) == 10


@pytest.mark.parametrize("name", sorted(KINDS))
def test_coverage_ids_exist_in_the_framework_index(name: str) -> None:
    los, eks = framework_ids(REPO)
    assert KINDS[name].coverage
    assert set(KINDS[name].coverage) <= los | eks


# -- determinism -----------------------------------------------------------------------------


@pytest.mark.parametrize("name", sorted(KINDS))
def test_each_kind_generates_deterministically_from_a_seed(name: str) -> None:
    kind = KINDS[name]
    first = generate(kind, 7, 12)
    assert generate(drills.kinds()[name], 7, 12) == first
    assert generate(kind, 8, 12) != first


def test_output_is_identical_across_processes_and_hash_seeds() -> None:
    script = (
        "import hashlib\n"
        "from apcy import drills\n"
        "digest = hashlib.sha256()\n"
        "for kind in drills.kinds().values():\n"
        "    for seed in (1, 2, 3):\n"
        "        for text in drills.render(kind, seed, 12, 'x', 'x').values():\n"
        "            digest.update(text.encode())\n"
        "print(digest.hexdigest())\n"
    )
    digests = set()
    for hash_seed in ("1", "2"):
        env = {**os.environ, "PYTHONHASHSEED": hash_seed}
        result = subprocess.run(
            [sys.executable, "-c", script],
            cwd=REPO,
            env=env,
            capture_output=True,
            text=True,
            check=True,
        )
        digests.add(result.stdout.strip())
    assert len(digests) == 1


# -- uniqueness: 200 seeds per kind -----------------------------------------------------------


@pytest.mark.parametrize("name", sorted(KINDS))
def test_every_problem_of_200_seeds_has_exactly_one_helper_verified_answer(name: str) -> None:
    kind = KINDS[name]
    checked = 0
    letters: Counter[str] = Counter()
    stats = Stats()
    for seed in PROPERTY_SEEDS:
        for problem in generate(kind, seed, 12, stats):
            flags = kind.judge(problem)
            assert flags.count(True) == 1, (seed, problem)
            assert flags[problem.key], (seed, problem)
            assert len(set(problem.options)) == 4
            letters[problem.letter] += 1
            checked += 1
    assert checked == len(PROPERTY_SEEDS) * 12 == 2400
    assert set(letters) == set("ABCD")  # the key is not stuck on one letter
    assert max(letters.values()) < 0.4 * checked
    print(
        f"{name}: {checked} problems from {len(PROPERTY_SEEDS)} seeds, each with exactly one "
        f"helper-verified option; {stats.rejected} of {stats.drawn} draws rejected"
    )


def test_judges_read_the_printed_problem_not_the_key() -> None:
    """Changing the printed stimulus changes the judged answer: the key is not consulted."""
    kind = KINDS["perm-string-to-octal"]
    problem = generate(kind, 3, 1)[0]
    wrong = (problem.key + 1) % 4
    printed = problem.stimulus.split()[1]
    other = perms.pm.parse_mode_text(problem.options[wrong]).symbolic()
    flags = kind.judge(replace(problem, stimulus=problem.stimulus.replace(printed, other, 1)))
    assert flags == [index == wrong for index in range(4)]


# -- degeneracy: seeded mutations ----------------------------------------------------------------


def valid_spec(kind, rng: random.Random):  # noqa: ANN001, ANN201
    while True:
        spec = kind.draw(rng)
        try:
            kind.check(spec)
        except Degenerate:
            continue
        return spec


def same_digit(spec, rng):  # noqa: ANN001, ANN201
    digit = rng.randrange(8)
    return replace(spec, listing=replace(spec.listing, bits=digit * 0o111))


def chmod_noop(spec, rng):  # noqa: ANN001, ANN201
    owner = perms.pm.Mode(spec.listing.bits).owner.letters.replace("-", "")
    return replace(spec, clauses=(f"u={owner}",))


def chmod_cancels(spec, rng):  # noqa: ANN001, ANN201
    bits = spec.listing.bits & ~0o020
    return replace(spec, listing=replace(spec.listing, bits=bits), clauses=("g+w", "g-w"))


def one_action(spec, rng):  # noqa: ANN001, ANN201
    action = rng.choice(("Allow", "Deny"))
    return replace(spec, rules=tuple(replace(rule, action=action) for rule in spec.rules))


def matching_agree(spec, rng):  # noqa: ANN001, ANN201
    packet = spec.packet.helper()
    first = spec.verdict().action.capitalize()
    return replace(
        spec,
        rules=tuple(
            replace(rule, action=first) if rule.helper().matches(packet) else rule
            for rule in spec.rules
        ),
    )


def whole_log_window(spec, rng):  # noqa: ANN001, ANN201
    times = [event.at for event in spec.events]
    return replace(spec, start=min(times), end=max(times))


def mixed_flags(spec, rng):  # noqa: ANN001, ANN201
    reading = KINDS["failed-logins"].reading(spec)
    top = reading.top[0]
    events = list(spec.events)
    mine = [
        i
        for i, e in enumerate(events)
        if e.source == top and e.outcome == "failed" and spec.start <= e.at <= spec.end
    ]
    flag = not events[mine[0]].preset
    events[mine[0]] = replace(events[mine[0]], preset=flag)
    events[mine[1]] = replace(events[mine[1]], preset=not flag)
    return replace(spec, events=tuple(events))


def tie(spec, rng):  # noqa: ANN001, ANN201
    reading = KINDS["failed-logins"].reading(spec)
    top = reading.top[0]
    other = next(e.source for e in spec.events if e.source != top)
    gap = reading.counts[top] - reading.counts.get(other, 0)
    taken = {e.at for e in spec.events}
    events = list(spec.events)
    moment = spec.start
    while gap:
        moment += timedelta(seconds=1)
        if moment not in taken:
            events.append(signin.Event(moment, "failed", "11111", other))
            gap -= 1
    return replace(spec, events=tuple(events))


def two_indicators(spec, rng):  # noqa: ANN001, ANN201
    return replace(spec, tokens=("'", "OR", "<script>"), size=500)


def gap_size(spec, rng):  # noqa: ANN001, ANN201
    return replace(spec, size=rng.randint(requests.NORMAL_LIMIT, requests.OVERSIZED - 1))


def one_way(spec, rng):  # noqa: ANN001, ANN201
    a, b = spec.parties
    steps = (
        crypto.Step(a, "encrypt", "hold notice", b),
        crypto.Step(b, "decrypt", "hold notice", a),
        crypto.Step(a, "encrypt", "room booking", b),
        crypto.Step(b, "decrypt", "room booking", a),
    )
    return replace(spec, scheme="asymmetric", steps=steps, asked=rng.randrange(4))


def same_party(spec, rng):  # noqa: ANN001, ANN201
    return replace(spec, parties=(spec.parties[0], spec.parties[0]))


def equal_lengths(spec, rng):  # noqa: ANN001, ANN201
    return replace(spec, shape="ratio", large=spec.small)


def no_extra_bits(spec, rng):  # noqa: ANN001, ANN201
    return replace(spec, shape="extra-bits", large=0)


MUTATIONS = {
    "perm-string-to-octal": [same_digit],
    "perm-octal-to-string": [same_digit],
    "chmod-apply": [chmod_noop, chmod_cancels],
    "file-access": [same_digit],
    "firewall-trace": [one_action, matching_agree],
    "rule-swap": [one_action, matching_agree],
    "failed-logins": [whole_log_window, mixed_flags, tie],
    "request-class": [two_indicators, gap_size],
    "key-step": [one_way, same_party],
    "keyspace": [equal_lengths, no_extra_bits],
}


def test_every_kind_has_degeneracy_mutations() -> None:
    assert set(MUTATIONS) == set(KINDS)


@pytest.mark.parametrize(
    ("name", "mutation"),
    [(name, mutation) for name, found in MUTATIONS.items() for mutation in found],
    ids=lambda value: getattr(value, "__name__", value),
)
def test_seeded_degenerate_mutations_are_rejected(name: str, mutation) -> None:  # noqa: ANN001
    kind = KINDS[name]
    rng = random.Random(f"mutation:{name}:{mutation.__name__}")
    for _ in range(50):
        spec = valid_spec(kind, rng)
        kind.check(spec)  # the draw itself is sound
        with pytest.raises(Degenerate):
            kind.check(mutation(spec, rng))


class Rigged:
    """A kind whose first draws are seeded degenerate mutations; records what it poses."""

    def __init__(self, name: str, mutation, count: int) -> None:  # noqa: ANN001
        self.inner = drills.kinds()[name]
        self.mutation = mutation
        self.left = count
        self.posed: list = []
        self.rng = random.Random(f"rigged:{name}")
        for attribute in ("name", "title", "coverage", "intro"):
            setattr(self, attribute, getattr(self.inner, attribute))

    def draw(self, rng: random.Random):  # noqa: ANN201
        if self.left:
            self.left -= 1
            return self.mutation(valid_spec(self.inner, self.rng), self.rng)
        return self.inner.draw(rng)

    def check(self, spec) -> None:  # noqa: ANN001
        self.inner.check(spec)

    def pose(self, spec, rng: random.Random) -> Problem:  # noqa: ANN001
        self.posed.append(spec)
        return self.inner.pose(spec, rng)

    def judge(self, problem: Problem) -> list[bool]:
        return self.inner.judge(problem)


@pytest.mark.parametrize("name", sorted(MUTATIONS))
def test_generator_rejects_and_redraws_degenerate_draws(name: str) -> None:
    rigged = Rigged(name, MUTATIONS[name][0], count=25)
    stats = Stats()
    problems = generate(rigged, 5, 3, stats)  # type: ignore[arg-type]
    assert len(problems) == 3
    assert stats.rejected >= 25
    assert rigged.posed
    for spec in rigged.posed:
        rigged.inner.check(spec)  # nothing degenerate reached a worksheet


# -- namespace and safety ---------------------------------------------------------------------


def test_default_pool_uses_only_study_reservations() -> None:
    registry = yaml.safe_load((REPO / "registry/scenarios.yaml").read_text(encoding="utf-8"))
    study = registry["namespaces"]["study"]
    assert set(DEFAULT.accounts) <= set(study["usernames"])
    assert set(DEFAULT.people) <= set(study["people"])
    assert set(DEFAULT.organizations) <= set(study["organizations"])
    assert set(DEFAULT.hosts) <= set(study["hostnames"])
    reserved = [__import__("ipaddress").ip_network(b) for b in study["address_blocks"]]
    for block in DEFAULT.networks():
        assert any(block.subnet_of(r) for r in reserved)
    owned_elsewhere = {
        value.casefold()
        for name, namespace in registry["namespaces"].items()
        if name != "study"
        for values in namespace.values()
        for value in values
    }
    plain = (*DEFAULT.groups, *DEFAULT.files, *DEFAULT.programs)
    assert not {word.casefold() for word in plain} & owned_elsewhere


def committed_files() -> dict[str, str]:
    root = REPO / drills.GENERATED
    return {
        str(drills.GENERATED / path.relative_to(root)): path.read_text(encoding="utf-8")
        for path in sorted(root.rglob("*.md"))
    }


def test_committed_sets_pass_the_namespace_and_safety_gates() -> None:
    assert gate_errors(committed_files(), REPO) == []


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("from 10.43.7.9", "address is not registered in study"),
        ("from 8.8.8.8", "address is outside reserved ranges"),
        ("from 10.0.0.5", "belongs to namespace fixtures"),
        ("see portal.example.net", "domain is not registered in study"),
        ("Contact Oracle support.", "real-org denylist"),
        ("`$ ls -l /home/kiosk`", "username belongs to namespace fixtures"),
        ("value=[<script>alert]", "more than an inert indicator"),
        ("GET /covers/../etc", "more than an inert indicator"),
        ("tokens=[UNION SELECT]", "more than an inert indicator"),
    ],
)
def test_gate_rejects_text_outside_the_namespace_or_unsafe(text: str, message: str) -> None:
    errors = gate_errors({"study/drills/x.md": f"# Drill\n\nA line {text}.\n"}, REPO)
    assert any(message in error for error in errors), errors


# Additional study reservations, taken from the scenario registry of commit d033c06 for this
# temporary test only. registry/scenarios.yaml is not changed.
D033C06_STUDY = {
    "people": ["Nico Bell", "Leah Neri", "Asha Flint"],
    "organizations": ["Kitewater College"],
    "usernames": ["nbell", "lneri"],
    "hostnames": ["study-02", "shelf-srv"],
    "address_blocks": ["172.25.0.0/16", "203.0.113.192/26"],
}
WIDE_POOL = Pool(
    accounts=(*DEFAULT.accounts, *D033C06_STUDY["usernames"]),
    people=(*DEFAULT.people, *D033C06_STUDY["people"]),
    organizations=(*DEFAULT.organizations, *D033C06_STUDY["organizations"]),
    hosts=(*DEFAULT.hosts, *D033C06_STUDY["hostnames"]),
    blocks=(*DEFAULT.blocks, *D033C06_STUDY["address_blocks"]),
)


def reserved_repo(tmp_path: Path) -> Path:
    shutil.copytree(REPO / "registry", tmp_path / "registry")
    path = tmp_path / "registry/scenarios.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    study = data["namespaces"]["study"]
    for category, values in D033C06_STUDY.items():
        study[category] = sorted(set(study[category]) | set(values))
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return tmp_path


def test_a_wider_reserved_pool_stays_inside_its_namespace(tmp_path: Path) -> None:
    root = reserved_repo(tmp_path)
    files = {}
    for name, kind in drills.kinds(WIDE_POOL).items():
        for seed in range(1, 6):
            files.update(drills.render(kind, seed, 12, f"study/drills/{name}-{seed}", "t"))
            for problem in generate(kind, seed, 12):
                flags = kind.judge(problem)
                assert flags.count(True) == 1 and flags[problem.key]
    text = "\n".join(files.values())
    assert "172.25." in text and "203.0.113." in text and "study-02" in text
    assert "Nico" in text or "Leah" in text or "Asha" in text
    assert gate_errors(files, root) == []
    # Against the committed registry the same output is refused: the gate, not luck, holds it.
    unreserved = gate_errors(files, REPO)
    assert any("172.25." in error and "not registered in study" in error for error in unreserved)


# -- committed sets and the command line ----------------------------------------------------------


def test_ten_worksheets_of_twelve_per_kind_each_with_an_answer_page() -> None:
    root = REPO / drills.GENERATED
    for name in KINDS:
        sheets = sorted(p.name for p in (root / name).glob("set-??.md"))
        assert sheets == [f"set-{n:02d}.md" for n in range(1, 11)], name
        for sheet in sheets:
            text = (root / name / sheet).read_text(encoding="utf-8")
            answers = (root / name / sheet.replace(".md", "-answers.md")).read_text(
                encoding="utf-8"
            )
            assert len(re.findall(r"^## Problem \d+$", text, re.M)) == 12
            assert len(re.findall(r"^\| \d+ \| [ABCD] \| ", answers, re.M)) == 12
            assert sheet.replace(".md", "-answers.md") in text  # linked both ways
            assert f"({sheet})" in answers
            assert "Answers are on the" in text and "| Option |" not in text


def test_every_link_in_the_committed_sets_resolves() -> None:
    from apcy.study import _link_errors, parse_guide

    for path in sorted((REPO / drills.GENERATED).rglob("*.md")):
        assert _link_errors(parse_guide(path)) == [], path


def test_committed_sets_reproduce_exactly(capsys: pytest.CaptureFixture[str]) -> None:
    assert drills.main(["--root", str(REPO), "build", "--check"]) == 0
    assert "100 worksheets of 12 problems" in capsys.readouterr().out


def test_check_reports_edits_missing_and_extra_files(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    shutil.copytree(REPO / "registry", tmp_path / "registry")
    assert drills.main(["--root", str(tmp_path), "build"]) == 0
    assert drills.main(["--root", str(tmp_path), "build", "--check"]) == 0
    target = tmp_path / drills.GENERATED
    (target / "keyspace/set-03.md").write_text("edited\n", encoding="utf-8")
    (target / "rule-swap/set-04-answers.md").unlink()
    (target / "keyspace/set-11.md").write_text("stray\n", encoding="utf-8")
    capsys.readouterr()
    assert drills.main(["--root", str(tmp_path), "build", "--check"]) == 1
    err = capsys.readouterr().err
    assert "keyspace/set-03.md: differs from a fresh build" in err
    assert "rule-swap/set-04-answers.md: missing" in err
    assert "rule-swap/set-04.md: worksheet has no answer page" in err
    assert "keyspace/set-11.md: not produced by the generator" in err


def test_generate_command_writes_a_worksheet_and_a_separate_answer_page(tmp_path: Path) -> None:
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "apcy.cli",
            "drills",
            "generate",
            "--kind",
            "firewall-trace",
            "--seed",
            "42",
            "--count",
            "5",
            "--out",
            str(tmp_path),
        ],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=True,
    )
    sheet = tmp_path / "firewall-trace-seed-42.md"
    answers = tmp_path / "firewall-trace-seed-42-answers.md"
    assert sheet.is_file() and answers.is_file()
    assert len(re.findall(r"^## Problem", sheet.read_text(encoding="utf-8"), re.M)) == 5
    assert "| 5 |" in answers.read_text(encoding="utf-8")
    assert "degenerate or repeated draws rejected" in result.stderr
    again = drills.render(KINDS["firewall-trace"], 42, 5, "firewall-trace-seed-42", "seed 42")
    assert sheet.read_text(encoding="utf-8") == again["firewall-trace-seed-42.md"]


def test_make_check_runs_the_reproducibility_check() -> None:
    """`make check` runs pytest, and pytest runs `apcy drills build --check` on the committed sets
    (`test_committed_sets_reproduce_exactly`). The registry's gate list is not edited here."""
    assert "uv run pytest" in (REPO / "Makefile").read_text(encoding="utf-8")
    assert "test_committed_sets_reproduce_exactly" in Path(__file__).read_text(encoding="utf-8")


def test_docs_explain_how_to_generate_fresh_sets() -> None:
    text = (REPO / "docs/study/drills.md").read_text(encoding="utf-8")
    assert "apcy drills generate --kind" in text
    for name in KINDS:
        assert f"`{name}`" in text


# -- a few problems checked by hand --------------------------------------------------------------


def test_owner_triplet_wins_even_when_others_hold_more() -> None:
    kind = KINDS["file-access"]
    listing = perms.Listing(0o047, "mvale", "editors", 400, "Jun 12 11:20", "cuecard")
    spec = perms.AccessSpec(listing, "rights", "owner")
    kind.check(spec)
    problem = kind.pose(spec, random.Random(0))
    assert problem.answer == "No access"


def test_first_match_decides_even_when_a_later_rule_disagrees() -> None:
    rules = (
        net.RuleSpec(1, "Deny", "Inbound", "TCP", "22", "10.42.9.0/24"),
        net.RuleSpec(2, "Allow", "Inbound", "TCP", "443", "ALL"),
        net.RuleSpec(3, "Deny", "Inbound", "ALL", "ALL", "10.42.7.0 - 10.42.7.63"),
    )
    packet = net.PacketSpec("Inbound", "TCP", 443, "10.42.7.20")
    spec = net.TableSpec(rules, packet)
    KINDS["firewall-trace"].check(spec)
    problem = KINDS["firewall-trace"].pose(spec, random.Random(0))
    assert problem.answer == "Allowed by rule 2"
    swap = KINDS["rule-swap"]
    flips = swap.flips(spec)
    assert {pair for pair, flag in flips.items() if flag} == {(0, 2), (1, 2)}


def test_request_lines_name_one_class_each() -> None:
    line = "09:00:00 GET /search field=title value=[', OR, 1=1] bytes=400"
    assert requests.classify(line) == requests.SQL
    assert requests.classify(line.replace("400", "9000")) is None  # two classes
    assert requests.classify("09:00:00 GET /covers/../[omitted] field=note value=[maps] bytes=9")
    with pytest.raises(ValueError):
        requests.indicators(line.replace("400", "4000"))


def test_digest_of_committed_sets_is_stable() -> None:
    """A cheap fingerprint for review: any regeneration that changes output changes this."""
    digest = hashlib.sha256()
    for text in drills.committed().values():
        digest.update(text.encode())
    on_disk = hashlib.sha256()
    for relative in drills.committed():
        on_disk.update((REPO / drills.GENERATED / relative).read_bytes())
    assert digest.hexdigest() == on_disk.hexdigest()
