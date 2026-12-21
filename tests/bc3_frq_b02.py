"""Author-side checks for Luna's BC-3 warehouse ladder free response."""

from __future__ import annotations

from fractions import Fraction
from math import isqrt
from pathlib import Path
from typing import Any

import yaml
from apcy import bc_figures, bc_frq, bc_items
from apcy.blueprint import schema_violations
from bc_machine_bc1 import record
from bc_machine_forms import _form_items, bound, load, need
from bc_machine_frq import PartConstants, values_of

ID = "bc-3-frq-b-q02"
BASE = _form_items(ID)
SCENARIO = {
    "setting": "warehouse loading bay",
    "objects": ["extension ladder", "vertical wall", "level concrete floor"],
}
SETTING = (
    "At a warehouse loading bay, an extension ladder of fixed length <<ladder_length>> feet "
    "leans against a vertical wall that meets a level concrete floor at a right angle. The ladder "
    "stays in a vertical plane perpendicular to the wall, with its foot on the floor and its top "
    "on the wall."
)
VARIABLES = (
    r"Let \(t\) be time in seconds, \(x\) the horizontal distance of the foot from the wall "
    r"in feet, and \(y\) the height of the top above the floor in feet."
)
INSTANT = (
    "At the instant shown, the foot is <<foot_distance>> feet from the wall and is moving away "
    "from it at <<foot_speed>> feet per second. The diagram is not to scale."
)
SHARED = [
    bound("stem", SETTING, "0"),
    bound("stem", VARIABLES, "1"),
    bound("stem", INSTANT, "1"),
    bound("figure", "A", "segments.floor.from"),
    bound("figure", "B", "segments.floor.to"),
    bound("figure", "<<foot_distance>> ft", "segments.floor.label"),
    bound("figure", "A", "segments.wall.from"),
    bound("figure", "C", "segments.wall.to"),
    bound("figure", "y", "segments.wall.label"),
    bound("figure", "B", "segments.ladder.from"),
    bound("figure", "C", "segments.ladder.to"),
    bound("figure", "<<ladder_length>> ft", "segments.ladder.label"),
]
A_TASK = (
    "Find the signed rate of change of the ladder top's height with respect to time "
    "at the instant shown"
)
B_START = "Estimate the change in the ladder top's height when the foot moves from "
C_START = (
    "Is the ladder top's height as a function of foot distance concave up or concave down for "
)
D_TASK = "describe how fast and in what direction the route length is changing"
PARTS: PartConstants = {
    "a": (A_TASK, [bound("stem", A_TASK + ". Show your work and include units.")]),
    "b": (
        B_START + "9 feet to 9.2 feet from the wall",
        [
            bound(
                "stem",
                B_START + "<<foot_distance>> feet to <<later_distance>> feet from the wall. "
                "Use a linear approximation at the shown position, show your work, "
                "and give your estimate in feet.",
            )
        ],
    ),
    "c": (
        C_START + r"\(0 < x < 15\)",
        [
            bound(
                "stem",
                C_START + r"\(<<lower_distance>> < x < <<ladder_length>>\)? Justify your answer.",
            )
        ],
    ),
    "d": (
        D_TASK,
        [
            bound(
                "stem",
                "The route from the foot to the wall along the floor and then up the wall "
                "to the top has length \\(x+y\\). At the instant shown, "
                + D_TASK
                + ". Justify your answer from the two motions and include units.",
            )
        ],
    ),
}


def _exact_root(square: Fraction) -> Fraction:
    root = Fraction(isqrt(square.numerator), isqrt(square.denominator))
    need(root > 0 and root**2 == square, "the shown height must have a positive rational root")
    return root


def _tex(value: Fraction) -> str:
    sign = "-" if value < 0 else ""
    return rf"{sign}\frac{{{abs(value.numerator)}}}{{{value.denominator}}}"


def _figure(item: dict[str, Any], base: Path, x: Fraction, height: Fraction) -> None:
    # The common checker verifies the canonical SVG and both descriptions against the spec.
    spec = bc_figures.load_spec(base / item["figure"]["spec"])
    need(spec["title"] == "Ladder against the loading-bay wall", "use a descriptive figure title")
    vertices = spec["vertices"]
    need(set(vertices) == {"A", "B", "C"}, "use only the right triangle's three vertices")
    a, b, c = (vertices[name] for name in "ABC")
    run = Fraction(str(b["x"])) - Fraction(str(a["x"]))
    rise = Fraction(str(c["y"])) - Fraction(str(a["y"]))
    need(
        a["y"] == b["y"] and a["x"] == c["x"] and run > 0 and rise > 0,
        "the floor runs right, the wall runs up, and they meet at A",
    )
    need(rise * x != run * height, "the diagram must not encode the unlabeled height to scale")


def _check_part(
    part: dict[str, Any],
    answer: dict[str, str],
    work: tuple[str, ...],
    examples: dict[str, tuple[str, str]],
    criteria: dict[str, str],
) -> None:
    letter = part["part"]
    need(part["answer"] == answer, f"{letter}: reference answer does not match the recomputation")
    solution = " ".join(block.get("text", block.get("tex", "")) for block in part["solution"])
    need(all(step in solution for step in work), f"{letter}: missing or changed solution steps")
    points = {point["id"]: point for point in part["rubric"]}
    need(list(points) == list(examples), f"{letter}: missing or changed rubric points")
    for point_id, (earning, not_earning) in examples.items():
        point = points[point_id]
        need(criteria[point_id] in point["earns"], f"{point_id}: changed earning criterion")
        calibration = point["examples"]
        need(
            calibration["earning"]["response"] == earning
            and calibration["not_earning"]["response"] == not_earning,
            f"{point_id}: calibration responses differ from the checked scoring examples",
        )


def _check_dependencies(parts: dict[str, dict[str, Any]]) -> None:
    dependencies = {
        "a2": ("requires", "a1"),
        "a3": ("follows", "a2"),
        "b2": ("follows", "b1"),
        "c2": ("requires", "c1"),
    }
    units = {"a3": "feet per second", "b2": "feet", "d2": "feet per second"}
    for part in parts.values():
        for point in part["rubric"]:
            point_id = point["id"]
            expected = None
            if point_id in dependencies:
                rule, prior = dependencies[point_id]
                expected = {"rule": rule, "point": prior}
            need(point.get("depends") == expected, f"{point_id}: wrong scoring dependency")
            need(point.get("units") == units.get(point_id), f"{point_id}: wrong scoring units")


def _check_math(
    parts: dict[str, dict[str, Any]], v: dict[str, Fraction], height: Fraction
) -> dict[str, dict[str, Any]]:
    length, x, speed = (v[key] for key in ("ladder_length", "foot_distance", "foot_speed"))
    later, lower = v["later_distance"], v["lower_distance"]
    delta = later - x

    # Method 1: differentiate x² + y² = L² to get a spatial slope, then use the chain rule
    # for the rate and the tangent slope times the displacement for the estimate.
    slope = -x / height
    rate = slope * speed
    change = slope * delta

    # Method 2: use x + speed*s as a path with the given instantaneous horizontal rate.
    # Rationalizing the height difference and dividing by s gives numerator
    # -2*x*speed - speed²*s. As s tends to zero, the denominator tends to twice
    # the positive height, computed here from the factored radicand.
    secant_limit = -(2 * x * speed) / (2 * _exact_root((length - x) * (length + x)))
    elapsed = delta / speed  # Time to cover the displacement on this auxiliary path.
    need(rate == secant_limit < 0, "a: the implicit derivative and time secant limit disagree")
    need(change == secant_limit * elapsed < 0, "b: the spatial and temporal estimates disagree")

    # The explicit second derivative has negative constant numerator -L² and positive
    # denominator on 0 < x < L. At the given position cross-check by differentiating
    # x + y*y' = 0 once more: 1 + (y')² + y*y'' = 0.
    second_numerator = -(length**2)
    need(
        lower == 0 and second_numerator / height**3 == -(1 + slope**2) / height < 0,
        "c: the second derivative must be negative on the stated physical interval",
    )
    num = bc_items.number_text
    vertical = rf"\frac{{dy}}{{dt}}=-\frac{{{x}}}{{{height}}}({speed})={_tex(rate)}"
    constraint = rf"x^2+y^2={length}^2"
    time_equation = r"2x\frac{dx}{dt}+2y\frac{dy}{dt}=0"
    tangent = rf"h'({x})=-\frac{{{x}}}{{{height}}}={_tex(slope)}"
    linear_estimate = rf"\Delta y\approx\left({_tex(slope)}\right)({num(delta)})={num(change)}"
    wrong_increment = (
        rf"\Delta y\approx\left({_tex(slope)}\right)({num(later)})={num(slope * later)}"
    )
    radicand = rf"{length**2}-x^2"
    second = rf"h''(x)=-\frac{{{length**2}}}{{({radicand})^{{3/2}}}}"
    interval = rf"\({lower}<x<{length}\)"
    sign_argument = rf"\({radicand}>0\)"
    route_rate = speed + rate
    motion = f"The route length is increasing at {num(route_rate)} feet per second."

    _check_part(
        parts["a"],
        {
            "text": rf"The signed vertical rate is \({_tex(rate)}\) feet per second.",
            "value": str(rate),
        },
        (constraint, rf"y=\sqrt{{{length}^2-{x}^2}}={height}", time_equation, vertical),
        {
            "a1": (rf"\({constraint}\)", rf"\(x+y={length}\)"),
            "a2": (
                rf"\({constraint}\), so \({time_equation}\).",
                rf"\({constraint}\), so \(2x+2y=0\).",
            ),
            "a3": (
                rf"\({vertical}\) feet per second.",
                rf"\(\frac{{dy}}{{dt}}={_tex(-rate)}\) feet per second.",
            ),
        },
        {"a1": constraint, "a2": time_equation, "a3": rf"\({_tex(rate)}\) feet per second"},
    )
    _check_part(
        parts["b"],
        {
            "text": rf"The estimated change in height is \({num(change)}\) feet.",
            "value": num(change),
        },
        (
            rf"h(x)=\sqrt{{{length}^2-x^2}}",
            rf"h'(x)=-\frac{{x}}{{\sqrt{{{length}^2-x^2}}}}",
            tangent,
            rf"\Delta y\approx h'({x})({num(later)}-{x})"
            rf"=\left({_tex(slope)}\right)({num(delta)})={num(change)}",
            f"descend by {num(-change)} feet",
        ),
        {
            "b1": (rf"\({tangent}\)", rf"\(h'({x})={speed}\)"),
            "b2": (
                rf"\({linear_estimate}\) feet.",
                rf"\({wrong_increment}\) feet.",
            ),
        },
        {"b1": rf"h'({x})={_tex(slope)}", "b2": rf"\({num(change)}\) feet"},
    )
    _check_part(
        parts["c"],
        {
            "text": f"The height is concave down on {interval} because its second derivative "
            "with respect to foot distance is negative throughout that interval."
        },
        (
            rf"h(x)=\sqrt{{{radicand}}}",
            second,
            rf"For {interval}, {sign_argument}, so \(h''(x)<0\) throughout the interval "
            "and the height function is concave down.",
        ),
        {
            "c1": (rf"\({second}\)", rf"\({second.replace('=-', '=')}\)"),
            "c2": (
                rf"{sign_argument} for {interval}, so \(h''(x)<0\) and the height function "
                "is concave down.",
                rf"\(h''({x})<0\), so the height function is concave down for {interval}.",
            ),
        },
        {
            "c1": second,
            "c2": f"throughout {interval} and concludes that the height function is concave down",
        },
    )
    _check_part(
        parts["d"],
        {"text": motion},
        (
            f"The foot moves away from the wall at {num(speed)} feet per second, so the floor part "
            f"of the route is increasing at {num(speed)} feet per second. From the fixed ladder "
            f"constraint, the top moves down at {num(-rate)} feet per second, so the wall part is "
            f"changing at negative {num(-rate)} feet per second.",
            "Adding the two rates gives",
            f"={num(route_rate)}\\) feet per second, so the route length is increasing",
        ),
        {
            "d1": (
                "The floor portion increases at 2 feet per second and the wall portion "
                "decreases at 2 feet per second, "
                "so their sum is zero and the route length is momentarily stationary.",
                "The floor portion increases at 2 feet per second and the wall portion "
                "decreases at 1.5 feet per second, "
                "so the route length is decreasing.",
            ),
            "d2": (
                "I calculate a route-length rate of +0.5 feet per second, so the route length "
                "changes at a speed of 0.5 feet per second.",
                "I calculate a route-length rate of +0.5 feet per second, so the route length "
                "changes at a speed of 0.5 feet.",
            ),
        },
        {
            "d1": (
                "Interprets the sign of the route-length rate calculated from the two signed "
                "component rates consistently"
            ),
            "d2": (
                "Gives the magnitude of the route-length rate calculated from the two signed "
                "component rates"
            ),
        },
    )
    return {
        f"{ID}/a": record(
            "exact", str(rate), ["implicit-time-derivative", "time-secant-limit"], "0"
        ),
        f"{ID}/b": record(
            "exact",
            num(change),
            ["spatial-tangent-change", "time-secant-limit-times-elapsed-time"],
            "0",
        ),
        f"{ID}/c": record("none"),
        f"{ID}/d": record("none"),
    }


def check(item: dict[str, Any], *, base: Path = BASE) -> dict[str, dict[str, Any]]:
    need(
        item.get("id") == ID and item.get("scenario") == SCENARIO,
        "retain the item and its scenario",
    )
    problems = schema_violations(base / f"{ID}.yaml", "bc-frq", item)
    need(not problems, "; ".join(f"{p.where}: {p.measured}" for p in problems))
    blueprint = yaml.safe_load(Path("blueprints/calculus-bc/bc-3.yaml").read_text(encoding="utf-8"))
    plan = next(slot for slot in blueprint["frq"] if slot["id"] == ID)
    problems = bc_frq.check_frq(item, plan, base)
    need(not problems, "; ".join(f"{p.where}: {p.measured}" for p in problems))
    values = values_of(item, SHARED, PARTS, base=base)

    paragraphs = [
        bc_items.render_binding(template, values)
        for template in (SETTING, VARIABLES + " " + INSTANT)
    ]
    need(
        bc_items.stem_units(item) == list(zip(("0", "1"), paragraphs, strict=True)),
        "the shared prompt must retain the geometry, variable roles and data",
    )
    parts = {part["part"]: part for part in item["parts"]}
    for letter, part in parts.items():
        prompt = bc_items.render_binding(PARTS[letter][1][0][2], values)
        need(bc_items.stem_units(part) == [("0", prompt)], f"{letter}: unbound prompt text")

    x, later = values["foot_distance"], values["later_distance"]
    length, speed = values["ladder_length"], values["foot_speed"]
    need(0 < x < later < length and speed > 0, "the foot moves outward within the ladder's reach")
    height = _exact_root(length**2 - x**2)
    _figure(item, base, x, height)
    _check_dependencies(parts)
    return _check_math(parts, values, height)


def records() -> dict[str, dict[str, Any]]:
    return check(load(ID))


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
