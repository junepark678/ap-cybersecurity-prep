"""The machine checks of the eight bc-1 pilot items, and their agreement with the ledger.

`tests/bc_machine_bc1.py` recomputes every key by two distinct methods. These tests run it, hold the
records it returns equal to the committed ledger rows, and run the numerical helpers against values
known in closed form, so a helper that drifts cannot make two methods agree on a wrong number.
"""

from __future__ import annotations

import copy
import math
import os
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import bc_hand_mutations as hand
import bc_machine_bc1 as machine
import bc_machine_lib as lib
import bc_mutations as mutations
import pytest
import yaml
from apcy import bc_items
from apcy.yamlio import load_yaml

LEDGER = Path("reviews/calculus-bc/bc-1/checks.yaml")
ITEMS = Path("items/calculus-bc")


@pytest.fixture(scope="module")
def recomputed() -> dict[str, dict]:
    return machine.records()


def assert_registry_coverage(registries: dict[str, dict[str, Any]]) -> None:
    """The registries are disjoint and together are exactly the drafted item records and the rows
    of the ledger (nothing drafted without a check, no check without an item or a row)."""
    ids = [item for registry in registries.values() for item in registry]
    assert len(ids) == len(set(ids)), "an item is registered twice"
    # The free-response questions are checked part by part in tests/bc_machine_frq.py.
    records = {path.stem for path in (ITEMS / "bc-1").glob("*.yaml") if "-frq-" not in path.stem}
    rows = {row["item"] for row in load_yaml(LEDGER)["rows"] if "part" not in row}
    assert set(ids) == records == rows, "registries must cover each drafted item once"


def test_the_check_registries_are_disjoint_and_cover_every_drafted_item() -> None:
    registries = machine.registries()
    assert "pilot" in registries and len(registries) >= 3
    assert_registry_coverage(registries)
    assert machine.fold_in_batches() == machine.CHECKS
    # a guard finds a check by its function name, so no two batches may share one
    for item, check in machine.CHECKS.items():
        assert getattr(machine, check.__name__) is check, item


@pytest.mark.parametrize("missing_from", ["pilot", "bc_machine_bc1_e", "bc_machine_bc1_n"])
def test_a_check_missing_from_any_registry_fails_the_coverage(missing_from: str) -> None:
    registries = machine.registries()
    gone = next(iter(registries[missing_from]))
    registries[missing_from] = {k: v for k, v in registries[missing_from].items() if k != gone}
    with pytest.raises(AssertionError, match="cover each drafted item once"):
        assert_registry_coverage(registries)
    registries[missing_from][gone] = machine.CHECKS[gone]
    registries["pilot" if missing_from != "pilot" else "bc_machine_bc1_n"][gone] = machine.CHECKS[
        gone
    ]
    with pytest.raises(AssertionError, match="registered twice"):
        assert_registry_coverage(registries)


@pytest.mark.parametrize("batch", ["bc_machine_bc1_e", "bc_machine_bc1_n"])
@pytest.mark.parametrize("batch_first", [True, False])
def test_the_registries_do_not_depend_on_the_import_order(batch: str, batch_first: bool) -> None:
    """Importing a batch module before the pilot module (or after) registers every check."""
    order = [batch, "bc_machine_bc1"] if batch_first else ["bc_machine_bc1", batch]
    code = (
        f"import {order[0]}, {order[1]}, bc_machine_bc1 as m\n"
        "print(len(m.CHECKS), len(m.registries()))\n"
    )
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(["tools", "tests"])}
    done = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, env=env, check=False
    )
    assert done.returncode == 0, done.stderr
    expected = f"{len(machine.CHECKS)} {len(machine.registries())}"
    assert done.stdout.strip() == expected


def test_the_ledger_rows_are_the_recomputed_records(recomputed: dict[str, dict]) -> None:
    rows = {row["item"]: row for row in load_yaml(LEDGER)["rows"] if "part" not in row}
    assert sorted(rows) == sorted(recomputed)
    for item, record in recomputed.items():
        assert rows[item]["machine"] == record, item


def test_the_recorded_kind_follows_the_slot_check(recomputed: dict[str, dict]) -> None:
    items, _ = bc_items.load_form_items(ITEMS, "bc-1")
    for item, record in recomputed.items():
        check = items[item]["slot"]["check"]
        assert record["kind"] == ("none" if check == "editorial" else check), item
        assert record["result"] == ("n/a" if check == "editorial" else "pass"), item
        active = items[item]["slot"]["calculator"]["class"] == "active"
        assert record["calc_path"] == ("pending" if active else "n/a"), item


def test_each_record_names_two_distinct_methods_unless_editorial(
    recomputed: dict[str, dict],
) -> None:
    for item, record in recomputed.items():
        if record["kind"] == "none":
            assert record["methods"] == [], item
        else:
            assert len(set(record["methods"])) == 2, item
            assert all(len(name) <= 60 for name in record["methods"])


def test_the_numeric_records_carry_their_rounding(recomputed: dict[str, dict]) -> None:
    nine = recomputed["bc-1-mcq-b-q09"]
    eleven = recomputed["bc-1-mcq-b-q11"]
    assert (nine["rounded"], nine["truncated"]) == ("232.802", "232.802")
    assert (eleven["rounded"], eleven["truncated"]) == ("26.263", "26.262")
    assert nine["margin_ok"] is eleven["margin_ok"] is True
    for record in (nine, eleven):
        assert len(record["reference"].replace(".", "").lstrip("-0")) >= 10
        assert float(record["agreement"]) <= 1e-9


def test_a_wrong_key_makes_the_check_fail(monkeypatch: pytest.MonkeyPatch) -> None:
    original = machine.load

    def wrong(item: str) -> dict:
        data = original(item)
        if item == "bc-1-mcq-a-q23":
            data["options"] = {**data["options"], "A": "\\(8\\)", "B": "\\(7\\)"}
        return data

    monkeypatch.setattr(machine, "load", wrong)
    with pytest.raises(machine.CheckFailure):
        machine.check_q23()


def test_a_figure_that_disagrees_with_the_options_makes_the_slope_check_fail(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = machine.load

    def wrong(item: str) -> dict:
        data = original(item)
        if item == "bc-1-mcq-a-q07":
            data["options"] = {**data["options"], "B": "\\(\\frac{dy}{dx} = x(y + 1)\\)"}
        return data

    monkeypatch.setattr(machine, "load", wrong)
    with pytest.raises(machine.CheckFailure):
        machine.check_q07()


# -- decision D3: the checks read the record's params and the stem and figure they came from ------


def mutate(monkeypatch: pytest.MonkeyPatch, item_id: str, change: Callable[[dict], None]) -> None:
    """Make `machine.load` return the item with `change` applied to a copy of its record."""
    original = machine.load

    def mutated(item: str) -> dict:
        data = copy.deepcopy(original(item))
        if item == item_id:
            change(data)
        return data

    monkeypatch.setattr(machine, "load", mutated)


def test_a_stem_coefficient_changed_alone_fails_the_machine_check(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """q18: the stem's 2x + 1 becomes 8x + 1 and nothing else changes. Not the hash pin: the check
    itself, which rebuilds the series from the params and finds a stem number that is no param."""

    def change(data: dict) -> None:
        text = data["stem"][0]["text"]
        assert "(2x + 1)^n" in text
        data["stem"][0]["text"] = text.replace("(2x + 1)^n", "(8x + 1)^n")

    mutate(monkeypatch, "bc-1-mcq-a-q18", change)
    with pytest.raises(machine.CheckFailure, match="8 is written in the stem and is no param"):
        machine.check_q18()


def test_a_param_changed_alone_fails_the_machine_check(monkeypatch: pytest.MonkeyPatch) -> None:
    mutate(monkeypatch, "bc-1-mcq-a-q18", lambda data: data["params"].update(coefficient=8))
    with pytest.raises(machine.CheckFailure, match="no param|written in neither"):
        machine.check_q18()


def test_a_stem_and_param_changed_together_fail_on_the_options(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The stem and the params agree on 8x + 1, so the numbers are consistent; the recomputed
    interval has end points that the options do not show."""

    def change(data: dict) -> None:
        data["params"]["coefficient"] = 8
        data["stem"][0]["text"] = data["stem"][0]["text"].replace("(2x + 1)^n", "(8x + 1)^n")

    mutate(monkeypatch, "bc-1-mcq-a-q18", change)
    with pytest.raises(machine.CheckFailure):
        machine.check_q18()


def test_a_figure_function_that_differs_from_the_params_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = machine.spec_of

    def other(item: dict) -> dict:
        spec = copy.deepcopy(original(item))
        if item["id"] == "bc-1-mcq-a-q05":
            spec["curves"][0]["expr"] = "-x*(x-3)*(x-5)^2/12"
        return spec

    monkeypatch.setattr(machine, "spec_of", other)
    with pytest.raises(machine.CheckFailure):
        machine.check_q05()


@pytest.fixture
def workdir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A copy of the pilot records the checks read (`machine.ITEMS`), so a mutated figure spec is
    written without touching the repository."""
    work = tmp_path / "bc-1"
    shutil.copytree(machine.ITEMS, work)
    monkeypatch.setattr(machine, "ITEMS", work)
    return work


@pytest.mark.parametrize("item_id", sorted(machine.CHECKS))
def test_every_mutation_of_a_number_or_a_role_fails_the_machine_check(
    item_id: str, workdir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The generic D3 guard (second round, J1 and J2): each number of the stem, the options and the
    figure's mathematics is replaced by a number that is no param and by every other param's value,
    and every pair of params with different values is swapped. Every mutant must fail the check
    itself, not only the hash pin. A mutant that passes is a number the item does not bind."""
    item = machine.load(item_id)
    spec_path = workdir / item["figure"]["spec"] if "figure" in item else None
    spec = yaml.safe_load(spec_path.read_text(encoding="utf-8")) if spec_path else None
    current: dict[str, Any] = {}
    monkeypatch.setattr(machine, "load", lambda name: copy.deepcopy(current[name]))
    escaped, crashed, count = [], [], 0
    for label, changed, changed_spec in mutations.mutants(item, spec, options=True):
        count += 1
        current[item_id] = changed
        if spec_path is not None:
            spec_path.write_text(yaml.safe_dump(changed_spec, sort_keys=False), encoding="utf-8")
        try:
            getattr(machine, machine.CHECKS[item_id].__name__)()
        except machine.CheckFailure:
            continue
        except Exception as error:  # noqa: BLE001 - a crash is reported, never counted as caught
            crashed.append(f"{label}: {type(error).__name__}: {error}")
            continue
        escaped.append(label)
    assert count >= 1
    assert crashed == [] and escaped == [], (escaped[:12], crashed[:5])


def test_j1_a_changed_level_in_the_stem_fails_the_b_q04_check(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """J1: `f(x) = 0` became `f(x) = 5`, a number the table already holds, and the old check
    passed. The level is the param `level`, the stem must write `f(x) = 0` whole, and the sign
    changes are those of f(x) minus the level."""
    assert machine.load("bc-1-mcq-b-q04")["params"]["level"] == 0

    def stem_only(data: dict) -> None:
        data["stem"][0]["text"] = data["stem"][0]["text"].replace("f(x) = 0", "f(x) = 5")

    mutate(monkeypatch, "bc-1-mcq-b-q04", stem_only)
    with pytest.raises(machine.CheckFailure, match="binding"):
        machine.check_b_q04()


def test_j1_a_consistent_level_of_5_changes_the_count_and_fails_the_options(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def both(data: dict) -> None:
        stem_only = data["stem"][0]["text"].replace("f(x) = 0", "f(x) = 5")
        data["stem"][0]["text"] = stem_only
        data["params"]["level"] = 5

    mutate(monkeypatch, "bc-1-mcq-b-q04", both)
    with pytest.raises(machine.CheckFailure):
        machine.check_b_q04()


def test_j2_a_region_start_changed_with_the_svg_regenerated_fails_the_b_q09_check(
    workdir: Path,
) -> None:
    """J2, mutation 1: `region.from` 0 -> 1 with the SVG re-rendered (the volume becomes 90.095).
    The figure no longer says what the integral below integrates."""
    from apcy import bc_figures

    spec_path = workdir / "figures/bc-1-mcq-b-q09.fig.yaml"
    spec = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
    spec["region"]["from"] = 1
    spec_path.write_text(yaml.safe_dump(spec, sort_keys=False), encoding="utf-8")
    (workdir / "figures/bc-1-mcq-b-q09.svg").write_text(
        bc_figures.render(bc_figures.load_spec(spec_path)), encoding="utf-8"
    )
    with pytest.raises(machine.CheckFailure, match="region"):
        machine.check_b_q09()


def test_j2_an_axis_written_as_a_longer_formula_fails_the_b_q09_check(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """J2, mutation 2: `y = -2` -> `y = -2 - 2` in the stem (the volume becomes 319.439). The
    binding matches the whole formula, not a substring."""

    def change(data: dict) -> None:
        text = data["stem"][0]["text"]
        assert "y = -2" in text
        data["stem"][0]["text"] = text.replace("y = -2", "y = -2 - 2")

    mutate(monkeypatch, "bc-1-mcq-b-q09", change)
    with pytest.raises(machine.CheckFailure, match="binding"):
        machine.check_b_q09()


def test_q07_fails_when_the_figure_field_is_not_the_param(monkeypatch: pytest.MonkeyPatch) -> None:
    original = machine.spec_of

    def other(item: dict) -> dict:
        spec = copy.deepcopy(original(item))
        spec["field"]["expr"] = "x*(y-3)"
        return spec

    monkeypatch.setattr(machine, "spec_of", other)
    with pytest.raises(machine.CheckFailure):
        machine.check_q07()


def test_the_calculator_path_is_rebuilt_from_the_params(monkeypatch: pytest.MonkeyPatch) -> None:
    """b-q11: a typed integrand with another amplitude is not the one the params give."""

    def change(data: dict) -> None:
        data["calculator_path"][1]["expr"] = "(2+4*cos(x))^2"

    mutate(monkeypatch, "bc-1-mcq-b-q11", change)
    with pytest.raises(machine.CheckFailure, match="calculator path"):
        machine.check_b_q11()


def test_the_script_prints_the_ledger_records(capsys: pytest.CaptureFixture[str]) -> None:
    assert machine.main() == 0
    out = capsys.readouterr().out
    assert "bc-1-mcq-b-q09:" in out and "232.802" in out


# -- the numerical helpers against closed forms ----------------------------------------------------


def test_the_two_integrators_agree_with_closed_forms() -> None:
    for rule in (lib.gauss_kronrod, lib.romberg):
        assert rule(math.sin, 0.0, math.pi) == pytest.approx(2.0, abs=1e-12)
        assert rule(math.exp, 0.0, 1.0) == pytest.approx(math.e - 1, abs=1e-12)
        assert rule(lambda x: x**3, -1.0, 2.0) == pytest.approx(15 / 4, abs=1e-12)
        assert rule(lambda x: 1 / (1 + x * x), 0.0, 1.0) == pytest.approx(math.pi / 4, abs=1e-12)


def test_the_root_finders_agree() -> None:
    def f(x: float) -> float:
        return x * x - 2

    assert lib.bisect(f, 0.0, 2.0) == pytest.approx(math.sqrt(2), abs=1e-14)
    assert lib.newton(f, lambda x: 2 * x, 1.0) == pytest.approx(math.sqrt(2), abs=1e-14)
    with pytest.raises(ValueError):
        lib.bisect(f, 2.0, 3.0)


def test_the_richardson_derivative() -> None:
    assert lib.derivative(math.sin, 1.0) == pytest.approx(math.cos(1.0), abs=1e-9)


def test_rounding_helpers() -> None:
    assert lib.rounded_text(2.6185) == "2.619"  # half away from zero
    assert lib.rounded_text(-2.6185) == "-2.619"
    assert lib.truncated_text(2.6189) == "2.618"
    assert lib.truncated_text(-2.6189) == "-2.618"
    assert lib.rounds_stably(26.26265778819) is True
    assert lib.rounds_stably(2.6185) is False  # 1000 x value is a multiple of 0.5
    assert lib.agreement_text(0.0) == "0"
    assert lib.relative_gap(200.0, 200.0000001) == pytest.approx(5e-10, rel=1e-3)


def test_the_premature_rounding_rule_rejects_a_value_near_a_distractor() -> None:
    assert machine.premature_rounding_ok(10.0, [20.0, 3.0], 10.1)
    assert not machine.premature_rounding_ok(10.0, [11.0, 3.0], 10.8)


# -- hand-made mutations (second review of #355): the boundary of what is checked mechanically -----


def run_hand_case(case: Any, workdir: Path) -> tuple[bool, bool]:
    """Apply a hand-made case to the copy of the pilot in `workdir`; return (the gate refused it,
    the machine check refused it). A figure that cannot be drawn is refused by both."""
    from apcy import bc_blueprint as bp
    from apcy import bc_figures

    key = next(k for k in machine.CHECKS if k.endswith(f"q{case.question}"))
    item = machine.load(key)
    spec_path = workdir / item["figure"]["spec"] if "figure" in item else None
    spec = yaml.safe_load(spec_path.read_text(encoding="utf-8")) if spec_path else None
    for edit in case.edits:
        edit(item, spec)
    (workdir / f"{key}.yaml").write_text(
        yaml.safe_dump(item, sort_keys=False, allow_unicode=True, width=2000), encoding="utf-8"
    )
    if spec_path is not None:
        spec_path.write_text(
            yaml.safe_dump(spec, sort_keys=False, allow_unicode=True, width=2000), encoding="utf-8"
        )
        try:
            bc_figures.render_file(spec_path, workdir / item["figure"]["svg"])
        except bc_figures.FigureError:
            return True, True
    form, _ = bp.load_form(Path("blueprints/calculus-bc/bc-1.yaml"))
    loaded, problems = bc_items.load_form_items(workdir.parent, "bc-1")
    gate = bool(problems) or bool(bc_items.check_form(form, loaded, workdir))
    try:
        machine.CHECKS[key]()
    except machine.CheckFailure:
        return gate, True
    return gate, False


@pytest.mark.parametrize("case", hand.cases(), ids=lambda c: f"q{c.question} {c.label}")
def test_a_hand_made_mutation_is_refused_where_the_boundary_says(case: Any, workdir: Path) -> None:
    gate, refused = run_hand_case(case, workdir)
    if case.gate == "blind":
        # The wording no mechanical check reads: this is the boundary, written down in
        # docs/contracts.md. The independent blind solve and the editorial check catch it.
        assert not gate and not refused
    elif case.gate == "validator":
        assert gate, "`bc items check` accepts it"
    else:
        assert refused, "the machine check accepts it"
        assert gate or case.gate == "machine", "`bc items check` accepts it"
