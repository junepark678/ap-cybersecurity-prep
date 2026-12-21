"""BC-4 FRQ B01 recomputations from the bound vertices and the rendered rate graph."""

from __future__ import annotations

import re
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy.bc_figures import describe_alt, describe_long, load_spec
from bc_machine_bc1 import record
from bc_machine_forms import CheckFailure, _form_items, bound, load, need
from bc_machine_frq import (
    PartConstants,
    drawn_polyline,
    midpoint_sum,
    part_of,
    piece_value,
    trapezoids,
    values_of,
)

ID = "bc-4-frq-b-q01"
BASE = _form_items(ID)
VERTEX_PARAMS = (
    ("start_time", "initial_rate"),
    ("first_time", "high_rate"),
    ("middle_time", "high_rate"),
    ("end_time", "final_rate"),
)
CONTEXT = (
    r"Water enters a storage tank at a rate of \(r(t)\) liters per minute, and no water "
    "leaves the tank during the time shown. In the graph, the horizontal coordinate is "
    r"time \(t\) in minutes, and the vertical coordinate is the inflow rate \(r(t)\). "
    r"Let \(V(t)\) be the volume in liters."
)
SHARED = [
    bound("stem", r"The tank contains <<start_volume>> liters at \(t=<<start_time>>\)."),
    *(
        bound("figure", f"<<{name}>>", f"curves.r.data.{index}.{axis}")
        for index, vertex in enumerate(VERTEX_PARAMS)
        for axis, name in enumerate(vertex)
    ),
    bound("figure", "r(t)", "curves.r.label"),
]
A_TASK = "Find the net change in the volume of water from"
B_TASK = "Find the volume in the tank at"
C_TASK = "Find the average inflow rate from"
D_TASK = r"Give the maximal open interval on which \(V\) is concave down."
PARTS: PartConstants = {
    "a": (
        A_TASK + r" \(t=0\) to \(t=5\).",
        [
            bound(
                "stem",
                A_TASK + r" \(t=<<start_time>>\) to \(t=<<middle_time>>\). "
                "Show how you use the graph, and include units.",
            ),
        ],
    ),
    "b": (
        B_TASK + r" \(t=7\), in liters.",
        [
            bound(
                "stem",
                B_TASK
                + r" \(t=<<volume_time>>\), in liters. Explain how you use the initial volume.",
            ),
        ],
    ),
    "c": (
        C_TASK + r" \(t=0\) to \(t=8\).",
        [
            bound(
                "stem",
                C_TASK + r" \(t=<<start_time>>\) to \(t=<<end_time>>\). "
                "Show your work and include units.",
            ),
        ],
    ),
    "d": (
        D_TASK,
        [
            bound("stem", D_TASK + " Justify your answer using the graph.", "0"),
            bound(
                "stem",
                r"Is the volume increasing or decreasing at \(t=<<interpret_time>>\)? "
                "Give its rate of change at that time, with units.",
                "1",
            ),
        ],
    ),
}


def _check_graph(
    item: dict[str, Any], vertices: list[tuple[Fraction, Fraction]], base: Path
) -> list[tuple[Fraction, Fraction]]:
    figure = item["figure"]
    spec = load_spec(base / figure["spec"])
    need(spec["describe"] == "vertices", "describe the data and preserve the calculation task")
    need(
        figure["alt"] == describe_alt(spec) and figure["long_description"] == describe_long(spec),
        "the accessible chart descriptions must match the specification",
    )

    drawn, frame, marks = drawn_polyline((base / figure["svg"]).read_text(encoding="utf-8"))
    need(drawn == vertices and marks == vertices, "the SVG and its marks must match the bound data")
    need(
        all(x % frame["step"] == 0 and y % frame["step"] == 0 for x, y in marks),
        "every marked vertex must lie on grid lines",
    )
    need(
        frame["step"] == 1
        and all(
            spec["window"]["x"][0] < x < spec["window"]["x"][1]
            and spec["window"]["y"][0] < y < spec["window"]["y"][1]
            for x, y in drawn
        ),
        "unit grid and visible margins are needed to read the plotted coordinates",
    )
    return drawn


def _check_editorial(
    part: dict[str, Any],
    vertices: list[tuple[Fraction, Fraction]],
    drawn: list[tuple[Fraction, Fraction]],
    time: Fraction,
) -> None:
    left, high = vertices[-2]
    right, low = vertices[-1]
    slopes = [
        (y1 - y0) / (x1 - x0) for (x0, y0), (x1, y1) in zip(vertices, vertices[1:], strict=False)
    ]
    need(slopes[0] > 0 and slopes[1] == 0 and slopes[2] < 0, "d: only the last segment falls")
    need(left < time < right, "d: the interpretation time must be inside the descending segment")
    rate = piece_value(drawn, time)
    need(rate == high + (time - left) * (low - high) / (right - left) > 0, "d: positive rate")
    interval = rf"\(({left},{right})\)"
    interpretation = f"At \\(t={time}\\) it is increasing at {rate} liters per minute."
    need(
        part["answer"] == {"text": f"The volume is concave down on {interval}. {interpretation}"},
        "d: expected the concavity interval and the positive rate with units",
    )
    relation, context = (block["text"] for block in part["solution"])
    need(
        r"\(V'=r\)" in relation
        and f"slope is negative only on {interval}" in relation
        and rf"\(r({time})={rate}\)" in context
        and f"increasing at {rate} liters per minute" in context,
        "d: the solution needs both the slope and the height of the graph",
    )
    d1, d2, d3 = part["rubric"]
    need(
        interval in d2["examples"]["earning"]["response"]
        and d3["units"] == "liters per minute"
        and f"increasing at {rate} liters per minute" in d3["examples"]["earning"]["response"]
        and all("depends" not in point for point in (d1, d2, d3)),
        "d: grade the relationship, interval reading, and rate interpretation independently",
    )


def check(item: dict[str, Any], *, base: Path = BASE) -> dict[str, dict[str, Any]]:
    need(item["id"] == ID, "unexpected item ID")
    values = values_of(item, SHARED, PARTS, base=base)
    initial_condition = (
        rf"The tank contains {values['start_volume']} liters at \(t={values['start_time']}\)."
    )
    need(item["stem"][0]["text"] == f"{CONTEXT} {initial_condition}", "tank and axis definitions")

    vertices = [(values[time], values[rate]) for time, rate in VERTEX_PARAMS]
    times = [x for x, _ in vertices]
    need(all(a < b for a, b in zip(times, times[1:], strict=False)), "the times must increase")
    need(all(y >= 0 for _, y in vertices), "this graph represents inflow only")
    drawn = _check_graph(item, vertices, base)
    start, first, middle, end = times
    volume_time = values["volume_time"]
    start_volume = values["start_volume"]
    need(middle < volume_time < end and start_volume > 0, "b: initial volume and interior target")

    # First compute geometric areas from the bound coordinates.
    change = trapezoids(vertices, start, middle)
    volume = start_volume + trapezoids(vertices, start, volume_time)
    average = trapezoids(vertices, start, end) / (end - start)

    # Independently sample the actual drawing at unit midpoints. The bounds and
    # joins are integer minutes, so no cell straddles a kink in the polyline.
    need(
        all(x.denominator == 1 for x in [*times, volume_time]),
        "the midpoint cells must align with every join and endpoint",
    )

    def sample(t: Fraction) -> Fraction:
        return piece_value(drawn, t)

    need(change == midpoint_sum(sample, start, middle, int(middle - start)), "a: independent area")
    need(
        volume == start_volume + midpoint_sum(sample, start, volume_time, int(volume_time - start)),
        "b: independent accumulated volume",
    )
    rates = [sample(Fraction(t) + Fraction(1, 2)) for t in range(int(start), int(end))]
    need(average == sum(rates) / len(rates), "c: independent weighted average")

    avg_tex = rf"\frac{{{average.numerator}}}{{{average.denominator}}}"
    answers = (
        f"The volume increases by {change} liters.",
        rf"The tank contains {volume} liters at \(t={volume_time}\).",
        rf"The average inflow rate is \({avg_tex}\) liters per minute.",
    )
    a, b, c = (part_of(item, letter) for letter in "abc")
    for part, value, answer in zip((a, b, c), (change, volume, average), answers, strict=True):
        letter = part["part"]
        setup, result = part["rubric"]
        need(part["answer"] == {"text": answer, "value": str(value)}, f"{letter}: reference answer")
        need(
            result["depends"] == {"rule": "follows", "point": setup["id"]},
            f"{letter}: grade arithmetic carrying the student's own work",
        )

    area1 = trapezoids(vertices, start, first)
    area2 = trapezoids(vertices, first, middle)
    area3 = trapezoids(vertices, middle, end)
    remaining = trapezoids(vertices, middle, volume_time)
    width1, width2, width3 = first - start, middle - first, end - middle
    low, high = vertices[0][1], vertices[1][1]
    need(vertices[-1][1] == 0, "the worked solution uses a triangle on the final full segment")
    rate_at_volume_time = sample(volume_time)
    need(
        a["solution"][0]["tex"]
        == rf"\int_{start}^{middle} r(t)\,dt=\frac{{{width1}({low}+{high})}}{{2}}+"
        rf"{width2}({high})={area1}+{area2}={change}",
        "a: graph geometry and net change in the worked solution",
    )
    need(
        rf"\(r({volume_time})={rate_at_volume_time}\)" in b["solution"][0]["text"]
        and b["solution"][1]["tex"]
        == rf"V({volume_time})=V({start})+\int_{start}^{volume_time}r(t)\,dt="
        rf"{start_volume}+{area1}+{area2}+\frac{{{volume_time - middle}({high}+"
        rf"{rate_at_volume_time})}}{{2}}={volume}"
        and start_volume + area1 + area2 + remaining == volume,
        "b: include the starting amount and only the requested portion of the final segment",
    )
    need(
        c["solution"][0]["tex"]
        == rf"\frac{{1}}{{{end}-{start}}}\int_{start}^{end}r(t)\,dt="
        rf"\frac{{{area1}+{area2}+\frac{{{width3}({high})}}{{2}}}}{{{end - start}}}={avg_tex}"
        and area1 + area2 + area3 == average * (end - start),
        "c: exact average-value setup and evaluation in the worked solution",
    )
    need(
        a["rubric"][1]["units"] == "liters" and c["rubric"][1]["units"] == "liters per minute",
        "a measures volume and c measures inflow rate",
    )
    _check_editorial(part_of(item, "d"), vertices, drawn, values["interpret_time"])

    return {
        f"{ID}/a": record("exact", str(change), ["graph-areas", "svg-midpoint-integration"], "0"),
        f"{ID}/b": record(
            "exact", str(volume), ["initial-plus-trapezoids", "minute-by-minute-accumulation"], "0"
        ),
        f"{ID}/c": record(
            "exact", str(average), ["total-area-over-duration", "mean-of-svg-midpoint-rates"], "0"
        ),
        f"{ID}/d": record("none"),
    }


def records() -> dict[str, dict[str, Any]]:
    return check(load(ID))


def test_current_item_recomputes() -> None:
    assert list(records()) == [f"{ID}/{letter}" for letter in PARTS]


@pytest.mark.parametrize(
    ("path", "replacement", "diagnostic"),
    [
        (("params", "middle_time"), 6, "binding"),
        (("parts", 0, "answer", "value"), "38", "a: reference"),
        (("parts", 1, "answer", "value"), "34", "b: reference"),
        (("parts", 2, "answer", "value"), "35", "c: reference"),
        (("parts", 2, "rubric", 1, "depends", "rule"), "requires", "c: grade arithmetic"),
        (("parts", 2, "rubric", 1, "units"), "liters", "measures inflow rate"),
        (("parts", 3, "answer", "text"), "The volume decreases.", "d: expected"),
        (("figure", "long_description"), "The rate is constant.", "accessible chart"),
    ],
)
def test_inconsistent_item_fails(path: tuple, replacement: Any, diagnostic: str) -> None:
    item = load(ID)
    changed = item
    for key in path[:-1]:
        changed = changed[key]
    changed[path[-1]] = replacement
    with pytest.raises(CheckFailure, match=diagnostic):
        check(item)


def test_rebound_roles_and_drawing_are_checked(tmp_path: Path) -> None:
    item = load(ID)
    # Both numbers are zero. The visible text still matches after switching roles.
    item["bindings"][1]["text"] = "<<final_rate>>"
    with pytest.raises(CheckFailure, match="shared bindings"):
        check(item)

    item = load(ID)
    figure = item["figure"]
    for role in ("spec", "svg"):
        relative = figure[role]
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((BASE / relative).read_bytes())
    svg = tmp_path / figure["svg"]
    original = svg.read_text(encoding="utf-8")
    # Move a drawn endpoint down, leaving its metadata and mark intact.
    changed = re.sub(
        r'(points="\d+,)(\d+)( )',
        lambda match: f"{match[1]}{int(match[2]) + 10}{match[3]}",
        original,
        count=1,
    )
    need(changed != original, "the drawing mutation must change the SVG")
    svg.write_text(changed, encoding="utf-8")
    with pytest.raises(CheckFailure, match="SVG and its marks"):
        check(item, base=tmp_path)


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
