"""Batch S of bc-1 (#355): the machine checks of the twelve items, their agreement with the ledger,
and the substitution helpers of `bc_machine_lib` they use (equations, expressions and setups are
compared by substitution at many points; nothing is rewritten or simplified)."""

from __future__ import annotations

import copy
import math
import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Any

import bc_machine_bc1 as base
import bc_machine_bc1_s as batch
import bc_machine_lib as lib
import bc_mutations as mutations
import pytest
import yaml
from apcy import bc_items
from apcy.yamlio import load_yaml

LEDGER = Path("reviews/calculus-bc/bc-1/checks.yaml")
STRUCTURAL = [
    "bc-1-mcq-a-q01",
    "bc-1-mcq-a-q09",
    "bc-1-mcq-a-q15",
    "bc-1-mcq-a-q17",
    "bc-1-mcq-a-q22",
    "bc-1-mcq-a-q24",
    "bc-1-mcq-a-q25",
    "bc-1-mcq-a-q28",
]
EDITORIAL = ["bc-1-mcq-a-q12", "bc-1-mcq-a-q20", "bc-1-mcq-a-q26", "bc-1-mcq-b-q06"]


@pytest.fixture(scope="module")
def recomputed() -> dict[str, dict]:
    return batch.records()


def test_the_batch_is_the_twelve_slots(recomputed: dict[str, dict]) -> None:
    assert sorted(recomputed) == sorted(batch.CHECKS) == sorted(STRUCTURAL + EDITORIAL)
    items, problems = bc_items.load_form_items(Path("items/calculus-bc"), "bc-1")
    assert problems == [] and set(recomputed) <= set(items)


def test_the_ledger_rows_are_the_recomputed_records(recomputed: dict[str, dict]) -> None:
    rows = {row["item"]: row for row in load_yaml(LEDGER)["rows"]}
    for item, record in recomputed.items():
        assert rows[item]["machine"] == record, item


def test_the_recorded_kind_follows_the_slot_check(recomputed: dict[str, dict]) -> None:
    items, _ = bc_items.load_form_items(Path("items/calculus-bc"), "bc-1")
    for item, record in recomputed.items():
        check = items[item]["slot"]["check"]
        assert check == ("editorial" if item in EDITORIAL else "structural"), item
        assert record["kind"] == ("none" if check == "editorial" else check), item
        assert record["result"] == ("n/a" if check == "editorial" else "pass"), item
        assert record["calc_path"] == "n/a" and record["margin_ok"] is None, item
        if check == "structural":
            assert record["reference"] == items[item]["key"], item
            assert len(set(record["methods"])) == 2, item
            assert all(len(name) <= 60 for name in record["methods"]), item
        else:
            assert record["methods"] == [] and record["reference"] is None, item


def test_the_script_prints_the_ledger_records(capsys: pytest.CaptureFixture[str]) -> None:
    assert batch.main() == 0
    out = capsys.readouterr().out
    assert "bc-1-mcq-a-q25:" in out and "bc-1-mcq-b-q06:" in out


# -- a wrong key or a wrong option makes the check fail -------------------------------------------


def swap_options(letter_one: str, letter_two: str) -> Callable[[dict], None]:
    def change(data: dict) -> None:
        options = data["options"]
        options[letter_one], options[letter_two] = options[letter_two], options[letter_one]

    return change


def mutate(monkeypatch: pytest.MonkeyPatch, item_id: str, change: Callable[[dict], None]) -> None:
    """Make `base.load` return the item with `change` applied to a copy of its record."""
    original = base.load

    def mutated(item: str) -> dict:
        data = copy.deepcopy(original(item))
        if item == item_id:
            change(data)
        return data

    monkeypatch.setattr(base, "load", mutated)


@pytest.mark.parametrize("item_id", sorted(batch.CHECKS))
def test_two_options_that_trade_places_fail_the_check(
    item_id: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The key's text moves to another letter while the record's key stays: the check reads the
    option text and finds its key elsewhere (or a distractor that is not its error)."""
    key = base.load(item_id)["key"]
    other = next(letter for letter in "ABCD" if letter != key)
    mutate(monkeypatch, item_id, swap_options(key, other))
    with pytest.raises(base.CheckFailure):
        batch.CHECKS[item_id]()


@pytest.mark.parametrize("item_id", STRUCTURAL)
def test_a_distractor_that_is_another_error_fails_the_check(
    item_id: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two distractors trade texts: each is then not the error that its record names."""
    key = base.load(item_id)["key"]
    first, second = [letter for letter in "ABCD" if letter != key][:2]
    mutate(monkeypatch, item_id, swap_options(first, second))
    with pytest.raises(base.CheckFailure):
        batch.CHECKS[item_id]()


# -- the generic D3 guard, over this batch's checks ------------------------------------------------


@pytest.fixture
def workdir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A copy of the records the checks read, so a mutated figure spec is written freely."""
    work = tmp_path / "bc-1"
    shutil.copytree(base.ITEMS, work)
    monkeypatch.setattr(base, "ITEMS", work)
    return work


@pytest.mark.parametrize("item_id", sorted(batch.CHECKS))
def test_every_mutation_of_a_number_or_a_role_fails_the_machine_check(
    item_id: str, workdir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Each number of the stem, the options and the figure's mathematics is replaced by a number
    that is no param and by every other param's value, every pair of params is swapped, formulas
    of the stem change places and each word of the task is deleted. Every mutant must fail the
    check itself; one that passes is a number, a role or a word that nobody binds."""
    item = base.load(item_id)
    spec_path = workdir / item["figure"]["spec"] if "figure" in item else None
    spec = yaml.safe_load(spec_path.read_text(encoding="utf-8")) if spec_path else None
    current: dict[str, Any] = {}
    monkeypatch.setattr(base, "load", lambda name: copy.deepcopy(current[name]))
    escaped, crashed, count = [], [], 0
    for label, changed, changed_spec in mutations.mutants(item, spec, options=True):
        count += 1
        current[item_id] = changed
        if spec_path is not None:
            spec_path.write_text(yaml.safe_dump(changed_spec, sort_keys=False), encoding="utf-8")
        try:
            batch.CHECKS[item_id]()
        except base.CheckFailure:
            continue
        except Exception as error:  # noqa: BLE001 - a crash is reported, never counted as caught
            crashed.append(f"{label}: {type(error).__name__}: {error}")
            continue
        escaped.append(label)
    assert count >= 1
    assert crashed == [] and escaped == [], (escaped[:12], crashed[:5])


# -- the findings of the independent review of #466 (each was a mutant that passed) ---------------


def reword(text_from: str, text_to: str) -> Callable[[dict], None]:
    """Replace a text in the stem, the options and the solution of the record."""

    def walk(value: Any) -> Any:
        if isinstance(value, str):
            return value.replace(text_from, text_to)
        if isinstance(value, list):
            return [walk(v) for v in value]
        if isinstance(value, dict):
            return {k: walk(v) for k, v in value.items()}
        return value

    def change(data: dict) -> None:
        for field in ("stem", "options", "solution"):
            data[field] = walk(data[field])

    return change


def option_text(letter: str, text_from: str, text_to: str) -> Callable[[dict], None]:
    def change(data: dict) -> None:
        assert text_from in data["options"][letter], (letter, text_from)
        data["options"][letter] = data["options"][letter].replace(text_from, text_to)

    return change


@pytest.mark.parametrize(
    ("item_id", "change"),
    [
        # braces print no parentheses, so they are no grouping
        ("bc-1-mcq-a-q01", option_text("D", "(3x^2 - 2)", "{3x^2 - 2}")),
        ("bc-1-mcq-a-q01", option_text("B", "(x^3 - 2x)", "{x^3 - 2x}")),
        # an exact form is written exactly
        ("bc-1-mcq-a-q17", option_text("A", r"\frac{1}{9}", "0.1111111")),
        # the constant of integration is present and added at the end
        ("bc-1-mcq-a-q17", option_text("A", " + C", "")),
        ("bc-1-mcq-a-q17", option_text("A", " + C", " + Cx")),
        ("bc-1-mcq-a-q17", option_text("A", " + C", " + C\\sin 3x")),
        # q26: a consistent change of the shift makes A's premise false
        ("bc-1-mcq-a-q26", reword("n^3 - 2", "n^3 - 5")),
    ],
)
def test_a_change_the_review_found_unnoticed_now_fails(
    item_id: str, change: Callable[[dict], None], monkeypatch: pytest.MonkeyPatch
) -> None:
    def consistent(data: dict) -> None:
        change(data)
        if item_id.endswith("q26") and "n^3 - 5" in str(data["stem"]):
            data["params"]["shift"] = 5

    mutate(monkeypatch, item_id, consistent)
    with pytest.raises(base.CheckFailure):
        batch.CHECKS[item_id]()


@pytest.mark.parametrize(
    ("item_id", "mark", "x", "y"),
    [
        ("bc-1-mcq-a-q12", 0, "-2", "3.4"),  # the outer mark of the left piece, off its curve
        ("bc-1-mcq-a-q12", 3, "4", "4.5"),  # the outer mark of the right piece, off its curve
        ("bc-1-mcq-a-q25", 1, "9", "2.6"),  # the intersection mark, off both curves
        ("bc-1-mcq-a-q25", 0, "0", "0.4"),
    ],
)
def test_a_marked_point_off_its_curve_fails_the_check(
    item_id: str, mark: int, x: str, y: str, workdir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    item = base.load(item_id)
    path = workdir / item["figure"]["spec"]
    spec = yaml.safe_load(path.read_text(encoding="utf-8"))
    spec["points"][mark]["x"], spec["points"][mark]["y"] = x, y
    path.write_text(yaml.safe_dump(spec, sort_keys=False), encoding="utf-8")
    with pytest.raises(base.CheckFailure):
        batch.CHECKS[item_id]()


def test_a_constant_of_integration_is_told_from_a_term_in_x() -> None:
    """With C a variable, `+ C` adds the constant and `+ Cx` or a missing `+ C` do not."""
    for text, steps in ((r"\sin 3x + C", 1.0), (r"\sin 3x + Cx", 0.7), (r"\sin 3x", 0.0)):
        g = lib.tex_function(text, ("x", "C"), {})
        assert g(0.7, 1.0) - g(0.7, 0.0) == pytest.approx(steps)
    item = {"options": {"A": r"\(x + 0.5\)"}}
    with pytest.raises(base.CheckFailure):
        batch.option_function(item, "A")


def test_the_figure_checks_pass_on_the_committed_specs() -> None:
    for item_id in ("bc-1-mcq-a-q12", "bc-1-mcq-a-q25"):
        batch.CHECKS[item_id]()


def test_the_witness_of_q20_is_continuous_positive_and_through_the_table() -> None:
    derivative, corners = batch.witness_derivative([0.0, 2.0, 6.0, 9.0], [3.0, 1.5, 5.0])
    assert corners == [4.5, 1.5, 1.5, 8.5]
    assert derivative(0.0) == 4.5 and derivative(1.0) == 3.0 and derivative(4.0) == 1.5
    assert derivative(9.0) == 8.5 and derivative(7.5) == 5.0
    for i, (lo, hi) in enumerate([(0.0, 2.0), (2.0, 6.0), (6.0, 9.0)]):
        assert lib.gauss_kronrod(derivative, lo, hi) == pytest.approx([6.0, 6.0, 15.0][i])
    with pytest.raises(base.CheckFailure):
        derivative(10.0)


# -- the substitution helpers ----------------------------------------------------------------------


def test_sample_points_are_deterministic_and_avoid_breaks() -> None:
    points = lib.sample_points(-2.0, 2.0, 25, avoid=(0.0,))
    assert points == lib.sample_points(-2.0, 2.0, 25, avoid=(0.0,))
    assert len(points) == 25 and points == sorted(points)
    assert all(-2.0 < x < 2.0 and abs(x) > 1e-2 for x in points)
    assert len({round(x, 6) for x in points}) == 25


def test_matching_finds_the_equal_functions_and_only_those() -> None:
    points = lib.sample_points(-3.0, 3.0, 21)
    options = {
        "A": lambda x: (x + 1) ** 2,
        "B": lambda x: x * x + 2 * x + 1,  # the same function in another form
        "C": lambda x: x * x + 2 * x + 1.001,
        "D": lambda x: (x - 1) ** 2,
    }
    assert lib.matching(options, lambda x: x**2 + 2 * x + 1, points) == ["A", "B"]
    assert not lib.all_different(options, points)
    assert lib.all_different({k: options[k] for k in "ACD"}, points)


def test_same_up_to_constant_and_vectors() -> None:
    points = lib.sample_points(0.0, 3.0, 15)
    assert lib.same_up_to_constant(lambda x: x**2 + 5, lambda x: x**2 - 2, points)
    assert not lib.same_up_to_constant(lambda x: x**2, lambda x: x**2 + x, points)
    assert lib.same_function(lambda t: (t, t * t), lambda t: (t, t**2), points)
    assert not lib.same_function(lambda t: (t, t * t), lambda t: (t, t**2 + 1e-3), points)
    assert not lib.same_value((1.0, 2.0), 1.0)


def test_derivative_and_accumulation_agree_with_closed_forms() -> None:
    points = lib.sample_points(0.2, 2.0, 11)
    slope = lib.derivative_function(lambda x: x * math.sin(3 * x), 1e-3)
    assert lib.same_function(slope, lambda x: math.sin(3 * x) + 3 * x * math.cos(3 * x), points)
    assert lib.numeric_derivative(lambda t: (t**2, t**3), 2.0) == pytest.approx((4.0, 12.0))
    area = lib.accumulation(lambda x: 2 * x, 1.0)
    assert lib.same_function(area, lambda x: x * x - 1, points, 1e-9)
    assert lib.series_sum(lambda n, x: x**n / math.factorial(n), 1.0) == pytest.approx(math.e)


# -- the evaluator of an option's own text ---------------------------------------------------------

EVALUATIONS = [
    (
        r"\((3x^2 - 2)\cos x - (x^3 - 2x)\sin x\)",
        0.7,
        (3 * 0.49 - 2) * math.cos(0.7) - (0.343 - 1.4) * math.sin(0.7),
    ),
    (
        r"-\frac{x}{3}\cos 3x + \frac{1}{9}\sin 3x + C",
        0.7,
        -0.7 / 3 * math.cos(2.1) + math.sin(2.1) / 9,
    ),
    (r"-\frac{1}{6}\ln|1 - 3x^2|", 0.9, -math.log(abs(1 - 3 * 0.81)) / 6),
    (r"3e^{\frac{1}{2}\sin 2x}", 0.4, 3 * math.exp(0.5 * math.sin(0.8))),
    (r"2^3 + \sqrt{x}\,x!", 4.0, 8 + 2 * 24),
    (r"x^{-2} + \left(\frac{1}{x}\right)", 2.0, 0.25 + 0.5),
]


@pytest.mark.parametrize(("text", "x", "expected"), EVALUATIONS)
def test_tex_function_evaluates_the_text_the_student_reads(
    text: str, x: float, expected: float
) -> None:
    assert lib.tex_function(text, ("x",), {"C": 0.0})(x) == pytest.approx(expected, rel=1e-12)


def test_tex_function_reads_vectors_series_integrals_and_equations() -> None:
    vector = lib.tex_function(
        r"\(\langle \frac{3}{2}e^{2t} - \frac{1}{2}, 2t^2 + 5 \rangle\)", ("t",)
    )
    assert vector(0.0) == pytest.approx((1.0, 5.0))
    first, term = lib.tex_series(r"\(\sum_{n=0}^{\infty} \frac{(-3)^n x^{2n+1}}{n!(2n+1)}\)")
    assert first == 0 and term(2, 0.5) == pytest.approx(9 * 0.5**5 / (2 * 5))
    low, high, g = lib.tex_integral(r"\(\int_0^3 \left(\sqrt{y} - \frac{y}{3}\right)dy\)", "y")
    assert (low, high) == (0.0, 3.0) and g(4.0) == pytest.approx(2 - 4 / 3)
    assert lib.tex_integral(r"\(\int_{0}^{3} 3y\,dy\)", "y")[2](2.0) == 6.0
    assert lib.tex_equation(r"\(P(t) = 3e^{\sin 2t}\)") == ("P(t)", "3e^{\\sin 2t}")


@pytest.mark.parametrize(
    "text",
    [
        r"x^2.5 + 1 +",  # text that stops
        r"\frac{1}{2",  # an unclosed brace
        r"\int x\,dx",  # a command outside the subset
        r"y + 1",  # a name that is no variable
        "3 # 4",  # a symbol outside the subset
        r"{3x^2 - 2}\cos x",  # a brace that prints nothing is no parenthesis
        r"2{x + 1}",
    ],
)
def test_tex_function_refuses_text_outside_the_subset(text: str) -> None:
    with pytest.raises(lib.TexError):
        lib.tex_function(text)(1.0)


def test_tex_series_and_integral_refuse_other_shapes() -> None:
    for bad in (r"\sum_{n=0.5}^{\infty} x^n", r"\sum_{n=1}^{5} x^n", r"x^n"):
        with pytest.raises(lib.TexError):
            lib.tex_series(bad)
    with pytest.raises(lib.TexError):
        lib.tex_integral(r"\int_0^3 3y\,dx", "y")
    with pytest.raises(lib.TexError):
        lib.tex_equation("no equation")
