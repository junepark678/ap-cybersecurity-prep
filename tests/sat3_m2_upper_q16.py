"""Exact checks for SAT-3 m2-upper q16."""

from fractions import Fraction

import pytest
from sat_form_checks import CheckFailure, bound, inputs, keyed, load, need, numeric_options, record


def check_q16(item):
    h, power, x1, x2, y1, y2 = inputs(
        item,
        "h",
        "pow",
        "x1",
        "x2",
        "y1",
        "y2",
        task="If \\(f(4)=56\\) and \\(f(6)=88\\), what is the minimum value of \\(f(x)\\)?",
        bindings=[
            bound(
                "stem",
                "A function is defined by \\(f(x)=(x-<<h>>)^{<<pow>>}+k(x-<<h>>)+c\\), "
                "where \\(k\\) and \\(c\\) are constants. If \\(f(<<x1>>)=<<y1>>\\) "
                "and \\(f(<<x2>>)=<<y2>>\\), what is the minimum value of \\(f(x)\\)?",
            )
        ],
    )
    need((h, power, x1, x2, y1, y2) == (3, 2, 4, 6, 56, 88), "q16 readings differ")
    t1, t2 = x1 - h, x2 - h
    k = Fraction((y2 - y1) - (t2**power - t1**power), t2 - t1)
    c = Fraction(y1) - t1**power - k * t1
    minimum = c - k * k / 4
    need((k, c, minimum) == (12, 43, 7), "q16 inferred coefficients or minimum differ")
    need(
        t1**power + k * t1 + c == y1 and t2**power + k * t2 + c == y2,
        "readings fail reconstruction",
    )
    need(
        all((t + k / 2) ** 2 + minimum == t**2 + k * t + c for t in (t1, t2)),
        "completed square differs",
    )
    options = numeric_options(item)
    keyed(item, [letter for letter, value in options.items() if value == minimum])
    errors = {
        "overstates-square-correction": c - k * k / 2,
        "reports-shift-origin-value": c,
        "adds-square-correction": c + k * k / 4,
    }
    need({d["error"] for d in item["distractors"]} == set(errors), "q16 distractor routes differ")
    for distractor in item["distractors"]:
        need(
            options[distractor["option"]] == errors[distractor["error"]],
            f"{distractor['error']} does not reproduce",
        )
    return record(
        "exact",
        f"subtract readings: k={k}; substitute: c={c}; minimum={minimum}",
        [
            "both readings determine k by subtraction",
            "use a reading to determine c, then complete the square",
        ],
        [minimum],
    )


def test_q16() -> None:
    check_q16(load("sat-3-m2-upper-q16"))


@pytest.mark.parametrize(("field", "value"), [("x1", 5), ("y2", 89)])
def test_changed_reading_fails(field, value) -> None:
    item = load("sat-3-m2-upper-q16")
    item["params"][field] = value
    with pytest.raises(CheckFailure):
        check_q16(item)


def test_changed_key_fails() -> None:
    item = load("sat-3-m2-upper-q16")
    item["key"] = "D"
    with pytest.raises(CheckFailure):
        check_q16(item)


def records():
    return {"sat-3-m2-upper-q16": check_q16(load("sat-3-m2-upper-q16"))}


def test_records() -> None:
    assert set(records()) == {"sat-3-m2-upper-q16"}
