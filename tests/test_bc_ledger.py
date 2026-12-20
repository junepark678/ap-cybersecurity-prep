"""The Calculus BC check ledger: a valid base, every ledger fixture, and the command."""

from __future__ import annotations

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
        "solver": {"model": f"fixture-{family}", "family": family},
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
    return {
        "id": "bc-1-A001",
        "outcome": outcome,
        "by": ["fixture-adjudicator"],
        "date": "2026-12-21",
        "rationale": "fixture",
        "supersedes_hash": supersedes,
    }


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
                "value": _solve("fixture-b", "A", False, item_hash),
            },
            {
                "op": "set",
                "path": f"{HARD}.solves[1]",
                "value": _solve("fixture-c", key, True, item_hash),
            },
            {
                "op": "set",
                "path": f"{HARD}.solves[2]",
                "value": _solve("fixture-d", key, True, item_hash),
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
def test_valid_revised_record_passes(
    outcome: str, base: dict[str, Any], form: bp.Form, strands: bp.Strands, blueprint_sha: str
) -> None:
    key = base["rows"][1]["key"]
    changed = apply_edits(
        base,
        [
            {"op": "set", "path": f"{HARD}.item_hash", "value": NEW},
            {
                "op": "set",
                "path": f"{HARD}.solves[0]",
                "value": _solve("fixture-b", key, True, NEW),
            },
            {
                "op": "set",
                "path": f"{HARD}.solves[1]",
                "value": _solve("fixture-c", key, True, NEW),
            },
            {"op": "set", "path": f"{HARD}.status", "value": "adjudicated"},
            {"op": "set", "path": f"{HARD}.adjudication", "value": _adjudication(outcome, OLD)},
        ],
    )
    assert judge(changed, form, strands, blueprint_sha, current_hashes(changed)) == []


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
