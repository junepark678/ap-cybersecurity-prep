"""Author-side numeric and editorial checks for BC-4 Part B q10–q11."""

from __future__ import annotations

import math
from typing import Any

from apcy import bc_figures, bc_items
from apcy.bc_calc_expr import compile_expr
from bc_machine_bc1 import keyed, num, numeric_record, record
from bc_machine_bc1_n import named_options, path_steps, premature
from bc_machine_forms import bound, inputs, load, need, spec_of
from bc_machine_lib import derivative, rounded_text

Q10 = "bc-4-mcq-b-q10"
Q11 = "bc-4-mcq-b-q11"

Q10_TASK = "Give the slope to the nearest thousandth."
RADIUS = "<<coefficient>>*exp(<<rate>>*x)"
Q10_BINDINGS = [
    bound(
        "stem",
        r"A curve is given in polar form by \(r=<<coefficient>>e^{<<rate>>\theta}\). "
        r"Find the slope of the tangent line at \(\theta=<<angle>>\) radians. " + Q10_TASK,
        "0",
    ),
    bound("path", RADIUS),
]

Q11_TASK = "Which labeled curve is the graph of this polynomial?"
GRAPH_EXPRESSIONS = {
    "f": "cos(x)",
    "a": "<<one>>",
    "b": "<<one>>-x^<<degree>>",
    "c": "<<one>>+x^<<degree>>/<<degree>>",
    "d": "<<one>>-x^<<degree>>/<<degree>>",
}
Q11_BINDINGS = [
    bound(
        "stem",
        r"The dashed curve labeled \(y=f(x)\) represents \(f(x)=\cos x\) (in radians). "
        r"Consider the second-degree Taylor polynomial for \(f\) centered at "
        r"\(x=<<center>>\). " + Q11_TASK,
        "0",
    ),
    *[bound("figure", expr, f"curves.{name}.expr") for name, expr in GRAPH_EXPRESSIONS.items()],
    *[
        bound("figure", "y = f(x)" if name == "f" else name.upper(), f"curves.{name}.label")
        for name in GRAPH_EXPRESSIONS
    ],
]


def checked_numeric(
    item: dict[str, Any],
    value: float,
    second: float,
    methods: list[str],
    planned_key: str,
    errors: dict[str, tuple[str, float]],
) -> dict[str, Any]:
    options = {letter: bc_items.plain_option(text) for letter, text in item["options"].items()}
    keyed(item, [letter for letter, text in options.items() if text == rounded_text(value)])
    need(item["key"] == item["slot"]["planned_key"] == planned_key, "frozen key")
    need(item["slot"]["check"] == "numeric", "frozen check kind")
    mistakes = {entry["option"]: entry["error"] for entry in item["distractors"]}
    need(
        len(item["distractors"]) == 3
        and set(options) == {planned_key, *errors}
        and mistakes == {letter: name for letter, (name, _) in errors.items()},
        "one diagnosis for each wrong option",
    )
    named_options(item, {letter: wrong for letter, (_, wrong) in errors.items()})
    ordered = [float(options[letter]) for letter in "ABCD"]
    need(all(lo < hi for lo, hi in zip(ordered, ordered[1:])), "ascending numeric options")
    return numeric_record(value, second, methods)


def checked_figure(item: dict[str, Any], kind: str) -> dict[str, Any]:
    spec = bc_figures.normalize(spec_of(item))
    need((spec["id"], spec["kind"]) == (item["id"], kind), "figure identity")
    figure = item["figure"]
    need(figure["alt"] == bc_figures.describe_alt(spec), "figure alt text")
    need(figure["long_description"] == bc_figures.describe_long(spec), "figure long description")
    return spec


def check_q10(item: dict[str, Any] | None = None) -> dict[str, Any]:
    if item is None:
        item = load(Q10)
    coefficient, rate, angle = inputs(
        item, "coefficient", "rate", "angle", task=Q10_TASK, bindings=Q10_BINDINGS
    )
    theta = float(angle)

    def radius(t: float) -> float:
        return float(coefficient) * math.exp(float(rate) * t)

    r = radius(theta)
    dr = float(rate) * r
    sine, cosine = math.sin(theta), math.cos(theta)
    dx = dr * cosine - r * sine
    dy = dr * sine + r * cosine
    need(abs(dx) > 1e-6, "tangent must be nonvertical")
    value = dy / dx

    # Differentiate the Cartesian coordinate functions by Richardson extrapolation.
    secant_x = derivative(lambda t: radius(t) * math.cos(t), theta)
    secant_y = derivative(lambda t: radius(t) * math.sin(t), theta)
    second = secant_y / secant_x

    radial, slope = path_steps(item, ["derivative", "evaluate"])
    expr = f"{num(coefficient)}*exp({num(rate)}*x)"
    need((radial["expr"], radial["at"]) == (expr, num(angle)), "radial derivative input")
    typed_dr = derivative(compile_expr(radial["expr"]), float(radial["at"]))
    need(abs(typed_dr - dr) < 1e-9, "numeric radial derivative")
    readout = f"{typed_dr:.10f}"
    need(
        radial["reads"] == f"The radial derivative at the given angle is approximately {readout}.",
        "radial derivative readout",
    )
    evaluate = f"({readout}*sin(x)+{expr}*cos(x))/({readout}*cos(x)-{expr}*sin(x))"
    need((slope["expr"], slope["at"]) == (evaluate, num(angle)), "slope uses radial readout")
    typed_value = compile_expr(slope["expr"])(float(slope["at"]))
    need(abs(typed_value - value) < 1e-9, "typed slope")
    need(
        slope["reads"] == f"In radian mode the slope is approximately {typed_value:.9f}, "
        f"which rounds to {rounded_text(value)}.",
        "slope readout",
    )
    rounded_dr = float(rounded_text(typed_dr))
    premature((rounded_dr * sine + r * cosine) / (rounded_dr * cosine - r * sine), item)

    return checked_numeric(
        item,
        value,
        second,
        ["polar-product-rule", "richardson-cartesian-secants"],
        "B",
        {
            "A": ("omit-angle-derivatives", sine / cosine),
            "C": ("reverse-the-derivative-ratio", dx / dy),
            "D": ("omit-exponential-chain-factor", (sine + cosine) / (cosine - sine)),
        },
    )


def check_q11(item: dict[str, Any] | None = None) -> dict[str, Any]:
    if item is None:
        item = load(Q11)
    center, height, degree = inputs(
        item, "center", "one", "degree", task=Q11_TASK, bindings=Q11_BINDINGS
    )
    need(center == 0 and degree == 2, "second-degree Maclaurin polynomial")
    spec = checked_figure(item, "function-graph")
    curves = {curve["id"]: curve for curve in spec["curves"]}
    need(set(curves) == set(GRAPH_EXPRESSIONS), "reference and four candidates")
    need(
        {name for name, curve in curves.items() if curve.get("style") == "dashed"} == {"f"},
        "only the reference is dashed",
    )
    need(
        item["options"] == {letter: f"Curve {letter}" for letter in "ABCD"},
        "choices refer to the curve labels",
    )

    at = float(center)
    f_value, f_slope, f_curvature = math.cos(at), -math.sin(at), -math.cos(at)
    need(
        (f_value, f_slope, f_curvature) == (1.0, 0.0, -1.0) and height == 1,
        "cosine derivatives at zero",
    )
    coefficients = {}
    for letter in "ABCD":
        curve = curves[letter.lower()]
        left, right = curve["domain"]
        need(left <= at - 1 < at + 1 <= right, f"visible neighborhood of {letter}")
        graph = compile_expr(curve["expr"])
        low, middle, high = graph(at - 1), graph(at), graph(at + 1)
        # For a quadratic these symmetric differences recover its exact Taylor coefficients.
        coefficients[letter] = ((high - low) / 2, (high + low) / 2 - middle)
        need(middle == f_value, f"curve {letter} shares the reference height")
    correct = (f_slope, f_curvature / math.factorial(int(degree)))
    need(correct == (0, -0.5), "Taylor polynomial is 1-x²/2")
    need(
        abs(math.cos(1) - compile_expr(curves["f"]["expr"])(1)) < 1e-12,
        "visual comparison at x=1",
    )
    need(abs(compile_expr(curves["d"]["expr"])(1) - 0.5) < 1e-12, "curve D is 1-x²/2 at x=1")
    d_graph = compile_expr(curves["d"]["expr"])
    b_graph = compile_expr(curves["b"]["expr"])
    need(abs(d_graph(math.sqrt(2))) < 1e-12, "curve D zero crossings at ±sqrt(2)")
    need(abs(b_graph(1)) < 1e-12 and math.sqrt(2) < math.pi / 2, "D crosses between B and cosine")
    keyed(item, [letter for letter, pair in coefficients.items() if pair == correct])
    need(item["key"] == item["slot"]["planned_key"] == "D", "frozen key")
    need(item["slot"]["check"] == "editorial", "frozen check kind")
    wrong = {
        "A": ("omit-quadratic-term", (f_slope, 0)),
        "B": ("omit-factorial-in-quadratic-term", (f_slope, f_curvature)),
        "C": ("reverse-concavity", (f_slope, -correct[1])),
    }
    need(
        len(item["distractors"]) == 3
        and {d["option"]: (d["error"], coefficients[d["option"]]) for d in item["distractors"]}
        == wrong,
        "match each plotted distractor to its Taylor coefficient error",
    )
    return record("none")


def records() -> dict[str, dict[str, Any]]:
    return {Q10: check_q10(), Q11: check_q11()}
