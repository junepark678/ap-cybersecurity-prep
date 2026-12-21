"""Hand-made mutations of the pilot records (second review of #355, PR #454).

Astra's review found edits that the generated mutations of `bc_mutations.py` cannot make: a task
word changed ("maximum" to "minimum"), two equations exchanged, a unit or a direction changed, a
label rewritten, a marked point moved along the axis, a range halved. Each case below is one such
edit, written as a function of the item record and the figure spec, and says who must refuse it:

* `both`: `bc items check` refuses it by itself (a binding, a task or a param rule), and the
  machine check of the item refuses it too.
* `machine`: the machine check refuses it (the validator cannot know what the answer is: a
  consistent edit of a stem and its template, a figure point, a range, an option's statement).
* `validator`: only `bc items check` can refuse it, because the text it changes (an alt text, a
  long description) is generated from the checked inputs and compared whole; the machine check of
  the item does not read it.
* `blind`: no mechanical check reads the wording; the independent blind solve and the editorial
  check that #355 requires of every item do (docs/contracts.md, "What the checks guard").
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

Edit = Callable[[dict[str, Any], "dict[str, Any] | None"], None]


@dataclass(frozen=True)
class Case:
    question: str
    label: str
    gate: str  # "both", "machine", "validator" or "blind"
    edits: tuple[Edit, ...]


def replace(path: str, old: str, new: str) -> Edit:
    def act(item: dict[str, Any], spec: dict[str, Any] | None) -> None:
        node: Any = {"i": item, "s": spec}
        parts = [int(k) if k.isdigit() else k for k in path.split(".")]
        for key in parts[:-1]:
            node = node[key]
        value = node[parts[-1]]
        assert old in value, (old, value)
        node[parts[-1]] = value.replace(old, new, 1)

    return act


def stem(old: str, new: str) -> Edit:
    return replace("i.stem.0.text", old, new)


def option(letter: str, old: str, new: str) -> Edit:
    return replace(f"i.options.{letter}", old, new)


def spec_edit(fn: Callable[[dict[str, Any]], None]) -> Edit:
    return lambda item, spec: fn(spec)  # type: ignore[arg-type]


def param(name: str, value: Any) -> Edit:
    return lambda item, spec: item["params"].__setitem__(name, value)


def theta_end(text: str) -> Edit:
    return spec_edit(lambda s: s["polar"]["theta"].__setitem__(1, text))


def cases() -> list[Case]:
    c = Case
    return [
        # q05: the task, the marked points, the label, the interval
        c("05", "maximum to minimum", "both", (stem("relative maximum", "relative minimum"),)),
        c("05", "interval sign", "both", (stem("[-1", "[1"),)),
        c("05", "domain", "machine", (spec_edit(lambda s: s["curves"][0].update(domain=[0, 6])),)),
        c(
            "05",
            "critical point off the axis",
            "machine",
            (spec_edit(lambda s: s["points"][2].update(y="0.4")),),
        ),
        c(
            "05",
            "marked zero moved along the axis",
            "machine",
            (spec_edit(lambda s: s["points"][2].update(x=4)),),
        ),
        c(
            "05",
            "marked zero unfilled",
            "machine",
            (spec_edit(lambda s: s["points"][2].update(mark="hollow")),),
        ),
        c(
            "05",
            "curve label rewritten",
            "both",
            (spec_edit(lambda s: s["curves"][0]["label"].update(text="y = f(x)")),),
        ),
        # third review of #355: labels, plotted data, and the accessible texts come from the spec
        c(
            "05",
            "point label contradicts the point",
            "both",
            (spec_edit(lambda s: s["points"][2].update(label={"text": "(4, 0)"})),),
        ),
        c(
            "05",
            "extra plotted data",
            "validator",
            (
                spec_edit(
                    lambda s: s["curves"].append({"id": "second", "data": [[-1, 2], [6, -5]]})
                ),
            ),
        ),
        c(
            "05",
            "a field on a graph",
            "both",
            (
                spec_edit(
                    lambda s: s.update(field={"expr": "x", "lattice": {"x": [-1, 1], "y": [-1, 1]}})
                ),
            ),
        ),
        c(
            "05",
            "described zero",
            "validator",
            (replace("i.figure.long_description", "(3, 0)", "(4, 0)"),),
        ),
        c("05", "alt text", "validator", (replace("i.figure.alt", "from x = −1", "from x = −2"),)),
        c("04", "table alt text", "validator", (replace("i.stem.1.alt", "6, 8;", "6, 9;"),)),
        c(
            "09",
            "point label contradicts the point",
            "both",
            (spec_edit(lambda s: s["points"][0].update(label={"text": "(0, 5)"})),),
        ),
        c(
            "09",
            "described axis",
            "validator",
            (replace("i.figure.long_description", "line y = −2", "line y = 2"),),
        ),
        c(
            "11",
            "point label contradicts the point",
            "both",
            (spec_edit(lambda s: s["points"][2].update(label={"text": "r = 1"})),),
        ),
        c("11", "alt text equation", "validator", (replace("i.figure.alt", "2 + 3", "2 − 3"),)),
        c("05", "blank task", "both", (lambda item, spec: item.update(task="   "),)),
        c(
            "05",
            "blank binding",
            "both",
            (lambda item, spec: item["bindings"].append({"in": "stem", "text": "  "}),),
        ),
        # q07: the equation is dy/dx, the signs of the options
        c("07", "inverse derivative", "both", (stem("{dy}{dx}", "{dx}{dy}"),)),
        c("07", "sign in B", "machine", (option("B", "y - 1", "y + 1"),)),
        c("07", "field sign", "both", (spec_edit(lambda s: s["field"].update(expr="x*(y+1)")),)),
        c("07", "sum made a difference in D", "machine", (option("D", "x + y", "x - y"),)),
        # q10: the series, the statements
        c("10", "sign", "both", (stem("(-1)", "(1)"),)),
        c("10", "power sign", "both", (stem("n^2", "n^{-2}"),)),
        c("10", "option A decimal limit", "machine", (option("A", "approach 0", "approach 0.5"),)),
        c("10", "option A small decimal", "machine", (option("A", "approach 0", "approach 0.01"),)),
        c(
            "10",
            "option A made true",
            "machine",
            (option("A", "converges absolutely", "converges"),),
        ),
        c(
            "10",
            "option D absolute",
            "machine",
            (option("D", "absolute values diverges", "absolute values converges"),),
        ),
        c(
            "10",
            "base and template",
            "machine",
            (stem("(-1)", "(1)"), replace("i.bindings.0.text", "(-1)", "(1)")),
        ),
        c(
            "10",
            "phase fraction",
            "machine",
            (param("sign_offset", "0.5"), stem("n+1", "n+0.5")),
        ),
        c(
            "10",
            "power fraction",
            "machine",
            (
                param("power", "2.5"),
                stem("n^2", "n^{2.5}"),
                replace("i.bindings.0.text", "n^<<power>>", "n^{<<power>>}"),
            ),
        ),
        c("10", "power 2.5", "machine", (param("power", "2.5"), stem("n^2", "n^2.5"))),
        # q18: the series, the task
        c("18", "reverse offset", "both", (stem("2x + 1", "2x - 1"),)),
        c("18", "bracket in B", "machine", (option("B", "[-2, 1)", "(-2, 1)"),)),
        c("18", "absolute convergence", "both", (stem("converge?", "converge absolutely?"),)),
        c("18", "swap coefficient and base", "both", (stem("2x", "3x"), stem("3^n", "2^n"))),
        c(
            "18",
            "offset and template",
            "machine",
            (stem("2x + 1", "2x - 1"), replace("i.bindings.0.text", "x +", "x -")),
        ),
        # q23: direction, units, signs
        c("23", "input unit", "both", (stem("7 feet per second", "7 feet per minute"),)),
        c("23", "direction", "both", (stem("away from", "toward"),)),
        c("23", "output unit", "both", (stem("in feet per second", "in feet per minute"),)),
        c("23", "cable sign", "both", (stem("decreasing", "increasing"),)),
        c(
            "23",
            "input unit suffix",
            "both",
            (stem("7 feet per second", "7 feet per second squared"),),
        ),
        c(
            "23",
            "acceleration",
            "both",
            (stem("7 feet per second", "7 feet per second per second"),),
        ),
        c(
            "23",
            "rate role swap",
            "both",
            (
                stem("7 feet per second", "1.5 feet per second"),
                stem("decreasing at 1.5", "decreasing at 7"),
            ),
        ),
        c("23", "year", "both", (stem("On a film set", "In 2026 on a film set"),)),
        c("23", "question number", "both", (stem("On a film set", "Question 23. On a film set"),)),
        c(
            "23",
            "year as a param",
            "machine",
            (
                stem("On a film set", "In 2026 on a film set"),
                param("year", 2026),
                lambda item, spec: item["bindings"].append(
                    {"in": "stem", "text": "In <<year>> on a film set"}
                ),
            ),
        ),
        c(
            "23",
            "option letters in the stem",
            "blind",
            (stem("On a film set", "Choose A, B, C, or D. On a film set"),),
        ),
        # b-q04: the target, the table
        c("04", "level alone", "both", (stem("f(x) = 0", "f(x) = 5"),)),
        c("04", "level consistent", "machine", (stem("f(x) = 0", "f(x) = 5"), param("level", 5))),
        c("04", "inequality", "both", (stem("f(x) = 0", r"f(x) \ge 0"),)),
        c("04", "table sign", "both", (replace("i.stem.1.rows.0.4", "-2", "2"),)),
        c("04", "derivative row", "both", (replace("i.stem.1.rows.0.0", "f(x)", "f'(x)"),)),
        c("04", "negated row", "both", (replace("i.stem.1.rows.0.0", "f(x)", "-f(x)"),)),
        c("04", "offset row", "both", (replace("i.stem.1.rows.0.0", "f(x)", "f(x) + 5"),)),
        c("04", "absolute value row", "both", (replace("i.stem.1.rows.0.0", "f(x)", "|f(x)|"),)),
        c(
            "04",
            "other function in the row",
            "both",
            (replace("i.stem.1.rows.0.0", "f(x)", "g(x)"),),
        ),
        c(
            "04",
            "target moved into the table heading",
            "both",
            (stem("f(x) = 0", "f(x)"), replace("i.stem.1.rows.0.0", "f(x)", "f(x) = 0")),
        ),
        c(
            "04",
            "table header names x differently",
            "both",
            (replace("i.stem.1.columns.0", "x", "t"),),
        ),
        # b-q09: the equations, the axis, the unit
        c("09", "region start", "both", (spec_edit(lambda s: s["region"].update({"from": 1})),)),
        c("09", "axis extra term", "both", (stem("y = -2", "y = -2 - 2"),)),
        c(
            "09",
            "axis and line exchanged",
            "both",
            (
                stem("y = 6 - x", "y = TEMP"),
                stem("y = -2", "y = 6 - x"),
                stem("y = TEMP", "y = -2"),
            ),
        ),
        c(
            "09",
            "axis label",
            "both",
            (spec_edit(lambda s: s["axis"].update(label="line y = −4")),),
        ),
        c(
            "09",
            "free axis label",
            "both",
            (spec_edit(lambda s: s["axis"].update(label="line y = 2")),),
        ),
        c("09", "axis geometry", "both", (spec_edit(lambda s: s["axis"].update(y=-1)),)),
        c("09", "left boundary", "both", (stem("bounded by the \\(y", "bounded by the \\(x"),)),
        c("09", "exponent sign", "both", (stem("e^{x/2}", "e^{-x/2}"),)),
        c("09", "unit", "both", (stem("cubic units", "square units"),)),
        c(
            "09",
            "typed lower limit",
            "machine",
            (lambda item, spec: item["calculator_path"][1].update({"from": "1"}),),
        ),
        # b-q11: the curve, the loop, the range, the label
        c("11", "sign in the stem", "both", (stem("2 + 3", "2 - 3"),)),
        c(
            "11",
            "large loop to small loop",
            "both",
            (stem("large loop, including the points inside the small loop", "small loop"),),
        ),
        c("11", "unit", "both", (stem("area of", "area in square centimeters of"),)),
        c(
            "11",
            "polar label",
            "both",
            (spec_edit(lambda s: s["polar"]["label"].update(text="r = 3 + 2 cos θ")),),
        ),
        c(
            "11",
            "half period",
            "machine",
            (stem("2\\pi", "1\\pi"), param("periods", 1), theta_end("1*pi")),
        ),
        c(
            "11",
            "quarter period",
            "machine",
            (stem("2\\pi", "0.5\\pi"), param("periods", "0.5"), theta_end("0.5*pi")),
        ),
        c(
            "11",
            "negative start",
            "machine",
            (
                param("theta_start", -1),
                stem("0 \\le", "-1 \\le"),
                spec_edit(lambda s: s["polar"]["theta"].__setitem__(0, "-1")),
                lambda item, spec: item["calculator_path"][1].update({"from": "-1"}),
            ),
        ),
        c("11", "old option D", "machine", (option("D", "27.144", "53.407"),)),
    ]
