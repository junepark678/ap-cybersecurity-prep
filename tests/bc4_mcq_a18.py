"""Author-side editorial check of the four BC-4 Part A q18 graphs."""

from __future__ import annotations

from typing import Any

from apcy import bc_figures, bc_items
from bc_machine_bc1 import keyed, poly_eval, poly_mul, record, written
from bc_machine_forms import bound, inputs, load, need, spec_of

Q18 = "bc-4-mcq-a-q18"
TASK = r"Which graph could be the graph of \(f\)?"
COMMON_TANGENCY = (
    r"Within the displayed interval, all four graph alternatives have a horizontal tangent "
    r"at \(x=<<stationary>>\)."
)
QUARTIC = (
    "(x^<<quartic>>/<<quartic>>-<<bend_coefficient>>*x^<<square>>/<<square>>"
    "-<<linear_coefficient>>*x)/<<scale_divisor>>"
)
GRAPHS = {
    "A": "(x^<<cubic>>/<<cubic>>-(<<stationary>>+<<minimum>>)*x^<<square>>/<<square>>"
    "+(<<stationary>>)*<<minimum>>*x)/<<scale_divisor>>",
    "B": "-" + QUARTIC,
    "C": QUARTIC,
    "D": "(x^<<square>>/<<square>>-(<<stationary>>)*x)/<<scale_divisor>>",
}
COLUMNS = (
    "Interval or point",
    r"\(x < <<stationary>>\)",
    r"\(x = <<stationary>>\)",
    r"\(<<stationary>> < x < <<minimum>>\)",
    r"\(x = <<minimum>>\)",
    r"\(x > <<minimum>>\)",
)
ROW = (r"Sign of \(f'(x)\)", "−", r"\(<<zero>>\)", "−", r"\(<<zero>>\)", "+")
BINDINGS = [
    bound(
        "stem",
        r"The table gives the sign of \(f'(x)\) for a differentiable function \(f\). " + TASK,
        "0",
    ),
    bound("stem", COMMON_TANGENCY, "2"),
    *[bound("stem", text, f"1.columns.{index}") for index, text in enumerate(COLUMNS)],
    *[bound("stem", text, f"1.rows.0.{index}") for index, text in enumerate(ROW)],
    *[bound("figure", text, f"graphs.{letter.lower()}") for letter, text in GRAPHS.items()],
]


def check_q18(item: dict[str, Any] | None = None) -> dict[str, Any]:
    if item is None:
        item = load(Q18)
    stationary, minimum, zero, square, cubic, quartic, bend, linear, divisor = inputs(
        item,
        "stationary",
        "minimum",
        "zero",
        "square",
        "cubic",
        "quartic",
        "bend_coefficient",
        "linear_coefficient",
        "scale_divisor",
        task=TASK,
        bindings=BINDINGS,
    )
    need((zero, square, cubic, quartic) == (0, 2, 3, 4), "the derivative zeros and powers")
    need(divisor > 0, "the graph scale preserves the derivative signs")
    spec = spec_of(item)
    need(spec["id"] == Q18 and spec["kind"] == "option-graphs", "the four q18 panels")
    need(item["options"] == {letter: f"Graph {letter}" for letter in GRAPHS}, "panel choices")
    need(item["stem"][1]["alt"] == bc_items.table_alt(item["stem"][1]), "table description")
    need(
        item["stem"][2]["text"]
        == (
            r"Within the displayed interval, all four graph alternatives have a horizontal "
            r"tangent at \(x=-1\)."
        ),
        "the public stem states the shared horizontal tangent at x=-1",
    )
    need(
        item["figure"]["long_description"] == bc_figures.describe_long(bc_figures.normalize(spec)),
        "panel descriptions",
    )
    left, right = map(written, spec["window"]["x"])
    need(left < stationary < minimum < right, "both tested x-values are interior to the plot")
    need(written(spec["grid"]["step"]) == 1 and spec.get("label_every", 1) == 1, "unit ticks")

    # Differentiate the bound polynomial templates. Independently expand the root factors
    # to account for all zeros, so each interval's sampled sign holds on the whole interval.
    quartic_derivative = [-linear, -bend, zero, quartic / quartic]
    unscaled = {
        "A": [stationary * minimum, -stationary - minimum, cubic / cubic],
        "B": [-coefficient for coefficient in quartic_derivative],
        "C": quartic_derivative,
        "D": [-stationary, square / square],
    }
    first = [-stationary, square / square]
    second = [-minimum, cubic / cubic]
    both = poly_mul(first, second)
    repeated = poly_mul(first, both)
    need(
        unscaled
        == {"A": both, "B": [-coefficient for coefficient in repeated], "C": repeated, "D": first},
        "the derivative factors give every stationary point and its multiplicity",
    )
    need(
        all(poly_eval(coefficients, stationary) == 0 for coefficients in unscaled.values()),
        "all four graph alternatives have a horizontal tangent at the shared location",
    )
    middle = (stationary + minimum) / 2
    probes = (
        (left + stationary) / 2,
        stationary,
        middle,
        minimum,
        (minimum + right) / 2,
    )
    signs = {
        letter: tuple(
            (value > 0) - (value < 0)
            for value in (poly_eval(coefficients, probe) / divisor for probe in probes)
        )
        for letter, coefficients in unscaled.items()
    }
    expected = tuple({"−": -1, r"\(<<zero>>\)": 0, "+": 1}[cell] for cell in ROW[1:])
    keyed(item, [letter for letter, chart in signs.items() if chart == expected])
    need(item["slot"]["check"] == "editorial", "the slot requires editorial review")
    need(item["key"] == item["slot"]["planned_key"] == "C", "the frozen slot key")
    need(signs["A"] == (1, 0, -1, 0, 1), "A adds a maximum at the first zero")
    need(signs["B"] == (1, 0, 1, 0, -1), "B reverses the derivative signs")
    need(signs["D"] == (-1, 0, 1, 1, 1), "D places the minimum at the first zero")
    errors = {d["option"]: d["error"] for d in item["distractors"]}
    need(
        len(item["distractors"]) == 3
        and errors
        == {
            "A": "infer-a-maximum-from-a-zero",
            "B": "reverse-derivative-sign-meaning",
            "D": "put-the-minimum-at-the-first-zero",
        },
        "one matching diagnosis for each wrong panel",
    )
    return record("none")


def records() -> dict[str, dict[str, Any]]:
    return {Q18: check_q18()}
