"""The Calculus BC check ledger: a valid base, every ledger fixture, and the command."""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy import bc_blueprint as bp
from apcy import bc_ledger as led
from apcy.blueprint import schema_violations
from apcy.blueprint_cli import blueprint_main
from apcy.yamlio import load_yaml
from bc_fixture_tools import apply_edits, check_expectation, load_cases
from bc_ledger_base import build_base_ledger, current_hashes

BC = Path("blueprints/calculus-bc")
LEDGER_CASES = load_cases(BC / "fixtures" / "ledger")


@pytest.fixture(scope="module")
def strands() -> bp.Strands:
    loaded, errors = bp.load_strands(BC / "strands.yaml")
    assert errors == [] and loaded is not None
    return loaded


@pytest.fixture(scope="module")
def form() -> bp.Form:
    data, errors = bp.load_form(BC / "bc-1.yaml")
    assert errors == [] and data is not None
    return data


@pytest.fixture(scope="module")
def blueprint_sha() -> str:
    return bp.file_sha256(BC / "bc-1.yaml")


@pytest.fixture(scope="module")
def base(form: bp.Form, strands: bp.Strands, blueprint_sha: str) -> dict[str, Any]:
    return build_base_ledger(form, strands, blueprint_sha)


def judge(
    data: dict[str, Any], form: bp.Form, strands: bp.Strands, sha: str, hashes: dict[str, str]
) -> list[Any]:
    problems = schema_violations(Path("checks.yaml"), "bc-checks", data)
    return problems or led.check_ledger(data, form, strands, sha, hashes)


def test_base_ledger_is_schema_valid_and_clean(
    base: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    assert schema_violations(Path("checks.yaml"), "bc-checks", base) == []
    assert led.check_ledger(base, form, strands, blueprint_sha, current_hashes(base)) == []
    assert len(base["inventory"]) == 48


def test_base_ledger_holds_no_answer_content(base: dict[str, Any]) -> None:
    text = yaml.safe_dump(base)
    for word in ("solution", "rubric", "worked"):
        assert word not in text.lower()


@pytest.mark.parametrize(("name", "case"), LEDGER_CASES, ids=[n for n, _ in LEDGER_CASES])
def test_ledger_fixture_fails_on_its_named_rule(
    name: str,
    case: dict[str, Any],
    base: dict[str, Any],
    form: bp.Form,
    strands: bp.Strands,
    blueprint_sha: str,
) -> None:
    assert case["base"] == "ledger"
    changed = apply_edits(base, case["edits"], {"$blueprint_sha256": blueprint_sha})
    # `hashes: ledger` says the changed ledger's item hashes are the current content (a revised
    # item); otherwise the base ledger's are, and an edited hash is stale.
    hashes = current_hashes(changed if case.get("hashes") == "ledger" else base)
    violations = judge(changed, form, strands, blueprint_sha, hashes)
    assert check_expectation(case, violations) == []


def test_item_hashes_are_compared_only_when_supplied(
    base: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    stale = dict(current_hashes(base))
    stale["bc-1-mcq-a-q01"] = "0" * 64
    found = led.check_ledger(base, form, strands, blueprint_sha, stale)
    assert {v.rule for v in found} == {"ledger item hash"}
    assert led.check_ledger(base, form, strands, blueprint_sha, None) == []


def test_ledger_with_an_unknown_field_fails_the_schema(
    base: dict[str, Any],
) -> None:
    changed = apply_edits(base, [{"op": "set", "path": "extra", "value": 1}])
    assert schema_violations(Path("checks.yaml"), "bc-checks", changed)


def test_ledger_command(
    base: dict[str, Any],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    blueprint_sha: str,
) -> None:
    root = tmp_path / "bc"
    root.mkdir()
    for name in ("strands.yaml", "profile.yaml", "bc-1.yaml"):
        (root / name).write_bytes((BC / name).read_bytes())
    path = tmp_path / "checks.yaml"
    path.write_text(yaml.safe_dump(base, sort_keys=False), encoding="utf-8")
    assert blueprint_main(["bc", "ledger", str(path), "--root", str(root)]) == 0
    out = capsys.readouterr().out
    assert "ok" in out and "not compared" in out

    hashes = tmp_path / "hashes.yaml"
    good = current_hashes(base)
    hashes.write_text(yaml.safe_dump(good), encoding="utf-8")
    assert (
        blueprint_main(["bc", "ledger", str(path), "--root", str(root), "--hashes", str(hashes)])
        == 0
    )
    capsys.readouterr()
    good["bc-1-mcq-a-q01"] = "f" * 64
    hashes.write_text(yaml.safe_dump(good), encoding="utf-8")
    code = blueprint_main(["bc", "ledger", str(path), "--root", str(root), "--hashes", str(hashes)])
    assert code == 1
    assert "ledger item hash" in capsys.readouterr().err

    (root / "bc-1.yaml").write_text(
        (root / "bc-1.yaml").read_text(encoding="utf-8") + "# edited\n", encoding="utf-8"
    )
    assert blueprint_main(["bc", "ledger", str(path), "--root", str(root)]) == 1
    assert "ledger blueprint hash" in capsys.readouterr().err

    assert blueprint_main(["bc", "ledger", str(tmp_path / "none.yaml"), "--root", str(root)]) == 1
    assert (
        blueprint_main(["bc", "ledger", str(path), "--root", str(root), "--hashes", "no-such-file"])
        == 2
    )


def test_ledger_loads_a_plain_yaml_file(base: dict[str, Any], tmp_path: Path) -> None:
    path = tmp_path / "checks.yaml"
    path.write_text(yaml.safe_dump(base, sort_keys=False), encoding="utf-8")
    loaded, errors = led.load_ledger(path)
    assert errors == [] and loaded == load_yaml(path)


# -- positive records for the rules the fixtures break ----------------------------------------

HARD = "rows[item=bc-1-mcq-b-q07]"
EASY = "rows[item=bc-1-mcq-a-q01]"
FRQ_ROW = "rows[item=bc-1-frq-a-q01]"
OLD = "4" * 64
NEW = "5" * 64
SEAL = "6" * 64


def _solve(family: str, answer: str, agrees: bool, item_hash: str, seconds: int = 100) -> dict:
    return {
        "solver": {
            "model": {"b": "gpt-6-2-astra", "c": "claude-fable-5-2", "d": "gpt-6-2-sol"}[family],
            "family": "claude" if family == "c" else "openai",
        },
        "blind": True,
        "item_hash": item_hash,
        "sealed_sha256": SEAL,
        "answer": answer,
        "value": None,
        "method": "fixture method",
        "seconds": seconds,
        "agrees": agrees,
    }


def _adjudication(outcome: str, supersedes: str | None) -> dict[str, Any]:
    record = {
        "id": "bc-1-A001",
        "outcome": outcome,
        "by": ["claude-opus-5-5"],
        "date": "2026-12-21",
        "rationale": "fixture",
        "supersedes_hash": supersedes,
    }
    if outcome in led.K.REVISING_OUTCOMES:
        record["superseded_dissenting_lines"] = ["gpt-astra"]
    return record


def test_valid_solver_error_record_passes(
    base: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    key = base["rows"][1]["key"]
    item_hash = base["rows"][1]["item_hash"]
    changed = apply_edits(
        base,
        [
            {
                "op": "set",
                "path": f"{HARD}.solves[0]",
                "value": _solve("b", "A", False, item_hash),
            },
            {
                "op": "set",
                "path": f"{HARD}.solves[1]",
                "value": _solve("c", key, True, item_hash),
            },
            {
                "op": "set",
                "path": f"{HARD}.solves[2]",
                "value": _solve("d", key, True, item_hash),
            },
            {"op": "set", "path": f"{HARD}.status", "value": "adjudicated"},
            {
                "op": "set",
                "path": f"{HARD}.adjudication",
                "value": _adjudication("solver-error", None),
            },
        ],
    )
    assert judge(changed, form, strands, blueprint_sha, current_hashes(changed)) == []


@pytest.mark.parametrize(
    "outcome", ["key-corrected", "item-revised", "slot-change", "withdrawn-replaced"]
)
@pytest.mark.parametrize("adjudicator", ["claude-opus-5-5", "gpt-6-3-astra"])
def test_revised_record_checks_original_dissenting_line(
    outcome: str,
    adjudicator: str,
    base: dict[str, Any],
    form: bp.Form,
    strands: bp.Strands,
    blueprint_sha: str,
) -> None:
    key = base["rows"][1]["key"]
    changed = apply_edits(
        base,
        [
            {"op": "set", "path": f"{HARD}.item_hash", "value": NEW},
            {
                "op": "set",
                "path": f"{HARD}.solves[0]",
                "value": _solve("b", key, True, NEW),
            },
            {
                "op": "set",
                "path": f"{HARD}.solves[1]",
                "value": _solve("c", key, True, NEW),
            },
            {"op": "set", "path": f"{HARD}.status", "value": "adjudicated"},
            {
                "op": "set",
                "path": f"{HARD}.adjudication",
                "value": {**_adjudication(outcome, OLD), "by": [adjudicator]},
            },
        ],
    )
    found = judge(changed, form, strands, blueprint_sha, current_hashes(changed))
    if adjudicator == "claude-opus-5-5":
        assert found == []
    else:
        assert [v.rule for v in found] == ["ledger outcome"]
        assert "adjudicator line distinct" in found[0].limit

    del changed["rows"][1]["adjudication"]["superseded_dissenting_lines"]
    assert any(
        "superseded evidence" in v.limit
        for v in judge(changed, form, strands, blueprint_sha, current_hashes(changed))
    )


def test_a_rubric_finding_excuses_a_point_gap(
    base: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    gap = [{"op": "set", "path": f"{FRQ_ROW}.points[0].solvers", "value": [False, True]}]
    assert {
        v.rule
        for v in judge(apply_edits(base, gap), form, strands, blueprint_sha, current_hashes(base))
    } == {"ledger point"}
    finding = {
        "id": "bc-1-F001",
        "item": "bc-1-frq-a-q01",
        "kind": "rubric",
        "status": "fixed",
        "summary": "fixture rubric finding",
    }
    gap.append({"op": "set", "path": "findings", "value": [finding]})
    assert judge(apply_edits(base, gap), form, strands, blueprint_sha, current_hashes(base)) == []


def test_a_time_finding_and_an_adjudicated_screen_cover_a_long_solve(
    base: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    edits = [
        {"op": "set", "path": f"{EASY}.solves[0].seconds", "value": 400},
        {"op": "set", "path": f"{EASY}.screens.time.result", "value": "adjudicated"},
        {"op": "set", "path": f"{EASY}.status", "value": "adjudicated"},
        {"op": "set", "path": f"{EASY}.adjudication", "value": _adjudication("agree", None)},
    ]
    assert {
        v.rule
        for v in judge(apply_edits(base, edits), form, strands, blueprint_sha, current_hashes(base))
    } == {"ledger time"}
    edits.append(
        {
            "op": "set",
            "path": "findings",
            "value": [
                {
                    "id": "bc-1-F001",
                    "item": "bc-1-mcq-a-q01",
                    "kind": "time",
                    "status": "fixed",
                    "summary": "fixture time finding",
                }
            ],
        }
    )
    assert judge(apply_edits(base, edits), form, strands, blueprint_sha, current_hashes(base)) == []


def test_figure_screen_is_mandatory_where_the_plan_has_a_figure(
    base: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    with_figure = dict(form)
    with_figure["slots"] = [dict(s) for s in form["slots"]]
    with_figure["slots"][0]["figure"] = "function-graph"
    edits = [{"op": "set", "path": f"{EASY}.screens.figure.result", "value": "n/a"}]
    found = led.check_ledger(apply_edits(base, edits), with_figure, strands, blueprint_sha, None)
    assert [(v.rule, v.where) for v in found if v.rule == "ledger screen"] == [
        ("ledger screen", "bc-1 bc-1-mcq-a-q01 figure")
    ]
    assert not [
        v for v in led.check_ledger(apply_edits(base, edits), form, strands, blueprint_sha, None)
    ]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("2.61843917125", True),
        ("-0.5e-3", True),
        ("2.6184.3", False),
        ("NaN", False),
        ("inf", False),
        ("1e", False),
        ("", False),
        ("1e999", False),
        (" 7 ", True),
    ],
)
def test_parse_decimal_never_raises_and_rejects_non_decimals(text: str, expected: bool) -> None:
    assert (led.parse_decimal(text) is not None) is expected


def test_rounding_is_half_away_from_zero_and_truncation_is_toward_zero() -> None:
    from decimal import Decimal

    assert led.round_reference(Decimal("2.6185")) == Decimal("2.619")
    assert led.round_reference(Decimal("-2.6185")) == Decimal("-2.619")
    assert led.truncate_reference(Decimal("-2.6189")) == Decimal("-2.618")
    assert led.margin_distance(Decimal("2.6185")) == 0
    assert led.margin_distance(Decimal("2.61843917125")) > Decimal("0.05")


# -- the --hashes input ----------------------------------------------------------------------


@pytest.mark.parametrize(
    "text",
    [
        "key: [unclosed\n",
        "- a\n- b\n",
        "bc-1-mcq-a-q01: 5\n",
        "bc-1-mcq-a-q01: not-a-hash\n",
        "bc-1-mcq-a-q01: " + "A" * 64 + "\n",
        "5: " + "a" * 64 + "\n",
        "a: " + "a" * 64 + "\na: " + "b" * 64 + "\n",
    ],
    ids=[
        "bad-yaml",
        "list",
        "integer-hash",
        "not-hex",
        "uppercase-hex",
        "integer-key",
        "repeated-key",
    ],
)
def test_unusable_hashes_file_exits_two_with_a_message(
    text: str,
    base: dict[str, Any],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    root = tmp_path / "bc"
    root.mkdir()
    for name in ("strands.yaml", "profile.yaml", "bc-1.yaml"):
        (root / name).write_bytes((BC / name).read_bytes())
    ledger = tmp_path / "checks.yaml"
    ledger.write_text(yaml.safe_dump(base, sort_keys=False), encoding="utf-8")
    hashes = tmp_path / "hashes.yaml"
    hashes.write_text(text, encoding="utf-8")
    capsys.readouterr()
    code = blueprint_main(
        ["bc", "ledger", str(ledger), "--root", str(root), "--hashes", str(hashes)]
    )
    captured = capsys.readouterr()
    assert code == 2
    assert "--hashes" in captured.err and "Traceback" not in captured.err


def test_hashes_file_with_invalid_utf8_exits_two(
    base: dict[str, Any], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = tmp_path / "bc"
    root.mkdir()
    for name in ("strands.yaml", "profile.yaml", "bc-1.yaml"):
        (root / name).write_bytes((BC / name).read_bytes())
    ledger = tmp_path / "checks.yaml"
    ledger.write_text(yaml.safe_dump(base, sort_keys=False), encoding="utf-8")
    hashes = tmp_path / "hashes.yaml"
    hashes.write_bytes(b"\xff\xfe\x00")
    capsys.readouterr()
    assert (
        blueprint_main(["bc", "ledger", str(ledger), "--root", str(root), "--hashes", str(hashes)])
        == 2
    )


# -- round 2: exact-number keys, precision, blank methods, hash anchoring ----------------------

EXACT = "bc-1-mcq-b-q03"  # an active exact-number slot (question 32 of the form)


def exact_ledger(
    base: dict[str, Any], reference: str, key_value: str, agreement: str = "3e-12"
) -> dict[str, Any]:
    """The base ledger plus a checked row for the active exact-number slot."""
    from bc_ledger_base import SOLVER_B, SOLVER_C, machine, screens, sha, solve

    item_hash = sha(f"item-{EXACT}")
    row = {
        "item": EXACT,
        "response_format": "choice-4",
        "item_hash": item_hash,
        "author": dict(base["rows"][0]["author"]),
        "key": "D",
        "key_value": key_value,
        "solves": [
            solve(SOLVER_B, "D", item_hash, seconds=200),
            solve(SOLVER_C, "D", item_hash, seconds=210),
        ],
        "machine": {**machine("numeric", active=True), "reference": reference},
        "screens": screens(),
        "status": "agree",
        "adjudication": None,
    }
    row["machine"]["agreement"] = agreement
    return apply_edits(
        base,
        [
            {"op": "set", "path": f"inventory[id={EXACT}].state", "value": "checked"},
            {"op": "set", "path": f"rows[{len(base['rows'])}]", "value": row},
        ],
    )


def exact_rules(
    data: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> list[tuple[str, str]]:
    found = judge(data, form, strands, blueprint_sha, current_hashes(data))
    return [(v.rule, v.where) for v in found]


@pytest.mark.parametrize(
    ("reference", "key_value"),
    [
        ("2.000000000", "2"),
        ("2", "2"),
        ("0", "0"),
        ("0.0000000000", "0"),
        ("-0.0", "0"),
        ("0.3333333333333", "1/3"),
        ("-12.5000000000", "-12.5"),
    ],
)
def test_exact_number_key_equal_to_its_reference_passes(
    reference: str,
    key_value: str,
    base: dict[str, Any],
    form: bp.Form,
    strands: bp.Strands,
    blueprint_sha: str,
) -> None:
    data = exact_ledger(base, reference, key_value)
    assert exact_rules(data, form, strands, blueprint_sha) == []


@pytest.mark.parametrize(
    ("reference", "key_value"),
    [
        ("2.000000000", "77"),
        ("0.0000000000", "1"),
        ("2.000000000", "2.001"),
        ("2.000000000", "fixture option"),
        ("2.000000000", ""),
    ],
)
def test_exact_number_key_that_differs_from_its_reference_fails(
    reference: str,
    key_value: str,
    base: dict[str, Any],
    form: bp.Form,
    strands: bp.Strands,
    blueprint_sha: str,
) -> None:
    data = exact_ledger(base, reference, key_value)
    assert exact_rules(data, form, strands, blueprint_sha) == [
        ("ledger exact key", f"bc-1 {EXACT}")
    ]


def test_significant_digits_stay_required_for_decimal_3(
    base: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    for reference in ("0.0000000000", "0", "2.61"):
        edits = [
            {"op": "set", "path": f"{HARD}.machine.reference", "value": reference},
            {"op": "set", "path": f"{HARD}.machine.rounded", "value": "0.000"},
            {"op": "set", "path": f"{HARD}.machine.truncated", "value": "0.000"},
            {"op": "set", "path": f"{HARD}.key_value", "value": "0.000"},
        ]
        data = apply_edits(base, edits)
        rules = {v.rule for v in judge(data, form, strands, blueprint_sha, current_hashes(data))}
        assert "ledger reference" in rules, reference  # too few significant digits


def test_agreement_limit_keeps_every_digit_of_the_reference() -> None:
    from decimal import Decimal

    reference = Decimal("1.2372000000000000000000000000001")
    assert led.agreement_limit(reference) == Decimal("1.2372000000000000000000000000001e-9")
    assert led.agreement_limit(Decimal("0.5")) == Decimal("1e-9")


def test_agreement_equal_to_a_long_reference_limit_passes(
    base: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    edits = [
        {
            "op": "set",
            "path": f"{HARD}.machine.reference",
            "value": "1.2372000000000000000000000000001",
        },
        {
            "op": "set",
            "path": f"{HARD}.machine.agreement",
            "value": "1.2372000000000000000000000000001e-9",
        },
        {"op": "set", "path": f"{HARD}.machine.rounded", "value": "1.237"},
        {"op": "set", "path": f"{HARD}.machine.truncated", "value": "1.237"},
        {"op": "set", "path": f"{HARD}.key_value", "value": "1.237"},
    ]
    data = apply_edits(base, edits)
    assert judge(data, form, strands, blueprint_sha, current_hashes(data)) == []
    edits[1]["value"] = "1.2372000000000000000000000000002e-9"
    data = apply_edits(base, edits)
    found = judge(data, form, strands, blueprint_sha, current_hashes(data))
    assert [(v.rule, v.where) for v in found] == [("ledger reference", "bc-1 bc-1-mcq-b-q07")]


def test_margin_distance_is_computed_at_high_precision() -> None:
    from decimal import Decimal

    just_under = Decimal("2.61804999999999999999999999999")
    assert led.margin_distance(just_under) < Decimal("0.05")
    assert led.margin_distance(Decimal("2.61805")) == Decimal("0.05")


def test_a_sha256_with_a_trailing_newline_is_not_a_hash(
    base: dict[str, Any], tmp_path: Path
) -> None:
    good = base["rows"][0]["item_hash"]
    changed = apply_edits(base, [{"op": "set", "path": f"{EASY}.item_hash", "value": good + "\n"}])
    assert schema_violations(Path("checks.yaml"), "bc-checks", changed)
    assert not schema_violations(Path("checks.yaml"), "bc-checks", base)
    path = tmp_path / "hashes.yaml"
    path.write_text(f"bc-1-mcq-a-q01: |\n  {'a' * 64}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="64 lowercase hex"):
        led.load_hashes(path)
    path.write_text(f"bc-1-mcq-a-q01: {'a' * 64}\n", encoding="utf-8")
    assert led.load_hashes(path) == {"bc-1-mcq-a-q01": "a" * 64}


def test_a_yaml_construction_error_in_a_ledger_or_hashes_file_is_a_diagnostic(
    base: dict[str, Any],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    root = tmp_path / "bc"
    root.mkdir()
    for name in ("strands.yaml", "profile.yaml", "bc-1.yaml"):
        (root / name).write_bytes((BC / name).read_bytes())
    bad = tmp_path / "bad.yaml"
    bad.write_text("a: !!int abc\n", encoding="utf-8")
    good = tmp_path / "checks.yaml"
    good.write_text(yaml.safe_dump(base, sort_keys=False), encoding="utf-8")
    capsys.readouterr()
    assert blueprint_main(["bc", "ledger", str(bad), "--root", str(root)]) == 1
    err = capsys.readouterr().err
    assert "YAML error" in err and "Traceback" not in err
    code = blueprint_main(["bc", "ledger", str(good), "--root", str(root), "--hashes", str(bad)])
    err = capsys.readouterr().err
    assert code == 2 and "--hashes" in err and "Traceback" not in err


# -- drafted rows: author-side evidence before any blind solve (issue #355) ---------------------


def with_state(base: dict[str, Any], item: str, state: str, solves: list[Any]) -> dict[str, Any]:
    import copy

    data = copy.deepcopy(base)
    next(e for e in data["inventory"] if e["id"] == item)["state"] = state
    next(r for r in data["rows"] if r["item"] == item)["solves"] = solves
    return data


def rules_of(found: list[Any]) -> set[str]:
    return {v.rule for v in found}


def test_a_drafted_row_may_have_no_solve_yet(
    base: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    from bc_ledger_base import EASY_MCQ

    data = with_state(base, EASY_MCQ, "drafted", [])
    assert judge(data, form, strands, blueprint_sha, current_hashes(data)) == []


@pytest.mark.parametrize("state", ["checked", "accepted"])
def test_a_checked_row_still_needs_its_solve(
    state: str, base: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    from bc_ledger_base import EASY_MCQ

    data = with_state(base, EASY_MCQ, state, [])
    found = judge(data, form, strands, blueprint_sha, current_hashes(data))
    assert "ledger solve count" in rules_of(found)


def test_a_drafted_row_keeps_every_other_rule(
    base: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    """Drafted only excuses the missing solve: a stale machine record or a wrong key still fails."""
    import copy

    from bc_ledger_base import EASY_MCQ

    data = with_state(base, EASY_MCQ, "drafted", [])
    broken = copy.deepcopy(data)
    row = next(r for r in broken["rows"] if r["item"] == EASY_MCQ)
    row["machine"]["result"] = "fail"
    row["key"] = "D" if row["key"] != "D" else "C"
    found = judge(broken, form, strands, blueprint_sha, current_hashes(broken))
    assert {"ledger machine", "ledger key"} <= rules_of(found)


def test_a_drafted_row_with_a_solve_is_judged_as_a_checked_row(
    base: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    import copy

    from bc_ledger_base import EASY_MCQ, SOLVER_B, solve

    data = with_state(base, EASY_MCQ, "drafted", [])
    row = next(r for r in data["rows"] if r["item"] == EASY_MCQ)
    wrong = "D" if row["key"] != "D" else "C"
    broken = copy.deepcopy(data)
    next(r for r in broken["rows"] if r["item"] == EASY_MCQ)["solves"] = [
        solve(SOLVER_B, wrong, row["item_hash"], agrees=False)
    ]
    found = judge(broken, form, strands, blueprint_sha, current_hashes(broken))
    assert "ledger solve" in rules_of(found)


# -- decision log #336 (2026-12-21): the exemption is the solve count, nothing else ------


def drafted_copy(base: dict[str, Any], item: str, **row_edit: Any) -> dict[str, Any]:
    import copy

    data = with_state(base, item, "drafted", [])
    next(r for r in data["rows"] if r["item"] == item).update(copy.deepcopy(row_edit))
    return data


def test_a_disputed_drafted_row_fails(
    base: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    from bc_ledger_base import EASY_MCQ

    data = drafted_copy(base, EASY_MCQ, status="disputed")
    found = judge(data, form, strands, blueprint_sha, current_hashes(data))
    assert any(v.rule == "ledger solve" and "disputed" in v.measured for v in found)


def test_an_adjudicated_drafted_row_without_a_record_fails(
    base: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    from bc_ledger_base import EASY_MCQ

    data = drafted_copy(base, EASY_MCQ, status="adjudicated", adjudication=None)
    found = judge(data, form, strands, blueprint_sha, current_hashes(data))
    assert any(v.rule == "ledger solve" and "adjudicated" in v.measured for v in found)


def test_a_drafted_row_with_a_stale_hash_fails(
    base: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    from bc_ledger_base import EASY_MCQ

    data = with_state(base, EASY_MCQ, "drafted", [])
    stale = {**current_hashes(data), EASY_MCQ: "0" * 64}
    assert "ledger item hash" in rules_of(judge(data, form, strands, blueprint_sha, stale))


def test_a_drafted_hard_row_with_one_solve_is_still_counted(
    base: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    """Zero solves are exempt; one solve on a hard slot is not zero, so the count rule applies."""
    from bc_ledger_base import HARD_MCQ, SOLVER_B, solve

    data = with_state(base, HARD_MCQ, "drafted", [])
    row = next(r for r in data["rows"] if r["item"] == HARD_MCQ)
    row["solves"] = [solve(SOLVER_B, row["key"], row["item_hash"])]
    found = judge(data, form, strands, blueprint_sha, current_hashes(data))
    assert "ledger solve count" in rules_of(found)


def test_the_completion_gate_rejects_drafted_and_planned_entries(
    base: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    from bc_ledger_base import EASY_MCQ

    data = with_state(base, EASY_MCQ, "drafted", [])
    plain = led.check_ledger(data, form, strands, blueprint_sha, current_hashes(data))
    assert "ledger complete" not in rules_of(plain)
    gated = led.check_ledger(data, form, strands, blueprint_sha, current_hashes(data), True)
    complete = [v for v in gated if v.rule == "ledger complete"]
    assert any(v.where.endswith(f"{EASY_MCQ} row") for v in complete)
    assert any("inventory state drafted" in v.measured for v in complete)


def test_the_completion_gate_passes_a_ledger_with_no_open_slot(
    base: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    import copy

    data = copy.deepcopy(base)
    for entry in data["inventory"]:
        entry["state"] = "accepted"
    gated = led.check_ledger(data, form, strands, blueprint_sha, None, True)
    assert "ledger complete" not in rules_of(gated)


def test_the_complete_flag_gates_the_committed_pilot_ledger(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """bc-1 is complete since the third whole-form re-solve of #357, so the committed ledger
    passes `--complete`; the same ledger with one slot back in `drafted` still fails it."""
    source = Path("reviews/calculus-bc/bc-1")
    fixture = tmp_path / "reviews/calculus-bc/bc-1"
    shutil.copytree(source, fixture)
    ledger = fixture / "checks.yaml"
    assert blueprint_main(["bc", "ledger", str(ledger)]) == 0
    assert blueprint_main(["bc", "ledger", str(ledger), "--complete"]) == 0
    capsys.readouterr()
    data = load_yaml(ledger)
    slot = data["inventory"][0]
    slot["state"] = "drafted"
    ledger.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8")
    assert blueprint_main(["bc", "ledger", str(ledger)]) == 0
    capsys.readouterr()
    assert blueprint_main(["bc", "ledger", str(ledger), "--complete"]) == 1
    err = capsys.readouterr().err
    assert (
        f"bc-1 {slot['id']}: ledger complete: measured inventory state drafted, "
        "limit checked or accepted; a form is complete only when no slot is planned or drafted"
    ) in err


# -- the keyed option of an exact-number row is compared with the exact reference ---------------


@pytest.mark.parametrize(
    ("item", "reference"), [("bc-1-mcq-a-q05", "3"), ("bc-1-mcq-a-q23", "2.2")]
)
def test_an_exact_row_is_held_to_its_key_value(
    item: str,
    reference: str,
    form: bp.Form,
    strands: bp.Strands,
    blueprint_sha: str,
) -> None:
    """Opus and Fable: the comparison ran for `kind: numeric` only, so a q05 row whose
    `key_value` was `4` or `5` and whose reference was `3` passed."""
    import copy

    committed = load_yaml(Path("reviews/calculus-bc/bc-1/checks.yaml"))
    assert "ledger exact key" not in rules_of(
        led.check_ledger(committed, form, strands, blueprint_sha, None)
    )
    for wrong in ("4", "5", "3.5"):
        data = copy.deepcopy(committed)
        row = next(r for r in data["rows"] if r["item"] == item)
        assert row["machine"]["kind"] == "exact" and row["machine"]["reference"] == reference
        row["key_value"] = wrong
        found = led.check_ledger(data, form, strands, blueprint_sha, None)
        assert "ledger exact key" in rules_of(found), wrong
    data = copy.deepcopy(committed)
    del next(r for r in data["rows"] if r["item"] == item)["key_value"]
    assert "ledger exact key" in rules_of(
        led.check_ledger(data, form, strands, blueprint_sha, None)
    )


def test_an_exact_number_row_needs_a_numeric_reference(
    form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    import copy

    data = copy.deepcopy(load_yaml(Path("reviews/calculus-bc/bc-1/checks.yaml")))
    row = next(r for r in data["rows"] if r["item"] == "bc-1-mcq-a-q05")
    row["machine"]["reference"] = "C"
    found = led.check_ledger(data, form, strands, blueprint_sha, None)
    assert "ledger reference" in rules_of(found)


@pytest.mark.parametrize(
    ("claim", "passing", "failing"),
    [
        ({"kind": "sign", "sign": "positive"}, "0.01", "0.0000000001"),
        ({"kind": "sign", "sign": "negative"}, "-0.01", "0.01"),
        ({"kind": "sign", "sign": "zero"}, "0.000000001", "0.0000000011"),
        ({"kind": "order", "lower": "1", "upper": "3"}, "2", "2.1"),
        ({"kind": "threshold", "direction": "above", "value": "2"}, "2.1", "2.000000001"),
        ({"kind": "threshold", "direction": "below", "value": "2"}, "1.9", "2"),
        ({"kind": "interval", "lower": "1", "upper": "2"}, "2.000000001", "2.000000003"),
    ],
)
def test_numeric_statement_claim(claim: dict[str, str], passing: str, failing: str) -> None:
    from bc_ledger_base import machine

    plan = {"answer_form": "statement", "check": "numeric", "calculator": {"class": "active"}}
    row = {"machine": {**machine("numeric", active=True), "claim": claim}}
    row["machine"]["reference"] = passing
    assert led._machine_rules("fixture", row, plan, None) == []
    row["machine"]["reference"] = failing
    assert [v.rule for v in led._machine_rules("fixture", row, plan, None)] == ["ledger claim"]
    del row["machine"]["claim"]
    assert [v.rule for v in led._machine_rules("fixture", row, plan, None)] == ["ledger claim"]


def test_line_independence_counts_versions_and_validates_identity(
    base: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    target = f"{HARD}.solves[1].solver"
    for model, family, rules in (
        ("gpt-7.1-astra", "openai", {"ledger solve count"}),
        ("claude-sonnet-6-1", "claude", {"ledger solve count", "ledger family"}),
        ("gpt-7.1-mystery", "openai", {"ledger solve count", "ledger family"}),
        ("claude-fable-5-2", "openai", {"ledger solve count", "ledger family"}),
    ):
        changed = apply_edits(
            base, [{"op": "set", "path": target, "value": {"model": model, "family": family}}]
        )
        assert {
            v.rule for v in judge(changed, form, strands, blueprint_sha, current_hashes(base))
        } == rules
