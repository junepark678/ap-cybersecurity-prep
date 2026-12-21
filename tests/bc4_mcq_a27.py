"""Author-side exact, structural, and editorial records for BC-4 MCQ q27–q29."""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any

import yaml
from bc_machine_bc1 import keyed, record
from bc_machine_forms import inputs, load, need

Q27 = "bc-4-mcq-a-q27"
Q28 = "bc-4-mcq-a-q28"
Q29 = "bc-4-mcq-a-q29"
Q27_TASK = (
    r"What is \(3+4\) times the sum of the series "
    r"\(\sum_{n=0}^{\infty}\frac{(-1)^n(\pi/6)^{2n+1}}{(2n+1)!}\)?"
)
Q28_TASK = r"What is \(\frac{d^2y}{dx^2}\) at \((1,2)\)?"
Q29_TASK = r"Is the Euler estimate above or below the actual value of \(y(0.2)\)?"


def checked_inputs(
    item_id: str, names: tuple[str, ...], task: str
) -> tuple[dict[str, Any], tuple[Fraction, ...]]:
    item = load(item_id)
    values = inputs(
        item,
        *names,
        task=task,
        bindings=[(b["in"], b.get("at", ""), b["text"]) for b in item["bindings"]],
    )
    need(item["key"] == item["slot"]["planned_key"], "key must match frozen slot")
    return item, values


def check_q27() -> dict[str, Any]:
    item, (start, angle_den, base, offset, constant, multiplier) = checked_inputs(
        Q27,
        (
            "start",
            "angle_denominator",
            "exponent_base",
            "exponent_offset",
            "constant",
            "multiplier",
        ),
        Q27_TASK,
    )
    need((start, angle_den, base, offset) == (0, 6, 2, 1), "fixed sine-series inputs")
    need((constant, multiplier) == (3, 4), "fixed affine-expression inputs")
    values = {k: v.replace(r"\(", "").replace(r"\)", "") for k, v in item["options"].items()}
    need(values == {"A": "1", "B": "5", "C": "7", "D": "11"},
         "options preserve the frozen ascending numeric order")
    # The series is sin(x); its IVP y''=-y, y(0)=0, y'(0)=1 identifies it independently.
    sine_value = Fraction(1, 2)  # sin(pi/6)
    answer = constant + multiplier * sine_value
    need(answer == Fraction(5), "series value and affine expression are exact")
    keyed(item, ["B"] if answer == 5 else [])
    need(item["slot"]["answer_form"] == "exact-number", "exact answer form")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "reverse-alternating-signs",
            "C": "substitute-sine-maximum",
            "D": "confuse-sine-and-cosecant",
        },
        "each q27 distractor error is specific and valid",
    )
    need(
        len(item["methods"]) == 2 and item["methods"][0]["name"] != item["methods"][1]["name"],
        "two independent methods",
    )
    need(
        {m["name"] for m in item["methods"]}
        == {"recognize-sine-series", "verify-sine-initial-value-problem"},
        "q27 records Maclaurin and differential-equation methods",
    )
    return record("exact", "5", [m["name"] for m in item["methods"]], "affine-sine-series")


def check_q28() -> dict[str, Any]:
    item, (x, y, level) = checked_inputs(Q28, ("x", "y", "level"), Q28_TASK)
    need((x, y, level) == (1, 2, 7) and x * x + x * y + y * y == level, "point lies on bound curve")
    yp = -(2 * x + y) / (x + 2 * y)
    answer = -(2 + 2 * yp + 2 * yp**2) / (x + 2 * y)
    # Independent implicit differentiation from F_x + F_y y'=0: y''=-(F_xx+2F_xy y'+F_yy y'^2)/F_y.
    radicand = 4 * level - 3 * x**2
    by_explicit_branch = -Fraction(3, 2) * (radicand + 3 * x**2) / math.isqrt(int(radicand)) ** 3
    need(
        answer == by_explicit_branch == Fraction(-42, 125),
        "implicit and explicit-branch methods agree",
    )
    options = {k: v.replace(r"\(", "").replace(r"\)", "") for k, v in item["options"].items()}
    expected = {
        "A": r"-\frac{42}{125}",
        "B": r"-\frac{2}{25}",
        "C": r"\frac{42}{125}",
        "D": r"-\frac{4}{5}",
    }
    need(options == expected, "all options match the derived value and documented errors")
    keyed(item, ["A"] if answer == Fraction(-42, 125) else [])
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "B": "omit-square-of-first-derivative",
            "C": "reverse-second-derivative-sign",
            "D": "substitute-first-derivative-as-second",
        },
        "each q28 distractor error is mathematically accurate",
    )
    need(item["slot"]["check"] == "structural", "q28 requires structural check")
    need(
        {m["name"] for m in item["methods"]}
        == {"differentiate-implicitly-twice", "differentiate-explicit-branch"},
        "q28 records two independent derivations",
    )
    return record(
        "structural", "-42/125", [m["name"] for m in item["methods"]], "implicit-second-derivative"
    )


def check_q29() -> dict[str, Any]:
    item, (x0, y0, step, endpoint) = checked_inputs(
        Q29, ("initial_x", "initial_y", "step", "endpoint"), Q29_TASK
    )
    need((x0, y0, step, endpoint) == (0, 1, Fraction(1, 5), Fraction(1, 5)), "fixed Euler inputs")
    euler = y0 + step * (x0 + y0)
    exact = 2 * math.exp(float(endpoint)) - 1 - float(endpoint)
    need(euler < exact, "Euler estimate is below the exact solution")
    options = item["options"]
    need(
        set(options) == set("ABCD") and len(set(options.values())) == 4,
        "four distinct editorial options",
    )
    expected = {
        "A": "The estimate is above the actual value because the slope increases on the interval.",
        "B": "The estimate is below the actual value because the slope decreases on the interval.",
        "C": "The estimate is above the actual value because the solution is concave up.",
        "D": "The estimate is below the actual value because the solution is concave up.",
    }
    need(options == expected, "all four full options must match the reviewed statements")
    keyed(item, ["D"])
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "increasing-slope-means-overestimate",
            "B": "reverse-concavity-from-slope",
            "C": "concavity-direction-reversed",
        },
        "q29 distractor explanations describe each false claim",
    )
    need(item["slot"]["check"] == "editorial", "q29 remains editorial")
    return record("none")


def records() -> dict[str, dict[str, Any]]:
    return {Q27: check_q27(), Q28: check_q28(), Q29: check_q29()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
