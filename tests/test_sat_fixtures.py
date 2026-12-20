"""SAT rejection fixtures (#367 R7): every mutation fails on its named rule and location."""

from __future__ import annotations

from pathlib import Path

import pytest
import sat_fixture_gen
from apcy import sat_blueprint as B
from apcy import sat_fixtures as F

FILES = F.fixture_files()
ROOT = Path(__file__).resolve().parents[1]

# Rules that no mutation record can express: they need a file, a name, a missing file or several
# forms that each pass alone. Each is exercised by a negative test in tests/test_sat_cli.py (and the
# batch rules in isolation, with `check_batch`, in tests/test_sat_blueprint.py);
# test_exempt_rules_are_named_in_a_negative_test keeps that list honest.
TESTED_ELSEWHERE = {
    "load",
    "form ids",
    "evidence files",
    "batch totals",
    "form parity",
    "routing coverage",
    "conform id",
    "conform annotation",
    "conform kind",
    "conform scoring",
    "conform timing",
    "conform policy",
    "conform count",
}


def test_the_fixture_directory_is_populated() -> None:
    assert len(FILES) >= 60
    assert F.FIXTURE_DIR == ROOT / "blueprints" / "sat" / "fixtures"


@pytest.mark.parametrize("path", FILES, ids=[p.stem for p in FILES])
def test_fixture_fails_exactly_as_named(path: Path) -> None:
    fixture = F.load_fixture(path)
    violations = F.run_fixture(fixture)
    assert violations, f"{path.name}: the mutated record passed"
    assert F.evaluate(fixture, violations) == [], "\n".join(str(v) for v in violations)


def test_exempt_rules_are_named_in_a_negative_test() -> None:
    sources = "".join(
        (ROOT / "tests" / name).read_text(encoding="utf-8")
        for name in ("test_sat_cli.py", "test_sat_blueprint.py")
    )
    for rule in sorted(TESTED_ELSEWHERE):
        assert f'"{rule}"' in sources, f"no negative test names the rule {rule!r}"


@pytest.mark.parametrize("path", FILES, ids=[p.stem for p in FILES])
def test_path_diagnostics_are_named_at_every_path_they_report(path: Path) -> None:
    """A module of the second stage is on two paths; naming one would let the other go quiet."""
    fixture = F.load_fixture(path)
    named = {(entry["rule"], entry["where"]) for entry in fixture["expect"]}
    for violation in F.run_fixture(fixture):
        if "/path " in violation.where:
            assert (violation.rule, violation.where) in named, str(violation)


def test_no_fixture_fails_on_generic_digest_drift() -> None:
    """There is no digest rule: every rule a fixture trips is a semantic or schema rule."""
    assert not [rule for rule in B.RULE_ORDER if "digest" in rule or "drift" in rule]


def test_committed_fixtures_equal_the_generator_output() -> None:
    assert sat_fixture_gen.main(["--check"]) == 0


def test_every_validator_rule_has_a_rejection_fixture() -> None:
    covered = set()
    for path in FILES:
        covered |= {entry["rule"] for entry in F.load_fixture(path)["expect"]}
    missing = set(B.RULE_ORDER) - covered - TESTED_ELSEWHERE
    assert not missing, f"rules with no fixture: {sorted(missing)}"
    assert "schema" in covered


def test_the_named_fixtures_of_the_issue_exist() -> None:
    names = {path.stem for path in FILES}
    for required in (
        "spr-pretest-misplaced",
        "paths-repeat-a-tuple",
        "module-id-swap",
        "module-list-order",
        "batch-swapped-modules",
        "checks-arbitrary-blueprint-hash",
        "checks-wrong-revision",
        "checks-dropped-open-finding",
        "evidence-dropped-open-finding",
        "evidence-reopened-finding",
        "evidence-finding-unknown-item",
        "screen-one-item-similarity",
        "screen-repeated-item",
        "screen-internal-clue-pair",
        "screen-unrelated-predecessor",
        "screen-other-rule-predecessor",
        "missing-alternative-key-rw",
        "missing-alternative-module-rw",
        "scoring-tags-count",
        "scoring-tags-twin",
        "scoring-tags-record",
        "false-score-label",
        "unbalanced-path-domain",
        "unbalanced-path-skill",
        "unbalanced-path-count",
        "unbalanced-path-scored",
        "bad-response-mix",
        "missing-combination",
        "shared-alternative",
        "orphan-module",
        "alternatives-minutes",
        "alternatives-tools-mode",
        "reversed-demand-rw",
        "branch-inverted-math",
        "wrong-stimulus-pair",
        "wrong-stimulus-graphic",
        "duplicate-id",
        "threshold-present",
        "break-not-skippable",
        "break-missing",
        "rw-calculator",
        "calculator-cas",
        "rw-spr",
        "rw-graphic-type",
        "spr-share",
        "spr-ineligible",
        "first-module-flat",
        "skill-domain",
        "slot-id",
        "timing-over",
        "fit-as-spr",
        "batch-duplicate-form",
        "evidence-stale-slot-hash",
        "evidence-blank-report",
        "wrong-edition",
    ):
        assert required in names, required


def test_a_threshold_is_a_schema_error_at_the_route() -> None:
    fixture = F.load_fixture(F.FIXTURE_DIR / "threshold-present.yaml")
    violations = F.run_fixture(fixture)
    assert [(v.rule, v.where) for v in violations] == [("schema", "sat-1 plan[1].rule")]


def test_a_fixture_that_passes_or_names_too_little_is_reported() -> None:
    fixture = {"base": "sat-1", "edits": [], "expect": [{"rule": "schema", "where": "sat-1"}]}
    violations = F.run_fixture(fixture)
    assert violations == []
    assert "the mutated record passed" in F.evaluate(fixture, violations)
    partial = F.load_fixture(F.FIXTURE_DIR / "alternatives-minutes.yaml")
    partial["expect"] = partial["expect"][:1]
    problems = F.evaluate(partial, F.run_fixture(partial))
    assert any(problem.startswith("unnamed rule") for problem in problems)
    wrong_place = F.load_fixture(F.FIXTURE_DIR / "scoring-tags-record.yaml")
    wrong_place["expect"] = [{"rule": "scorable record", "where": "sat-1/plan[4]"}]
    assert F.evaluate(wrong_place, F.run_fixture(wrong_place))[0].startswith("missing")


def test_edits_apply_to_a_copy_and_report_bad_pointers() -> None:
    record = B.build_form(1)
    before = B.dump_yaml(record)
    edited = F.apply_edits(
        record,
        [
            {"op": "replace", "path": "/plan/1/scorable", "value": 1},
            {"op": "remove", "path": "/plan/2"},
            {
                "op": "add",
                "path": "/plan/-",
                "value": {"type": "break", "minutes": 1, "skippable": True},
            },
            {
                "op": "add",
                "path": "/plan/0",
                "value": {"type": "break", "minutes": 2, "skippable": True},
            },
        ],
    )
    assert B.dump_yaml(record) == before, "the base is never modified"
    assert [e["type"] for e in edited["plan"]] == [
        "break",
        "module",
        "route",
        "module",
        "route",
        "break",
    ]
    for edit in (
        {"op": "replace", "path": "/nope", "value": 1},
        {"op": "remove", "path": "/plan/99"},
        {"op": "add", "path": "/form", "value": "x"},
        {"op": "move", "path": "/form"},
        {"op": "replace", "path": "", "value": 1},
        {"op": "replace", "path": "plan", "value": 1},
    ):
        with pytest.raises(F.FixtureError):
            F.apply_edits(record, [edit])


def test_malformed_fixture_files_are_refused(tmp_path: Path) -> None:
    cases = {
        "missing.yaml": "base: sat-1\n",
        "unknown.yaml": "base: sat-1\nedits: []\nexpect: []\nextra: 1\n",
        "target.yaml": "base: sat-1\ntarget: other\nedits: []\nexpect: []\n",
        "expect.yaml": "base: sat-1\nedits: []\nexpect: [schema]\n",
    }
    for name, text in cases.items():
        path = tmp_path / name
        path.write_text(text, encoding="utf-8")
        with pytest.raises(F.FixtureError):
            F.load_fixture(path)
