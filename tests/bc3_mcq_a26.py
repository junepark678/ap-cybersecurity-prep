"""Author-side records for BC-3 q26–29.

Run the input mutation guard with ``uv run --offline pytest tests/bc3_mcq_a26.py``.
"""

from __future__ import annotations

import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy import bc_calc_expr, bc_figures, bc_items
from bc_machine_bc1 import keyed, num, numeric_options, record, written
from bc_machine_bc1_s import option_functions, slope, structural, text_of, whole
from bc_machine_forms import CheckFailure, bound, inputs, load, need, spec_of
from bc_machine_lib import matching, sample_points
from bc_mutations import mutants

PREFIX = "bc-3-mcq-a-q"
ITEMS = Path("items/calculus-bc/bc-3")

Q26_TERM = (
    r"Let \(a_n=\frac{(n+<<shift>>)^<<cube>>-n^<<cube>>}"
    r"{<<denominator_lead>>n^<<denominator_power>>+<<denominator_constant>>}\)."
)
Q26_TASK = (
    r"Which statement correctly uses limit comparison to classify "
    r"\(\sum_{n=<<start>>}^{\infty}a_n\)?"
)
Q26_COMPARISON = (
    r"The comparison series is \(\sum_{n=<<start>>}^{\infty}\frac{<<reference_numerator>>}{n^p}\), "
    r"and the ratio is \(a_n/(<<reference_numerator>>/n^p)\)."
)
Q27_TASK = (
    r"Which expression is an antiderivative of \(\frac{<<quadratic>>x^<<degree>>"
    r"-<<linear_magnitude>>x+<<constant>>}{x-<<root>>}\) on any interval that "
    r"does not contain \(<<root>>\)?"
)
Q28_SERIES = (
    r"Let \(f(x)=\sum_{n=<<start>>}^{\infty}\frac{x^n}{n+<<denominator_offset>>}\) "
    r"for \(|x|<<<radius>>\), and let \(g(x)=(<<multiplier_constant>>-<<multiplier_slope>>x)f(x)\)."
)
Q28_TASK = r"What is the value of \(g^{(<<derivative_order>>)}(<<center>>)\)?"
Q29_PATH = "The graph shows a particle's polar path."
Q29_POINT = (
    r"The particle passes through the marked point at "
    r"\(\theta=\frac{<<angle_numerator>>\pi}{<<angle_denominator>>}\) as \(\theta\) increases."
)
Q29_TASK = (
    r"Which statement describes the particle's distance from the pole and its radial "
    r"coordinate \(r\) at that instant?"
)
Q29_LABEL = "r = <<offset>> + <<amplitude>> cos(θ)"
Q29_FIGURE = [
    bound("figure", "<<offset>>+<<amplitude>>*cos(x)", "polar.expr"),
    bound("figure", "<<start>>", "polar.theta.0"),
    bound("figure", "<<end_pi>>*pi", "polar.theta.1"),
    bound("figure", Q29_LABEL, "polar.label"),
]


def read(
    number: int,
    *names: str,
    stem: tuple[str, ...],
    task: str,
) -> tuple[dict[str, Any], list[Fraction]]:
    item = load(f"{PREFIX}{number:02}")
    params = bc_items.param_values(item)
    figure_bindings = Q29_FIGURE if number == 29 else []
    values = inputs(
        item,
        *names,
        task=bc_items.render_binding(task, params),
        bindings=[*(bound("stem", sentence, "0") for sentence in stem), *figure_bindings],
    )
    rendered = bc_items.render_binding(" ".join(stem), params)
    need(bc_items.stem_units(item) == [("0", rendered)], "the complete prompt must match")
    need(item["key"] == item["slot"]["planned_key"], "the key must match the frozen slot")
    return item, values


def checked_options[T: (str, Fraction)](
    item: dict[str, Any],
    options: dict[str, T],
    answer: T,
    errors: dict[str, T],
) -> list[str]:
    need(set(options) == set("ABCD") and len(set(options.values())) == 4, "four distinct options")
    matches = [letter for letter, value in options.items() if value == answer]
    keyed(item, matches)
    distractors = item["distractors"]
    need(
        sorted(entry["option"] for entry in distractors) == sorted(set(options) - set(matches)),
        "each wrong option needs a named error",
    )
    rebuilt = {entry["error"]: options[entry["option"]] for entry in distractors}
    need(rebuilt == errors, f"the distractors differ from their calculated errors: {errors}")
    return matches


def check_q26() -> dict[str, Any]:
    item, (shift, cube, den_lead, den_degree, den_const, start, reference) = read(
        26,
        "shift",
        "cube",
        "denominator_lead",
        "denominator_power",
        "denominator_constant",
        "start",
        "reference_numerator",
        stem=(Q26_TERM, Q26_TASK, Q26_COMPARISON),
        task=Q26_TASK,
    )
    power = whole(cube, "the shifted power")
    need(
        power >= 3 and shift > 0,
        "the expansion must have a leading and a next term after cancellation",
    )
    need(
        den_lead > 0 and den_const > 0 and reference > 0 and start > 0,
        "the series and the reference have positive terms",
    )

    def statement(p: Fraction, limit: Fraction, *, converges: bool) -> str:
        verdict = "converges" if converges else "diverges"
        return (
            rf"The series {verdict} because the ratio for \(p={num(p)}\) "
            rf"tends to \({text_of(limit)}\)."
        )

    def from_leading_term(degree: int, coefficient: Fraction) -> str:
        p = den_degree - degree
        return statement(p, coefficient / (den_lead * reference), converges=p > 1)

    # Expansion: the n**power terms cancel, leaving the coefficients below.
    expanded = [math.comb(power, k) * shift ** (power - k) for k in range(power)]
    answer = from_leading_term(power - 1, expanded[-1])

    # Factor A**power - B**power as (A-B) times a sum of power products.
    # With A=n+shift and B=n, each product divided by n**(power-1) tends to 1.
    comparison_power = den_degree - (power - 1)
    factored_limit = shift * power / den_lead / reference
    need(comparison_power > 1, "the finite positive comparison must be to a convergent p-series")
    need(
        statement(comparison_power, factored_limit, converges=True) == answer,
        "expansion and difference-of-powers factorization disagree",
    )

    # For the harmonic comparison the exponent of the ratio is strictly negative.
    harmonic = Fraction(1)
    need(harmonic < comparison_power, "the harmonic comparison must have zero limit")
    checked_options(
        item,
        item["options"],
        answer,
        {
            "discard-subtracted-cube": from_leading_term(power, Fraction(1)),
            "infer-divergence-from-zero-ratio": statement(harmonic, Fraction(0), converges=False),
            "omit-quadratic-binomial-term": from_leading_term(power - 2, expanded[-2]),
        },
    )
    return record("none")


def check_q27() -> dict[str, Any]:
    item, (quadratic, degree, linear, constant, root) = read(
        27,
        "quadratic",
        "degree",
        "linear_magnitude",
        "constant",
        "root",
        stem=(Q27_TASK,),
        task=Q27_TASK,
    )
    need(degree == 2 and quadratic > 0 and root > 0, "a quadratic over a monic linear factor")
    quotient_constant = quadratic * root - linear
    remainder = constant + root * quotient_constant
    need(
        quotient_constant > 0 and remainder > 0, "the quotient constant and remainder are positive"
    )

    def primitive(square: Fraction, first: Fraction, log: Fraction) -> str:
        square_text = "" if square == 1 else num(square)
        first_text = "" if abs(first) == 1 else num(abs(first))
        sign = "+" if first > 0 else "-"
        return rf"\({square_text}x^2{sign}{first_text}x+{num(log)}\ln|x-{num(root)}|\)"

    square = quadratic / degree
    by_division = checked_options(
        item,
        item["options"],
        primitive(square, quotient_constant, remainder),
        {
            "use-dividend-constant": primitive(square, quotient_constant, constant),
            "omit-power-rule-division": primitive(quadratic, quotient_constant, remainder),
            "negate-quotient-constant": primitive(square, -quotient_constant, remainder),
        },
    )

    # Differentiate the printed options and compare with the un-divided rational function.
    def integrand(x: float) -> float:
        return (float(quadratic) * x**2 - float(linear) * x + float(constant)) / (x - float(root))

    points = [float(root) + delta for delta in sample_points(-4, -0.5) + sample_points(0.5, 4)]
    derivatives = {letter: slope(fn) for letter, fn in option_functions(item).items()}
    return structural(
        item,
        by_division,
        matching(derivatives, integrand, points),
        ["divide-and-integrate", "differentiate-printed-options"],
    )


def check_q28() -> dict[str, Any]:
    item, (start, offset, radius, constant, slope_magnitude, order, center) = read(
        28,
        "start",
        "denominator_offset",
        "radius",
        "multiplier_constant",
        "multiplier_slope",
        "derivative_order",
        "center",
        stem=(Q28_SERIES, Q28_TASK),
        task=Q28_TASK,
    )
    n = whole(order, "the derivative order")
    need(center == start == 0 and n >= 2 and offset > 0, "a Maclaurin series and higher derivative")
    need(radius == 1, "the consecutive-coefficient ratio tends to one")
    need(constant > 0 and slope_magnitude > 0, "both terms of the multiplier are present")

    def coefficient(degree: int) -> Fraction:
        return 1 / (degree + offset)

    product_coefficient = constant * coefficient(n) - slope_magnitude * coefficient(n - 1)
    answer = math.factorial(n) * product_coefficient

    # At zero, only the term with exponent equal to the order survives
    # termwise differentiation of f. Repeated product rules give n cross terms.
    def derivative_at_zero(order: int) -> Fraction:
        result = coefficient(order)
        for factor in range(order, 0, -1):
            result *= factor
        return result

    only_f = constant * derivative_at_zero(n)
    cross_term = -slope_magnitude * derivative_at_zero(n - 1)
    need(answer == only_f + n * cross_term, "series multiplication and product rules disagree")
    options = numeric_options(item)
    need([options[letter] for letter in "ABCD"] == sorted(options.values()), "ascending options")
    checked_options(
        item,
        options,
        answer,
        {
            "omit-derivative-factorial": product_coefficient,
            "count-cross-term-once": only_f + cross_term,
            "ignore-linear-factor": only_f,
        },
    )
    return record(
        "exact",
        num(answer),
        ["multiply-series", "differentiate-using-product-rules"],
        "0",
    )


def check_q29() -> dict[str, Any]:
    item, (offset, amplitude, numerator, denominator, start, end_pi) = read(
        29,
        "offset",
        "amplitude",
        "angle_numerator",
        "angle_denominator",
        "start",
        "end_pi",
        stem=(Q29_PATH, Q29_POINT, Q29_TASK),
        task=Q29_TASK,
    )
    need(amplitude > offset > 0 and denominator > 0, "a curve with a negative-radius branch")
    need(
        [block["type"] for block in item["stem"]] == ["paragraph", "figure"],
        "figure follows prompt",
    )
    need(
        start == 0 and end_pi == 2 and 0 < numerator < denominator,
        "one full turn and interior angle",
    )
    theta = float(numerator / denominator) * math.pi
    r = float(offset) + float(amplitude) * math.cos(theta)
    radial_rate = -float(amplitude) * math.sin(theta)
    need(r < 0 and radial_rate < 0, "the marked radius must be negative and decreasing")
    distance_rate = -radial_rate

    spec = spec_of(item)
    points = spec.get("points", [])
    need(
        len(points) == 1
        and points[0]["theta"] == f"{num(numerator)}*pi/{num(denominator)}"
        and points[0]["mark"] == "filled"
        and math.isclose(float(written(points[0]["r"])), r),
        "the drawn marker must be at the given angle and its computed radius",
    )
    need(
        spec["title"] == f"Polar curve {spec['polar']['label']['text']}",
        "the title names the curve",
    )

    # Independently compare nearby plotted radii and Cartesian distances.
    plotted = bc_calc_expr.compile_expr(spec["polar"]["expr"])
    step = 0.01
    before, after = theta - step, theta + step
    need(float(start) < before < after < float(end_pi) * math.pi, "samples lie in the diagram")
    r_before, r_after = plotted(before), plotted(after)
    dist_before = math.hypot(r_before * math.cos(before), r_before * math.sin(before))
    dist_after = math.hypot(r_after * math.cos(after), r_after * math.sin(after))

    def statement(distance_change: float, radial_change: float) -> str:
        distance = "increasing" if distance_change > 0 else "decreasing"
        radial = "increasing" if radial_change > 0 else "decreasing"
        return rf"The distance is {distance}, and \(r\) is {radial}."

    answer = statement(distance_rate, radial_rate)
    need(
        answer == statement(dist_after - dist_before, r_after - r_before),
        "the derivative and the plotted motion disagree",
    )
    checked_options(
        item,
        item["options"],
        answer,
        {
            "read-distance-as-signed-coordinate": statement(distance_rate, distance_rate),
            "use-signed-rate-for-distance": statement(radial_rate, radial_rate),
            "reverse-traversal": statement(-distance_rate, -radial_rate),
        },
    )

    figure = item["figure"]
    problems = bc_figures.check_files(ITEMS / figure["spec"], ITEMS / figure["svg"])
    need(not problems, "\n".join(problems))
    need(figure["alt"] == bc_figures.describe_alt(spec), "alt text matches the diagram")
    need(
        figure["long_description"] == bc_figures.describe_long(spec),
        "long description matches the diagram",
    )
    return record("none")


CHECKS = {
    f"{PREFIX}{number}": check
    for number, check in enumerate(
        (check_q26, check_q27, check_q28, check_q29),
        start=26,
    )
}


def records() -> dict[str, dict[str, Any]]:
    return {item_id: check() for item_id, check in CHECKS.items()}


@pytest.mark.parametrize("item_id", CHECKS)
def test_input_mutations_rejected(
    item_id: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    item = load(item_id)
    spec = spec_of(item) if "figure" in item else None
    check = CHECKS[item_id]
    if spec is not None:
        spec_path = ITEMS / item["figure"]["spec"]
        svg_path = ITEMS / item["figure"]["svg"]
        svg = svg_path.read_text(encoding="utf-8")

    monkeypatch.chdir(tmp_path)
    ITEMS.mkdir(parents=True)
    item_path = ITEMS / f"{item_id}.yaml"
    item_path.write_text(yaml.safe_dump(item, allow_unicode=True), encoding="utf-8")
    if spec is not None:
        spec_path.parent.mkdir()
        spec_path.write_text(yaml.safe_dump(spec, allow_unicode=True), encoding="utf-8")
        svg_path.write_text(svg, encoding="utf-8")
    check()

    for label, changed, changed_spec in mutants(item, spec, options=True):
        item_path.write_text(yaml.safe_dump(changed, allow_unicode=True), encoding="utf-8")
        if spec is not None:
            spec_path.write_text(yaml.safe_dump(changed_spec, allow_unicode=True), encoding="utf-8")
        if not label.startswith("options."):
            assert bc_items.param_problems(changed, ITEMS), label
        with pytest.raises(CheckFailure):
            check()


@pytest.mark.parametrize(
    ("field", "error"),
    [
        ("point", "drawn marker"),
        ("svg", "differs from a fresh render"),
        ("alt", "alt text"),
        ("long_description", "long description"),
    ],
)
def test_polar_figure_consistency(
    field: str,
    error: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    item = load(f"{PREFIX}29")
    spec = spec_of(item)
    figure = item["figure"]
    svg = (ITEMS / figure["svg"]).read_text(encoding="utf-8")
    if field == "point":
        spec["points"][0]["r"] = 1
    elif field == "svg":
        svg = svg.replace('class="mark"', 'class="unmarked"')
    else:
        figure[field] = "The distance is increasing."

    monkeypatch.chdir(tmp_path)
    spec_path = ITEMS / figure["spec"]
    spec_path.parent.mkdir(parents=True)
    spec_path.write_text(yaml.safe_dump(spec, allow_unicode=True), encoding="utf-8")
    (ITEMS / f"{PREFIX}29.yaml").write_text(
        yaml.safe_dump(item, allow_unicode=True),
        encoding="utf-8",
    )
    (ITEMS / figure["svg"]).write_text(svg, encoding="utf-8")
    with pytest.raises(CheckFailure, match=error):
        check_q29()


def test_polar_option_direction_is_bound(monkeypatch: pytest.MonkeyPatch) -> None:
    item = load(f"{PREFIX}29")
    item["options"]["C"] = item["options"]["C"].replace("increasing", "constant")
    monkeypatch.setattr(sys.modules[__name__], "load", lambda _: item)
    with pytest.raises(CheckFailure, match="keyed option"):
        check_q29()


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False, width=100), end="")
