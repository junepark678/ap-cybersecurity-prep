"""Recompute the BC-5 inverse parametric FRQ from its bound inputs."""

from __future__ import annotations

import math
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy import bc_blueprint, bc_frq
from apcy.bc_items import FORMULA_SPAN, render_binding
from bc_machine_bc1 import record
from bc_machine_forms import CheckFailure, _form_items, bound, load, need
from bc_machine_frq import PartConstants, part_of, values_of
from bc_machine_lib import agreement_text, gauss_kronrod, relative_gap

ID = "bc-5-frq-b-q03"
PARAMS = {
    name: Fraction(value)
    for name, value in {
        "x_power": 2,
        "x_offset": 1,
        "y_power": 3,
        "y_linear": 2,
        "t_lower": 0,
        "t_upper": 1,
        "a_slope_num": -5,
        "a_slope_den": 4,
        "b_x_num": 13,
        "b_x_den": 9,
        "c_lower": 0,
        "c_upper": 1,
        "d_x_lower_num": 3,
        "d_x_lower_den": 2,
        "d_x_upper": 2,
    }.items()
}
CURVE = (
    r"A curve is given parametrically by \(x=t^<<x_power>>+<<x_offset>>\) and "
    r"\(y=t^<<y_power>>-<<y_linear>>t\), where "
    r"\(<<t_lower>>\leq t\leq <<t_upper>>\). Give exact answers and show your work."
)
SHARED = [bound("stem", CURVE), bound("stem", "Give exact answers and show your work.")]
PROMPTS = {
    "a": (
        r"At what parameter value does the curve have slope "
        r"\(dy/dx=\frac{<<a_slope_num>>}{<<a_slope_den>>}\)? "
        "Prove that this is the only such parameter value on the given interval."
    ),
    "b": r"Find \(d^2y/dx^2\) at the point where \(x=\frac{<<b_x_num>>}{<<b_x_den>>}\).",
    "c": (
        r"Use integration by parts to evaluate the signed integral \(\int y\,dx\) along the "
        "curve as t runs from <<c_lower>> to <<c_upper>>. "
        "Show the integral in terms of t and give its exact value."
    ),
    "d": (
        "Write, but do not evaluate, an integral with respect to x for the length of the curve "
        r"over \(\frac{<<d_x_lower_num>>}{<<d_x_lower_den>>}\leq x\leq <<d_x_upper>>\). "
        "Explain which parameter values trace this segment and how you obtain the integrand in x."
    ),
}
PARTS: PartConstants = {
    letter: (render_binding(prompt, PARAMS), [bound("stem", prompt)])
    for letter, prompt in PROMPTS.items()
}
METHODS = {
    "a": "parametric-first-derivative",
    "b": "parametric-second-derivative",
    "c": "parametric-integral-by-parts",
    "d": "parametric-arc-length",
}


def _formulas(text: str) -> tuple[str, ...]:
    return tuple(span[2:-2] for span in FORMULA_SPAN.findall(text))


def _solution(part: dict[str, Any], *expected: str) -> None:
    text = " ".join(block["text"] for block in part["solution"])
    need(_formulas(text) == expected, f"{part['part']}: worked solution formulas")


def _examples(point: dict[str, Any], earning: tuple[str, ...], rejected: tuple[str, ...]) -> None:
    examples = point["examples"]
    for name, expected in (("earning", earning), ("not_earning", rejected)):
        need(
            _formulas(examples[name]["response"]) == expected,
            f"{point['id']}: {name} example formulas",
        )


def _follow(point: dict[str, Any], earlier: str, *conditions: str) -> None:
    need(
        point.get("depends") == {"rule": "follows", "point": earlier}
        and "Award follow-through" in point["earns"]
        and all(condition in point["earns"] for condition in conditions),
        f"{point['id']}: follow-through conditions",
    )


def _sqrt(value: Fraction) -> Fraction:
    root = Fraction(math.isqrt(value.numerator), math.isqrt(value.denominator))
    need(root**2 == value, f"expected a rational square root of {value}")
    return root


def _check_a(part: dict[str, Any], v: dict[str, Fraction]) -> dict[str, Any]:
    target = v["a_slope_num"] / v["a_slope_den"]
    a, b, c = v["y_power"], -v["x_power"] * target, -v["y_linear"]
    discriminant = _sqrt(b**2 - 4 * a * c)
    lower_root, upper_root = ((-b - discriminant) / (2 * a), (-b + discriminant) / (2 * a))
    lo, hi = v["t_lower"], v["t_upper"]
    need((lower_root, upper_root) == (Fraction(-4, 3), Fraction(1, 2)), "a: quadratic roots")
    need(lower_root < lo == 0 < upper_root <= hi, "a: unique admissible quadratic root")

    # Independently use the Cartesian slope, which is strictly increasing for x > x_offset.
    # Both coefficients are positive in the derivative of A*sqrt(z) - B/sqrt(z).
    z = upper_root ** v["x_power"]
    positive, negative = v["y_power"] / v["x_power"], v["y_linear"] / v["x_power"]
    need(positive > 0 and negative > 0, "a: strict increase of the Cartesian slope")
    need(positive * _sqrt(z) - negative / _sqrt(z) == target, "a: Cartesian slope hits target")
    velocity_at_zero = (v["x_power"] * lo, v["y_power"] * lo**2 - v["y_linear"])
    need(velocity_at_zero == (0, -2), "a: vertical endpoint is excluded")
    need(part["answer"] == {"text": r"\(t=\frac{1}{2}\).", "value": str(upper_root)}, "a: key")
    _solution(
        part,
        "t=0",
        "(0,-2)",
        r"0<t\leq 1",
        r"\frac{dy}{dx}=\frac{3t^2-2}{2t}",
        r"\frac{3t^2-2}{2t}=-\frac{5}{4}",
        "6t^2+5t-4=(2t-1)(3t+4)=0",
        r"\frac{1}{2}",
        r"-\frac{4}{3}",
        r"t=\frac{1}{2}",
        "(0,1]",
    )
    a1, a2 = part["rubric"]
    _examples(a1, (r"\frac{3t^2-2}{2t}=-\frac{5}{4}",), (r"\frac{2t}{3t^2-2}=-\frac{5}{4}",))
    _examples(
        a2,
        (
            "(2t-1)(3t+4)=0",
            r"t=\frac{1}{2}",
            r"t=-\frac{4}{3}",
            "t=0",
            "(0,-2)",
            r"t=\frac{1}{2}",
        ),
        (r"t=\frac{1}{2}", r"-\frac{5}{4}"),
    )
    _follow(a2, "a1", "complete set of admissible solutions", "actual parameter interval")
    return record(
        "exact", str(upper_root), ["quadratic-root-filter", "cartesian-slope-monotonicity"]
    )


def _check_b(part: dict[str, Any], v: dict[str, Fraction]) -> dict[str, Any]:
    z = v["b_x_num"] / v["b_x_den"] - v["x_offset"]
    t = _sqrt(z)
    need(v["t_lower"] < t <= v["t_upper"] and t == Fraction(2, 3), "b: inverse branch")
    p, q, k = v["x_power"], v["y_power"], v["y_linear"]
    dx = p * t ** (p - 1)
    dy = q * t ** (q - 1) - k
    ddx = p * (p - 1) * t ** (p - 2)
    ddy = q * (q - 1) * t ** (q - 2)
    parametric = (ddy * dx - dy * ddx) / dx**3

    # Differentiate y = z^(q/p) - k*z^(1/p) twice with z = x - x_offset.
    high, low = q / p, 1 / p
    cartesian = high * (high - 1) / t - k * low * (low - 1) / t**3
    need(parametric == cartesian == Fraction(45, 16), "b: second derivative")
    need(dy / dx == Fraction(-1, 2), "b: first derivative at the specified point")
    carried_t = Fraction(1, 2)
    carried = (q / p + (k / p) / carried_t**2) / (p * carried_t)
    need(carried == Fraction(11, 2), "b2: correct evaluation of the carried parameter")
    need(part["answer"] == {"text": r"\(\frac{45}{16}\).", "value": str(parametric)}, "b: key")
    _solution(
        part,
        r"t\geq 0",
        r"t^2+1=\frac{13}{9}",
        r"t=\sqrt{\frac{13}{9}-1}=\frac{2}{3}",
        "t>0",
        r"\frac{dy}{dx}=\frac{3t}{2}-\frac{1}{t}",
        r"\frac{d^2y}{dx^2}=\frac{1}{2t}\frac{d}{dt}\left(\frac{3t}{2}-\frac{1}{t}\right)"
        r"=\frac{\frac{3}{2}+\frac{1}{t^2}}{2t}",
        r"t=\frac{2}{3}",
        r"\frac{\frac{3}{2}+\frac{9}{4}}{\frac{4}{3}}=\frac{45}{16}",
    )
    b1, b2 = part["rubric"]
    _examples(
        b1,
        (
            r"t=\sqrt{\frac{13}{9}-1}=\frac{2}{3}",
            r"\frac{d^2y}{dx^2}=\frac{1}{2t}\frac{d}{dt}\left(\frac{3t^2-2}{2t}\right)",
        ),
        (r"t=\frac{2}{3}", r"\frac{d^2y}{dx^2}=\frac{d^2y}{dt^2}=6t"),
    )
    _examples(
        b2,
        (r"t=\frac{1}{2}", r"\frac{1}{2t}\left(\frac{3}{2}+\frac{1}{t^2}\right)=\frac{11}{2}"),
        (r"\frac{\frac{3}{2}+\frac{9}{4}}{\frac{4}{3}}=\frac{9}{4}",),
    )
    _follow(b2, "b1", "coherent derivative setup", "parameter at which that setup is defined")
    return record(
        "exact", str(parametric), ["parametric-quotient-chain-rule", "cartesian-power-rule"]
    )


def _check_c(part: dict[str, Any], v: dict[str, Fraction]) -> dict[str, Any]:
    lo, hi = v["c_lower"], v["c_upper"]
    p, q, k = v["x_power"], v["y_power"], v["y_linear"]
    high = (hi ** (p + q) - lo ** (p + q)) / (p + q)
    low = (hi ** (p + 1) - lo ** (p + 1)) / (p + 1)
    direct = p * high - k * p * low

    def y(t: Fraction) -> Fraction:
        return t**q - k * t

    boundary = hi**p * y(hi) - lo**p * y(lo)
    parts = boundary - (q * high - k * low)
    numeric = gauss_kronrod(
        lambda t: (t ** int(q) - float(k) * t) * float(p) * t ** (int(p) - 1),
        float(lo),
        float(hi),
    )
    gap = relative_gap(float(direct), numeric)
    need(direct == parts == Fraction(-14, 15) and gap < 1e-12, "c: signed integral")
    positive_boundary = p * (hi ** (p + q) - lo ** (p + q))
    positive_parts = positive_boundary - p * (p + q - 1) * high
    need(
        positive_parts == Fraction(2, 5) and -k * p * low == Fraction(-4, 3),
        "c3: integration by parts on only the positive term",
    )

    integral = r"\int_0^1(t^3-2t)(2t)\,dt"
    need(
        part["answer"] == {"text": rf"\({integral}=-\frac{{14}}{{15}}\).", "value": str(direct)},
        "c: key",
    )
    _solution(
        part,
        r"dx=2t\,dt",
        integral,
        "u=t^3-2t",
        r"dv=2t\,dt",
        r"du=(3t^2-2)\,dt",
        "v=t^2",
        r"\left[t^2(t^3-2t)\right]_0^1-\int_0^1(3t^4-2t^2)\,dt"
        r"=-1-\left(\frac{3}{5}-\frac{2}{3}\right)=-\frac{14}{15}",
    )
    c1, c2, c3 = part["rubric"]
    _examples(c1, (integral,), (r"\int_0^1(t^3-2t)\,dt",))
    _examples(
        c2,
        (r"\left[\frac{2t^5}{5}-\frac{4t^3}{3}\right]_0^1=-\frac{14}{15}",),
        (r"\left[\frac{2t^5}{5}-2t^3\right]_0^1=-\frac{8}{5}",),
    )
    _examples(
        c3,
        (
            r"\int_0^1 2t^4\,dt=[2t^5]_0^1-\int_0^1 8t^4\,dt=\frac{2}{5}",
            r"\int_0^1-4t^2\,dt=-\frac{4}{3}",
        ),
        (r"\int_0^1y\frac{dx}{dt}\,dt=[xy]_0^1+\int_0^1x\frac{dy}{dt}\,dt",),
    )
    _follow(c2, "c1", "coherent parameter integral", "Direct integration")
    need("one polynomial term" in c3["earns"], "c3: accepts other valid factors")
    return record(
        "structural",
        str(direct),
        ["polynomial-antiderivative", "integration-by-parts-boundary-evaluation"],
        agreement_text(gap),
    )


def _check_d(part: dict[str, Any], v: dict[str, Fraction]) -> dict[str, Any]:
    lo, hi = v["d_x_lower_num"] / v["d_x_lower_den"], v["d_x_upper"]
    offset, p, q, k = v["x_offset"], v["x_power"], v["y_power"], v["y_linear"]
    start_sq, end_sq = lo - offset, hi - offset
    need((start_sq, end_sq) == (Fraction(1, 2), 1), "d: inverse endpoint squares")
    need(
        0 == v["t_lower"] < start_sq < end_sq == v["t_upper"] ** p,
        "d: segment has strictly positive dx/dt on the nonnegative branch",
    )

    def parametric_speed(t: float) -> float:
        return math.hypot(float(p) * t ** (float(p) - 1), float(q) * t ** (float(q) - 1) - float(k))

    def cartesian_length_factor(x: float) -> float:
        z = x - float(offset)
        slope = float(q / p) * z ** float(q / p - 1) - float(k / p) * z ** float(1 / p - 1)
        return math.hypot(1, slope)

    parametric = gauss_kronrod(parametric_speed, math.sqrt(start_sq), math.sqrt(end_sq))
    cartesian = gauss_kronrod(cartesian_length_factor, float(lo), float(hi))
    gap = relative_gap(parametric, cartesian)
    need(gap < 1e-12, "d: parametric and Cartesian arc length agree")
    need(q * offset + k == 5 and p**2 == 4, "d1: equivalent expanded numerator and denominator")

    integral = r"\int_{\frac{3}{2}}^2\sqrt{1+\left(\frac{3(x-1)-2}{2\sqrt{x-1}}\right)^2}\,dx"
    interval = r"\frac{1}{\sqrt{2}}\leq t\leq 1"
    need(
        part["answer"]
        == {"text": rf"\(L={integral}\). The segment is traced once for \({interval}\)."},
        "d: key",
    )
    _solution(
        part,
        "x=t^2+1",
        "[0,1]",
        r"t=\sqrt{x-1}",
        r"t=\frac{1}{\sqrt{2}}",
        "t=1",
        r"ds=\sqrt{(2t)^2+(3t^2-2)^2}\,dt",
        r"dx=2t\,dt",
        "2t>0",
        r"ds=\sqrt{1+\left(\frac{3t^2-2}{2t}\right)^2}\,dx",
        r"t=\sqrt{x-1}",
        f"L={integral}",
    )
    d1, d2 = part["rubric"]
    _examples(
        d1,
        (r"\int_{\frac{3}{2}}^2\sqrt{1+\frac{(3x-5)^2}{4(x-1)}}\,dx",),
        (r"\int_{\frac{1}{\sqrt{2}}}^1\sqrt{(2t)^2+(3t^2-2)^2}\,dt",),
    )
    _examples(
        d2,
        (
            "x=t^2+1",
            r"t\geq0",
            r"t=\sqrt{x-1}",
            r"\frac{1}{\sqrt{2}}",
            "1",
            r"ds=\sqrt{1+(dy/dx)^2}\,dx",
            r"dy/dx=\frac{3t^2-2}{2t}",
        ),
        (),
    )
    need("the integrand is speed" in d2["examples"]["not_earning"]["response"], "d2: speed example")
    _follow(d2, "d1", "carried slope arithmetic error", "endpoint mapping and arc length rule")
    return record(
        "structural",
        "arc-length-x-integral",
        ["parametric-speed-change-of-variable", "cartesian-graph-arc-length"],
        agreement_text(gap),
    )


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    need(item["id"] == ID, "unexpected item ID")
    base = _form_items(ID)
    values = values_of(item, SHARED, PARTS, base=base)
    need(values == PARAMS, "frozen prompt parameters")
    need(
        item["stem"] == [{"type": "paragraph", "text": render_binding(CURVE, values)}],
        "shared stem must match its binding",
    )
    form, errors = bc_blueprint.load_form(Path("blueprints/calculus-bc/bc-5.yaml"))
    need(form is not None and not errors, "failed to read the frozen blueprint")
    plan = next(question for question in form["frq"] if question["id"] == ID)
    output = {}
    for part, check_part in zip(
        item["parts"], (_check_a, _check_b, _check_c, _check_d), strict=True
    ):
        letter = part["part"]
        need(part["stem"] == [{"type": "paragraph", "text": PARTS[letter][0]}], f"{letter}: stem")
        method = METHODS[letter]
        need(
            [entry["name"] for entry in part["methods"]] == [method]
            and all(point["methods"] == [method] for point in part["rubric"]),
            f"{letter}: rubric method links",
        )
        output[f"{ID}/{letter}"] = check_part(part, values)
    problems = bc_frq.check_frq(item, plan, base)
    need(not problems, "\n".join(map(str, problems)))
    return output


def records() -> dict[str, dict[str, Any]]:
    return check(load(ID))


def test_current_item_recomputes() -> None:
    found = records()
    assert list(found) == [f"{ID}/{letter}" for letter in "abcd"]
    assert [result["kind"] for result in found.values()] == [
        "exact",
        "exact",
        "structural",
        "structural",
    ]


def test_changed_parameter_rejected() -> None:
    item = load(ID)
    item["params"]["y_linear"] = 3
    with pytest.raises(CheckFailure, match="binding"):
        check(item)

    # Even a consistent edit to the visible stem and its bound value must fail.
    item["stem"][0]["text"] = item["stem"][0]["text"].replace("t^3-2t", "t^3-3t")
    with pytest.raises(CheckFailure, match="frozen prompt parameters"):
        check(item)


@pytest.mark.parametrize(
    "letter,path,replacement,message",
    [
        ("a", ("task",), r"Find \(dy/dx\) at \(t=1\).", "not a phrase of the stem"),
        ("a", ("rubric", 1, "depends", "rule"), "requires", "a2: follow-through"),
        ("b", ("answer", "value"), "9/4", "b: key"),
        ("b", ("rubric", 1, "examples", "earning", "response"), r"\(9/4\).", "b2: earning"),
        ("c", ("answer", "text"), r"\(\frac{14}{15}\).", "c: key"),
        (
            "c",
            ("rubric", 2, "examples", "earning", "response"),
            r"\(\int_0^1 2t^4\,dt=[2t^5]_0^1+\int_0^1 8t^4\,dt=\frac{2}{5}\).",
            "c3: earning",
        ),
        ("d", ("slot", "seconds"), 179, "seconds"),
        ("d", ("params", "d_x_lower_num"), 4, "binding"),
        ("d", ("answer", "text"), r"\(\int_0^1\sqrt{(2t)^2+(3t^2-2)^2}\,dt\).", "d: key"),
    ],
)
def test_mutations_rejected(
    letter: str, path: tuple[str | int, ...], replacement: Any, message: str
) -> None:
    item = load(ID)
    target = part_of(item, letter)
    for field in path[:-1]:
        target = target[field]
    target[path[-1]] = replacement
    with pytest.raises(CheckFailure, match=message):
        check(item)


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
