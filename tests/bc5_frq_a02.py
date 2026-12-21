"""Recompute the BC-5 polar-motion answers and replay the authored calculator paths."""

from __future__ import annotations

import math
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
from apcy import bc_calc_expr, bc_frq, bc_items
from apcy.yamlio import load_yaml
from bc_machine_bc1 import num, record
from bc_machine_forms import CheckFailure, _form_items, bound, load, need, spec_of
from bc_machine_frq import PartConstants, decimal_part, follow, part_of, values_of
from bc_machine_lib import derivative, gauss_kronrod, round_half

ID = "bc-5-frq-a-q02"
BASE = _form_items(ID)
BLUEPRINT = Path("blueprints/calculus-bc/bc-5.yaml")
PROMPT = (
    r"The graph shows the path of a particle whose polar coordinates are "
    r"\(r(t)=<<r_base>>+\cos(<<phase>>t^<<power>>)\) and \(\theta(t)=t\) for "
    r"\(<<t_start>>\le t\le <<t_end>>\). "
    r"The radius is measured in meters and time \(t\) is measured in seconds. Use radians."
)
RADIUS = "<<r_base>>+cos(<<phase>>*x^<<power>>)"
RADIAL_RATE = "-<<power>>*<<phase>>*x*sin(<<phase>>*x^<<power>>)"
SLOPE = f"({RADIAL_RATE}*sin(x)+({RADIUS})*cos(x))/({RADIAL_RATE}*cos(x)-({RADIUS})*sin(x))"
AREA_DENSITY = f"({RADIUS})^2/2"
SHARED = [
    bound("stem", PROMPT),
    bound("figure", RADIUS, "polar.expr"),
    bound("figure", "<<t_start>>", "polar.theta.0"),
    bound("figure", "<<t_end>>", "polar.theta.1"),
    bound("figure", "r = <<r_base>> + cos(<<phase>>θ²)", "polar.label"),
]
TASKS = {
    "a": r"Find the y-intercept of the tangent line at \(t=<<a_time>>\), in meters",
    "b": "Find the area in square meters of the region bounded by the plotted arc and the radii "
    "to its endpoints",
    "c": r"Find by how much the particle’s speed exceeds the magnitude "
    r"of its radial rate at \(t=<<c_time>>\), in meters per second",
    "d": "Does the curve have a vertical tangent at any interior point of the path?",
}
SETUP_3 = ". Show your setup and give your answer to three decimal places."
PROMPTS = {
    "a": TASKS["a"] + ". Show your setup and give your answer to three decimal places.",
    "b": TASKS["b"] + SETUP_3,
    "c": TASKS["c"]
    + ". Show your method, include units, and give your answer to three decimal places.",
    "d": TASKS["d"] + " Justify your answer.",
}
PATHS = {"a": SLOPE, "b": AREA_DENSITY, "c": RADIUS}


def _inputs(item: dict[str, Any]) -> dict[str, Fraction]:
    plan = next(slot for slot in load_yaml(BLUEPRINT)["frq"] if slot["id"] == ID)
    problems = bc_frq.check_frq(item, plan, BASE)
    need(not problems, " ".join(f"{p.where}: {p.measured}" for p in problems))
    shared = bc_items.param_values(item)
    need(
        item["stem"]
        == [
            {"type": "paragraph", "text": bc_items.render_binding(PROMPT, shared)},
            {"type": "figure"},
        ],
        "shared polar coordinates, time, units and figure",
    )
    parts: PartConstants = {}
    for letter, task in TASKS.items():
        part = part_of(item, letter)
        params = bc_frq.visible_params(item, part)
        expected = bc_items.render_binding(PROMPTS[letter], params)
        need(
            part["stem"] == [{"type": "paragraph", "text": expected}],
            f"{letter}: exact student task",
        )
        bindings = [bound("stem", PROMPTS[letter])]
        if letter in PATHS:
            bindings.append(bound("path", PATHS[letter]))
        parts[letter] = bc_items.render_binding(task, params), bindings
    return values_of(item, SHARED, parts, base=BASE)


def _contains(text: str, fragments: tuple[str, ...], where: str) -> None:
    need(all(fragment in text for fragment in fragments), f"{where}: expected {fragments}")


def _work(part: dict[str, Any], *fragments: str) -> None:
    text = " ".join(block.get("tex", block.get("text", "")) for block in part["solution"])
    _contains(text, fragments, f"{part['part']}: worked solution")


def _examples(
    point: dict[str, Any], earning: tuple[str, ...], not_earning: tuple[str, ...]
) -> None:
    for category, fragments in (("earning", earning), ("not_earning", not_earning)):
        response = point["examples"][category]["response"]
        _contains(response, fragments, f"{point['id']}: {category} example")


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    need(item["id"] == ID, "item ID")
    inputs = _inputs(item)
    base, phase, power = (float(inputs[key]) for key in ("r_base", "phase", "power"))
    lo, hi, ta, tc = (float(inputs[key]) for key in ("t_start", "t_end", "a_time", "c_time"))
    need(lo == 0 < ta < hi and lo < tc < hi, "evaluation times in the open interval")
    need(power == 2 and phase > 0 and base > 1, "quadratic phase and positive radius")
    a, b, c, d = (part_of(item, letter) for letter in "abcd")

    def radius(t: float) -> float:
        return base + math.cos(phase * t**power)

    def radial_rate(t: float) -> float:
        return -phase * power * t ** (power - 1) * math.sin(phase * t**power)

    def x(t: float) -> float:
        return radius(t) * math.cos(t)

    def y(t: float) -> float:
        return radius(t) * math.sin(t)

    def path(letter: str, op: str, **arguments: str) -> tuple[Callable[[float], float], str]:
        step = follow(part_of(item, letter), op, bc_items.render_binding(PATHS[letter], inputs))
        for key, argument in arguments.items():
            need(step.get(key) == argument, f"{letter}: calculator {key}")
        return bc_calc_expr.compile_expr(step["expr"]), step["reads"]

    for mark, t in zip(spec_of(item)["points"], (lo, hi), strict=True):
        need(
            mark["mark"] == "filled"
            and float(mark["theta"]) == t
            and math.isclose(mark["r"], radius(t), abs_tol=1e-12),
            "figure: marked endpoint agrees with the polar path",
        )

    ca, sa = math.cos(ta), math.sin(ta)
    ra, rpa = radius(ta), radial_rate(ta)
    dx, dy = rpa * ca - ra * sa, rpa * sa + ra * ca
    need(dx != 0, "a: nonzero horizontal derivative")
    slope = dy / dx
    intercept = y(ta) - slope * x(ta)
    finite_difference_intercept = y(ta) - derivative(y, ta) / derivative(x, ta) * x(ta)
    ca3, sa3, ra3, rpa3 = map(round_half, (ca, sa, ra, rpa))
    dx3 = round_half(rpa3 * ca3 - ra3 * sa3)
    dy3 = round_half(rpa3 * sa3 + ra3 * ca3)
    premature_slope = round_half(round_half(ra * sa) - round_half(dy3 / dx3) * round_half(ra * ca))
    a_record = decimal_part(
        a,
        intercept,
        finite_difference_intercept,
        ["polar-slope-and-line-intercept", "cartesian-position-difference-quotient-and-line"],
        premature_slope,
    )
    evaluate, reads = path("a", "evaluate", at=num(inputs["a_time"]))
    need(math.isclose(evaluate(ta), slope, abs_tol=1e-12), "a: evaluated polar slope")
    need(
        math.isclose(ra * sa - evaluate(ta) * ra * ca, intercept, abs_tol=1e-12),
        "a: tangent line intercept",
    )
    need(
        reads
        == (
            f"The slope is approximately {slope:.9f}. Using the point at t = 0.66 "
            f"gives a y-intercept of {intercept:.9f} meters."
        ),
        "a: calculator readout",
    )

    def polygon_area(cells: int) -> float:
        # The closing edges go to the pole, so their contributions to the shoelace sum are zero.
        times = [lo + (hi - lo) * i / cells for i in range(cells + 1)]
        points = [(x(t), y(t)) for t in times]
        return (
            math.fsum(
                u * v2 - u2 * v for (u, v), (u2, v2) in zip(points[:-1], points[1:], strict=True)
            )
            / 2
        )

    area = gauss_kronrod(lambda t: radius(t) ** 2 / 2, lo, hi)
    extrapolated_area = (4 * polygon_area(4096) - polygon_area(2048)) / 3
    b_record = decimal_part(
        b,
        area,
        extrapolated_area,
        ["quadrature-of-polar-area", "extrapolated-cartesian-shoelace-area"],
        None,
    )
    integrand, reads = path(
        "b", "integral", **{"from": num(inputs["t_start"]), "to": num(inputs["t_end"])}
    )
    need(
        math.isclose(gauss_kronrod(integrand, lo, hi), area, abs_tol=1e-12),
        "b: calculator integral",
    )
    need(reads == f"The area is approximately {area:.9f} square meters.", "b: calculator readout")

    rc, rpc = radius(tc), radial_rate(tc)
    speed = math.hypot(rpc, rc)
    difference_speed = speed - abs(rpc)
    cartesian_difference_speed = math.hypot(derivative(x, tc), derivative(y, tc)) - abs(
        derivative(radius, tc)
    )
    premature_speed = round_half(
        round_half(math.hypot(round_half(rpc), round_half(rc))) - abs(round_half(rpc))
    )
    c_record = decimal_part(
        c,
        difference_speed,
        cartesian_difference_speed,
        ["orthogonal-polar-components", "cartesian-position-difference-magnitude"],
        premature_speed,
    )
    radius_entry, reads = path("c", "derivative", at=num(inputs["c_time"]))
    path_rate = derivative(radius_entry, tc, h=0.002)
    need(
        math.isclose(path_rate, rpc, abs_tol=1e-10)
        and math.isclose(
            math.hypot(path_rate, radius_entry(tc)) - abs(path_rate),
            difference_speed,
            abs_tol=1e-10,
        ),
        "c: calculator derivative and speed excess",
    )
    need(
        reads
        == (
            f"The radial derivative is approximately {rpc:.9f} meters per second and "
            f"the speed is {speed:.9f} meters per second. Their difference in "
            f"magnitudes is {difference_speed:.9f} meters per second."
        ),
        "c: calculator readout and units",
    )

    # The phase is in (0, pi) and the angle in the first quadrant throughout the
    # interior, so r'<0, cos(t)>0 and -r*sin(t)<0. Both terms of x' are negative.
    end_phase = inputs["phase"] * inputs["t_end"] ** inputs["power"]
    need(0 < end_phase < math.pi and hi < math.pi / 2, "d: signs on the full angular interval")
    conclusion = (
        "No. The horizontal coordinate derivative is strictly negative "
        "throughout the open interval."
    )
    need(d["answer"]["text"] == conclusion, "d: editorial conclusion about vertical tangents")

    slope_key, area_key, speed_key = (row["rounded"] for row in (a_record, b_record, c_record))
    for part, answer, setup in (
        (a, rf"The y-intercept is approximately \({slope_key}\) meters.", "a2"),
        (b, rf"The area is approximately \({area_key}\) square meters.", "b1"),
        (
            c,
            rf"The speed exceeds the magnitude of the radial rate by approximately "
            rf"\({speed_key}\) meters per second.",
            "c1",
        ),
    ):
        need(part["answer"]["text"] == answer, f"{part['part']}: displayed key")
        need(
            part["rubric"][-1]["depends"] == {"rule": "requires", "point": setup},
            f"{part['part']}: the result requires the correct setup",
        )

    k, n, offset = (num(inputs[key]) for key in ("phase", "power", "r_base"))
    radius_tex = rf"{offset}+\cos({k}t^{n})"
    radial_tex = rf"r'(t)=-{num(inputs['phase'] * inputs['power'])}t\sin({k}t^{n})"
    quotient = r"\frac{r'(t)\sin t+r(t)\cos t}{r'(t)\cos t-r(t)\sin t}"
    area_tex = rf"\int_{{{num(inputs['t_start'])}}}^{{{num(inputs['t_end'])}}}({radius_tex})^2"
    at = num(inputs["c_time"])
    speed_tex = rf"\sqrt{{(r'({at}))^2+({offset}+\cos({k}({at})^{n}))^2}}-|r'({at})|"
    radial_sign = rf"0<{k}t^{n}<{num(end_phase)}<\pi"
    angle_sign = rf"0<t<{num(inputs['t_end'])}<\pi/2"
    horizontal = r"r'(t)\cos t-r(t)\sin t<0"

    point_text = rf"(x,y)\approx({x(ta):.9f},{y(ta):.9f})"
    _work(
        a,
        radial_tex,
        quotient,
        f"{dx:.9f}",
        f"{dy:.9f}",
        point_text,
        f"{intercept:.9f}",
        slope_key,
    )
    _work(b, r"\frac12" + area_tex, f"{area:.9f}", area_key, "square meters")
    _work(
        c,
        speed_tex,
        f"{rpc:.9f}",
        f"{rc:.9f}",
        f"{difference_speed:.9f}",
        speed_key,
        "meters per second",
    )
    _work(
        d,
        radial_sign,
        radial_tex + "<0",
        angle_sign,
        r"r(t)\ge 1>0",
        horizontal,
        "no interior vertical tangent",
    )

    a1, a2, a3 = a["rubric"]
    b1, b2 = b["rubric"]
    c1, c2 = c["rubric"]
    d1, d2 = d["rubric"]
    need(c2["units"] == "meters per second", "c2: units")
    need(r"\frac12" + area_tex in b1["setup"], "b1: full polar area setup")
    rates = (radial_tex, f"{dx:.6f}", f"{dy:.6f}")
    _examples(a1, (quotient,), (r"y(t)/x(t)=\tan t",))
    _examples(a2, rates, (rf"r'(t)=-{k}\sin({k}t^{n})",))
    _examples(a3, rates + (slope_key, point_text), ("slope, not the y-intercept",))
    need(
        "equivalent exact evaluated expression" in a3["earns"]
        and "stops at the derivative setup" in a3["not_earned"],
        "a3: distinguish an evaluated equivalent from setup alone",
    )
    _examples(b1, (r"\frac12" + area_tex,), (r"\(" + area_tex,))
    _examples(b2, (r"\frac12" + area_tex, area_key), (f"{area:.2f}",))
    need(
        "equivalent exact evaluated value" in b2["earns"]
        and "leaves the integral unevaluated" in b2["not_earned"],
        "b2: distinguish an evaluated equivalent from setup alone",
    )
    _examples(c1, (speed_tex, r"\theta'(t)=1"), (rf"\lvert r'({at})\rvert",))
    _examples(
        c2,
        (f"{speed:.9f}", f"{difference_speed:.9f}", speed_key, "meters per second"),
        (f"{rpc:.3f}", f"{rc:.3f}", "4.102", "meters per second"),
    )
    need(
        "equivalent exact evaluated expression" in c2["earns"]
        and "leaves the derivative setup unevaluated" in c2["not_earned"],
        "c2: distinguish an evaluated equivalent from setup alone",
    )
    _examples(d1, (radial_sign, radial_tex + "<0"), (rf"{k}t^{n}>0", "for any positive"))
    _examples(
        d2,
        (angle_sign, r"r(t)\ge 1>0", r"dx/dt<0", "no interior vertical tangent"),
        ("because", "r'(t)<0"),
    )

    return {
        f"{ID}/a": a_record,
        f"{ID}/b": b_record,
        f"{ID}/c": c_record,
        f"{ID}/d": record("none"),
    }


def records() -> dict[str, dict[str, Any]]:
    return check(load(ID))


def test_records_cover_all_parts() -> None:
    rows = records()
    assert {key: row["kind"] for key, row in rows.items()} == {
        f"{ID}/a": "numeric",
        f"{ID}/b": "numeric",
        f"{ID}/c": "numeric",
        f"{ID}/d": "none",
    }
    assert all(rows[f"{ID}/{p}"]["calc_path"] == "pending" for p in "abc")


@pytest.mark.parametrize("param", ["r_base", "phase", "power", "t_start", "t_end"])
def test_rejects_unbound_shared_input_change(param: str) -> None:
    item = load(ID)
    item["params"][param] = 7
    with pytest.raises(CheckFailure, match="binding"):
        check(item)


def test_rejects_changed_speed_time_with_old_key() -> None:
    item = load(ID)
    part = part_of(item, "c")
    part["params"]["c_time"] = "0.92"
    part["stem"][0]["text"] = part["stem"][0]["text"].replace("0.91", "0.92")
    part["task"] = part["task"].replace("0.91", "0.92")
    part["calculator_path"][0]["at"] = "0.92"
    with pytest.raises(CheckFailure, match="answer value"):
        check(item)


def test_rejects_stale_polar_point_coordinates() -> None:
    item = load(ID)
    solution = part_of(item, "a")["solution"][-1]
    solution["text"] = solution["text"].replace(
        r"(x,y)\approx(2.088667483,1.621025095)",
        r"(x,y)\approx(-2.115081,1.622)",
    )
    with pytest.raises(CheckFailure, match="worked solution"):
        check(item)


@pytest.mark.parametrize(("letter", "wrong"), [("a", "2.246"), ("b", "3.578"), ("c", "0.411")])
def test_rejects_coordinated_wrong_key_and_rubric(letter: str, wrong: str) -> None:
    item = load(ID)
    part = part_of(item, letter)
    point = part["rubric"][-1]
    old = part["answer"]["value"]
    part["answer"]["value"] = wrong
    part["answer"]["text"] = part["answer"]["text"].replace(old, wrong)
    point["rounding"]["accepted"] = [wrong]
    point["examples"]["earning"]["response"] = point["examples"]["earning"]["response"].replace(
        old, wrong
    )
    with pytest.raises(CheckFailure, match="answer value"):
        check(item)


@pytest.mark.parametrize(
    ("letter", "key", "wrong"),
    [
        ("a", "at", "0.67"),
        ("b", "to", "1.2"),
        ("c", "reads", "The radial derivative is approximately -3.627."),
    ],
)
def test_rejects_wrong_calculator_paths(letter: str, key: str, wrong: str) -> None:
    item = load(ID)
    part_of(item, letter)["calculator_path"][0][key] = wrong
    with pytest.raises(CheckFailure, match="calculator"):
        check(item)


def test_rejects_wrong_vertical_tangent_conclusion() -> None:
    item = load(ID)
    part_of(item, "d")["answer"]["text"] = "Yes. Every interior point has a vertical tangent."
    with pytest.raises(CheckFailure, match="editorial conclusion"):
        check(item)
